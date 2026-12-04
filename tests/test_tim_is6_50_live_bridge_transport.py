"""Synthetic tests for the live MT5-bridge transport (GFX-TIM-IS6-50-SEAL, ADR-0140). synthetic_test_only.

Proves, against a FAKE in-process bridge with EXTERNAL NETWORK DISABLED (socket.socket raises for the whole
suite; the default urllib path is never used): authentication (token sent + required), bounded paging, timeouts,
identity-mismatch rejection (end-to-end through the capture driver), and metadata-only output. No network, MT5,
broker, credential, or live dependency.
"""
import json
import os
import socket
import sys
import unittest
import urllib.request  # noqa: F401 - imported BEFORE socket.socket is patched so ssl/http.client load cleanly
from urllib.parse import parse_qs, urlparse

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_live_bridge_transport as LB  # noqa: E402
from research.market_data import tim_is6_50_sealed_capture as C  # noqa: E402
from research.market_data import tim_is6_50_sealed_runner as R  # noqa: E402
from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402

OPEN = C.OPENING_START_UTC
CUTOFF = "2026-11-30T02:00:00Z"
ASOF = "2026-11-30T02:00:00Z"
START_MIN = R._em(OPEN)
CUTOFF_MIN = R._em(CUTOFF)
GOOD_TOKEN = "synthetic-agent-token"
FORBIDDEN = ('"open"', '"high"', '"low"', '"close"', '"bars"', '"rows"', '"ndjson"', '"payload"')


class FakeBridge:
    """In-process fake of the #50 bridge. ``http_get(url, headers, timeout_s) -> (status, bytes)``. No network."""

    def __init__(self, *, minutes, identity=None, token=GOOD_TOKEN, broken=None):
        self.bars = {m: R._synthetic_bar(m) for m in minutes}
        self.identity = identity or {"account_login": C.EXPECTED_LOGIN, "account_server": C.SERVER_IDENTITY,
                                     "trade_mode": 2}
        self.token = token
        self.broken = broken
        self.calls = []
        self.last_timeout = None

    def http_get(self, url, headers, timeout_s):
        self.calls.append((url, dict(headers), timeout_s))
        self.last_timeout = timeout_s
        if headers.get(LB.AGENT_TOKEN_HEADER) != self.token:
            return 401, b'{"ok": false, "error": "unauthorized"}'
        if self.broken == "timeout":
            raise TimeoutError("synthetic timeout")
        if self.broken == "badjson":
            return 200, b"not json at all"
        if self.broken == "jsonarray":
            return 200, b"[1, 2, 3]"           # valid JSON, but not an object
        p = urlparse(url)
        q = parse_qs(p.query)
        if p.path.endswith("/mt5/snapshots/account"):
            if self.broken in ("http500", "account_http500"):
                return 500, b'{"ok": false}'
            return 200, json.dumps({"ok": True, **self.identity}).encode()
        if p.path.endswith("/mt5/snapshots/rates"):
            if self.broken in ("http500", "rates_http500"):
                return 500, b'{"ok": false}'
            count = int(q["count"][0])
            start_pos = int(q["start_pos"][0])
            asc = [self.bars[m] for m in sorted(self.bars)]
            hi = len(asc) - start_pos
            lo = max(0, hi - count)
            page = [dict(b) for b in asc[lo:hi]] if hi > 0 else []
            resp = {"ok": True, "symbol": q["symbol"][0], "timeframe": q["timeframe"][0],
                    "count": len(page), "data": page, **self.identity}
            if "bind_identity" not in q:              # transport MUST request the echo, or identity is absent
                for k in ("account_login", "account_server", "trade_mode"):
                    resp.pop(k, None)
            return 200, json.dumps(resp).encode()
        if p.path.endswith("/mt5/snapshots/rates_range"):
            if self.broken in ("http500", "rates_range_http500"):
                return 500, b'{"ok": false}'
            df = int(q["date_from"][0])
            dt = int(q["date_to"][0])
            page = [{"time": df, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "tick_volume": 1},
                    {"time": dt, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "tick_volume": 1}]
            resp = {"ok": True, "symbol": q["symbol"][0], "timeframe": q["timeframe"][0], "mode": "range",
                    "date_from": df, "date_to": dt, "count": len(page), "data": page, **self.identity}
            if "bind_identity" not in q:
                for k in ("account_login", "account_server", "trade_mode"):
                    resp.pop(k, None)
            return 200, json.dumps(resp).encode()
        return 404, b'{"ok": false}'


class _NetworkDisabled(unittest.TestCase):
    def setUp(self):
        self._orig_socket = socket.socket

        def _blocked(*a, **k):
            raise AssertionError("external network is disabled in this test suite")
        socket.socket = _blocked

    def tearDown(self):
        socket.socket = self._orig_socket


def _transport(fake, token=GOOD_TOKEN, timeout_s=5.0, max_count=LB.DEFAULT_MAX_COUNT):
    return LB.LiveBridgeTransport(base_url="https://bridge.internal", agent_token=token, timeout_s=timeout_s,
                                  http_get=fake.http_get, max_count=max_count)


class TestConstruction(_NetworkDisabled):
    def test_missing_auth_or_url_fails_closed(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        for kw in ({"agent_token": ""}, {"base_url": ""}, {"base_url": "ftp://x"}, {"timeout_s": 0}):
            with self.assertRaises(LB.LiveBridgeError):
                LB.LiveBridgeTransport(base_url=kw.get("base_url", "https://b"), agent_token=kw.get("agent_token", "t"),
                                       timeout_s=kw.get("timeout_s", 5.0), http_get=f.http_get)

    def test_max_count_bound_rejected_at_construction(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        for mc in (0, 2000):
            with self.assertRaises(LB.LiveBridgeError):
                LB.LiveBridgeTransport(base_url="https://b", agent_token="t", timeout_s=5.0,
                                       http_get=f.http_get, max_count=mc)


class TestNetworkGuard(_NetworkDisabled):
    def test_guard_actually_fires(self):   # RULE-11 positive control for "external network disabled"
        with self.assertRaises(AssertionError):
            socket.socket()


class TestAuth(_NetworkDisabled):
    def test_token_is_sent_on_every_request(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        snap = _transport(f).account_snapshot()
        self.assertTrue(snap["ok"])
        self.assertEqual(f.calls[-1][1].get(LB.AGENT_TOKEN_HEADER), GOOD_TOKEN)

    def test_wrong_token_is_rejected(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        with self.assertRaises(LB.LiveBridgeError):
            _transport(f, token="wrong-token").account_snapshot()

    def test_token_sent_on_rates_and_wrong_token_rejected_on_rates(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        _transport(f).rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0, timeout_s=5.0)
        self.assertEqual(f.calls[-1][1].get(LB.AGENT_TOKEN_HEADER), GOOD_TOKEN)
        with self.assertRaises(LB.LiveBridgeError):
            _transport(f, token="nope").rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0,
                                              timeout_s=5.0)


class TestBoundedPagingAndTimeout(_NetworkDisabled):
    def test_count_is_bounded(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f)
        with self.assertRaises(LB.LiveBridgeError):
            t.rates(symbol="EURUSD.std", timeframe="M1", count=2000, start_pos=0, timeout_s=5.0)
        with self.assertRaises(LB.LiveBridgeError):
            t.rates(symbol="EURUSD.std", timeframe="M1", count=0, start_pos=0, timeout_s=5.0)

    def test_timeout_is_passed_through(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        _transport(f).rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0, timeout_s=3.5)
        self.assertEqual(f.last_timeout, 3.5)

    def test_transport_timeout_raises(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN), broken="timeout")
        with self.assertRaises(LB.LiveBridgeError):
            _transport(f).rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0, timeout_s=5.0)

    def test_http_error_and_badjson_fail_closed(self):
        with self.assertRaises(LB.LiveBridgeError):
            _transport(FakeBridge(minutes=range(START_MIN, CUTOFF_MIN), broken="http500")).account_snapshot()
        with self.assertRaises(LB.LiveBridgeError):
            _transport(FakeBridge(minutes=range(START_MIN, CUTOFF_MIN), broken="badjson")).account_snapshot()

    def test_bind_identity_is_always_requested(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        page = _transport(f).rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0, timeout_s=5.0)
        self.assertIn("account_login", page)   # present only because the transport sent bind_identity=1
        self.assertIn("bind_identity=1", f.calls[-1][0])

    def test_start_pos_is_bounded_before_any_request(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f)
        for sp in (-1, 1.5, True):
            with self.assertRaises(LB.LiveBridgeError):
                t.rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=sp, timeout_s=5.0)
        self.assertEqual(f.calls, [])   # rejected before any http_get

    def test_per_call_timeout_revalidated_before_any_request(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f)
        for to in (0, -1):
            with self.assertRaises(LB.LiveBridgeError):
                t.rates(symbol="EURUSD.std", timeframe="M1", count=10, start_pos=0, timeout_s=to)
        self.assertEqual(f.calls, [])

    def test_custom_max_count_is_honoured_not_hardcoded(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f, max_count=5)
        with self.assertRaises(LB.LiveBridgeError):
            t.rates(symbol="EURUSD.std", timeframe="M1", count=6, start_pos=0, timeout_s=5.0)
        self.assertTrue(t.rates(symbol="EURUSD.std", timeframe="M1", count=5, start_pos=0, timeout_s=5.0)["ok"])

    def test_valid_json_but_not_object_fails_closed(self):
        with self.assertRaises(LB.LiveBridgeError):
            _transport(FakeBridge(minutes=range(START_MIN, CUTOFF_MIN), broken="jsonarray")).account_snapshot()


def _run(fake, *, store, binding=None):
    pin, cid = R.build_synthetic_pin("24x7")
    return R.run_oneshot(transport=_transport(fake), store=store, calendar_pin_store=pin, calendar_id=cid,
                         cutoff_utc=CUTOFF, as_of_utc=ASOF, code_commit="synthetic",
                         confirm_binding=binding or R.APPROVED_BINDING, timeout_s=5.0)


class TestEndToEndViaCapture(_NetworkDisabled):
    def test_identity_mismatch_rejected(self):
        bad = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN),
                         identity={"account_login": "99999999", "account_server": C.SERVER_IDENTITY, "trade_mode": 2})
        with self.assertRaises(C.IdentityMismatchError):
            _run(bad, store=S.InMemorySealedStore())

    def test_metadata_only_output_and_seal(self):
        good = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))
        out = _run(good, store=S.InMemorySealedStore())
        self.assertEqual(out["status"], "SEALED")
        self.assertEqual(out["coverage_verdict"], "COMPLETE")
        self.assertEqual(out["row_count"], 120)
        blob = json.dumps(out)
        for bad in FORBIDDEN:
            self.assertNotIn(bad, blob)

    def test_http_failure_during_rates_is_a_failed_page_fail_closed(self):
        f = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN), broken="rates_http500")
        with self.assertRaises(C.TransportError):   # BEFORE snapshot ok; a failed rates page, max_failed_pages=0
            _run(f, store=S.InMemorySealedStore())

    def test_account_snapshot_failure_fails_closed_nothing_sealed(self):
        f = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN), broken="account_http500")
        st = S.InMemorySealedStore()
        with self.assertRaises(LB.LiveBridgeError):   # a down bridge aborts before any seal
            _run(f, store=st)
        with self.assertRaises(S.SealedStoreError):
            st.read_receipt(artifact_key=C._artifact_key(START_MIN, CUTOFF_MIN))


class TestRatesRange(_NetworkDisabled):
    """Part-43: the date-bounded rates_range transport method. Fail-closed on bad bounds BEFORE any request;
    identity echo always requested; params transported verbatim; the count/position rates path is untouched."""

    def test_params_and_bind_identity_sent(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        page = _transport(f).rates_range(symbol="XAUUSD.std", timeframe="D1",
                                         date_from=100, date_to=200, timeout_s=5.0)
        self.assertTrue(page["ok"])
        self.assertEqual(page["mode"], "range")
        self.assertIn("account_login", page)              # present only because bind_identity=1 was sent
        url = f.calls[-1][0]
        for frag in ("date_from=100", "date_to=200", "bind_identity=1", "timeframe=D1", "symbol=XAUUSD.std"):
            self.assertIn(frag, url)

    def test_non_integer_bounds_rejected_before_request(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f)
        for df, dt in ((1.5, 200), (100, "x"), (None, 200), (True, 200), (100, 2.0)):
            with self.assertRaises(LB.LiveBridgeError):
                t.rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=df, date_to=dt, timeout_s=5.0)
        self.assertEqual(f.calls, [])                     # rejected before any http_get

    def test_non_increasing_bounds_rejected_before_request(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(f)
        for df, dt in ((200, 200), (300, 200)):
            with self.assertRaises(LB.LiveBridgeError):
                t.rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=df, date_to=dt, timeout_s=5.0)
        self.assertEqual(f.calls, [])

    def test_timeout_passed_and_revalidated(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        _transport(f).rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=100, date_to=200, timeout_s=3.5)
        self.assertEqual(f.last_timeout, 3.5)
        g = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        t = _transport(g)
        for to in (0, -1):
            with self.assertRaises(LB.LiveBridgeError):
                t.rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=100, date_to=200, timeout_s=to)
        self.assertEqual(g.calls, [])

    def test_auth_sent_and_wrong_token_rejected(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN))
        _transport(f).rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=100, date_to=200, timeout_s=5.0)
        self.assertEqual(f.calls[-1][1].get(LB.AGENT_TOKEN_HEADER), GOOD_TOKEN)
        with self.assertRaises(LB.LiveBridgeError):
            _transport(f, token="nope").rates_range(symbol="XAUUSD.std", timeframe="D1",
                                                    date_from=100, date_to=200, timeout_s=5.0)

    def test_http_error_fails_closed(self):
        f = FakeBridge(minutes=range(START_MIN, CUTOFF_MIN), broken="rates_range_http500")
        with self.assertRaises(LB.LiveBridgeError):
            _transport(f).rates_range(symbol="XAUUSD.std", timeframe="D1", date_from=100, date_to=200, timeout_s=5.0)


class TestDefaultPathNeedsNetwork(_NetworkDisabled):
    def test_default_http_get_requires_network_which_is_disabled(self):
        # No injected http_get -> the default urllib path. External network is disabled suite-wide (the socket
        # guard), so the default path fails CLOSED as a LiveBridgeError instead of reaching any host.
        t = LB.LiveBridgeTransport(base_url="https://bridge.invalid", agent_token="t", timeout_s=5.0)
        with self.assertRaises(LB.LiveBridgeError):
            t.account_snapshot()


if __name__ == "__main__":
    unittest.main()
