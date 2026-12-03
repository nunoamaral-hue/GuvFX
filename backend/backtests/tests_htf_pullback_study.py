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

    def test_v1_study_still_reproduces_its_original_digest_after_v2_upgrade(self):
        # Simulate the upgrade: a study SAVED under v1 (no in-window gate), then the build moves to
        # v2 (the current revision). Reproduce must replay at the STORED v1 revision and recover the
        # ORIGINAL v1 digest -- never the current-revision recompute (which is a different digest).
        self.assertEqual(S.EVALUATOR_REVISION, S.EVALUATOR_REVISION_V2)  # "switched to v2" is current
        v1 = api.submit_study(
            self.user, spec=self.spec, bundle=self.bundle,
            idempotency_key="v1", revision=S.EVALUATOR_REVISION_V1,
        )
        self.assertEqual(v1.evaluator_revision, S.EVALUATOR_REVISION_V1)
        reproduced = api.reproduce(api.get_study(self.user, v1.pk))
        self.assertEqual(reproduced.evaluator_revision, S.EVALUATOR_REVISION_V1)
        self.assertEqual(reproduced.result_digest, v1.result_digest)      # original digest preserved
        self.assertEqual(reproduced.spec_digest, v1.spec_digest)

    def test_v1_and_v2_digests_differ_yet_each_reproduces_independently(self):
        # The SAME inputs under v1 vs v2 yield DIFFERENT digests (the revision is hashed into the
        # result), so a naive reproduce-at-current would break a saved v1 study. Each revision
        # reproduces independently to its own stored digest.
        v1 = api.submit_study(self.user, spec=self.spec, bundle=self.bundle,
                              idempotency_key="rv1", revision=S.EVALUATOR_REVISION_V1)
        v2 = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="rv2")
        self.assertEqual(v2.evaluator_revision, S.EVALUATOR_REVISION_V2)
        self.assertNotEqual(v1.result_digest, v2.result_digest)
        self.assertNotEqual(v1.spec_digest, v2.spec_digest)
        self.assertEqual(api.reproduce(api.get_study(self.user, v1.pk)).result_digest, v1.result_digest)
        self.assertEqual(api.reproduce(api.get_study(self.user, v2.pk)).result_digest, v2.result_digest)

    def test_reproduce_refuses_an_unsupported_stored_revision(self):
        # A record whose stored revision this build cannot replay (e.g. written by a newer build)
        # fails closed with an explicit error rather than silently recomputing at current.
        study = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="u1")
        # .update() rewrites the row WITHOUT the model's immutable save() override.
        HtfPullbackStudy.objects.filter(pk=study.pk).update(evaluator_revision="htf-pullback-study-v99")
        with self.assertRaises(S.UnsupportedEvaluatorRevision):
            api.reproduce(api.get_study(self.user, study.pk))

    def test_reproduce_refuses_a_blank_stored_revision(self):
        # A record whose stored revision is blank is NOT replayable: reproduce must fail closed with
        # the explicit unsupported outcome, never coalesce a blank to the current revision and
        # silently recompute. (submit_study always stamps a supported revision, so this state is only
        # reachable by a raw out-of-band write -- simulated here with .update().)
        study = api.submit_study(self.user, spec=self.spec, bundle=self.bundle, idempotency_key="blank1")
        HtfPullbackStudy.objects.filter(pk=study.pk).update(evaluator_revision="")
        with self.assertRaises(S.UnsupportedEvaluatorRevision):
            api.reproduce(api.get_study(self.user, study.pk))


# ---------------------------------------------------------------------------
# In-window gate (ADR-0147 + Part 29, EVALUATOR_REVISION v2).
#
# The evaluator admits a setup iff its 4H bar CONFIRMS (closes) inside the half-open
# UTC interval [date_from 00:00Z, date_to 00:00Z) -- the cutoff is pinned at the
# instant the setup becomes knowable, so a bar that OPENS in-window but CLOSES at or
# after date_to is NOT a study opportunity. Pre-window warm-up candles still inform
# the trend / pullback of in-window setups (via point-in-time _visible) and the
# post-window exit tail is used only for exits; neither creates an opportunity.
# These tests pin, directly per the packet:
#   * the gate itself (same bundle, only the window boundary differs);
#   * both boundaries -- lower inclusive (date_from), upper exclusive (date_to);
#   * a setup that opens in-window but confirms at/after the cutoff is excluded
#     (confirmation-time eligibility -- the Part 29 refinement);
#   * warm-up candles inform an in-window setup without being opportunities;
#   * the exit tail after the cutoff is used for exits but is never an opportunity;
#   * a window-end setup with a truncated H4 exit tail is carried UNRESOLVED
#     through to the report (excluded from expectancy, surfaced in limitations);
#   * the v2 revision is stamped and reproduction stays byte-stable.
# The sealed-forward refusal and the M15-trigger / H4-exit mechanics are pinned
# by SealedWindowTests and SetupDetection/EdgeMechanism/TradeSimulation above and
# are not weakened here. Unless a test supplies its own calendar, all fixture times
# are in-session under the gold calendar (probed from the calendar bytes: Athens +2h
# through November; the 20:00Z 4H bar is the daily break).
# ---------------------------------------------------------------------------
def _gold_cal():
    return S.load_gold_calendar(S.GOLD_CALENDAR_ID)


def _always_open_cal():
    """A minimal, structurally-valid 24/7 calendar (UTC, no break/holiday). Used to ISOLATE the
    in-window (confirmation-instant) gate from the session filter, so a setup opening at 20:00Z --
    the gold daily break -- is in session and only the gate can exclude it."""
    return {
        "schema_version": "1.0", "calendar_id": "test_always_open", "source_id": "test",
        "iana_timezone": "UTC", "timeframe_seconds": 60,
        "utc_offset_rules": [{"effective_from_utc": "2000-01-01T00:00:00Z", "offset_seconds": 0, "label": "UTC"}],
        "weekly_sessions_local": {str(d): [["00:00", "24:00"]] for d in range(1, 8)},
        "holidays": [], "exceptional_sessions_local": {},
    }


def _gate_detect(bundle, spec, cal=None):
    """detect_opportunities over a parsed bundle + a calendar (pinned gold by default)."""
    daily = S._parse_candles(bundle["D"], "D")
    h4 = S._parse_candles(bundle["H4"], "H4")
    return S.detect_opportunities(h4, daily, cal if cal is not None else _gold_cal(), spec)


def _setup_open_times(opps):
    return {o.setup_bar.open_time for o in opps}


def _warmup_daily():
    """Warm-up daily UP-trend shared by the gate fixtures (Fri/Mon/Tue; each
    closes before the 4H decisions that read it). Closes ascend -> UP at every
    decision; the last daily open is the retracement-guard reference."""
    return [
        F.d1("2026-11-06", 1898, 1906, 1894, 1900),  # Fri (closes 11-07T00:00Z)
        F.d1("2026-11-09", 1902, 1912, 1899, 1910),  # Mon (closes 11-10T00:00Z): 1910 > 1900 -> UP
        F.d1("2026-11-10", 1908, 1922, 1905, 1920),  # Tue (closes 11-11T00:00Z): 1920 > 1910 -> UP
    ]


def _prewindow_and_inwindow_bundle():
    """A valid UP setup whose 4H bar OPENS pre-window (Tue 2026-11-10T12:00Z) and
    a second valid setup IN-window (Wed 2026-11-11T08:00Z) whose 2-bar pullback run
    REUSES the pre-window bar. Only the window boundary tells the two apart."""
    H4 = [
        F.h4("2026-11-10T08:00:00Z", 1922, 1924, 1915, 1916),  # pre-window pullback #1 (down)
        F.h4("2026-11-10T12:00:00Z", 1917, 1919, 1910, 1912),  # pre-window WOULD-BE setup (down; close 1912 > open-ref 1902)
        F.h4("2026-11-11T08:00:00Z", 1918, 1922, 1913, 1914),  # in-window setup; run = [11-10T12:00Z, this] both down
        F.h4("2026-11-11T12:00:00Z", 1914, 1930, 1913, 1929),  # up bar (not a setup) + variant-A exit
        F.h4("2026-11-11T16:00:00Z", 1929, 1938, 1927, 1936),  # up bar + further exit
    ]
    return F.bundle(_warmup_daily(), H4, [])


class InWindowGateTests(SimpleTestCase):
    def test_prewindow_setup_excluded_only_by_window_boundary(self):
        b = _prewindow_and_inwindow_bundle()
        # NARROW window = Wed 11-11 only: the pre-window Tue setup is gated out;
        # the in-window Wed setup remains.
        narrow = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        self.assertEqual(_setup_open_times(_gate_detect(b, narrow)), {"2026-11-11T08:00:00Z"})
        # WIDE window = Tue+Wed: SAME bundle, only the lower bound moved, so the
        # pre-window setup is now admitted. Proves the exclusion is the gate -- not
        # setup invalidity and not missing history.
        wide = S.HtfPullbackSpec(date_from="2026-11-10", date_to="2026-11-12")
        self.assertEqual(
            _setup_open_times(_gate_detect(b, wide)),
            {"2026-11-10T12:00:00Z", "2026-11-11T08:00:00Z"},
        )

    def test_prewindow_candles_inform_inwindow_setup_without_being_opportunities(self):
        b = _prewindow_and_inwindow_bundle()
        narrow = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        # Warm-up present: the Wed setup forms (its pullback run includes the Tue
        # 11-10T12:00Z bar) -> exactly one in-window opportunity.
        self.assertEqual(len(_gate_detect(b, narrow)), 1)
        # Drop ONLY the pre-window 4H warm-up (keep the warm-up daily): the Wed
        # setup can no longer assemble a 2-bar pullback run -> zero opportunities.
        # So the pre-window 4H bars INFORMED the in-window setup yet were never
        # opportunities themselves.
        stripped = F.bundle(
            b["D"], [c for c in b["H4"] if not c["open_time"].startswith("2026-11-10")], []
        )
        self.assertEqual(len(_gate_detect(stripped, narrow)), 0)

    def test_window_lower_bound_is_inclusive(self):
        # A valid setup that CONFIRMS inside the window from date_from is admitted: its 4H bar opens
        # at date_from 00:00Z and closes 04:00Z, inside [date_from, date_to).
        H4 = [
            F.h4("2026-11-10T16:00:00Z", 1922, 1924, 1915, 1916),  # pullback #1 (down)
            F.h4("2026-11-11T00:00:00Z", 1917, 1919, 1911, 1913),  # setup opens AT date_from 00:00Z (down)
            F.h4("2026-11-11T04:00:00Z", 1913, 1930, 1912, 1929),  # up exit bar (not a setup)
        ]
        b = F.bundle(_warmup_daily(), H4, [])
        incl = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        self.assertEqual(_setup_open_times(_gate_detect(b, incl)), {"2026-11-11T00:00:00Z"})
        # Move the lower bound forward one day: the same bar now confirms before the window and
        # drops out -> date_from 00:00Z is the inclusive lower bound on the confirmation instant.
        after = S.HtfPullbackSpec(date_from="2026-11-12", date_to="2026-11-13")
        self.assertEqual(_gate_detect(b, after), [])

    def test_window_upper_bound_is_exclusive(self):
        # A valid setup whose 4H bar opens AT date_to 00:00Z (and so confirms after it) is refused:
        # date_to is the exclusive cutoff on the confirmation instant.
        D = [
            F.d1("2026-11-09", 1902, 1912, 1899, 1910),
            F.d1("2026-11-10", 1908, 1922, 1905, 1920),  # closes 11-11T00:00Z
            F.d1("2026-11-11", 1912, 1930, 1909, 1928),  # closes 11-12T00:00Z: 1928 > 1920 -> UP
        ]
        H4 = [
            F.h4("2026-11-11T16:00:00Z", 1922, 1924, 1915, 1916),  # pullback #1 (down)
            F.h4("2026-11-12T00:00:00Z", 1917, 1919, 1911, 1913),  # setup opens AT date_to 00:00Z (down)
        ]
        b = F.bundle(D, H4, [])
        excl = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        self.assertEqual(_gate_detect(b, excl), [])  # opens at date_to, confirms after -> excluded
        # Extend date_to past it: the same bar now confirms inside the window and is admitted ->
        # date_to 00:00Z is the exclusive upper bound.
        past = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-13")
        self.assertEqual(_setup_open_times(_gate_detect(b, past)), {"2026-11-12T00:00:00Z"})

    def test_window_end_setup_unresolved_carried_to_report(self):
        # A setup near the window end whose H4 exit tail is truncated (fewer than
        # max_hold_bars 4H candles after entry) is carried as UNRESOLVED: excluded
        # from expectancy (never scored win/loss) and surfaced in data_limitations.
        H4 = [
            F.h4("2026-11-10T16:00:00Z", 1922, 1924, 1915, 1916),  # pullback #1 (down)
            F.h4("2026-11-11T00:00:00Z", 1917, 1919, 1911, 1913),  # in-window setup (down)
            F.h4("2026-11-11T04:00:00Z", 1913, 1916, 1912, 1915),  # the ONLY exit candle (<6) -> UNRESOLVED
        ]
        b = F.bundle(_warmup_daily(), H4, [])
        spec = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        res = S.evaluate_study(spec, b)
        self.assertEqual(res.opportunities, 1)
        self.assertEqual(res.variant_a["unresolved"], 1)
        self.assertEqual(res.variant_a["trades_taken"], 0)  # unresolved -> not scored
        self.assertTrue(
            any("ran out of exit candles" in str(x) for x in res.data_limitations),
            res.data_limitations,
        )

    def test_setup_opening_in_window_but_confirming_after_cutoff_is_excluded(self):
        # Part 29: the cutoff is pinned at the CONFIRMATION (close) instant. A valid setup whose 4H
        # bar OPENS inside the window (20:00Z) but CLOSES at date_to 00:00Z becomes knowable only AT
        # the cutoff -> excluded. (A 24/7 calendar isolates the gate: 20:00Z is the gold daily break,
        # so under gold this bar is out-of-session and the gate's effect could not be observed.)
        cal = _always_open_cal()
        D = [F.d1("2026-11-10", 1905, 1925, 1902, 1918), F.d1("2026-11-11", 1912, 1940, 1908, 1935)]
        H4 = [
            F.h4("2026-11-11T16:00:00Z", 1922, 1924, 1915, 1916),  # down pullback #1
            F.h4("2026-11-11T20:00:00Z", 1917, 1919, 1910, 1913),  # setup: opens in-window, CLOSES 11-12T00:00Z
        ]
        b = F.bundle(D, H4, [])
        narrow = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        # Opens inside [11-11, 11-12) but confirms AT the cutoff -> no opportunity.
        self.assertEqual(_gate_detect(b, narrow, cal), [])
        # Extend date_to so the SAME bar confirms (closes 11-12T00:00Z) strictly inside the window ->
        # admitted. The only thing that changed is where the cutoff falls relative to the CLOSE, so
        # eligibility is decided by the confirmation instant, not the open.
        past = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-13")
        self.assertEqual(_setup_open_times(_gate_detect(b, past, cal)), {"2026-11-11T20:00:00Z"})

    def test_exit_tail_after_cutoff_is_used_for_exit_but_never_an_opportunity(self):
        # An eligible in-window setup may EXIT on the post-cutoff tail, yet no tail bar is itself an
        # opportunity. Setup confirms Wed 11-11 (in window); variant A resolves to target only on the
        # Thu 11-12 tail bar (>= date_to). Gold calendar.
        D = [
            F.d1("2026-11-09", 1900, 1910, 1895, 1905),
            F.d1("2026-11-10", 1905, 1925, 1902, 1920),           # close 1920 > 1905 -> UP; open 1905
            F.d1("2026-11-11", 1918, 1940, 1908, 1935, complete=False),
        ]
        H4 = [
            F.h4("2026-11-11T08:00:00Z", 1922, 1924, 1915, 1916),  # down pullback #1
            F.h4("2026-11-11T12:00:00Z", 1917, 1919, 1910, 1912),  # down setup (R=9); confirms 16:00Z, in window
            F.h4("2026-11-11T16:00:00Z", 1913, 1920, 1910, 1918),  # A entry; no target(1926.5)/stop(1904)
            F.h4("2026-11-11T20:00:00Z", 1918, 1924, 1915, 1922),  # exit candle; no hit
            F.h4("2026-11-12T00:00:00Z", 1922, 1928, 1920, 1927),  # TAIL (>= date_to): A target 1926.5 hit
        ]
        b = F.bundle(D, H4, [])
        spec = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        res = S.evaluate_study(spec, b)
        self.assertEqual(res.opportunities, 1)                 # the tail bar is NOT an opportunity
        self.assertEqual(res.variant_a["trades_taken"], 1)     # resolved...
        self.assertEqual(res.variant_a["unresolved"], 0)       # ...using the post-cutoff tail
        self.assertEqual(res.variant_a["exit_reasons"]["target"], 1)
        # Control: drop the tail -> the SAME in-window setup can no longer resolve (UNRESOLVED),
        # proving the trade genuinely used the tail for its exit (and the tail added no opportunity).
        stripped = F.bundle(D, [c for c in H4 if not c["open_time"].startswith("2026-11-12")], [])
        res2 = S.evaluate_study(spec, stripped)
        self.assertEqual(res2.opportunities, 1)
        self.assertEqual(res2.variant_a["trades_taken"], 0)
        self.assertEqual(res2.variant_a["unresolved"], 1)

    def test_evaluator_revision_v2_stamped_and_reproducible(self):
        b = _prewindow_and_inwindow_bundle()
        spec = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        r1 = S.evaluate_study(spec, b)
        r2 = S.evaluate_study(spec, b)
        self.assertEqual(r1.evaluator_revision, "htf-pullback-study-v2")
        self.assertEqual(r1.evaluator_revision, S.EVALUATOR_REVISION)
        # The revision is hashed into the result core, so a stable revision keeps
        # reproduction byte-identical across runs.
        self.assertEqual(r1.result_digest, r2.result_digest)
        # The admissible interval is stated, with the spec's own bounds, in the
        # recorded assumptions -> the window gate is auditable from the result.
        self.assertTrue(
            any("[2026-11-11 00:00Z, 2026-11-12 00:00Z)" in str(x) for x in r1.tested_assumptions),
            r1.tested_assumptions,
        )

    def test_v1_revision_is_ungated_admitting_a_setup_that_v2_excludes(self):
        # Makes _REVISION_WINDOW_GATE[V1]=False LOAD-BEARING (not just the hashed revision string):
        # the SAME out-of-window setup the gated v2 evaluator EXCLUDES is ADMITTED by the un-gated v1
        # evaluator (ADR-0144 had no in-window gate). Detection is driven at each revision explicitly;
        # a regression that turned the v1 gate ON would flip the v1 count and fail here. The setup bar
        # opens AT date_to 00:00Z (so confirms at/after the cutoff) yet is a valid, in-session setup --
        # proven admissible once it is in window by test_window_upper_bound_is_exclusive's wide variant.
        D = [
            F.d1("2026-11-09", 1902, 1912, 1899, 1910),
            F.d1("2026-11-10", 1908, 1922, 1905, 1920),  # closes 11-11T00:00Z
            F.d1("2026-11-11", 1912, 1930, 1909, 1928),  # closes 11-12T00:00Z: 1928 > 1920 -> UP
        ]
        H4 = [
            F.h4("2026-11-11T16:00:00Z", 1922, 1924, 1915, 1916),  # pullback #1 (down)
            F.h4("2026-11-12T00:00:00Z", 1917, 1919, 1911, 1913),  # setup opens AT date_to 00:00Z (down)
        ]
        b = F.bundle(D, H4, [])
        spec = S.HtfPullbackSpec(date_from="2026-11-11", date_to="2026-11-12")
        daily = S._parse_candles(b["D"], "D")
        h4 = S._parse_candles(b["H4"], "H4")
        cal = _gold_cal()
        # v2 (gated): the setup confirms at/after date_to -> excluded.
        self.assertEqual(
            S.detect_opportunities(h4, daily, cal, spec, revision=S.EVALUATOR_REVISION_V2), []
        )
        # v1 (un-gated): the SAME setup is admitted -> the gate-OFF mapping is load-bearing.
        v1 = S.detect_opportunities(h4, daily, cal, spec, revision=S.EVALUATOR_REVISION_V1)
        self.assertEqual(_setup_open_times(v1), {"2026-11-12T00:00:00Z"})
