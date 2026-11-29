from django.conf import settings
import uuid
from django.db import models
from django.db.models import Q


class BrokerServer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    broker_display_name = models.CharField(max_length=120)
    server_name = models.CharField(max_length=160, unique=True)

    DEMO = "demo"
    LIVE = "live"
    ENV_CHOICES = [
        (DEMO, "Demo"),
        (LIVE, "Live"),
    ]
    environment = models.CharField(max_length=10, choices=ENV_CHOICES, default=DEMO)

    # How ``environment`` was established (governance, 2026-10-12). It must NOT come from the first registering
    # account's account_type (that was the poisoning defect). CATALOGUE = mirrors a verified BrokerServerCatalogue
    # entry (authoritative); OPERATOR = set by a governed operator correction; INFERRED = legacy rows whose
    # environment predates this governance and is NOT verified (kept as-is for backward compatibility, never trusted
    # as authoritative). New rows are only ever created from a verified source (CATALOGUE).
    CATALOGUE = "catalogue"
    OPERATOR = "operator"
    INFERRED = "inferred"
    ENV_SOURCE_CHOICES = [(CATALOGUE, "Verified catalogue"), (OPERATOR, "Operator-corrected"),
                          (INFERRED, "Inferred (legacy, unverified)")]
    environment_source = models.CharField(max_length=12, choices=ENV_SOURCE_CHOICES, default=INFERRED)

    aliases = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    # Broker-server timezone policy for canonical UTC conversion of MT5 deal timestamps (deal.time is broker
    # SERVER wall-time, not UTC — proven 2026-09-28: open_time == created_at + broker offset). An IANA zone name
    # (e.g. "Europe/Bucharest") lets a DST-aware converter turn broker wall-time into true UTC across seasons —
    # NOT a fixed offset. DEFAULT BLANK / UNSET: until an operator sets an AUTHORITATIVE zone per server, no
    # conversion is applied and existing timestamps are preserved (data.md; packet B3/B5 — do not guess an offset,
    # do not rewrite history). See analytics/broker_time.py and `measure_broker_offset`.
    server_timezone = models.CharField(
        max_length=64, blank=True, default="",
        help_text="IANA timezone of the broker trading server (e.g. Europe/Bucharest). Blank = unset/unverified; "
                  "no timestamp conversion is applied until set.")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["broker_display_name", "server_name"]

    def __str__(self) -> str:
        return f"{self.broker_display_name} / {self.server_name} ({self.environment})"


class BrokerServerCatalogue(models.Model):
    """The AUTHORITATIVE registry of KNOWN broker servers and their VERIFIED environment (governance correction
    2026-10-12). This — not the first registering account, and not a server-name suffix — is the source of truth for
    a server's demo/live classification. Staff-curated; a server is listed here only when an operator has VERIFIED
    its environment against the broker's real topology. ``trading.server_environment.resolve_verified_environment``
    reads this (case-insensitively via ``name_key``); a server absent here is UNKNOWN and provisioning fails closed.

    Distinct from ``BrokerServer`` (the materialised rows that accounts link to): the catalogue is the verified truth,
    the BrokerServer row is the operational record that must MIRROR it. Individual account registration never writes
    here and never mutates a BrokerServer's verified environment."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Canonical surface name (as the broker publishes it) and its case-insensitive key (unique → a verified server is
    # listed once regardless of case, so 'TradersWay-Live'/'Tradersway-Live' cannot both be verified-authoritative).
    server_name = models.CharField(max_length=160, unique=True)
    name_key = models.CharField(max_length=160, unique=True, editable=False)
    environment = models.CharField(max_length=10, choices=BrokerServer.ENV_CHOICES)
    is_verified = models.BooleanField(default=True)
    broker_display_name = models.CharField(max_length=120, blank=True, default="")
    evidence = models.TextField(blank=True, default="",
                                help_text="How this environment was verified (broker topology / operator attestation).")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["server_name"]

    def save(self, *args, **kwargs):
        from trading.server_environment import server_name_key, normalise_environment, normalise_server_name
        self.server_name = normalise_server_name(self.server_name)
        self.name_key = server_name_key(self.server_name)
        env = normalise_environment(self.environment)
        if env is None:
            from django.core.exceptions import ValidationError
            raise ValidationError(f"BrokerServerCatalogue.environment must be demo/live, got {self.environment!r}")
        self.environment = env
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.server_name} ({self.environment}{'' if self.is_verified else ', UNVERIFIED'})"


class TradingAccount(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="trading_accounts",
    )

    # NEW: bind this trading account to ONE MT5 instance
    mt5_instance = models.ForeignKey(
        "mt5.Mt5Instance",
        on_delete=models.PROTECT,
        related_name="trading_accounts",
        null=True,
        blank=True,
    )

    # Node-aware routing: which execution host services this account.
    # NULL means "not yet assigned to a node" (legacy accounts).
    terminal_node = models.ForeignKey(
        "execution.TerminalNode",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="trading_accounts",
        help_text="Execution host that services this account.",
    )

    name = models.CharField(max_length=100)

    # Presentation layer (stakeholder-facing). Internal identity (name / broker_name /
    # account_number) is UNCHANGED and still used by execution, routing and broker auth. Cards
    # show ``public_display_name`` when set; the account number appears publicly only when
    # ``public_show_account_number`` is true.
    public_display_name = models.CharField(
        max_length=100, blank=True,
        help_text="Stakeholder-facing account name (e.g. 'IS6FX'). Blank → fall back to name.",
    )
    public_show_account_number = models.BooleanField(
        default=False,
        help_text="Show the account number on public cards. Off → number is hidden publicly.",
    )

    broker_server = models.ForeignKey(
        BrokerServer,
        on_delete=models.PROTECT,
        related_name="trading_accounts",
        null=True,
        blank=True,
    )

    broker_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=64)

    broker_password = models.CharField(max_length=255, blank=True)
    password_enc = models.TextField(blank=True)

    is_demo = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    # Research-only account (e.g. realised-fill study ingestion). Excluded from the
    # live portfolio universe (analytics.portfolio.owned_accounts) so research/study
    # trades never appear in live reports; a research-scoped report queries these
    # explicitly. Default False preserves every existing account's semantics.
    is_research = models.BooleanField(default=False)

    # TB-3 (Trusted Beta) — durable per-account credential-validation state, so the customer-facing
    # journey can surface Validated / Connection Failed / Technical Error instead of only a transient
    # HTTP response. Written by the agent-validated add path (AddAccountWithMt5LoginView): VALIDATED on
    # a successful login (create or re-link), CONNECTION_FAILED when a re-add's login is invalid, and
    # TECHNICAL_ERROR when the validation agent cannot run. NEVER for accounts created without agent
    # validation (e.g. the plain serializer path).
    class ValidationStatus(models.TextChoices):
        NEVER = "NEVER", "Not validated"
        VALIDATED = "VALIDATED", "Validated"
        CONNECTION_FAILED = "CONNECTION_FAILED", "Connection failed"
        TECHNICAL_ERROR = "TECHNICAL_ERROR", "Technical error"

    validation_status = models.CharField(
        max_length=20, choices=ValidationStatus.choices, default=ValidationStatus.NEVER,
        help_text="Durable result of the last MT5 credential validation for this account.")
    validated_at = models.DateTimeField(null=True, blank=True)

    # ADR-0033 — which readiness MODEL proves this account is execution-ready. DEFAULT
    # temporary_validation (every existing account, set by the migration). persistent_workspace =
    # attach-verified readiness (GuvFX never holds the broker password); selected per account, NEVER
    # auto-converted. The provider only replaces the password_enc + VALIDATED eligibility layer; the
    # order-time bridge gate remains the authoritative live check. See backend/execution/readiness.py.
    class ReadinessProvider(models.TextChoices):
        TEMPORARY_VALIDATION = "temporary_validation", "Temporary validation"
        PERSISTENT_WORKSPACE = "persistent_workspace", "Persistent workspace"

    readiness_provider = models.CharField(
        max_length=32, choices=ReadinessProvider.choices,
        default=ReadinessProvider.TEMPORARY_VALIDATION,
        help_text="ADR-0033 readiness model used to prove execution eligibility for this account.")
    # Durable onboarding acknowledgement for the persistent path ("this is my account"). NOT an
    # execution authority — execution uses continuous runtime truth (the order-time gate). NULL = not
    # confirmed.
    workspace_confirmed_at = models.DateTimeField(null=True, blank=True)

    # WP1A (ADR-0028) — broker DISCONNECT is a tombstone: set on disconnect together with
    # ``is_active=False`` and credential destruction (P3-D). The row is RETAINED (never deleted), so
    # immutable Trade/execution history and PROTECT relations survive. NULL = never disconnected.
    disconnected_at = models.DateTimeField(
        null=True, blank=True,
        help_text="When the broker account was disconnected (tombstoned). The account row is retained.")

    # Multicurrency: account denomination (e.g. "USD", "EUR").
    # Nullable for backward compatibility; populated from MT5 account info.
    account_currency = models.CharField(
        max_length=8,
        null=True,
        blank=True,
        help_text="Account denomination currency (e.g. USD, EUR). Populated from MT5.",
    )

    # Cutover: deals with deal.time < cutover are skipped during ingest.
    # Set after wiping trades so old MT5 history doesn't re-import.
    ingest_cutover_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Skip deals older than this timestamp during trade ingest.",
    )

    # Phase C4 — per-account Myfxbook metadata (customer-configured, MANUAL setup). Display/link only:
    # NEVER a credential or investor password (those are never stored). Each broker account has its own
    # Myfxbook page; the UI exposes a "View Myfxbook" link when enabled + a url is set.
    myfxbook_url = models.URLField(
        null=True, blank=True,
        help_text="Public Myfxbook page URL for this broker account (link only; no credentials).")
    myfxbook_system_id = models.CharField(
        max_length=64, null=True, blank=True,
        help_text="Myfxbook system id for this account (identifier only; no credentials).")
    myfxbook_enabled = models.BooleanField(
        default=False,
        help_text="Whether the customer has enabled the Myfxbook link for this account.")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            # ADR Model-A (2026-10-01): uniqueness applies to ACTIVE (non-tombstoned) identities ONLY. A
            # REMOVED account keeps its row as immutable history; re-adding the same broker/login/server
            # creates a brand-new lifecycle instance (new pk/identity/runtime) that may coexist with the
            # tombstone. Without the ``disconnected_at IS NULL`` predicate the all-rows constraint forced
            # revive-in-place (now removed as a supported path). INVARIANT: at most ONE active account per
            # (user, broker identity, account_number); unbounded tombstones are allowed.
            models.UniqueConstraint(
                fields=["user", "broker_name", "account_number"],
                condition=Q(broker_server__isnull=True) & ~Q(broker_name="") & Q(disconnected_at__isnull=True),
                name="uniq_user_brokername_accountnumber",
            ),
            models.UniqueConstraint(
                fields=["user", "broker_server", "account_number"],
                condition=Q(broker_server__isnull=False) & Q(disconnected_at__isnull=True),
                name="uniq_user_brokerserver_accountnumber",
            ),
            # ONE ACTIVE per (user, mt5_instance)
            models.UniqueConstraint(
                fields=["user", "mt5_instance"],
                condition=Q(is_active=True) & Q(mt5_instance__isnull=False),
                name="uniq_active_account_per_instance",
            ),
            # ADR-0021 — broker identity must be PRESENT: either a normalised BrokerServer FK, or a
            # non-empty (normalised) free-text broker_name for legacy/self-service records. Forbids the
            # NULL-FK + empty-name hole that would otherwise evade BOTH partial-unique constraints above
            # (a duplicate could then be created freely). Normalisation-on-write (``save``) strips
            # whitespace, so a whitespace-only broker_name is stored as '' and is rejected here too.
            models.CheckConstraint(
                check=Q(broker_server__isnull=False) | ~Q(broker_name=""),
                name="brokeridentity_present",
            ),
        ]
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        # ADR-0021 — normalise identity fields to a canonical form on EVERY write, so whitespace variants
        # ("12345 " vs "12345") can never create a duplicate that slips past the uniqueness constraints.
        # Only identity fields are touched; credentials and presentation fields are left exactly as-is.
        if self.account_number is not None:
            self.account_number = self.account_number.strip()
        if self.broker_name is not None:
            self.broker_name = self.broker_name.strip()
        # Beta UX Correction part C — WRITE-ONCE broker identity for hosted (Provider-B) accounts. Once the
        # identity is bound, ``account_number`` / ``broker_server`` are immutable: no PATCH, no re-pin, no
        # owner-controlled rebinding can change which broker identity a hosted workspace is pinned to (that
        # would silently defeat the order-time identity pin AND the CONNECTED→SUSPENDED account-switch
        # detection). Enforced HERE, at the authoritative model layer, so it binds EVERY writer (the DRF
        # serializer's full save included), not only the ``bind_broker_identity`` seam. It fires only on an
        # UPDATE that actually touches an identity field of an ALREADY-BOUND hosted account, so: create is
        # unaffected (no pk yet); the first bind (empty → declared) is allowed; non-identity saves (e.g.
        # is_active on confirm) never query; and legacy / Provider-A accounts are wholly unaffected.
        if self.pk is not None:
            from execution.readiness import PERSISTENT_WORKSPACE
            if str(getattr(self, "readiness_provider", "")) == PERSISTENT_WORKSPACE:
                uf = kwargs.get("update_fields")
                if uf is None or any(f in uf for f in ("account_number", "broker_server", "broker_server_id")):
                    prior = (type(self).objects.filter(pk=self.pk)
                             .values("account_number", "broker_server_id").first())
                    if prior and str(prior["account_number"] or "").strip():
                        if (str(self.account_number or "").strip() != str(prior["account_number"] or "").strip()
                                or self.broker_server_id != prior["broker_server_id"]):
                            from django.core.exceptions import ValidationError
                            raise ValidationError(
                                {"account_number":
                                 "Hosted broker identity is write-once and cannot be changed once bound."})
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        server = (
            self.broker_server.server_name
            if self.broker_server_id
            else (self.broker_name or "<unknown-server>")
        )
        return f"{self.user} | {server} | {self.account_number}"

    def public_label(self) -> str:
        """The stakeholder-facing account label. Uses ``public_display_name`` when set (optionally
        with the account number when ``public_show_account_number``); otherwise falls back to the
        internal ``name`` unchanged. Presentation-only — never used for execution/routing/auth."""
        pub = (self.public_display_name or "").strip()
        if not pub:
            return self.name
        if self.public_show_account_number and self.account_number:
            return f"{pub} ({self.account_number})"
        return pub


class BrokerAccountValidationAttempt(models.Model):
    """WP1A (ADR-0028) — append-only, secret-safe audit trail of broker-login validation attempts for a
    customer account. Mirrors the ADR-0027 ``ValidationOutcome`` allow-list ONLY: no password, ciphertext,
    envelope, HMAC or host path is ever stored. Per-account (``CASCADE``); accounts are TOMBSTONED rather
    than row-deleted, so in practice this history is retained for the life of the account row."""

    class Trigger(models.TextChoices):
        ADD = "add", "Add account"
        EDIT = "edit", "Edit account"
        TEST = "test", "Test connection"
        RETRY = "retry", "Retry validation"
        REPLACE = "replace", "Replace credentials"
        HEALTH = "health", "Continuous health"

    account = models.ForeignKey(
        TradingAccount, on_delete=models.CASCADE, related_name="validation_attempts")
    trigger = models.CharField(max_length=16, choices=Trigger.choices)
    status = models.CharField(max_length=20)  # HEALTHY | NEEDS_ATTENTION | UNAVAILABLE
    reason_code = models.CharField(max_length=64, blank=True)
    retryable = models.BooleanField(default=False)
    is_demo = models.BooleanField(null=True, blank=True)
    # Matches BrokerServer.server_name (max_length=160) so a long-but-valid server name can never overflow
    # this column (which would raise outside the fail-closed guard). The service also truncates defensively.
    server = models.CharField(max_length=160, blank=True)
    login_masked = models.CharField(max_length=32, blank=True)
    correlation_id = models.CharField(max_length=128, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["account", "-created_at"], name="bcva_account_created_idx")]

    def __str__(self) -> str:
        return f"validation<{self.account_id}:{self.trigger}:{self.status}>"


class Trade(models.Model):
    BUY = "BUY"
    SELL = "SELL"
    SIDE_CHOICES = [
        (BUY, "Buy"),
        (SELL, "Sell"),
    ]

    STAGE_TEST = "TEST"
    STAGE_LIVE = "LIVE"
    STAGE_UNKNOWN = "UNKNOWN"
    SOURCE_STAGE_CHOICES = [
        (STAGE_TEST, "Test"),
        (STAGE_LIVE, "Live"),
        (STAGE_UNKNOWN, "Unknown"),
    ]

    account = models.ForeignKey(
        TradingAccount,
        on_delete=models.CASCADE,
        related_name="trades",
    )

    ticket = models.CharField(max_length=64)
    symbol = models.CharField(max_length=32)
    side = models.CharField(max_length=4, choices=SIDE_CHOICES)
    volume = models.DecimalField(max_digits=12, decimal_places=2)

    open_time = models.DateTimeField()
    close_time = models.DateTimeField(null=True, blank=True)
    # GFX-PKT-TP-PROTECTION-OPTIMISATION WS-A — the AUTHORITATIVE server-side (UTC) instant this
    # position's close was first INGESTED (close_time transitioned None → value). The one durable
    # timestamp the protection-latency instrumentation could not otherwise derive; it anchors the
    # "broker close → ingestion" and "ingestion → protection verified" segments. Null for a still-open
    # position and for closes ingested before this field existed (→ latency shows UNKNOWN, never a
    # fabricated zero). Never overwritten once set (idempotent, replay-safe).
    close_ingested_at = models.DateTimeField(
        null=True, blank=True,
        help_text="Server-time (UTC) the close was first ingested; anchors protection-latency metrics.")

    open_price = models.DecimalField(max_digits=20, decimal_places=5)
    close_price = models.DecimalField(max_digits=20, decimal_places=5, null=True, blank=True)

    profit = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    commission = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    swap = models.DecimalField(max_digits=20, decimal_places=2, default=0)

    # Multicurrency: currency denomination of monetary amounts.
    # Nullable for backward compatibility; populated from MT5 account currency.
    profit_currency = models.CharField(
        max_length=8, null=True, blank=True,
        help_text="Currency of profit field (e.g. USD). Populated from MT5.",
    )
    commission_currency = models.CharField(
        max_length=8, null=True, blank=True,
        help_text="Currency of commission field. Populated from MT5.",
    )
    swap_currency = models.CharField(
        max_length=8, null=True, blank=True,
        help_text="Currency of swap field. Populated from MT5.",
    )

    magic_number = models.IntegerField(null=True, blank=True)
    comment = models.CharField(max_length=255, blank=True)
    opened_by = models.CharField(max_length=64, blank=True)

    # Phase A — durable strategy ownership. The StrategyAssignment that owns this
    # trade, stamped by the Django-side monitor-chain from magic → registry, else
    # comment WAY{plan}L{leg} → plan.strategy_assignment. Nullable (NULL =
    # legacy/unattributed); the DB stays authoritative and MT5 magic/comment are
    # reconciliation metadata. SET_NULL so an assignment delete never cascades a Trade.
    strategy_assignment = models.ForeignKey(
        "strategies.StrategyAssignment",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="trades",
        db_index=True,
    )

    source_stage = models.CharField(
        max_length=8,
        choices=SOURCE_STAGE_CHOICES,
        default=STAGE_UNKNOWN,
        help_text="TEST, LIVE, or UNKNOWN — inferred from job comment tag during ingest.",
    )

    # AUTO-SHADOW-CLOSE-MONITOR — linkage key back to the originating signal/execution.
    # Blank today (no real signal-originated trade exists yet); populated by a future
    # auto-demo order-ingest so the close-monitor can trace a closed trade to its signal.
    correlation_id = models.CharField(max_length=64, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("account", "ticket")
        ordering = ["-open_time"]
        indexes = [
            # TP-protection reads the newest Trade for a leg by (account, correlation comment) every
            # tick — at the watcher's 1s cadence over a growing Trade history a seq-scan would dominate
            # its DB load. This covering index makes it an index seek to the newest matching row.
            models.Index(fields=["account", "comment", "-open_time"],
                         name="trade_acct_comment_otime_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.account} | {self.ticket} | {self.symbol} {self.side}"
