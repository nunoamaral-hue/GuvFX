"""First XAUUSD.std M1 pilot-batch acquisition boundary (ADR-0141) — regression evidence.

Fake transport + synthetic fixtures only (NO network, NAS, MT5, broker, real key, or real retrieval). Proves:

  * the exact pilot window [2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z) is enforced at the acquisition
    boundary BEFORE any request is sent — an interval extending past either boundary is refused even when it
    still contains the 240 pilot minutes;
  * Live #50 account/server + symbol mismatch is refused (probe and response), fail-closed;
  * all 240 unique minute timestamps acquire cleanly; missing minutes are surfaced (not filled); out-of-window
    and duplicate rows fail closed;
  * coverage evidence can be STAGED for PM review while the calendar pin is pending;
  * an operational signing request is REFUSED until the matching approved calendar pin exists AND session
    validation passes — proven end to end against the real v0.4 builder + consumer.

No scheduling, trading, evaluator, or signing occurs; the pilot window is historical (pre forward-window).
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO_ROOT, os.path.join(REPO_ROOT, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from research.market_data import tim_ed25519 as E  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_is6_50_xauusd_pilot as PILOT  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data import tim_calendar_pin_store as PINS  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402

try:
    import duckdb  # noqa: F401
    import datetime as _datetime
    import tim_session_release_builder as B  # noqa: E402
    import tim_release_v3_operational_proof as P  # noqa: E402
    import tim_release_cli as CLI  # noqa: E402
    _HAVE = True
except Exception:
    _HAVE = False

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
# The pilot window ends 2026-11-24T16:00Z; the build's observation/availability times must be at/after the
# window close (point-in-time chain: source_available_at >= event_end).
_CREATED = "2026-11-24T16:05:00Z"
_SRC = REG.SOURCE_ID
_GOLD = REG.load_candidate_calendar("is6_xauusd_std_v1")
_FX = REG.load_candidate_calendar("is6_eurusd_std_v1")
_WS, _WE = PILOT.PILOT_RANGE_START_UTC, PILOT.PILOT_RANGE_END_UTC


def _good_probe(spec=REG.XAUUSD):
    return {"source_id": spec.source_id, "account_scope": spec.account_scope,
            "server_identity": spec.server_identity, "broker_native_symbol": spec.broker_native_symbol,
            "canonical_symbol": spec.canonical_symbol, "connected": True, "symbol_present": True, "trade_mode": 2}


def _bars_for(minutes):
    out = []
    for i, m in enumerate(sorted(minutes)):
        base = 2000.00 + (i % 10) * 0.01
        out.append({"event_start_utc": _min_iso(m), "event_end_utc": _min_iso(m + 1),
                    "open": base, "high": base + 0.08, "low": base - 0.06, "close": base + 0.02, "volume": 10 + i % 7})
    return out


def _min_iso(m):
    import datetime
    return datetime.datetime.fromtimestamp(m * 60, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:00Z")


def _window_minutes(start=_WS, end=_WE):
    return list(range(CAL._epoch_min(start), CAL._epoch_min(end)))


class FakeReader:
    """A fake read-only transport honouring the IS6 #50 contract (probe_identity + export_rates). Records
    whether export_rates was reached, so boundary-gate tests can assert nothing was sent."""

    def __init__(self, *, probe=None, bars=None, spec=REG.XAUUSD, echo_overrides=None):
        self._probe = probe if probe is not None else _good_probe(spec)
        self._bars = bars
        self._spec = spec
        self._echo = echo_overrides or {}
        self.export_called = False

    def probe_identity(self):
        return json.dumps(self._probe).encode()

    def export_rates(self, request_bytes):
        self.export_called = True
        req = json.loads(request_bytes)
        bars = self._bars if self._bars is not None else _bars_for(_window_minutes())
        resp = {"schema_version": "2.0", "source_id": self._spec.source_id,
                "account_scope": self._spec.account_scope, "canonical_symbol": self._spec.canonical_symbol,
                "broker_native_symbol": self._spec.broker_native_symbol, "timeframe": "M1",
                "representation": "bid_ohlc", "price_basis": "bid", "provenance": "NATIVE",
                "range_start_utc": req["range_start_utc"], "range_end_utc": req["range_end_utc"],
                "range_semantics": "[start,end)", "bar_count": len(bars), "bars": bars}
        resp.update(self._echo)
        return json.dumps(resp).encode()


class TestWindowBoundary(unittest.TestCase):
    def test_exact_window_ok(self):
        PILOT.enforce_pilot_window(_WS, _WE)  # no raise
        self.assertEqual(len(PILOT.expected_minutes()), 240)

    def test_extended_window_refused_even_with_240_minutes(self):
        # Each of these still CONTAINS the 240 pilot minutes but extends past a boundary; all must be refused.
        for s, e in (("2026-11-24T11:59:00Z", _WE), (_WS, "2026-11-24T16:01:00Z"),
                     ("2026-11-24T11:00:00Z", "2026-11-24T17:00:00Z"), ("2026-11-24T12:00:00Z", "2026-11-24T16:00:01Z")):
            with self.assertRaises(PILOT.WindowBoundaryError):
                PILOT.enforce_pilot_window(s, e)

    def test_boundary_gate_runs_before_any_reader_call(self):
        r = FakeReader()
        with self.assertRaises(PILOT.WindowBoundaryError):
            PILOT.acquire_pilot_batch(r, range_start_utc="2026-11-24T11:59:00Z", range_end_utc=_WE)
        self.assertFalse(r.export_called)  # nothing was ever sent


class TestPilotAcquire(unittest.TestCase):
    def test_all_240_unique_minutes_acquire(self):
        r = FakeReader()
        res = PILOT.acquire_pilot_batch(r)
        self.assertTrue(r.export_called)
        self.assertEqual((res["present_count"], res["expected_count"]), (240, 240))
        self.assertEqual(res["missing_minutes"], [])
        self.assertEqual(len(set(res["present_minutes"])), 240)  # all unique
        PILOT.require_complete_window(res)  # no raise

    def test_account_mismatch_refused_before_export(self):
        r = FakeReader(probe={**_good_probe(), "account_scope": "guvfx_account_99"})
        with self.assertRaises(REG.IdentityBindingError):
            PILOT.acquire_pilot_batch(r)
        self.assertFalse(r.export_called)

    def test_symbol_mismatch_refused_before_export(self):
        r = FakeReader(probe={**_good_probe(), "broker_native_symbol": "EURUSD.std"})
        with self.assertRaises(REG.IdentityBindingError):
            PILOT.acquire_pilot_batch(r)
        self.assertFalse(r.export_called)

    def test_response_identity_mismatch_refused(self):
        r = FakeReader(echo_overrides={"canonical_symbol": "EURUSD"})
        with self.assertRaises(REG.IdentityBindingError):
            PILOT.acquire_pilot_batch(r)

    def test_missing_minutes_surfaced_not_filled(self):
        mins = _window_minutes()
        gone = mins[100]
        r = FakeReader(bars=_bars_for([m for m in mins if m != gone]))
        res = PILOT.acquire_pilot_batch(r)
        self.assertEqual(res["present_count"], 239)
        self.assertEqual(res["missing_minutes"], [gone])
        with self.assertRaises(PILOT.MissingMinutesError):
            PILOT.require_complete_window(res)

    def test_out_of_window_row_fails_closed(self):
        after = CAL._epoch_min(_WE)  # first minute AT the (exclusive) end boundary
        r = FakeReader(bars=_bars_for(_window_minutes() + [after]))
        with self.assertRaises(PILOT.OutOfWindowRowError):
            PILOT.acquire_pilot_batch(r)

    def test_duplicate_minute_fails_closed(self):
        dup = _bars_for(_window_minutes())
        dup.append(dict(dup[0]))  # repeat one minute
        r = FakeReader(bars=dup)
        with self.assertRaises(PILOT.DuplicateMinuteError):
            PILOT.acquire_pilot_batch(r)


class TestSigningGate(unittest.TestCase):
    def setUp(self):
        self.gold_store = PINS.from_dict(REG.candidate_pin_store(["is6_xauusd_std_v1"]))
        self.empty_store = PINS.from_dict({"schema_version": "1.0", "calendars": []})
        self.built = {"fields": {"release_id": "rel_x", "manifest_digest": "d", "producer_identity": "p"}}

    def test_ready_only_with_approved_pin_and_passing_validation(self):
        ok, reason = PILOT.signing_request_ready(_GOLD, self.gold_store, {"accepted": True})
        self.assertEqual((ok, reason), (True, "ready"))
        self.assertEqual(PILOT.release_signing_request(self.built, _GOLD, self.gold_store,
                                                       {"accepted": True}), self.built["fields"])

    def test_refused_while_calendar_pin_pending(self):
        ok, reason = PILOT.signing_request_ready(_GOLD, self.empty_store, {"accepted": True})
        self.assertEqual((ok, reason), (False, "calendar_pin_not_approved"))
        with self.assertRaises(PILOT.SigningGateError):
            PILOT.release_signing_request(self.built, _GOLD, self.empty_store, {"accepted": True})

    def test_refused_when_validation_failed(self):
        ok, reason = PILOT.signing_request_ready(_GOLD, self.gold_store, {"accepted": False, "reason": "x"})
        self.assertEqual((ok, reason), (False, "validation_not_passed"))

    def test_refused_for_wrong_calendar(self):
        ok, reason = PILOT.signing_request_ready(_FX, self.gold_store, {"accepted": True})
        self.assertEqual((ok, reason), (False, "calendar_not_pilot_gold"))


# -------------------------------------------------------------------------------------------------------
# duckdb-gated: stage coverage evidence + end-to-end signing gate against the REAL v0.4 builder/consumer
# -------------------------------------------------------------------------------------------------------
def _make_parquet(path, minutes):
    con = duckdb.connect(":memory:")
    rows = []
    for i, m in enumerate(sorted(minutes)):
        base = Decimal("2000.00") + Decimal(i % 10) * Decimal("0.01")
        s = _datetime.datetime.fromtimestamp(m * 60, _datetime.timezone.utc).replace(tzinfo=None)
        en = _datetime.datetime.fromtimestamp((m + 1) * 60, _datetime.timezone.utc).replace(tzinfo=None)
        rows.append((s, en, base, base + Decimal("0.08"), base - Decimal("0.06"), base + Decimal("0.02"),
                     10 + i % 7, 0))
    con.execute('CREATE TABLE c (event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, '
                '"open" DECIMAL(38,18) NOT NULL, high DECIMAL(38,18) NOT NULL, low DECIMAL(38,18) NOT NULL, '
                '"close" DECIMAL(38,18) NOT NULL, tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)')
    con.executemany("INSERT INTO c VALUES (?,?,?,?,?,?,?,?)", rows)
    con.execute("COPY (SELECT * FROM c ORDER BY event_start_utc) TO '%s' (FORMAT PARQUET)" % path)
    con.close()


def _write_store(path, prov):
    pub = bytes(prov.public_key_raw()); fp = sha256_hex(pub)
    json.dump({"schema_version": "1.0", "keys": [{"signing_key_id": "ed25519-" + fp[:32], "algorithm": "ed25519-v1",
              "public_key": pub.hex(), "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
              "not_after_utc": _KV["not_after_utc"], "status": "active"}]}, open(path, "w"))


def _rb(p):
    with open(p, "rb") as fh:
        return fh.read()


def _run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = CLI.main(argv)
    return rc, json.loads(buf.getvalue().strip().splitlines()[-1])


class _Prov:
    def __init__(self, seed=b"\x71" * 32):
        h = hashlib.sha512(seed).digest(); a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]
        self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self):
        return self._A

    def sign(self, message):
        m = bytes(message); r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r))
        k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        return rpt + ((r + k * self._a) % E._L).to_bytes(32, "little")


@unittest.skipUnless(_HAVE, "duckdb required for the v0.4 build/consume path")
class TestPilotHandoffAndGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tim-xau-pilot-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.prov = _Prov()
        self.kid = "ed25519-" + sha256_hex(bytes(self.prov.public_key_raw()))[:32]
        self.store = os.path.join(self.tmp, "ks.json"); _write_store(self.store, self.prov)
        self.gold_store_path = os.path.join(self.tmp, "gold.json")
        json.dump(REG.candidate_pin_store(["is6_xauusd_std_v1"]), open(self.gold_store_path, "w"))
        self.empty_store_path = os.path.join(self.tmp, "empty.json")
        json.dump({"schema_version": "1.0", "calendars": []}, open(self.empty_store_path, "w"))
        self.pq = os.path.join(self.tmp, "pilot.parquet")
        _make_parquet(self.pq, _window_minutes())

    def _stage(self, rid):
        return PILOT.stage_coverage_evidence(
            self.tmp, parquet_path=self.pq, calendar=_GOLD, release_id=rid, source_id=_SRC,
            signing_key_id=self.kid, producer_identity="guvfx_tim_producer", created_at_utc=_CREATED,
            key_validity=_KV, synthetic=True)

    def _seal_publish(self, built, rid):
        cand = built["rel_dir"]
        sigout = os.path.join(self.tmp, rid + ".sig")
        env, _ = P.build_v3_envelope(self.prov, json.load(open(os.path.join(cand, "request.fields.json"))))
        fd = os.open(sigout, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, (json.dumps(env, sort_keys=True) + "\n").encode()); os.close(fd)
        rc, rec = _run(["assemble", "--candidate", cand, "--signature", sigout, "--trust-store", self.store])
        self.assertEqual((rc, rec["state"]), (0, "SEALED"), rec)
        mount = os.path.join(self.tmp, rid + "_m"); os.makedirs(mount)
        json.dump({"producer_identity": "guvfx-tim-producer", "scope": "exchange/releases"},
                  open(os.path.join(mount, CLI.SCOPE_MARKER), "w"))
        rc, rec = _run(["publish", "--candidate", cand, "--mount-root", mount])
        self.assertEqual((rc, rec["result"]), (0, "published"), rec)
        return os.path.join(mount, "exchange", "releases", rid)

    def _validate(self, pub, calstore_path):
        return _run(["validate", "--release-dir", pub, "--trust-store", self.store, "--calendar-store", calstore_path])

    def test_stage_coverage_evidence_while_calendar_pending(self):
        built, coverage = self._stage("rel_pilot_stage")
        self.assertEqual(built["quality_verdict"], "PASS")
        self.assertTrue(coverage["calendar_pending"] and coverage["staged_for_pm_review"])
        self.assertEqual(coverage["canonical_symbol"], "XAUUSD")
        cov = json.load(open(os.path.join(built["rel_dir"], "quality_coverage.json")))
        self.assertEqual((cov["expected_bar_count"], cov["observed_in_session"],
                          cov["unexplained_missing_minutes"]), (240, 240, 0))

    def test_signing_request_gated_end_to_end(self):
        built, _ = self._stage("rel_pilot_gate")
        gold_store = PINS.from_dict(REG.candidate_pin_store(["is6_xauusd_std_v1"]))
        empty_store = PINS.from_dict({"schema_version": "1.0", "calendars": []})
        pub = self._seal_publish(built, "rel_pilot_gate")  # seal + publish ONCE; validate against two stores

        # While the calendar pin is PENDING (not approved), validation fails and no signing request is released.
        rc, rec_pending = self._validate(pub, self.empty_store_path)
        self.assertEqual((rc, rec_pending["accepted"]), (4, False), rec_pending)
        self.assertEqual(rec_pending["reason"], "unapproved_calendar")
        with self.assertRaises(PILOT.SigningGateError):
            PILOT.release_signing_request(built, _GOLD, empty_store, rec_pending)

        # With the matching approved pin AND passing validation, the signing request is released.
        rc, rec_ok = self._validate(pub, self.gold_store_path)
        self.assertEqual((rc, rec_ok["accepted"]), (0, True), rec_ok)
        fields = PILOT.release_signing_request(built, _GOLD, gold_store, rec_ok)
        self.assertEqual(fields["release_id"], built["fields"]["release_id"])
        self.assertIn("manifest_digest", fields)


if __name__ == "__main__":
    unittest.main()
