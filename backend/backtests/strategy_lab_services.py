"""
Strategy Lab — service layer.

Owns specification lifecycle (create / revise / versioning), duplicate-safe
run submission with a per-user quota, the atomic DB claim + lease, the bounded
run itself, lease-based restart recovery, and cancellation.  Ownership is
enforced here (defense in depth) as well as at the DRF layer.

Reuses:
  * the backtests BacktestStatus enum + atomic ``select_for_update(skip_locked)``
    claim pattern (backtests.services.claim_next_execution);
  * the lease-recovery shape from execution.ExecutionJob;
  * the ResearchObservation registry (every completed run is recorded).

No Celery / Redis / broker.  Research workers have NO order authority.
"""
from __future__ import annotations

import logging
import time
import uuid
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from backtests.models import (
    BacktestStatus,
    LabVerdict,
    ResearchObservation,
    StrategyLabJob,
    StrategyLabResult,
    StrategyLabSpecification,
)
from backtests import strategy_lab
from backtests.strategy_lab import (
    EVALUATOR_REVISION,
    DatasetUnavailableError,
    InsufficientDataError,
    SealedWindowError,
    WindowTooLargeError,
    assert_window_excludes_sealed_forward,
    assert_window_within_budget,
    evaluate,
    spec_view_from_model,
)

logger = logging.getLogger(__name__)

# Lease TTL for a claimed run; mirrors the execution-lease pattern
# (reliability.constants.EXECUTION_LEASE_TTL_SECONDS == 300).
LAB_LEASE_TTL_SECONDS = 300

# One durable queue + one bounded worker — cap concurrent/queued work per user.
MAX_ACTIVE_JOBS_PER_USER = 5

DEFAULT_TIME_BUDGET_SECONDS = 120
DEFAULT_MEMORY_BUDGET_MB = 1024

# A poison job (one that keeps killing its worker) is dead-lettered after this
# many claim attempts instead of being requeued forever.
MAX_ATTEMPTS = 3

_ACTIVE_STATUSES = (BacktestStatus.QUEUED, BacktestStatus.RUNNING)

_SPEC_FIELDS = (
    "title",
    "origin",
    "hypothesis_text",
    "citation",
    "symbol",
    "timeframe",
    "template",
    "entry_rule",
    "exit_rule",
    "holding_period_bars",
    "parameters",
    "parameter_limits",
    "dataset_ref",
    "date_from",
    "date_to",
    "costs",
    "baseline",
    "success_criteria",
)


class QuotaExceededError(Exception):
    """Raised when a user is at their active-run quota."""


class OwnershipError(Exception):
    """Raised when a record is not accessible to the requesting user."""


# ---------------------------------------------------------------------------
# Ownership helpers (non-staff see only their own records).
# ---------------------------------------------------------------------------
def _get_user_spec(spec_id: int, user) -> StrategyLabSpecification:
    qs = StrategyLabSpecification.objects.all()
    if not user.is_staff:
        qs = qs.filter(owner=user)
    return qs.get(pk=spec_id)


def _get_user_job(job_id: int, user) -> StrategyLabJob:
    qs = StrategyLabJob.objects.select_related("specification")
    if not user.is_staff:
        qs = qs.filter(owner=user)
    return qs.get(pk=job_id)


# ---------------------------------------------------------------------------
# Specification lifecycle.
# ---------------------------------------------------------------------------
def create_specification(user, **fields) -> StrategyLabSpecification:
    """Create version 1 of a specification; refuses a sealed-window dataset."""
    data = {key: fields[key] for key in _SPEC_FIELDS if key in fields}
    assert_window_excludes_sealed_forward(data["date_from"], data["date_to"])
    assert_window_within_budget(data["date_from"], data["date_to"])
    spec = StrategyLabSpecification.objects.create(
        owner=user,
        version=1,
        previous_version=None,
        pinned_evaluator_revision=EVALUATOR_REVISION,
        **data,
    )
    logger.info("Created StrategyLabSpecification %d v1 for user %s", spec.pk, user.pk)
    return spec


def revise_specification(spec_id: int, user, changes: dict) -> StrategyLabSpecification:
    """
    Create a NEW version from an existing specification (edit -> new version).

    The prior version is left unchanged; the new row records its parent and an
    incremented version number.  Refuses a sealed-window dataset.
    """
    prior = _get_user_spec(spec_id, user)
    data = {field: getattr(prior, field) for field in _SPEC_FIELDS}
    for key, value in (changes or {}).items():
        if key in _SPEC_FIELDS:
            data[key] = value
    assert_window_excludes_sealed_forward(data["date_from"], data["date_to"])
    assert_window_within_budget(data["date_from"], data["date_to"])
    revision = StrategyLabSpecification.objects.create(
        owner=prior.owner,
        version=prior.version + 1,
        previous_version=prior,
        pinned_evaluator_revision=EVALUATOR_REVISION,
        **data,
    )
    logger.info(
        "Revised StrategyLabSpecification %d -> %d (v%d) for user %s",
        prior.pk,
        revision.pk,
        revision.version,
        user.pk,
    )
    return revision


# ---------------------------------------------------------------------------
# Run submission (duplicate-safe + quota).
# ---------------------------------------------------------------------------
def submit_run(
    user,
    spec_id: int,
    idempotency_key: str | None = None,
    time_budget_seconds: int | None = None,
    memory_budget_mb: int | None = None,
) -> tuple[StrategyLabJob, bool]:
    """
    Queue a research run for a specification.

    Duplicate-safe: re-submitting the same ``idempotency_key`` returns the
    existing job (created=False).  Enforces a per-user active-run quota.
    Returns (job, created).
    """
    spec = _get_user_spec(spec_id, user)
    key = (idempotency_key or "").strip() or f"lab-{uuid.uuid4().hex}"

    # Duplicate-safe short-circuit — scoped to the OWNER. The idempotency key is
    # per-owner (not global), so one tenant can never collide with, block, or
    # probe another tenant's keys.
    existing = StrategyLabJob.objects.filter(owner=user, idempotency_key=key).first()
    if existing is not None:
        return existing, False

    active = StrategyLabJob.objects.filter(
        owner=user, status__in=_ACTIVE_STATUSES
    ).count()
    if active >= MAX_ACTIVE_JOBS_PER_USER:
        raise QuotaExceededError(
            f"active-run quota reached ({active}/{MAX_ACTIVE_JOBS_PER_USER})"
        )

    try:
        with transaction.atomic():
            job = StrategyLabJob.objects.create(
                owner=user,
                specification=spec,
                idempotency_key=key,
                status=BacktestStatus.QUEUED,
                pinned_evaluator_revision=EVALUATOR_REVISION,
                pinned_dataset_ref=spec.dataset_ref,
                time_budget_seconds=time_budget_seconds or DEFAULT_TIME_BUDGET_SECONDS,
                memory_budget_mb=memory_budget_mb or DEFAULT_MEMORY_BUDGET_MB,
            )
    except IntegrityError:
        # Lost a race on the per-owner (owner, idempotency_key) constraint.
        job = StrategyLabJob.objects.get(owner=user, idempotency_key=key)
        return job, False

    logger.info("Queued StrategyLabJob %d (spec %d) for user %s", job.pk, spec.pk, user.pk)
    return job, True


# ---------------------------------------------------------------------------
# Atomic claim + lease.
# ---------------------------------------------------------------------------
def claim_next_lab_job(worker_hostname: str) -> StrategyLabJob | None:
    """
    Atomically claim the oldest queued StrategyLabJob and set its lease.

    Uses ``select_for_update(skip_locked=True)`` to prevent double-claim.
    A job already flagged cancel_requested is finalized to CANCELLED here and
    skipped (returns None so the worker polls again).
    """
    with transaction.atomic():
        job = (
            StrategyLabJob.objects.select_for_update(skip_locked=True)
            .filter(status=BacktestStatus.QUEUED)
            .order_by("created_at")
            .first()
        )
        if job is None:
            return None

        now = timezone.now()

        if job.cancel_requested:
            job.status = BacktestStatus.CANCELLED
            job.completed_at = now
            job.save(update_fields=["status", "completed_at", "updated_at"])
            return None

        job.status = BacktestStatus.RUNNING
        job.worker_id = worker_hostname
        job.started_at = now
        job.lease_expires_at = now + timedelta(seconds=LAB_LEASE_TTL_SECONDS)
        job.attempt_count = job.attempt_count + 1
        job.save(
            update_fields=[
                "status",
                "worker_id",
                "started_at",
                "lease_expires_at",
                "attempt_count",
                "updated_at",
            ]
        )
        return job


# ---------------------------------------------------------------------------
# Bounded run.
# ---------------------------------------------------------------------------
def run_lab_job(job: StrategyLabJob) -> None:
    """
    Execute a claimed job: run the deterministic evaluator, persist the
    immutable result + verdict, record a ResearchObservation, and finalize the
    job.  Honors cancellation before and after evaluation.  Fails closed on a
    sealed-window overlap or an unusable dataset.

    Every terminal transition is a compare-and-swap guarded by the claim this
    worker holds (``attempt_count`` while still RUNNING).  A job reclaimed out
    from under a zombie/partitioned worker is finished by its new owner and can
    never be clobbered, nor its result double-written, by the stale worker.
    """
    claimed_attempt = job.attempt_count
    job.refresh_from_db()
    if job.cancel_requested:
        _finalize(job.pk, claimed_attempt, BacktestStatus.CANCELLED)
        return

    spec = job.specification
    started = time.monotonic()
    try:
        view = spec_view_from_model(spec)
        payload = evaluate(view)
    except SealedWindowError:
        _finalize(job.pk, claimed_attempt, BacktestStatus.FAILED, failure_reason="sealed_window")
        return
    except (InsufficientDataError, DatasetUnavailableError):
        _finalize(job.pk, claimed_attempt, BacktestStatus.FAILED, failure_reason="dataset_unavailable")
        return
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("StrategyLabJob %d evaluator error: %s", job.pk, exc)
        _finalize(job.pk, claimed_attempt, BacktestStatus.FAILED, failure_reason="evaluator_error")
        return

    if time.monotonic() - started > job.time_budget_seconds:
        _finalize(job.pk, claimed_attempt, BacktestStatus.FAILED, failure_reason="time_budget_exceeded")
        return

    # Compare-and-swap completion: write the result + COMPLETED only if THIS
    # worker still owns the claim (same attempt, still RUNNING). Serialised by the
    # row lock, so a concurrent reclaim or other worker cannot interleave.
    with transaction.atomic():
        locked = StrategyLabJob.objects.select_for_update().filter(pk=job.pk).first()
        if (
            locked is None
            or locked.status != BacktestStatus.RUNNING
            or locked.attempt_count != claimed_attempt
        ):
            logger.warning(
                "StrategyLabJob %d: claim lost (attempt %s no longer current); discarding result",
                job.pk,
                claimed_attempt,
            )
            return
        if locked.cancel_requested:
            locked.status = BacktestStatus.CANCELLED
            locked.completed_at = timezone.now()
            locked.lease_expires_at = None
            locked.save(update_fields=["status", "completed_at", "lease_expires_at", "updated_at"])
            logger.info("StrategyLabJob %d cancelled", job.pk)
            return

        StrategyLabResult.objects.create(
            job=locked,
            verdict=payload["verdict"],
            net_expectancy_after_costs=payload["net_expectancy_after_costs"],
            uncertainty=payload["uncertainty"],
            max_drawdown=payload["max_drawdown"],
            trade_count=payload["trade_count"],
            baseline_label=payload["baseline_label"],
            accuracy=payload["accuracy"],
            baseline_accuracy=payload["baseline_accuracy"],
            edge_vs_baseline_pp=payload["edge_vs_baseline_pp"],
            cost_aware_pnl=payload["cost_aware_pnl"],
            cost_sensitivity=payload["cost_sensitivity"],
            tested_assumptions=payload["tested_assumptions"],
            data_limitations=payload["data_limitations"],
            sample_bars=payload["sample_bars"],
            trading_days=payload["trading_days"],
            evaluator_revision=payload["evaluator_revision"],
            result_digest=payload["result_digest"],
            summary_text=payload["summary_text"],
        )
        _record_observation(spec, payload)

        locked.status = BacktestStatus.COMPLETED
        locked.completed_at = timezone.now()
        locked.lease_expires_at = None
        locked.save(
            update_fields=["status", "completed_at", "lease_expires_at", "updated_at"]
        )

    logger.info("StrategyLabJob %d completed: %s", job.pk, payload["verdict"])


def _finalize(job_pk: int, claimed_attempt: int, status: str, failure_reason: str = "") -> None:
    """
    Compare-and-swap terminal transition.

    Applies the terminal status only while this worker still owns the claim (job
    still RUNNING with the same ``attempt_count``). If the job was reclaimed and
    re-run by another worker, this is a no-op — the stale worker never overwrites
    a newer terminal state.
    """
    with transaction.atomic():
        locked = StrategyLabJob.objects.select_for_update().filter(pk=job_pk).first()
        if (
            locked is None
            or locked.status != BacktestStatus.RUNNING
            or locked.attempt_count != claimed_attempt
        ):
            return
        locked.status = status
        update_fields = ["status", "completed_at", "lease_expires_at", "updated_at"]
        if failure_reason:
            locked.failure_reason = failure_reason[:64]
            update_fields.append("failure_reason")
        locked.completed_at = timezone.now()
        locked.lease_expires_at = None
        locked.save(update_fields=update_fields)
    logger.info(
        "StrategyLabJob %d finalized: %s%s",
        job_pk,
        status,
        f" ({failure_reason})" if failure_reason else "",
    )


def _record_observation(spec: StrategyLabSpecification, payload: dict) -> None:
    """Record the completed run into the existing Research Knowledge Base registry."""
    robustness = {
        LabVerdict.EVIDENCE_OF_EDGE.value: "PROMISING",
        LabVerdict.NO_EDGE_DEMONSTRATED.value: "WEAK",
        LabVerdict.INSUFFICIENT_EVIDENCE.value: "WATCHLIST",
    }.get(payload["verdict"], "")
    score = max(0, min(100, int(round(50 + payload.get("edge_vs_baseline_pp", 0.0) * 10))))
    ResearchObservation.objects.create(
        symbol=spec.symbol,
        template=spec.template,
        timeframe=spec.timeframe,
        parameters=dict(spec.parameters or {}),
        research_score=score,
        robustness_label=robustness,
        max_drawdown=float(payload.get("max_drawdown", 0.0)),
        expectancy=float(payload.get("net_expectancy_after_costs", 0.0)),
        total_trades=int(payload.get("trade_count", 0)),
        bar_count=int(payload.get("sample_bars", 0)),
        source="strategy_lab",
    )


# ---------------------------------------------------------------------------
# Lease-based restart recovery.
# ---------------------------------------------------------------------------
def reclaim_stale_lab_jobs(now=None, apply: bool = True) -> list[dict]:
    """
    Requeue RUNNING jobs whose lease has expired (worker died mid-run).

    Mirrors execution.execution_health.reclaim_orphaned_*: filter
    ``status=RUNNING, lease_expires_at < now``; on apply, reset the job to
    QUEUED, clear the claim, and stamp ``recovered=True`` with a reason.
    Returns a list of {job_id, action} dicts (dry-run when apply=False).
    """
    now = now or timezone.now()
    # Scan unlocked, then re-check each row under its own lock (CAS): the status
    # or lease may have changed between the scan and the write (e.g. the real
    # worker just completed it), and a terminal job must never be resurrected.
    stale_ids = list(
        StrategyLabJob.objects.filter(
            status=BacktestStatus.RUNNING,
            lease_expires_at__isnull=False,
            lease_expires_at__lt=now,
        ).values_list("pk", flat=True)
    )
    actions: list[dict] = []
    for pk in stale_ids:
        with transaction.atomic():
            job = StrategyLabJob.objects.select_for_update().filter(pk=pk).first()
            if (
                job is None
                or job.status != BacktestStatus.RUNNING
                or job.lease_expires_at is None
                or job.lease_expires_at >= now
            ):
                continue  # changed since the unlocked scan — leave it alone
            dead = job.attempt_count >= MAX_ATTEMPTS
            action = "dead_letter" if dead else "requeue"
            actions.append({"job_id": pk, "action": action, "attempt_count": job.attempt_count})
            if not apply:
                continue
            job.recovered = True
            if dead:
                # Poison job — don't requeue forever; fail it closed.
                job.status = BacktestStatus.FAILED
                job.failure_reason = "max_attempts_exceeded"
                job.completed_at = now
                job.lease_expires_at = None
                job.recovery_reason = (
                    f"lease expired at {now.isoformat()}; dead-lettered after {job.attempt_count} attempts"
                )
                job.save(
                    update_fields=[
                        "status", "failure_reason", "completed_at", "lease_expires_at",
                        "recovered", "recovery_reason", "updated_at",
                    ]
                )
                logger.warning("Dead-lettered poison StrategyLabJob %d (attempt %d)", pk, job.attempt_count)
            else:
                job.status = BacktestStatus.QUEUED
                job.worker_id = ""
                job.started_at = None
                job.lease_expires_at = None
                job.recovery_reason = (
                    f"lease expired at {now.isoformat()}; requeued after attempt {job.attempt_count}"
                )
                job.save(
                    update_fields=[
                        "status", "worker_id", "started_at", "lease_expires_at",
                        "recovered", "recovery_reason", "updated_at",
                    ]
                )
                logger.info("Reclaimed stale StrategyLabJob %d (requeued)", pk)
    return actions


# ---------------------------------------------------------------------------
# Cancellation.
# ---------------------------------------------------------------------------
def request_cancel(job_id: int, user) -> StrategyLabJob:
    """
    Request cancellation of an owned job.

    A QUEUED job is cancelled immediately.  A RUNNING job is flagged
    cancel_requested and the worker honors it before writing a result.
    Terminal jobs are left unchanged (idempotent).
    """
    with transaction.atomic():
        job = StrategyLabJob.objects.select_for_update().get(pk=job_id)
        if not user.is_staff and job.owner_id != user.pk:
            raise OwnershipError("job not accessible")
        if job.status in (BacktestStatus.COMPLETED, BacktestStatus.FAILED, BacktestStatus.CANCELLED):
            return job
        job.cancel_requested = True
        if job.status == BacktestStatus.QUEUED:
            job.status = BacktestStatus.CANCELLED
            job.completed_at = timezone.now()
            job.save(
                update_fields=["cancel_requested", "status", "completed_at", "updated_at"]
            )
        else:
            job.save(update_fields=["cancel_requested", "updated_at"])
    return job


# ---------------------------------------------------------------------------
# Serialization helpers (safe, owner-scoped projections).
# ---------------------------------------------------------------------------
def spec_dict(spec: StrategyLabSpecification) -> dict:
    return {
        "id": spec.pk,
        "title": spec.title,
        "origin": spec.origin,
        "hypothesis_text": spec.hypothesis_text,
        "citation": spec.citation,
        "symbol": spec.symbol,
        "timeframe": spec.timeframe,
        "template": spec.template,
        "entry_rule": spec.entry_rule,
        "exit_rule": spec.exit_rule,
        "holding_period_bars": spec.holding_period_bars,
        "parameters": spec.parameters,
        "parameter_limits": spec.parameter_limits,
        "dataset_ref": spec.dataset_ref,
        "date_from": spec.date_from,
        "date_to": spec.date_to,
        "costs": spec.costs,
        "baseline": spec.baseline,
        "success_criteria": spec.success_criteria,
        "version": spec.version,
        "previous_version_id": spec.previous_version_id,
        "pinned_evaluator_revision": spec.pinned_evaluator_revision,
    }


def job_status_dict(job: StrategyLabJob) -> dict:
    return {
        "id": job.pk,
        "specification_id": job.specification_id,
        "status": job.status,
        "idempotency_key": job.idempotency_key,
        "attempt_count": job.attempt_count,
        "recovered": job.recovered,
        "recovery_reason": job.recovery_reason,
        "cancel_requested": job.cancel_requested,
        "failure_reason": job.failure_reason,
        "pinned_evaluator_revision": job.pinned_evaluator_revision,
        "time_budget_seconds": job.time_budget_seconds,
        "memory_budget_mb": job.memory_budget_mb,
        "requested_at": job.requested_at,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
    }


def result_dict(job: StrategyLabJob) -> dict | None:
    try:
        r = job.result
    except StrategyLabResult.DoesNotExist:
        return None
    return {
        "verdict": r.verdict,
        "net_expectancy_after_costs": r.net_expectancy_after_costs,
        "uncertainty": r.uncertainty,
        "max_drawdown": r.max_drawdown,
        "trade_count": r.trade_count,
        "baseline_label": r.baseline_label,
        "accuracy": r.accuracy,
        "baseline_accuracy": r.baseline_accuracy,
        "edge_vs_baseline_pp": r.edge_vs_baseline_pp,
        "cost_aware_pnl": r.cost_aware_pnl,
        "cost_sensitivity": r.cost_sensitivity,
        "tested_assumptions": r.tested_assumptions,
        "data_limitations": r.data_limitations,
        "sample_bars": r.sample_bars,
        "trading_days": r.trading_days,
        "evaluator_revision": r.evaluator_revision,
        "result_digest": r.result_digest,
        "summary_text": r.summary_text,
        "attempt_count": job.attempt_count,
    }
