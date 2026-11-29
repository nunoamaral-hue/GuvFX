"""
Research Library — DRF views.

Authenticated, owner-scoped endpoints:
  * sources/            GET list / POST add a source I already have
  * sources/<id>/       GET a source
  * discover/           POST find sources online for a question (replaceable adapter)
  * propose/            POST turn a supported claim into a cited hypothesis
  * hypotheses/<id>/    GET a cited hypothesis
"""
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from research_library import services as svc
from research_library.models import CitedHypothesis, ResearchSource
from research_library.sealed_window import SealedWindowError
from research_library.search_adapter import AdapterNotConfigured, SearchUnavailable
from research_library.serializers import (
    AddSourceSerializer,
    DiscoverSerializer,
    ProposeSerializer,
)


class LibrarySourceListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = ResearchSource.objects.filter(owner=request.user)
        return Response([svc.source_dict(s) for s in qs])

    def post(self, request):
        serializer = AddSourceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        source = svc.add_source(request.user, **serializer.validated_data)
        return Response(svc.source_dict(source), status=status.HTTP_201_CREATED)


class LibrarySourceDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, source_id: int):
        try:
            source = svc._get_user_source(source_id, request.user)
        except ResearchSource.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        return Response(svc.source_dict(source))


class LibraryDiscoverView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = DiscoverSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            query, results, saved_ids = svc.run_discovery(
                request.user, data["question"], adapter_name=data["adapter_name"], save=data["save"]
            )
        except svc.RateLimitedError as exc:
            return Response(
                {"detail": str(exc), "reason": "rate_limited"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        except (AdapterNotConfigured, SearchUnavailable) as exc:
            # Clear, honest error when live search is unavailable (missing credential,
            # timeout, rate-limit or provider error). NEVER a fixture fallback.
            return Response(
                {"detail": str(exc), "reason": "live_search_unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {
                "query_id": query.pk,
                "adapter": query.adapter_name,
                "result_count": query.result_count,
                "results": results,
                "saved_source_ids": saved_ids,
            }
        )


class LibraryProposeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ProposeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            hyp = svc.propose_from_claim(
                request.user,
                data["claim"],
                symbol=data["symbol"],
                timeframe=data["timeframe"],
                available_data=data["available_data"],
                source_id=data["source_id"],
                citation=data["citation"],
                source_title=data["source_title"],
            )
        except ResearchSource.DoesNotExist:
            return Response({"detail": "Source not found."}, status=404)
        except SealedWindowError as exc:
            return Response({"detail": str(exc), "reason": "sealed_window"}, status=400)
        return Response(svc.hypothesis_dict(hyp), status=status.HTTP_201_CREATED)


class LibraryHypothesisDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, hyp_id: int):
        try:
            hyp = svc._get_user_hypothesis(hyp_id, request.user)
        except CitedHypothesis.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        return Response(svc.hypothesis_dict(hyp))
