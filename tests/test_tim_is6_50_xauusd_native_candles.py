"""Fixture tests for the scoped XAUUSD native-candle path (GuvFX-TIM, ADR-0149, Part 39). Research venv.

Covers the single UTC mapping, native (server-grid) alignment — accepting a broker-midnight daily candle
at UTC+2 and rejecting a UTC-midnight daily and a UTC-grid H4 — the wrong-timeframe / wrong-day inputs,
the warm-up and the latest variant-B entry + exit tail, the hard read cap, and the identity / pilot-calendar
/ operator-evidence acceptance gates. All fail-closed. No real key / NAS / broker / publication. Value-blind.
"""
import copy
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from research.market_data import tim_is6_50_xauusd_native_candles as N  # noqa: E402
from research.market_data import tim_htf_fixture_writer as FW  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
