"""READ-ONLY IS6FX #50 M1-rates acquisition engine tests (GFX-TIM-IS6-50-ACQ). synthetic_test_only.

Proves offline, with NO network / MT5 / NAS / broker / credential / production dependency, using an
injected FIXTURE reader (never a live broker) and deterministic fabricated data confined to a PAST window
(the registered prospective forward window 2026-11-30..2026-12-19 never appears here):

  * happy path accepts, lands immutable raw NDJSON (builder ``_ndjson`` format), advances a valid
    acquisition watermark, records before/after monitoring, and re-runs idempotently;
  * identity mismatch (wrong account / server / symbol) — in the probe AND in a page response — fails
    closed and lands nothing but a quarantine record;
  * duplicate bars across overlapping pages are deduped idempotently; CONFLICTING (moving) bars fail closed;
  * a missing page is a bounded recorded incident; exceeding the bound aborts;
  * insufficient coverage aborts (no watermark);
  * completed-bar anchoring drops the in-progress bar and a not-yet-closed window is refused;
  * the leakage barrier refuses a forward-window range unless explicitly authorized;
  * a prohibited credential/account key triggers a fail-closed security stop (body not persisted);
  * the engine imports no network/MT5/execution/order-path symbol.
"""
import os
import re
import socket
import sys
import tempfile
import unittest
from datetime import datetime, timezone

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_acquisition as A  # noqa: E402
from research.market_data import tim_contracts as T  # noqa: E402
from research.market_data.agent_client import network_blocked  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex, strict_json_loads  # noqa: E402

SYNTH = "SYNTHETIC_TEST_ONLY_FABRICATED_NO_PRODUCTION_DATA"


# --------------------------------------------------------------------------------------------------
# deterministic fabricated data + a fixture reader (NEVER a live broker)
# --------------------------------------------------------------------------------------------------
def _epoch_min(minute_utc):
    dt = datetime.strptime(minute_utc, "%Y-%m-%dT%H:%M:00Z").replace(tzinfo=timezone.utc)
    import calendar
    return calendar.timegm(dt.timetuple()) // 60


def _min_iso(m):
    return datetime.fromtimestamp(m * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:00Z")


def _sec_iso(s):
    return datetime.fromtimestamp(s, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_bar(m):
    base = 1.10000 + (m % 50) * 0.00001
    return {"event_start_utc": _min_iso(m), "event_end_utc": _min_iso(m + 1),
            "open": round(base, 5), "high": round(base + 0.00008, 5), "low": round(base - 0.00006, 5),
            "close": round(base + 0.00002, 5), "volume": 10 + (m % 7)}


def make_bars_by_min(start_min, count):
    return {m: make_bar(m) for m in range(start_min, start_min + count)}


def _rb(path):
    with open(path, "rb") as fh:
        return fh.read()


def default_probe(**overrides):
    p = {"source_id": A.SOURCE_ID, "account_scope": A.ACCOUNT_SCOPE, "server_identity": A.SERVER_IDENTITY,
         "broker_native_symbol": A.BROKER_NATIVE_SYMBOL, "canonical_symbol": A.CANONICAL_SYMBOL,
         "account_type": "live", "terminal_build": "4260", "connected": True, "symbol_present": True,
         "observed_at_utc": "2026-09-30T00:00:00Z"}
    p.update(overrides)
    return p


class FixtureReader:
    """Serves v2 ``copy_rates_range`` pages from an in-memory fabricated store. ``page_hook`` lets a test
    mutate a page (conflict, duplicate, empty, wrong identity, prohibited key) or simulate a failed page.
    ``probes`` is the sequence returned by successive probe_identity() calls (before, then after)."""

    def __init__(self, bars_by_min, *, probes=None, page_hook=None, avail_delay_s=120, obs_delay_s=180):
        self.bars_by_min = bars_by_min
        self.probes = probes if probes is not None else [default_probe()]
        self.page_hook = page_hook
        self.avail_delay_s = avail_delay_s
        self.obs_delay_s = obs_delay_s
        self._probe_idx = 0
        self._call = 0

    def probe_identity(self):
        probe = self.probes[min(self._probe_idx, len(self.probes) - 1)]
        self._probe_idx += 1
        return canonical_json_bytes(probe)

    def export_rates(self, request_bytes):
        req = strict_json_loads(request_bytes)
        start, end = _epoch_min(req["range_start_utc"]), _epoch_min(req["range_end_utc"])
        bars = [self.bars_by_min[m] for m in range(start, end) if m in self.bars_by_min]
        resp = {"schema_version": "2.0", "request_id": req["request_id"], "source_id": A.SOURCE_ID,
                "account_scope": A.ACCOUNT_SCOPE, "canonical_symbol": A.CANONICAL_SYMBOL,
                "broker_native_symbol": A.BROKER_NATIVE_SYMBOL, "timeframe": "M1",
                "representation": "bid_ohlc", "price_basis": "bid", "provenance": "NATIVE",
                "range_start_utc": req["range_start_utc"], "range_end_utc": req["range_end_utc"],
                "range_semantics": "[start,end)", "source_timezone": "Etc/UTC",
                "source_available_at_utc": _sec_iso(end * 60 + self.avail_delay_s),
                "collector_observed_at_utc": _sec_iso(end * 60 + self.obs_delay_s),
                "bar_count": len(bars), "bars": bars,
                "raw_object_sha256": sha256_hex(canonical_json_bytes(bars)) if bars else "a" * 64,
                "limitations": [SYNTH]}
        call = self._call
        self._call += 1
        if self.page_hook is not None:
            action = self.page_hook(call, start, end, resp)
            if action == "raise":
                raise A.ReaderError(f"synthetic transport failure on page call {call}")
            if action is not None:
                resp = action
        return canonical_json_bytes(resp)


# A short PAST window (well before the 2026-11-30 leakage barrier) used by most tests.
PAST_START = "2026-09-07T00:00:00Z"


def _window(count):
    sm = _epoch_min(PAST_START)
    return _min_iso(sm), _min_iso(sm + count), sm


def _run(bars_by_min, start, end, *, as_of=None, out_root=None, **kw):
    if as_of is None:
        as_of = _sec_iso(_epoch_min(end) * 60 + 300)
    kw.setdefault("code_commit", "test-commit")
    kw.setdefault("chunk_minutes", 1440)
    reader = kw.pop("reader", None) or FixtureReader(bars_by_min, probes=kw.pop("probes", None),
                                                     page_hook=kw.pop("page_hook", None))
    return A.acquire(reader, range_start_utc=start, range_end_utc=end, as_of_utc=as_of,
                     out_root=out_root, **kw)


class _Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="is6acq-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))

    def _qdirs(self):
        root = os.path.join(self.tmp, "quarantine")
        hits = []
        for dp, _dn, fn in os.walk(root):
            if "monitoring.json" in fn:
                hits.append(dp)
        return hits

    def _no_watermark_anywhere(self):
        for dp, _dn, fn in os.walk(self.tmp):
            if "watermark.json" in fn:
                return False
        return True


# --------------------------------------------------------------------------------------------------
class TestHappyPath(_Base):
    def test_accepts_lands_and_is_idempotent(self):
        count = 15000  # 10 full days (1440) + 1 day of 600 -> meets 15000 / 10 days / 600-per-day
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)
        out = _run(bars, start, end, out_root=self.tmp)
        self.assertEqual(out["status"], "ACCEPTED")
        self.assertEqual(out["row_count"], count)
        self.assertEqual(out["watermark_event_end_utc"], end)
        T.validate_acquisition_watermark(out["watermark"])
        self.assertEqual(out["watermark"]["last_raw_object_sha256"], out["content_sha256"])
        self.assertGreaterEqual(out["coverage"]["trading_days_meeting_min"], 10)
        # Files landed immutably.
        d = out["accepted_dir"]
        for name in ("eurusd_m1.raw.ndjson", "watermark.json", "acquisition_receipt.json",
                     "monitoring.json", "probe.before.json", "probe.after.json"):
            self.assertTrue(os.path.isfile(os.path.join(d, name)), name)
        # Monitoring recorded before + after identity checks.
        mon = strict_json_loads(_rb(os.path.join(d, "monitoring.json")))
        self.assertEqual(mon["verdict"], "ACCEPTED")
        self.assertEqual([c["phase"] for c in mon["checks"]], ["before", "after"])
        # Idempotent re-run over the same window -> ALREADY_PRESENT, byte-identical raw.
        out2 = _run(bars, start, end, out_root=self.tmp)
        self.assertEqual(out2["status"], "ALREADY_PRESENT")
        self.assertEqual(out2["content_sha256"], out["content_sha256"])

    def test_raw_ndjson_matches_builder_format(self):
        count = 15000
        start, end, sm = _window(count)
        out = _run(make_bars_by_min(sm, count), start, end, out_root=self.tmp)
        raw = _rb(os.path.join(out["accepted_dir"], "eurusd_m1.raw.ndjson"))
        lines = raw.split(b"\n")
        self.assertEqual(lines[-1], b"")  # trailing newline, like the builder
        first = strict_json_loads(lines[0])
        self.assertEqual(set(first), {"open", "high", "low", "close", "event_start_utc",
                                      "event_end_utc", "tick_volume", "quality_flags"})
        # Canonical sorted-key, compact encoding (identical to builder _ndjson -> canonical_json_bytes).
        self.assertEqual(lines[0], canonical_json_bytes(first))
        # OHLC are DECIMAL(38,18) fixed-point decimal strings (18 fractional digits).
        for k in ("open", "high", "low", "close"):
            self.assertRegex(first[k], r"^\d+\.\d{18}$")
        self.assertIsInstance(first["tick_volume"], int)
        self.assertIsInstance(first["quality_flags"], int)
        # Exact value match for a known clean quote.
        self.assertEqual(A.canonical_price(1.12195), "1.121950000000000000")
        self.assertEqual(A.canonical_price(1.1), "1.100000000000000000")


# --------------------------------------------------------------------------------------------------
class TestIdentityFailClosed(_Base):
    def _small(self):
        count = 60
        start, end, sm = _window(count)
        return make_bars_by_min(sm, count), start, end

    def test_probe_wrong_server_fails_closed(self):
        bars, start, end = self._small()
        reader = FixtureReader(bars, probes=[default_probe(server_identity="OtherBroker-Live")])
        with self.assertRaises(A.IdentityMismatchError):
            A.acquire(reader, range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=30, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)
        self.assertTrue(self._no_watermark_anywhere())
        self.assertTrue(any("identity_before" in d for d in self._qdirs()))

    def test_probe_wrong_account_fails_closed(self):
        bars, start, end = self._small()
        reader = FixtureReader(bars, probes=[default_probe(account_scope="guvfx_account_99")])
        with self.assertRaises(A.IdentityMismatchError):
            A.acquire(reader, range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=30, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)
        self.assertTrue(self._no_watermark_anywhere())

    def test_probe_disconnected_fails_closed(self):
        bars, start, end = self._small()
        reader = FixtureReader(bars, probes=[default_probe(connected=False)])
        with self.assertRaises(A.ConnectionHealthError):
            A.acquire(reader, range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=30, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)

    def test_response_wrong_source_fails_closed(self):
        bars, start, end = self._small()

        def hook(call, s, e, resp):
            resp = dict(resp); resp["source_id"] = "mt5_is6_live_99"
            return resp

        with self.assertRaises(A.IdentityMismatchError):
            A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=30, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)
        self.assertTrue(self._no_watermark_anywhere())
        self.assertTrue(any("identity_mismatch" in d for d in self._qdirs()))

    def test_probe_after_switches_account_fails_closed(self):
        bars, start, end = self._small()
        probes = [default_probe(), default_probe(account_scope="guvfx_account_99")]
        with self.assertRaises(A.IdentityMismatchError):
            A.acquire(FixtureReader(bars, probes=probes), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=30, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)
        self.assertTrue(self._no_watermark_anywhere())


# --------------------------------------------------------------------------------------------------
class TestPagingIntegrity(_Base):
    def _opts(self, **kw):
        base = {"out_root": self.tmp, "code_commit": "c", "chunk_minutes": 20, "min_total_bars": 10,
                "min_trading_days": 1, "min_bars_per_day": 5}
        base.update(kw)
        return base

    def test_overlapping_boundary_bars_deduped(self):
        # Adjacent pages overlap by one boundary minute (DEFAULT_OVERLAP_MINUTES); identical boundary bars
        # are deduped idempotently back to the true count.
        count = 60
        start, end, sm = _window(count)
        out = A.acquire(FixtureReader(make_bars_by_min(sm, count)), range_start_utc=start,
                        range_end_utc=end, as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), **self._opts())
        self.assertEqual(out["status"], "ACCEPTED")
        self.assertEqual(out["row_count"], count)            # deduped back to the true count
        self.assertEqual(out["coverage"]["duplicate_count"], out["receipt"]["page_count"] - 1)
        self.assertEqual(out["receipt"]["page_count"], 3)

    def test_conflicting_moving_bars_fail_closed(self):
        # The shared boundary minute is delivered with a DIFFERENT (but OHLC-valid) value in one page.
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            if call == 0:                       # page 0's last bar is the overlap minute (sm+chunk)
                resp = dict(resp)
                new_bars = [dict(b) for b in resp["bars"]]
                new_bars[-1]["close"] = new_bars[-1]["low"]   # valid OHLC, differs from the clean copy
                resp["bars"] = new_bars
            return resp

        with self.assertRaises(A.DataIntegrityError):
            A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), **self._opts())
        self.assertTrue(self._no_watermark_anywhere())
        self.assertTrue(any("bar_conflict" in d for d in self._qdirs()))

    def test_response_range_mismatch_fails_closed(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            if call == 1:
                resp = dict(resp); resp["range_start_utc"] = _min_iso(s - 1)  # not the requested page
            return resp

        with self.assertRaises(A.DataIntegrityError):
            A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), **self._opts())

    def test_missing_page_is_bounded_incident(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            return "raise" if call == 1 else None   # middle page transport failure

        # Tolerated when within the bound (min_total/days loosened so the remaining bars still pass).
        out = A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                        as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300),
                        **self._opts(max_failed_pages=1, min_total_bars=30, min_bars_per_day=5))
        self.assertEqual(out["status"], "ACCEPTED")
        self.assertEqual(len(out["monitoring"]["page_incidents"]), 1)

    def test_missing_page_exceeding_bound_aborts(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            return "raise" if call in (1, 2) else None

        with self.assertRaises(A.ReaderError):
            A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300),
                      **self._opts(max_failed_pages=1, min_total_bars=10))
        self.assertTrue(self._no_watermark_anywhere())

    def test_empty_page_records_gap(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            if call == 1:
                resp = dict(resp); resp["bars"] = []; resp["bar_count"] = 0; resp["raw_object_sha256"] = "a" * 64
            return resp

        out = A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                        as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300),
                        **self._opts(min_total_bars=30))
        self.assertEqual(out["status"], "ACCEPTED")
        self.assertLess(out["row_count"], count)               # the empty page left an internal gap
        self.assertGreater(out["coverage"]["internal_missing_minutes"], 0)


# --------------------------------------------------------------------------------------------------
class TestCoverage(_Base):
    def test_insufficient_coverage_aborts(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)
        with self.assertRaises(A.CoverageError):
            A.acquire(FixtureReader(bars), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=20, min_total_bars=15000, min_trading_days=10,
                      min_bars_per_day=600)
        self.assertTrue(self._no_watermark_anywhere())
        self.assertTrue(any("insufficient_coverage" in d for d in self._qdirs()))


# --------------------------------------------------------------------------------------------------
class TestAnchorAndWindow(_Base):
    def test_completed_bar_anchor_clamps_in_progress(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)
        reader = FixtureReader(bars, avail_delay_s=10, obs_delay_s=30)
        # as_of floors to minute sm+50 -> only bars with event_end <= sm+50 are completed.
        as_of = _sec_iso((sm + 50) * 60 + 37)
        out = A.acquire(reader, range_start_utc=start, range_end_utc=end, as_of_utc=as_of,
                        out_root=self.tmp, code_commit="c", chunk_minutes=20, min_total_bars=10,
                        min_trading_days=1, min_bars_per_day=5)
        self.assertEqual(out["row_count"], 50)
        self.assertEqual(out["watermark_event_end_utc"], _min_iso(sm + 50))

    def test_window_not_closed_refused(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)
        with self.assertRaises(A.WindowNotClosedError):
            A.acquire(FixtureReader(bars), range_start_utc=start, range_end_utc=end,
                      as_of_utc=start, out_root=self.tmp, code_commit="c", chunk_minutes=20,
                      min_total_bars=10, min_trading_days=1, min_bars_per_day=5)


# --------------------------------------------------------------------------------------------------
class TestLeakageBarrier(_Base):
    def test_forward_window_refused_without_authorization(self):
        # The barrier fires BEFORE any reader call, so no forward-window data is ever generated/landed.
        start, end = "2026-12-01T00:00:00Z", "2026-12-01T02:00:00Z"   # inside the forward window
        with self.assertRaises(A.LeakageBarrierError):
            A.acquire(FixtureReader({}), range_start_utc=start, range_end_utc=end,
                      as_of_utc="2026-12-20T00:00:00Z", out_root=self.tmp, code_commit="c",
                      chunk_minutes=60, min_total_bars=10, min_trading_days=1, min_bars_per_day=5)
        with self.assertRaises(A.LeakageBarrierError):
            A.plan_only(range_start_utc=start, range_end_utc=end, as_of_utc="2026-12-20T00:00:00Z")

    def test_authorized_forward_window_requires_closed(self):
        start, end = "2026-12-01T00:00:00Z", "2026-12-01T02:00:00Z"
        with self.assertRaises(A.WindowNotClosedError):   # authorized but window not yet closed
            A.acquire(FixtureReader({}), range_start_utc=start, range_end_utc=end,
                      as_of_utc="2026-12-01T03:00:00Z", out_root=self.tmp, code_commit="c",
                      chunk_minutes=60, min_total_bars=10, min_trading_days=1, min_bars_per_day=5,
                      authorize_forward_window=True)


# --------------------------------------------------------------------------------------------------
class TestSecurityStop(_Base):
    def test_prohibited_key_in_response_not_persisted(self):
        count = 60
        start, end, sm = _window(count)
        bars = make_bars_by_min(sm, count)

        def hook(call, s, e, resp):
            resp = dict(resp); resp["login"] = "123456"   # a prohibited credential/account key
            return resp

        with self.assertRaises(A.SecurityStopError):
            A.acquire(FixtureReader(bars, page_hook=hook), range_start_utc=start, range_end_utc=end,
                      as_of_utc=_sec_iso(_epoch_min(end) * 60 + 300), out_root=self.tmp,
                      code_commit="c", chunk_minutes=20, min_total_bars=10, min_trading_days=1,
                      min_bars_per_day=5)
        # The offending body is not persisted: no response.json, no 'login' anywhere under the root.
        for dp, _dn, fn in os.walk(self.tmp):
            for name in fn:
                if name.endswith(".json"):
                    self.assertNotIn(b'"login"', _rb(os.path.join(dp, name)))


# --------------------------------------------------------------------------------------------------
class TestPlanOnly(unittest.TestCase):
    def test_offline_plan(self):
        plan = A.plan_only(range_start_utc=PAST_START, range_end_utc="2026-09-08T00:00:00Z",
                           as_of_utc="2026-09-08T00:05:00Z", chunk_minutes=1440)
        self.assertEqual(plan["source_id"], A.SOURCE_ID)
        self.assertEqual(plan["server_identity"], A.SERVER_IDENTITY)
        self.assertEqual(plan["page_count"], 1)
        self.assertEqual(plan["effective_end_utc"], "2026-09-08T00:00:00Z")
        self.assertEqual(plan["gates"]["min_total_bars"], 15000)

    def test_bounded_plan_cap(self):
        with self.assertRaises(A.AcquisitionError):
            A.plan_only(range_start_utc=PAST_START, range_end_utc="2026-09-18T00:00:00Z",
                        as_of_utc="2026-09-18T01:00:00Z", chunk_minutes=1, max_pages=10)


# --------------------------------------------------------------------------------------------------
class TestCli(unittest.TestCase):
    def test_plan_subcommand_prints_json(self):
        import io
        import contextlib
        sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
        import tim_is6_50_rates_acquire as cli  # noqa: E402
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["plan", "--range-start-utc", PAST_START, "--range-end-utc",
                           "2026-09-08T00:00:00Z", "--as-of-utc", "2026-09-08T00:05:00Z",
                           "--chunk-minutes", "1440"])
        self.assertEqual(rc, 0)
        plan = strict_json_loads(buf.getvalue().encode("utf-8"))
        self.assertEqual(plan["source_id"], A.SOURCE_ID)
        self.assertEqual(plan["page_count"], 1)

    def test_plan_refuses_forward_window(self):
        import io
        import contextlib
        sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
        import tim_is6_50_rates_acquire as cli  # noqa: E402
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            rc = cli.main(["plan", "--range-start-utc", "2026-12-01T00:00:00Z", "--range-end-utc",
                           "2026-12-01T02:00:00Z", "--as-of-utc", "2026-12-20T00:00:00Z"])
        self.assertEqual(rc, 2)
        self.assertIn("LeakageBarrierError", err.getvalue())


# --------------------------------------------------------------------------------------------------
class TestIsolation(unittest.TestCase):
    _FORBIDDEN = re.compile(
        r"^\s*(?:import|from)\s+(socket|urllib|http|https|requests|httpx|ftplib|smtplib|"
        r"MetaTrader5|mt5|subprocess|paramiko|boto3)\b", re.MULTILINE)
    _MODULES = ("research/market_data/tim_is6_50_acquisition.py",)

    def test_no_network_or_execution_imports(self):
        for rel in self._MODULES:
            with open(os.path.join(REPO_ROOT, rel)) as fh:
                src = fh.read()
            m = self._FORBIDDEN.search(src)
            self.assertIsNone(m, f"{rel} imports a forbidden module: {m.group(1) if m else ''}")

    def test_no_order_or_trading_path(self):
        for rel in self._MODULES:
            with open(os.path.join(REPO_ROOT, rel)) as fh:
                src = fh.read().lower()
            for token in ("place_order", "open_trade", "execution_job", "order_transport", "order_send"):
                self.assertNotIn(token, src, f"{rel} references a trading/order token: {token}")

    def test_network_blocked(self):
        with network_blocked():
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                with self.assertRaises(Exception):
                    s.connect(("127.0.0.1", 9))
            finally:
                s.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
