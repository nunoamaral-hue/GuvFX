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
from research.market_data import tim_is6_50_native_pilot_pipeline as PIPE
from research.market_data import tim_is6_50_xauusd_native_candles as N
from research.market_data import tim_session_calendar as CAL
from research.market_data import tim_trust_store as TS
from research.market_data.contracts import canonical_json_bytes, sha256_hex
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


class NativePilotPipelineGuardTests(unittest.TestCase):
    """Django-free coverage of the Part-47 fail-closed invariants on
    :func:`...tim_is6_50_native_pilot_pipeline.acquire_stage_sign_admit`:

      * the durable one-shot acquisition marker (task 1): partial staging, an interrupted acquisition, and
        a concurrent start each fail closed WITHOUT a second broker read;
      * the verified admission binding (task 2): uninterrupted admit binds; a valid resume reuses the
        verified admission; a mismatched / self-consistent-only / un-pinned-key admission is rejected;
      * the managed-signer handoff (task 3): the fields-in/envelope-out seam, rehearsed with a disposable
        key, produces a trust-verifiable envelope.

    Everything runs against an in-process fake bridge (call-spied, so "no second read" is provable) and a
    disposable Ed25519 key in an isolated repo-external root. No DB is needed."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-np-pipe-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.dest = str(self.root / "data")
        self.provider = _Signer(b"\x22" * 32)
        pub = bytes(self.provider.public_key_raw()); fp = sha256_hex(pub)
        self.kid = "ed25519-" + fp[:32]
        self.store = TS.from_dict({"schema_version": "1.0", "keys": [{
            "signing_key_id": self.kid, "algorithm": "ed25519-v1", "public_key": pub.hex(),
            "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
            "not_after_utc": _KV["not_after_utc"], "status": "active"}]})
        self.calendar = pilots.PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE
        self.transport = _FakeTransport(server_identity=_probe()["server_identity"])

    def _ak(self, **overrides):
        kw = dict(
            calendar=self.calendar, transport=self.transport, identity_probe=_probe(),
            acceptance_evidence=_acceptance(), dest_root=self.dest, signing_key_id=self.kid,
            contract_bundle_digest=sha256_hex(b"cb"), validator_bundle_digest=sha256_hex(b"vb"),
            created_at_utc=_CREATED, key_validity=_KV, server_utc_offset_seconds=_OFFSET,
            timeout_s=5, sign_fields=(lambda fields: P.build_v3_envelope(self.provider, fields)[0]),
            trust_store=self.store)
        kw.update(overrides)
        return kw

    def _marker(self) -> Path:
        return Path(self.dest) / PIPE.ACQUISITION_MARKER_NAME

    # ---- task 1: durable one-shot acquisition marker ------------------------------------------
    def test_fresh_run_claims_marker_then_reads_stages_and_admits(self):
        r = PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertTrue(r["read_performed"])
        self.assertEqual(len(self.transport.calls), 3)
        self.assertTrue(self._marker().is_file())                      # durable claim persisted
        for slot in ("D", "H4", "M15"):
            self.assertTrue(r["releases"][slot]["admitted_this_run"])

    def test_partial_staging_rerun_fails_closed_without_second_read(self):
        # Stage-only (complete), then corrupt into PARTIAL staging by removing one slot's parquet.
        PIPE.acquire_stage_sign_admit(**self._ak(do_sign=False, do_admit=False))
        self.assertEqual(len(self.transport.calls), 3)
        _root, sdirs = PIPE._staging_dirs(self.dest)
        (sdirs["D"] / "xauusd_d1.parquet").unlink()                    # D1 now incomplete
        self.assertTrue(self._marker().is_file())
        with self.assertRaises(PilotPipelineError) as cm:
            PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertIn("one_shot", str(cm.exception))
        self.assertEqual(len(self.transport.calls), 3)                 # NO fourth-plus read

    def test_interrupted_acquisition_fails_closed_without_read(self):
        # Marker claimed (acquisition began) but NOTHING staged (crashed before staging): refuse + no read.
        Path(self.dest).mkdir(parents=True, exist_ok=True)
        self._marker().write_text("{}", encoding="utf-8")
        with self.assertRaises(PilotPipelineError) as cm:
            PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertIn("one_shot", str(cm.exception))
        self.assertEqual(self.transport.calls, [])                     # the broker was NEVER read

    def test_concurrent_start_second_starter_refused_without_read(self):
        # Starter A claims the marker before its first read. While A is mid-read (marker present, staging
        # not yet written), a concurrent starter B must be refused by the atomic O_EXCL claim and must NOT
        # read its own transport. Model the interleave by launching B from inside A's first rates_range.
        outcome = {}
        transport_b = _FakeTransport(server_identity=_probe()["server_identity"])

        class _ReentrantTransport(_FakeTransport):
            def rates_range(self_inner, **kw):
                if not self_inner.calls:                               # A's first read == A is mid-acquire
                    try:
                        PIPE.acquire_stage_sign_admit(**self._ak(transport=transport_b))
                        outcome["b_raised"] = False
                    except PilotPipelineError as exc:
                        outcome["b_raised"] = True
                        outcome["b_msg"] = str(exc)
                return super().rates_range(**kw)

        transport_a = _ReentrantTransport(server_identity=_probe()["server_identity"])
        r = PIPE.acquire_stage_sign_admit(**self._ak(transport=transport_a))
        self.assertTrue(r["read_performed"])                           # A completed
        self.assertEqual(len(transport_a.calls), 3)
        self.assertTrue(outcome.get("b_raised"))                       # B refused by the one-shot claim
        self.assertIn("one_shot", outcome.get("b_msg", ""))
        self.assertEqual(transport_b.calls, [])                        # B never read the broker

    # ---- task 2: verified admission binding ---------------------------------------------------
    def test_uninterrupted_full_run_admits_and_binding_holds(self):
        r = PIPE.acquire_stage_sign_admit(**self._ak())
        _root, sdirs = PIPE._staging_dirs(self.dest)
        rids = PIPE._release_ids()
        for slot in ("D", "H4", "M15"):
            self.assertTrue(r["releases"][slot]["admitted_this_run"])
            # the binding the reuse path re-establishes must hold on the freshly admitted release
            PIPE._verify_admission_binding(
                staging_dir=sdirs[slot], admitted_dir=Path(self.dest) / "admitted" / rids[slot],
                trust_store=self.store)

    def test_valid_resume_reuses_verified_admission_no_readmit(self):
        first = PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertEqual(len(self.transport.calls), 3)
        second = PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertFalse(second["read_performed"])
        self.assertEqual(len(self.transport.calls), 3)                 # complete staging -> no read
        for slot in ("D", "H4", "M15"):
            self.assertFalse(second["releases"][slot]["admitted_this_run"])  # reused, not re-admitted
        del first

    def test_mismatched_admission_rejected(self):
        PIPE.acquire_stage_sign_admit(**self._ak())
        rids = PIPE._release_ids()
        pq = Path(self.dest) / "admitted" / rids["D"] / "bars.parquet"
        pq.write_bytes(pq.read_bytes() + b"\x00")                      # tamper the admitted bytes only
        with self.assertRaises(PilotPipelineError) as cm:
            PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertIn("admit/reuse", str(cm.exception))
        self.assertEqual(len(self.transport.calls), 3)                 # no re-read

    def test_self_consistent_admission_hash_is_insufficient(self):
        # The crux of task 2: make the admitted parquet and its admission-manifest digest mutually
        # consistent (so a self-hash check would pass) but NOT the signed, trust-verified release. Rejected.
        PIPE.acquire_stage_sign_admit(**self._ak())
        rids = PIPE._release_ids()
        adir = Path(self.dest) / "admitted" / rids["H4"]
        tampered = b"not-the-signed-release"
        (adir / "bars.parquet").write_bytes(tampered)
        man = json.loads((adir / "admission_manifest.json").read_text(encoding="utf-8"))
        man["canonical_parquet"]["sha256"] = sha256_hex(tampered)      # self-consistent, but wrong release
        (adir / "admission_manifest.json").write_bytes(canonical_json_bytes(man))
        with self.assertRaises(PilotPipelineError) as cm:
            PIPE.acquire_stage_sign_admit(**self._ak())
        self.assertIn("binding mismatch", str(cm.exception))
        self.assertEqual(len(self.transport.calls), 3)

    def test_admission_reuse_requires_pinned_key(self):
        PIPE.acquire_stage_sign_admit(**self._ak())
        # Reuse with NO trust store: the binding cannot verify against the pinned operational key -> refuse.
        with self.assertRaises(PilotPipelineError) as cm:
            PIPE.acquire_stage_sign_admit(**self._ak(trust_store=None))
        self.assertIn("admit/reuse", str(cm.exception))
        self.assertEqual(len(self.transport.calls), 3)

    # ---- task 3: managed-signer handoff rehearsal (fields-in / envelope-out, disposable key) --
    def test_signer_handoff_fields_in_envelope_out_rehearsal(self):
        from backtests.management.commands.run_tim_is6_50_native_pilot import _subprocess_signer

        # A staged request.fields.json produced by the real stage path (no signer yet).
        PIPE.acquire_stage_sign_admit(**self._ak(sign_fields=None, do_sign=False, do_admit=False))
        _root, sdirs = PIPE._staging_dirs(self.dest)
        with open(sdirs["D"] / "request.fields.json", encoding="utf-8") as fh:
            fields = json.load(fh)

        # A disposable-key fake of the managed signer honouring the SAME contract wf_sign.ps1 satisfies:
        # read {fields}, emit the v3 envelope to {out}. The key exists only inside this subprocess; it is
        # the same DISPOSABLE key whose id the staging baked into the manifest, so the K-7 manifest<->
        # envelope identity bind can be verified too (never the real operational key).
        seed_hex = (b"\x22" * 32).hex()
        fake = self.root / "fake_managed_signer.py"
        header = "import argparse, json, sys, hashlib\nsys.path[:0] = [%r, %r]\n" % (
            REPO, os.path.join(REPO, "tools"))
        body = (
            "import tim_release_v3_operational_proof as P\n"
            "from research.market_data import tim_ed25519 as E\n"
            "class S:\n"
            "    def __init__(s, seed):\n"
            "        h = hashlib.sha512(seed).digest()\n"
            "        a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64\n"
            "        s._a = int.from_bytes(a, 'little'); s._p = h[32:]\n"
            "        s._A = E._encodepoint(E._scalarmult(E._B, s._a))\n"
            "    def public_key_raw(s): return s._A\n"
            "    def sign(s, m):\n"
            "        m = bytes(m)\n"
            "        r = int.from_bytes(hashlib.sha512(s._p + m).digest(), 'little') % E._L\n"
            "        rpt = E._encodepoint(E._scalarmult(E._B, r))\n"
            "        k = int.from_bytes(hashlib.sha512(rpt + s._A + m).digest(), 'little') % E._L\n"
            "        v = (r + k * s._a) % E._L\n"
            "        return rpt + v.to_bytes(32, 'little')\n"
            "ap = argparse.ArgumentParser()\n"
            "ap.add_argument('--seed'); ap.add_argument('--fields-file'); ap.add_argument('--out')\n"
            "ns = ap.parse_args()\n"
            "with open(ns.fields_file) as fh: fields = json.load(fh)\n"
            "env, _ = P.build_v3_envelope(S(bytes.fromhex(ns.seed)), fields)\n"
            "with open(ns.out, 'w') as fh: json.dump(env, fh)\n")
        fake.write_text(header + body, encoding="utf-8")

        template = " ".join([sys.executable, str(fake), "--seed", seed_hex,
                             "--fields-file", "{fields}", "--out", "{out}"])
        envelope = _subprocess_signer(template)(fields)

        # The handoff produced a structurally valid, operationally verifiable v3 envelope (including the
        # K-7 manifest<->envelope identity bind) against the pinned disposable key.
        import research.market_data.tim_release_signing_v3 as SIG
        SIG.validate_release_signature_v3(envelope)
        manifest_bytes = (sdirs["D"] / "manifest.json").read_bytes()
        res = SIG.verify_operational_release_signature_v3(
            envelope, manifest_bytes, trust_store=self.store,
            manifest=json.loads(manifest_bytes))
        self.assertTrue(res.ok, "rehearsed handoff envelope did not verify: %s" % res.reason)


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

    # ---- task 2 end-to-end: a tampered admission is refused on re-run (no second read) ---------
    def test_tampered_admission_refused_on_rerun(self):
        first = runner.run_native_pilot(**self._kwargs(idempotency_key="np-tamper"))
        self.assertEqual(len(self.transport.calls), 3)
        self.assertIsNotNone(first["study_id"])
        rids = PIPE._release_ids()
        pq = Path(self.dest) / "admitted" / rids["M15"] / "bars.parquet"
        pq.write_bytes(pq.read_bytes() + b"\x00")          # tamper the admitted bytes
        with self.assertRaises(PilotPipelineError) as cm:
            runner.run_native_pilot(**self._kwargs(idempotency_key="np-tamper"))
        self.assertIn("admit/reuse", str(cm.exception))
        self.assertEqual(len(self.transport.calls), 3)     # the broker was NOT re-read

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
