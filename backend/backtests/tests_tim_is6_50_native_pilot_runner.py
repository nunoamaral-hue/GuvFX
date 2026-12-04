"""Fixture rehearsal of the ONE operator native-pilot runner (GuvFX-TIM, ADR-0149, Part 46).

Drives :func:`backtests.tim_is6_50_native_pilot_runner.run_native_pilot` end to end with FIXTURE
transports and a DISPOSABLE Ed25519 key, in an isolated repo-external root, value-blind:

    preflight -> bounded D1/H4/M15 range READ (in-process fake bridge, call-spied)
              -> stage -> managed signing (disposable key) -> verified admission (x3)
              -> SAVE the governed Strategy Lab study -> REPRODUCE it byte-identically.

No real key / NAS / broker read / operational signing / pin-store write / publication / deployment. The
pilot calendar is pinned APPROVED only inside an isolated test store (the operational store is PM/Sponsor
owned). This is the SAME code path the live operator runs; here the two injected seams (``transport`` and
the managed signer) are an in-process fake and a disposable key.

Proves exactly what the packet asks:
  * the whole path runs and the saved study reproduces;
  * an identity / scope / bounds / pin failure STOPS before any broker read (the fake transport is never
    called);
  * after a stage-only read, a signing+admission RESUME needs NO second broker read, NO duplicate
    publication, and NO second study;
  * the committed scoped pin artifact loads and its pinned digest is the approved pilot digest.
"""
from __future__ import annotations

import datetime as _dt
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

from backtests import htf_pullback_pilots as pilots
from backtests import tim_is6_50_native_pilot_runner as runner
from research.market_data import config as cfg
from research.market_data import tim_calendar_pin_store as PIN
from research.market_data import tim_ed25519 as E
from research.market_data import tim_instrument_registry as REG
from research.market_data import tim_is6_50_xauusd_native_candles as N
from research.market_data import tim_session_calendar as CAL
from research.market_data import tim_trust_store as TS
from research.market_data.contracts import sha256_hex
from research.market_data.tim_is6_50_native_pilot_pipeline import PilotPipelineError
import tim_release_v3_operational_proof as P  # noqa: E402 - tools/ on sys.path above

User = get_user_model()

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-06-01T00:00:00Z"
_OFFSET = 7200  # +2: the single pinned pilot-window offset. server-local epoch = true-UTC epoch + _OFFSET.

# The pin artifact this packet prepares (NOT installed to any live data root).
PIN_ARTIFACT = os.path.join(
    REPO, "research", "market_data", "calendars",
    "is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json")

# Native server-grid candles in TRUE UTC, inside the pilot window [2026-11-04, 2026-11-24). Identical
# geometry to tests_htf_pullback_native_pilot.NATIVE so the read path yields the same admitted dataset as
# the direct-stage path. Proves plumbing + reproducibility, NOT a market claim.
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

_TF_TO_SLOT = {"D1": "D", "H4": "H4", "M15": "M15"}


def _utc_epoch(iso: str) -> int:
    return int(_dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
               .replace(tzinfo=_dt.timezone.utc).timestamp())


class _Signer:
    """Disposable Ed25519 key standing in for the out-of-band managed signer (copied from the Part-39
    native-pilot test). Holds no operational authority."""
    def __init__(self, seed):
        import hashlib
        h = hashlib.sha512(seed).digest()
        a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]
        self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self):
        return self._A

    def sign(self, message):
        import hashlib
        m = bytes(message)
        r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r))
        k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        s = (r + k * self._a) % E._L
        return rpt + s.to_bytes(32, "little")


class _FakeTransport:
    """In-process stand-in for the live #50 bridge ``rates_range``. Returns SERVER-LOCAL-epoch bars derived
    from the true-UTC NATIVE rows (``time = utc_epoch + offset``) with the read-only identity echo. Records
    every call, so a test can prove no broker read occurred."""
    def __init__(self, *, server_identity, login="50", offset=_OFFSET):
        self.calls = []
        self._server = server_identity
        self._login = login
        self._offset = offset

    def rates_range(self, *, symbol, timeframe, date_from, date_to, timeout_s):
        self.calls.append({"symbol": symbol, "timeframe": timeframe,
                           "date_from": date_from, "date_to": date_to})
        slot = _TF_TO_SLOT[timeframe]
        data = [{"time": _utc_epoch(r["open_time"]) + self._offset,
                 "open": r["open"], "high": r["high"], "low": r["low"], "close": r["close"]}
                for r in NATIVE[slot]]
        return {"ok": True, "symbol": symbol, "timeframe": timeframe, "mode": "range",
                "date_from": date_from, "date_to": date_to,
                "account_login": self._login, "account_server": self._server, "trade_mode": 2,
                "data": data}


def _probe():
    spec = REG.resolve_instrument("XAUUSD")
    p = {f: getattr(spec, f) for f in REG._IDENTITY_FIELDS}
    p.update({"connected": True, "symbol_present": True, "trade_mode": 2})
    return p


def _acceptance():
    return {"utc_axis_anchor": {"accepted": True, "evidence_ref": "op#50/utc"},
            "d1_server_day_boundary": {"accepted": True, "evidence_ref": "op#50/d1",
                                       "server_day_boundary_local_min": 0},
            "native_grid_alignment": {"accepted": True, "evidence_ref": "op#50/grid"}}


class NativePilotRunnerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="np-runner-owner", email="np-runner@localhost.test", password="x")

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-np-runner-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.dest = str(self.root / "data")
        self.provider = _Signer(b"\x11" * 32)
        pub = bytes(self.provider.public_key_raw()); fp = sha256_hex(pub)
        self.kid = "ed25519-" + fp[:32]
        self.store = TS.from_dict({"schema_version": "1.0", "keys": [{
            "signing_key_id": self.kid, "algorithm": "ed25519-v1", "public_key": pub.hex(),
            "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
            "not_after_utc": _KV["not_after_utc"], "status": "active"}]})
        self.calendar = pilots.PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE
        self.transport = _FakeTransport(server_identity=_probe()["server_identity"])

    # ---- helpers -------------------------------------------------------------------------------
    def _pinstore(self, *, calendar=None) -> Path:
        """An isolated APPROVED pin store (never the operational store). Defaults to the pilot calendar."""
        cal = self.calendar if calendar is None else calendar
        path = self.root / (cal["calendar_id"] + ".pinstore.json")  # distinct file per calendar id
        path.write_text(json.dumps({"schema_version": "1.0", "calendars": [{
            "calendar_id": cal["calendar_id"], "calendar_digest": CAL.calendar_digest(cal),
            "status": "approved", "calendar": cal}]}), encoding="utf-8")
        return path

    def _signer_seam(self):
        return lambda fields: P.build_v3_envelope(self.provider, fields)[0]

    def _kwargs(self, **overrides):
        kw = dict(
            user=self.user, calendar_pinstore_path=self._pinstore(), dest_root=self.dest,
            transport=self.transport, trust_store=self.store, identity_probe=_probe(),
            acceptance_evidence=_acceptance(), signing_key_id=self.kid,
            contract_bundle_digest=sha256_hex(b"cb"), validator_bundle_digest=sha256_hex(b"vb"),
            created_at_utc=_CREATED, key_validity=_KV, server_utc_offset_seconds=_OFFSET,
            timeout_s=5, idempotency_key="np-run", sign_fields=self._signer_seam())
        kw.update(overrides)
        return kw

    # ---- happy path ----------------------------------------------------------------------------
    def test_runs_reads_signs_admits_and_reproduces(self):
        report = runner.run_native_pilot(**self._kwargs())

        self.assertTrue(report["ok"])
        self.assertTrue(report["read_performed"])
        self.assertEqual(len(self.transport.calls), 3)          # one bounded read per timeframe
        self.assertEqual(report["owner_id"], self.user.id)
        self.assertEqual(report["calendar_id"], pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        self.assertEqual(report["calendar_digest"], N.PILOT_CALENDAR_DIGEST)
        self.assertEqual(report["symbol"], "XAUUSD")
        self.assertIsNotNone(report["study_id"])
        self.assertTrue(report["reproducible"])
        for slot in ("D", "H4", "M15"):
            self.assertTrue(report["releases"][slot]["signed_this_run"])
            self.assertTrue(report["releases"][slot]["admitted_this_run"])

    def test_report_read_provenance_is_value_blind(self):
        report = runner.run_native_pilot(**self._kwargs())
        blob = json.dumps(report["read_provenance"])
        for c in NATIVE["H4"]:
            self.assertNotIn(str(c["open"]), blob)
            self.assertNotIn(str(c["high"]), blob)

    # ---- identity / scope failures STOP before any broker read ---------------------------------
    def test_unapproved_pin_stops_before_read(self):
        # A pin store that approves a DIFFERENT calendar: the pilot is not an approved pin -> refuse.
        other = dict(self.calendar); other["calendar_id"] = "some_other_calendar_v1"
        with self.assertRaises(PilotPipelineError):
            runner.run_native_pilot(**self._kwargs(calendar_pinstore_path=self._pinstore(calendar=other)))
        self.assertEqual(self.transport.calls, [])

    def test_repo_internal_dest_stops_before_read(self):
        with self.assertRaises(PilotPipelineError):
            runner.run_native_pilot(**self._kwargs(dest_root=os.path.join(REPO, "backend", "np_tmp")))
        self.assertEqual(self.transport.calls, [])

    def test_wrong_offset_stops_before_read(self):
        with self.assertRaises((PilotPipelineError, N.NativeCandleError)):
            runner.run_native_pilot(**self._kwargs(server_utc_offset_seconds=0))
        self.assertEqual(self.transport.calls, [])

    def test_identity_mismatch_stops_before_read(self):
        bad = _probe(); bad["server_identity"] = "SomeOther-Server"
        with self.assertRaises((PilotPipelineError, N.NativeCandleError, REG.IdentityBindingError)):
            runner.run_native_pilot(**self._kwargs(identity_probe=bad))
        self.assertEqual(self.transport.calls, [])

    def test_untrusted_signing_key_stops_before_read(self):
        empty_store = TS.from_dict({"schema_version": "1.0", "keys": []})
        with self.assertRaises(PilotPipelineError):
            runner.run_native_pilot(**self._kwargs(trust_store=empty_store))
        self.assertEqual(self.transport.calls, [])

    # ---- stage-only then RESUME: no second read, no duplicate publication, no second study -----
    def test_stage_only_then_resume_does_no_second_read(self):
        staged = runner.run_native_pilot(**self._kwargs(
            sign_fields=None, do_sign=False, do_admit=False))
        self.assertTrue(staged["stage_only"])
        self.assertTrue(staged["read_performed"])
        self.assertIsNone(staged["study_id"])
        self.assertEqual(len(self.transport.calls), 3)
        for slot in ("D", "H4", "M15"):
            self.assertFalse(staged["releases"][slot]["admitted_this_run"])

        # Resume: sign out-of-band (here, the disposable key) + admit + study, with NO second broker read.
        report = runner.run_native_pilot(**self._kwargs(resume=True))
        self.assertFalse(report["read_performed"])
        self.assertEqual(len(self.transport.calls), 3)          # unchanged: the broker was NOT re-read
        self.assertIsNotNone(report["study_id"])
        self.assertTrue(report["reproducible"])
        for slot in ("D", "H4", "M15"):
            self.assertTrue(report["releases"][slot]["signed_this_run"])
            self.assertTrue(report["releases"][slot]["admitted_this_run"])

    def test_resume_without_staging_refuses_and_does_not_read(self):
        with self.assertRaises(PilotPipelineError):
            runner.run_native_pilot(**self._kwargs(resume=True))
        self.assertEqual(self.transport.calls, [])

    # ---- idempotent re-run: no second read, no re-sign, no re-admit, no second study -----------
    def test_rerun_is_idempotent_with_no_second_read_or_study(self):
        first = runner.run_native_pilot(**self._kwargs(idempotency_key="np-idem"))
        self.assertEqual(len(self.transport.calls), 3)
        self.assertIsNotNone(first["study_id"])

        second = runner.run_native_pilot(**self._kwargs(idempotency_key="np-idem"))
        self.assertEqual(len(self.transport.calls), 3)          # complete staging -> no second read
        self.assertFalse(second["read_performed"])
        self.assertEqual(second["study_id"], first["study_id"])  # idempotent: the same saved study
        self.assertEqual(second["result_digest"], first["result_digest"])
        for slot in ("D", "H4", "M15"):
            self.assertFalse(second["releases"][slot]["signed_this_run"])    # already signed
            self.assertFalse(second["releases"][slot]["admitted_this_run"])  # already admitted

    # ---- the committed scoped pin artifact loads and matches the approved pilot digest ---------
    def test_pin_artifact_loads_and_digest_matches(self):
        self.assertTrue(os.path.isfile(PIN_ARTIFACT), "scoped pin artifact is missing from the repo")
        store = PIN.load(PIN_ARTIFACT)
        entry = store.approved(N.PILOT_CALENDAR_ID)
        self.assertIsNotNone(entry, "pilot calendar is not an approved pin in the artifact")
        self.assertEqual(entry["calendar_digest"], N.PILOT_CALENDAR_DIGEST)
        # The embedded calendar recomputes to the same pinned digest (defence in depth).
        self.assertEqual(CAL.calendar_digest(entry["calendar"]), N.PILOT_CALENDAR_DIGEST)


if __name__ == "__main__":
    unittest.main()
