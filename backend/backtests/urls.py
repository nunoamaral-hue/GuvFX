from django.urls import path
from rest_framework.routers import DefaultRouter

from . import strategy_lab_views as lab
from .realised_fill_study_views import RealisedFillStudyDetailView, RealisedFillStudySubmitView
from .htf_pullback_study_views import (
    HtfPullbackStudyDetailView,
    HtfPullbackStudyFixturesView,
    HtfPullbackStudyReproduceView,
    HtfPullbackStudySubmitView,
)
from .views import (
    BacktestConfigViewSet,
    BacktestJobArtifactsView,
    BacktestJobResultsView,
    BacktestJobRunView,
    BacktestJobStatusView,
    BacktestOptimiseView,
    BacktestPromoteView,
    BacktestRegimeAnalysisView,
    BacktestRegimeFilterView,
    BacktestPortfolioResearchView,
    BacktestRecommendationsView,
    BacktestResearchMatrixView,
    BacktestRunViewSet,
    BacktestTemplateListView,
    ProcessPendingBacktestsView,
    PromotionCandidateReviewView,
    ExecutionCandidateStageView,
    ResearchKnowledgeBaseView,
    FeatureAttributionView,
    TradeIntelligenceView,
    TradeNarrativeView,
    StrategyFamiliesView,
    StrategyDefinitionsView,
    TraderProfilesView,
    MarketStateView,
    StrategySelectionView,
    WindowsBacktestRunView,
    WindowsBacktestStatusView,
    WindowsBacktestResultView,
)

router = DefaultRouter()
router.register("configs", BacktestConfigViewSet, basename="backtest-config")
router.register("runs", BacktestRunViewSet, basename="backtest-run")

urlpatterns = [
    # Packet B — B5: Canonical backtest API endpoints
    path(
        "run/",
        BacktestJobRunView.as_view(),
        name="backtest-job-run",
    ),
    path(
        "status/<int:job_id>/",
        BacktestJobStatusView.as_view(),
        name="backtest-status",
    ),
    path(
        "results/<int:job_id>/",
        BacktestJobResultsView.as_view(),
        name="backtest-results",
    ),
    path(
        "artifacts/<int:job_id>/",
        BacktestJobArtifactsView.as_view(),
        name="backtest-artifacts",
    ),
    # Packet B — B7: Promotion candidate endpoint
    path(
        "<int:execution_id>/promote/",
        BacktestPromoteView.as_view(),
        name="backtest-promote",
    ),
    # Packet C1: Promotion candidate review endpoint
    path(
        "candidates/<int:candidate_id>/review/",
        PromotionCandidateReviewView.as_view(),
        name="backtest-promotion-review",
    ),
    # Packet C2: Execution candidate staging endpoint
    path(
        "candidates/<int:candidate_id>/stage/",
        ExecutionCandidateStageView.as_view(),
        name="execution-candidate-stage",
    ),
    # Strategy templates
    path(
        "templates/",
        BacktestTemplateListView.as_view(),
        name="backtests-templates",
    ),
    # Parameter optimisation
    path(
        "optimise/",
        BacktestOptimiseView.as_view(),
        name="backtests-optimise",
    ),
    # Regime analysis
    path(
        "regime-analysis/",
        BacktestRegimeAnalysisView.as_view(),
        name="backtests-regime-analysis",
    ),
    # Regime-filtered backtest comparison
    path(
        "regime-filter/",
        BacktestRegimeFilterView.as_view(),
        name="backtests-regime-filter",
    ),
    # Multi-symbol research matrix
    path(
        "research-matrix/",
        BacktestResearchMatrixView.as_view(),
        name="backtests-research-matrix",
    ),
    # Portfolio research
    path(
        "portfolio-research/",
        BacktestPortfolioResearchView.as_view(),
        name="backtests-portfolio-research",
    ),
    # Research recommendations
    path(
        "research-recommendations/",
        BacktestRecommendationsView.as_view(),
        name="backtests-research-recommendations",
    ),
    # B14: Research Knowledge Base
    path(
        "research-knowledge/",
        ResearchKnowledgeBaseView.as_view(),
        name="backtests-research-knowledge",
    ),
    # B17: Feature Attribution
    path(
        "feature-attribution/",
        FeatureAttributionView.as_view(),
        name="backtests-feature-attribution",
    ),
    # B19: Trade Intelligence Record
    path(
        "trade-intelligence/",
        TradeIntelligenceView.as_view(),
        name="backtests-trade-intelligence",
    ),
    # B20: Trade Narrative / Explanation
    path(
        "trade-narrative/",
        TradeNarrativeView.as_view(),
        name="backtests-trade-narrative",
    ),
    # SI-1: Strategy Intelligence (taxonomy / market state / selection)
    path("strategy-families/", StrategyFamiliesView.as_view(), name="backtests-strategy-families"),
    path("strategy-definitions/", StrategyDefinitionsView.as_view(), name="backtests-strategy-definitions"),
    path("trader-profiles/", TraderProfilesView.as_view(), name="backtests-trader-profiles"),
    path("market-state/", MarketStateView.as_view(), name="backtests-market-state"),
    path("strategy-selection/", StrategySelectionView.as_view(), name="backtests-strategy-selection"),
    # Strategy Lab — end-to-end research workflow
    path("lab/specs/", lab.LabSpecCreateView.as_view(), name="lab-spec-create"),
    path("lab/specs/<int:spec_id>/", lab.LabSpecDetailView.as_view(), name="lab-spec-detail"),
    path("lab/specs/<int:spec_id>/revise/", lab.LabSpecReviseView.as_view(), name="lab-spec-revise"),
    path("lab/runs/", lab.LabRunSubmitView.as_view(), name="lab-run-submit"),
    path("lab/runs/<int:job_id>/status/", lab.LabRunStatusView.as_view(), name="lab-run-status"),
    path("lab/runs/<int:job_id>/result/", lab.LabRunResultView.as_view(), name="lab-run-result"),
    path("lab/runs/<int:job_id>/cancel/", lab.LabRunCancelView.as_view(), name="lab-run-cancel"),
    # Process pending runs
    path(
        "process-pending/",
        ProcessPendingBacktestsView.as_view(),
        name="backtests-process-pending",
    ),
    # Windows Agent backtest endpoints
    path(
        "windows/run/",
        WindowsBacktestRunView.as_view(),
        name="windows-backtest-run",
    ),
    path(
        "windows/status/",
        WindowsBacktestStatusView.as_view(),
        name="windows-backtest-status",
    ),
    path(
        "windows/result/",
        WindowsBacktestResultView.as_view(),
        name="windows-backtest-result",
    ),
    # Durable realised-fill Study API (GuvFX-TIM, ADR-0139).
    path(
        "realised-fill-studies/",
        RealisedFillStudySubmitView.as_view(),
        name="realised-fill-study-submit",
    ),
    path(
        "realised-fill-studies/<int:study_id>/",
        RealisedFillStudyDetailView.as_view(),
        name="realised-fill-study-detail",
    ),
    # Durable HTF-pullback Study API (GuvFX-TIM, ADR-0144 follow-up).
    path(
        "htf-pullback-studies/",
        HtfPullbackStudySubmitView.as_view(),
        name="htf-pullback-study-submit",
    ),
    path(
        "htf-pullback-studies/fixtures/",
        HtfPullbackStudyFixturesView.as_view(),
        name="htf-pullback-study-fixtures",
    ),
    path(
        "htf-pullback-studies/<int:study_id>/",
        HtfPullbackStudyDetailView.as_view(),
        name="htf-pullback-study-detail",
    ),
    path(
        "htf-pullback-studies/<int:study_id>/reproduce/",
        HtfPullbackStudyReproduceView.as_view(),
        name="htf-pullback-study-reproduce",
    ),
]

urlpatterns += router.urls