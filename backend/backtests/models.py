from django.conf import settings
from django.db import models

from strategies.models import Strategy
from trading.models import TradingAccount


class BacktestConfig(models.Model):
    """
    A saved backtest configuration for a given strategy.

    This defines WHAT to backtest (strategy, symbol, timeframe, date range, etc.).
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="backtest_configs",
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    strategy = models.ForeignKey(
        Strategy,
        on_delete=models.CASCADE,
        related_name="backtest_configs",
    )

    # Optional: tie config to a specific account environment (spread, leverage, etc.)
    reference_account = models.ForeignKey(
        TradingAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="backtest_configs",
        help_text="Optional account to use as reference for conditions (e.g. spread, leverage).",
    )

    symbol = models.CharField(max_length=32, help_text="Primary symbol for the backtest.")
    timeframe = models.CharField(max_length=20, help_text="Timeframe (e.g. H1, H4, D1).")

    date_from = models.DateField()
    date_to = models.DateField()

    initial_balance = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=10000,
        help_text="Starting balance for the backtest.",
    )
    risk_per_trade_pct = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Risk % per trade override (if null, use strategy default).",
    )

    slippage_points = models.IntegerField(
        null=True,
        blank=True,
        help_text="Optional slippage assumption in points.",
    )
    commission_per_lot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Commission per lot (if any).",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.owner} | {self.name}"
    

class BacktestRun(models.Model):
    """
    A single execution (or requested execution) of a BacktestConfig.

    Later, a worker/engine will update status, metrics, and possibly attach logs/results.
    """

    STATUS_PENDING = "PENDING"
    STATUS_RUNNING = "RUNNING"
    STATUS_COMPLETED = "COMPLETED"
    STATUS_FAILED = "FAILED"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_RUNNING, "Running"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_FAILED, "Failed"),
    ]

    config = models.ForeignKey(
        BacktestConfig,
        on_delete=models.CASCADE,
        related_name="runs",
    )

    # Snapshot some key params, in case config changes later
    symbol = models.CharField(max_length=32)
    timeframe = models.CharField(max_length=20)
    date_from = models.DateField()
    date_to = models.DateField()
    initial_balance = models.DecimalField(max_digits=20, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    error_message = models.TextField(blank=True)

    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    # Generic JSON metrics to keep it flexible: equity curve, stats, etc.
    metrics = models.JSONField(
        null=True,
        blank=True,
        help_text="Summary stats (e.g. total return, max DD, win rate, etc.)",
    )
    equity_curve = models.JSONField(
        null=True,
        blank=True,
        help_text="Optional equity curve data points.",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"BacktestRun #{self.id} | {self.config.name} | {self.status}"


class WindowsBacktestJob(models.Model):
    """
    Persists Windows agent backtest job metadata, status, and results.

    Created when backend calls POST /mt5/backtest/run on the Windows agent.
    Updated when polling status/result endpoints.
    """

    STATE_QUEUED = "queued"
    STATE_RUNNING = "running"
    STATE_COMPLETED = "completed"
    STATE_FAILED = "failed"

    STATE_CHOICES = [
        (STATE_QUEUED, "Queued"),
        (STATE_RUNNING, "Running"),
        (STATE_COMPLETED, "Completed"),
        (STATE_FAILED, "Failed"),
    ]

    job_id = models.CharField(
        max_length=64,
        unique=True,
        db_index=True,
        help_text="Unique job ID returned by the Windows agent.",
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="windows_backtest_jobs",
    )

    strategy = models.ForeignKey(
        Strategy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="windows_backtest_jobs",
    )

    account = models.ForeignKey(
        TradingAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="windows_backtest_jobs",
    )

    # Request parameters sent to agent
    username = models.CharField(max_length=128, help_text="Windows username for MT5 instance.")
    datadir = models.CharField(max_length=512, blank=True, help_text="MT5 data directory path.")
    symbol = models.CharField(max_length=32, help_text="Symbol to backtest.")
    timeframe = models.CharField(max_length=20, help_text="Timeframe (e.g. H1, H4, D1).")
    date_from = models.DateField(help_text="Backtest start date.")
    date_to = models.DateField(help_text="Backtest end date.")
    deposit = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        help_text="Initial deposit for backtest.",
    )
    leverage = models.IntegerField(help_text="Leverage setting (e.g. 100).")
    mode = models.CharField(
        max_length=32,
        default="real_ticks",
        help_text="Backtest mode (e.g. real_ticks, 1_minute_ohlc).",
    )

    # Job state
    state = models.CharField(
        max_length=20,
        choices=STATE_CHOICES,
        default=STATE_QUEUED,
    )

    # Raw JSON responses from agent
    status_json = models.JSONField(
        null=True,
        blank=True,
        help_text="Latest status response from Windows agent.",
    )
    result_json = models.JSONField(
        null=True,
        blank=True,
        help_text="Final result response from Windows agent.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"WindowsBacktestJob {self.job_id} | {self.owner} | {self.state}"


# =========================================================================
# Packet B — B1: Canonical Backtesting Domain Models
# =========================================================================
#
# New models below coexist with the existing BacktestConfig/BacktestRun/
# WindowsBacktestJob above.  The B1 models represent the formal, pipeline-
# oriented backtesting subsystem.
#
# Naming note: The B1 canonical execution model is "BacktestExecution"
# per Program Director naming decision.  The existing legacy BacktestRun
# (which references BacktestConfig) remains unchanged.
# =========================================================================


class BacktestStatus(models.TextChoices):
    """
    Canonical status values for BacktestJob and BacktestExecution.

    Used by both models via ``choices=BacktestStatus.choices``.
    """

    QUEUED = "queued", "Queued"
    RUNNING = "running", "Running"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"


class BacktestJob(models.Model):
    """
    A formal backtest job request.

    Represents a user's request to execute a backtest of a strategy
    over a specific symbol/timeframe/date range with given parameters.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="backtest_jobs",
    )
    strategy = models.ForeignKey(
        Strategy,
        on_delete=models.CASCADE,
        related_name="backtest_jobs",
    )

    symbol = models.CharField(max_length=32, help_text="Symbol to backtest (e.g. EURUSD).")
    timeframe = models.CharField(max_length=20, help_text="Timeframe (e.g. H1, H4, D1).")
    start_date = models.DateField(help_text="Backtest start date.")
    end_date = models.DateField(help_text="Backtest end date.")

    parameter_set = models.JSONField(
        default=dict,
        blank=True,
        help_text="Strategy parameter overrides for this job (JSON).",
    )
    data_source = models.CharField(
        max_length=100,
        blank=True,
        default="",
        help_text="Data source identifier (e.g. broker tick data, synthetic).",
    )

    status = models.CharField(
        max_length=20,
        choices=BacktestStatus.choices,
        default=BacktestStatus.QUEUED,
        db_index=True,
    )

    requested_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the job was first requested.",
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When a worker began processing the job.",
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the job finished (success or failure).",
    )

    worker_id = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Identifier of the worker that claimed the job.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"], name="bt_job_user_status_idx"),
            models.Index(fields=["-requested_at"], name="bt_job_requested_idx"),
        ]

    def __str__(self) -> str:
        return f"BacktestJob #{self.pk} | {self.user_id} | {self.strategy_id} | {self.status}"


class BacktestExecution(models.Model):
    """
    A single execution run within a BacktestJob.

    One job may produce multiple executions (e.g. parameter sweeps, retries).
    Each execution tracks its own status, worker, timing, and log location.
    """

    backtest_job = models.ForeignKey(
        BacktestJob,
        on_delete=models.CASCADE,
        related_name="executions",
    )

    run_identifier = models.CharField(
        max_length=255,
        unique=True,
        db_index=True,
        help_text="Unique identifier for this run (e.g. UUID or slug).",
    )

    status = models.CharField(
        max_length=20,
        choices=BacktestStatus.choices,
        default=BacktestStatus.QUEUED,
        db_index=True,
    )

    worker_hostname = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Hostname of the worker executing this run.",
    )

    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    duration_seconds = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        null=True,
        blank=True,
        help_text="Wall-clock duration of the run in seconds.",
    )

    log_path = models.CharField(
        max_length=1024,
        blank=True,
        default="",
        help_text="Path or URI to the run's log output.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["backtest_job", "status"], name="bt_exec_job_status_idx"),
        ]

    def __str__(self) -> str:
        return f"BacktestExecution {self.run_identifier} | {self.status}"


# ── BacktestArtifact immutability infrastructure ──


class BacktestArtifactQuerySet(models.QuerySet):
    """QuerySet that blocks bulk update and delete to enforce immutability."""

    def update(self, **kwargs):
        raise ValueError("BacktestArtifact records are immutable and cannot be updated.")

    def delete(self):
        raise ValueError("BacktestArtifact records are immutable and cannot be deleted.")


class BacktestArtifactManager(models.Manager):
    def get_queryset(self):
        return BacktestArtifactQuerySet(self.model, using=self._db)


class BacktestArtifact(models.Model):
    """
    An immutable output artifact produced by a BacktestExecution.

    Artifacts are append-only: once created they cannot be updated or
    deleted.  This follows the same immutability pattern as core.AuditEvent.

    Examples: equity curve CSV, trade log, HTML report, screenshot.
    """

    objects = BacktestArtifactManager()

    execution = models.ForeignKey(
        BacktestExecution,
        on_delete=models.CASCADE,
        related_name="artifacts",
    )

    artifact_type = models.CharField(
        max_length=100,
        help_text="Type of artifact (e.g. equity_curve, trade_log, html_report).",
    )
    file_path = models.CharField(
        max_length=1024,
        help_text="Path or URI to the stored artifact file.",
    )
    file_size = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="File size in bytes.",
    )
    checksum = models.CharField(
        max_length=128,
        blank=True,
        default="",
        help_text="Integrity checksum (e.g. SHA-256 hex digest).",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["execution", "artifact_type"], name="bt_artifact_exec_type_idx"),
        ]

    def __str__(self) -> str:
        return f"BacktestArtifact #{self.pk} | {self.artifact_type} | exec={self.execution_id}"

    def save(self, *args, **kwargs):
        # Append-only: block updates to existing records
        if self.pk and BacktestArtifact.objects.filter(pk=self.pk).exists():
            raise ValueError("BacktestArtifact records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("BacktestArtifact records are immutable and cannot be deleted.")


class ReviewStatus(models.TextChoices):
    """
    Review lifecycle states for PromotionCandidate.

    Research-only: marks whether a backtest execution has been reviewed
    for promotion candidacy.  Does not imply deployment.
    """

    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    REJECTED = "rejected", "Rejected"


class PromotionCandidate(models.Model):
    """
    Marks a BacktestExecution as a research promotion candidate.

    This is metadata-only — it does NOT trigger strategy deployment,
    modify execution infrastructure, or alter worker behaviour.
    One candidate record per execution (OneToOneField).
    """

    backtest_execution = models.OneToOneField(
        BacktestExecution,
        on_delete=models.CASCADE,
        related_name="promotion_candidate",
    )

    review_status = models.CharField(
        max_length=20,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING,
        db_index=True,
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_promotions",
        help_text="User who reviewed this candidate.",
    )
    review_notes = models.TextField(
        blank=True,
        default="",
        help_text="Reviewer notes or rationale.",
    )
    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the review decision was made.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return (
            f"PromotionCandidate #{self.pk} | "
            f"exec={self.backtest_execution_id} | {self.review_status}"
        )


class ExecutionCandidate(models.Model):
    """
    Records that an approved PromotionCandidate has been staged for
    potential future execution consideration.

    This is metadata-only — it does NOT create ExecutionJobs,
    reference TerminalNodes, trigger workers, or modify the
    execution pipeline in any way.

    One record per PromotionCandidate (OneToOneField).
    """

    promotion_candidate = models.OneToOneField(
        PromotionCandidate,
        on_delete=models.CASCADE,
        related_name="execution_candidate",
    )
    created_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_execution_candidates",
        help_text="Admin user who staged this candidate.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return (
            f"ExecutionCandidate #{self.pk} | "
            f"promo={self.promotion_candidate_id}"
        )


class ResearchObservation(models.Model):
    """
    A single research observation from the Research Knowledge Base.

    Each time Strategy Lab, Research Matrix, or any research endpoint runs
    a backtest for a (symbol, template, timeframe) combination, the result
    is recorded here.  Multiple observations accumulate over time, enabling
    long-term confidence tracking.

    Research Mode only — no live execution side effects.
    """

    symbol = models.CharField(max_length=32, db_index=True)
    template = models.CharField(max_length=64, db_index=True)
    timeframe = models.CharField(max_length=20, db_index=True)
    parameters = models.JSONField(
        default=dict,
        blank=True,
        help_text="Strategy parameters used for this observation.",
    )

    # Core metrics
    research_score = models.IntegerField(
        default=0,
        help_text="Composite research score (0-100).",
    )
    robustness_label = models.CharField(
        max_length=20,
        blank=True,
        default="",
        help_text="STRONG / PROMISING / WATCHLIST / WEAK",
    )
    profit_factor = models.FloatField(default=0.0)
    max_drawdown = models.FloatField(default=0.0, help_text="Max drawdown as pct.")
    net_profit = models.FloatField(default=0.0)
    total_return_pct = models.FloatField(default=0.0)
    win_rate = models.FloatField(default=0.0)
    total_trades = models.IntegerField(default=0)
    expectancy = models.FloatField(default=0.0)

    # Regime context
    regime_at_observation = models.CharField(
        max_length=20,
        blank=True,
        default="",
        help_text="Market regime at observation time (BULL/BEAR/SIDEWAYS).",
    )

    # Walk-forward (if available)
    walk_forward_degradation = models.FloatField(
        null=True,
        blank=True,
        help_text="Walk-forward degradation pct (null if not run).",
    )
    walk_forward_robust = models.BooleanField(
        null=True,
        blank=True,
        help_text="Walk-forward robustness flag.",
    )

    # Data quality
    bar_count = models.IntegerField(default=0)
    data_quality_status = models.CharField(max_length=20, blank=True, default="OK")

    # B16 — Feature framework: normalised market context at observation time
    feature_context = models.JSONField(
        default=dict,
        blank=True,
        help_text="Full normalised market-context feature dict (trend/volatility/session/structure/normalisation).",
    )
    trend_state = models.CharField(max_length=24, blank=True, default="", db_index=True)
    volatility_state = models.CharField(max_length=24, blank=True, default="", db_index=True)
    session_bucket = models.CharField(max_length=24, blank=True, default="")
    breakout_state = models.CharField(max_length=24, blank=True, default="")
    position_size_warning = models.BooleanField(
        default=False,
        db_index=True,
        help_text="True if result may need position-size normalization before comparison.",
    )

    # B16.5 — Economic event context (factual metadata only; no NLP/sentiment/ML)
    news_impact = models.CharField(
        max_length=12, blank=True, default="NONE", db_index=True,
        help_text="Nearest relevant event impact: NONE/LOW/MEDIUM/HIGH.",
    )
    news_type = models.CharField(max_length=40, blank=True, default="")
    news_currency = models.CharField(max_length=8, blank=True, default="")
    event_relevance = models.CharField(
        max_length=12, blank=True, default="NONE", db_index=True,
        help_text="Event relevance to this symbol: NONE/LOW/MEDIUM/HIGH.",
    )
    minutes_to_event = models.IntegerField(
        null=True, blank=True,
        help_text="Minutes to the nearest relevant upcoming event (null if none).",
    )

    # B18 — Trade Quality Framework (decision quality, not profitability)
    quality_score = models.IntegerField(
        null=True, blank=True, db_index=True,
        help_text="Overall trade-quality score (0-100); null if not scored.",
    )
    quality_label = models.CharField(
        max_length=16, blank=True, default="",
        help_text="Elite / Excellent / Good / Acceptable / Weak.",
    )
    quality_buckets = models.JSONField(
        default=dict, blank=True,
        help_text="Per-bucket quality scores (market_selection/context/macro/entry/risk/management/discipline).",
    )

    # Source tracking
    source = models.CharField(
        max_length=40,
        default="strategy_lab",
        help_text="Which endpoint created this: strategy_lab, research_matrix, optimise, etc.",
    )

    observed_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-observed_at"]
        indexes = [
            models.Index(
                fields=["symbol", "template", "timeframe"],
                name="ro_sym_tmpl_tf_idx",
            ),
            models.Index(
                fields=["research_score"],
                name="ro_score_idx",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"ResearchObservation {self.symbol}/{self.template}/{self.timeframe} "
            f"score={self.research_score} @ {self.observed_at}"
        )


class BacktestSummary(models.Model):
    """
    Aggregated performance summary for a BacktestExecution.

    Stores the canonical performance metrics produced by the
    backtesting engine after an execution completes.
    """

    execution = models.OneToOneField(
        BacktestExecution,
        on_delete=models.CASCADE,
        related_name="summary",
    )

    total_trades = models.IntegerField(
        default=0,
        help_text="Total number of trades executed.",
    )
    win_rate = models.DecimalField(
        max_digits=7,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Win rate as a decimal (e.g. 0.5500 = 55%).",
    )
    profit_factor = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Gross profit / gross loss.",
    )
    max_drawdown = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Maximum drawdown as a decimal (e.g. 0.1200 = 12%).",
    )
    sharpe_ratio = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Annualized Sharpe ratio.",
    )
    expectancy = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        null=True,
        blank=True,
        help_text="Expected value per trade in account currency.",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return (
            f"BacktestSummary | exec={self.execution_id} | "
            f"trades={self.total_trades} | wr={self.win_rate}"
        )


# =========================================================================
# Strategy Lab — end-to-end research workflow (GFX-TIM Strategy Lab)
# =========================================================================
#
# A persisted, authenticated hypothesis -> editable test specification ->
# durable queued research run -> deterministic verdict.  Extends the
# backtests app and REUSES the BacktestStatus enum plus the atomic-claim
# worker pattern; grafts on the lease-based restart recovery from
# execution.ExecutionJob.
#
# Governance invariants (enforced in code, not just documented):
#  * The deterministic evaluator OWNS the verdict.  No language model
#    places, sizes, or approves anything; any NL summary is derived from
#    recorded evidence only.
#  * The sealed EURUSD prospective forward window is excluded BY
#    CONSTRUCTION from every specification and run — see
#    backtests.strategy_lab.assert_window_excludes_sealed_forward().
#  * Research workers have NO broker-order authority.
# =========================================================================


class LabVerdict(models.TextChoices):
    """Verdict computed by the deterministic Strategy Lab evaluator."""

    EVIDENCE_OF_EDGE = "evidence_of_edge", "Evidence of edge"
    NO_EDGE_DEMONSTRATED = "no_edge_demonstrated", "No edge demonstrated"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence", "Insufficient evidence"


class LabSpecOrigin(models.TextChoices):
    """Where a specification's hypothesis came from."""

    USER_IDEA = "user_idea", "User idea"
    DASHBOARD_SUGGESTION = "dashboard_suggestion", "Dashboard suggestion"
    LIBRARY = "library", "Research library"


class StrategyLabSpecification(models.Model):
    """
    An editable, versioned test specification for a Strategy Lab experiment.

    Captures a stated, falsifiable hypothesis plus the full test design
    (instrument, timeframe, frozen rule family, entry/exit rules, holding
    period, pinned historical dataset window, costs, baseline, parameter
    limits, success criteria).  A parameter edit creates a NEW version with
    an immutable lineage via revise_specification(); the prior version is
    retained unchanged.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="strategy_lab_specs",
    )
    title = models.CharField(max_length=160)

    # Hypothesis provenance
    origin = models.CharField(
        max_length=32,
        choices=LabSpecOrigin.choices,
        default=LabSpecOrigin.USER_IDEA,
    )
    hypothesis_text = models.TextField(
        blank=True,
        default="",
        help_text="The stated, falsifiable hypothesis / idea in free text.",
    )
    citation = models.JSONField(
        default=dict,
        blank=True,
        help_text="Reserved for Research Library provenance (source/title/page). Empty for user ideas.",
    )

    # Test design
    symbol = models.CharField(max_length=32)
    timeframe = models.CharField(max_length=20)
    template = models.CharField(
        max_length=64,
        help_text="Frozen rule family the evaluator applies (e.g. mean_reversion, momentum, no_change).",
    )
    entry_rule = models.TextField(blank=True, default="")
    exit_rule = models.TextField(blank=True, default="")
    holding_period_bars = models.PositiveIntegerField(default=1)
    parameters = models.JSONField(default=dict, blank=True)
    parameter_limits = models.JSONField(default=dict, blank=True)

    # Pinned dataset window (historical; MUST precede the sealed forward window)
    dataset_ref = models.CharField(
        max_length=128,
        help_text="Pinned dataset identifier (approved series or deterministic fixture).",
    )
    date_from = models.DateField()
    date_to = models.DateField(
        help_text="Exclusive upper bound of the historical test window.",
    )

    # Economics + comparison + decision gates
    costs = models.JSONField(default=dict, blank=True)
    baseline = models.CharField(
        max_length=40,
        default="no_change",
        help_text="Trivial baseline to beat (no_change / majority / buy_and_hold).",
    )
    success_criteria = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Decision gates: edge_margin_pp, require_cost_aware_pnl_positive, "
            "min_sample, min_trading_days."
        ),
    )

    # Versioning (edit -> new version)
    version = models.PositiveIntegerField(default=1)
    previous_version = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revisions",
    )
    pinned_evaluator_revision = models.CharField(max_length=64, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "symbol", "timeframe"], name="lab_spec_owner_sym_idx"),
        ]

    def __str__(self) -> str:
        return (
            f"StrategyLabSpec #{self.pk} v{self.version} | "
            f"{self.owner_id} | {self.symbol}/{self.timeframe}"
        )


class StrategyLabJob(models.Model):
    """
    A durable, owner-scoped research run of a StrategyLabSpecification.

    Mirrors the backtests atomic-claim queue pattern and grafts on the
    lease-based restart recovery from execution.ExecutionJob.  A single
    DB-backed queue is drained by one bounded worker
    (run_strategy_lab_worker).  No external broker / Celery / Redis / K8s.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="strategy_lab_jobs",
    )
    specification = models.ForeignKey(
        StrategyLabSpecification,
        on_delete=models.CASCADE,
        related_name="jobs",
    )

    idempotency_key = models.CharField(
        max_length=128,
        help_text="Duplicate-safe submission key (per owner): re-submitting the same key returns the same job.",
    )

    status = models.CharField(
        max_length=20,
        choices=BacktestStatus.choices,
        default=BacktestStatus.QUEUED,
        db_index=True,
    )

    # Pins frozen at submit
    pinned_evaluator_revision = models.CharField(max_length=64, blank=True, default="")
    pinned_dataset_ref = models.CharField(max_length=128, blank=True, default="")

    # Explicit resource budgets (soft-enforced by the worker)
    time_budget_seconds = models.PositiveIntegerField(default=120)
    memory_budget_mb = models.PositiveIntegerField(default=1024)

    # Worker-claim + lease-based restart recovery
    worker_id = models.CharField(max_length=255, blank=True, default="")
    lease_expires_at = models.DateTimeField(null=True, blank=True)
    recovered = models.BooleanField(default=False)
    recovery_reason = models.TextField(blank=True, default="")
    attempt_count = models.PositiveIntegerField(default=0)
    cancel_requested = models.BooleanField(default=False)
    failure_reason = models.CharField(max_length=64, blank=True, default="")

    requested_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "status"], name="lab_job_owner_status_idx"),
            models.Index(fields=["status", "created_at"], name="lab_job_status_created_idx"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "idempotency_key"], name="lab_job_owner_idem_uniq"
            ),
        ]

    def __str__(self) -> str:
        return f"StrategyLabJob #{self.pk} | {self.owner_id} | {self.status}"


class StrategyLabResultQuerySet(models.QuerySet):
    """QuerySet that blocks bulk update/delete to enforce immutability."""

    def update(self, **kwargs):
        raise ValueError("StrategyLabResult records are immutable and cannot be updated.")

    def delete(self):
        raise ValueError("StrategyLabResult records are immutable and cannot be deleted.")


class StrategyLabResultManager(models.Manager):
    def get_queryset(self):
        return StrategyLabResultQuerySet(self.model, using=self._db)


class StrategyLabResult(models.Model):
    """
    Immutable result + verdict for a StrategyLabJob.

    The deterministic evaluator writes this exactly once; it is append-only
    (same immutability pattern as BacktestArtifact).  The verdict is computed
    by the evaluator from recorded evidence only.
    """

    objects = StrategyLabResultManager()

    job = models.OneToOneField(
        StrategyLabJob,
        on_delete=models.CASCADE,
        related_name="result",
    )

    verdict = models.CharField(max_length=32, choices=LabVerdict.choices)

    net_expectancy_after_costs = models.FloatField(default=0.0)
    uncertainty = models.FloatField(
        default=0.0,
        help_text="Standard error of the per-bar cost-aware return.",
    )
    max_drawdown = models.FloatField(default=0.0)
    trade_count = models.IntegerField(default=0)

    baseline_label = models.CharField(max_length=40, blank=True, default="")
    accuracy = models.FloatField(default=0.0)
    baseline_accuracy = models.FloatField(default=0.0)
    edge_vs_baseline_pp = models.FloatField(default=0.0)
    cost_aware_pnl = models.FloatField(default=0.0)

    cost_sensitivity = models.JSONField(default=dict, blank=True)
    tested_assumptions = models.JSONField(default=list, blank=True)
    data_limitations = models.JSONField(default=list, blank=True)

    sample_bars = models.IntegerField(default=0)
    trading_days = models.IntegerField(default=0)

    evaluator_revision = models.CharField(max_length=64, blank=True, default="")
    result_digest = models.CharField(max_length=64, blank=True, default="")
    summary_text = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"StrategyLabResult job={self.job_id} | {self.verdict}"

    def save(self, *args, **kwargs):
        # Append-only: block updates to existing records
        if self.pk and StrategyLabResult.objects.filter(pk=self.pk).exists():
            raise ValueError("StrategyLabResult records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("StrategyLabResult records are immutable and cannot be deleted.")

class RealisedFillStudy(models.Model):
    """Durable, owner-scoped realised-fill study (GuvFX-TIM, ADR-0139).

    Immutable record of a realised-fill research run: the input's immutable
    reference (``input_digest``), the canonical ledger digest, the accounting
    convention and evaluator version, per-event provenance, and the four metrics.
    Submission is retry-safe per owner via ``(owner, idempotency_key)``: the same
    request returns the same study; the same key with a different input is a
    conflict (enforced in the service). All money/ratio metrics are Decimal.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="realised_fill_studies"
    )
    idempotency_key = models.CharField(max_length=128)
    input_digest = models.CharField(max_length=64, help_text="sha256 of the canonical fills input (immutable ref).")
    ledger_digest = models.CharField(max_length=64)
    accounting_convention = models.CharField(max_length=64, default="realised_only_wac_v1")
    evaluator_version = models.CharField(max_length=64, blank=True, default="")

    symbol = models.CharField(max_length=32, default="EURUSD")
    currency = models.CharField(max_length=8, default="USD")
    start_equity = models.DecimalField(max_digits=24, decimal_places=5)
    observation_count = models.IntegerField(default=0)

    # The four metrics (Decimal; rounded at display, stored exact).
    realised_pnl = models.DecimalField(max_digits=24, decimal_places=5)
    final_equity = models.DecimalField(max_digits=24, decimal_places=5)
    net_return = models.DecimalField(max_digits=18, decimal_places=12, help_text="Fraction; percent = *100.")
    max_drawdown = models.DecimalField(max_digits=24, decimal_places=5)

    provenance = models.JSONField(default=list, blank=True, help_text="Per-event order/fill ids.")
    # The exact digest PREIMAGE ({fills, start_equity, symbol, currency}) the input_digest is
    # taken over, retained verbatim so the study can be REPRODUCED — a cold reader resolves this
    # reference and recomputes the ledger digest + metrics (not a mere copy-verify against the
    # digest). Owner-scoped (this row); size-bounded at submit (MAX_FILLS). The scalar columns
    # above are for display/indexing; the DecimalField re-quantises start_equity, so the raw
    # string lives here to keep the digest and ledger byte-reproducible.
    input_ref = models.JSONField(default=dict, blank=True, help_text="Exact digest preimage; resolves the immutable input reference.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "idempotency_key"], name="rfs_owner_idem_uniq"),
        ]
        indexes = [models.Index(fields=["owner", "created_at"], name="rfs_owner_created_idx")]

    def __str__(self) -> str:
        return f"RealisedFillStudy #{self.pk} | owner={self.owner_id} | key={self.idempotency_key}"

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("RealisedFillStudy records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("RealisedFillStudy records are immutable and cannot be deleted.")


class HtfPullbackStudy(models.Model):
    """Durable, owner-scoped XAUUSD HTF-pullback study (GuvFX-TIM, ADR-0144).

    Immutable record of one run of the frozen "does a 15-minute confirmation
    improve entry on 4-hour XAUUSD pullback opportunities?" study. Stores the
    frozen spec digest, the candle-bundle input digest, the result digest and
    verdict, both entry variants' metrics, the paired per-opportunity edge, cost
    sensitivity, the coverage report, and the EXACT ``input_ref`` preimage
    ({spec, bundle}) retained verbatim so a cold reader can REPRODUCE the run
    (recompute, not merely copy-verify). Retry-safe per owner via
    (owner, idempotency_key): the same request returns the same study; the same
    key with a DIFFERENT input is a conflict (enforced in the service). PnL is in
    R-multiples; simulated spreads/fills are labelled in the stored metrics.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="htf_pullback_studies"
    )
    idempotency_key = models.CharField(max_length=128)
    symbol = models.CharField(max_length=32, default="XAUUSD")

    verdict = models.CharField(max_length=32, choices=LabVerdict.choices)
    spec_digest = models.CharField(max_length=64)
    input_digest = models.CharField(max_length=64, help_text="sha256 of the canonical candle bundle (immutable ref).")
    result_digest = models.CharField(max_length=64)
    calendar_id = models.CharField(max_length=64, default="")
    calendar_digest = models.CharField(max_length=64, default="")
    evaluator_revision = models.CharField(max_length=64, blank=True, default="")

    opportunities = models.IntegerField(default=0)
    sessions_covered = models.IntegerField(default=0)
    edge_per_opportunity_R = models.FloatField(default=0.0)

    variant_a = models.JSONField(default=dict, blank=True)
    variant_b = models.JSONField(default=dict, blank=True)
    cost_sensitivity = models.JSONField(default=dict, blank=True)
    tested_assumptions = models.JSONField(default=list, blank=True)
    data_limitations = models.JSONField(default=list, blank=True)
    coverage_report = models.JSONField(default=dict, blank=True)
    summary_text = models.TextField(blank=True, default="")

    # The exact digest preimage ({spec, bundle}) the input_digest is taken over,
    # retained verbatim so the study can be REPRODUCED (recomputed) from a cold read.
    input_ref = models.JSONField(default=dict, blank=True, help_text="Exact {spec, bundle} preimage; resolves the immutable input reference.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["owner", "idempotency_key"], name="hps_owner_idem_uniq"),
        ]
        indexes = [models.Index(fields=["owner", "created_at"], name="hps_owner_created_idx")]

    def __str__(self) -> str:
        return f"HtfPullbackStudy #{self.pk} | owner={self.owner_id} | {self.verdict}"

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("HtfPullbackStudy records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("HtfPullbackStudy records are immutable and cannot be deleted.")
