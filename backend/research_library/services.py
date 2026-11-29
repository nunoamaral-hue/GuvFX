"""
Research Library — service layer (ownership + sanitation + proposer wiring).

Entry points:
  * add_source        — a source the user already has (book/PDF/paper/URL);
  * run_discovery     — find sources online for a question (replaceable adapter);
  * propose_from_claim— turn a supported claim into a cited Strategy Lab hypothesis.

All stored text is sanitised; full-text storage is fail-closed at the model
layer.  Ownership is enforced here and at the DRF layer.
"""
from __future__ import annotations

import logging
import os
from datetime import timedelta

from django.utils import timezone

from research_library import proposer as proposer_mod
from research_library.models import (
    CitedHypothesis,
    ResearchSource,
    SourceDiscoveryQuery,
)
from research_library.sanitize import sanitize_retrieved_text
from research_library.search_adapter import get_search_adapter

logger = logging.getLogger(__name__)


def _svc_env_int(name: str, default: int) -> int:
    try:
        return int((os.environ.get(name) or "").strip() or default)
    except ValueError:
        return default


# Per-user live-search throttle (abuse / provider-cost control).
LIVE_SEARCH_RATE_LIMIT = _svc_env_int("RESEARCH_LIBRARY_LIVE_SEARCH_RATE_LIMIT", 20)
LIVE_SEARCH_RATE_WINDOW_SECONDS = _svc_env_int("RESEARCH_LIBRARY_LIVE_SEARCH_RATE_WINDOW_SECONDS", 60)


class RateLimitedError(Exception):
    """Raised when a user exceeds the live-search rate limit."""


def _live_storage_allowed() -> bool:
    # Provider terms (e.g. the Brave standard plan) forbid persisting results. Saving
    # live results requires an explicit storage-rights plan, signalled by this flag.
    return (os.environ.get("RESEARCH_LIBRARY_SEARCH_STORAGE_RIGHTS") or "").strip().lower() in ("1", "true", "yes")


# Provider-shaped citation fields. With storage rights off, an inline (client-
# submitted) citation on the propose endpoint persists NONE of these. The two
# attestation markers (provenance/verified) are stripped alongside them so a
# direct request cannot flip the boundary by forging them.
_PROVIDER_CITATION_FIELDS = (
    "title", "url", "source", "snippet", "description",
    "author", "authors", "publisher", "container", "pages", "page", "doi", "accessed",
)
_INLINE_STRIP_FIELDS = _PROVIDER_CITATION_FIELDS + ("provenance", "verified")


def _sanitize_inline_citation(citation) -> dict:
    """Server-enforced storage-off boundary for an inline citation.

    The inline ``citation`` on ``/propose/`` is CLIENT-controlled. With a storage-
    rights plan active it persists as-is. Without one, every provider-shaped field
    AND the client-set ``provenance``/``verified`` markers are stripped
    **unconditionally** — the server does not trust those flags, so a direct
    request cannot persist a live result by omitting/forging ``provenance`` or
    setting ``verified=true``. A separately-verified canonical citation is saved
    through the manual add-source path and cited by ``source_id`` (see
    ``propose_from_claim``), never inline. The resulting draft is marked
    ``citation_pending_verification``.
    """
    citation = dict(citation or {})
    if _live_storage_allowed():
        return citation
    safe = {k: v for k, v in citation.items() if k not in _INLINE_STRIP_FIELDS}
    if safe != citation:
        safe["citation_pending_verification"] = True
    return safe


def _enforce_live_rate_limit(user) -> None:
    since = timezone.now() - timedelta(seconds=LIVE_SEARCH_RATE_WINDOW_SECONDS)
    recent = SourceDiscoveryQuery.objects.filter(
        owner=user, adapter_name="live", created_at__gte=since
    ).count()
    if recent >= LIVE_SEARCH_RATE_LIMIT:
        raise RateLimitedError(
            f"live search rate limit ({LIVE_SEARCH_RATE_LIMIT} per {LIVE_SEARCH_RATE_WINDOW_SECONDS}s) exceeded"
        )


_TEXT_FIELDS = ("snippet", "full_text", "selection_reason", "supports_claim", "contradictory_findings")


def approved_available_data(symbol: str, timeframe: str) -> list[str]:
    """
    The data the approved pipeline currently has for this instrument.

    Price bars are available (via the market-data lane / fixtures); point-in-time
    macro releases and historical forecasts are NOT yet modelled, so a macro
    event-study hypothesis is correctly blocked until that data exists.
    """
    return [f"{symbol.lower()}_{timeframe.lower()}_bars"]


# ---------------------------------------------------------------------------
# Ownership helpers.
#
# Research sources and hypotheses are private; these are strictly owner-scoped
# with NO staff cross-access (consistent with the owner-only list view and the
# per-account data-isolation rules). An admin read affordance, if ever needed,
# would be a separate, explicitly audited endpoint — not this silent bypass.
# ---------------------------------------------------------------------------
def _get_user_source(source_id: int, user) -> ResearchSource:
    return ResearchSource.objects.filter(owner=user).get(pk=source_id)


def _get_user_hypothesis(hyp_id: int, user) -> CitedHypothesis:
    return CitedHypothesis.objects.select_related("source").filter(owner=user).get(pk=hyp_id)


# ---------------------------------------------------------------------------
# Entry point 1 — add a source I already have.
# ---------------------------------------------------------------------------
def add_source(user, **fields) -> ResearchSource:
    for key in _TEXT_FIELDS:
        if fields.get(key):
            fields[key] = sanitize_retrieved_text(fields[key])
    if "retrieved_at" not in fields:
        fields["retrieved_at"] = timezone.now()
    source = ResearchSource.objects.create(owner=user, **fields)
    logger.info("Added ResearchSource %d for user %s", source.pk, user.pk)
    return source


# ---------------------------------------------------------------------------
# Entry point 2 — find sources online for a research question.
# ---------------------------------------------------------------------------
def run_discovery(user, question: str, adapter_name: str = "fixture", save: bool = False):
    adapter = get_search_adapter(adapter_name)
    is_live = adapter.name == "live"
    if is_live:
        _enforce_live_rate_limit(user)  # counts prior live attempts in the window
        if save and not _live_storage_allowed():
            # Provider terms forbid persistence without a storage-rights plan:
            # fetch for transient display only, do not save.
            save = False
    # Record the attempt up-front so the rate limit counts attempts, incl. failures.
    query = SourceDiscoveryQuery.objects.create(
        owner=user, question=question, adapter_name=adapter.name, result_count=0
    )
    results = adapter.search(question)
    query.result_count = len(results)
    query.save(update_fields=["result_count"])
    saved_ids: list[int] = []
    if save:
        now = timezone.now()
        for r in results:
            src = ResearchSource.objects.create(
                owner=user,
                kind=r.kind,
                title=r.title,
                author_or_publisher=r.author_or_publisher,
                source_url=r.url,
                citation=r.citation,
                page_refs=r.page_refs,
                permitted_use=r.permitted_use,
                access_level=r.access_level,
                snippet=sanitize_retrieved_text(r.snippet),
                selection_reason=sanitize_retrieved_text(r.selection_reason),
                supports_claim=sanitize_retrieved_text(r.supports),
                contradictory_findings=sanitize_retrieved_text(r.contradicts),
                discovered=True,
                adapter_name=adapter.name,
                retrieved_at=now,
            )
            saved_ids.append(src.pk)
    return query, [r.to_dict() for r in results], saved_ids


# ---------------------------------------------------------------------------
# Turn a supported claim into a cited Strategy Lab hypothesis.
# ---------------------------------------------------------------------------
def propose_from_claim(
    user,
    claim: str,
    symbol: str = "EURUSD",
    timeframe: str = "M1",
    available_data=None,
    source_id=None,
    citation=None,
    source_title: str = "",
    persist: bool = True,
):
    source = None
    citation = dict(citation or {})  # inline citation (e.g. an un-persisted live result)
    source_title = source_title or ""
    if source_id is not None:
        # A saved source's citation takes precedence over an inline one.
        source = _get_user_source(source_id, user)
        citation = dict(source.citation or {})
        source_title = source.title
    else:
        # Inline (live-result-to-draft) path. Server-enforced: with storage rights
        # off, neither the citation's provider fields nor a client-supplied
        # source_title persist (source_title would otherwise flow into
        # spec_payload["title"]). The claim itself is user-authored free text — the
        # documented attestation boundary — and is intentionally kept. Canonical
        # citations persist only via the manual source path (source_id).
        citation = _sanitize_inline_citation(citation)
        if not _live_storage_allowed():
            source_title = ""

    if available_data is None:
        available_data = approved_available_data(symbol, timeframe)

    payload = proposer_mod.propose(
        claim=claim,
        symbol=symbol,
        timeframe=timeframe,
        available_data=available_data,
        citation=citation,
        source_title=source_title,
    )
    if not persist:
        return payload

    hyp = CitedHypothesis.objects.create(
        owner=user,
        source=source,
        claim=payload["claim"],
        hypothesis_text=payload["hypothesis_text"],
        rule=payload["rule"],
        baseline=payload["baseline"],
        required_data=payload["required_data"],
        available_data=payload["available_data"],
        gaps=payload["gaps"],
        status=payload["status"],
        citation=payload["citation"],
        spec_payload=payload["spec_payload"],
    )
    logger.info("Proposed CitedHypothesis %d (%s) for user %s", hyp.pk, hyp.status, user.pk)
    return hyp


# ---------------------------------------------------------------------------
# Serialisation helpers.
# ---------------------------------------------------------------------------
def source_dict(s: ResearchSource) -> dict:
    return {
        "id": s.pk,
        "kind": s.kind,
        "title": s.title,
        "author_or_publisher": s.author_or_publisher,
        "publication_date": s.publication_date,
        "edition": s.edition,
        "source_url": s.source_url,
        "document_sha256": s.document_sha256,
        "citation": s.citation,
        "page_refs": s.page_refs,
        "permitted_use": s.permitted_use,
        "access_level": s.access_level,
        "retrieved_at": s.retrieved_at,
        "selection_reason": s.selection_reason,
        "supports_claim": s.supports_claim,
        "contradictory_findings": s.contradictory_findings,
        "snippet": s.snippet,
        "has_full_text": bool(s.full_text),
        "is_citation_only": s.is_citation_only,
        "discovered": s.discovered,
        "adapter_name": s.adapter_name,
    }


def hypothesis_dict(h: CitedHypothesis) -> dict:
    return {
        "id": h.pk,
        "source_id": h.source_id,
        "claim": h.claim,
        "hypothesis_text": h.hypothesis_text,
        "rule": h.rule,
        "baseline": h.baseline,
        "required_data": h.required_data,
        "available_data": h.available_data,
        "gaps": h.gaps,
        "status": h.status,
        "citation": h.citation,
        "spec_payload": h.spec_payload,
    }
