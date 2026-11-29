"""Durable realised-fill Study API — DRF views (GuvFX-TIM, ADR-0139).

Authenticated, owner-scoped:
  * POST /api/backtests/realised-fill-studies/        submit (idempotent per owner)
  * GET  /api/backtests/realised-fill-studies/<id>/   reload a persisted study
"""
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from research.market_data.contracts import ContractError

from backtests.models import RealisedFillStudy
from backtests.realised_fill_study_api import (
    MAX_FILLS,
    StudyConflict,
    StudyValidationError,
    get_study,
    submit_study,
)


class RealisedFillStudySubmitSerializer(serializers.Serializer):
    fills = serializers.ListField(child=serializers.DictField(), allow_empty=False, max_length=MAX_FILLS)
    start_equity = serializers.CharField(max_length=32)
    idempotency_key = serializers.CharField(max_length=128)
    symbol = serializers.CharField(max_length=32, required=False, default="EURUSD")
    currency = serializers.CharField(max_length=8, required=False, default="USD")


def study_dict(s: RealisedFillStudy) -> dict:
    return {
        "id": s.pk,
        "owner_id": s.owner_id,
        "idempotency_key": s.idempotency_key,
        "input_digest": s.input_digest,
        "ledger_digest": s.ledger_digest,
        "accounting_convention": s.accounting_convention,
        "evaluator_version": s.evaluator_version,
        "symbol": s.symbol,
        "currency": s.currency,
        "start_equity": str(s.start_equity),
        "observation_count": s.observation_count,
        # Stored exact (Decimal); the four metrics plus a display-rounded view.
        "realised_pnl": str(s.realised_pnl),
        "final_equity": str(s.final_equity),
        "net_return": str(s.net_return),
        "max_drawdown": str(s.max_drawdown),
        "display": {
            "realised_pnl": str(s.realised_pnl.quantize(Decimal("0.01"))),
            "final_equity": str(s.final_equity.quantize(Decimal("0.01"))),
            "net_return_pct": str((s.net_return * 100).quantize(Decimal("0.01"))),
            "max_drawdown": str(s.max_drawdown.quantize(Decimal("0.01"))),
        },
        "provenance": s.provenance,
        # Exact digest preimage: a reload RESOLVES this reference to recover the original
        # input and recompute the ledger digest + metrics (reproduce), not merely copy-verify.
        "input_ref": s.input_ref,
        "created_at": s.created_at,
    }


class RealisedFillStudySubmitView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = RealisedFillStudySubmitSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        try:
            study = submit_study(
                request.user,
                fills=data["fills"],
                start_equity=data["start_equity"],
                idempotency_key=data["idempotency_key"],
                symbol=data["symbol"],
                currency=data["currency"],
            )
        except PermissionDenied as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        except StudyConflict as exc:
            return Response({"detail": str(exc), "reason": "idempotency_conflict"},
                            status=status.HTTP_409_CONFLICT)
        except (StudyValidationError, ContractError) as exc:
            return Response({"detail": str(exc), "reason": "invalid_input"},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(study_dict(study), status=status.HTTP_201_CREATED)


class RealisedFillStudyDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, study_id: int):
        try:
            study = get_study(request.user, study_id)
        except RealisedFillStudy.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(study_dict(study))
