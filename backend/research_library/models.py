"""
Research Library — persisted source metadata + cited hypotheses.

Two entry points feed this: a source the user already has (book / PDF / paper /
URL) and sources found online by a replaceable search adapter.  Retrieved text
is treated as research material only; the fail-closed storage guard keeps
full text out of the database whenever storage rights are not clearly granted.
"""
from django.conf import settings
from django.db import models


class SourceKind(models.TextChoices):
    PAPER = "paper", "Original paper"
    OFFICIAL_STATISTICS = "official_statistics", "Official statistics"
    BROKER_DOC = "broker_doc", "Broker documentation"
    BOOK = "book", "Book"
    PDF = "pdf", "PDF"
    URL = "url", "Web page / URL"
    OTHER = "other", "Other"


class AccessLevel(models.TextChoices):
    """What TIM could actually read of the source."""

    FULL_TEXT = "full_text", "Full text read"
    SNIPPET = "snippet", "Snippet only"
    METADATA_ONLY = "metadata_only", "Metadata only"


class PermittedUse(models.TextChoices):
    """Storage rights for the source material."""

    STORE_FULL_TEXT = "store_full_text", "Full-text storage permitted"
    CITATION_ONLY = "citation_only", "Citation only"
    UNKNOWN = "unknown", "Rights unclear"


class HypothesisStatus(models.TextChoices):
    PROPOSED = "proposed", "Proposed"
    READY_FOR_SPEC = "ready_for_spec", "Ready for Strategy Lab spec"
    BLOCKED_MISSING_INPUTS = "blocked_missing_inputs", "Blocked — missing inputs"


class ResearchSource(models.Model):
    """A library source: either user-provided or discovered online."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="research_sources",
    )

    kind = models.CharField(max_length=24, choices=SourceKind.choices, default=SourceKind.OTHER)
    title = models.CharField(max_length=512)
    author_or_publisher = models.CharField(max_length=512, blank=True, default="")
    publication_date = models.DateField(null=True, blank=True)
    edition = models.CharField(max_length=128, blank=True, default="")
    source_url = models.URLField(max_length=2048, blank=True, default="")
    document_sha256 = models.CharField(max_length=64, blank=True, default="")

    citation = models.JSONField(
        default=dict,
        blank=True,
        help_text="Structured exact citation (authors, title, year, container, url, pages).",
    )
    page_refs = models.CharField(max_length=256, blank=True, default="")

    permitted_use = models.CharField(
        max_length=24, choices=PermittedUse.choices, default=PermittedUse.UNKNOWN
    )
    access_level = models.CharField(
        max_length=24, choices=AccessLevel.choices, default=AccessLevel.METADATA_ONLY
    )

    retrieved_at = models.DateTimeField(null=True, blank=True)
    selection_reason = models.TextField(blank=True, default="", help_text="Why this source was selected.")
    supports_claim = models.TextField(blank=True, default="", help_text="What the source supports.")
    contradictory_findings = models.TextField(blank=True, default="", help_text="Any contradictory findings.")

    # Stored ONLY when permitted_use == STORE_FULL_TEXT (fail-closed in save()).
    full_text = models.TextField(blank=True, default="")
    snippet = models.TextField(blank=True, default="")

    discovered = models.BooleanField(default=False, help_text="True if found via online discovery.")
    adapter_name = models.CharField(max_length=64, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "kind"], name="rl_source_owner_kind_idx"),
        ]

    def __str__(self) -> str:
        return f"ResearchSource #{self.pk} | {self.kind} | {self.title[:40]}"

    def save(self, *args, **kwargs):
        # Fail-closed storage: never retain full text unless storage is permitted.
        if self.permitted_use != PermittedUse.STORE_FULL_TEXT:
            self.full_text = ""
        super().save(*args, **kwargs)

    @property
    def is_citation_only(self) -> bool:
        return self.permitted_use != PermittedUse.STORE_FULL_TEXT


class SourceDiscoveryQuery(models.Model):
    """A recorded 'find sources online' run for a research question."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="source_discovery_queries",
    )
    question = models.TextField()
    adapter_name = models.CharField(max_length=64, default="fixture")
    result_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"SourceDiscoveryQuery #{self.pk} | {self.question[:40]}"


class CitedHypothesis(models.Model):
    """
    A supported claim turned into an editable, cited Strategy Lab hypothesis.

    When the required inputs are available, ``spec_payload`` holds a Strategy
    Lab specification-submission payload (carrying the citation); when inputs
    are missing, the hypothesis is BLOCKED and ``gaps`` names what is missing.
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cited_hypotheses",
    )
    source = models.ForeignKey(
        ResearchSource,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hypotheses",
    )

    claim = models.TextField(help_text="The supported claim being turned into a test.")
    hypothesis_text = models.TextField(blank=True, default="")
    rule = models.JSONField(default=dict, blank=True, help_text="Frozen rule family + parameters.")
    baseline = models.CharField(max_length=40, default="no_change")
    required_data = models.JSONField(default=list, blank=True)
    available_data = models.JSONField(default=list, blank=True)
    gaps = models.JSONField(default=list, blank=True)

    status = models.CharField(
        max_length=32, choices=HypothesisStatus.choices, default=HypothesisStatus.PROPOSED
    )
    citation = models.JSONField(
        default=dict, blank=True, help_text="Citation carried from the source (survives into the spec payload)."
    )
    spec_payload = models.JSONField(
        default=dict,
        blank=True,
        help_text="Strategy Lab spec-submission payload when READY (carries origin=library + citation).",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "status"], name="rl_hyp_owner_status_idx"),
        ]

    def __str__(self) -> str:
        return f"CitedHypothesis #{self.pk} | {self.status} | {self.claim[:40]}"
