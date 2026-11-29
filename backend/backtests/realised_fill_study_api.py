"""Durable realised-fill Study API service (GuvFX-TIM, ADR-0139).

Authenticated, owner-scoped submission and reload of a realised-fill study. Reuses
the Strategy Lab study entry point, the canonical ledger, and the metrics. Persists
the input's immutable reference, the ledger digest, the accounting convention, the
evaluator version, provenance, and all four metrics (Decimal; rounded at display).

Submission is retry-safe per owner: the same request returns the same study; the
same ``idempotency_key`` with a different input is a conflict. Input is size-bounded
and validated before anything is saved; a partial failure leaves no record.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction

from research.market_data import contracts as _c
from research.market_data import fill_ledger as _fl
from research.market_data import metric_parity as _mp

from backtests.models import RealisedFillStudy
from backtests.strategy_lab import EVALUATOR_REVISION

ACCOUNTING_CONVENTION = "realised_only_wac_v1"   # WAC, fees-at-close, open-position excluded (ADR-0137)
MAX_FILLS = 10000                                # input size bound
MAX_KEY_LEN = 128


class StudyValidationError(ValueError):
    """Input failed validation (size/shape); nothing was saved."""


class StudyConflict(Exception):
    """The idempotency key was reused with a DIFFERENT input."""


def _auth(user):
    if user is None or not getattr(user, "is_authenticated", False):
        raise PermissionDenied("authentication required")


def _input_preimage(fills, start_equity, symbol, currency) -> dict:
    """The exact object the input_digest is taken over — retained verbatim so a cold
    reader can resolve the input reference and reproduce (not just copy-verify)."""
    return {"fills": fills, "start_equity": str(start_equity), "symbol": symbol, "currency": currency}


def _input_digest(fills, start_equity, symbol, currency) -> str:
    return _c.sha256_hex(_c.canonical_json_bytes(_input_preimage(fills, start_equity, symbol, currency)))


def _validate(fills, start_equity, idempotency_key, symbol, currency) -> None:
    if not isinstance(idempotency_key, str) or not idempotency_key.strip():
        raise StudyValidationError("idempotency_key is required")
    if len(idempotency_key) > MAX_KEY_LEN:
        raise StudyValidationError("idempotency_key too long")
    if not isinstance(fills, list) or not fills:
        raise StudyValidationError("fills must be a non-empty list")
    if len(fills) > MAX_FILLS:
        raise StudyValidationError(f"fills exceeds the maximum of {MAX_FILLS} events")
    if not all(isinstance(f, dict) for f in fills):
        raise StudyValidationError("each fill event must be an object")
    try:
        if Decimal(str(start_equity)) <= 0:
            raise StudyValidationError("start_equity must be positive")
    except (InvalidOperation, ValueError, TypeError):
        raise StudyValidationError("start_equity must be a decimal") from None
    if not isinstance(symbol, str) or not (0 < len(symbol) <= 32):
        raise StudyValidationError("symbol invalid")
    if not isinstance(currency, str) or not (0 < len(currency) <= 8):
        raise StudyValidationError("currency invalid")


def submit_study(user, *, fills, start_equity, idempotency_key, symbol="EURUSD", currency="USD") -> RealisedFillStudy:
    """Submit (or retry) a realised-fill study. Owner-scoped; idempotent per key.

    Raises ``PermissionDenied`` (unauth), ``StudyValidationError`` (bad/oversized
    input), ``StudyConflict`` (key reused with different input), or
    ``contracts.ContractError`` (malformed fills). On success returns the persisted,
    immutable study; a retry with the same key + input returns the same row.
    """
    _auth(user)
    _validate(fills, start_equity, idempotency_key, symbol, currency)
    preimage = _input_preimage(fills, start_equity, symbol, currency)
    input_digest = _c.sha256_hex(_c.canonical_json_bytes(preimage))

    existing = RealisedFillStudy.objects.filter(owner=user, idempotency_key=idempotency_key).first()
    if existing is not None:
        if existing.input_digest == input_digest:
            return existing                      # retry-safe: same request, same study
        raise StudyConflict("idempotency_key already used with a different input")

    # Build + compute BEFORE any write — a malformed input raises here and saves nothing.
    ledger = _fl.build_ledger(fills, start_equity=str(start_equity), currency=currency)
    m = _mp.compute_metrics(_fl.to_metric_ledger(ledger))
    start_dec = Decimal(ledger["start_equity"])
    final_dec = Decimal(m["final_equity"])
    provenance = [
        {"event_id": e["event_id"], "order_id": e["provenance"]["order_id"],
         "fill_event_id": e["provenance"]["fill_event_id"]}
        for e in ledger["events"]
    ]

    try:
        with transaction.atomic():
            study = RealisedFillStudy.objects.create(
                owner=user,
                idempotency_key=idempotency_key,
                input_digest=input_digest,
                ledger_digest=_fl.ledger_digest(ledger),
                accounting_convention=ACCOUNTING_CONVENTION,
                evaluator_version=EVALUATOR_REVISION,
                symbol=symbol,
                currency=currency,
                start_equity=start_dec,
                observation_count=len(ledger["events"]),
                realised_pnl=final_dec - start_dec,
                final_equity=final_dec,
                net_return=Decimal(m["net_return"]),
                max_drawdown=Decimal(m["max_drawdown_abs"]),
                provenance=provenance,
                input_ref=preimage,         # exact preimage retained so the study reproduces (recompute), not just copy-verifies
            )
    except IntegrityError:
        # Concurrent submission with the same key won the unique constraint.
        existing = RealisedFillStudy.objects.filter(owner=user, idempotency_key=idempotency_key).first()
        if existing is not None and existing.input_digest == input_digest:
            return existing
        raise StudyConflict("idempotency_key already used with a different input")
    return study


def get_study(user, study_id: int) -> RealisedFillStudy:
    """Owner-scoped reload of a persisted study."""
    _auth(user)
    qs = RealisedFillStudy.objects.filter(pk=study_id)
    if not user.is_staff:
        qs = qs.filter(owner=user)
    return qs.get()
