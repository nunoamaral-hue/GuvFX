"""Fake-MT5 tests for the gated, historical-only operator entry point (GFX-TIM-IS6-50-TICKS, ADR-0140).

synthetic_test_only. No network / real MetaTrader5 / broker / credential / order. A fake MT5 client is injected;
external network is blocked for the whole module (with a positive control). Covers: DISABLED by default (no read),
disabled when a client is missing, the activated historical read, the historical-only gates (future end, end after
the sealed window, oversized span), verified-symbol + bounds rejection, no module-scope MetaTrader5 import, and
that nothing is read while disabled.
"""
import ast
import calendar
import datetime as dt
import os
import socket
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_bid_ask_quote_contract_v1 as QC  # noqa: E402
from research.market_data import tim_is6_50_tick_runner as RUN  # noqa: E402
from research.market_data import tim_is6_50_tick_export as TX  # noqa: E402

OFFSET = 7200
IDENTITY = ("51763832", "IS6Technologies-Live", 2)
OPEN = "2026-11-26T08:00:00Z"
END = "2026-11-26T09:00:00Z"              # 1-hour historical batch, before the sealed window + before NOW
NOW = "2026-11-30T12:00:00Z"              # injected "now" so 2026-11-26 is historical and deterministic
SEALED = "2026-11-30T00:00:00Z"

_REAL = {"socket": socket.socket, "getaddrinfo": socket.getaddrinfo, "create_connection": socket.create_connection}


def _blocked(*_a, **_k):
    raise AssertionError("external network is not allowed in these synthetic tests")


def setUpModule():
    socket.socket = _blocked
    socket.getaddrinfo = _blocked
    socket.create_connection = _blocked


def tearDownModule():
    socket.socket = _REAL["socket"]
    socket.getaddrinfo = _REAL["getaddrinfo"]
    socket.create_connection = _REAL["create_connection"]


def ems(instant):
    d = dt.datetime.strptime(instant, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    return calendar.timegm(d.timetuple()) * 1000


BASE = ems(OPEN)


def srv(utc_ms_off, bid=1.10000, ask=1.10002):
    # a broker-server tick record as MT5 copy_ticks_range returns it (time_msc in SERVER ms)
    return {"time_msc": BASE + utc_ms_off + OFFSET * 1000, "bid": bid, "ask": ask, "flags": 6}


class _FakeAccount:
    def __init__(self, login, server, trade_mode):
        self.login = login
        self.server = server
        self.trade_mode = trade_mode


class FakeMt5:
    COPY_TICKS_INFO = 1

    def __init__(self, ticks, *, account=IDENTITY):
        self._ticks = list(ticks)
        self._account = account
        self.copy_calls = 0

    def account_info(self):
        return _FakeAccount(*self._account)

    def copy_ticks_range(self, symbol, date_from, date_to, flags):
        self.copy_calls += 1
        return list(self._ticks)

    def last_error(self):
        return (1, "test error")


def runner(ticks, **kw):
    # Always supply the fake client; with activate unset (False) the gate returns DISABLED before touching it,
    # which lets test_disabled_* assert copy_calls == 0 (no read while disabled).
    fake = FakeMt5(ticks)
    defaults = dict(symbol="EURUSD", start_utc=OPEN, end_utc=END, server_utc_offset_seconds=OFFSET,
                    code_commit="synthetic", now_utc=NOW, mt5_client=fake)
    defaults.update(kw)
    return RUN.run_historical_tick_export(**defaults), fake


class TestDisabledByDefault(unittest.TestCase):
    def test_disabled_without_activation_performs_no_read(self):
        out, fake = runner([srv(100)])                       # activate defaults to False
        self.assertEqual(out["status"], "DISABLED")
        self.assertFalse(out["read_performed"])
        self.assertTrue(out["historical_only_ok"])
        self.assertEqual(fake.copy_calls, 0)                 # NO MT5 read occurred

    def test_disabled_when_client_missing(self):
        # activate=True but no client -> still DISABLED (fail-closed), no read.
        out = RUN.run_historical_tick_export(symbol="EURUSD", start_utc=OPEN, end_utc=END,
                                             server_utc_offset_seconds=OFFSET, code_commit="synthetic",
                                             now_utc=NOW, activate=True, mt5_client=None)
        self.assertEqual(out["status"], "DISABLED")
        self.assertFalse(out["read_performed"])


class TestActivatedHistoricalRead(unittest.TestCase):
    def test_activated_read_ok_and_validates(self):
        fake = FakeMt5([srv(100), srv(200, 1.10001, 1.10003), srv(30000, 1.10005, 1.10007)])
        out = RUN.run_historical_tick_export(symbol="EURUSD", start_utc=OPEN, end_utc=END,
                                             server_utc_offset_seconds=OFFSET, code_commit="synthetic",
                                             now_utc=NOW, activate=True, mt5_client=fake,
                                             expected_step_seconds=60, max_stale_seconds=120, timeout_s=30.0)
        self.assertEqual(out["status"], "OK")
        self.assertTrue(out["read_performed"])
        self.assertTrue(out["historical_only_ok"])
        self.assertEqual(out["provenance"]["accepted_quotes"], 3)
        QC.validate_quote_series(out["quote_series"])        # the emitted series IS contract-valid
        self.assertEqual(fake.copy_calls, 1)

    def test_activated_same_ms_distinct_preserved(self):
        same = 100
        fake = FakeMt5([srv(same, 1.10000, 1.10002), srv(same, 1.10009, 1.10011)])  # identical server time_msc
        out = RUN.run_historical_tick_export(symbol="EURUSD", start_utc=OPEN, end_utc=END,
                                             server_utc_offset_seconds=OFFSET, code_commit="synthetic",
                                             now_utc=NOW, activate=True, mt5_client=fake, expected_step_seconds=1, max_stale_seconds=120, timeout_s=30.0)
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)
        self.assertTrue(out["provenance"]["intra_ms_ordinal_used"])


class TestHistoricalOnlyGates(unittest.TestCase):
    def test_future_end_rejected(self):
        with self.assertRaises(RUN.HistoricalOnlyError):
            runner([srv(100)], start_utc="2026-11-29T23:00:00Z", end_utc="2026-11-29T23:30:00Z",
                   now_utc="2026-11-29T23:15:00Z")   # end is after the injected now

    def test_end_after_sealed_window_rejected(self):
        with self.assertRaises(RUN.HistoricalOnlyError):
            runner([srv(100)], start_utc="2026-11-29T23:00:00Z", end_utc="2026-12-01T00:00:00Z",
                   now_utc="2026-12-05T00:00:00Z")   # ends inside/after the sealed window

    def test_end_exactly_at_sealed_window_allowed(self):
        # end == sealed open is historical-only OK (half-open; the sealed window itself is excluded)
        out, _ = runner([srv(100)], start_utc="2026-11-29T00:00:00Z", end_utc=SEALED, now_utc="2026-12-05T00:00:00Z")
        self.assertEqual(out["status"], "DISABLED")        # valid request, just not activated
        self.assertTrue(out["historical_only_ok"])

    def test_oversized_span_rejected(self):
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], start_utc="2026-01-01T00:00:00Z", end_utc="2026-06-01T00:00:00Z",
                   now_utc=NOW, max_span_seconds=RUN.DEFAULT_MAX_SPAN_SECONDS)


class TestInputValidation(unittest.TestCase):
    def test_unverified_symbol_rejected(self):
        with self.assertRaises(TX.SymbolError):
            runner([srv(100)], symbol="XAUUSD")

    def test_start_not_before_end_rejected(self):
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], start_utc=END, end_utc=OPEN)

    def test_bad_instant_rejected(self):
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], start_utc="2026-11-26 08:00:00")

    def test_bad_max_span_rejected(self):
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], max_span_seconds=0)

    def test_malformed_now_and_not_after_surface_as_boundserror(self):
        # a malformed now_utc / not_after_utc fails closed as BoundsError (a TickExportError), not a raw
        # ContractError -> caught by main()'s TickExportError handler (REFUSED/rc=2), uniform with step-1 bounds.
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], now_utc="not-a-date")
        with self.assertRaises(TX.BoundsError):
            runner([srv(100)], not_after_utc="not-a-date")

    def test_disabled_call_still_validates_inputs(self):
        # a DISABLED call with a non-historical end still RAISES (validation precedes the gate).
        with self.assertRaises(RUN.HistoricalOnlyError):
            runner([srv(100)], start_utc="2026-12-01T00:00:00Z", end_utc="2026-12-02T00:00:00Z",
                   now_utc="2026-12-05T00:00:00Z")


def _module_level_imports(node):
    out = []
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(child, (ast.Import, ast.ImportFrom)):
            out.append(child)
        out.extend(_module_level_imports(child))
    return out


class TestGovernance(unittest.TestCase):
    def test_no_module_scope_metatrader5_import(self):
        with open(RUN.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        banned = {"MetaTrader5", "mt5"}
        for node in _module_level_imports(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn(alias.name.split(".")[0], banned)
            else:
                self.assertNotIn((node.module or "").split(".")[0], banned)

    def test_network_guard_is_active(self):
        with self.assertRaises(AssertionError):
            socket.socket()

    def test_main_cli_output_is_value_blind(self):
        # main()'s --activate CLI path prints status + provenance ONLY -- never quote prices, never the raw #50
        # login -- even when the underlying activated read returns them. Drives the REAL main() with a fake
        # MetaTrader5 injected through the lazy-import seam (sys.modules["MetaTrader5"]). The quote strings asserted
        # absent are the EXACT serialized values the read emits (derived from a reference read, after the digits=5
        # rounding), so the assertion is non-vacuous: a future edit that printed quote_series would fail here.
        # END is historical vs the real clock, so main()'s real-now not-future check passes deterministically.
        import io
        import json as _json
        from contextlib import redirect_stdout

        # distinctive 5-decimal quotes (EURUSD digits=5 => preserved exactly, so the serialized strings are stable)
        bids_asks = [(1.95111, 1.95133), (1.95144, 1.95166), (1.95177, 1.95199)]
        ticks = [srv(100, *bids_asks[0]), srv(200, *bids_asks[1]), srv(30000, *bids_asks[2])]
        login = IDENTITY[0]

        # reference read: capture the EXACT serialized quote strings the pipeline emits (these are what could leak).
        ref = RUN.run_historical_tick_export(
            symbol="EURUSD", start_utc=OPEN, end_utc=END, server_utc_offset_seconds=OFFSET,
            code_commit="synthetic", now_utc=NOW, activate=True, mt5_client=FakeMt5(list(ticks)),
            expected_step_seconds=60, max_stale_seconds=120, timeout_s=30.0)
        self.assertEqual(ref["status"], "OK")
        quote_strs = set()
        for q in ref["quote_series"]["quotes"]:
            quote_strs.add(_json.dumps(q["bid"]))
            quote_strs.add(_json.dumps(q["ask"]))
        # the test is only meaningful if those strings really are present in the leakable payload:
        ref_payload = _json.dumps(ref["quote_series"], default=str)
        self.assertTrue(quote_strs and all(s in ref_payload for s in quote_strs))

        # now drive the REAL main() over the same read and capture its stdout.
        fake = FakeMt5(list(ticks))                 # account defaults to IDENTITY (login 51763832) -> read succeeds
        prior = sys.modules.get("MetaTrader5")
        sys.modules["MetaTrader5"] = fake           # `import MetaTrader5 as client` binds this instance
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = RUN.main(["--symbol", "EURUSD", "--start", OPEN, "--end", END,
                               "--offset-seconds", str(OFFSET), "--commit", "synthetic",
                               "--step", "60", "--stale", "120", "--timeout", "30", "--activate"])
            printed = buf.getvalue()
        finally:
            if prior is not None:
                sys.modules["MetaTrader5"] = prior
            else:
                sys.modules.pop("MetaTrader5", None)

        # the read actually happened (prices WERE available to leak) ...
        self.assertEqual(rc, 0)
        self.assertEqual(fake.copy_calls, 1)
        obj = _json.loads(printed.strip().splitlines()[-1])
        self.assertEqual(obj["status"], "OK")
        self.assertTrue(obj["read_performed"])
        # ... yet none of the serialized quote prices, nor the raw login, appears anywhere in main()'s output.
        for s in quote_strs:
            self.assertNotIn(s, printed)
        self.assertNotIn(login, printed)


if __name__ == "__main__":
    unittest.main()
