"""Fixture tests for the READ-ONLY rates identity-echo safeguard on the MT5 bridge (GFX-TIM-IS6-50-SEAL).
synthetic_test_only.

The safeguard is OPT-IN: /mt5/snapshots/rates?bind_identity=1 attaches the observed (account_login,
account_server, trade_mode) so a governed caller can bind each page to the terminal it verified via
/mt5/snapshots/account. Default (no bind_identity) leaves the response byte-for-byte unchanged. These tests
exercise the two pure helpers and the default-preserving signature WITHOUT MetaTrader5, a terminal, or the
network (the module imports MetaTrader5 lazily, so it loads cleanly here)."""
import importlib.util
import inspect
import os
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_BRIDGE = os.path.join(REPO_ROOT, "scripts", "mt5_signal_bridge.py")


def _load_bridge():
    spec = importlib.util.spec_from_file_location("mt5_signal_bridge_under_test", _BRIDGE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _FakeAccount:
    def __init__(self, login, server, trade_mode):
        self.login = login
        self.server = server
        self.trade_mode = trade_mode


class TestRatesIdentityEcho(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = _load_bridge()

    def test_identity_echo_fields(self):
        echo = self.b.build_rates_identity_echo(_FakeAccount(51763832, "IS6Technologies-Live", 2))
        self.assertEqual(echo, {"account_login": "51763832", "account_server": "IS6Technologies-Live",
                                "trade_mode": 2})

    def test_identity_echo_blank_safe(self):
        echo = self.b.build_rates_identity_echo(_FakeAccount(None, None, None))
        self.assertEqual(echo["account_login"], "")
        self.assertEqual(echo["account_server"], "")
        self.assertIsNone(echo["trade_mode"])

    def test_parse_bind_identity(self):
        self.assertFalse(self.b.parse_bind_identity({}))
        self.assertFalse(self.b.parse_bind_identity({"bind_identity": ["0"]}))
        for truthy in ("1", "true", "TRUE", "yes", "Yes"):
            self.assertTrue(self.b.parse_bind_identity({"bind_identity": [truthy]}), truthy)

    def test_bind_identity_default_off_preserves_response(self):
        # The default-off contract: fetch_ohlc_rates(bind_identity=False) -> response byte-identical to before.
        sig = inspect.signature(self.b.fetch_ohlc_rates)
        self.assertIn("bind_identity", sig.parameters)
        self.assertEqual(sig.parameters["bind_identity"].default, False)


if __name__ == "__main__":
    unittest.main()
