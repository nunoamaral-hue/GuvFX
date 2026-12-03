"""Tests for the named HTF-pullback PILOT spec + scoped-calendar runner path (GuvFX-TIM, Part 36).

Proves, on fixtures only (no real market data, no approval, no retrieval):
  * the pilot spec is the frozen study with ONLY {calendar_id, date_from, date_to} overridden;
  * the candidate pilot calendar is structurally valid and its content-addressed digest is pinned;
  * only in-window setups are opportunities — a setup in the warm-up or exit-tail region creates
    NONE (gate isolation; same bundle, only the window moves -> the gate alone is responsible);
  * evaluating the pilot NEVER changes the frozen study's result_digest (pure function) and a pilot
    run persists a SEPARATE immutable record (cannot change the frozen study);
  * the governed dataset runner + operator CLI run the pilot with a SCOPED approved calendar and a
    SEPARATE spec WITHOUT any evaluator change, and fail closed on an unknown spec / unapproved pin.
"""
from __future__ import annotations

import io
import os
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase

from backtests import htf_pullback_pilots as pilots
from backtests import htf_pullback_study as s
from backtests import htf_pullback_study_api as api
from backtests import htf_pullback_dataset_api as ds
from backtests.htf_pullback_fixtures import uptrend_pullback_with_trigger
from backtests.models import HtfPullbackStudy
from research.market_data import config as cfg
from research.market_data import tim_session_calendar as CAL

# Reuse the admitted-release + pin-store fixture writers from the dataset tests (pure helpers).
from backtests.tests_htf_pullback_dataset import _all_complete, _write_pinstore, _write_release

User = get_user_model()

PILOT_CAL = pilots.PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE


# ---------------------------------------------------------------------------
# Pure invariants (no DB).
# ---------------------------------------------------------------------------
class PilotSpecInvariantTests(SimpleTestCase):
    def test_pilot_is_frozen_plus_window_and_calendar_only(self):
        import dataclasses as dc

        frozen = s.HtfPullbackSpec()
        pilot = pilots.PILOT_XAUUSD_2026_11_SPEC
        differing = {
            f.name for f in dc.fields(frozen)
            if getattr(frozen, f.name) != getattr(pilot, f.name)
        }
        self.assertEqual(differing, {"calendar_id", "date_from", "date_to"})
        self.assertEqual(pilot.date_from, "2026-11-04")
        self.assertEqual(pilot.date_to, "2026-11-24")
        self.assertEqual(pilot.calendar_id, pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        # The pilot window excludes the sealed EURUSD forward window (validate() passes).
        pilot.validate()

    def test_resolve_spec_whitelist_and_fail_closed(self):
        self.assertIsNone(pilots.resolve_spec(None))
        self.assertIsNone(pilots.resolve_spec(""))
        self.assertIsNone(pilots.resolve_spec("frozen"))
        self.assertIs(
            pilots.resolve_spec(pilots.PILOT_XAUUSD_2026_11_NAME),
            pilots.PILOT_XAUUSD_2026_11_SPEC,
        )
        with self.assertRaises(pilots.UnknownPilotSpec):
            pilots.resolve_spec("xauusd-pilot-2026-11-04-24-EVIL")
        # Fail-closed resolver never constructs an arbitrary spec from a date-like string.
        with self.assertRaises(pilots.UnknownPilotSpec):
            pilots.resolve_spec("2026-11-04")
        self.assertIn("frozen", pilots.spec_names())
        self.assertIn(pilots.PILOT_XAUUSD_2026_11_NAME, pilots.spec_names())

    def test_pilot_calendar_candidate_is_valid_and_digest_pinned(self):
        CAL.validate_calendar(PILOT_CAL)  # structural, fail-closed
        self.assertEqual(
            CAL.calendar_digest(PILOT_CAL),
            pilots.PILOT_XAUUSD_2026_11_CALENDAR_DIGEST,
        )
        # Only the +2 rule is in force across the whole pilot window (Nov 2 warm-up .. Nov 25 tail);
        # the +3 October rule is present-but-inert. Positive + negative controls (RULE 11).
        rules = PILOT_CAL["utc_offset_rules"]
        self.assertEqual(CAL._offset_at(rules, CAL._epoch_min("2026-11-01T22:00:00Z")), 7200)
        self.assertEqual(CAL._offset_at(rules, CAL._epoch_min("2026-11-24T22:00:00Z")), 7200)
        self.assertEqual(CAL._offset_at(rules, CAL._epoch_min("2026-10-29T12:00:00Z")), 10800)


class PilotGateIsolationTests(SimpleTestCase):
    """Only in-window setups become opportunities; warm-up / exit-tail candles never do.

    The bundle is fixed (one setup whose 4H bar closes 2026-11-11T16:00Z); ONLY the spec window
    moves. The in-window gate (ADR-0147/0148) is therefore the sole cause of the difference.
    """

    def setUp(self):
        self.bundle = uptrend_pullback_with_trigger()

    def _opps(self, date_from, date_to):
        spec = s.HtfPullbackSpec(
            calendar_id=pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID,
            date_from=date_from, date_to=date_to,
        )
        return s.evaluate_study(spec, self.bundle, PILOT_CAL)

    def test_in_window_setup_is_an_opportunity(self):
        r = self._opps("2026-11-04", "2026-11-24")
        self.assertEqual(r.opportunities, 1)
        self.assertEqual(r.calendar_id, pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        self.assertEqual(r.calendar_digest, pilots.PILOT_XAUUSD_2026_11_CALENDAR_DIGEST)

    def test_warmup_region_setup_creates_no_opportunity(self):
        # Window starts AFTER the setup -> the setup bar is a warm-up candle -> 0 opportunities.
        self.assertEqual(self._opps("2026-11-12", "2026-11-24").opportunities, 0)

    def test_exit_tail_region_setup_creates_no_opportunity(self):
        # Window ends AT/BEFORE the setup confirmation -> the setup bar is an exit-tail candle.
        self.assertEqual(self._opps("2026-11-04", "2026-11-11").opportunities, 0)


class PilotDoesNotChangeFrozenStudyTests(SimpleTestCase):
    def test_frozen_result_digest_stable_across_a_pilot_evaluation(self):
        bundle = uptrend_pullback_with_trigger()
        gold = s.load_gold_calendar(s.GOLD_CALENDAR_ID)
        frozen = s.HtfPullbackSpec()
        before = s.evaluate_study(frozen, bundle, gold).result_digest
        pilot = s.evaluate_study(pilots.PILOT_XAUUSD_2026_11_SPEC, bundle, PILOT_CAL)
        after = s.evaluate_study(frozen, bundle, gold).result_digest
        self.assertEqual(before, after)               # evaluator is pure: pilot run has no effect
        self.assertNotEqual(pilot.result_digest, before)  # a genuinely distinct study


# ---------------------------------------------------------------------------
# Governed runner + CLI (DB).
# ---------------------------------------------------------------------------
class PilotRunnerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="pilot-owner", email="pilot-owner@localhost.test", password="x"
        )

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-pilot-root-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        # Scoped pin store approving ONLY the pilot calendar (the frozen gold id is absent).
        self.pinstore = self.root / "pilot.pinstore.json"
        _write_pinstore(self.pinstore, PILOT_CAL)
        # Synthetic admitted XAUUSD releases over the pilot window (the Nov-11 uptrend fixture).
        b = uptrend_pullback_with_trigger()
        self.bundle = {
            "symbol": b["symbol"],
            "D": _all_complete(b["D"]),
            "H4": _all_complete(b["H4"]),
            "M15": _all_complete(b["M15"]),
        }
        self.ref = {
            "D": _write_release(self.root, "xau-d1", symbol="XAUUSD", timeframe="D1", candles=self.bundle["D"]),
            "H4": _write_release(self.root, "xau-h4", symbol="XAUUSD", timeframe="H4", candles=self.bundle["H4"]),
            "M15": _write_release(self.root, "xau-m15", symbol="XAUUSD", timeframe="M15", candles=self.bundle["M15"]),
        }

    def _env(self):
        return {cfg.ENV_DATA_ROOT: str(self.root)}

    def test_pilot_runs_end_to_end_with_scoped_calendar_and_separate_spec(self):
        study, prov = ds.submit_study_from_dataset(
            self.user,
            dataset_ref=self.ref,
            calendar_pinstore_path=self.pinstore,
            idempotency_key="pilot-run",
            spec=pilots.PILOT_XAUUSD_2026_11_SPEC,
            environ=self._env(),
        )
        self.assertEqual(study.calendar_id, pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        self.assertEqual(study.calendar_digest, pilots.PILOT_XAUUSD_2026_11_CALENDAR_DIGEST)
        self.assertEqual(study.symbol, "XAUUSD")
        # A 14-day window is far below the verdict gates -> honest insufficient_evidence.
        self.assertEqual(study.verdict, s.VERDICT_INSUFFICIENT)
        self.assertEqual(prov["calendar_id"], pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)

    def test_pilot_record_is_separate_from_a_frozen_submit(self):
        # A frozen submit and a pilot submit by the same owner are DISTINCT immutable records.
        gold = s.load_gold_calendar(s.GOLD_CALENDAR_ID)
        frozen = api.submit_study(
            self.user, spec=s.HtfPullbackSpec(), bundle=self.bundle,
            idempotency_key="frozen", calendar=gold,
        )
        pilot, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=self.ref, calendar_pinstore_path=self.pinstore,
            idempotency_key="pilot", spec=pilots.PILOT_XAUUSD_2026_11_SPEC, environ=self._env(),
        )
        self.assertNotEqual(pilot.pk, frozen.pk)
        self.assertNotEqual(pilot.spec_digest, frozen.spec_digest)
        self.assertNotEqual(pilot.calendar_id, frozen.calendar_id)
        # The frozen record is untouched by the pilot run.
        frozen.refresh_from_db()
        self.assertEqual(frozen.calendar_id, s.GOLD_CALENDAR_ID)

    def test_frozen_spec_against_pilot_pinstore_fails_closed(self):
        # Default (frozen) spec pins the gold id, which is NOT approved in the pilot-only pin store.
        with self.assertRaises(ds.DatasetNotApproved):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=self.ref, calendar_pinstore_path=self.pinstore,
                idempotency_key="frozen-vs-pilot", spec=None, environ=self._env(),
            )

    # ---- operator CLI ----
    def _call(self, *extra):
        prev = os.environ.get(cfg.ENV_DATA_ROOT)
        os.environ[cfg.ENV_DATA_ROOT] = str(self.root)
        out = io.StringIO()
        try:
            call_command(
                "run_htf_pullback_from_dataset",
                "--owner", self.user.email,
                "--dataset-d", "xau-d1", "--dataset-h4", "xau-h4", "--dataset-m15", "xau-m15",
                "--calendar-pinstore", str(self.pinstore),
                *extra, stdout=out,
            )
        finally:
            if prev is None:
                os.environ.pop(cfg.ENV_DATA_ROOT, None)
            else:
                os.environ[cfg.ENV_DATA_ROOT] = prev
        return out.getvalue()

    def test_cli_selects_pilot_spec(self):
        text = self._call("--idempotency-key", "cli-pilot", "--spec", pilots.PILOT_XAUUSD_2026_11_NAME)
        self.assertIn(pilots.PILOT_XAUUSD_2026_11_NAME, text)
        self.assertIn("insufficient_evidence", text)
        study = HtfPullbackStudy.objects.get(owner=self.user, idempotency_key="cli-pilot")
        self.assertEqual(study.calendar_id, pilots.PILOT_XAUUSD_2026_11_CALENDAR_ID)
        # Value-blind operator output: no raw price leaks.
        for c in self.bundle["H4"]:
            self.assertNotIn(str(c["high"]), text)

    def test_cli_unknown_spec_fails_closed(self):
        with self.assertRaises(CommandError):
            self._call("--idempotency-key", "cli-bad", "--spec", "not-a-pilot")

    def test_cli_default_spec_is_frozen_and_fails_closed_on_pilot_pinstore(self):
        # No --spec -> frozen study -> gold id not approved in the pilot pin store -> refused.
        with self.assertRaises(CommandError):
            self._call("--idempotency-key", "cli-frozen")
