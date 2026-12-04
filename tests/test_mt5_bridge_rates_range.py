"""Fixture tests for the READ-ONLY date-bounded range primitive on the MT5 bridge (GFX-TIM-IS6-50-SEAL,
Part 43). synthetic_test_only.

GET /mt5/snapshots/rates_range adds a copy_rates_range (date-anchored) read beside the existing
copy_rates_from_pos (count/position) read. These tests exercise the PURE helpers and the validation-first
contract WITHOUT MetaTrader5, a terminal, or the network: the module imports MetaTrader5 lazily and the range
function validates BEFORE any MT5 contact, so an invalid request returns its validation error even though no
MT5 is installed here. The count/position path and its helpers are untouched by these tests."""
import importlib.util
import inspect
import os
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BRIDGE = os.path.join(REPO_ROOT, "scripts", "mt5_signal_bridge.py")

_DAY = 86400


def _load_bridge():
    spec = importlib.util.spec_from_file_location("mt5_signal_bridge_range_under_test", _BRIDGE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestParseEpochParam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    def test_valid_integer(self):
        self.assertEqual(self.b.parse_epoch_param({"date_from": ["123"]}, "date_from"), 123)

    def test_absent_is_none(self):
        self.assertIsNone(self.b.parse_epoch_param({}, "date_from"))
        self.assertIsNone(self.b.parse_epoch_param({"date_from": [None]}, "date_from"))

    def test_non_integer_is_none(self):
        self.assertIsNone(self.b.parse_epoch_param({"date_from": ["x"]}, "date_from"))
        self.assertIsNone(self.b.parse_epoch_param({"date_from": [""]}, "date_from"))


class TestValidateRatesRangeParams(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    def test_valid_returns_none(self):
        self.assertIsNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 0, 24 * _DAY))

    def test_missing_symbol(self):
        self.assertIsNotNone(self.b.validate_rates_range_params("", "D1", 0, _DAY))

    def test_bad_timeframe(self):
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "H3", 0, _DAY))

    def test_missing_bounds(self):
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", None, _DAY))
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 0, None))

    def test_non_increasing_bounds(self):
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 200, 200))
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 300, 200))

    def test_range_too_large_is_capped(self):
        # 5001 daily bars exceeds the transport cap; 24 does not.
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 0, 5001 * _DAY))
        self.assertIsNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", 0, 24 * _DAY))

    def test_negative_epoch_rejected(self):
        # Negative epochs raise OSError inside utcfromtimestamp on the Windows host; reject MT5-free, up front.
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", -100, 100))

    def test_out_of_range_epoch_rejected(self):
        # Beyond _MAX_RANGE_EPOCH, datetime.utcfromtimestamp raises ValueError(year out of range) on any platform.
        big = self.b._MAX_RANGE_EPOCH + 1
        self.assertIsNotNone(self.b.validate_rates_range_params("XAUUSD.std", "D1", big - 100, big))
        # exactly at the bound is representable and otherwise valid
        self.assertIsNone(self.b.validate_rates_range_params("XAUUSD.std", "D1",
                                                             self.b._MAX_RANGE_EPOCH - _DAY, self.b._MAX_RANGE_EPOCH))

    def test_missing_tf_seconds_fails_closed(self):
        # A timeframe valid in TIMEFRAME_MAP but absent from _TF_SECONDS must fail CLOSED (never skip the cap).
        b = self.b
        b.TIMEFRAME_MAP["M10"] = 10
        try:
            self.assertIsNotNone(b.validate_rates_range_params("XAUUSD.std", "M10", 0, _DAY))
        finally:
            del b.TIMEFRAME_MAP["M10"]


class TestRangeFunctionContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    def test_validation_runs_before_any_mt5_contact(self):
        # An invalid timeframe must surface the VALIDATION error, not an MT5 import/init error — proving the
        # pure validation runs first (MetaTrader5 is not installed in this venv).
        out = self.b.fetch_ohlc_rates_range("XAUUSD.std", "H3", 0, _DAY)
        self.assertFalse(out["ok"])
        self.assertIn("timeframe", out["error"].lower())
        self.assertNotIn("metatrader5", out["error"].lower())

    def test_non_increasing_bounds_rejected_before_mt5(self):
        out = self.b.fetch_ohlc_rates_range("XAUUSD.std", "D1", 200, 200)
        self.assertFalse(out["ok"])
        self.assertNotIn("metatrader5", out["error"].lower())

    def test_out_of_range_epoch_rejected_before_mt5(self):
        # Finding #1: an out-of-range epoch must surface the MT5-free validation 400, NOT raise inside the MT5
        # call (which would be a 500 after MT5 was initialized). Returns cleanly without touching MetaTrader5.
        big = self.b._MAX_RANGE_EPOCH + 1
        out = self.b.fetch_ohlc_rates_range("XAUUSD.std", "D1", big - 100, big)
        self.assertFalse(out["ok"])
        self.assertNotIn("metatrader5", out["error"].lower())
        neg = self.b.fetch_ohlc_rates_range("XAUUSD.std", "D1", -100, 100)
        self.assertFalse(neg["ok"])
        self.assertNotIn("metatrader5", neg["error"].lower())

    def test_bind_identity_defaults_off(self):
        sig = inspect.signature(self.b.fetch_ohlc_rates_range)
        self.assertIn("bind_identity", sig.parameters)
        self.assertEqual(sig.parameters["bind_identity"].default, False)


class TestRangeConstants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    def test_cap_value(self):
        self.assertEqual(self.b._RATES_RANGE_MAX_BARS, 5000)

    def test_tf_seconds_covers_every_timeframe(self):
        # The bars-cap must be TOTAL: every known timeframe needs a second-count, or a request could evade it.
        self.assertEqual(set(self.b._TF_SECONDS), set(self.b.TIMEFRAME_MAP))


_EXPECTED_LOGIN = "51763832"
_EXPECTED_SERVER = "IS6Technologies-Live"


class _RecordingFetcher:
    """Stands in for fetch_ohlc_rates_range on the route: records every call and returns a canned ok page with the
    expected identity echo (overridable per instance). Lets the route tests prove the fetcher is reached ONLY on an
    allowed request and NEVER on a refusal — without MetaTrader5."""

    def __init__(self, result=None):
        self.calls = []
        self._result = result

    def __call__(self, symbol, timeframe, date_from, date_to, bind_identity=False):
        self.calls.append((symbol, timeframe, date_from, date_to, bind_identity))
        if self._result is not None:
            return dict(self._result)
        return {
            "ok": True, "symbol": symbol, "timeframe": timeframe, "mode": "range",
            "date_from": int(date_from), "date_to": int(date_to), "count": 1,
            "data": [{"time": int(date_from), "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "tick_volume": 1}],
            "account_login": _EXPECTED_LOGIN, "account_server": _EXPECTED_SERVER, "trade_mode": 2,
        }


class _RecordingReader:
    """Stands in for the pre-fetch identity reader: records invocation and returns a canned identity echo."""

    def __init__(self, echo):
        self.calls = 0
        self._echo = echo

    def __call__(self):
        self.calls += 1
        return dict(self._echo)


class TestPilotRatesRangeRoute(unittest.TestCase):
    """Fixture tests for the DEPLOYED pilot gate serve_pilot_rates_range (ADR-0149 Part 44). The route is disabled
    by default and, when enabled, refuses an out-of-scope symbol / wrong timeframe / out-of-range request BEFORE
    any MT5 contact, and a wrong/absent account identity BEFORE any MT5 RATES call, serving an in-scope request via
    the generic internal primitive. All MT5 access is injected, so these run without MetaTrader5."""

    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()
        off = cls.b._PILOT_RR_OFFSET_SECONDS
        cls._off = off
        # Exact approved D1 server-clock bounds (what the governed caller sends; equality is "inside").
        cls._d1_lo = cls.b._utc_iso_to_epoch("2026-11-01T06:00:00Z") + off
        cls._d1_hi = cls.b._utc_iso_to_epoch("2026-11-25T00:00:00Z") + off

    # ---- helpers -----------------------------------------------------------------------------------------------
    def _cfg(self, **over):
        cfg = {
            "enabled": True,
            "expected_login": _EXPECTED_LOGIN,
            "expected_server": _EXPECTED_SERVER,
            "symbol": "XAUUSD.std",
            "offset_seconds": self._off,
            "hard_cap_utc": "2026-11-26T00:00:00Z",
            "bounds_utc": {
                "D1": ("2026-11-01T06:00:00Z", "2026-11-25T00:00:00Z"),
                "H4": ("2026-11-01T06:00:00Z", "2026-11-25T20:00:00Z"),
                "M15": ("2026-11-01T06:00:00Z", "2026-11-25T23:45:00Z"),
            },
        }
        cfg.update(over)
        return cfg

    def _params(self, symbol="XAUUSD.std", tf="D1", dfrom=None, dto=None):
        if dfrom is None:
            dfrom = self._d1_lo
        if dto is None:
            dto = self._d1_hi
        return {"symbol": [symbol], "timeframe": [tf],
                "date_from": [str(dfrom)], "date_to": [str(dto)], "bind_identity": ["1"]}

    def _ident_ok(self):
        return _RecordingReader({"ok": True, "account_login": _EXPECTED_LOGIN,
                                 "account_server": _EXPECTED_SERVER, "trade_mode": 2})

    def _ident_wrong(self):
        return _RecordingReader({"ok": True, "account_login": "99999999",
                                 "account_server": _EXPECTED_SERVER, "trade_mode": 2})

    def _assert_value_blind(self, resp):
        # A gated refusal carries only ok + error, and never echoes the expected login/server.
        self.assertEqual(set(resp), {"ok", "error"})
        blob = str(resp)
        self.assertNotIn(_EXPECTED_LOGIN, blob)
        self.assertNotIn(_EXPECTED_SERVER, blob)

    # ---- deployment gate (disabled by default / fail closed) ---------------------------------------------------
    def test_load_config_disabled_by_default(self):
        saved = os.environ.pop("MT5_RATES_RANGE_PILOT_ENABLED", None)
        try:
            self.assertIsNone(self.b.load_pilot_rates_range_config())
        finally:
            if saved is not None:
                os.environ["MT5_RATES_RANGE_PILOT_ENABLED"] = saved

    def test_load_config_enabled_from_env(self):
        prev = {k: os.environ.get(k) for k in
                ("MT5_RATES_RANGE_PILOT_ENABLED", "MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN",
                 "MT5_RATES_RANGE_PILOT_EXPECTED_SERVER")}
        os.environ["MT5_RATES_RANGE_PILOT_ENABLED"] = "1"
        os.environ["MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN"] = _EXPECTED_LOGIN
        os.environ["MT5_RATES_RANGE_PILOT_EXPECTED_SERVER"] = _EXPECTED_SERVER
        try:
            cfg = self.b.load_pilot_rates_range_config()
            self.assertIsNotNone(cfg)
            self.assertTrue(cfg["enabled"])
            self.assertEqual(cfg["symbol"], "XAUUSD.std")
            self.assertEqual(set(cfg["bounds_utc"]), {"D1", "H4", "M15"})
            self.assertEqual(cfg["expected_login"], _EXPECTED_LOGIN)
            self.assertEqual(cfg["expected_server"], _EXPECTED_SERVER)
        finally:
            for k, v in prev.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_disabled_route_refused_without_touching_mt5(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config={"enabled": False}, identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 403)
        self.assertEqual(resp["error"], "rates_range_pilot_disabled")
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])
        self._assert_value_blind(resp)

    def test_misconfigured_enabled_without_identity_refused(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(expected_login=""), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 503)
        self.assertEqual(resp["error"], "rates_range_pilot_misconfigured")
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])

    # ---- out-of-scope refused BEFORE any MT5 contact -----------------------------------------------------------
    def test_out_of_scope_symbol_refused_before_any_mt5(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(symbol="EURUSD"), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 400)
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])
        self._assert_value_blind(resp)

    def test_wrong_timeframe_refused_before_any_mt5(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        for tf in ("H1", "M5", "W1"):
            with self.subTest(tf=tf):
                status, resp = self.b.serve_pilot_rates_range(
                    self._params(tf=tf), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
                self.assertEqual(status, 400)
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])

    def test_out_of_range_refused_before_any_mt5(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        cases = [
            ("below_floor", self._d1_lo - 1, self._d1_hi),       # start one second before the approved floor
            ("above_cap", self._d1_lo, self._d1_hi + 1),         # end one second past the approved (hard-cap) ceiling
        ]
        for name, df, dt in cases:
            with self.subTest(case=name):
                status, resp = self.b.serve_pilot_rates_range(
                    self._params(dfrom=df, dto=dt), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
                self.assertEqual(status, 400)
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])

    def test_exact_approved_bounds_accepted(self):
        # Equality IS "inside": the governed caller sends exactly the approved bounds, so they must pass the gate.
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 200)
        self.assertEqual(len(fetcher.calls), 1)

    # ---- wrong / absent identity refused BEFORE any RATES call -------------------------------------------------
    def test_wrong_account_refused_before_any_rates_call(self):
        reader, fetcher = self._ident_wrong(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 403)
        self.assertEqual(resp["error"], "account_identity_mismatch")
        self.assertEqual(reader.calls, 1)           # identity WAS read...
        self.assertEqual(fetcher.calls, [])         # ...but NO rates call was made
        self._assert_value_blind(resp)

    def test_identity_unavailable_refused_before_any_rates_call(self):
        reader = _RecordingReader({"ok": False, "error": "mt5_init_failed"})
        fetcher = _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 502)
        self.assertEqual(reader.calls, 1)           # the reader WAS consulted (the 502 is from an unavailable identity)
        self.assertEqual(fetcher.calls, [])
        self._assert_value_blind(resp)

    def test_non_live_account_refused_at_precheck_and_echo(self):
        # The live-account requirement (trade_mode==2) must be enforced at BOTH the pre-check and the echo re-check.
        # Pre-check: identity matches login+server but is a DEMO account (trade_mode 0) -> refuse, no rates call.
        reader_demo = _RecordingReader({"ok": True, "account_login": _EXPECTED_LOGIN,
                                        "account_server": _EXPECTED_SERVER, "trade_mode": 0})
        fetcher = _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader_demo, rates_fetcher=fetcher)
        self.assertEqual(status, 403)
        self.assertEqual(resp["error"], "account_identity_mismatch")
        self.assertEqual(fetcher.calls, [])
        # Echo path: pre-check is live, but the fetched page echoes a non-live trade_mode -> refuse (do not return bars).
        page_demo = _RecordingFetcher(result={
            "ok": True, "symbol": "XAUUSD.std", "timeframe": "D1", "mode": "range",
            "date_from": self._d1_lo, "date_to": self._d1_hi, "count": 0, "data": [],
            "account_login": _EXPECTED_LOGIN, "account_server": _EXPECTED_SERVER, "trade_mode": 0,
        })
        status2, resp2 = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=self._ident_ok(), rates_fetcher=page_demo)
        self.assertEqual(status2, 403)
        self.assertEqual(resp2["error"], "account_identity_mismatch")

    def test_fetcher_failure_surfaces_400(self):
        # An in-scope, identity-bound request whose underlying fetch fails must surface the fetch error as 400,
        # not a false 200.
        reader = self._ident_ok()
        fetcher = _RecordingFetcher(result={"ok": False, "error": "Failed to fetch rates: (-1, 'x')"})
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 400)
        self.assertFalse(resp["ok"])
        self.assertEqual(len(fetcher.calls), 1)

    def test_misconfigured_missing_server_refused(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(expected_server=""), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 503)
        self.assertEqual(resp["error"], "rates_range_pilot_misconfigured")
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])

    # ---- the REAL default path: config=None -> load_pilot_rates_range_config (env-driven) ----------------------
    def _with_pilot_env(self, enabled, **extra):
        """Context-free env setter/restorer helper; returns a restore() callable."""
        keys = ("MT5_RATES_RANGE_PILOT_ENABLED", "MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN",
                "MT5_RATES_RANGE_PILOT_EXPECTED_SERVER")
        prev = {k: os.environ.get(k) for k in keys}
        for k in keys:
            os.environ.pop(k, None)
        if enabled:
            os.environ["MT5_RATES_RANGE_PILOT_ENABLED"] = "1"
            os.environ["MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN"] = extra.get("login", _EXPECTED_LOGIN)
            os.environ["MT5_RATES_RANGE_PILOT_EXPECTED_SERVER"] = extra.get("server", _EXPECTED_SERVER)

        def restore():
            for k, v in prev.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return restore

    def test_default_path_disabled_when_env_unset(self):
        # The REAL deployed handler calls serve with NO config= -> load_pilot_rates_range_config(). Env unset -> 403.
        restore = self._with_pilot_env(enabled=False)
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        try:
            status, resp = self.b.serve_pilot_rates_range(
                self._params(), identity_reader=reader, rates_fetcher=fetcher)
        finally:
            restore()
        self.assertEqual(status, 403)
        self.assertEqual(resp["error"], "rates_range_pilot_disabled")
        self.assertEqual(reader.calls, 0)
        self.assertEqual(fetcher.calls, [])

    def test_default_path_allowed_uses_real_module_constants(self):
        # config=None forces serve to build the scope from the MODULE's real _PILOT_RR_* constants (not an injected
        # _cfg copy). An in-scope request over the module's own approved D1 bounds must pass end-to-end (MT5 injected).
        restore = self._with_pilot_env(enabled=True)
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        try:
            status, resp = self.b.serve_pilot_rates_range(
                self._params(), identity_reader=reader, rates_fetcher=fetcher)
        finally:
            restore()
        self.assertEqual(status, 200)
        self.assertEqual(len(fetcher.calls), 1)
        self.assertEqual(fetcher.calls[0], ("XAUUSD.std", "D1", self._d1_lo, self._d1_hi, True))

    def test_default_path_whitespace_identity_is_misconfigured(self):
        # A whitespace-only expected identity must be treated as UNSET (503 misconfigured), not a per-request 403.
        restore = self._with_pilot_env(enabled=True, login="   ")
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        try:
            status, resp = self.b.serve_pilot_rates_range(
                self._params(), identity_reader=reader, rates_fetcher=fetcher)
        finally:
            restore()
        self.assertEqual(status, 503)
        self.assertEqual(resp["error"], "rates_range_pilot_misconfigured")
        self.assertEqual(fetcher.calls, [])

    # ---- allowed request reaches the generic internal primitive (the existing data path) -----------------------
    def test_allowed_request_reaches_primitive_and_returns_rows(self):
        reader, fetcher = self._ident_ok(), _RecordingFetcher()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=fetcher)
        self.assertEqual(status, 200)
        self.assertTrue(resp["ok"])
        # The fetcher (the generic primitive stand-in) was reached exactly once, with the validated args and the
        # read-only identity echo turned on — the allowed request flows into the existing primitive/staging path.
        self.assertEqual(len(fetcher.calls), 1)
        self.assertEqual(fetcher.calls[0], ("XAUUSD.std", "D1", self._d1_lo, self._d1_hi, True))
        # The returned page has the SAME row shape the existing UTC-conversion path consumes (time/open/.../tick_volume).
        self.assertEqual(resp["mode"], "range")
        self.assertEqual(set(resp["data"][0]), {"time", "open", "high", "low", "close", "tick_volume"})

    def test_echoed_identity_mismatch_refused(self):
        # Belt & suspenders: the pre-check passes but the FETCHED page echoes a different server -> refuse, do not
        # return another account's bars (models a terminal that changed account between the check and the fetch).
        bad_page = _RecordingFetcher(result={
            "ok": True, "symbol": "XAUUSD.std", "timeframe": "D1", "mode": "range",
            "date_from": self._d1_lo, "date_to": self._d1_hi, "count": 0, "data": [],
            "account_login": _EXPECTED_LOGIN, "account_server": "SomeOther-Live", "trade_mode": 2,
        })
        reader = self._ident_ok()
        status, resp = self.b.serve_pilot_rates_range(
            self._params(), config=self._cfg(), identity_reader=reader, rates_fetcher=bad_page)
        self.assertEqual(status, 403)
        self.assertEqual(resp["error"], "account_identity_mismatch")

    # ---- the gate's OWN body emits no logs (even at DEBUG) on any disposition -----------------------------------
    def test_serve_emits_no_logs(self):
        # Scope: this proves serve_pilot_rates_range's OWN body is silent at DEBUG and below for the disabled,
        # out-of-scope, wrong-account and allowed dispositions (with MT5 injected). The identity attach on the REAL
        # path goes through the shared guarded_initialize, whose standard masked-login + server audit line is
        # pre-existing and out of this unit's scope (see the handler docstring). DEBUG level catches a sub-INFO leak.
        with self.assertNoLogs(self.b.logger.name, level="DEBUG"):
            self.b.serve_pilot_rates_range(self._params(), config={"enabled": False},
                                           identity_reader=self._ident_ok(), rates_fetcher=_RecordingFetcher())
            self.b.serve_pilot_rates_range(self._params(symbol="EURUSD"), config=self._cfg(),
                                           identity_reader=self._ident_ok(), rates_fetcher=_RecordingFetcher())
            self.b.serve_pilot_rates_range(self._params(), config=self._cfg(),
                                           identity_reader=self._ident_wrong(), rates_fetcher=_RecordingFetcher())
            self.b.serve_pilot_rates_range(self._params(), config=self._cfg(),
                                           identity_reader=self._ident_ok(), rates_fetcher=_RecordingFetcher())


class TestPilotScopeConstants(unittest.TestCase):
    """Pin the APPROVED governance scope to independent literals, so widening the window, moving the hard cap, or
    changing the server-clock offset in the source FAILS a test (the serve tests inject a _cfg copy, so they alone
    cannot catch a drift in the real module constants). Epoch oracles are hand-computed, NOT via the module helper."""

    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    # Independent epoch oracle (hand-computed from the approved ISO bounds; see the Part-44 bounds derivation).
    _FLOOR_UTC = 1793512800          # 2026-11-01T06:00:00Z  (+2 regime start; the approved floor)
    _D1_HI_UTC = 1795564800          # 2026-11-25T00:00:00Z
    _H4_HI_UTC = 1795636800          # 2026-11-25T20:00:00Z
    _M15_HI_UTC = 1795650300         # 2026-11-25T23:45:00Z
    _CAP_UTC = 1795651200            # 2026-11-26T00:00:00Z  (hard cap)
    _OFFSET = 7200

    def test_symbol_offset_and_cap_literals(self):
        self.assertEqual(self.b._PILOT_RR_SYMBOL, "XAUUSD.std")
        self.assertEqual(self.b._PILOT_RR_OFFSET_SECONDS, self._OFFSET)
        self.assertEqual(self.b._PILOT_RR_HARD_CAP_UTC, "2026-11-26T00:00:00Z")

    def test_bounds_utc_are_the_approved_iso_pairs(self):
        self.assertEqual(self.b._PILOT_RR_BOUNDS_UTC, {
            "D1": ("2026-11-01T06:00:00Z", "2026-11-25T00:00:00Z"),
            "H4": ("2026-11-01T06:00:00Z", "2026-11-25T20:00:00Z"),
            "M15": ("2026-11-01T06:00:00Z", "2026-11-25T23:45:00Z"),
        })

    def test_module_helper_matches_independent_oracle(self):
        # Cross-check the module's _utc_iso_to_epoch against hand-computed literals (RULE 11: a positive control).
        self.assertEqual(self.b._utc_iso_to_epoch("2026-11-01T06:00:00Z"), self._FLOOR_UTC)
        self.assertEqual(self.b._utc_iso_to_epoch("2026-11-25T00:00:00Z"), self._D1_HI_UTC)
        self.assertEqual(self.b._utc_iso_to_epoch("2026-11-25T20:00:00Z"), self._H4_HI_UTC)
        self.assertEqual(self.b._utc_iso_to_epoch("2026-11-25T23:45:00Z"), self._M15_HI_UTC)
        self.assertEqual(self.b._utc_iso_to_epoch("2026-11-26T00:00:00Z"), self._CAP_UTC)

    def test_each_upper_bound_is_hard_cap_minus_one_bar(self):
        # The per-TF ceiling must be exactly cap - one bar, so no requested bar can open at/after the hard cap.
        self.assertEqual(self._D1_HI_UTC, self._CAP_UTC - 86400)
        self.assertEqual(self._H4_HI_UTC, self._CAP_UTC - 14400)
        self.assertEqual(self._M15_HI_UTC, self._CAP_UTC - 900)

    def test_validator_accepts_exact_server_clock_literals_and_rejects_one_second_outside(self):
        # Build the server-clock boundary from LITERALS (oracle + offset), independent of the module helper, and
        # assert the real validate_pilot_rates_range_request accepts the exact approved D1 window and rejects just
        # outside it on either side.
        lo = self._FLOOR_UTC + self._OFFSET          # 1793520000
        hi = self._D1_HI_UTC + self._OFFSET          # 1795572000
        self.assertEqual((lo, hi), (1793520000, 1795572000))
        real_cfg = {
            "symbol": self.b._PILOT_RR_SYMBOL, "offset_seconds": self.b._PILOT_RR_OFFSET_SECONDS,
            "bounds_utc": dict(self.b._PILOT_RR_BOUNDS_UTC),
        }
        v = self.b.validate_pilot_rates_range_request
        self.assertIsNone(v(real_cfg, symbol="XAUUSD.std", timeframe="D1", date_from=lo, date_to=hi))
        self.assertIsNotNone(v(real_cfg, symbol="XAUUSD.std", timeframe="D1", date_from=lo - 1, date_to=hi))
        self.assertIsNotNone(v(real_cfg, symbol="XAUUSD.std", timeframe="D1", date_from=lo, date_to=hi + 1))


if __name__ == "__main__":
    unittest.main()
