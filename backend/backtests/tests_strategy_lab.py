"""
Strategy Lab foundation — acceptance matrix.

Covers the packet's required checks on fixtures only:
  * a completed run end-to-end (spec -> queue -> claim -> evaluate -> verdict);
  * a blocked run (insufficient sample -> INSUFFICIENT_EVIDENCE);
  * the sealed forward window refused by construction;
  * restart recovery (lease-expired RUNNING job reclaimed);
  * cross-user access denial;
  * duplicate-safe submission;
  * repeatable (deterministic) verdicts;
  * per-user quota;
  * cancellation;
  * the bounded worker management command.

The sealed EURUSD forward window is never used by any test here.
"""
import datetime as dt

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from backtests.models import (
    BacktestStatus,
    ResearchObservation,
    StrategyLabJob,
    StrategyLabResult,
)
from backtests import strategy_lab_services as svc
from backtests.strategy_lab import (
    EVALUATOR_REVISION,
    SEALED_FORWARD_START,
    SealedWindowError,
    SpecView,
    WindowTooLargeError,
    evaluate,
)

User = get_user_model()

DATASET = "synthetic:eurusd-m1-acceptance"

# A sufficient historical window well before the sealed forward window.
SUFFICIENT_FROM = dt.date(2026, 9, 1)
SUFFICIENT_TO = dt.date(2026, 10, 1)
# A tiny window that fails the minimum-sample gate.
TINY_FROM = dt.date(2026, 9, 1)
TINY_TO = dt.date(2026, 9, 4)

GATES = {
    "edge_margin_pp": 1.0,
    "require_cost_aware_pnl_positive": True,
    "min_sample": 15000,
    "min_trading_days": 10,
}


def _spec_fields(**overrides):
    base = dict(
        title="Mean reversion EURUSD M1",
        origin="user_idea",
        hypothesis_text="Short-horizon EURUSD M1 reverts after a run of same-sign minutes.",
        symbol="EURUSD",
        timeframe="M1",
        template="mean_reversion",
        parameters={"lookback": 5},
        dataset_ref=DATASET,
        date_from=SUFFICIENT_FROM,
        date_to=SUFFICIENT_TO,
        costs={"cost_per_directional_bar": 8e-5},
        baseline="no_change",
        success_criteria=dict(GATES),
    )
    base.update(overrides)
    return base


class StrategyLabEvaluatorTests(TestCase):
    def test_sealed_window_refused_by_evaluator(self):
        view = SpecView(
            symbol="EURUSD",
            timeframe="M1",
            template="mean_reversion",
            dataset_ref=DATASET,
            date_from=dt.date(2026, 11, 28),
            date_to=dt.date(2026, 12, 2),
        )
        with self.assertRaises(SealedWindowError):
            evaluate(view)

    def test_deterministic_digest_is_stable(self):
        view = SpecView(
            symbol="EURUSD",
            timeframe="M1",
            template="mean_reversion",
            dataset_ref=DATASET,
            date_from=SUFFICIENT_FROM,
            date_to=SUFFICIENT_TO,
            parameters={"lookback": 5},
            costs={"cost_per_directional_bar": 8e-5},
            baseline="no_change",
            success_criteria=dict(GATES),
        )
        a = evaluate(view)
        b = evaluate(view)
        self.assertEqual(a["result_digest"], b["result_digest"])
        self.assertEqual(a["verdict"], b["verdict"])
        self.assertEqual(a["evaluator_revision"], EVALUATOR_REVISION)

    def test_insufficient_sample_verdict(self):
        view = SpecView(
            symbol="EURUSD",
            timeframe="M1",
            template="mean_reversion",
            dataset_ref=DATASET,
            date_from=TINY_FROM,
            date_to=TINY_TO,
            parameters={"lookback": 5},
            success_criteria=dict(GATES),
        )
        out = evaluate(view)
        self.assertEqual(out["verdict"], "insufficient_evidence")


class StrategyLabServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="lab_owner", email="owner@x.invalid", password="x"
        )
        self.worker = "test-worker"

    def _create_and_run(self, **overrides):
        spec = svc.create_specification(self.user, **_spec_fields(**overrides))
        job, created = svc.submit_run(self.user, spec.pk, idempotency_key=f"k-{spec.pk}")
        self.assertTrue(created)
        claimed = svc.claim_next_lab_job(self.worker)
        self.assertIsNotNone(claimed)
        self.assertEqual(claimed.pk, job.pk)
        svc.run_lab_job(claimed)
        job.refresh_from_db()
        return spec, job

    def test_completed_run_end_to_end(self):
        spec, job = self._create_and_run()
        self.assertEqual(job.status, BacktestStatus.COMPLETED)
        result = StrategyLabResult.objects.get(job=job)
        self.assertIn(
            result.verdict,
            {"evidence_of_edge", "no_edge_demonstrated", "insufficient_evidence"},
        )
        # A null synthetic series must not fabricate an edge.
        self.assertNotEqual(result.verdict, "evidence_of_edge")
        self.assertGreater(result.sample_bars, 15000)
        self.assertTrue(result.result_digest)
        self.assertTrue(result.summary_text)
        # The completed run is recorded into the Research Knowledge Base registry.
        self.assertTrue(
            ResearchObservation.objects.filter(
                symbol="EURUSD", template="mean_reversion", source="strategy_lab"
            ).exists()
        )

    def test_blocked_run_insufficient_sample(self):
        spec, job = self._create_and_run(date_from=TINY_FROM, date_to=TINY_TO)
        self.assertEqual(job.status, BacktestStatus.COMPLETED)
        result = StrategyLabResult.objects.get(job=job)
        self.assertEqual(result.verdict, "insufficient_evidence")

    def test_sealed_window_refused_at_creation(self):
        with self.assertRaises(SealedWindowError):
            svc.create_specification(
                self.user,
                **_spec_fields(date_from=dt.date(2026, 11, 28), date_to=dt.date(2026, 12, 2)),
            )
        # The window must not even be touchable: start date inside the window.
        self.assertEqual(SEALED_FORWARD_START, dt.date(2026, 11, 30))

    def test_restart_recovery_reclaims_stale_job(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        job, _ = svc.submit_run(self.user, spec.pk, idempotency_key="recover-1")
        claimed = svc.claim_next_lab_job(self.worker)
        self.assertEqual(claimed.status, BacktestStatus.RUNNING)
        # Simulate a dead worker: force the lease into the past.
        claimed.lease_expires_at = timezone.now() - dt.timedelta(minutes=10)
        claimed.save(update_fields=["lease_expires_at"])

        actions = svc.reclaim_stale_lab_jobs()
        self.assertEqual(len(actions), 1)
        job.refresh_from_db()
        self.assertEqual(job.status, BacktestStatus.QUEUED)
        self.assertTrue(job.recovered)
        self.assertEqual(job.worker_id, "")
        self.assertIsNone(job.lease_expires_at)

    def test_duplicate_safe_submission(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        job1, created1 = svc.submit_run(self.user, spec.pk, idempotency_key="dup-key")
        job2, created2 = svc.submit_run(self.user, spec.pk, idempotency_key="dup-key")
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(job1.pk, job2.pk)
        self.assertEqual(StrategyLabJob.objects.filter(owner=self.user).count(), 1)

    def test_repeatable_verdict_across_specs(self):
        spec_a = svc.create_specification(self.user, **_spec_fields())
        spec_b = svc.create_specification(self.user, **_spec_fields())
        job_a, _ = svc.submit_run(self.user, spec_a.pk, idempotency_key="rep-a")
        job_b, _ = svc.submit_run(self.user, spec_b.pk, idempotency_key="rep-b")
        svc.run_lab_job(svc.claim_next_lab_job(self.worker))
        svc.run_lab_job(svc.claim_next_lab_job(self.worker))
        r_a = StrategyLabResult.objects.get(job=job_a)
        r_b = StrategyLabResult.objects.get(job=job_b)
        self.assertEqual(r_a.result_digest, r_b.result_digest)
        self.assertEqual(r_a.verdict, r_b.verdict)

    def test_quota_enforced(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        for i in range(svc.MAX_ACTIVE_JOBS_PER_USER):
            svc.submit_run(self.user, spec.pk, idempotency_key=f"quota-{i}")
        with self.assertRaises(svc.QuotaExceededError):
            svc.submit_run(self.user, spec.pk, idempotency_key="quota-over")

    def test_cancel_queued_job(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        job, _ = svc.submit_run(self.user, spec.pk, idempotency_key="cancel-1")
        svc.request_cancel(job.pk, self.user)
        job.refresh_from_db()
        self.assertEqual(job.status, BacktestStatus.CANCELLED)
        self.assertTrue(job.cancel_requested)

    def test_revision_creates_new_version(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        revised = svc.revise_specification(
            spec.pk, self.user, {"parameters": {"lookback": 8}}
        )
        self.assertEqual(revised.version, 2)
        self.assertEqual(revised.previous_version_id, spec.pk)
        self.assertEqual(revised.parameters, {"lookback": 8})
        spec.refresh_from_db()
        self.assertEqual(spec.parameters, {"lookback": 5})  # prior version unchanged

    def test_worker_command_processes_queued_job(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        job, _ = svc.submit_run(self.user, spec.pk, idempotency_key="cmd-1")
        call_command("run_strategy_lab_worker", "--once")
        job.refresh_from_db()
        self.assertEqual(job.status, BacktestStatus.COMPLETED)

    def test_window_too_large_refused(self):
        with self.assertRaises(WindowTooLargeError):
            svc.create_specification(
                self.user,
                **_spec_fields(date_from=dt.date(2020, 1, 1), date_to=dt.date(2025, 1, 1)),
            )

    def test_cross_user_idempotency_key_isolated(self):
        # The same key used by two different users must NOT collide.
        other = User.objects.create_user(username="lab_owner2", email="owner2@x.invalid", password="x")
        spec_a = svc.create_specification(self.user, **_spec_fields())
        spec_b = svc.create_specification(other, **_spec_fields())
        job_a, created_a = svc.submit_run(self.user, spec_a.pk, idempotency_key="shared-key")
        job_b, created_b = svc.submit_run(other, spec_b.pk, idempotency_key="shared-key")
        self.assertTrue(created_a)
        self.assertTrue(created_b)
        self.assertNotEqual(job_a.pk, job_b.pk)

    def test_attempt_cap_dead_letters_poison_job(self):
        spec = svc.create_specification(self.user, **_spec_fields())
        job, _ = svc.submit_run(self.user, spec.pk, idempotency_key="poison-1")
        last_action = None
        for _ in range(svc.MAX_ATTEMPTS):
            claimed = svc.claim_next_lab_job(self.worker)
            self.assertIsNotNone(claimed)
            claimed.lease_expires_at = timezone.now() - dt.timedelta(minutes=10)
            claimed.save(update_fields=["lease_expires_at"])
            actions = svc.reclaim_stale_lab_jobs()
            last_action = actions[0]["action"] if actions else None
        job.refresh_from_db()
        self.assertEqual(last_action, "dead_letter")
        self.assertEqual(job.status, BacktestStatus.FAILED)
        self.assertEqual(job.failure_reason, "max_attempts_exceeded")

    def test_zombie_worker_cannot_clobber_completed(self):
        # The lease-recovery race: W1 hangs, J is reclaimed + re-run by W2 to
        # COMPLETED, then zombie W1 returns and must NOT clobber the result.
        spec = svc.create_specification(self.user, **_spec_fields())
        job, _ = svc.submit_run(self.user, spec.pk, idempotency_key="zombie-1")

        w1_job = svc.claim_next_lab_job(self.worker)   # attempt 1 (hangs)
        self.assertEqual(w1_job.attempt_count, 1)
        w1_job.lease_expires_at = timezone.now() - dt.timedelta(minutes=10)
        w1_job.save(update_fields=["lease_expires_at"])
        svc.reclaim_stale_lab_jobs()                   # requeue (attempt still 1)

        w2_job = svc.claim_next_lab_job(self.worker)   # attempt 2
        self.assertEqual(w2_job.attempt_count, 2)
        svc.run_lab_job(w2_job)                         # completes + writes result
        job.refresh_from_db()
        self.assertEqual(job.status, BacktestStatus.COMPLETED)
        self.assertEqual(StrategyLabResult.objects.filter(job=job).count(), 1)

        # Zombie W1 finishes its stale claim (attempt 1) — CAS must discard it.
        svc.run_lab_job(w1_job)
        job.refresh_from_db()
        self.assertEqual(job.status, BacktestStatus.COMPLETED)
        self.assertEqual(StrategyLabResult.objects.filter(job=job).count(), 1)


class StrategyLabApiTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="api_owner", email="apiowner@x.invalid", password="x"
        )
        self.other = User.objects.create_user(
            username="api_other", email="apiother@x.invalid", password="x"
        )
        self.client = APIClient()

    def _payload(self, **overrides):
        p = _spec_fields(**overrides)
        for key in ("date_from", "date_to"):
            value = p[key]
            p[key] = value.isoformat() if hasattr(value, "isoformat") else value
        return p

    def test_create_spec_and_submit_run(self):
        self.client.force_authenticate(self.owner)
        resp = self.client.post("/api/backtests/lab/specs/", self._payload(), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        spec_id = resp.json()["id"]

        resp = self.client.post(
            "/api/backtests/lab/runs/",
            {"specification_id": spec_id, "idempotency_key": "api-1"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.json()["status"], "queued")

    def test_sealed_window_refused_via_api(self):
        self.client.force_authenticate(self.owner)
        resp = self.client.post(
            "/api/backtests/lab/specs/",
            self._payload(date_from="2026-11-28", date_to="2026-12-02"),
            format="json",
        )
        self.assertEqual(resp.status_code, 400, resp.content)
        self.assertEqual(resp.json().get("reason"), "sealed_window")

    def test_cross_user_access_denied(self):
        spec = svc.create_specification(self.owner, **_spec_fields())
        job, _ = svc.submit_run(self.owner, spec.pk, idempotency_key="x-1")

        self.client.force_authenticate(self.other)
        self.assertEqual(
            self.client.get(f"/api/backtests/lab/specs/{spec.pk}/").status_code, 404
        )
        self.assertEqual(
            self.client.get(f"/api/backtests/lab/runs/{job.pk}/status/").status_code, 404
        )
        self.assertEqual(
            self.client.get(f"/api/backtests/lab/runs/{job.pk}/result/").status_code, 404
        )
        self.assertEqual(
            self.client.post(f"/api/backtests/lab/runs/{job.pk}/cancel/").status_code, 404
        )
        # The job must be untouched by the foreign cancel attempt.
        job.refresh_from_db()
        self.assertFalse(job.cancel_requested)

    def test_unauthenticated_denied(self):
        resp = self.client.post("/api/backtests/lab/specs/", self._payload(), format="json")
        self.assertIn(resp.status_code, (401, 403))

    def test_quota_returns_429(self):
        self.client.force_authenticate(self.owner)
        spec = svc.create_specification(self.owner, **_spec_fields())
        for i in range(svc.MAX_ACTIVE_JOBS_PER_USER):
            svc.submit_run(self.owner, spec.pk, idempotency_key=f"api-quota-{i}")
        resp = self.client.post(
            "/api/backtests/lab/runs/",
            {"specification_id": spec.pk, "idempotency_key": "api-quota-over"},
            format="json",
        )
        self.assertEqual(resp.status_code, 429, resp.content)
        self.assertEqual(resp.json().get("reason"), "quota_exceeded")
