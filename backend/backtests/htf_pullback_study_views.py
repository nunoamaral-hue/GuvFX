"""Durable HTF-pullback Study API — DRF views (GuvFX-TIM, ADR-0144 follow-up).

Authenticated, owner-scoped. Surfaces the dedicated XAUUSD HTF-pullback study
(the frozen, point-in-time evaluator from :mod:`backtests.htf_pullback_study`)
through the Strategy Lab screens WITHOUT touching the generic Strategy Lab
evaluator, bar-flow, or durable job queue:

  * POST /api/backtests/htf-pullback-studies/                  submit (runs synchronously, idempotent per owner)
  * GET  /api/backtests/htf-pullback-studies/<id>/             reopen a persisted study
  * POST /api/backtests/htf-pullback-studies/<id>/reproduce/   recompute from the retained preimage

The dedicated study is deterministic and fast, so the run is SYNCHRONOUS inside
submit (there is no queued/running lifecycle — that machinery belongs to the
generic evaluator and is left untouched). ``status`` is therefore always
``"completed"`` on a successful submit. Costs are simulated and labelled.
"""
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from django.core.exceptions import PermissionDenied

from backtests.models import HtfPullbackStudy
from backtests.strategy_lab import SealedWindowError
from backtests import htf_pullback_fixtures as _fixtures
from backtests.htf_pullback_study import (
    SUPPORTED_EVALUATOR_REVISIONS,
    UnsupportedEvaluatorRevision,
)
from backtests.htf_pullback_study_api import (
    MAX_CANDLES,
    StudyConflict,
    StudyValidationError,
    get_study,
    reproduce,
    submit_study,
)

# Invariants of the dedicated evaluator (htf-pullback-study-v2): every fill is
# modelled from candles and carries a simulated half-spread. Surfaced on every
# response so a reader can never mistake a simulated result for an observed one.
_FILL_SOURCE = "simulated_from_candles"
_SPREAD_IS_SIMULATED = True

# Whitelisted synthetic fixtures the UI may load to drive a submit. These are
# small, deterministic, in-code candle fixtures (NOT market data); they exist so
# the browser walkthrough can submit a 3-timeframe bundle without pasting candles.
_FIXTURES = {
    "uptrend_pullback_with_trigger": {
        "label": "Up-trend pullback with 15-minute trigger (both variants take)",
        "builder": _fixtures.uptrend_pullback_with_trigger,
    },
    "b_sidesteps_a_loser_via_invalidation": {
        "label": "B invalidated out of a loser A takes (non-zero disposition, B beats A)",
        "builder": _fixtures.b_sidesteps_a_loser_via_invalidation,
    },
}


class HtfPullbackStudySubmitSerializer(serializers.Serializer):
    bundle = serializers.DictField(allow_empty=False)
    idempotency_key = serializers.CharField(max_length=128)
    spec = serializers.DictField(required=False)


def study_dict(s: HtfPullbackStudy) -> dict:
    """Serialize a persisted study for the submission/result/reopen screens."""
    return {
        "id": s.pk,
        "owner_id": s.owner_id,
        "idempotency_key": s.idempotency_key,
        # The dedicated study runs synchronously; a persisted record is complete.
        "status": "completed",
        "symbol": s.symbol,
        "verdict": s.verdict,
        "summary_text": s.summary_text,
        "opportunities": s.opportunities,
        "sessions_covered": s.sessions_covered,
        "edge_per_opportunity_R": s.edge_per_opportunity_R,
        "variant_a": s.variant_a,
        "variant_b": s.variant_b,
        "cost_sensitivity": s.cost_sensitivity,
        "coverage_report": s.coverage_report,
        "tested_assumptions": s.tested_assumptions,
        "data_limitations": s.data_limitations,
        # Simulated-cost labels (invariant for this evaluator).
        "fill_source": _FILL_SOURCE,
        "spread_is_simulated": _SPREAD_IS_SIMULATED,
        # Identity / determinism anchors.
        "spec_digest": s.spec_digest,
        "input_digest": s.input_digest,
        "result_digest": s.result_digest,
        "calendar_id": s.calendar_id,
        "calendar_digest": s.calendar_digest,
        "evaluator_revision": s.evaluator_revision,
        # Exact {spec, bundle} preimage: lets a client recompute (reproduce) the run.
        "input_ref": s.input_ref,
        "created_at": s.created_at,
    }


class HtfPullbackStudySubmitView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = HtfPullbackStudySubmitSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data
        try:
            study = submit_study(
                request.user,
                spec=data.get("spec", {}) or {},
                bundle=data["bundle"],
                idempotency_key=data["idempotency_key"],
            )
        except PermissionDenied as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        except StudyConflict as exc:
            return Response({"detail": str(exc), "reason": "idempotency_conflict"},
                            status=status.HTTP_409_CONFLICT)
        except SealedWindowError as exc:
            # The sealed EURUSD forward window barrier is NOT swallowed by submit_study.
            # (str(exc) names only the published window boundary, consistent with the
            # generic lab view; it carries no secret.)
            return Response({"detail": str(exc), "reason": "sealed_window"},
                            status=status.HTTP_400_BAD_REQUEST)
        except StudyValidationError as exc:
            return Response({"detail": str(exc), "reason": "invalid_input"},
                            status=status.HTTP_400_BAD_REQUEST)
        except ValueError as exc:
            # Residual input error the service does not wrap (e.g. date_to <= date_from
            # from the window check); map to 400 rather than a 500.
            return Response({"detail": str(exc), "reason": "invalid_input"},
                            status=status.HTTP_400_BAD_REQUEST)
        return Response(study_dict(study), status=status.HTTP_201_CREATED)


class HtfPullbackStudyDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, study_id: int):
        try:
            study = get_study(request.user, study_id)
        except HtfPullbackStudy.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(study_dict(study))


class HtfPullbackStudyReproduceView(APIView):
    """Cold reproduction: recompute from the retained {spec, bundle} preimage and
    confirm the recomputed ``result_digest`` matches the stored one."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, study_id: int):
        try:
            study = get_study(request.user, study_id)
        except HtfPullbackStudy.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            # Replayed at the study's STORED revision, so an evaluator upgrade never changes a
            # saved result. A revision this build cannot reproduce is an EXPLICIT outcome, not a 500.
            result = reproduce(study)
        except UnsupportedEvaluatorRevision as exc:
            return Response({
                "id": study.pk,
                "reproduced": False,
                "reason": "unsupported_evaluator_revision",
                "detail": str(exc),
                "stored_evaluator_revision": study.evaluator_revision,
                "supported_evaluator_revisions": list(SUPPORTED_EVALUATOR_REVISIONS),
            })
        matches = result.result_digest == study.result_digest
        return Response({
            "id": study.pk,
            "reproduced": True,
            "stored_result_digest": study.result_digest,
            "recomputed_result_digest": result.result_digest,
            "matches": matches,
            "verdict": result.verdict,
            # The revision the record was produced at and faithfully replayed at.
            "evaluator_revision": result.evaluator_revision,
            "stored_evaluator_revision": study.evaluator_revision,
        })

    # A GET convenience so the reopen screen can reproduce without a body.
    def get(self, request, study_id: int):
        return self.post(request, study_id)


class HtfPullbackStudyFixturesView(APIView):
    """List the whitelisted SYNTHETIC fixtures the UI can submit. These are
    deterministic in-code candle bundles, not market data; they exist only so the
    authenticated test walkthrough can submit a 3-timeframe bundle."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            "synthetic": True,
            "note": "Deterministic in-code fixtures (not market data). Costs/fills are simulated.",
            "fixtures": [
                {"name": name, "label": meta["label"], "bundle": meta["builder"]()}
                for name, meta in _FIXTURES.items()
            ],
        })
