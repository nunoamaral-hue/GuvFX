"""IS6FX #50 bridge reader (ADR-0142): adapt the EXISTING count-based bridge routes to the #734 pilot contract.

Fake in-process bridge + synthetic fixtures only — NO network, NAS, MT5, broker, real key, or real retrieval.
The fake mirrors the deployed bridge's real surface (``account_snapshot`` + count-based ``rates`` /
``copy_rates_from_pos`` with the ``bind_identity`` echo); the adapter maps it onto the pilot's
``probe_identity()`` / ``export_rates(copy_rates_range)`` contract. Proves the full path:

  * the exact pilot window is enforced BEFORE any network call (the fake records zero touches on a wider window);
  * the response is bound to Live #50 + ``XAUUSD.std`` (account snapshot + per-page echo + assembled response);
  * a wider request (pilot gate) and an identity mismatch (snapshot/page) fail closed;
  * bounded count->range paging (multi-page + overlap) collects EXACTLY the 240 in-window minutes, skips
    out-of-window bars, surfaces a missing minute (never fills), and fails closed on a conflicting overlap bar
    and on the page cap;
  * coverage is STAGED for PM review while the scoped calendar pin is pending;
  * a signing request is released ONLY with the matching approved scoped calendar pin AND passing validation.

No scheduling, trading, evaluator, or signing occurs; the pilot window is historical (pre forward-window).
"""
import datetime as dt
import json
import os
import sys
import unittest
from decimal import Decimal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO_ROOT, os.path.join(REPO_ROOT, "tools"), os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_is6_50_bridge_reader as BR  # noqa: E402
from research.market_data import tim_is6_50_xauusd_pilot as PILOT  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data import tim_calendar_pin_store as PINS  # noqa: E402
from research.market_data.contracts import sha256_hex  # noqa: E402
import test_tim_is6_50_xauusd_pilot as PT  # noqa: E402  reuse Ed25519 _Prov + store/CLI helpers + _GOLD/_KV/_CREATED

_WS, _WE = PILOT.PILOT_RANGE_START_UTC, PILOT.PILOT_RANGE_END_UTC
_LOGIN = "70000050"                       # SYNTHETIC login for the fake bridge (never a real credential)
_SERVER = REG.XAUUSD.server_identity      # "IS6Technologies-Live" — a public broker-server label
_SYM = REG.XAUUSD.broker_native_symbol    # "XAUUSD.std"


def _wmins(start=_WS, end=_WE):
    return list(range(CAL._epoch_min(start), CAL._epoch_min(end)))


def _price(m):
    """Deterministic per-minute OHLC so an overlap re-read of the same minute is byte-identical (idempotent)."""
    base = 2000.00 + (m % 10) * 0.01
    return {"open": base, "high": base + 0.08, "low": base - 0.06, "close": base + 0.02, "tick_volume": 10 + (m % 7)}


class FakeBridge:
    """In-process fake of the count-based #50 bridge. ``minutes`` are the absolute epoch-minutes the terminal
    "has" (newest = highest). Records every call so boundary tests can assert zero network touches."""

    def __init__(self, *, minutes, login=_LOGIN, server=_SERVER, trade_mode=2, symbol=_SYM, timeframe="M1",
                 snapshots=None, page_overrides=None, symbol_present=True):
        self._hist = sorted(set(minutes))
        self._login = login
        self._server = server
        self._tm = trade_mode
        self._symbol = symbol
        self._tf = timeframe
        self._snaps = list(snapshots) if snapshots else None
        self._page_overrides = page_overrides or {}
        self._symbol_present = symbol_present
        self.calls = []

    def account_snapshot(self):
        self.calls.append(("account",))
        if self._snaps:
            return self._snaps.pop(0)
        return {"ok": True, "account_login": self._login, "account_server": self._server, "trade_mode": self._tm}

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        self.calls.append(("rates", start_pos, count))
        if symbol != self._symbol or not self._symbol_present:
            return {"ok": False, "error": "symbol_not_found"}
        desc = list(reversed(self._hist))  # newest -> oldest, as copy_rates_from_pos pages
        page = desc[start_pos:start_pos + count]
        data = [{"time": m * 60, **_price(m)} for m in page]
        resp = {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(data), "data": data,
                "account_login": self._login, "account_server": self._server, "trade_mode": self._tm}
        resp.update(self._page_overrides)
        return resp


class ConflictBridge(FakeBridge):
    """On any overlap page (start_pos>0) returns a DIFFERENT close for the newest bar — a minute already read on
    the previous page — so the overlap re-read is a moving-bar conflict the adapter must fail closed on."""

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        resp = super().rates(symbol=symbol, timeframe=timeframe, count=count, start_pos=start_pos,
                             timeout_s=timeout_s)
        if resp.get("ok") and resp.get("data") and start_pos > 0:
            resp["data"][0] = {**resp["data"][0], "close": resp["data"][0]["close"] + 1.0}
        return resp


class MalformedBarBridge(FakeBridge):
    """Drops the 'close' field from every bar (the probe's identity echo still passes; export must fail closed)."""

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        resp = super().rates(symbol=symbol, timeframe=timeframe, count=count, start_pos=start_pos,
                             timeout_s=timeout_s)
        if resp.get("ok"):
            for b in resp.get("data", []):
                b.pop("close", None)
        return resp


def _reader(fake, *, spec=REG.XAUUSD, login=_LOGIN, page_rows=1000, max_pages=64, overlap=2):
    return BR.Is6Live50BridgeReader(fake, spec=spec, expected_login=login, timeout_s=5.0,
                                    page_rows=page_rows, max_pages=max_pages, overlap_rows=overlap)


class TestBoundaryAndBinding(unittest.TestCase):
    def test_window_gate_before_any_network_call(self):
        fake = FakeBridge(minutes=_wmins())
        reader = _reader(fake)
        with self.assertRaises(PILOT.WindowBoundaryError):
            PILOT.acquire_pilot_batch(reader, range_start_utc="2026-11-24T11:59:00Z", range_end_utc=_WE)
        self.assertEqual(fake.calls, [])  # the pilot refused before touching the bridge

    def test_full_path_240_unique_minutes_multipage(self):
        smin, emin = CAL._epoch_min(_WS), CAL._epoch_min(_WE)
        hist = list(range(smin - 3, emin + 2))  # 3 older + the 240 window + 2 newer (exercise both skip branches)
        fake = FakeBridge(minutes=hist)
        reader = _reader(fake, page_rows=50, overlap=2)  # force multi-page + overlap re-reads
        result = PILOT.acquire_pilot_batch(reader)
        self.assertEqual((result["present_count"], len(result["missing_minutes"])), (240, 0))
        self.assertEqual((result["spec_symbol"], result["broker_native_symbol"]), ("XAUUSD", "XAUUSD.std"))
        self.assertEqual(len(result["bars"]), 240)
        self.assertEqual(result["bars"][0]["event_start_utc"], _WS)
        self.assertGreater(len([c for c in fake.calls if c[0] == "rates"]), 1)  # genuinely multi-page

    def test_response_bound_to_live50_and_symbol(self):
        fake = FakeBridge(minutes=_wmins())
        reader = _reader(fake)
        reader.probe_identity()
        resp = json.loads(reader.export_rates(json.dumps(PILOT.build_pilot_request(REG.XAUUSD)).encode()))
        self.assertEqual(resp["source_id"], REG.XAUUSD.source_id)
        self.assertEqual(resp["account_scope"], REG.XAUUSD.account_scope)
        self.assertEqual(resp["broker_native_symbol"], "XAUUSD.std")
        self.assertEqual(resp["canonical_symbol"], "XAUUSD")
        self.assertEqual((resp["provenance"], resp["range_start_utc"], resp["range_end_utc"]),
                         ("NATIVE", _WS, _WE))
        self.assertEqual(len(resp["bars"]), 240)

    def test_probe_shape_passes_registry_identity_gate(self):
        probe = json.loads(_reader(FakeBridge(minutes=_wmins())).probe_identity())
        REG.verify_identity_probe(probe, REG.XAUUSD, phase="pre_request")  # raises on any drift


class TestFailClosed(unittest.TestCase):
    def test_snapshot_login_mismatch_fails_closed(self):
        fake = FakeBridge(minutes=_wmins(), login="99999999")  # fake echoes a different login than expected
        with self.assertRaises(BR.BridgeIdentityError):
            PILOT.acquire_pilot_batch(_reader(fake, login=_LOGIN))
        self.assertNotIn(("rates", 0, 1000), fake.calls)  # never reached the export paging

    def test_snapshot_server_mismatch_fails_closed(self):
        fake = FakeBridge(minutes=_wmins(), server="Other-Live")
        with self.assertRaises(BR.BridgeIdentityError):
            PILOT.acquire_pilot_batch(_reader(fake))

    def test_not_live_trade_mode_fails_closed(self):
        fake = FakeBridge(minutes=_wmins(), trade_mode=0)  # 0 = demo/contest, not REAL/LIVE
        with self.assertRaises(BR.BridgeIdentityError):
            PILOT.acquire_pilot_batch(_reader(fake))

    def test_page_echo_mismatch_fails_closed(self):
        fake = FakeBridge(minutes=_wmins(), page_overrides={"account_login": "88888888"})
        with self.assertRaises(BR.BridgeIdentityError):
            PILOT.acquire_pilot_batch(_reader(fake))

    def test_symbol_absent_fails_closed(self):
        fake = FakeBridge(minutes=_wmins(), symbol_present=False)  # bridge returns ok:false for the symbol
        with self.assertRaises(BR.BridgeIntegrityError):
            PILOT.acquire_pilot_batch(_reader(fake))

    def test_conflicting_overlap_bar_fails_closed(self):
        smin, emin = CAL._epoch_min(_WS), CAL._epoch_min(_WE)
        fake = ConflictBridge(minutes=list(range(smin - 1, emin + 1)))
        with self.assertRaises(BR.BridgeIntegrityError):
            PILOT.acquire_pilot_batch(_reader(fake, page_rows=50, overlap=5))

    def test_missing_minute_surfaced_not_filled(self):
        mins = _wmins()
        dropped = mins[100]
        fake = FakeBridge(minutes=[m for m in mins if m != dropped])
        result = PILOT.acquire_pilot_batch(_reader(fake))
        self.assertEqual(result["present_count"], 239)
        self.assertEqual(result["missing_minutes"], [dropped])
        with self.assertRaises(PILOT.MissingMinutesError):
            PILOT.require_complete_window(result)

    def test_page_cap_before_window_fails_closed(self):
        smin, emin = CAL._epoch_min(_WS), CAL._epoch_min(_WE)
        # Thousands of newer bars sit above the window; a tiny budget cannot page back far enough.
        hist = list(range(smin, emin)) + list(range(emin + 1, emin + 5001))
        fake = FakeBridge(minutes=hist)
        with self.assertRaises(BR.BridgeCoverageError):
            PILOT.acquire_pilot_batch(_reader(fake, page_rows=50, max_pages=2, overlap=0))

    def test_malformed_request_fails_closed(self):
        reader = _reader(FakeBridge(minutes=_wmins()))
        bad = PILOT.build_pilot_request(REG.XAUUSD)
        bad["broker_native_symbol"] = "EURUSD.std"  # request identity does not match the pinned instrument
        with self.assertRaises(BR.BridgeRequestError):
            reader.export_rates(json.dumps(bad).encode())

    def test_malformed_ohlc_bar_fails_closed(self):
        with self.assertRaises(BR.BridgeIntegrityError):
            PILOT.acquire_pilot_batch(_reader(MalformedBarBridge(minutes=_wmins())))

    def test_probe_failure_leaves_binding_unset(self):
        # A probe that fails at symbol presence must NOT cache a usable identity binding: a later standalone
        # export_rates re-reads and re-verifies the account snapshot rather than reusing a half-bound state.
        fake = FakeBridge(minutes=_wmins(), symbol_present=False)
        reader = _reader(fake)
        with self.assertRaises(BR.BridgeIntegrityError):
            reader.probe_identity()
        fake._symbol_present = True
        before = sum(1 for c in fake.calls if c[0] == "account")
        reader.export_rates(json.dumps(PILOT.build_pilot_request(REG.XAUUSD)).encode())
        after = sum(1 for c in fake.calls if c[0] == "account")
        self.assertEqual(after - before, 1)  # re-verified the snapshot, not reused the failed probe's binding


# -------------------------------------------------------------------------------------------------------
# duckdb-gated: stage coverage evidence + end-to-end signing gate against the REAL v0.4 builder/consumer,
# driven by the bridge-reader's actual output bars.
# -------------------------------------------------------------------------------------------------------
def _parquet_from_bars(path, bars):
    import duckdb
    con = duckdb.connect(":memory:")
    rows = []
    for b in bars:
        s = dt.datetime.strptime(b["event_start_utc"], "%Y-%m-%dT%H:%M:00Z")
        en = dt.datetime.strptime(b["event_end_utc"], "%Y-%m-%dT%H:%M:00Z")
        rows.append((s, en, Decimal(b["open"]), Decimal(b["high"]), Decimal(b["low"]), Decimal(b["close"]),
                     int(b["tick_volume"]), 0))
    con.execute('CREATE TABLE c (event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, '
                '"open" DECIMAL(38,18) NOT NULL, high DECIMAL(38,18) NOT NULL, low DECIMAL(38,18) NOT NULL, '
                '"close" DECIMAL(38,18) NOT NULL, tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)')
    con.executemany("INSERT INTO c VALUES (?,?,?,?,?,?,?,?)", rows)
    con.execute("COPY (SELECT * FROM c ORDER BY event_start_utc) TO '%s' (FORMAT PARQUET)" % path)
    con.close()


@unittest.skipUnless(PT._HAVE, "duckdb required for the v0.4 build/consume path")
class TestBridgeReaderStagingAndGate(unittest.TestCase):
    def setUp(self):
        import shutil
        import tempfile
        self.tmp = tempfile.mkdtemp(prefix="tim-xau-bridge-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.prov = PT._Prov()
        self.kid = "ed25519-" + sha256_hex(bytes(self.prov.public_key_raw()))[:32]
        self.store = os.path.join(self.tmp, "ks.json")
        PT._write_store(self.store, self.prov)
        self.scoped_store_path = os.path.join(self.tmp, "scoped.json")
        json.dump(REG.candidate_pin_store(["is6_xauusd_std_scoped_20261124_v1"]), open(self.scoped_store_path, "w"))
        self.empty_store_path = os.path.join(self.tmp, "empty.json")
        json.dump({"schema_version": "1.0", "calendars": []}, open(self.empty_store_path, "w"))
        # Acquire the window THROUGH the real adapter over a fake bridge, then normalise its bars to Parquet.
        result = PILOT.acquire_pilot_batch(_reader(FakeBridge(minutes=_wmins())))
        PILOT.require_complete_window(result)
        self.pq = os.path.join(self.tmp, "bridge_pilot.parquet")
        _parquet_from_bars(self.pq, result["bars"])

    def _stage(self, rid):
        return PILOT.stage_coverage_evidence(
            self.tmp, parquet_path=self.pq, calendar=PT._SCOPED, release_id=rid, source_id=REG.SOURCE_ID,
            signing_key_id=self.kid, producer_identity="guvfx_tim_producer", created_at_utc=PT._CREATED,
            key_validity=PT._KV, synthetic=True)

    def _seal_publish(self, built, rid):
        cand = built["rel_dir"]
        sigout = os.path.join(self.tmp, rid + ".sig")
        env, _ = PT.P.build_v3_envelope(self.prov, json.load(open(os.path.join(cand, "request.fields.json"))))
        fd = os.open(sigout, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, (json.dumps(env, sort_keys=True) + "\n").encode())
        os.close(fd)
        rc, rec = PT._run(["assemble", "--candidate", cand, "--signature", sigout, "--trust-store", self.store])
        self.assertEqual((rc, rec["state"]), (0, "SEALED"), rec)
        mount = os.path.join(self.tmp, rid + "_m")
        os.makedirs(mount)
        json.dump({"producer_identity": "guvfx-tim-producer", "scope": "exchange/releases"},
                  open(os.path.join(mount, PT.CLI.SCOPE_MARKER), "w"))
        rc, rec = PT._run(["publish", "--candidate", cand, "--mount-root", mount])
        self.assertEqual((rc, rec["result"]), (0, "published"), rec)
        return os.path.join(mount, "exchange", "releases", rid)

    def _validate(self, pub, calstore_path):
        return PT._run(["validate", "--release-dir", pub, "--trust-store", self.store,
                        "--calendar-store", calstore_path])

    def test_stage_coverage_while_calendar_pending(self):
        built, coverage = self._stage("rel_bridge_stage")
        self.assertEqual(built["quality_verdict"], "PASS")
        self.assertTrue(coverage["calendar_pending"] and coverage["staged_for_pm_review"])
        self.assertEqual(coverage["canonical_symbol"], "XAUUSD")
        cov = json.load(open(os.path.join(built["rel_dir"], "quality_coverage.json")))
        self.assertEqual((cov["expected_bar_count"], cov["observed_in_session"],
                          cov["unexplained_missing_minutes"]), (240, 240, 0))

    def test_signing_request_gated_end_to_end(self):
        built, _ = self._stage("rel_bridge_gate")
        scoped_store = PINS.from_dict(REG.candidate_pin_store(["is6_xauusd_std_scoped_20261124_v1"]))
        empty_store = PINS.from_dict({"schema_version": "1.0", "calendars": []})
        pub = self._seal_publish(built, "rel_bridge_gate")

        rc, rec_pending = self._validate(pub, self.empty_store_path)
        self.assertEqual((rc, rec_pending["accepted"]), (4, False), rec_pending)
        self.assertEqual(rec_pending["reason"], "unapproved_calendar")
        self.assertEqual(PILOT.signing_request_ready(PT._SCOPED, empty_store, rec_pending),
                         (False, "calendar_pin_not_approved"))

        rc, rec_ok = self._validate(pub, self.scoped_store_path)
        self.assertEqual((rc, rec_ok["accepted"]), (0, True), rec_ok)
        # Gate is ready against the approved scoped pin; the synthetic staging candidate itself stays unsigned.
        self.assertEqual(PILOT.signing_request_ready(PT._SCOPED, scoped_store, rec_ok), (True, "ready"))
        with self.assertRaises(PILOT.SigningGateError):
            PILOT.release_signing_request(built, PT._SCOPED, scoped_store, rec_ok)


if __name__ == "__main__":
    unittest.main()
