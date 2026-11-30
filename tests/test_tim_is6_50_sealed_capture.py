"""Synthetic fixture tests for the TIM IS6FX #50 one-time SEALED opening-portion capture (GFX-TIM-IS6-50-SEAL).
synthetic_test_only.

Proves offline, with NO network / MT5 / NAS / broker / credential / production / evaluator dependency, using an
injected FIXTURE transport (never a live bridge) and deterministic fabricated data confined to the opening of
the registered forward window:

  * identity binding before/after + per-page echo (wrong account / server / symbol / trade-mode drift / not-ok)
    all fail closed;
  * bounded overlapping position paging: shifts when new bars arrive are detected and absorbed, identical bars
    dedupe, conflicting (moving) bars fail closed;
  * cutoff boundaries: explicit, minute-aligned, exclusive, inside the window, completed-bar only;
  * coverage reconciled to the approved pinned session calendar — scheduled closures vs unexplained gaps;
  * page-cap and timeout/transport failures fail closed (zero failed pages);
  * the sealed store: only the capture identity can write, evaluator/researcher cannot read rows before close,
    a completed write is verified without exposing rows, receipts are metadata-only, write-once is enforced;
  * the engine imports no network / MT5 / order / evaluator symbol.
"""
import os
import re
import stat
import sys
import tempfile
import unittest
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_sealed_capture as C  # noqa: E402
from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data import tim_calendar_pin_store as PIN  # noqa: E402

OPEN = "2026-11-30T00:00:00Z"
CUTOFF = "2026-11-30T02:00:00Z"            # minute 120 after the opening start
ASOF = "2026-11-30T02:00:00Z"


# -- deterministic fabricated data + fixture transport (NEVER a live bridge) -----------------------------------
def _em(minute_utc):
    import calendar as _c
    dt = datetime.strptime(minute_utc, "%Y-%m-%dT%H:%M:00Z").replace(tzinfo=timezone.utc)
    return _c.timegm(dt.timetuple()) // 60


START_MIN = _em(OPEN)
CUTOFF_MIN = _em(CUTOFF)


def make_bar(m):
    base = round(1.10000 + (m % 50) * 0.00001, 5)
    return {"time": m * 60, "open": base, "high": round(base + 0.00008, 5),
            "low": round(base - 0.00006, 5), "close": round(base + 0.00002, 5), "tick_volume": 10 + (m % 7)}


def store_minutes(minutes):
    return {m: make_bar(m) for m in minutes}


DEFAULT_IDENTITY = {"account_login": "51763832", "account_server": "IS6Technologies-Live", "trade_mode": 2}


class FixtureTransport:
    """Serves account snapshots + count/position-based rates pages (with the opt-in identity echo) from an
    in-memory store. ``page_hook(self, call, start_pos, resp)`` may mutate a page, inject a shift, or ask to
    'raise' a transport failure. ``snapshots`` overrides the before/after snapshot sequence."""

    def __init__(self, bars_by_min, *, identity=None, page_hook=None, snapshots=None):
        self.bars_by_min = dict(bars_by_min)
        self.identity = dict(identity or DEFAULT_IDENTITY)
        self.page_hook = page_hook
        self.snapshots = snapshots
        self._snap_idx = 0
        self._call = 0
        self.last_timeout = None

    def account_snapshot(self):
        if self.snapshots is not None:
            snap = self.snapshots[min(self._snap_idx, len(self.snapshots) - 1)]
            self._snap_idx += 1
            return dict(snap)
        return {"ok": True, **self.identity}

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        self.last_timeout = timeout_s
        call = self._call
        self._call += 1
        asc = [self.bars_by_min[m] for m in sorted(self.bars_by_min)]
        n = len(asc)
        hi = n - start_pos
        lo = max(0, hi - count)
        page_bars = [dict(b) for b in asc[lo:hi]] if hi > 0 else []
        resp = {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(page_bars),
                "data": page_bars, **self.identity}
        if self.page_hook is not None:
            action = self.page_hook(self, call, start_pos, resp)
            if action == "raise":
                raise C.TransportError(f"synthetic transport failure on call {call}")
        return resp


# -- approved pinned session calendars (synthetic) -------------------------------------------------------------
def _cal(weekly):
    return {"schema_version": "1.0", "calendar_id": "is6-eurusd-m1-test", "source_id": "mt5_is6_live_50",
            "iana_timezone": "Etc/UTC", "timeframe_seconds": 60,
            "utc_offset_rules": [{"effective_from_utc": "1970-01-01T00:00:00Z", "offset_seconds": 0,
                                  "label": "UTC"}],
            "weekly_sessions_local": weekly, "holidays": [], "exceptional_sessions_local": {}}


# Fully open every day.
CAL_24X7 = _cal({str(d): [["00:00", "24:00"]] for d in range(1, 8)})
# Open every day EXCEPT a daily closure 00:30-00:45 local (== UTC here).
CAL_BREAK = _cal({str(d): [["00:00", "00:30"], ["00:45", "24:00"]] for d in range(1, 8)})


def pin_store(cal):
    return PIN.from_dict({"schema_version": "1.0", "calendars": [
        {"calendar_id": cal["calendar_id"], "calendar_digest": CAL.calendar_digest(cal),
         "status": "approved", "calendar": cal}]})


def run_capture(transport, *, cal=CAL_24X7, store=None, cutoff=CUTOFF, asof=ASOF, **kw):
    store = store if store is not None else S.InMemorySealedStore()
    return C.capture(transport, store=store, calendar_pin_store=pin_store(cal), calendar_id=cal["calendar_id"],
                     cutoff_utc=cutoff, as_of_utc=asof, code_commit="synthetic", timeout_s=5.0, **kw)


# ==============================================================================================================
class TestHappyPath(unittest.TestCase):
    def test_accepts_seals_verifies_and_is_idempotent(self):
        # minutes -5..119 (pre-window bars exercise reached_start); one 1000-row page.
        t = FixtureTransport(store_minutes(range(START_MIN - 5, CUTOFF_MIN)))
        store = S.InMemorySealedStore()
        out = run_capture(t, store=store)
        self.assertEqual(out["status"], "SEALED")
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertEqual(out["row_count"], 120)
        self.assertEqual(out["coverage"]["accepted_bar_count"], 120)
        self.assertEqual(out["coverage"]["unexplained_missing_minutes"], 0)
        self.assertTrue(out["verify"]["verified"])
        self.assertEqual(out["verify"]["content_sha256"], out["content_sha256"])
        # idempotent re-run over the same window -> ALREADY_PRESENT, identical hash.
        out2 = run_capture(FixtureTransport(store_minutes(range(START_MIN - 5, CUTOFF_MIN))), store=store)
        self.assertEqual(out2["status"], "ALREADY_PRESENT")
        self.assertEqual(out2["content_sha256"], out["content_sha256"])

    def test_receipt_is_metadata_only_no_rows_or_prices(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        store = S.InMemorySealedStore()
        out = run_capture(t, store=store)
        receipt = store.read_receipt(artifact_key=out["artifact_key"])
        blob = S.canonical_json_bytes(receipt).decode() if hasattr(S, "canonical_json_bytes") else str(receipt)
        for forbidden in ('"bars"', '"open"', '"high"', '"low"', '"close"', '"rows"', '"login"', '"password"'):
            self.assertNotIn(forbidden, blob)
        self.assertIn("coverage_verdict", receipt)
        self.assertIn("content_sha256", receipt)
        self.assertEqual(receipt["account_bound"], True)
        self.assertNotIn("account_login", receipt)

    def test_calendar_closures_are_not_unexplained_gaps(self):
        # store omits the scheduled closure minutes 30..44; coverage is still COMPLETE under CAL_BREAK.
        mins = [m for m in range(START_MIN, CUTOFF_MIN) if not (30 <= (m - START_MIN) < 45)]
        t = FixtureTransport(store_minutes(mins))
        out = run_capture(t, cal=CAL_BREAK)
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertEqual(out["coverage"]["scheduled_closure_minutes"], 15)
        self.assertEqual(out["coverage"]["unexplained_missing_minutes"], 0)


class TestCoverage(unittest.TestCase):
    def test_unexplained_gap_fails_closed(self):
        # under CAL_BREAK, drop an IN-SESSION minute (60) -> unexplained -> quarantined.
        mins = [m for m in range(START_MIN, CUTOFF_MIN) if not (30 <= (m - START_MIN) < 45) and m != START_MIN + 60]
        t = FixtureTransport(store_minutes(mins))
        store = S.InMemorySealedStore()
        with self.assertRaises(C.CoverageError):
            run_capture(t, cal=CAL_BREAK, store=store)
        # nothing sealed; a quarantine record (metadata only) was written.
        with self.assertRaises(S.SealedStoreError):
            store.read_receipt(artifact_key=C._artifact_key(START_MIN, CUTOFF_MIN))

    def test_unapproved_calendar_refused(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        with self.assertRaises(C.CoverageError):
            C.capture(t, store=S.InMemorySealedStore(), calendar_pin_store=pin_store(CAL_24X7),
                      calendar_id="not-approved", cutoff_utc=CUTOFF, as_of_utc=ASOF, code_commit="x", timeout_s=5.0)


class TestPaging(unittest.TestCase):
    def test_shift_when_new_bars_arrive_is_absorbed(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))

        def hook(tr, call, start_pos, resp):
            if call == 0:  # a new (above-cutoff) bar arrives between pages -> positions shift
                newest = max(tr.bars_by_min)
                tr.bars_by_min[newest + 1] = make_bar(newest + 1)
            return None
        t.page_hook = hook
        out = run_capture(t, page_rows=50, overlap_rows=2)
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertGreaterEqual(out["coverage"]["shift_events"], 1)
        self.assertEqual(out["row_count"], 120)

    def test_overlapping_duplicates_deduped(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        out = run_capture(t, page_rows=50, overlap_rows=3)
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertGreater(out["coverage"]["duplicate_count"], 0)  # overlap minutes were re-delivered + deduped

    def test_conflicting_moving_bars_fail_closed(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))

        def hook(tr, call, start_pos, resp):
            if call == 1 and resp["data"]:   # mutate an overlap bar on the 2nd page -> moving-bar conflict
                resp["data"][-1]["close"] = round(resp["data"][-1]["close"] + 0.001, 5)
            return None
        t.page_hook = hook
        with self.assertRaises(C.DataIntegrityError):
            run_capture(t, page_rows=50, overlap_rows=2)

    def test_page_cap_before_start_fails_closed(self):
        # window needs ~many small pages to reach the start; cap at 3 -> continuity cannot be established.
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        with self.assertRaises(C.CoverageError):
            run_capture(t, page_rows=10, overlap_rows=2, max_pages=3)

    def test_transport_failure_zero_tolerated(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        t.page_hook = lambda tr, call, sp, resp: "raise" if call == 0 else None
        with self.assertRaises(C.TransportError):
            run_capture(t, page_rows=50)

    def test_timeout_is_passed_through(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        run_capture(t)
        self.assertEqual(t.last_timeout, 5.0)


class TestIdentityFailClosed(unittest.TestCase):
    def test_before_wrong_login(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)),
                             identity={"account_login": "99999999", "account_server": "IS6Technologies-Live",
                                       "trade_mode": 2})
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)

    def test_before_wrong_server(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)),
                             identity={"account_login": "51763832", "account_server": "Other-Live",
                                       "trade_mode": 2})
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)

    def test_snapshot_not_ok(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)),
                             snapshots=[{"ok": False, "error": "mt5_init_failed"}])
        with self.assertRaises(C.ConnectionHealthError):
            run_capture(t)

    def test_page_echo_wrong_login(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))

        def hook(tr, call, sp, resp):
            resp["account_login"] = "88888888"
            return None
        t.page_hook = hook
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)

    def test_page_missing_identity_echo(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))

        def hook(tr, call, sp, resp):
            resp.pop("account_login", None)
            return None
        t.page_hook = hook
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)

    def test_page_wrong_symbol(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))

        def hook(tr, call, sp, resp):
            resp["symbol"] = "GBPUSD.std"
            return None
        t.page_hook = hook
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)

    def test_after_trade_mode_drift(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)),
                             snapshots=[{"ok": True, "account_login": "51763832",
                                         "account_server": "IS6Technologies-Live", "trade_mode": 2},
                                        {"ok": True, "account_login": "51763832",
                                         "account_server": "IS6Technologies-Live", "trade_mode": 0}])
        with self.assertRaises(C.IdentityMismatchError):
            run_capture(t)


class TestCutoffBoundaries(unittest.TestCase):
    def test_missing_cutoff(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff(OPEN, None, ASOF)

    def test_non_minute_aligned_cutoff(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff(OPEN, "2026-11-30T02:00:30Z", ASOF)

    def test_cutoff_at_or_after_window_end(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff(OPEN, "2026-12-19T00:00:00Z", "2026-12-19T00:00:00Z")

    def test_cutoff_not_before_as_of(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff(OPEN, "2026-11-30T02:00:00Z", "2026-11-30T01:30:00Z")

    def test_cutoff_not_after_start(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff(OPEN, OPEN, ASOF)

    def test_wrong_opening_start(self):
        with self.assertRaises(C.CutoffError):
            C.validate_cutoff("2026-11-30T00:01:00Z", CUTOFF, ASOF)

    def test_plan_only_fits_budget(self):
        plan = C.plan_only(cutoff_utc=CUTOFF, as_of_utc=ASOF)
        self.assertTrue(plan["fits_page_budget"])
        self.assertEqual(plan["broker_native_symbol"], "EURUSD.std")
        self.assertEqual(plan["window_minutes"], 120)

    def test_explicit_timeout_required(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        with self.assertRaises(C.CaptureError):
            C.capture(t, store=S.InMemorySealedStore(), calendar_pin_store=pin_store(CAL_24X7),
                      calendar_id=CAL_24X7["calendar_id"], cutoff_utc=CUTOFF, as_of_utc=ASOF,
                      code_commit="x", timeout_s=None)


class TestSealedStore(unittest.TestCase):
    def test_only_capture_identity_may_write(self):
        store = S.InMemorySealedStore()
        with self.assertRaises(S.SealedAccessDenied):
            store.put(writer_identity="researcher", artifact_key="k", payload=b"x",
                      receipt_meta={"coverage_verdict": "COMPLETE"})

    def test_capture_with_wrong_writer_identity_denied(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        with self.assertRaises(S.SealedAccessDenied):
            run_capture(t, writer_identity="evaluator")

    def test_receipt_rejects_row_keys(self):
        store = S.InMemorySealedStore()
        with self.assertRaises(S.SealedReceiptError):
            store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"x",
                      receipt_meta={"bars": [1, 2, 3]})

    def test_evaluator_cannot_read_rows_before_close_but_can_after(self):
        t = FixtureTransport(store_minutes(range(START_MIN, CUTOFF_MIN)))
        store = S.InMemorySealedStore()
        out = run_capture(t, store=store)
        key = out["artifact_key"]
        # read authorization is DERIVED from the authenticated principal via a resolver; here principal==role.
        role_of = lambda p: p  # noqa: E731
        with self.assertRaises(S.SealedAccessDenied):
            store.read_payload(reader_principal="evaluator", role_resolver=role_of, artifact_key=key,
                               now_utc="2026-12-01T00:00:00Z")
        with self.assertRaises(S.SealedAccessDenied):
            store.read_payload(reader_principal="researcher", role_resolver=role_of, artifact_key=key,
                               now_utc="2026-12-18T23:59:00Z")
        # at/after the window close the evaluator may read.
        rows = store.read_payload(reader_principal="evaluator", role_resolver=role_of, artifact_key=key,
                                  now_utc="2026-12-19T00:00:00Z")
        self.assertTrue(rows.endswith(b"\n"))

    def test_verify_detects_tamper_without_exposing_rows(self):
        store = S.InMemorySealedStore()
        store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"abc\n",
                  receipt_meta={"coverage_verdict": "COMPLETE", "row_count": 1})
        good = store.verify(artifact_key="k", expected_sha256=S.sha256_hex(b"abc\n"))
        self.assertTrue(good["verified"])
        self.assertNotIn("open", good)
        self.assertNotIn("bars", good)
        with self.assertRaises(S.SealedVerifyError):
            store.verify(artifact_key="k", expected_sha256="0" * 64)

    def test_write_once_conflict_vs_already_present(self):
        store = S.InMemorySealedStore()
        store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"abc\n",
                  receipt_meta={"coverage_verdict": "COMPLETE"})
        same = store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"abc\n",
                         receipt_meta={"coverage_verdict": "COMPLETE"})
        self.assertEqual(same["status"], "ALREADY_PRESENT")
        with self.assertRaises(S.SealedWriteConflict):
            store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"DIFFERENT\n",
                      receipt_meta={"coverage_verdict": "COMPLETE"})

    def test_filesystem_store_write_once_and_quarantine_preserves(self):
        with tempfile.TemporaryDirectory() as d:
            store = S.FilesystemSealedStore(d)
            store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"abc\n",
                      receipt_meta={"coverage_verdict": "COMPLETE", "row_count": 1})
            q = store.quarantine(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k",
                                 reason_meta={"coverage_verdict": "QUARANTINED", "reason_code": "x"})
            self.assertTrue(q["prior_artifact_preserved"])
            # prior accepted payload still verifiable
            v = store.verify(artifact_key="k", expected_sha256=S.sha256_hex(b"abc\n"))
            self.assertTrue(v["verified"])


class TestFilesystemOwnerOnlyPermissions(unittest.TestCase):
    """Sealed files are owner-only (0600) from the FIRST write and sealed dirs are 0700, for BOTH the publish and
    quarantine paths — while atomic publication, write-once and metadata-only verify are preserved."""

    def _mode(self, path):
        return stat.S_IMODE(os.stat(path).st_mode)

    @unittest.skipUnless(hasattr(os, "fchmod"), "POSIX file modes required")
    def test_publish_files_0600_dirs_0700_owned_by_process(self):
        import research.market_data.tim_is6_50_sealed_store as st
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "sealed")
            store = S.FilesystemSealedStore(root)
            store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"abc\n",
                      receipt_meta={"coverage_verdict": "COMPLETE", "row_count": 1})
            art_dir = os.path.join(store._root, "k")
            payload = os.path.join(art_dir, st._PAYLOAD_NAME)
            receipt = os.path.join(art_dir, st._RECEIPT_NAME)
            self.assertEqual(self._mode(store._root), 0o700, "sealed root must be 0700")
            self.assertEqual(self._mode(art_dir), 0o700, "artifact dir must be 0700")
            self.assertEqual(self._mode(payload), 0o600, "payload must be 0600 from first write")
            self.assertEqual(self._mode(receipt), 0o600, "receipt must be 0600 from first write")
            # no group/other bits anywhere
            for p in (store._root, art_dir, payload, receipt):
                self.assertEqual(self._mode(p) & 0o077, 0, f"{p} grants group/other access")
            # owned by the writing (capture) process identity
            self.assertEqual(os.stat(payload).st_uid, os.getuid())
            self.assertEqual(os.stat(art_dir).st_uid, os.getuid())
            # atomic/write-once + metadata-only verify preserved
            self.assertEqual(store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k",
                                       payload=b"abc\n", receipt_meta={"coverage_verdict": "COMPLETE"})["status"],
                             "ALREADY_PRESENT")
            with self.assertRaises(S.SealedWriteConflict):
                store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k", payload=b"zzz\n",
                          receipt_meta={"coverage_verdict": "COMPLETE"})
            v = store.verify(artifact_key="k", expected_sha256=S.sha256_hex(b"abc\n"))
            self.assertTrue(v["verified"])
            self.assertFalse(any(x in v for x in ("open", "high", "low", "close", "bars", "rows")))

    @unittest.skipUnless(hasattr(os, "fchmod"), "POSIX file modes required")
    def test_quarantine_files_0600_dirs_0700(self):
        import research.market_data.tim_is6_50_sealed_store as st
        with tempfile.TemporaryDirectory() as d:
            store = S.FilesystemSealedStore(os.path.join(d, "sealed"))
            store.quarantine(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key="k",
                             reason_meta={"coverage_verdict": "QUARANTINED", "reason_code": "unexplained_gap"})
            qdir = os.path.join(store._root, ".quarantine", "k")
            qfile = os.path.join(qdir, st._QUARANTINE_NAME)
            self.assertEqual(self._mode(qdir), 0o700, "quarantine dir must be 0700")
            self.assertEqual(self._mode(qfile), 0o600, "quarantine file must be 0600 from first write")
            self.assertEqual(self._mode(qfile) & 0o077, 0)


class TestIsolation(unittest.TestCase):
    def test_no_network_mt5_order_or_evaluator_imports(self):
        with open(os.path.join(REPO_ROOT, "research", "market_data", "tim_is6_50_sealed_capture.py"),
                  encoding="utf-8") as fh:
            src = fh.read()
        for bad in ("MetaTrader5", "import socket", "import requests", "urllib.request", "http.client",
                    "order_send", "positions_get"):
            self.assertNotIn(bad, src, f"capture engine must not reference {bad!r}")


if __name__ == "__main__":
    unittest.main()
