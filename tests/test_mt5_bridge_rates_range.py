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


if __name__ == "__main__":
    unittest.main()
