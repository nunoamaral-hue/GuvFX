"""Boundary-fixture proofs for the XAUUSD Nov-window PILOT (GuvFX-TIM, Part 37).

Review-only evidence. These tests change NO production behaviour; they pin, on fixtures
only, exactly how the frozen evaluator + the Part-36 pilot calendar candidate
(``is6_xauusd_std_pilot_20261104_20261124_v1``, trade-session window 01:05-23:55 local,
server UTC+2) treat the hard cases the Part-37 packet asks about:

Task 1 — session rules:
  * which candles are VALID SOURCE DATA (any complete candle; used for trend / pullback /
    exits) versus which can FORM A SETUP (open-minute must be in session) versus WHEN each
    entry variant may ENTER (A: next in-session 4H open; B: first in-session 15M after a
    trigger);
  * a native H4 candle that OPENS in the quote session before the trade session begins
    (local 01:00, the quote open, 5 min before the 01:05 trade open) is NOT a setup bar
    under the trade-window candidate, and the matching variant-A entry at that instant is
    EXPIRED (not a fabricated, untradeable fill) -- whereas a quote-session lower bound
    (01:00) WOULD admit that pre-trade entry. The candidate uses that trade-session lower
    bound like the APPROVED is6_eurusd_std_v1 pin (lower bound = the trade open, past the
    quote open), so the lower bound needs no change. Its FRIDAY close (23:55) is NOT
    independently evidenced in Git and does NOT match the EURUSD pin's trimmed Friday
    (23:50); that difference is proven immaterial below (no grid bar opens in [23:50, 23:55))
    but the true Friday trade close must be reconfirmed first-hand before pin approval.

Task 2 — exact acquisition bounds, both variants:
  * warm-up counts: trend_lookback_days+1 = 2 daily candles and pullback_len-1 = 1 prior H4
    must be visible at the first eligible setup; M15 warm-up = 0;
  * variant A needs 6 exit H4 from the entry bar INCLUSIVE (max_hold_bars); 5 -> UNRESOLVED;
  * variant B triggers within <=16 IN-SESSION 15M (out-of-session 15M never count), enters
    at the next in-session 15M, and exits on 6 H4 STRICTLY AFTER the entry open; a truncated
    tail -> UNRESOLVED; and variant B needs 15M data PAST the setup cutoff (date_to);
  * the whole chain for the latest eligible Nov-23 setup resolves with every candle strictly
    before 2026-11-26T00:00Z (the hard read cap).

The pilot calendar digest is unchanged by this packet: Part 37 adds proofs, not a new
calendar. (The digest pin itself is asserted in tests_htf_pullback_pilot.)
"""
from __future__ import annotations

import datetime as dt

from django.test import SimpleTestCase

from backtests import htf_pullback_pilots as pilots
from backtests import htf_pullback_study as s
from backtests.htf_pullback_fixtures import bundle, d1, h4, m15
from research.market_data import tim_session_calendar as CAL

PILOT_CAL = pilots.PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE
V2 = s.EVALUATOR_REVISION_V2

# Hard read cap: no candle at/after this instant is ever acquired for the pilot.
HARD_CAP = "2026-11-26T00:00:00Z"
DATE_FROM = pilots.PILOT_XAUUSD_2026_11_SPEC.date_from  # 2026-11-04
DATE_TO = pilots.PILOT_XAUUSD_2026_11_SPEC.date_to      # 2026-11-24

# A down-close setup bar (UP pullback): R = 1919-1910 = 9, close 1912 > last daily open 1905.
_SETUP = (1917, 1919, 1910, 1912)
# A prior down-close 4H (the single warm-up / pullback bar).
_PRIOR = (1922, 1924, 1915, 1916)


def _utc_for_local(y, mo, d, hh, mm=0) -> str:
    """UTC 'Z' open_time whose server-local (UTC+2, the pilot's November offset) wall-clock
    is (y-mo-d hh:mm). local = UTC + 2h  =>  UTC = local - 2h."""
    base = dt.datetime(y, mo, d, hh, mm, tzinfo=dt.timezone.utc) - dt.timedelta(hours=2)
    return base.strftime("%Y-%m-%dT%H:%M:%SZ")


def _emin(iso: str) -> int:
    return CAL._epoch_min(iso)


def _parse(b: dict):
    """Parse a raw fixture bundle into (daily, h4, m15) Candle lists, as evaluate_study does."""
    return (
        s._parse_candles(b["D"], "D"),
        s._parse_candles(b["H4"], "H4"),
        s._parse_candles(b["M15"], "M15"),
    )


def _detect(b: dict, spec, cal=PILOT_CAL):
    daily, h4s, m15s = _parse(b)
    opps = s.detect_opportunities(h4s, daily, cal, spec, revision=V2)
    return opps, daily, h4s, m15s


# Reused UP-trend daily context for Wed 2026-11-11 setups: two COMPLETE dailies
# (Mon/Tue) + an incomplete current daily. close 1920 > 1905 -> UP; last daily open = 1905.
def _dailies_nov11():
    return [
        d1("2026-11-09", 1900, 1910, 1895, 1905),
        d1("2026-11-10", 1905, 1925, 1902, 1920),
        d1("2026-11-11", 1918, 1940, 1908, 1935, complete=False),
    ]


def _spec(date_from=DATE_FROM, date_to=DATE_TO):
    return s.HtfPullbackSpec(
        calendar_id=pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID,
        date_from=date_from, date_to=date_to,
    )


def _setup_pair(setup_open_utc, prior_open_utc):
    return [
        h4(prior_open_utc, *_PRIOR),
        h4(setup_open_utc, *_SETUP),
    ]


# ===========================================================================
# Task 1 — session rules: source vs setup vs entry.
# ===========================================================================
class BoundarySessionRuleTests(SimpleTestCase):
    def test_trade_window_half_open_edges(self):
        """The candidate encodes the TRADE window 01:05-23:55 local, half-open [open, close).
        Positive + negative controls on a Wed (in-session) and the weekend (closed)."""
        cal = PILOT_CAL
        self.assertFalse(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 11, 1, 0))))   # 01:00 quote-open: OUT
        self.assertTrue(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 11, 1, 5))))    # 01:05 trade-open: IN
        self.assertTrue(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 11, 12, 0))))   # mid-session: IN
        self.assertTrue(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 11, 23, 54))))  # 23:54: IN
        self.assertFalse(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 11, 23, 55))))  # 23:55 trade-close: OUT
        # Weekend fully closed (Sat 2026-11-07, Sun 2026-11-08).
        self.assertFalse(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 7, 12, 0))))
        self.assertFalse(CAL.is_in_session(cal, _emin(_utc_for_local(2026, 11, 8, 12, 0))))

    def _one_setup_bundle(self, setup_open_utc, prior_open_utc, *, extra_h4=(), m15s=()):
        H4 = _setup_pair(setup_open_utc, prior_open_utc) + list(extra_h4)
        return bundle(_dailies_nov11(), H4, list(m15s))

    def test_in_session_open_forms_setup_but_break_open_does_not(self):
        """Same setup-bar OHLC; ONLY its open minute moves. Opening at local 04:00 (in session)
        -> 1 opportunity; opening at local 00:00 (the 00:00-01:05 daily break) -> 0. The gate is
        is_in_session(setup.open_min): a break-opening bar is valid source data, never a setup."""
        spec = _spec()
        b_in = self._one_setup_bundle(_utc_for_local(2026, 11, 11, 4), _utc_for_local(2026, 11, 11, 0))
        self.assertEqual(len(_detect(b_in, spec)[0]), 1)
        b_break = self._one_setup_bundle(_utc_for_local(2026, 11, 11, 0), _utc_for_local(2026, 11, 10, 20))
        self.assertEqual(len(_detect(b_break, spec)[0]), 0)

    def test_quote_before_trade_open_is_not_a_setup(self):
        """A native H4 opening at local 01:00 (the QUOTE open, 5 min before the 01:05 TRADE open)
        is NOT a setup bar under the trade-window candidate; the same bar at 04:00 is."""
        spec = _spec()
        b_quote = self._one_setup_bundle(_utc_for_local(2026, 11, 11, 1, 0), _utc_for_local(2026, 11, 10, 21))
        self.assertEqual(len(_detect(b_quote, spec)[0]), 0)
        b_ok = self._one_setup_bundle(_utc_for_local(2026, 11, 11, 4), _utc_for_local(2026, 11, 11, 0))
        self.assertEqual(len(_detect(b_ok, spec)[0]), 1)

    def test_out_of_session_h4_is_still_valid_source_data_as_a_pullback_bar(self):
        """An out-of-session H4 (opens local 00:00, the break) can still be the PRIOR pullback
        bar of an in-session setup: it is read as source data, just never a setup bar itself."""
        spec = _spec()
        b = self._one_setup_bundle(_utc_for_local(2026, 11, 11, 4), _utc_for_local(2026, 11, 11, 0))
        opps, _daily, h4s, _m15 = _detect(b, spec)
        self.assertEqual(len(opps), 1)  # the break-opening bar fed the pullback run but was not the setup
        self.assertFalse(CAL.is_in_session(PILOT_CAL, h4s[0].open_min))  # prior bar is out of session

    def test_trade_window_refuses_a_pre_trade_entry_that_a_quote_window_would_admit(self):
        """Governance proof for keeping the TRADE lower bound. Setup opens local 21:00 (in session)
        and its NEXT 4H opens local 01:00 (quote-before-trade). Variant A under the trade-window
        candidate -> EXPIRED (no untradeable fill). Under a hypothetical quote-window calendar
        (lower bound 01:00) the SAME entry is admitted -> a 01:00 pre-trade fill."""
        spec = _spec()
        setup_open = _utc_for_local(2026, 11, 11, 21)
        prior_open = _utc_for_local(2026, 11, 11, 17)
        next_open = _utc_for_local(2026, 11, 12, 1, 0)   # local 01:00 next day -> variant-A entry candidate
        after_next = _utc_for_local(2026, 11, 12, 5, 0)  # exit candle for the quote-window branch
        extra = [
            h4(next_open, 1913, 1918, 1912, 1916),
            h4(after_next, 1916, 1930, 1915, 1928),
        ]
        b = self._one_setup_bundle(setup_open, prior_open, extra_h4=extra)
        opps, _daily, h4s, _m15 = _detect(b, spec)
        self.assertEqual(len(opps), 1)
        oa = s._variant_a(opps[0], h4s, PILOT_CAL, spec)
        self.assertEqual(oa.disposition, s.EXPIRED)  # next 4H opens 01:00 (out of session) -> expired
        # Hypothetical QUOTE-window calendar: same bytes, lower bound moved to the quote open 01:00.
        quote_cal = dict(PILOT_CAL)
        quote_cal["weekly_sessions_local"] = {wd: [["01:00", "23:55"]] for wd in ("1", "2", "3", "4", "5")}
        opps_q, _dq, h4q, _mq = _detect(b, spec, cal=quote_cal)
        self.assertEqual(len(opps_q), 1)
        oa_q = s._variant_a(opps_q[0], h4q, quote_cal, spec)
        self.assertEqual(oa_q.disposition, s.TAKEN)       # quote window admits the pre-trade (01:00) entry
        self.assertEqual(oa_q.entry_time, next_open)

    def test_friday_close_2355_vs_2350_is_immaterial_to_grid_bars(self):
        """Part-37 governance control (closes the 'zero Friday fixture' gap). The candidate's
        FRIDAY close (23:55) is NOT independently evidenced in Git and differs from the approved
        is6_eurusd_std_v1 pin's trimmed Friday (23:50). This proves the difference cannot change
        any opportunity/entry on real grid data: the two closes disagree ONLY on local
        23:50-23:54, and no M15 (opens :00/:15/:30/:45) or H4 (4h grid; last pre-close open is
        20:00 or 21:00) candle ever opens in that 5-minute window -- and the evaluator gates on a
        candle's OPEN minute. (The true Friday trade close must still be reconfirmed first-hand
        before pin approval; if it is 23:50, re-pin with a new digest.)"""
        fri = (2026, 11, 20)  # a Friday inside the pilot window [Nov 4, Nov 24)
        pilot = PILOT_CAL     # Friday 23:55
        trimmed = dict(PILOT_CAL)  # hypothetical EURUSD-style trimmed Friday 23:50
        trimmed["weekly_sessions_local"] = {
            "1": [["01:05", "23:55"]], "2": [["01:05", "23:55"]],
            "3": [["01:05", "23:55"]], "4": [["01:05", "23:55"]],
            "5": [["01:05", "23:50"]],
        }
        # Positive control: a Friday mid-session minute is in session under the candidate.
        self.assertTrue(CAL.is_in_session(pilot, _emin(_utc_for_local(*fri, 12, 0))))
        # Every M15 grid open in the last session hours agrees under both Friday closes...
        for hh, mm in [(22, 0), (22, 15), (22, 30), (22, 45), (23, 0), (23, 15), (23, 30), (23, 45)]:
            u = _emin(_utc_for_local(*fri, hh, mm))
            self.assertEqual(CAL.is_in_session(pilot, u), CAL.is_in_session(trimmed, u))
        # ...and the first M15 after the close (local 00:00 Sat) is out under both.
        sat0 = _emin(_utc_for_local(2026, 11, 21, 0, 0))
        self.assertFalse(CAL.is_in_session(pilot, sat0))
        self.assertFalse(CAL.is_in_session(trimmed, sat0))
        # Every H4 grid open (both the 00:00-aligned 16/20 and the 01:00-aligned 17/21) agrees.
        for hh in (16, 20, 17, 21):
            u = _emin(_utc_for_local(*fri, hh, 0))
            self.assertEqual(CAL.is_in_session(pilot, u), CAL.is_in_session(trimmed, u))
        # The two closes differ ONLY on local 23:50-23:54, where NO M15/H4 bar opens.
        for mm in (50, 52, 54):
            u = _emin(_utc_for_local(*fri, 23, mm))
            self.assertTrue(CAL.is_in_session(pilot, u))     # in under 23:55
            self.assertFalse(CAL.is_in_session(trimmed, u))  # out under 23:50
            self.assertNotEqual(mm % 15, 0)                  # not an M15 grid open


# ===========================================================================
# Task 2 — exact acquisition bounds, both variants.
# ===========================================================================
class BoundaryAcquisitionTests(SimpleTestCase):
    def test_warmup_requires_two_completed_daily_candles(self):
        """trend_lookback_days + 1 = 2 completed dailies must be visible at the setup."""
        spec = _spec()
        H4 = _setup_pair(_utc_for_local(2026, 11, 11, 4), _utc_for_local(2026, 11, 11, 0))
        one = bundle(
            [d1("2026-11-10", 1905, 1925, 1902, 1920), d1("2026-11-11", 1918, 1940, 1908, 1935, complete=False)],
            H4, [],
        )
        self.assertEqual(len(_detect(one, spec)[0]), 0)  # one completed daily -> no trend -> 0
        two = bundle(_dailies_nov11(), H4, [])
        self.assertEqual(len(_detect(two, spec)[0]), 1)  # two -> trend established -> 1

    def test_warmup_requires_one_prior_h4(self):
        """pullback_len = 2 visible H4 (the setup + 1 prior) are needed; the prior is the single
        warm-up H4."""
        spec = _spec()
        setup_only = bundle(_dailies_nov11(), [h4(_utc_for_local(2026, 11, 11, 4), *_SETUP)], [])
        self.assertEqual(len(_detect(setup_only, spec)[0]), 0)
        with_prior = bundle(_dailies_nov11(), _setup_pair(_utc_for_local(2026, 11, 11, 4), _utc_for_local(2026, 11, 11, 0)), [])
        self.assertEqual(len(_detect(with_prior, spec)[0]), 1)

    def test_variant_a_needs_six_exit_h4_from_entry_inclusive(self):
        """Variant A exits on 6 H4 from the entry bar INCLUSIVE (max_hold_bars=6). Flat bars that
        never touch target/stop -> a full horizon is a time-stop TAKEN; one bar short -> UNRESOLVED."""
        spec = _spec()
        setup_open = _utc_for_local(2026, 11, 11, 4)
        prior_open = _utc_for_local(2026, 11, 11, 0)
        # All UP-close flats (close>open) so they never form a SECOND down-close pullback setup;
        # ranges stay inside [S_lvl 1904, T_lvl 1926.5] so no target/stop fires -> time-stop.
        flats_full = [
            h4(_utc_for_local(2026, 11, 11, 8), 1913, 1917, 1912, 1915),  # entry bar (A enters at its open)
            h4(_utc_for_local(2026, 11, 11, 12), 1913, 1917, 1912, 1915),
            h4(_utc_for_local(2026, 11, 11, 16), 1913, 1917, 1912, 1915),
            h4(_utc_for_local(2026, 11, 11, 20), 1913, 1917, 1912, 1915),
            h4(_utc_for_local(2026, 11, 12, 0), 1913, 1917, 1912, 1915),
            h4(_utc_for_local(2026, 11, 12, 4), 1913, 1917, 1912, 1915),
        ]
        b_full = bundle(_dailies_nov11(), _setup_pair(setup_open, prior_open) + flats_full, [])
        opps, _d, h4s, _m = _detect(b_full, spec)
        self.assertEqual(len(opps), 1)
        oa_full = s._variant_a(opps[0], h4s, PILOT_CAL, spec)
        self.assertEqual(oa_full.disposition, s.TAKEN)
        self.assertEqual(oa_full.exit_reason, "time_stop")
        b_short = bundle(_dailies_nov11(), _setup_pair(setup_open, prior_open) + flats_full[:5], [])
        opps_s, _d2, h4s2, _m2 = _detect(b_short, spec)
        oa_short = s._variant_a(opps_s[0], h4s2, PILOT_CAL, spec)
        self.assertEqual(oa_short.disposition, s.UNRESOLVED)  # 5 exit H4 < max_hold_bars -> truncated horizon

    def _m15_run(self, start_utc, n, o, h, l, c):
        out = []
        t = dt.datetime.strptime(start_utc[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
        for _ in range(n):
            out.append(m15(t.strftime("%Y-%m-%dT%H:%M:%SZ"), o, h, l, c))
            t += dt.timedelta(minutes=15)
        return out

    def test_variant_b_triggers_within_sixteen_in_session_m15(self):
        """Variant B counts only IN-SESSION 15M toward the 16-bar window; the 16th may trigger,
        a 17th is never reached (MISSED)."""
        spec = _spec()
        setup_open = _utc_for_local(2026, 11, 11, 4)   # local 04:00; close local 08:00 (UTC 06:00)
        prior_open = _utc_for_local(2026, 11, 11, 0)
        tail = [
            h4(_utc_for_local(2026, 11, 11, 12), 1920, 1922, 1918, 1921),
            h4(_utc_for_local(2026, 11, 11, 16), 1921, 1935, 1920, 1934),  # high 1935 >= B target -> resolves
            h4(_utc_for_local(2026, 11, 11, 20), 1934, 1936, 1930, 1933),
            h4(_utc_for_local(2026, 11, 12, 0), 1933, 1936, 1930, 1934),
            h4(_utc_for_local(2026, 11, 12, 4), 1934, 1936, 1930, 1935),
            h4(_utc_for_local(2026, 11, 12, 8), 1935, 1937, 1931, 1936),
        ]
        H4 = _setup_pair(setup_open, prior_open) + tail
        # 15 in-session non-trigger M15 (from the setup close local 08:00), then the 16th triggers.
        flats = self._m15_run(_utc_for_local(2026, 11, 11, 8), 15, 1916, 1917, 1916, 1917)
        trigger = m15(_utc_for_local(2026, 11, 11, 11, 45), 1917, 1921, 1916, 1920)  # 16th in-session -> trigger
        entry = m15(_utc_for_local(2026, 11, 11, 12, 0), 1920, 1922, 1919, 1921)     # next in-session 15M -> entry
        b = bundle(_dailies_nov11(), H4, flats + [trigger, entry])
        opps, _d, h4s, m15s = _detect(b, spec)
        self.assertEqual(len(opps), 1)
        ob = s._variant_b(opps[0], h4s, m15s, PILOT_CAL, spec)
        self.assertEqual(ob.disposition, s.TAKEN)
        self.assertEqual(ob.entry_time, entry["open_time"])
        # Same 16 in-session M15 but none trigger -> MISSED (17th never consulted).
        flats16 = self._m15_run(_utc_for_local(2026, 11, 11, 8), 16, 1916, 1917, 1916, 1917)
        late = m15(_utc_for_local(2026, 11, 11, 12, 0), 1917, 1921, 1916, 1920)  # would be the 17th
        b2 = bundle(_dailies_nov11(), H4, flats16 + [late])
        opps2, _d2, h4s2, m15s2 = _detect(b2, spec)
        ob2 = s._variant_b(opps2[0], h4s2, m15s2, PILOT_CAL, spec)
        self.assertEqual(ob2.disposition, s.MISSED)

    def test_variant_b_entry_skips_out_of_session_m15(self):
        """The entry is the next IN-SESSION 15M after the trigger; an out-of-session 15M right
        after the trigger is skipped."""
        spec = _spec()
        setup_open = _utc_for_local(2026, 11, 11, 16)  # local 16:00; close local 20:00 (UTC 18:00)
        prior_open = _utc_for_local(2026, 11, 11, 12)
        H4 = _setup_pair(setup_open, prior_open) + [
            h4(_utc_for_local(2026, 11, 11, 20), 1920, 1922, 1918, 1921),
            h4(_utc_for_local(2026, 11, 12, 4), 1921, 1935, 1920, 1934),
            h4(_utc_for_local(2026, 11, 12, 8), 1934, 1936, 1930, 1933),
            h4(_utc_for_local(2026, 11, 12, 12), 1933, 1936, 1930, 1934),
            h4(_utc_for_local(2026, 11, 12, 16), 1934, 1936, 1930, 1935),
            h4(_utc_for_local(2026, 11, 12, 20), 1935, 1937, 1931, 1936),
        ]
        trigger = m15(_utc_for_local(2026, 11, 11, 23, 45), 1917, 1921, 1916, 1920)  # local 23:45 in session -> trigger
        oos = m15(_utc_for_local(2026, 11, 12, 0, 0), 1920, 1921, 1919, 1920)        # local 00:00 next day: OUT
        entry = m15(_utc_for_local(2026, 11, 12, 1, 15), 1920, 1922, 1919, 1921)     # local 01:15: first in-session
        b = bundle(_dailies_nov11(), H4, [trigger, oos, entry])
        opps, _d, h4s, m15s = _detect(b, spec)
        self.assertEqual(len(opps), 1)
        self.assertFalse(CAL.is_in_session(PILOT_CAL, _emin(oos["open_time"])))
        ob = s._variant_b(opps[0], h4s, m15s, PILOT_CAL, spec)
        self.assertEqual(ob.entry_time, entry["open_time"])  # entry skipped the 00:00 out-of-session 15M

    def test_latest_eligible_setup_tail_fits_before_the_hard_cap(self):
        """The LATEST eligible setup confirms just before date_to (2026-11-24T00:00Z). Variant B
        needs 15M PAST the cutoff (trigger + entry on 2026-11-24) and 6 H4 strictly after entry;
        every acquired candle is strictly before the 2026-11-26T00:00Z hard cap, and it resolves."""
        spec = _spec()
        D = [
            d1("2026-11-19", 1900, 1910, 1895, 1905),
            d1("2026-11-20", 1905, 1925, 1902, 1920),  # UP; last daily open 1905
            d1("2026-11-23", 1918, 1940, 1908, 1935, complete=False),
        ]
        setup_open = _utc_for_local(2026, 11, 23, 20)  # local 20:00 Nov-23 -> close local 00:00 Nov-24 (UTC 22:00 Nov-23)
        prior_open = _utc_for_local(2026, 11, 23, 16)
        H4 = [
            h4(prior_open, *_PRIOR),
            h4(setup_open, *_SETUP),
            h4(_utc_for_local(2026, 11, 24, 4), 1921, 1923, 1918, 1922),
            h4(_utc_for_local(2026, 11, 24, 8), 1922, 1924, 1919, 1923),
            h4(_utc_for_local(2026, 11, 24, 12), 1923, 1925, 1920, 1924),
            h4(_utc_for_local(2026, 11, 24, 16), 1924, 1938, 1922, 1937),  # high 1938 -> B target resolves
            h4(_utc_for_local(2026, 11, 24, 20), 1937, 1939, 1934, 1938),
            h4(_utc_for_local(2026, 11, 25, 0), 1938, 1940, 1935, 1939),
        ]
        # In-session 15M of the Nov-24 morning session. Under +2, local 01:15-02:00 Nov-24 is still
        # UTC 23:15-00:00 Nov-23; the trigger at local 02:15 (UTC 00:15 Nov-24) and the entry at local
        # 02:30 (UTC 00:30 Nov-24) are the first bars PAST the UTC setup cutoff (date_to 00:00Z).
        flats = [
            m15(_utc_for_local(2026, 11, 24, 1, 15), 1916, 1917, 1916, 1917),
            m15(_utc_for_local(2026, 11, 24, 1, 30), 1916, 1917, 1916, 1917),
            m15(_utc_for_local(2026, 11, 24, 1, 45), 1916, 1917, 1916, 1917),
            m15(_utc_for_local(2026, 11, 24, 2, 0), 1916, 1917, 1916, 1917),
        ]
        trigger = m15(_utc_for_local(2026, 11, 24, 2, 15), 1917, 1921, 1916, 1920)  # 5th in-session 15M -> trigger
        entry = m15(_utc_for_local(2026, 11, 24, 2, 30), 1920, 1922, 1919, 1921)    # next in-session 15M -> entry
        b = bundle(D, H4, flats + [trigger, entry])
        opps, _d, h4s, m15s = _detect(b, spec)
        self.assertEqual(len(opps), 1)
        self.assertLess(opps[0].setup_bar.close_min, s._date_midnight_epoch_min(DATE_TO))  # confirms in-window
        ob = s._variant_b(opps[0], h4s, m15s, PILOT_CAL, spec)
        self.assertEqual(ob.entry_time, entry["open_time"])
        self.assertGreater(_emin(ob.entry_time), s._date_midnight_epoch_min(DATE_TO))  # M15 needed PAST the cutoff
        self.assertEqual(ob.disposition, s.TAKEN)  # full tail available -> resolved
        cap = _emin(HARD_CAP)
        for c in h4s + m15s + _parse(b)[0]:
            self.assertLess(c.open_min, cap)
            self.assertLessEqual(c.close_min, cap)

    def test_truncating_the_tail_at_date_to_leaves_the_late_setup_unresolved(self):
        """If acquisition stops at the setup cutoff (date_to) instead of extending the ~Nov-25
        variant-B tail, the latest setup's variant B runs out of exit H4 -> UNRESOLVED."""
        spec = _spec()
        D = [
            d1("2026-11-19", 1900, 1910, 1895, 1905),
            d1("2026-11-20", 1905, 1925, 1902, 1920),
            d1("2026-11-23", 1918, 1940, 1908, 1935, complete=False),
        ]
        setup_open = _utc_for_local(2026, 11, 23, 20)
        prior_open = _utc_for_local(2026, 11, 23, 16)
        trigger = m15(_utc_for_local(2026, 11, 24, 1, 15), 1917, 1921, 1916, 1920)
        entry = m15(_utc_for_local(2026, 11, 24, 1, 30), 1920, 1922, 1919, 1921)
        H4 = [h4(prior_open, *_PRIOR), h4(setup_open, *_SETUP)]  # NO exit H4 after entry
        b = bundle(D, H4, [trigger, entry])
        opps, _d, h4s, m15s = _detect(b, spec)
        self.assertEqual(len(opps), 1)
        ob = s._variant_b(opps[0], h4s, m15s, PILOT_CAL, spec)
        self.assertEqual(ob.disposition, s.UNRESOLVED)
