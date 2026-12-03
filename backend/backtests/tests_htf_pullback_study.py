"""
Acceptance matrix for the XAUUSD HTF-pullback study (ADR-0144), fixtures only.

Covers the packet's required checks:
  * frozen setup detection (daily trend + 4H pullback + retracement guard);
  * point-in-time replay (incomplete / future candles never read; no look-ahead);
  * gold session calendar respected (out-of-session entries expire/skip);
  * every disposition (taken / expired / missed / invalidated / unresolved / time-stop);
  * the A-vs-B comparison, and the edge mechanism (B sidesteps a loser);
  * metrics: expectancy per opportunity + per trade, drawdown, uncertainty, cost sensitivity;
  * simulated spreads/fills labelled explicitly;
  * verdict decision rule (insufficient / evidence / no-edge) + "insufficient" default on fixtures;
  * determinism: submit -> replay -> reopen -> reproduce = identical result_digest;
  * sealed forward window refused by construction; owner-scoping; input bounds.

The sealed EURUSD forward window is never used by any test here.
"""
import datetime as dt

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.test import SimpleTestCase, TestCase

from backtests import htf_pullback_study as S
from backtests import htf_pullback_fixtures as F
from backtests import htf_pullback_study_api as api
from backtests.models import HtfPullbackStudy

User = get_user_model()


# ---------------------------------------------------------------------------
# Pure-core tests (no DB).
# ---------------------------------------------------------------------------
class SetupDetectionTests(SimpleTestCase):
    def test_uptrend_pullback_detected(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        self.assertEqual(res.opportunities, 1)
        self.assertEqual(res.variant_a["trades_taken"], 1)
        self.assertEqual(res.variant_b["trades_taken"], 1)

    def test_flat_trend_yields_no_opportunity(self):
        b = F.uptrend_pullback_with_trigger()
        # Make Mon==Tue daily close (flat) -> no trend -> no setup.
        b["D"][1] = F.d1("2026-11-10", 1905, 1925, 1902, 1905)  # close == Mon close 1905
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.opportunities, 0)

    def test_retracement_guard_rejects_close_below_daily_open(self):
        b = F.uptrend_pullback_with_trigger()
        # Push the setup bar close below the last completed daily open (1905) -> guard fails.
        b["H4"][1] = F.h4("2026-11-11T12:00:00Z", 1917, 1919, 1900, 1903)  # close 1903 < 1905
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.opportunities, 0)

    def test_pullback_len_requires_consecutive_down_closes(self):
        b = F.uptrend_pullback_with_trigger()
        # Make the first 4H an UP-close -> run of 2 down-closes broken.
        b["H4"][0] = F.h4("2026-11-11T08:00:00Z", 1915, 1924, 1914, 1922)  # up-close
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.opportunities, 0)


class CalendarAuthorityTests(SimpleTestCase):
    def test_out_of_session_setup_bar_excluded(self):
        # A 4H pullback whose setup/entry bars sit on Saturday (fully closed) must
        # NOT be counted as an opportunity or a covered session.
        D = [
            F.d1("2026-11-12", 1900, 1910, 1895, 1905),  # Thu
            F.d1("2026-11-13", 1905, 1925, 1902, 1920),  # Fri close 1920 > 1905 -> UP
            F.d1("2026-11-14", 1918, 1940, 1908, 1935, complete=False),
        ]
        H4 = [
            F.h4("2026-11-14T08:00:00Z", 1922, 1924, 1915, 1916),  # Saturday (closed) down-close
            F.h4("2026-11-14T12:00:00Z", 1917, 1919, 1910, 1912),  # Saturday setup bar -> excluded
            F.h4("2026-11-14T16:00:00Z", 1913, 1928, 1912, 1927),
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), F.bundle(D, H4, []))
        self.assertEqual(res.opportunities, 0)
        self.assertEqual(res.sessions_covered, 0)

    def test_calendar_id_mismatch_refused(self):
        cal = S.load_gold_calendar()
        cal = dict(cal)
        cal["calendar_id"] = "some_other_calendar"  # valid shape, wrong id
        with self.assertRaises(S.StudySpecError):
            S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger(), cal)


class PointInTimeTests(SimpleTestCase):
    def test_incomplete_daily_not_counted_even_if_closed(self):
        # A daily that is closed before the decision but marked incomplete must be ignored.
        b = F.uptrend_pullback_with_trigger()
        b["D"][1] = F.d1("2026-11-10", 1905, 1925, 1902, 1920, complete=False)
        # Now only Mon is a visible completed daily -> < lookback+1 -> no trend -> no opportunity.
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.opportunities, 0)

    def test_future_candle_never_read(self):
        # The Wed daily (closes Thu 00:00Z, after the Wed setup) must not drive the trend,
        # even if we (wrongly) mark it complete: the close_time gate still excludes it.
        b = F.uptrend_pullback_with_trigger()
        b["D"][2] = F.d1("2026-11-11", 1918, 1990, 1500, 1510, complete=True)  # a crash day, if read
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        # Trend is still UP (Tue>Mon); the crash Wed daily is in the future at decision time.
        self.assertEqual(res.opportunities, 1)
        self.assertEqual(res.variant_a["exit_reasons"]["target"], 1)

    def test_incomplete_setup_bar_skipped(self):
        b = F.uptrend_pullback_with_trigger()
        b["H4"][1] = F.h4("2026-11-11T12:00:00Z", 1917, 1919, 1910, 1912, complete=False)
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.opportunities, 0)


class DispositionTests(SimpleTestCase):
    def test_variant_b_missed_without_trigger(self):
        b = F.uptrend_pullback_with_trigger()
        # Remove the trigger: no 15M closes above the setup high (1919).
        b["M15"] = [
            F.m15("2026-11-11T16:00:00Z", 1913, 1916, 1912, 1915),
            F.m15("2026-11-11T16:15:00Z", 1915, 1917, 1913, 1916),
            F.m15("2026-11-11T16:30:00Z", 1916, 1918, 1914, 1917),
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_b["missed"], 1)
        self.assertEqual(res.variant_b["trades_taken"], 0)
        self.assertEqual(res.variant_a["trades_taken"], 1)  # A unaffected

    def test_variant_b_invalidated_before_trigger(self):
        b = F.uptrend_pullback_with_trigger()
        # A 15M candle dips below the setup low (1910) before any trigger -> invalidated.
        b["M15"] = [
            F.m15("2026-11-11T16:00:00Z", 1913, 1914, 1905, 1908),  # low 1905 < setup low 1910
            F.m15("2026-11-11T16:15:00Z", 1908, 1921, 1907, 1920),  # would have triggered, but too late
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_b["invalidated"], 1)
        self.assertEqual(res.variant_b["trades_taken"], 0)

    def test_variant_a_expired_when_entry_missing(self):
        b = F.uptrend_pullback_with_trigger()
        # Drop every 4H after the setup bar -> no A entry bar.
        b["H4"] = b["H4"][:2]
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_a["expired"], 1)
        self.assertEqual(res.variant_a["trades_taken"], 0)

    def test_variant_a_expired_when_entry_out_of_session(self):
        b = F.uptrend_pullback_with_trigger()
        # Move the setup one slot earlier so the A entry bar opens at 20:00Z
        # (local 22:00, inside the gold daily break -> out of session).
        b["H4"] = [
            F.h4("2026-11-11T08:00:00Z", 1922, 1924, 1915, 1916),
            F.h4("2026-11-11T12:00:00Z", 1917, 1919, 1910, 1912),  # setup bar
            F.h4("2026-11-11T20:00:00Z", 1913, 1928, 1912, 1927),  # entry bar open 20:00Z == local 22:00 (break)
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_a["expired"], 1)

    def test_unresolved_when_no_exit_candles(self):
        b = F.uptrend_pullback_with_trigger()
        # A enters at 16:00Z but there is no 4H exit candle (drop the 16:00 and 20:00 bars,
        # re-add only the entry bar with no range movement and nothing after).
        b["H4"] = [
            F.h4("2026-11-11T08:00:00Z", 1922, 1924, 1915, 1916),
            F.h4("2026-11-11T12:00:00Z", 1917, 1919, 1910, 1912),  # setup bar
            F.h4("2026-11-11T16:00:00Z", 1913, 1914, 1912, 1913, complete=False),  # entry bar incomplete -> not an exit candle
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_a["unresolved"], 1)

    def test_time_stop_marks_to_close(self):
        spec = S.HtfPullbackSpec(max_hold_bars=1)
        b = F.uptrend_pullback_with_trigger()
        # Entry bar neither targets nor stops within 1 bar -> time stop at close.
        b["H4"][2] = F.h4("2026-11-11T16:00:00Z", 1913, 1915, 1911, 1914)  # no TP(1927)/SL(1902) hit
        res = S.evaluate_study(spec, b)
        self.assertEqual(res.variant_a["exit_reasons"]["time_stop"], 1)

    def test_pessimistic_tie_break_is_stop(self):
        b = F.uptrend_pullback_with_trigger()
        # Entry bar whose range spans BOTH A's target and stop -> pessimistic stop.
        b["H4"][2] = F.h4("2026-11-11T16:00:00Z", 1913, 1930, 1900, 1915)  # high>=1927 and low<=1902
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_a["exit_reasons"]["stop"], 1)
        self.assertLess(res.variant_a["total_R"], 0)


class EdgeMechanismTests(SimpleTestCase):
    def test_b_sidesteps_a_loser_via_invalidation(self):
        """A takes a trade that stops; B is invalidated out of it -> B beats A per opportunity."""
        b = F.uptrend_pullback_with_trigger()
        # Setup bar: R=10, low 1910, A stop at ~1902. A entry bar dips to 1900 (stops A).
        b["H4"][1] = F.h4("2026-11-11T12:00:00Z", 1917, 1920, 1910, 1912)  # R=10
        b["H4"][2] = F.h4("2026-11-11T16:00:00Z", 1912, 1915, 1900, 1904)  # low 1900 -> A stop
        b["H4"][3] = F.h4("2026-11-11T20:00:00Z", 1904, 1908, 1902, 1906)
        # B: the same adverse dip breaks the invalidation level (setup low 1910) -> B invalidated.
        b["M15"] = [F.m15("2026-11-11T16:00:00Z", 1912, 1914, 1900, 1903)]  # low 1900 < 1910
        res = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(res.variant_a["exit_reasons"]["stop"], 1)
        self.assertEqual(res.variant_b["invalidated"], 1)
        self.assertEqual(res.variant_b["trades_taken"], 0)
        self.assertLess(res.variant_a["net_expectancy_per_opportunity_R"],
                        res.variant_b["net_expectancy_per_opportunity_R"])
        self.assertGreater(res.edge_per_opportunity_R, 0.0)

    def test_downtrend_symmetric(self):
        D = [
            F.d1("2026-11-09", 1900, 1905, 1890, 1895),      # Mon
            F.d1("2026-11-10", 1895, 1898, 1875, 1880),      # Tue close 1880 < Mon 1895 -> DOWN; daily open 1895
            F.d1("2026-11-11", 1882, 1890, 1860, 1865, complete=False),
        ]
        H4 = [
            F.h4("2026-11-11T08:00:00Z", 1878, 1886, 1877, 1884),  # up-close #1
            F.h4("2026-11-11T12:00:00Z", 1884, 1890, 1881, 1888),  # up-close #2 setup; close 1888 < daily open 1895
            F.h4("2026-11-11T16:00:00Z", 1887, 1888, 1872, 1874),  # A entry: falls to target
            F.h4("2026-11-11T20:00:00Z", 1874, 1876, 1860, 1862),
        ]
        M15 = [
            F.m15("2026-11-11T16:00:00Z", 1887, 1888, 1884, 1885),
            F.m15("2026-11-11T16:15:00Z", 1885, 1886, 1879, 1880),  # close 1880 < setup low 1881 -> trigger
            F.m15("2026-11-11T16:30:00Z", 1880, 1882, 1878, 1879),  # B entry
        ]
        res = S.evaluate_study(S.HtfPullbackSpec(), F.bundle(D, H4, M15))
        self.assertEqual(res.opportunities, 1)
        self.assertEqual(res.variant_a["trades_taken"], 1)


class CostAndMetricTests(SimpleTestCase):
    def test_cost_sensitivity_monotone_for_winner(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        cs = res.cost_sensitivity
        # A winning long: wider spread never improves expectancy.
        self.assertGreaterEqual(cs["0.5x"]["a_per_opportunity_R"], cs["1.0x"]["a_per_opportunity_R"])
        self.assertGreaterEqual(cs["1.0x"]["a_per_opportunity_R"], cs["2.0x"]["a_per_opportunity_R"])

    def test_spread_labelled_simulated(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        self.assertTrue(res.spread_is_simulated)
        self.assertEqual(res.fill_source, "simulated_from_candles")
        self.assertIn("SIMULATED", " ".join(res.tested_assumptions).upper())

    def test_metrics_present(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        for key in ("net_expectancy_per_opportunity_R", "net_expectancy_per_trade_R",
                    "max_drawdown_R", "uncertainty_stderr_R", "win_rate"):
            self.assertIn(key, res.variant_a)
            self.assertIn(key, res.variant_b)

    def test_coverage_report_fields(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        cov = res.coverage_report
        for key in ("opportunities_observed", "min_opportunities_required",
                    "estimated_months_for_credible_test", "note"):
            self.assertIn(key, cov)

    def test_uncertainty_uses_sample_stderr(self):
        # Standard error of the mean with Bessel's correction: sd([+1.5,-1.0])/sqrt(2) = 1.25.
        outcomes = [
            S.TradeOutcome(S.TAKEN, 1.5, "target", "t1"),
            S.TradeOutcome(S.TAKEN, -1.0, "stop", "t2"),
        ]
        m = S._variant_metrics(outcomes, opportunities=2)
        self.assertEqual(m["trades_taken"], 2)
        self.assertEqual(m["uncertainty_stderr_R"], 1.25)

    def test_single_trade_stderr_is_zero(self):
        m = S._variant_metrics([S.TradeOutcome(S.TAKEN, 1.5, "target", "t1")], opportunities=1)
        self.assertEqual(m["uncertainty_stderr_R"], 0.0)


class VerdictTests(SimpleTestCase):
    def test_insufficient_evidence_is_default_on_fixtures(self):
        res = S.evaluate_study(S.HtfPullbackSpec(), F.uptrend_pullback_with_trigger())
        self.assertEqual(res.verdict, S.VERDICT_INSUFFICIENT)

    def test_verdict_rule_branches(self):
        spec = S.HtfPullbackSpec(min_opportunities=10, min_trades=5, min_sessions=3, edge_margin_R=0.10)
        a = {"trades_taken": 6, "net_expectancy_per_opportunity_R": 0.10}
        b_edge = {"trades_taken": 6, "net_expectancy_per_opportunity_R": 0.30}
        b_noedge = {"trades_taken": 6, "net_expectancy_per_opportunity_R": 0.12}
        # insufficient: too few opportunities / trades / sessions
        self.assertEqual(S._verdict(spec, 9, 5, a, b_edge, 0.20), S.VERDICT_INSUFFICIENT)
        self.assertEqual(S._verdict(spec, 12, 2, a, b_edge, 0.20), S.VERDICT_INSUFFICIENT)
        # evidence_of_edge: edge >= margin AND B expectancy > 0
        self.assertEqual(S._verdict(spec, 12, 5, a, b_edge, 0.20), S.VERDICT_EVIDENCE_OF_EDGE)
        # no_edge: edge below margin
        self.assertEqual(S._verdict(spec, 12, 5, a, b_noedge, 0.02), S.VERDICT_NO_EDGE)

    def test_evidence_requires_positive_b_expectancy(self):
        spec = S.HtfPullbackSpec(min_opportunities=1, min_trades=1, min_sessions=1, edge_margin_R=0.10)
        a = {"trades_taken": 1, "net_expectancy_per_opportunity_R": -0.50}
        b = {"trades_taken": 1, "net_expectancy_per_opportunity_R": -0.20}  # beats A but still < 0
        self.assertEqual(S._verdict(spec, 1, 1, a, b, 0.30), S.VERDICT_NO_EDGE)


class SealedWindowTests(SimpleTestCase):
    def test_spec_build_refuses_sealed_window(self):
        with self.assertRaises(S.SealedWindowError):
            S.HtfPullbackSpec(date_from="2026-11-28", date_to="2026-12-02").validate()

    def test_evaluate_refuses_sealed_window(self):
        with self.assertRaises(S.SealedWindowError):
            S.evaluate_study(
                S.HtfPullbackSpec(date_from="2026-12-01", date_to="2026-12-10"),
                F.uptrend_pullback_with_trigger(),
            )


class DeterminismTests(SimpleTestCase):
    def test_result_digest_stable(self):
        b = F.uptrend_pullback_with_trigger()
        a = S.evaluate_study(S.HtfPullbackSpec(), b)
        c = S.evaluate_study(S.HtfPullbackSpec(), b)
        self.assertEqual(a.result_digest, c.result_digest)
        self.assertEqual(a.spec_digest, c.spec_digest)
        self.assertEqual(a.input_digest, c.input_digest)

    def test_digest_changes_with_spread(self):
        b = F.uptrend_pullback_with_trigger()
        a = S.evaluate_study(S.HtfPullbackSpec(spread_price=0.30), b)
        c = S.evaluate_study(S.HtfPullbackSpec(spread_price=0.60), b)
        self.assertNotEqual(a.result_digest, c.result_digest)


class BundleValidationTests(SimpleTestCase):
    def test_inconsistent_ohlc_rejected(self):
        b = F.uptrend_pullback_with_trigger()
        b["H4"][0]["high"] = 1.0  # high below low
        with self.assertRaises(S.BundleError):
            S.evaluate_study(S.HtfPullbackSpec(), b)

    def test_unordered_candles_rejected(self):
        b = F.uptrend_pullback_with_trigger()
        b["H4"] = list(reversed(b["H4"]))
        with self.assertRaises(S.BundleError):
            S.evaluate_study(S.HtfPullbackSpec(), b)


# ---------------------------------------------------------------------------
# Durable tier (DB) — submit / replay / reopen / reproduce.
# ---------------------------------------------------------------------------
class DurableStudyTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="htf_owner", email="htf@x.invalid", password="x")
        self.other = User.objects.create_user(username="htf_other", email="other@x.invalid", password="x")
        self.bundle = F.uptrend_pullback_with_trigger()
        self.spec = S.HtfPullbackSpec()

    def test_submit_requires_auth(self):
        with self.assertRaises(PermissionDenied):
            api.submit_study(None, spec=self.spec, bundle=self.bundle, idempotency_key="k1")

    def test_submit_persists_and_is_immutable(self):
        study = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k1")
        self.assertEqual(study.owner_id, self.user.id)
        self.assertEqual(study.verdict, S.VERDICT_INSUFFICIENT)
        self.assertTrue(study.result_digest)
        with self.assertRaises(ValueError):
            study.save()
        with self.assertRaises(ValueError):
            study.delete()

    def test_submit_replay_reopen_reproduce_same_result(self):
        # submit
        study = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k1")
        digest = study.result_digest
        # replay (retry-safe): same key + input returns the SAME row
        again = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k1")
        self.assertEqual(again.pk, study.pk)
        # reopen
        reopened = api.get_study(self.user, study.pk)
        self.assertEqual(reopened.result_digest, digest)
        # reproduce (recompute from the retained input_ref)
        reproduced = api.reproduce(reopened)
        self.assertEqual(reproduced.result_digest, digest)

    def test_conflict_on_different_input(self):
        api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k1")
        other_bundle = F.uptrend_pullback_with_trigger()
        other_bundle["H4"][2]["high"] = 1999.0  # materially different -> different input_digest
        with self.assertRaises(api.StudyConflict):
            api.submit_study(self.user, spec=self.spec, bundle=other_bundle, idempotency_key="k1")

    def test_cross_user_reopen_denied(self):
        study = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k1")
        with self.assertRaises(HtfPullbackStudy.DoesNotExist):
            api.get_study(self.other, study.pk)  # owner-scoped: non-owner cannot reopen

    def test_sealed_window_not_swallowed_by_api(self):
        bad = S.HtfPullbackSpec(date_from="2026-12-01", date_to="2026-12-10")
        with self.assertRaises(S.SealedWindowError):
            api.submit_study(self.user, spec=bad, bundle=self.bundle, idempotency_key="k2")

    def test_bundle_size_bound(self):
        huge = {"symbol": "XAUUSD", "D": [], "H4": [], "M15": [{} for _ in range(api.MAX_CANDLES + 1)]}
        with self.assertRaises(api.StudyValidationError):
            api.submit_study(self.user, spec=self.spec, bundle=huge, idempotency_key="k3")

    def test_spec_as_canonical_dict_accepted(self):
        study = api.submit_study(
            self.user, spec=self.spec.canonical(), bundle=self.bundle, idempotency_key="k4"
        )
        self.assertEqual(study.spec_digest, self.spec.digest())

    def test_reproduce_matches_with_explicit_matching_calendar(self):
        # Submitting with an explicit calendar that matches spec.calendar_id must stay
        # reproducible: reopen + reproduce yield the SAME result_digest.
        cal = S.load_gold_calendar()
        study = api.submit_study(
            self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k5", calendar=cal
        )
        self.assertEqual(study.calendar_id, cal["calendar_id"])
        reproduced = api.reproduce(api.get_study(self.user, study.pk))
        self.assertEqual(reproduced.result_digest, study.result_digest)

    def test_calendar_mismatch_rejected_by_api(self):
        cal = dict(S.load_gold_calendar())
        cal["calendar_id"] = "some_other_calendar"
        with self.assertRaises(api.StudyValidationError):
            api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="k6", calendar=cal)

    def test_type_malformed_spec_dict_raises_validation_error(self):
        bad_spec = {"symbol": "XAUUSD", "calendar_id": "is6_xauusd_std_v1",
                    "date_from": "2026-11-02", "date_to": "2026-11-28", "stop_mult": "x"}
        with self.assertRaises(api.StudyValidationError):
            api.submit_study(self.user, spec=bad_spec, bundle=self.bundle, idempotency_key="k7")
