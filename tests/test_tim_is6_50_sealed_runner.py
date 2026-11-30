"""Synthetic end-to-end tests for the one-shot TIM IS6FX #50 sealed capture runner (GFX-TIM-IS6-50-SEAL,
ADR-0140). synthetic_test_only. No network / MT5 / broker / credential / live dependency: a FAKE bridge transport
and deterministic fabricated bars only.

Exercises the COMPLETE runner: happy-path seal + metadata-only output, write-once behaviour, identity mismatch,
an incomplete bar (cutoff beyond the completed-bar anchor), unexpected gaps (quarantine, nothing sealed), the
required binding confirmation, bounded-request enforcement, repo-external destination validation, and that the
live-bridge source is intentionally not implemented here.
"""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import config as CFG  # noqa: E402
from research.market_data import tim_is6_50_sealed_capture as C  # noqa: E402
from research.market_data import tim_is6_50_sealed_runner as R  # noqa: E402
from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402

OPEN = C.OPENING_START_UTC
CUTOFF = "2026-11-30T02:00:00Z"
ASOF = "2026-11-30T02:00:00Z"
START_MIN = R._em(OPEN)
CUTOFF_MIN = R._em(CUTOFF)
FORBIDDEN = ('"open"', '"high"', '"low"', '"close"', '"bars"', '"rows"', '"ndjson"', '"payload"', '"login"')


class _Bridge:
    """Minimal fake transport mirroring the bridge contract (identity echo + count/position pages)."""

    def __init__(self, bars_by_min, identity=None):
        self.bars = dict(bars_by_min)
        self.identity = identity or {"account_login": C.EXPECTED_LOGIN, "account_server": C.SERVER_IDENTITY,
                                     "trade_mode": 2}

    def account_snapshot(self):
        return {"ok": True, **self.identity}

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        asc = [self.bars[m] for m in sorted(self.bars)]
        hi = len(asc) - start_pos
        lo = max(0, hi - count)
        page = [dict(b) for b in asc[lo:hi]] if hi > 0 else []
        return {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(page), "data": page,
                **self.identity}


def _bars(minutes):
    return {m: R._synthetic_bar(m) for m in minutes}


def _run(transport, *, store, cal="24x7", cutoff=CUTOFF, asof=ASOF, binding=R.APPROVED_BINDING, **kw):
    pin, cid = R.build_synthetic_pin(cal)
    return R.run_oneshot(transport=transport, store=store, calendar_pin_store=pin, calendar_id=cid,
                         cutoff_utc=cutoff, as_of_utc=asof, code_commit="synthetic", confirm_binding=binding,
                         timeout_s=5.0, **kw)


class TestRunnerHappyPath(unittest.TestCase):
    def test_seals_and_output_is_metadata_only(self):
        st = S.InMemorySealedStore()
        out = _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=st)
        self.assertEqual(out["status"], "SEALED")
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertEqual(out["row_count"], 120)
        self.assertTrue(out["verify"]["verified"])
        blob = json.dumps(out)
        for bad in FORBIDDEN:
            self.assertNotIn(bad, blob, f"runner output leaked {bad}")

    def test_write_once_idempotent(self):
        st = S.InMemorySealedStore()
        o1 = _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=st)
        o2 = _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=st)
        self.assertEqual(o2["status"], "ALREADY_PRESENT")
        self.assertEqual(o1["content_sha256"], o2["content_sha256"])


class TestRunnerFailClosed(unittest.TestCase):
    def test_identity_mismatch_fails_closed(self):
        bad = _Bridge(_bars(range(START_MIN - 5, CUTOFF_MIN)),
                      identity={"account_login": "99999999", "account_server": C.SERVER_IDENTITY, "trade_mode": 2})
        with self.assertRaises(C.IdentityMismatchError):
            _run(bad, store=S.InMemorySealedStore())

    def test_incomplete_bar_cutoff_fails_closed(self):
        # as_of before the cutoff -> the cutoff would include an incomplete bar -> refused.
        with self.assertRaises(C.CutoffError):
            _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=S.InMemorySealedStore(),
                 asof="2026-11-30T01:30:00Z")

    def test_unexpected_gap_quarantines_nothing_sealed(self):
        mins = [m for m in range(START_MIN - 5, CUTOFF_MIN) if m != START_MIN + 60]  # drop an in-session minute
        st = S.InMemorySealedStore()
        with self.assertRaises(C.CoverageError):
            _run(_Bridge(_bars(mins)), store=st, cal="24x7")
        with self.assertRaises(S.SealedStoreError):
            st.read_receipt(artifact_key=C._artifact_key(START_MIN, CUTOFF_MIN))

    def test_binding_must_be_confirmed(self):
        with self.assertRaises(R.RunnerError):
            _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=S.InMemorySealedStore(),
                 binding="guvfx_account_50:00000000:Wrong-Server:EURUSD")

    def test_bounds_enforced(self):
        with self.assertRaises(C.CaptureError):
            _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=S.InMemorySealedStore(), page_rows=2000)
        with self.assertRaises(C.CaptureError):
            _run(R.SyntheticBridge(START_MIN, CUTOFF_MIN), store=S.InMemorySealedStore(), max_pages=100)


class TestRunnerDestinationAndSource(unittest.TestCase):
    def test_sealed_root_must_be_absolute_and_repo_external(self):
        with self.assertRaises(CFG.DataRootError):
            R._build_store("relative/not/absolute")
        with self.assertRaises(CFG.DataRootError):
            R._build_store(os.path.join(REPO_ROOT, "inside_repo"))

    def test_live_bridge_disabled_by_default(self):
        # live mode is now WIRED but disabled by default: without --activate-live-read it fails closed (rc=1),
        # makes no network call, and raises no traceback. (Full live-wiring coverage is in the dedicated suite.)
        err = io.StringIO()
        with redirect_stderr(err):
            rc = R.main(["--source", "live-bridge", "--cutoff-utc", CUTOFF, "--as-of-utc", ASOF,
                         "--sealed-root", "/tmp/unused", "--confirm-binding", R.APPROVED_BINDING,
                         "--code-commit", "x", "--timeout-s", "5"])
        self.assertEqual(rc, 1)
        self.assertIn("DISABLED by default", err.getvalue())

    def test_main_synthetic_end_to_end_filesystem(self):
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "sealed")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.main(["--source", "synthetic", "--cutoff-utc", CUTOFF, "--as-of-utc", ASOF,
                             "--sealed-root", root, "--confirm-binding", R.APPROVED_BINDING,
                             "--code-commit", "synthetic", "--timeout-s", "5", "--synthetic-calendar", "24x7"])
            self.assertEqual(rc, 0)
            printed = json.loads(buf.getvalue())
            self.assertTrue(printed["ok"])
            self.assertEqual(printed["receipt"]["coverage_verdict"], "COMPLETE")
            for bad in FORBIDDEN:
                self.assertNotIn(bad, buf.getvalue())


class TestRunnerMetadataOnlyStripper(unittest.TestCase):
    def test_strips_nested_forbidden_keys_keeps_benign(self):
        dirty = {"coverage": {"bars": [1, 2], "ok": 1, "open": 1.1},
                 "open": 1.1, "payload": "x", "rows": [1], "keep": {"close": 9, "fine": 2}}
        clean = R._metadata_only(dirty)
        blob = json.dumps(clean)
        for bad in ('"open"', '"bars"', '"payload"', '"rows"', '"close"'):
            self.assertNotIn(bad, blob)
        self.assertEqual(clean["coverage"]["ok"], 1)   # benign sibling of a stripped key survives at depth
        self.assertEqual(clean["keep"]["fine"], 2)


class TestRunnerMainErrorPath(unittest.TestCase):
    def _main_stderr(self, argv):
        import io
        from contextlib import redirect_stderr
        err = io.StringIO()
        with redirect_stderr(err):
            rc = R.main(argv)
        return rc, err.getvalue()

    def test_binding_mismatch_is_clean_json_on_stderr(self):
        with tempfile.TemporaryDirectory() as d:
            rc, err = self._main_stderr(
                ["--source", "synthetic", "--cutoff-utc", CUTOFF, "--as-of-utc", ASOF,
                 "--sealed-root", os.path.join(d, "s"), "--confirm-binding", "wrong:0:Bad:EURUSD",
                 "--code-commit", "x", "--timeout-s", "5"])
        self.assertEqual(rc, 1)
        payload = json.loads(err)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error_type"], "RunnerError")
        for bad in FORBIDDEN:
            self.assertNotIn(bad, err)

    def test_malformed_cutoff_is_caught_not_raised(self):
        with tempfile.TemporaryDirectory() as d:
            rc, err = self._main_stderr(
                ["--source", "synthetic", "--cutoff-utc", "2026-11-30T02:00:30Z", "--as-of-utc", ASOF,
                 "--sealed-root", os.path.join(d, "s"), "--confirm-binding", R.APPROVED_BINDING,
                 "--code-commit", "x", "--timeout-s", "5"])
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "CutoffError")

    def test_relative_sealed_root_is_caught_not_raised(self):
        rc, err = self._main_stderr(
            ["--source", "synthetic", "--cutoff-utc", CUTOFF, "--as-of-utc", ASOF,
             "--sealed-root", "relative/not/absolute", "--confirm-binding", R.APPROVED_BINDING,
             "--code-commit", "x", "--timeout-s", "5"])
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "DataRootError")


if __name__ == "__main__":
    unittest.main()
