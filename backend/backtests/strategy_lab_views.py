"""
Strategy Lab — DRF views.

Authenticated, owner-scoped endpoints for the end-to-end research workflow:
create/revise a specification, submit a duplicate-safe run, poll status, read
the result + verdict, and cancel.  All business logic lives in
``strategy_lab_services``; these views are thin HTTP adapters.
"""
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from backtests.models import StrategyLabJob, StrategyLabSpecification
from backtests import strategy_lab_services as svc
from backtests.strategy_lab import SealedWindowError, WindowTooLargeError
from backtests.strategy_lab_serializers import (
    LabRunSubmitSerializer,
    LabSpecificationCreateSerializer,
    LabSpecificationReviseSerializer,
)


class LabSpecCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LabSpecificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            spec = svc.create_specification(request.user, **serializer.validated_data)
        except SealedWindowError as exc:
            return Response({"detail": str(exc), "reason": "sealed_window"}, status=400)
        except WindowTooLargeError as exc:
            return Response({"detail": str(exc), "reason": "window_too_large"}, status=400)
        return Response(svc.spec_dict(spec), status=status.HTTP_201_CREATED)


class LabSpecDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, spec_id: int):
        try:
            spec = svc._get_user_spec(spec_id, request.user)
        except StrategyLabSpecification.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        return Response(svc.spec_dict(spec))


class LabSpecReviseView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, spec_id: int):
        serializer = LabSpecificationReviseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            spec = svc.revise_specification(spec_id, request.user, serializer.validated_data)
        except StrategyLabSpecification.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        except SealedWindowError as exc:
            return Response({"detail": str(exc), "reason": "sealed_window"}, status=400)
        except WindowTooLargeError as exc:
            return Response({"detail": str(exc), "reason": "window_too_large"}, status=400)
        return Response(svc.spec_dict(spec), status=status.HTTP_201_CREATED)


class LabRunSubmitView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LabRunSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            job, created = svc.submit_run(
                request.user,
                data["specification_id"],
                idempotency_key=data.get("idempotency_key") or None,
                time_budget_seconds=data.get("time_budget_seconds"),
                memory_budget_mb=data.get("memory_budget_mb"),
            )
        except StrategyLabSpecification.DoesNotExist:
            return Response({"detail": "Specification not found."}, status=404)
        except svc.QuotaExceededError as exc:
            return Response({"detail": str(exc), "reason": "quota_exceeded"}, status=429)
        except svc.OwnershipError as exc:
            return Response({"detail": str(exc)}, status=403)
        body = svc.job_status_dict(job)
        body["created"] = created
        return Response(body, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class LabRunStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, job_id: int):
        try:
            job = svc._get_user_job(job_id, request.user)
        except StrategyLabJob.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        return Response(svc.job_status_dict(job))


class LabRunResultView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, job_id: int):
        try:
            job = svc._get_user_job(job_id, request.user)
        except StrategyLabJob.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        return Response(
            {"job": svc.job_status_dict(job), "result": svc.result_dict(job)}
        )


class LabRunCancelView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, job_id: int):
        try:
            svc._get_user_job(job_id, request.user)
        except StrategyLabJob.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        try:
            job = svc.request_cancel(job_id, request.user)
        except svc.OwnershipError:
            return Response({"detail": "Not found."}, status=404)
        return Response(svc.job_status_dict(job))
