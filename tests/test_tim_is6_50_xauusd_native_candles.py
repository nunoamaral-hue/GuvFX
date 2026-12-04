"""Fixture tests for the scoped XAUUSD native-candle path (GuvFX-TIM, ADR-0149, Part 39). Research venv.

Covers the single UTC mapping, native (server-grid) alignment — accepting a broker-midnight daily candle
at UTC+2 and rejecting a UTC-midnight daily and a UTC-grid H4 — the wrong-timeframe / wrong-day inputs,
the warm-up and the latest variant-B entry + exit tail, the hard read cap, and the identity / pilot-calendar
/ operator-evidence acceptance gates. All fail-closed. No real key / NAS / broker / publication. Value-blind.
"""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from research.market_data import tim_is6_50_xauusd_native_candles as N  # noqa: E402
from research.market_data import tim_htf_fixture_writer as FW  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402

# Value-blind signing-input fixtures (labels + digests only; no real key / NAS / broker).
_STAGE_KW = dict(
    signing_key_id="ed25519-" + "a" * 32,
    contract_bundle_digest=sha256_hex(b"cb"),
    validator_bundle_digest=sha256_hex(b"vb"),
    created_at_utc="2026-06-01T00:00:00Z",
    key_validity={"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"},
)

# The reviewed Part-36 pilot calendar candidate (its digest is asserted == the pinned constant below).
CANDIDATE = {
    "calendar_id": "is6_xauusd_std_pilot_20261104_20261124_v1",
    "source_id": "mt5_is6_live_50",
    "iana_timezone": "IS6-server US-DST-tracked (EEST+3 / EET+2)",
    "schema_version": "1.0",
    "timeframe_seconds": 60,
    "utc_offset_rules": [
        {"effective_from_utc": "2026-10-01T00:00:00Z", "label": "US-summer +3 (EDT)", "offset_seconds": 10800},
        {"effective_from_utc": "2026-11-01T06:00:00Z", "label": "US-winter +2 (EST; first Sun Nov)", "offset_seconds": 7200},
    ],
    "weekly_sessions_local": {
        "1": [["01:05", "23:55"]], "2": [["01:05", "23:55"]], "3": [["01:05", "23:55"]],
        "4": [["01:05", "23:55"]], "5": [["01:05", "23:55"]],
    },
    "holidays": [],
    "exceptional_sessions_local": {},
}


def _ohlc(o=1900, h=1910, lo=1895, c=1905):
    return {"open": o, "high": h, "low": lo, "close": c}


def _probe():
    spec = REG.resolve_instrument("XAUUSD")
    p = {f: getattr(spec, f) for f in REG._IDENTITY_FIELDS}
    p.update({"connected": True, "symbol_present": True, "trade_mode": 2})
    return p


def _acceptance(boundary=0):
    return {
        "utc_axis_anchor": {"accepted": True, "evidence_ref": "op#50/utc"},
        "d1_server_day_boundary": {"accepted": True, "evidence_ref": "op#50/d1", "server_day_boundary_local_min": boundary},
        "native_grid_alignment": {"accepted": True, "evidence_ref": "op#50/grid"},
    }


# A minimal all-aligned native bundle under +2 (daily opens at server-midnight = 22:00Z).
GOOD = {
    "D": [
        {"open_time": "2026-11-09T22:00:00Z", **_ohlc(1900, 1910, 1895, 1905)},
        {"open_time": "2026-11-10T22:00:00Z", **_ohlc(1905, 1925, 1902, 1920)},
    ],
    "H4": [
        {"open_time": "2026-11-11T02:00:00Z", **_ohlc(1917, 1919, 1910, 1912)},
        {"open_time": "2026-11-11T06:00:00Z", **_ohlc(1913, 1928, 1912, 1927)},
    ],
    "M15": [
        {"open_time": "2026-11-11T08:15:00Z", **_ohlc(1915, 1921, 1914, 1920)},
    ],
}


def _prep(native=None, **kw):
    return N.prepare_pilot_native_candles(
        native if native is not None else copy.deepcopy(GOOD),
        calendar=kw.get("calendar", CANDIDATE),
        acceptance_evidence=kw.get("acceptance", _acceptance()),
        identity_probe=kw.get("probe", _probe()),
        pilot_name=kw.get("pilot_name", N.PILOT_NAME),
    )


class DigestControlTests(unittest.TestCase):
    def test_candidate_digest_matches_pinned(self):
        # Positive control: the reviewed candidate is exactly the pinned digest (RULE 11 — the measurement
        # path is shown to produce a KNOWN positive before any negative is trusted).
        self.assertEqual(CAL.calendar_digest(CANDIDATE), N.PILOT_CALENDAR_DIGEST)

    def test_candidate_calendar_file_matches_pinned(self):
        # The review-candidate calendar FILE (which reproduce() re-derives from) cannot drift from the
        # pinned digest, so the run path (approved pin store) and the reproduce path (registry candidate)
        # bind the identical calendar bytes.
        cal = REG.load_candidate_calendar(N.PILOT_CALENDAR_ID)
        CAL.validate_calendar(cal)
        self.assertEqual(cal["calendar_id"], N.PILOT_CALENDAR_ID)
        self.assertEqual(CAL.calendar_digest(cal), N.PILOT_CALENDAR_DIGEST)


class SingleMappingTests(unittest.TestCase):
    def test_identity_and_canonicalisation(self):
        self.assertEqual(N.map_source_open_to_event_start_utc("2026-11-10T22:00:00Z"), "2026-11-10T22:00:00Z")

    def test_rejects_non_canonical(self):
        for bad in ("2026-11-10T22:00:00", "2026-11-10 22:00:00Z", "2026-11-10T22:00:30Z"):
            with self.assertRaises(FW.FixtureWriterError):
                N.map_source_open_to_event_start_utc(bad)


class NativeAlignmentTests(unittest.TestCase):
    def _min(self, iso):
        return FW._epoch_min(iso)

    def test_accepts_broker_midnight_daily_at_utc_plus_2(self):
        # The required Task-2 case: a broker server-midnight daily bar under +2 opens at 22:00Z (local
        # 00:00) and is NATIVELY aligned to the evidenced server-day boundary (0).
        N.assert_native_alignment("D", self._min("2026-11-10T22:00:00Z"), CANDIDATE,
                                  d1_server_day_boundary_local_min=0)

    def test_rejects_utc_midnight_daily(self):
        # A UTC-midnight daily bar (00:00Z -> local 02:00) is NOT on the server-day boundary.
        with self.assertRaises(N.NativeCandleError):
            N.assert_native_alignment("D", self._min("2026-11-11T00:00:00Z"), CANDIDATE,
                                      d1_server_day_boundary_local_min=0)

    def test_rejects_utc_grid_h4(self):
        # A UTC-4h-grid H4 bar (00:00Z) is off the native server grid under +2.
        with self.assertRaises(N.NativeCandleError):
            N.assert_native_alignment("H4", self._min("2026-11-11T00:00:00Z"), CANDIDATE,
                                      d1_server_day_boundary_local_min=0)

    def test_accepts_native_h4_and_m15(self):
        N.assert_native_alignment("H4", self._min("2026-11-11T02:00:00Z"), CANDIDATE,
                                  d1_server_day_boundary_local_min=0)
        N.assert_native_alignment("M15", self._min("2026-11-11T08:15:00Z"), CANDIDATE,
                                  d1_server_day_boundary_local_min=0)

    def test_daily_rejected_when_boundary_differs(self):
        # If the operator-evidenced boundary were a non-midnight minute, the server-midnight bar fails.
        with self.assertRaises(N.NativeCandleError):
            N.assert_native_alignment("D", self._min("2026-11-10T22:00:00Z"), CANDIDATE,
                                      d1_server_day_boundary_local_min=65)


class PrepareHappyPathTests(unittest.TestCase):
    def test_prepares_all_slots(self):
        prepared = _prep()
        self.assertEqual({k: len(v) for k, v in prepared.items()}, {"D": 2, "H4": 2, "M15": 1})
        # close_time derived from the timeframe; open normalised to canonical 'Z'.
        self.assertEqual(prepared["D"][0]["open_time"], "2026-11-09T22:00:00Z")
        self.assertEqual(prepared["D"][0]["close_time"], "2026-11-10T22:00:00Z")
        self.assertEqual(prepared["H4"][1]["close_time"], "2026-11-11T10:00:00Z")

    def test_warmup_daily_in_window(self):
        # The pilot warm-up: Nov 2 (Mon) + Nov 3 (Tue) server-day daily bars (opens 22:00Z Nov 1 / Nov 2).
        native = copy.deepcopy(GOOD)
        native["D"] = [
            {"open_time": "2026-11-01T22:00:00Z", **_ohlc()},
            {"open_time": "2026-11-02T22:00:00Z", **_ohlc()},
        ]
        prepared = _prep(native)
        self.assertEqual(len(prepared["D"]), 2)

    def test_latest_variant_b_entry_and_exit_tail(self):
        # Latest window-edge: an M15 entry and an H4 exit tail, both strictly before the 2026-11-26 cap.
        native = copy.deepcopy(GOOD)
        native["M15"] = [{"open_time": "2026-11-23T20:00:00Z", **_ohlc()}]   # local 22:00 Mon 23
        native["H4"] = [
            {"open_time": "2026-11-23T18:00:00Z", **_ohlc()},
            {"open_time": "2026-11-25T18:00:00Z", **_ohlc()},                # closes 2026-11-25T22:00Z < cap
        ]
        prepared = _prep(native)
        self.assertEqual(prepared["H4"][-1]["close_time"], "2026-11-25T22:00:00Z")


class PrepareFailClosedTests(unittest.TestCase):
    def test_wrong_timeframe_duration(self):
        native = copy.deepcopy(GOOD)
        native["H4"][0]["close_time"] = "2026-11-11T03:00:00Z"  # 1h, not 4h
        with self.assertRaises(FW.FixtureWriterError):
            _prep(native)

    def test_unknown_slot(self):
        native = copy.deepcopy(GOOD)
        native["BAD"] = native.pop("M15")
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_before_acquisition_floor(self):
        native = copy.deepcopy(GOOD)
        native["D"] = [{"open_time": "2026-10-31T22:00:00Z", **_ohlc()},
                       {"open_time": "2026-11-10T22:00:00Z", **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_open_at_or_after_hard_cap(self):
        native = copy.deepcopy(GOOD)
        native["M15"] = [{"open_time": "2026-11-26T00:00:00Z", **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_close_extends_past_hard_cap(self):
        native = copy.deepcopy(GOOD)
        # Opens before the cap (2026-11-25T22:00Z) but a daily bar closes 2026-11-26T22:00Z, past the cap.
        native["D"] = [{"open_time": "2026-11-24T22:00:00Z", **_ohlc()},
                       {"open_time": "2026-11-25T22:00:00Z", **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_strict_ordering(self):
        native = copy.deepcopy(GOOD)
        native["D"] = [{"open_time": "2026-11-10T22:00:00Z", **_ohlc()},
                       {"open_time": "2026-11-10T22:00:00Z", **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_misaligned_native_bar_rejected(self):
        native = copy.deepcopy(GOOD)
        native["H4"][0]["open_time"] = "2026-11-11T00:00:00Z"  # UTC-grid, off the native server grid
        with self.assertRaises(N.NativeCandleError):
            _prep(native)

    def test_inconsistent_ohlc_rejected(self):
        # The shared _native_row_to_candle only coerces OHLC to float; the native path must still reject an
        # impossible bar (here high < max(open, close)). Covers high<low and low>min(open,close) too.
        for bad in (_ohlc(1900, 1890, 1895, 1905),   # high below open/close
                    _ohlc(1900, 1890, 1895, 1880),   # high below low
                    _ohlc(1900, 1925, 1902, 1890)):  # low above close
            native = copy.deepcopy(GOOD)
            native["D"] = [{"open_time": "2026-11-10T22:00:00Z", **bad}]
            with self.assertRaises(N.NativeCandleError):
                _prep(native)

    def test_assert_ohlc_consistent_direct(self):
        # Direct positive + negative control for the guard (RULE 11).
        N.assert_ohlc_consistent("D", {"open_time": "2026-11-10T22:00:00Z", **_ohlc(1900, 1910, 1895, 1905)})
        with self.assertRaises(N.NativeCandleError):
            N.assert_ohlc_consistent("D", {"open_time": "2026-11-10T22:00:00Z", **_ohlc(1900, 1890, 1895, 1905)})


class AcceptanceGateTests(unittest.TestCase):
    def test_missing_check(self):
        ev = _acceptance()
        del ev["utc_axis_anchor"]
        with self.assertRaises(N.NativeCandleError):
            _prep(acceptance=ev)

    def test_not_accepted(self):
        ev = _acceptance()
        ev["native_grid_alignment"]["accepted"] = False
        with self.assertRaises(N.NativeCandleError):
            _prep(acceptance=ev)

    def test_missing_evidence_ref(self):
        ev = _acceptance()
        ev["utc_axis_anchor"]["evidence_ref"] = "   "
        with self.assertRaises(N.NativeCandleError):
            _prep(acceptance=ev)

    def test_bad_boundary(self):
        for bad in (-1, 1440, True, "0"):
            ev = _acceptance()
            ev["d1_server_day_boundary"]["server_day_boundary_local_min"] = bad
            with self.assertRaises(N.NativeCandleError):
                _prep(acceptance=ev)


class IdentityGateTests(unittest.TestCase):
    def test_wrong_source(self):
        p = _probe(); p["source_id"] = "mt5_other"
        with self.assertRaises(REG.IdentityBindingError):
            _prep(probe=p)

    def test_not_live(self):
        p = _probe(); p["trade_mode"] = 0
        with self.assertRaises(REG.IdentityBindingError):
            _prep(probe=p)

    def test_not_connected(self):
        p = _probe(); p["connected"] = False
        with self.assertRaises(REG.IdentityBindingError):
            _prep(probe=p)


class PilotCalendarGateTests(unittest.TestCase):
    def test_wrong_calendar_id(self):
        cal = copy.deepcopy(CANDIDATE); cal["calendar_id"] = "is6_xauusd_std_v1"
        with self.assertRaises(N.NativeCandleError):
            _prep(calendar=cal)

    def test_tampered_digest(self):
        cal = copy.deepcopy(CANDIDATE); cal["weekly_sessions_local"]["5"] = [["01:05", "23:50"]]
        with self.assertRaises(N.NativeCandleError):
            _prep(calendar=cal)

    def test_named_pilot_only(self):
        with self.assertRaises(N.NativeCandleError):
            _prep(pilot_name="some-other-pilot")


class BuildAcceptanceRecordTests(unittest.TestCase):
    def test_round_trips_and_matches_manual_record(self):
        rec = N.build_native_acceptance_record(
            utc_axis_anchor_ref="op#50/utc", d1_server_day_boundary_ref="op#50/d1",
            server_day_boundary_local_min=0, native_grid_alignment_ref="op#50/grid")
        # Equals the normalised form of the hand-built acceptance evidence, and passes the gate itself.
        self.assertEqual(rec, N.assert_native_acceptance(_acceptance()))
        self.assertEqual(rec, N.assert_native_acceptance(rec))

    def test_carries_boundary_minute(self):
        rec = N.build_native_acceptance_record(
            utc_axis_anchor_ref="a", d1_server_day_boundary_ref="b",
            server_day_boundary_local_min=1320, native_grid_alignment_ref="c")
        self.assertEqual(rec["d1_server_day_boundary"]["server_day_boundary_local_min"], 1320)

    def test_blank_ref_fails_closed(self):
        with self.assertRaises(N.NativeCandleError):
            N.build_native_acceptance_record(
                utc_axis_anchor_ref="   ", d1_server_day_boundary_ref="b",
                server_day_boundary_local_min=0, native_grid_alignment_ref="c")

    def test_out_of_range_boundary_fails_closed(self):
        with self.assertRaises(N.NativeCandleError):
            N.build_native_acceptance_record(
                utc_axis_anchor_ref="a", d1_server_day_boundary_ref="b",
                server_day_boundary_local_min=1440, native_grid_alignment_ref="c")


class AcquireAndStageTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-nativestage-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _acquire(self, **kw):
        return N.acquire_and_stage_pilot_native(
            kw.get("native", copy.deepcopy(GOOD)), str(self.root / "stage"),
            calendar=kw.get("calendar", CANDIDATE),
            acceptance_evidence=kw.get("acceptance", _acceptance()),
            identity_probe=kw.get("probe", _probe()), **_STAGE_KW)

    def test_stages_all_three_releases(self):
        staged = self._acquire()
        self.assertEqual(set(staged["releases"]), set(FW.TF_LABELS))
        self.assertFalse(staged["signed"])
        for slot, rel in staged["releases"].items():
            self.assertEqual(rel["prepared_bars"], len(GOOD[slot]))
            self.assertTrue(Path(rel["staging_dir"], "manifest.json").is_file())
            self.assertTrue(Path(rel["staging_dir"], "request.fields.json").is_file())

    def test_binds_operator_acceptance_into_every_manifest(self):
        staged = self._acquire()
        gated = N.assert_native_acceptance(_acceptance())
        expect_dg = sha256_hex(canonical_json_bytes(gated))
        self.assertEqual(staged["operator_acceptance_digest"], expect_dg)
        for rel in staged["releases"].values():
            self.assertEqual(rel["operator_acceptance_digest"], expect_dg)
            manifest = json.loads(Path(rel["staging_dir"], "manifest.json").read_bytes())
            # The bound record is exactly the gated acceptance; its digest is self-consistent and the
            # record round-trips the admission gate.
            self.assertEqual(manifest["operator_acceptance"], gated)
            self.assertEqual(manifest["operator_acceptance_digest"],
                             sha256_hex(canonical_json_bytes(manifest["operator_acceptance"])))
            self.assertEqual(N.assert_native_acceptance(manifest["operator_acceptance"]), gated)
            fields = json.loads(Path(rel["staging_dir"], "request.fields.json").read_bytes())
            self.assertEqual(fields["operator_acceptance_digest"], expect_dg)

    def test_acceptance_gate_fires_before_any_staging(self):
        bad = _acceptance(); bad["utc_axis_anchor"]["accepted"] = False
        with self.assertRaises(N.NativeCandleError):
            self._acquire(acceptance=bad)
        self.assertFalse((self.root / "stage").exists())

    def test_identity_gate_fires_before_any_staging(self):
        p = _probe(); p["trade_mode"] = 0
        with self.assertRaises(REG.IdentityBindingError):
            self._acquire(probe=p)
        self.assertFalse((self.root / "stage").exists())

    def test_read_window_cap_fires_before_any_staging(self):
        late = copy.deepcopy(GOOD)
        late["M15"] = [{"open_time": "2026-11-26T00:00:00Z", **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            self._acquire(native=late)
        self.assertFalse((self.root / "stage").exists())


class StageAcceptanceBindingTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-stageacc-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _prepared(self):
        return N.prepare_pilot_native_candles(
            copy.deepcopy(GOOD), calendar=CANDIDATE, acceptance_evidence=_acceptance(),
            identity_probe=_probe())

    def test_no_acceptance_leaves_manifest_clean(self):
        prepared = self._prepared()
        res = N.stage_signing_inputs(str(self.root / "a"), prepared, calendar=CANDIDATE, **_STAGE_KW)
        self.assertNotIn("operator_acceptance_digest", res)
        for rel in res["releases"].values():
            self.assertNotIn("operator_acceptance_digest", rel)
            manifest = json.loads(Path(rel["staging_dir"], "manifest.json").read_bytes())
            self.assertNotIn("operator_acceptance", manifest)
            self.assertNotIn("operator_acceptance_digest", manifest)

    def test_acceptance_changes_manifest_digest(self):
        prepared = self._prepared()
        plain = N.stage_signing_inputs(str(self.root / "a"), prepared, calendar=CANDIDATE, **_STAGE_KW)
        bound = N.stage_signing_inputs(str(self.root / "b"), prepared, calendar=CANDIDATE,
                                       acceptance_evidence=_acceptance(), **_STAGE_KW)
        for slot in FW.TF_LABELS:
            self.assertNotEqual(plain["releases"][slot]["manifest_digest"],
                                bound["releases"][slot]["manifest_digest"])


def _server_pages(off_sec=7200, good=None):
    """Build bridge-shape native pages (MT5 server-time epoch 'time' + OHLC) from true-UTC GOOD rows: a bar's
    server-time epoch = true-UTC epoch + off_sec (server = UTC + offset)."""
    good = good or GOOD
    out = {}
    for slot, rows in good.items():
        out[slot] = [{"time": (CAL._epoch_min(r["open_time"]) * 60) + off_sec,
                      "open": r["open"], "high": r["high"], "low": r["low"], "close": r["close"]}
                     for r in rows]
    return out


class NativeBridgePagesToUtcTests(unittest.TestCase):
    def test_server_time_converts_to_true_utc_and_feeds_staging(self):
        pages = _server_pages(7200)
        native = N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=7200)
        # Exactly-once conversion: a server-midnight daily bar -> true 22:00Z prior day (matches GOOD).
        self.assertEqual([r["open_time"] for r in native["D"]], [r["open_time"] for r in GOOD["D"]])
        self.assertEqual(native["H4"][0]["open_time"], GOOD["H4"][0]["open_time"])
        self.assertEqual(native["M15"][0]["open_time"], GOOD["M15"][0]["open_time"])
        # The converted rows then pass the full native gate under the broker-midnight boundary (0).
        prepared = N.prepare_pilot_native_candles(native, calendar=CANDIDATE,
                                                  acceptance_evidence=_acceptance(0), identity_probe=_probe())
        self.assertEqual(set(prepared), set(FW.TF_LABELS))

    def test_offset_must_be_explicit_int(self):
        pages = _server_pages(7200)
        for bad in (None, 7200.0, True):
            with self.assertRaises(N.NativeCandleError):
                N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=bad)

    def test_offset_zero_rejected_in_pilot_window(self):
        # 0 would mean "the bridge axis is already true-UTC" — contradicts the pinned +2 calendar: fail closed.
        pages = _server_pages(7200)
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=0)

    def test_wrong_offset_rejected(self):
        pages = _server_pages(7200)
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=3600)

    def test_pretransition_regime_rejected(self):
        # A late-Oct server bar converted with +7200 lands in the +3 (10800s) regime -> reconcile fails closed.
        pages = _server_pages(7200)
        pages["D"] = [{"time": (CAL._epoch_min("2026-10-31T00:00:00Z") * 60) + 7200, **_ohlc()}]
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=7200)

    def test_malformed_time_rejected(self):
        pages = _server_pages(7200)
        pages["M15"][0]["time"] += 1  # not a minute-aligned epoch second
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=7200)

    def test_missing_slot_rejected(self):
        pages = _server_pages(7200); del pages["H4"]
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=CANDIDATE, server_utc_offset_seconds=7200)

    def test_wrong_calendar_rejected(self):
        pages = _server_pages(7200)
        cal = copy.deepcopy(CANDIDATE); cal["calendar_id"] = "is6_xauusd_std_v1"
        with self.assertRaises(N.NativeCandleError):
            N.native_bridge_pages_to_utc_rows(pages, calendar=cal, server_utc_offset_seconds=7200)


class BoundedNativeRangeRequestTests(unittest.TestCase):
    """Part-42 Task-1: the DATE-ANCHORED bounded historical-range request builder that replaces the wrong
    start_pos=0 count read. Proves the request stays within [floor, cap) with the hard cap enforced."""
    OFF = 7200
    FLOOR = "2026-11-01T00:00:00Z"
    REGIME_START = "2026-11-01T06:00:00Z"  # the +2 regime start — date_from clamps here, NOT the floor
    DATE_TO = {"D": "2026-11-25T00:00:00Z", "H4": "2026-11-25T20:00:00Z", "M15": "2026-11-25T23:45:00Z"}

    def test_per_tf_bounds_are_regime_anchored_and_cap_derived(self):
        for slot in FW.TF_LABELS:
            r = N.build_bounded_native_range_request(slot, calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)
            self.assertEqual(r["mode"], "historical_range")  # copy_rates_range semantics, not position/count
            self.assertEqual(r["timeframe"], FW.TF_LABELS[slot])
            self.assertEqual(r["date_from_utc"], self.REGIME_START)
            self.assertNotEqual(r["date_from_utc"], self.FLOOR)  # the floor is in the PRIOR (+3) regime
            self.assertEqual(r["date_to_utc"], self.DATE_TO[slot])
            # server-local echo is the inverse (+offset) of the response-side single subtraction
            self.assertEqual(r["date_from_server_epoch"], (FW._epoch_min(r["date_from_utc"]) * 60) + self.OFF)
            self.assertEqual(r["date_to_server_epoch"], (FW._epoch_min(r["date_to_utc"]) * 60) + self.OFF)
            self.assertNotIn("start_pos", r)  # NOT a position/count request
            self.assertNotIn("count", r)

    def test_all_slots_convenience(self):
        reqs = N.build_bounded_native_range_requests(calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)
        self.assertEqual(set(reqs), set(FW.TF_LABELS))

    def test_every_bar_open_in_range_passes_read_window_and_cap_is_hard(self):
        for slot in FW.TF_LABELS:
            r = N.build_bounded_native_range_request(slot, calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)
            frm, to = FW._epoch_min(r["date_from_utc"]), FW._epoch_min(r["date_to_utc"])
            tf = FW.TF_MINUTES[slot]
            for m in (frm, to, (frm + to) // 2):
                N.assert_read_window(slot, m)  # no raise: every open in the closed interval is in-bounds
            with self.assertRaises(N.NativeCandleError):
                N.assert_read_window(slot, to + tf)  # one bar past date_to closes at/after the cap -> rejected

    def test_warmup_included_and_prefloor_daily_excluded(self):
        r = N.build_bounded_native_range_request("D", calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)
        frm = FW._epoch_min(r["date_from_utc"])
        self.assertGreaterEqual(FW._epoch_min("2026-11-01T22:00:00Z"), frm)  # warm-up Nov-2 daily open included
        self.assertLess(FW._epoch_min("2026-10-31T22:00:00Z"), frm)          # pre-floor daily excluded

    def test_offset_must_be_explicit_int(self):
        for bad in (None, 7200.0, True):
            with self.assertRaises(N.NativeCandleError):
                N.build_bounded_native_range_request("D", calendar=CANDIDATE, server_utc_offset_seconds=bad)

    def test_offset_must_be_minute_aligned(self):
        with self.assertRaises(N.NativeCandleError):
            N.build_bounded_native_range_request("D", calendar=CANDIDATE, server_utc_offset_seconds=7201)

    def test_wrong_zero_or_pretransition_offset_rejected(self):
        for bad in (0, 3600, 10800):  # 10800 = the +3 regime, not in force at the window end
            with self.assertRaises(N.NativeCandleError):
                N.build_bounded_native_range_request("H4", calendar=CANDIDATE, server_utc_offset_seconds=bad)

    def test_unknown_slot_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            N.build_bounded_native_range_request("H1", calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)

    def test_wrong_calendar_rejected(self):
        cal = copy.deepcopy(CANDIDATE); cal["calendar_id"] = "is6_xauusd_std_v1"
        with self.assertRaises(N.NativeCandleError):
            N.build_bounded_native_range_request("D", calendar=cal, server_utc_offset_seconds=self.OFF)

    def test_server_epoch_echo_is_inverse_of_response_subtraction(self):
        r = N.build_bounded_native_range_request("M15", calendar=CANDIDATE, server_utc_offset_seconds=self.OFF)
        self.assertEqual(r["date_to_server_epoch"] - self.OFF, FW._epoch_min(r["date_to_utc"]) * 60)


# ---- Part 43: the governed, bounds-enforced range READ ------------------------------------------
_OFF = 7200
_SERVER = REG.resolve_instrument("XAUUSD").server_identity


def _srv(iso):
    """Server-local epoch for a true-UTC iso (server = UTC + offset); mirrors _server_pages."""
    return (CAL._epoch_min(iso) * 60) + _OFF


def _rbar(iso):
    return {"time": _srv(iso), **_ohlc()}


# Within-bounds, grid-valid bridge pages keyed by TIMEFRAME LABEL (what rates_range is called with).
# Includes the warm-up daily, body, and the exit-tail bars at each timeframe's date_to.
_HAPPY = {
    "D1": [_rbar("2026-11-01T22:00:00Z"), _rbar("2026-11-09T22:00:00Z"),
           _rbar("2026-11-10T22:00:00Z"), _rbar("2026-11-24T22:00:00Z")],
    "H4": [_rbar("2026-11-11T02:00:00Z"), _rbar("2026-11-25T18:00:00Z")],
    "M15": [_rbar("2026-11-11T08:15:00Z"), _rbar("2026-11-25T23:45:00Z")],
}
# GOOD-derived pages (label-keyed) that the converted output can feed straight into prepare.
_PREPARE_FEED = {FW.TF_LABELS[s]: [_rbar(r["open_time"]) for r in GOOD[s]] for s in FW.TF_LABELS}


class _FakeRangeTransport:
    """In-process fake of LiveBridgeTransport.rates_range. Records every call and returns canned server-local
    bridge pages with the opt-in identity echo. External network is never touched. Knobs drive fail-closed
    cases (dropped echo, wrong server/trade_mode/login, echo mismatches, not-ok)."""

    def __init__(self, pages, *, server=_SERVER, login="51763832", trade_mode=2, ok=True,
                 drop_echo=False, bad_server=None, logins=None,
                 force_symbol=None, force_timeframe=None, force_mode=None, bump_from=False):
        self.pages = pages
        self.server = server
        self.login = login
        self.trade_mode = trade_mode
        self.ok = ok
        self.drop_echo = drop_echo
        self.bad_server = bad_server
        self.logins = logins or {}
        self.force_symbol = force_symbol
        self.force_timeframe = force_timeframe
        self.force_mode = force_mode
        self.bump_from = bump_from
        self.calls = []

    def rates_range(self, *, symbol, timeframe, date_from, date_to, timeout_s):
        self.calls.append({"symbol": symbol, "timeframe": timeframe, "date_from": date_from,
                           "date_to": date_to, "timeout_s": timeout_s})
        data = self.pages.get(timeframe, [])
        resp = {
            "ok": self.ok,
            "symbol": self.force_symbol or symbol,
            "timeframe": self.force_timeframe or timeframe,
            "mode": self.force_mode if self.force_mode is not None else "range",
            "date_from": date_from + (1 if self.bump_from else 0),
            "date_to": date_to,
            "count": len(data),
            "data": data,
        }
        if not self.drop_echo:
            resp["account_login"] = self.logins.get(timeframe, self.login)
            resp["account_server"] = self.bad_server if self.bad_server is not None else self.server
            resp["trade_mode"] = self.trade_mode
        return resp


def _acquire(transport, **kw):
    return N.acquire_pilot_native_range(
        calendar=kw.get("calendar", CANDIDATE),
        server_utc_offset_seconds=kw.get("offset", _OFF),
        identity_probe=kw.get("probe", _probe()),
        transport=transport,
        timeout_s=kw.get("timeout_s", 5),
        pilot_name=kw.get("pilot_name", N.PILOT_NAME),
    )


class AcquirePilotNativeRangeTests(unittest.TestCase):
    """Part-43: the executable, bounds-enforced range read. Scope is bound BEFORE any broker call; every
    page is identity-bound and proven within the authorised [date_from, date_to]; the axis subtracts once."""

    def test_happy_path_true_utc_and_feeds_prepare(self):
        t = _FakeRangeTransport(_PREPARE_FEED)
        res = _acquire(t)
        self.assertEqual(set(res["native_by_tf"]), set(FW.TF_LABELS))
        # Exactly-once conversion: the converted true-UTC opens equal the GOOD opens we encoded server-side.
        self.assertEqual([r["open_time"] for r in res["native_by_tf"]["D"]],
                         [r["open_time"] for r in GOOD["D"]])
        self.assertEqual(res["native_by_tf"]["M15"][0]["open_time"], GOOD["M15"][0]["open_time"])
        # One call per timeframe; identity bound.
        self.assertEqual(len(t.calls), 3)
        self.assertTrue(res["identity"]["account_identity_bound"])
        self.assertEqual(res["identity"]["trade_mode"], 2)
        # probe-DERIVED (not a hardcoded literal): the emitted server identity echoes the verified probe.
        self.assertEqual(res["identity"]["server_identity"], _probe()["server_identity"])
        # The converted rows pass the full native gate end-to-end.
        prepared = N.prepare_pilot_native_candles(
            res["native_by_tf"], calendar=CANDIDATE, acceptance_evidence=_acceptance(0), identity_probe=_probe())
        self.assertEqual(set(prepared), set(FW.TF_LABELS))

    def test_provenance_is_value_blind(self):
        res = _acquire(_FakeRangeTransport(_PREPARE_FEED))
        for slot, prov in res["provenance"].items():
            self.assertNotIn("open", prov)
            self.assertNotIn("close", prov)
            self.assertNotIn("account_login", prov)
            self.assertNotIn("login", prov)
            self.assertIn("bar_count", prov)
            self.assertEqual(prov["mode"], "historical_range")
        # The emitted identity block carries no raw login either.
        self.assertNotIn("account_login", res["identity"])

    def test_calls_use_exact_server_epoch_bounds(self):
        t = _FakeRangeTransport(_HAPPY)
        _acquire(t)
        reqs = N.build_bounded_native_range_requests(calendar=CANDIDATE, server_utc_offset_seconds=_OFF)
        by_label = {reqs[s]["timeframe"]: reqs[s] for s in FW.TF_LABELS}
        for call in t.calls:
            req = by_label[call["timeframe"]]
            self.assertEqual(call["date_from"], req["date_from_server_epoch"])
            self.assertEqual(call["date_to"], req["date_to_server_epoch"])
            self.assertEqual(call["symbol"], req["symbol"])

    def test_warmup_and_exit_tails_present(self):
        res = _acquire(_FakeRangeTransport(_HAPPY))
        d_opens = [r["open_time"] for r in res["native_by_tf"]["D"]]
        self.assertIn("2026-11-01T22:00:00Z", d_opens)   # warm-up Nov-2 server-day daily
        self.assertIn("2026-11-24T22:00:00Z", d_opens)   # near-cap exit daily
        self.assertIn("2026-11-25T18:00:00Z", [r["open_time"] for r in res["native_by_tf"]["H4"]])
        self.assertIn("2026-11-25T23:45:00Z", [r["open_time"] for r in res["native_by_tf"]["M15"]])

    def test_utc_mapping_subtracts_offset_exactly_once(self):
        res = _acquire(_FakeRangeTransport(_HAPPY))
        first = res["native_by_tf"]["D"][0]
        self.assertEqual(CAL._epoch_min(first["open_time"]) * 60, _HAPPY["D1"][0]["time"] - _OFF)

    def test_upper_bound_bar_past_date_to_rejected(self):
        reqs = N.build_bounded_native_range_requests(calendar=CANDIDATE, server_utc_offset_seconds=_OFF)
        pages = copy.deepcopy(_PREPARE_FEED)
        pages["D1"].append({"time": reqs["D"]["date_to_server_epoch"] + 86400, **_ohlc()})
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(pages))

    def test_lower_bound_bar_before_date_from_rejected(self):
        reqs = N.build_bounded_native_range_requests(calendar=CANDIDATE, server_utc_offset_seconds=_OFF)
        pages = copy.deepcopy(_PREPARE_FEED)
        pages["D1"].insert(0, {"time": reqs["D"]["date_from_server_epoch"] - 86400, **_ohlc()})
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(pages))

    def test_malformed_bar_rejected_at_acquire(self):
        # The acquire-level per-bar guards (non-dict / missing 'time' / non-int time) must bite in acquire itself,
        # before the converter's own duplicate guard. A FLOAT time at a WITHIN-bounds epoch reaches the type guard
        # (which precedes the bounds check), so it proves the acquire-layer guard, not the converter backstop.
        within = _PREPARE_FEED["D1"][0]["time"]  # a known in-bounds epoch
        for bad in (float(within), None):  # float time; missing-time handled below
            pages = copy.deepcopy(_PREPARE_FEED)
            pages["D1"].append({"time": bad, **_ohlc()} if bad is not None else {**_ohlc()})
            with self.subTest(bad=bad):
                with self.assertRaises(N.NativeCandleError):
                    _acquire(_FakeRangeTransport(pages))
        pages = copy.deepcopy(_PREPARE_FEED)
        pages["D1"].append("not-a-bar-object")
        with self.subTest(bad="non-dict"):
            with self.assertRaises(N.NativeCandleError):
                _acquire(_FakeRangeTransport(pages))

    def test_login_pin_enforced_when_probe_supplies_it(self):
        # Value-blind by default (no login pin), but when the probe DOES carry an expected account_login the
        # optional constant-time pin is enforced: a matching login passes, a mismatched login fails closed.
        ok_probe = _probe(); ok_probe["account_login"] = "51763832"      # matches the fake's default login
        res = _acquire(_FakeRangeTransport(_PREPARE_FEED), probe=ok_probe)
        self.assertEqual(set(res["native_by_tf"]), set(FW.TF_LABELS))
        bad_probe = _probe(); bad_probe["account_login"] = "99999999"    # != the fake's login
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED), probe=bad_probe)

    # ---- scope bound BEFORE any broker call: the transport must NOT be touched ----
    def test_wrong_pilot_name_fails_before_call(self):
        t = _FakeRangeTransport(_PREPARE_FEED)
        with self.assertRaises(N.NativeCandleError):
            _acquire(t, pilot_name="some-other-pilot")
        self.assertEqual(t.calls, [])

    def test_bad_probe_fails_before_call(self):
        # Probe-binding failures surface as the registry's own IdentityBindingError (unwrapped, by convention),
        # and must fire before any broker call.
        t = _FakeRangeTransport(_PREPARE_FEED)
        bad = _probe(); bad["trade_mode"] = 1  # demo, not live
        with self.assertRaises(REG.IdentityBindingError):
            _acquire(t, probe=bad)
        self.assertEqual(t.calls, [])

    def test_wrong_calendar_fails_before_call(self):
        t = _FakeRangeTransport(_PREPARE_FEED)
        cal = copy.deepcopy(CANDIDATE); cal["calendar_id"] = "is6_xauusd_std_v1"
        with self.assertRaises(N.NativeCandleError):
            _acquire(t, calendar=cal)
        self.assertEqual(t.calls, [])

    def test_wrong_offset_fails_before_call(self):
        t = _FakeRangeTransport(_PREPARE_FEED)
        for bad in (0, 3600, 10800):
            with self.assertRaises(N.NativeCandleError):
                _acquire(t, offset=bad)
        self.assertEqual(t.calls, [])

    def test_bad_timeout_fails_before_call(self):
        t = _FakeRangeTransport(_PREPARE_FEED)
        for bad in (0, -1, 0.0, True):
            with self.assertRaises(N.NativeCandleError):
                _acquire(t, timeout_s=bad)
        self.assertEqual(t.calls, [])

    def test_missing_transport_fails(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(None)
        with self.assertRaises(N.NativeCandleError):
            _acquire(object())  # no rates_range attribute

    # ---- per-page identity / echo binding ----
    def test_missing_identity_echo_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, drop_echo=True))

    def test_wrong_server_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, bad_server="SomeOther-Broker-Live"))

    def test_non_live_trade_mode_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, trade_mode=0))

    def test_cross_page_login_mismatch_rejected(self):
        logins = {FW.TF_LABELS["D"]: "A", FW.TF_LABELS["H4"]: "A", FW.TF_LABELS["M15"]: "B"}
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, logins=logins))

    def test_not_ok_response_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, ok=False))

    def test_empty_page_rejected(self):
        pages = copy.deepcopy(_PREPARE_FEED); pages[FW.TF_LABELS["H4"]] = []
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(pages))

    def test_symbol_echo_mismatch_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, force_symbol="XAUUSD.wrong"))

    def test_timeframe_echo_mismatch_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, force_timeframe="H1"))

    def test_mode_echo_mismatch_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, force_mode="count"))

    def test_bounds_echo_mismatch_rejected(self):
        with self.assertRaises(N.NativeCandleError):
            _acquire(_FakeRangeTransport(_PREPARE_FEED, bump_from=True))


if __name__ == "__main__":
    unittest.main()
