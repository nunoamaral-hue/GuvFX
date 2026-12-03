"""End-to-end fixture test for the scoped native-candle pilot path (GuvFX-TIM, ADR-0149, Part 39).

Proves the WHOLE path with a disposable TEST key, in an isolated repo-external root, value-blind:

  native pilot candles (tim_is6_50_xauusd_native_candles.prepare_pilot_native_candles)
    -> staged UNSIGNED v0.4 signing inputs (stage_signing_inputs)
    -> SIGNED with a disposable Ed25519 test key (standing in for the out-of-band managed signer)
    -> signature verified + admitted (tim_native_release_adapter.admit_signed_native_release) x3
    -> governed Strategy Lab runner (htf_pullback_dataset_api.submit_study_from_dataset)
    -> one SAVED study that REPRODUCES byte-identically.

No real key / NAS / broker read / operational signing / pin-store write / publication / deployment.
The pilot calendar is pinned APPROVED only inside this isolated test store (the operational store is
PM/Sponsor-owned). DuckDB is the repo's Parquet tool (as in tests_htf_pullback_dataset.py).
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (REPO, os.path.join(REPO, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from backtests import htf_pullback_dataset_api as ds
from backtests import htf_pullback_study_api as api
from backtests import htf_pullback_pilots as pilots
from research.market_data import config as cfg
from research.market_data import tim_ed25519 as E
from research.market_data import tim_is6_50_xauusd_native_candles as N
from research.market_data import tim_instrument_registry as REG
from research.market_data import tim_native_release_adapter as AD
from research.market_data import tim_session_calendar as CAL
from research.market_data import tim_trust_store as TS
from research.market_data.contracts import canonical_json_bytes, sha256_hex
import tim_release_v3_operational_proof as P

User = get_user_model()

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-06-01T00:00:00Z"

# Native server-grid candles under +2, inside the pilot window [2026-11-04, 2026-11-24). Daily bars open
# at server-midnight (22:00Z); H4 on the server 4h grid (UTC 06/10/14/18 = server 08/12/16/20); M15 on the
# server quarter-hour grid. Geometry is a simple in-window slice — this test proves the plumbing and
# reproducibility, NOT a market claim.
NATIVE = {
    "D": [
        {"open_time": "2026-11-09T22:00:00Z", "open": 1900, "high": 1912, "low": 1896, "close": 1905},
        {"open_time": "2026-11-10T22:00:00Z", "open": 1905, "high": 1926, "low": 1903, "close": 1921},
        {"open_time": "2026-11-11T22:00:00Z", "open": 1920, "high": 1941, "low": 1914, "close": 1936},
    ],
    "H4": [
        {"open_time": "2026-11-12T06:00:00Z", "open": 1922, "high": 1924, "low": 1915, "close": 1916},
        {"open_time": "2026-11-12T10:00:00Z", "open": 1917, "high": 1919, "low": 1910, "close": 1912},
        {"open_time": "2026-11-12T14:00:00Z", "open": 1913, "high": 1929, "low": 1912, "close": 1928},
        {"open_time": "2026-11-12T18:00:00Z", "open": 1928, "high": 1937, "low": 1926, "close": 1935},
    ],
    "M15": [
        {"open_time": "2026-11-12T14:00:00Z", "open": 1913, "high": 1916, "low": 1912, "close": 1915},
        {"open_time": "2026-11-12T14:15:00Z", "open": 1915, "high": 1921, "low": 1914, "close": 1920},
        {"open_time": "2026-11-12T14:30:00Z", "open": 1920, "high": 1922, "low": 1919, "close": 1921},
    ],
}


class _Signer:
    def __init__(self, seed):
        h = hashlib.sha512(seed).digest()
        a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]
        self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self):
        return self._A

    def sign(self, message):
        m = bytes(message)
        r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r))
        k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        s = (r + k * self._a) % E._L
        return rpt + s.to_bytes(32, "little")


def _probe():
    spec = REG.resolve_instrument("XAUUSD")
    p = {f: getattr(spec, f) for f in REG._IDENTITY_FIELDS}
    p.update({"connected": True, "symbol_present": True, "trade_mode": 2})
    return p


def _acceptance():
    return {"utc_axis_anchor": {"accepted": True, "evidence_ref": "op#50/utc"},
            "d1_server_day_boundary": {"accepted": True, "evidence_ref": "op#50/d1", "server_day_boundary_local_min": 0},
            "native_grid_alignment": {"accepted": True, "evidence_ref": "op#50/grid"}}


class HtfPullbackNativePilotTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="np-owner", email="np-owner@localhost.test", password="x")

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-np-root-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.provider = _Signer(b"\x11" * 32)
        pub = bytes(self.provider.public_key_raw()); fp = sha256_hex(pub)
        self.kid = "ed25519-" + fp[:32]
        self.store = TS.from_dict({"schema_version": "1.0", "keys": [{
            "signing_key_id": self.kid, "algorithm": "ed25519-v1", "public_key": pub.hex(),
            "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
            "not_after_utc": _KV["not_after_utc"], "status": "active"}]})
        self.calendar = pilots.PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE

    def _admit_all(self) -> dict:
        """Run the full native path into admitted releases via the SINGLE operator entry point
        (acquire_and_stage_pilot_native); return the dataset_ref for the runner."""
        acceptance = _acceptance()
        staged = N.acquire_and_stage_pilot_native(
            {k: [dict(r) for r in v] for k, v in NATIVE.items()},
            str(self.root / "stage"), calendar=self.calendar, acceptance_evidence=acceptance,
            identity_probe=_probe(), signing_key_id=self.kid,
            contract_bundle_digest=sha256_hex(b"cb"), validator_bundle_digest=sha256_hex(b"vb"),
            created_at_utc=_CREATED, key_validity=_KV)
        # The operator's three acceptance assertions are bound (value-blind) into every staged manifest
        # and travel through the signature into admission.
        gated = N.assert_native_acceptance(acceptance)
        expect_dg = sha256_hex(canonical_json_bytes(gated))
        dest = self.root / "data"
        ref = {}
        for slot, rel in staged["releases"].items():
            self.assertEqual(rel["prepared_bars"], len(NATIVE[slot]))
            self.assertEqual(rel["operator_acceptance_digest"], expect_dg)
            with open(os.path.join(rel["staging_dir"], "manifest.json"), "rb") as fh:
                manifest = json.loads(fh.read())
            self.assertEqual(manifest["operator_acceptance"], gated)
            self.assertEqual(
                manifest["operator_acceptance_digest"],
                sha256_hex(canonical_json_bytes(manifest["operator_acceptance"])))
            with open(os.path.join(rel["staging_dir"], "request.fields.json"), encoding="utf-8") as fh:
                fields = json.load(fh)
            self.assertEqual(fields["operator_acceptance_digest"], expect_dg)
            env, _ = P.build_v3_envelope(self.provider, fields)
            with open(os.path.join(rel["staging_dir"], "manifest.sig.json"), "w", encoding="utf-8") as fh:
                json.dump(env, fh, sort_keys=True)
            res = AD.admit_signed_native_release(rel["staging_dir"], str(dest),
                                                 name=rel["release_id"], trust_store=self.store)
            self.assertTrue(res["signature_verified"])
            ref[slot] = rel["release_id"]
        self.dest = dest
        return ref

    def _pinstore(self) -> Path:
        path = self.root / "approved.pinstore.json"
        dg = CAL.calendar_digest(self.calendar)
        path.write_text(json.dumps({"schema_version": "1.0", "calendars": [{
            "calendar_id": self.calendar["calendar_id"], "calendar_digest": dg,
            "status": "approved", "calendar": self.calendar}]}), encoding="utf-8")
        return path

    def test_native_pilot_runs_and_reproduces(self):
        ref = self._admit_all()
        env = {cfg.ENV_DATA_ROOT: str(self.dest)}
        study, prov = ds.submit_study_from_dataset(
            self.user, dataset_ref=ref, calendar_pinstore_path=self._pinstore(),
            spec=pilots.PILOT_XAUUSD_2026_11_SPEC, idempotency_key="native-pilot", environ=env)

        # Saved under the named pilot calendar, owner-scoped.
        self.assertEqual(study.owner_id, self.user.id)
        self.assertEqual(study.calendar_id, pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        # The reproducibility contract: a cold reproduce yields the identical result digest.
        self.assertEqual(api.reproduce(study).result_digest, study.result_digest)
        # Provenance is value-blind (no raw prices).
        blob = json.dumps(prov)
        for c in NATIVE["H4"]:
            self.assertNotIn(str(c["open"]), blob)

    def test_idempotent_same_reference(self):
        ref = self._admit_all()
        env = {cfg.ENV_DATA_ROOT: str(self.dest)}
        pin = self._pinstore()
        a, _ = ds.submit_study_from_dataset(self.user, dataset_ref=ref, calendar_pinstore_path=pin,
                                            spec=pilots.PILOT_XAUUSD_2026_11_SPEC,
                                            idempotency_key="np-idem", environ=env)
        b, _ = ds.submit_study_from_dataset(self.user, dataset_ref=ref, calendar_pinstore_path=pin,
                                            spec=pilots.PILOT_XAUUSD_2026_11_SPEC,
                                            idempotency_key="np-idem", environ=env)
        self.assertEqual(a.id, b.id)
        self.assertEqual(a.result_digest, b.result_digest)


if __name__ == "__main__":
    unittest.main()
