"""Durable HTF-pullback Study API (GuvFX-TIM, ADR-0144).

Authenticated, owner-scoped submission and reload of the XAUUSD HTF-pullback
study. Reuses the deterministic study core (:mod:`backtests.htf_pullback_study`)
and the gold session calendar; it does NOT touch the generic Strategy Lab
evaluator or queue.

Submission is retry-safe per owner via ``(owner, idempotency_key)``: the same
request returns the same study (submit -> replay -> reopen = same result); the
same key with a DIFFERENT spec or bundle is a conflict. The input is size-bounded
and validated, and the deterministic core runs, BEFORE anything is saved; a
partial failure leaves no record. The exact ``{spec, bundle}`` preimage is
retained so a cold reader can REPRODUCE (recompute) the run.
"""
from __future__ import annotations

from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction

from backtests.models import HtfPullbackStudy
from backtests import htf_pullback_study as _s

MAX_CANDLES = 20000     # input size bound across D + H4 + M15
MAX_KEY_LEN = 128


class StudyValidationError(ValueError):
    """Input failed validation (size/shape/spec); nothing was saved."""


class StudyConflict(Exception):
    """The idempotency key was reused with a DIFFERENT spec or bundle."""


def _auth(user) -> None:
    if user is None or not getattr(user, "is_authenticated", False):
        raise PermissionDenied("authentication required")


def _coerce_spec(spec) -> "_s.HtfPullbackSpec":
    if isinstance(spec, _s.HtfPullbackSpec):
        return spec
    if isinstance(spec, dict):
        try:
            return _s.HtfPullbackSpec.from_canonical(spec)
        except TypeError as exc:
            raise StudyValidationError(f"spec fields invalid: {exc}") from None
    raise StudyValidationError("spec must be a dict or HtfPullbackSpec")


def _validate(bundle, idempotency_key) -> None:
    if not isinstance(idempotency_key, str) or not idempotency_key.strip():
        raise StudyValidationError("idempotency_key is required")
    if len(idempotency_key) > MAX_KEY_LEN:
        raise StudyValidationError("idempotency_key too long")
    if not isinstance(bundle, dict):
        raise StudyValidationError("bundle must be an object")
    total = 0
    for k in ("D", "H4", "M15"):
        v = bundle.get(k, [])
        if not isinstance(v, list):
            raise StudyValidationError(f"bundle['{k}'] must be a list")
        total += len(v)
    if total == 0:
        raise StudyValidationError("bundle has no candles")
    if total > MAX_CANDLES:
        raise StudyValidationError(f"bundle exceeds the maximum of {MAX_CANDLES} candles")


def submit_study(user, *, spec, bundle, idempotency_key, calendar=None, revision=_s.EVALUATOR_REVISION) -> HtfPullbackStudy:
    """Run the deterministic study and persist an immutable, owner-scoped record.

    Retry-safe per owner: a re-submission of the same ``(spec, bundle)`` under the
    same ``idempotency_key`` returns the existing study; the same key with a
    different input raises :class:`StudyConflict`. The sealed-window barrier
    (raised by the core) is NOT swallowed.

    ``revision`` defaults to the current evaluator revision -- the HTTP submit path
    always uses the current revision. It is exposed for replay / migration / tests
    that need to record a study at a specific (supported) revision; the recorded
    ``evaluator_revision`` and ``input_ref`` reflect the revision actually used, so a
    later :func:`reproduce` replays faithfully.
    """
    _auth(user)
    _validate(bundle, idempotency_key)
    key = idempotency_key.strip()
    spec_obj = _coerce_spec(spec)

    # Run the deterministic core first (validates spec + sealed window + bundle);
    # nothing is persisted if it fails. A sealed-window overlap propagates.
    try:
        result = _s.evaluate_study(spec_obj, bundle, calendar, revision=revision)
    except (_s.StudySpecError, _s.BundleError, TypeError) as exc:
        # StudySpecError/BundleError are ValueError subclasses; TypeError covers a
        # type-malformed spec field (a frozen dataclass does not type-check). The
        # sealed-window barrier (SealedWindowError) is NOT in this tuple, so it propagates.
        raise StudyValidationError(str(exc)) from None

    existing = HtfPullbackStudy.objects.filter(owner=user, idempotency_key=key).first()
    if existing is not None:
        if existing.spec_digest == result.spec_digest and existing.input_digest == result.input_digest:
            return existing
        raise StudyConflict("idempotency_key already used with a different input")

    try:
        with transaction.atomic():
            study = HtfPullbackStudy.objects.create(
                owner=user,
                idempotency_key=key,
                symbol=spec_obj.symbol,
                verdict=result.verdict,
                spec_digest=result.spec_digest,
                input_digest=result.input_digest,
                result_digest=result.result_digest,
                calendar_id=result.calendar_id,
                calendar_digest=result.calendar_digest,
                evaluator_revision=result.evaluator_revision,
                opportunities=result.opportunities,
                sessions_covered=result.sessions_covered,
                edge_per_opportunity_R=result.edge_per_opportunity_R,
                variant_a=result.variant_a,
                variant_b=result.variant_b,
                cost_sensitivity=result.cost_sensitivity,
                tested_assumptions=result.tested_assumptions,
                data_limitations=result.data_limitations,
                coverage_report=result.coverage_report,
                summary_text=result.summary_text,
                # Stamp the revision actually used so a cold reproduce replays faithfully.
                input_ref={"spec": spec_obj.canonical(result.evaluator_revision), "bundle": bundle},
            )
    except IntegrityError:
        # Lost a race on the per-owner (owner, idempotency_key) constraint.
        existing = HtfPullbackStudy.objects.get(owner=user, idempotency_key=key)
        if existing.spec_digest == result.spec_digest and existing.input_digest == result.input_digest:
            return existing
        raise StudyConflict("idempotency_key already used with a different input")
    return study


def get_study(user, study_id: int) -> HtfPullbackStudy:
    """Reopen an owned (or, for staff, any) immutable study record."""
    qs = HtfPullbackStudy.objects.all()
    if not getattr(user, "is_staff", False):
        qs = qs.filter(owner=user)
    return qs.get(pk=study_id)


def reproduce(study: HtfPullbackStudy) -> "_s.HtfPullbackStudyResult":
    """Recompute a study from its retained ``input_ref`` (cold reproduction).

    Replays at the study's STORED ``evaluator_revision`` -- NOT the current one -- so an upgrade of
    the evaluator never changes an already-saved result: a v1 study still reproduces its original v1
    ``result_digest`` after the build has moved to v2. A record whose stored revision this build
    cannot reproduce raises :class:`~backtests.htf_pullback_study.UnsupportedEvaluatorRevision` (an
    explicit outcome; the caller reports it rather than silently recomputing at current).
    """
    ref = study.input_ref or {}
    spec = _s.HtfPullbackSpec.from_canonical(ref.get("spec", {}))
    # Replay at the record's STORED revision verbatim. Do NOT coalesce a missing/blank revision to
    # the current one: that would silently recompute at the current revision instead of the explicit
    # unsupported-version outcome T1 requires. A blank/unknown revision is not replayable, so
    # evaluate_study fails closed with UnsupportedEvaluatorRevision (every record persisted by
    # submit_study always carries a supported revision, so this never changes a reachable result).
    revision = study.evaluator_revision
    return _s.evaluate_study(spec, ref.get("bundle", {}), revision=revision)
