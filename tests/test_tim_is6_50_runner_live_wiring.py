"""Synthetic tests for the runner's live-bridge wiring (GFX-TIM-IS6-50-SEAL, ADR-0140). synthetic_test_only.

Proves, against a FAKE bridge with EXTERNAL NETWORK DISABLED (socket guard): live mode is DISABLED by default and
needs explicit --activate-live-read; EVERY failed preflight check makes ZERO network calls (the transport is never
even built); output is metadata-only; and the agent token is taken from the environment only -- never a CLI
argument, never in output. No network, MT5, broker, or live read occurs.
"""
import io
import json
import os
import socket
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_live_bridge_transport as LB  # noqa: E402
from research.market_data import tim_is6_50_sealed_capture as C  # noqa: E402
from research.market_data import tim_is6_50_sealed_runner as R  # noqa: E402
from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402

CUTOFF = "2026-11-30T02:00:00Z"
ASOF = "2026-11-30T02:00:00Z"
START_MIN = R._em("2026-11-30T00:00:00Z")
CUTOFF_MIN = R._em(CUTOFF)
TOKEN = "synthetic-agent-token-NOT-A-REAL-CREDENTIAL"
FORBIDDEN = ('"open"', '"high"', '"low"', '"close"', '"bars"', '"rows"', '"payload"', TOKEN)


def _no_socket(*a, **k):
    raise AssertionError("external network is disabled in this test suite")


def _approved_pin_file(d):
    weekly = {str(x): [["00:00", "24:00"]] for x in range(1, 8)}
    cal = {"schema_version": "1.0", "calendar_id": "is6-eurusd-m1-live-test", "source_id": "synthetic",
           "iana_timezone": "Etc/UTC", "timeframe_seconds": 60,
           "utc_offset_rules": [{"effective_from_utc": "1970-01-01T00:00:00Z", "offset_seconds": 0, "label": "UTC"}],
           "weekly_sessions_local": weekly, "holidays": [], "exceptional_sessions_local": {}}
    pin = {"schema_version": "1.0", "calendars": [{"calendar_id": cal["calendar_id"],
           "calendar_digest": CAL.calendar_digest(cal), "status": "approved", "calendar": cal}]}
    p = os.path.join(d, "pin.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(pin, fh)
    return p, cal["calendar_id"]


_DROP = object()   # sentinel: omit a CLI flag entirely from the argv


class FakeBridge:
    def __init__(self, *, minutes, identity=None, token=TOKEN, broken=None):
        self.bars = {m: R._synthetic_bar(m) for m in minutes}
        self.identity = identity or {"account_login": C.EXPECTED_LOGIN, "account_server": C.SERVER_IDENTITY,
                                     "trade_mode": 2}
        self.token = token
        self.broken = broken
        self.http_calls = []

    def http_get(self, url, headers, timeout_s):
        self.http_calls.append(url)
        if headers.get(LB.AGENT_TOKEN_HEADER) != self.token:
            return 401, b'{"ok": false}'
        from urllib.parse import parse_qs, urlparse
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
            sp = int(q["start_pos"][0])
            asc = [self.bars[m] for m in sorted(self.bars)]
            hi = len(asc) - sp
            lo = max(0, hi - count)
            pg = [dict(b) for b in asc[lo:hi]] if hi > 0 else []
            return 200, json.dumps({"ok": True, "symbol": q["symbol"][0], "timeframe": q["timeframe"][0],
                                    "count": len(pg), "data": pg, **self.identity}).encode()
        return 404, b"{}"


class _LiveWiringBase(unittest.TestCase):
    def setUp(self):
        # Block the full external-egress surface (socket construction, DNS, and the high-level connector), not
        # just socket(), so any accidental real network in this suite fails loudly.
        self._net = {n: getattr(socket, n) for n in ("socket", "getaddrinfo", "create_connection")}
        socket.socket = _no_socket
        socket.getaddrinfo = _no_socket
        socket.create_connection = _no_socket
        self._orig_env = {k: os.environ.get(k) for k in (R.AGENT_TOKEN_ENV, R.BRIDGE_ALLOWED_ENDPOINT_ENV)}
        os.environ[R.AGENT_TOKEN_ENV] = TOKEN
        os.environ[R.BRIDGE_ALLOWED_ENDPOINT_ENV] = "https://bridge.internal"   # pins the happy-path endpoint
        self._tmp = tempfile.TemporaryDirectory()
        self.d = self._tmp.name
        self.pin, self.cid = _approved_pin_file(self.d)
        self.factory_calls = []
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))
        self._orig_factory = R._build_live_transport

        def _recording_factory(bridge_url, agent_token, timeout_s, page_rows):
            self.factory_calls.append((bridge_url, agent_token, timeout_s, page_rows))
            return LB.LiveBridgeTransport(base_url=bridge_url, agent_token=agent_token, timeout_s=timeout_s,
                                          max_count=page_rows, http_get=self.fake.http_get)
        R._build_live_transport = _recording_factory

    def tearDown(self):
        for n, v in self._net.items():
            setattr(socket, n, v)
        R._build_live_transport = self._orig_factory
        self._tmp.cleanup()
        for k, v in self._orig_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _argv(self, activate=True, cutoff=CUTOFF, asof=ASOF, binding=None, sealed_root=None,
              url="https://bridge.internal", page_rows=None, max_pages=None, timeout="5",
              calendar_pin=None, calendar_id=None, extra=None):
        a = ["--source", "live-bridge", "--cutoff-utc", cutoff, "--as-of-utc", asof,
             "--sealed-root", sealed_root if sealed_root is not None else os.path.join(self.d, "sealed"),
             "--confirm-binding", binding if binding is not None else R.APPROVED_BINDING,
             "--code-commit", "x", "--timeout-s", timeout, "--bridge-url", url]
        cp = self.pin if calendar_pin is None else calendar_pin
        ci = self.cid if calendar_id is None else calendar_id
        if cp is not _DROP:
            a += ["--calendar-pin", cp]
        if ci is not _DROP:
            a += ["--calendar-id", ci]
        if activate:
            a.append("--activate-live-read")
        if page_rows is not None:
            a += ["--page-rows", str(page_rows)]
        if max_pages is not None:
            a += ["--max-pages", str(max_pages)]
        if extra:
            a += extra
        return a

    def _run(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = R.main(argv)
        return rc, out.getvalue(), err.getvalue()

    def assertZeroNetwork(self):
        self.assertEqual(self.factory_calls, [], "a transport was built despite a failed preflight")
        self.assertEqual(self.fake.http_calls, [], "a network call was made despite a failed preflight")


class TestNetworkGuard(_LiveWiringBase):
    def test_guard_actually_fires(self):   # positive control: socket, DNS, and the connector are all blocked
        for attempt in (lambda: socket.socket(),
                        lambda: socket.getaddrinfo("bridge.internal", 443),
                        lambda: socket.create_connection(("bridge.internal", 443))):
            with self.assertRaises(AssertionError):
                attempt()


class TestDisabledByDefaultAndZeroNetworkPreflight(_LiveWiringBase):
    def test_live_disabled_by_default(self):
        rc, _out, err = self._run(self._argv(activate=False))
        self.assertEqual(rc, 1)
        self.assertIn("DISABLED by default", err)
        self.assertZeroNetwork()

    def test_missing_token_env_fails_closed_zero_network(self):
        os.environ.pop(R.AGENT_TOKEN_ENV, None)
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertIn(R.AGENT_TOKEN_ENV, err)   # names the env var, not the value
        self.assertZeroNetwork()

    def test_missing_bridge_url_zero_network(self):
        rc, _out, _err = self._run(self._argv(url=""))
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_bad_cutoff_zero_network(self):
        rc, _out, _err = self._run(self._argv(cutoff="2026-11-30T02:00:30Z"))
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_wrong_binding_zero_network(self):
        rc, _out, _err = self._run(self._argv(binding="guvfx_account_50:0:Bad:EURUSD"))
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_bad_sealed_root_zero_network(self):
        rc, _out, _err = self._run(self._argv(sealed_root="relative/not/absolute"))
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_out_of_bounds_requests_zero_network(self):
        for argv in (self._argv(page_rows=2000), self._argv(page_rows=2),        # > 1000 and <= overlap(2)
                     self._argv(max_pages=9999), self._argv(timeout="0"), self._argv(timeout="-1")):
            rc, _out, _err = self._run(argv)
            self.assertEqual(rc, 1)
            self.assertZeroNetwork()

    def test_missing_calendar_pin_or_id_zero_network(self):
        for argv in (self._argv(calendar_pin=_DROP), self._argv(calendar_id=_DROP), self._argv(calendar_pin="")):
            rc, _out, _err = self._run(argv)
            self.assertEqual(rc, 1)
            self.assertZeroNetwork()

    def test_bad_or_malformed_pin_file_zero_network(self):
        missing = os.path.join(self.d, "does_not_exist.json")
        malformed = os.path.join(self.d, "bad.json")
        with open(malformed, "w", encoding="utf-8") as fh:
            fh.write("{ not json")
        for argv in (self._argv(calendar_pin=missing), self._argv(calendar_pin=malformed),
                     self._argv(calendar_id="is6-eurusd-m1-NOT-approved")):   # valid pin, unapproved id
            rc, _out, err = self._run(argv)
            self.assertEqual(rc, 1)                 # a bad pin is a CLEAN preflight failure, not a traceback
            self.assertEqual(json.loads(err)["error_type"], "LivePreflightError")
            self.assertNotIn(TOKEN, err)
            self.assertZeroNetwork()

    def test_whitespace_only_token_zero_network(self):
        os.environ[R.AGENT_TOKEN_ENV] = "   "
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertIn(R.AGENT_TOKEN_ENV, err)
        self.assertZeroNetwork()

    def test_non_http_bridge_url_zero_network(self):
        rc, _out, _err = self._run(self._argv(url="bridge.internal"))   # no scheme
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_unapproved_bridge_host_zero_network(self):
        # a non-allowlisted host is refused before any send.
        rc, _out, _err = self._run(self._argv(url="https://evil.example:443"))
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()

    def test_missing_allowed_endpoint_pin_zero_network(self):
        os.environ.pop(R.BRIDGE_ALLOWED_ENDPOINT_ENV, None)   # not pinned -> refuse before any token send
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertIn(R.BRIDGE_ALLOWED_ENDPOINT_ENV, err)     # names the env var, not a value
        self.assertZeroNetwork()

    def test_scheme_or_port_change_on_approved_host_zero_network(self):
        # SAME approved host, but a different scheme (http -> cleartext) or port -> a DIFFERENT service: refused,
        # no token sent. This is the endpoint-mismatch -> zero-network guarantee.
        for url in ("http://bridge.internal",          # scheme downgrade -> https (authenticated transport) required
                    "https://bridge.internal:8443",    # different port -> different service on the approved host
                    "https://bridge.internal:80"):      # different port
            rc, _out, _err = self._run(self._argv(url=url))
            self.assertEqual(rc, 1, url)
            self.assertZeroNetwork()

    def test_port_pinned_endpoint_is_matched_exactly(self):
        os.environ[R.BRIDGE_ALLOWED_ENDPOINT_ENV] = "https://bridge.internal:8443"
        rc, _out, _err = self._run(self._argv(url="https://bridge.internal"))   # default :443 != pinned :8443
        self.assertEqual(rc, 1)
        self.assertZeroNetwork()
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))        # the exact pinned endpoint runs
        self.factory_calls = []
        rc2, out2, _e2 = self._run(self._argv(url="https://bridge.internal:8443"))
        self.assertEqual(rc2, 0)
        self.assertEqual(len(self.factory_calls), 1)
        self.assertEqual(json.loads(out2)["receipt"]["coverage_verdict"], "COMPLETE")

    def test_userinfo_in_bridge_url_rejected_zero_network(self):
        # ANY userinfo is refused (the gate host must equal the host the transport would connect to), both ways.
        for url in ("https://bridge.internal@evil.example", "https://evil.example@bridge.internal",
                    "https://user:pass@bridge.internal"):
            rc, _out, _err = self._run(self._argv(url=url))
            self.assertEqual(rc, 1, url)
            self.assertZeroNetwork()

    def test_non_https_allowlist_entry_rejected_zero_network(self):
        os.environ[R.BRIDGE_ALLOWED_ENDPOINT_ENV] = "http://bridge.internal"   # an http entry can never authorize
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertIn(R.BRIDGE_ALLOWED_ENDPOINT_ENV, err)
        self.assertZeroNetwork()

    def test_malformed_bridge_url_fails_closed_zero_network(self):
        rc, _out, err = self._run(self._argv(url="https://[::1"))   # unmatched IPv6 bracket -> no host, fail closed
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "LivePreflightError")   # clean rc=1, not a traceback
        self.assertNotIn(TOKEN, err)
        self.assertZeroNetwork()


class TestCredentialHandling(_LiveWiringBase):
    def test_token_is_not_a_cli_argument(self):
        # argparse must reject a token flag -> there is no way to pass the credential on the command line.
        with self.assertRaises(SystemExit):
            self._run(self._argv(extra=["--agent-token", "x"]))
        with self.assertRaises(SystemExit):
            self._run(self._argv(extra=["--token", "x"]))

    def test_token_never_appears_in_output(self):
        rc, out, err = self._run(self._argv())
        self.assertEqual(rc, 0)
        self.assertNotIn(TOKEN, out)
        self.assertNotIn(TOKEN, err)


class TestLiveHappyPathMetadataOnly(_LiveWiringBase):
    def test_activated_valid_run_seals_metadata_only(self):
        rc, out, _err = self._run(self._argv())
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.factory_calls), 1)          # transport built exactly once, after preflight
        self.assertGreater(len(self.fake.http_calls), 0)      # network exercised (via the fake)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["source"], "live-bridge")
        self.assertEqual(payload["receipt"]["coverage_verdict"], "COMPLETE")
        self.assertEqual(payload["receipt"]["row_count"], 120)
        for bad in FORBIDDEN:
            self.assertNotIn(bad, out)

    def test_approved_host_spelling_variants_accepted(self):
        # the pin is normalized: case (host AND scheme) / explicit default port / trailing dot all run.
        for url in ("https://Bridge.Internal", "https://bridge.internal:443", "https://bridge.internal.",
                    "HTTPS://bridge.internal"):
            self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))
            self.factory_calls = []
            rc, out, _err = self._run(self._argv(url=url))
            self.assertEqual(rc, 0, url)
            self.assertEqual(len(self.factory_calls), 1, url)
            self.assertEqual(json.loads(out)["receipt"]["coverage_verdict"], "COMPLETE", url)

    def test_ipv6_endpoint_pinned_exactly(self):
        os.environ[R.BRIDGE_ALLOWED_ENDPOINT_ENV] = "https://[::1]:8443"
        for url in ("https://[::1]", "https://[::1]:9999"):   # default / other port -> rejected, zero network
            self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))
            self.factory_calls = []
            rc, _out, _err = self._run(self._argv(url=url))
            self.assertEqual(rc, 1, url)
            self.assertZeroNetwork()
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN))   # exact IPv6 endpoint runs
        self.factory_calls = []
        rc2, out2, _e2 = self._run(self._argv(url="https://[::1]:8443"))
        self.assertEqual(rc2, 0)
        self.assertEqual(json.loads(out2)["receipt"]["coverage_verdict"], "COMPLETE")

    def test_identity_mismatch_rejected_live(self):
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN),
                               identity={"account_login": "99999999", "account_server": C.SERVER_IDENTITY,
                                         "trade_mode": 2})
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "IdentityMismatchError")
        self.assertNotIn(TOKEN, err)


class TestLiveErrorPathsFailClosed(_LiveWiringBase):
    def test_account_http_failure_fails_closed(self):
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN), broken="account_http500")
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "LiveBridgeError")
        self.assertGreater(len(self.fake.http_calls), 0)   # the network WAS attempted, then failed closed
        self.assertNotIn(TOKEN, err)

    def test_rates_http_failure_is_a_failed_page_fails_closed(self):
        self.fake = FakeBridge(minutes=range(START_MIN - 5, CUTOFF_MIN), broken="rates_http500")
        rc, _out, err = self._run(self._argv())
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(err)["error_type"], "TransportError")   # max_failed_pages=0
        self.assertNotIn(TOKEN, err)


if __name__ == "__main__":
    unittest.main()
