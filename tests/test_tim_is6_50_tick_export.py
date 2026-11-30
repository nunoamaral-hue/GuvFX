"""Synthetic fixture tests for the read-only historical #50 tick export (GFX-TIM-IS6-50-TICKS).
synthetic_test_only. No network / MT5 / broker / credential / order dependency: a FAKE copy_ticks_range transport
and deterministic fabricated ticks only.

Covers: exact half-open interval boundaries, identity mismatch (before/after/echo), empty and truncated history,
missing quote sides, crossed quotes, same-timestamp preservation vs conflict, the sealed-EURUSD-window rejection,
metadata-only output, an unverified symbol, bounds validation, and that the emitted series validates against the
merged bid/ask quote contract.
"""
import calendar
import datetime as dt
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_bid_ask_quote_contract_v1 as QC  # noqa: E402
from research.market_data import tim_is6_50_tick_export as TX  # noqa: E402

IDENTITY = {"account_login": "51763832", "account_server": "IS6Technologies-Live", "trade_mode": 2}
GOOD = {"ok": True, **IDENTITY}          # a healthy #50 snapshot (overrides the before/after snapshot sequence)
OPEN = "2026-11-26T08:00:00Z"
CLOSE = "2026-11-26T08:01:00Z"


def ems(instant):
    d = dt.datetime.strptime(instant, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return calendar.timegm(d.timetuple()) * 1000


BASE = ems(OPEN)


def tick(ms_offset, bid=1.10000, ask=1.10002):
    return {"time_msc": BASE + ms_offset, "bid": bid, "ask": ask}


class FakeTicks:
    """Serves account snapshots + a copy_ticks_range response (with the identity echo). ``snapshots`` overrides
    the before/after snapshot sequence; ``truncated`` forces the response-limit flag; ``ok=False`` / ``raise_copy``
    / ``bad_ticks`` / ``drop_echo`` exercise the transport-failure and identity-echo branches."""

    def __init__(self, ticks, *, identity=None, snapshots=None, resp_symbol=None, truncated=False, ok=True,
                 raise_copy=False, bad_ticks=False, drop_echo=None):
        self.ticks = list(ticks)
        self.identity = dict(identity or IDENTITY)
        self.snapshots = snapshots
        self.resp_symbol = resp_symbol
        self.truncated = truncated
        self.ok = ok
        self.raise_copy = raise_copy
        self.bad_ticks = bad_ticks
        self.drop_echo = drop_echo
        self._snap_i = 0
        self.last_timeout = None

    def account_snapshot(self):
        if self.snapshots is not None:
            snap = self.snapshots[min(self._snap_i, len(self.snapshots) - 1)]
            self._snap_i += 1
            return dict(snap)
        return {"ok": True, **self.identity}

    def copy_ticks_range(self, *, symbol, start_utc, end_utc, max_ticks, timeout_s):
        self.last_timeout = timeout_s
        if self.raise_copy:
            raise RuntimeError("synthetic transport failure")
        served = self.ticks[:max_ticks]
        echo = dict(self.identity)
        if self.drop_echo is not None:
            echo.pop(self.drop_echo, None)
        return {"ok": self.ok, "symbol": self.resp_symbol or symbol,
                "ticks": "not-a-list" if self.bad_ticks else served,
                "truncated": self.truncated or len(self.ticks) > max_ticks, **echo}


def run(ticks, *, symbol="EURUSD", start=OPEN, end=CLOSE, step=60, stale=120, max_ticks=TX.DEFAULT_MAX_TICKS,
        timeout=5.0, identity=None, snapshots=None, resp_symbol=None, truncated=False, ok=True,
        raise_copy=False, bad_ticks=False, drop_echo=None, timeframe="M1"):
    t = FakeTicks(ticks, identity=identity, snapshots=snapshots, resp_symbol=resp_symbol, truncated=truncated,
                  ok=ok, raise_copy=raise_copy, bad_ticks=bad_ticks, drop_echo=drop_echo)
    return TX.export_ticks(t, symbol=symbol, start_utc=start, end_utc=end, code_commit="synthetic",
                           timeframe=timeframe, expected_step_seconds=step, max_stale_seconds=stale,
                           max_ticks=max_ticks, timeout_s=timeout)


class TestHappyAndContract(unittest.TestCase):
    def test_exports_and_validates_against_contract(self):
        out = run([tick(100), tick(200, 1.10001, 1.10003), tick(30000, 1.10005, 1.10007)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 3)
        self.assertEqual(out["provenance"]["coverage_status"], "COMPLETE")
        summary = QC.validate_quote_series(out["quote_series"])          # the emitted series IS contract-valid
        self.assertEqual(summary["coverage_status"], "COMPLETE")
        self.assertEqual(out["quote_series"]["representation"], "bid_ask_quote")
        self.assertEqual(out["quote_series"]["price_basis"], "bid_ask")
        self.assertEqual(out["provenance"]["timestamp_precision"], "millisecond")
        self.assertEqual(out["provenance"]["price_digits"], 5)

    def test_output_is_metadata_only_no_raw_login(self):
        out = run([tick(100)])
        blob = repr(out)
        for forbidden in ("account_login", "password", "51763832"):
            self.assertNotIn(forbidden, blob)


class TestIntervalBoundaries(unittest.TestCase):
    def test_half_open_start_in_end_out(self):
        end_ms = ems(CLOSE) - BASE
        out = run([tick(0), tick(end_ms - 1), tick(end_ms)])   # start included, end-1ms included, end excluded
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)

    def test_before_start_excluded(self):
        out = run([tick(-1), tick(100)])
        self.assertEqual(out["provenance"]["accepted_quotes"], 1)


class TestIdentityMismatch(unittest.TestCase):
    def test_before_wrong_login(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], identity={"account_login": "99999999", "account_server": "IS6Technologies-Live",
                                       "trade_mode": 2})

    def test_after_trade_mode_drift(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], snapshots=[{"ok": True, **IDENTITY},
                                        {"ok": True, "account_login": "51763832",
                                         "account_server": "IS6Technologies-Live", "trade_mode": 0}])

    def test_response_echo_wrong_symbol(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], resp_symbol="GBPUSD.std")


class TestHistoryShapes(unittest.TestCase):
    def test_empty_history(self):
        out = run([])
        self.assertEqual(out["status"], "EMPTY")
        self.assertIsNone(out["quote_series"])
        self.assertEqual(out["provenance"]["accepted_quotes"], 0)

    def test_truncated_history_fails_closed(self):
        with self.assertRaises(TX.ResponseLimitError):
            run([tick(100), tick(200), tick(300), tick(400)], max_ticks=3)

    def test_missing_bid_side(self):
        with self.assertRaises(TX.QuoteIntegrityError):
            run([{"time_msc": BASE + 100, "bid": None, "ask": 1.10002}])

    def test_missing_ask_side(self):
        with self.assertRaises(TX.QuoteIntegrityError):
            run([{"time_msc": BASE + 100, "bid": 1.10000, "ask": None}])

    def test_crossed_quote(self):
        with self.assertRaises(TX.QuoteIntegrityError):
            run([{"time_msc": BASE + 100, "bid": 1.10005, "ask": 1.10001}])


class TestSameTimestampHandling(unittest.TestCase):
    def test_same_second_distinct_ms_preserved(self):
        out = run([tick(100, 1.10000, 1.10002), tick(400, 1.10001, 1.10003)])   # same second, distinct ms
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)

    def test_identical_tick_deduped(self):
        out = run([tick(100, 1.10000, 1.10002), tick(100, 1.10000, 1.10002)])   # same ms + price -> dedupe
        self.assertEqual(out["provenance"]["accepted_quotes"], 1)
        self.assertEqual(out["provenance"]["duplicate_quotes"], 1)

    def test_same_ms_distinct_price_preserved_via_ordinal(self):
        # same ms, DIFFERENT price -> both PRESERVED (not refused); the 2nd carries intra_ms_seq=1; validates.
        out = run([tick(100, 1.10000, 1.10002), tick(100, 1.10009, 1.10011)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)
        self.assertTrue(out["provenance"]["intra_ms_ordinal_used"])
        qs = out["quote_series"]["quotes"]
        self.assertEqual(qs[0].get("intra_ms_seq", 0), 0)
        self.assertEqual(qs[1]["intra_ms_seq"], 1)
        self.assertEqual(qs[0]["event_time_utc"], qs[1]["event_time_utc"])   # same millisecond preserved
        QC.validate_quote_series(out["quote_series"])                        # emitted series IS contract-valid

    def test_three_same_ms_distinct_then_repeat_dedup(self):
        # A(p1,seq0), B(p2,seq1), C(p1) — C is distinct from the immediate prev (B) so it is preserved seq2;
        # a byte-identical immediate repeat is still deduped.
        out = run([tick(100, 1.10000, 1.10002), tick(100, 1.10004, 1.10006),
                   tick(100, 1.10000, 1.10002), tick(100, 1.10000, 1.10002)])   # 4th == 3rd -> dedup
        self.assertEqual(out["provenance"]["accepted_quotes"], 3)
        self.assertEqual(out["provenance"]["duplicate_quotes"], 1)
        self.assertEqual([q.get("intra_ms_seq", 0) for q in out["quote_series"]["quotes"]], [0, 1, 2])
        QC.validate_quote_series(out["quote_series"])


class TestSealedWindow(unittest.TestCase):
    def test_eurusd_overlap_refused(self):
        with self.assertRaises(TX.SealedWindowError):
            run([tick(100)], start="2026-12-01T00:00:00Z", end="2026-12-02T00:00:00Z", step=1)

    def test_eurusd_touching_open_is_refused(self):
        # an interval ending exactly at the sealed open does NOT overlap; one that extends into it does.
        with self.assertRaises(TX.SealedWindowError):
            run([tick(100)], start="2026-11-29T00:00:00Z", end="2026-12-01T00:00:00Z", step=1)

    def test_eurusd_before_window_allowed(self):
        out = run([tick(100)], start="2026-11-26T08:00:00Z", end="2026-11-26T08:01:00Z")
        self.assertEqual(out["status"], "OK")


class TestBoundsAndSymbol(unittest.TestCase):
    def test_unverified_symbol_refused(self):
        with self.assertRaises(TX.SymbolError):
            run([tick(100)], symbol="XAUUSD")

    def test_start_not_before_end(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], start=CLOSE, end=OPEN)

    def test_bad_instant(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], start="2026-11-26 08:00:00", end=CLOSE)

    def test_timeout_required(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], timeout=0)


class TestSealedWindowBoundaries(unittest.TestCase):
    # Half-open semantics on the sealed EURUSD window itself: an interval ending exactly AT the sealed open does
    # not overlap (allowed); one that extends even 1ms past it is refused. Symmetrically at the sealed end.
    def test_end_exactly_at_sealed_open_allowed(self):
        out = run([], start="2026-11-29T00:00:00Z", end=TX.SEALED_WINDOW_START_UTC, step=1)
        self.assertEqual(out["status"], "EMPTY")                       # allowed: no SealedWindowError

    def test_end_one_ms_past_sealed_open_refused(self):
        with self.assertRaises(TX.SealedWindowError):
            run([], start="2026-11-29T00:00:00Z", end="2026-11-30T00:00:00.001Z", step=1)

    def test_start_exactly_at_sealed_end_allowed(self):
        out = run([], start=TX.SEALED_WINDOW_END_UTC, end="2026-12-20T00:00:00Z", step=1)
        self.assertEqual(out["status"], "EMPTY")                       # allowed: start >= sealed end, no overlap

    def test_start_just_before_sealed_end_refused(self):
        with self.assertRaises(TX.SealedWindowError):
            run([], start="2026-12-18T23:59:59Z", end=TX.SEALED_WINDOW_END_UTC, step=1)


class TestCoverageVerdict(unittest.TestCase):
    def test_incomplete_coverage_retains_series(self):
        # two valid ticks ~50s apart with max_stale_seconds=10 -> the contract reports a coverage gap, which the
        # exporter surfaces as status INCOMPLETE while RETAINING the series (never a silent OK for a quarantined set).
        out = run([tick(100), tick(50000)], step=1, stale=10)
        self.assertEqual(out["status"], "INCOMPLETE")
        self.assertEqual(out["provenance"]["coverage_status"], "INCOMPLETE")
        self.assertIsNotNone(out["quote_series"])
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)


class TestTransportFailures(unittest.TestCase):
    def test_not_ok_response(self):
        with self.assertRaises(TX.TransportError):
            run([tick(100)], ok=False)

    def test_transport_raises(self):
        with self.assertRaises(TX.TransportError):
            run([tick(100)], raise_copy=True)

    def test_ticks_not_a_list(self):
        with self.assertRaises(TX.TransportError):
            run([tick(100)], bad_ticks=True)

    def test_explicit_truncated_flag_refused(self):
        with self.assertRaises(TX.ResponseLimitError):
            run([tick(100)], truncated=True)


class TestArgumentBounds(unittest.TestCase):
    def test_max_ticks_zero(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], max_ticks=0)

    def test_max_ticks_over_cap(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], max_ticks=TX.DEFAULT_MAX_TICKS + 1)

    def test_max_ticks_non_integer(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], max_ticks=10.0)

    def test_timeframe_tick_rejected(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], timeframe="TICK")       # "TICK" is not a contract timeframe

    def test_step_not_positive(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], step=0)

    def test_stale_below_step(self):
        with self.assertRaises(TX.BoundsError):
            run([tick(100)], step=5, stale=4)


class TestSubSecondBounds(unittest.TestCase):
    def test_fractional_second_half_open(self):
        out = run([tick(300), tick(500), tick(700), tick(800)],
                  start="2026-11-26T08:00:00.500Z", end="2026-11-26T08:00:00.800Z", step=1, stale=60)
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)   # +500, +700 in [.500, .800); +300/+800 excluded


class TestIdentityEcho(unittest.TestCase):
    # Snapshots are healthy; only the copy_ticks_range echo drifts, isolating the response-echo identity branches.
    def test_echo_login_mismatch(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], snapshots=[GOOD, GOOD],
                identity={"account_login": "88888888", "account_server": "IS6Technologies-Live", "trade_mode": 2})

    def test_echo_server_mismatch(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], snapshots=[GOOD, GOOD],
                identity={"account_login": "51763832", "account_server": "IS6Technologies-Demo", "trade_mode": 2})

    def test_echo_trade_mode_drift(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], snapshots=[GOOD, GOOD],
                identity={"account_login": "51763832", "account_server": "IS6Technologies-Live", "trade_mode": 9})

    def test_echo_missing_field(self):
        with self.assertRaises(TX.IdentityMismatchError):
            run([tick(100)], snapshots=[GOOD, GOOD], drop_echo="account_server")


if __name__ == "__main__":
    unittest.main()
