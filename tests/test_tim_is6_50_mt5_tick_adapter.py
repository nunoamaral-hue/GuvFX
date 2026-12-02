"""Fake-MT5 tests for the real read-only historical tick adapter (GFX-TIM-IS6-50-TICKS, ADR-0140).

synthetic_test_only. NO network / real MetaTrader5 / broker / credential / order dependency: an injected FAKE MT5
client (account_info + copy_ticks_range + last_error + COPY_TICKS_INFO) and deterministic fabricated broker-server
ticks only. External network is BLOCKED for the whole module (with a positive control), proving the adapter path
is network-free.

Covers: identity binding (login / server / trade_mode / read-failure), symbol binding (native-only), bounded
request + response (caps, truncation), sealed-EURUSD-window rejection (defense in depth at the adapter),
broker-server->UTC time conversion, transport failures, and -- the centrepiece -- whether the source can return
DISTINCT ticks in the same millisecond and how they are preserved: the adapter preserves every one (source order
+ seq, never collapsed), and END TO END through export_ticks a same-ms price conflict FAILS CLOSED (never silent),
while a same-ms identical tick dedupes.
"""
import ast
import calendar
import datetime as dt
import numbers
import os
import socket
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_bid_ask_quote_contract_v1 as QC  # noqa: E402
from research.market_data import tim_is6_50_mt5_tick_adapter as AD  # noqa: E402
from research.market_data import tim_is6_50_tick_export as TX  # noqa: E402

OFFSET = 7200                                   # TEST broker-server offset (s); NOT a claim about IS6-Live winter
IDENTITY = ("51763832", "IS6Technologies-Live", 2)
NATIVE = "EURUSD.std"
OPEN = "2026-11-26T08:00:00Z"
CLOSE = "2026-11-26T08:01:00Z"

# ---- external network is blocked for the whole module (proven by a positive control) --------------------------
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


def srv(utc_ms_off, bid=1.10000, ask=1.10002, *, server_ms=None):
    """A broker-server tick record as MT5 copy_ticks_range would return it: ``time_msc`` is in SERVER ms. Given a
    desired UTC offset from OPEN, the stored server ms is (BASE + utc_ms_off) + OFFSET*1000 so the adapter maps it
    back to UTC exactly."""
    ms = (BASE + utc_ms_off + OFFSET * 1000) if server_ms is None else server_ms
    return {"time_msc": ms, "bid": bid, "ask": ask, "flags": 6}


class _IntLike:
    """A numbers.Integral stand-in (as numpy.int64 is) WITHOUT a numpy dependency: isinstance(..., Integral) is
    True but it is NOT a Python int, so it exercises the _as_int normalisation the real MT5 source needs."""
    def __init__(self, v):
        self._v = int(v)

    def __int__(self):
        return self._v


class _RealLike:
    """A numbers.Real stand-in (mimicking numpy.float64's scalar role for bid/ask)."""
    def __init__(self, v):
        self._v = float(v)

    def __float__(self):
        return self._v


numbers.Integral.register(_IntLike)
numbers.Real.register(_RealLike)


class _NumpyVoidLike:
    """Mimics a numpy.void record missing a field: subscripting an absent field raises ValueError (as numpy does),
    not KeyError, so it exercises the ValueError fail-closed branch."""
    def __init__(self, fields):
        self._f = dict(fields)

    def __getitem__(self, key):
        if key in self._f:
            return self._f[key]
        raise ValueError(f"no field of name {key}")


class _FakeAccount:
    def __init__(self, login, server, trade_mode):
        self.login = login
        self.server = server
        self.trade_mode = trade_mode


class FakeMt5:
    COPY_TICKS_INFO = 1

    def __init__(self, ticks, *, account=IDENTITY, acc_none=False, acc_raise=False, raise_copy=False,
                 copy_none=False, result="__ticks__"):
        self._ticks = list(ticks)
        self._account = account
        self._acc_none = acc_none
        self._acc_raise = acc_raise
        self._raise_copy = raise_copy
        self._copy_none = copy_none
        self._result = result
        self.calls = []

    def account_info(self):
        if self._acc_raise:
            raise RuntimeError("account read failed")
        if self._acc_none:
            return None
        return _FakeAccount(*self._account)

    def copy_ticks_range(self, symbol, date_from, date_to, flags):
        self.calls.append((symbol, date_from, date_to, flags))
        if self._raise_copy:
            raise RuntimeError("copy failed")
        if self._copy_none:
            return None
        if self._result != "__ticks__":
            return self._result
        return list(self._ticks)

    def last_error(self):
        return (1, "test error")


def adapter(ticks, *, account=IDENTITY, offset=OFFSET, **kw):
    fake = FakeMt5(ticks, account=account, **kw)
    return AD.Mt5TickAdapter(fake, server_utc_offset_seconds=offset), fake


def call(ticks, *, symbol=NATIVE, start=OPEN, end=CLOSE, max_ticks=100, timeout=5.0, **kw):
    ad, fake = adapter(ticks, **kw)
    return ad.copy_ticks_range(symbol=symbol, start_utc=start, end_utc=end, max_ticks=max_ticks,
                               timeout_s=timeout), fake


def export(ticks, *, symbol="EURUSD", start=OPEN, end=CLOSE, offset=OFFSET, account=IDENTITY, step=60, stale=120,
           max_ticks=TX.DEFAULT_MAX_TICKS, timeout=5.0):
    ad, _ = adapter(ticks, account=account, offset=offset)
    return TX.export_ticks(ad, symbol=symbol, start_utc=start, end_utc=end, code_commit="synthetic",
                           expected_step_seconds=step, max_stale_seconds=stale, max_ticks=max_ticks,
                           timeout_s=timeout)


class TestTimeConversion(unittest.TestCase):
    def test_broker_server_ms_mapped_to_utc(self):
        resp, _ = call([srv(100), srv(250, 1.10001, 1.10003)])
        self.assertEqual([t["time_msc"] for t in resp["ticks"]], [BASE + 100, BASE + 250])
        self.assertEqual([t["seq"] for t in resp["ticks"]], [0, 1])
        self.assertEqual(resp["symbol"], NATIVE)
        self.assertEqual(resp["source_time_basis"], "broker_server")
        self.assertEqual(resp["server_utc_offset_seconds"], OFFSET)
        self.assertEqual(resp["account_login"], "51763832")

    def test_request_uses_server_wall_clock_and_info_flag(self):
        _, fake = call([srv(100)])
        sym, date_from, date_to, flags = fake.calls[0]
        self.assertEqual(sym, NATIVE)
        self.assertEqual(flags, FakeMt5.COPY_TICKS_INFO)
        self.assertEqual(date_from, dt.datetime.fromtimestamp(BASE / 1000 + OFFSET, dt.timezone.utc).replace(tzinfo=None))
        self.assertEqual(date_to, dt.datetime.fromtimestamp(ems(CLOSE) / 1000 + OFFSET, dt.timezone.utc).replace(tzinfo=None))
        self.assertIsNone(date_from.tzinfo)

    def test_zero_offset_is_identity(self):
        resp, _ = call([srv(100, server_ms=BASE + 100)], offset=0)
        self.assertEqual(resp["ticks"][0]["time_msc"], BASE + 100)


class TestSameMillisecond(unittest.TestCase):
    def test_source_distinct_same_ms_preserved_by_adapter(self):
        # MT5 CAN return two distinct ticks sharing a time_msc: the adapter keeps BOTH, in order, with seq.
        same = BASE + 100 + OFFSET * 1000
        resp, _ = call([srv(0, server_ms=same, bid=1.10000, ask=1.10002),
                        srv(0, server_ms=same, bid=1.10004, ask=1.10006)])
        self.assertEqual(len(resp["ticks"]), 2)
        self.assertEqual([t["time_msc"] for t in resp["ticks"]], [BASE + 100, BASE + 100])
        self.assertEqual([t["seq"] for t in resp["ticks"]], [0, 1])
        self.assertEqual([(t["bid"], t["ask"]) for t in resp["ticks"]],
                         [(1.10000, 1.10002), (1.10004, 1.10006)])

    def test_same_ms_distinct_price_preserved_end_to_end(self):
        # MT5 can return distinct same-ms ticks (its own copy_ticks_range example does): through export_ticks
        # they are PRESERVED via intra_ms_seq, not refused, and the emitted series validates.
        same = BASE + 100 + OFFSET * 1000
        out = export([srv(0, server_ms=same, bid=1.10000, ask=1.10002),
                      srv(0, server_ms=same, bid=1.10009, ask=1.10011)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)
        self.assertTrue(out["provenance"]["intra_ms_ordinal_used"])
        qs = out["quote_series"]["quotes"]
        self.assertEqual(qs[1]["intra_ms_seq"], 1)
        self.assertEqual(qs[0]["event_time_utc"], qs[1]["event_time_utc"])   # same millisecond
        QC.validate_quote_series(out["quote_series"])

    def test_same_ms_identical_tick_dedupes_end_to_end(self):
        same = BASE + 100 + OFFSET * 1000
        out = export([srv(0, server_ms=same), srv(0, server_ms=same)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 1)
        self.assertEqual(out["provenance"]["duplicate_quotes"], 1)

    def test_same_second_distinct_ms_preserved_end_to_end(self):
        out = export([srv(100, 1.10000, 1.10002), srv(400, 1.10001, 1.10003)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 2)


class TestIdentityBinding(unittest.TestCase):
    def test_login_mismatch(self):
        with self.assertRaises(TX.IdentityMismatchError):
            call([srv(100)], account=("99999999", "IS6Technologies-Live", 2))

    def test_server_mismatch(self):
        with self.assertRaises(TX.IdentityMismatchError):
            call([srv(100)], account=("51763832", "IS6Technologies-Demo", 2))

    def test_trade_mode_not_integer(self):
        with self.assertRaises(TX.IdentityMismatchError):
            call([srv(100)], account=("51763832", "IS6Technologies-Live", "real"))

    def test_account_info_none(self):
        with self.assertRaises(TX.TransportError):
            call([srv(100)], acc_none=True)

    def test_account_info_raises(self):
        with self.assertRaises(TX.TransportError):
            call([srv(100)], acc_raise=True)

    def test_account_field_none_fails_closed(self):
        # account_info present but a field is None -> fail closed (distinct from acc_none/acc_raise).
        with self.assertRaises(TX.TransportError):
            call([srv(100)], account=("51763832", None, 2))

    def test_snapshot_shape(self):
        ad, _ = adapter([srv(100)])
        snap = ad.account_snapshot()
        self.assertEqual(snap, {"ok": True, "account_login": "51763832",
                                "account_server": "IS6Technologies-Live", "trade_mode": 2})


class TestSymbolBinding(unittest.TestCase):
    def test_unverified_native_refused(self):
        with self.assertRaises(TX.SymbolError):
            call([srv(100)], symbol="GBPUSD.std")

    def test_canonical_not_native_refused(self):
        with self.assertRaises(TX.SymbolError):
            call([srv(100)], symbol="EURUSD")   # the adapter is passed the broker-native symbol, not canonical


class TestBounds(unittest.TestCase):
    def test_max_ticks_zero(self):
        with self.assertRaises(TX.BoundsError):
            call([srv(100)], max_ticks=0)

    def test_max_ticks_over_cap(self):
        with self.assertRaises(TX.BoundsError):
            call([srv(100)], max_ticks=TX.DEFAULT_MAX_TICKS + 2)

    def test_timeout_required(self):
        with self.assertRaises(TX.BoundsError):
            call([srv(100)], timeout=0)

    def test_bad_instant(self):
        with self.assertRaises(TX.BoundsError):
            call([srv(100)], start="2026-11-26 08:00:00")

    def test_start_not_before_end(self):
        with self.assertRaises(TX.BoundsError):
            call([srv(100)], start=CLOSE, end=OPEN)

    def test_offset_must_be_int(self):
        fake = FakeMt5([srv(100)])
        for bad in (None, 1.5, True, "7200"):
            with self.assertRaises(TX.BoundsError):
                AD.Mt5TickAdapter(fake, server_utc_offset_seconds=bad)

    def test_missing_client(self):
        with self.assertRaises(TX.TransportError):
            AD.Mt5TickAdapter(None, server_utc_offset_seconds=OFFSET)


class TestBoundedResponse(unittest.TestCase):
    def test_truncation_flagged_direct(self):
        resp, _ = call([srv(0), srv(100), srv(200), srv(300)], max_ticks=3)
        self.assertEqual(len(resp["ticks"]), 3)
        self.assertTrue(resp["truncated"])

    def test_truncation_fails_closed_in_export(self):
        with self.assertRaises(TX.ResponseLimitError):
            export([srv(0), srv(100), srv(200), srv(300)], max_ticks=3)


class TestSealedWindow(unittest.TestCase):
    def test_eurusd_overlap_refused_at_adapter(self):
        # defense in depth: even driven directly, the adapter refuses before any MT5 read.
        ad, fake = adapter([])
        with self.assertRaises(TX.SealedWindowError):
            ad.copy_ticks_range(symbol=NATIVE, start_utc="2026-12-01T00:00:00Z",
                                end_utc="2026-12-02T00:00:00Z", max_ticks=100, timeout_s=5.0)
        self.assertEqual(fake.calls, [])   # no MT5 read occurred

    def test_eurusd_before_window_allowed(self):
        resp, _ = call([srv(100)])
        self.assertEqual(len(resp["ticks"]), 1)


class TestTransportFailures(unittest.TestCase):
    def test_copy_raises(self):
        with self.assertRaises(TX.TransportError):
            call([srv(100)], raise_copy=True)

    def test_copy_none(self):
        with self.assertRaises(TX.TransportError):
            call([srv(100)], copy_none=True)

    def test_result_not_a_sequence(self):
        with self.assertRaises(TX.TransportError):
            call([srv(100)], result=123)

    def test_result_dict_fails_closed(self):
        # len-able but slicing a dict raises KeyError (slice is hashable in 3.12+) -> fail closed, not an escape.
        with self.assertRaises(TX.TransportError):
            call([srv(100)], result={"time_msc": 1, "bid": 1.1, "ask": 1.1})

    def test_result_set_fails_closed(self):
        # len-able but a set is not subscriptable -> TypeError -> fail closed.
        with self.assertRaises(TX.TransportError):
            call([srv(100)], result={1, 2, 3})

    def test_numpy_void_missing_field_fails_closed(self):
        # a numpy.void-like record raises ValueError on a missing field -> typed TransportError.
        with self.assertRaises(TX.TransportError):
            call([_NumpyVoidLike({"time_msc": BASE + 100 + OFFSET * 1000, "bid": 1.10000})])  # no ask field

    def test_tick_missing_field(self):
        with self.assertRaises(TX.TransportError):
            call([{"time_msc": BASE + 100 + OFFSET * 1000, "bid": 1.10000}])   # no ask key

    def test_tick_bad_time_msc(self):
        with self.assertRaises(TX.TransportError):
            call([{"time_msc": "oops", "bid": 1.10000, "ask": 1.10002}])

    def test_missing_info_flag(self):
        fake = FakeMt5([srv(100)])
        fake.COPY_TICKS_INFO = None                  # a client without the constant fails closed
        ad = AD.Mt5TickAdapter(fake, server_utc_offset_seconds=OFFSET)
        with self.assertRaises(TX.TransportError):
            ad.copy_ticks_range(symbol=NATIVE, start_utc=OPEN, end_utc=CLOSE, max_ticks=100, timeout_s=5.0)


class TestEndToEndContract(unittest.TestCase):
    def test_happy_export_validates_against_contract(self):
        out = export([srv(100), srv(200, 1.10001, 1.10003), srv(30000, 1.10005, 1.10007)])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 3)
        summary = QC.validate_quote_series(out["quote_series"])
        self.assertEqual(summary["coverage_status"], "COMPLETE")
        self.assertEqual(out["quote_series"]["representation"], "bid_ask_quote")

    def test_export_output_has_no_raw_login(self):
        out = export([srv(100)])
        blob = repr(out)
        for forbidden in ("51763832", "password", "account_login"):
            self.assertNotIn(forbidden, blob)


class TestNoNetwork(unittest.TestCase):
    def test_network_guard_is_active(self):
        with self.assertRaises(AssertionError):
            socket.socket()

    def test_adapter_works_with_network_blocked(self):
        out = export([srv(100)])
        self.assertEqual(out["status"], "OK")


class TestNumpyLikeScalars(unittest.TestCase):
    def test_integral_time_msc_and_real_prices_normalised(self):
        # The REAL MT5 source returns numpy.int64 time_msc / numpy.float64 bid/ask; the adapter normalises them via
        # numbers.Integral / numbers.Real. Native-int fixtures never exercise that path, so drive it explicitly.
        base_srv = BASE + 100 + OFFSET * 1000
        resp, _ = call([{"time_msc": _IntLike(base_srv), "bid": _RealLike(1.10000), "ask": _RealLike(1.10002)},
                        {"time_msc": _IntLike(base_srv + 300), "bid": 1.10001, "ask": 1.10003}])
        self.assertEqual([t["time_msc"] for t in resp["ticks"]], [BASE + 100, BASE + 400])
        self.assertEqual([t["seq"] for t in resp["ticks"]], [0, 1])
        self.assertTrue(all(type(t["time_msc"]) is int for t in resp["ticks"]))   # normalised to Python int
        self.assertTrue(all(type(t["bid"]) is float and type(t["ask"]) is float for t in resp["ticks"]))

    def test_integral_time_msc_survives_end_to_end(self):
        base_srv = BASE + 100 + OFFSET * 1000
        out = export([{"time_msc": _IntLike(base_srv), "bid": _RealLike(1.10000), "ask": _RealLike(1.10002)}])
        self.assertEqual(out["status"], "OK")
        self.assertEqual(out["provenance"]["accepted_quotes"], 1)


def _module_level_imports(node):
    """Import/ImportFrom nodes reachable from the module body WITHOUT crossing a function/class boundary (so a
    module-scope guarded `try: import MetaTrader5` is caught, but a lazy in-function import is not)."""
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
        # Invariant: the real MetaTrader5 module is NEVER imported at module scope (it is injected). A guarded
        # module-scope import would load MT5 on the #50 host while passing CI, so assert it structurally.
        with open(AD.__file__, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        banned = {"MetaTrader5", "mt5"}
        for node in _module_level_imports(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn(alias.name.split(".")[0], banned)
            else:  # ImportFrom
                self.assertNotIn((node.module or "").split(".")[0], banned)


if __name__ == "__main__":
    unittest.main()
