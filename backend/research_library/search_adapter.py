"""
Replaceable source-search adapter.

A `SearchAdapter` turns a research question into ranked candidate sources.

  * `FixtureSearchAdapter` (name "fixture", default) — deterministic, offline.
  * `LiveSearchAdapter` (name "live") — a REAL provider-backed adapter. It calls a
    replaceable `SearchProvider` (default `HttpJsonSearchProvider`), sending ONLY the
    query + result limit, with the credential resolved server-side via the governed
    `core.credentials.resolve_secret`. It is INERT (raises `AdapterNotConfigured`)
    unless an endpoint + credential are configured, and it NEVER falls back to
    fixture results. Retrieved content is untrusted: every text field is sanitised,
    canonical URLs/attribution/retrieval timestamps are preserved, access level is
    labelled (snippet / metadata_only — never full_text from a search), and
    permitted_use defaults to citation_only.
"""
from __future__ import annotations

import datetime as dt
import os
import re
from dataclasses import asdict, dataclass, field
from typing import Protocol

from research_library.fixtures_data import FIXTURE_CORPUS
from research_library.sanitize import sanitize_retrieved_text

# ── configuration (env-driven; unset => the live adapter is inert) ──
ENDPOINT_ENV = "RESEARCH_LIBRARY_SEARCH_ENDPOINT"
CREDENTIAL_ENV = "RESEARCH_LIBRARY_SEARCH_API_KEY"


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or "").strip() or default


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


DEFAULT_MAX_RESULTS = _env_int("RESEARCH_LIBRARY_SEARCH_MAX_RESULTS", 10)
DEFAULT_TIMEOUT_SECONDS = _env_float("RESEARCH_LIBRARY_SEARCH_TIMEOUT_SECONDS", 8.0)
DEFAULT_MAX_RETRIES = _env_int("RESEARCH_LIBRARY_SEARCH_MAX_RETRIES", 2)

_ALLOWED_KINDS = {"paper", "official_statistics", "broker_doc", "book", "pdf", "url", "other"}


@dataclass
class SearchResult:
    title: str
    kind: str
    author_or_publisher: str = ""
    url: str = ""
    publication_date: str = ""
    access_level: str = "metadata_only"
    permitted_use: str = "unknown"
    snippet: str = ""
    selection_reason: str = ""
    supports: str = ""
    contradicts: str = ""
    citation: dict = field(default_factory=dict)
    page_refs: str = ""
    retrieved_at: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class AdapterNotConfigured(RuntimeError):
    """Live search is not configured (missing endpoint/credential, or unknown adapter)."""


class SearchUnavailable(RuntimeError):
    """The live provider failed at runtime (timeout, rate-limit exhausted, provider error)."""


class SearchProvider(Protocol):
    name: str

    def fetch(self, query: str, *, limit: int, timeout: float) -> list[dict]:
        ...


class SearchAdapter(Protocol):
    name: str

    def search(self, question: str) -> list[SearchResult]:
        ...


def _safe_url(value) -> str:
    """Preserve a canonical http(s) URL; drop anything else (e.g. javascript:)."""
    url = str(value or "").strip()
    return url if url[:7].lower() == "http://" or url[:8].lower() == "https://" else ""


def _normalise_kind(value) -> str:
    v = str(value or "").strip().lower().replace("-", "_")
    return v if v in _ALLOWED_KINDS else "url"


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Fixture adapter (deterministic, offline) — unchanged behaviour.
# ---------------------------------------------------------------------------
_KIND_PRIORITY = {
    "paper": 0,
    "official_statistics": 1,
    "broker_doc": 2,
    "book": 3,
    "pdf": 4,
    "url": 5,
    "other": 6,
}


class FixtureSearchAdapter:
    """Deterministic, offline adapter backed by the fixture corpus."""

    name = "fixture"

    def search(self, question: str) -> list[SearchResult]:
        tokens = set(re.findall(r"[a-z]+", (question or "").lower()))
        scored: list[tuple[int, dict]] = []
        for entry in FIXTURE_CORPUS:
            haystack = f"{entry['title']} {entry.get('keywords', '')}".lower()
            overlap = sum(1 for t in tokens if len(t) > 2 and t in haystack)
            if overlap == 0:
                continue
            scored.append((overlap, entry))

        scored.sort(
            key=lambda se: (-se[0], _KIND_PRIORITY.get(se[1]["kind"], 9), se[1]["title"])
        )

        results: list[SearchResult] = []
        for _, e in scored:
            results.append(
                SearchResult(
                    title=e["title"],
                    kind=e["kind"],
                    author_or_publisher=e.get("author", ""),
                    url=e.get("url", ""),
                    publication_date=e.get("publication_date", ""),
                    access_level=e.get("access_level", "metadata_only"),
                    permitted_use=e.get("permitted_use", "unknown"),
                    snippet=sanitize_retrieved_text(e.get("snippet", "")),
                    selection_reason=sanitize_retrieved_text(e.get("selection_reason", "")),
                    supports=sanitize_retrieved_text(e.get("supports", "")),
                    contradicts=sanitize_retrieved_text(e.get("contradicts", "")),
                    citation=dict(e.get("citation", {})),
                    page_refs=e.get("page_refs", ""),
                )
            )
        return results


# ---------------------------------------------------------------------------
# Real HTTP provider + live adapter.
# ---------------------------------------------------------------------------
class HttpJsonSearchProvider:
    """
    A real HTTP JSON search provider.

    Inert unless ``RESEARCH_LIBRARY_SEARCH_ENDPOINT`` is set and the credential
    ``RESEARCH_LIBRARY_SEARCH_API_KEY`` resolves via the governed resolver. Sends
    ONLY the query + limit, server-side credential in the Authorization header,
    bounded timeout + retries. Expects ``{"results": [ {title, url, snippet, ...} ]}``.
    """

    name = "http-json"

    def __init__(self, endpoint: str | None = None, credential_name: str = CREDENTIAL_ENV,
                 max_retries: int = DEFAULT_MAX_RETRIES):
        self.endpoint = (endpoint if endpoint is not None else _env(ENDPOINT_ENV))
        self.credential_name = credential_name
        self.max_retries = max_retries

    def _api_key(self) -> str:
        from core.credentials import CredentialError, resolve_secret

        try:
            return resolve_secret(
                self.credential_name, purpose="research library web search", min_length=8
            )
        except CredentialError as exc:
            # Credential missing/invalid => unavailable. The VALUE is never in the message.
            raise AdapterNotConfigured(str(exc))

    def fetch(self, query: str, *, limit: int, timeout: float) -> list[dict]:
        if not self.endpoint:
            raise AdapterNotConfigured(f"{ENDPOINT_ENV} is not configured")
        api_key = self._api_key()
        import requests

        params = {"q": query, "limit": int(limit)}  # ONLY the query + required param
        headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
        last: str | None = None
        for _ in range(self.max_retries + 1):
            try:
                resp = requests.get(self.endpoint, params=params, headers=headers, timeout=timeout)
            except requests.Timeout:
                last = "search provider timed out"
                continue
            except requests.RequestException:
                last = "search provider request failed"
                continue
            if resp.status_code == 429:  # rate-limited — bounded retry
                last = "search provider rate-limited"
                continue
            if resp.status_code >= 400:
                raise SearchUnavailable(f"search provider returned HTTP {resp.status_code}")
            try:
                data = resp.json()
            except ValueError:
                raise SearchUnavailable("search provider returned non-JSON")
            items = data.get("results", [])
            return list(items)[: int(limit)] if isinstance(items, list) else []
        raise SearchUnavailable(last or "search provider unavailable")


class LiveSearchAdapter:
    """
    Real provider-backed live search.

    Uses a replaceable `SearchProvider` (default `HttpJsonSearchProvider`). Maps
    untrusted provider results into sanitised `SearchResult`s, labels access level,
    defaults permitted_use to citation_only, and preserves canonical URLs +
    retrieval timestamps. NEVER returns fixture results. Raises `AdapterNotConfigured`
    when unconfigured and `SearchUnavailable` on provider failure.
    """

    name = "live"

    def __init__(self, provider: SearchProvider | None = None,
                 max_results: int = DEFAULT_MAX_RESULTS, timeout: float = DEFAULT_TIMEOUT_SECONDS):
        self.provider = provider or HttpJsonSearchProvider()
        self.max_results = max_results
        self.timeout = timeout

    def search(self, question: str) -> list[SearchResult]:
        raw = self.provider.fetch(question, limit=self.max_results, timeout=self.timeout)
        retrieved_at = _utc_now_iso()
        return [self._map(item, retrieved_at) for item in list(raw)[: self.max_results]]

    def _map(self, item: dict, retrieved_at: str) -> SearchResult:
        item = item if isinstance(item, dict) else {}
        url = _safe_url(item.get("url"))
        snippet_raw = str(item.get("snippet") or item.get("description") or "")
        access = "snippet" if snippet_raw.strip() else "metadata_only"  # never full_text from a search
        title = str(item.get("title") or "")
        publisher = str(item.get("author") or item.get("publisher") or item.get("source") or "")
        return SearchResult(
            title=sanitize_retrieved_text(title),
            kind=_normalise_kind(item.get("kind") or item.get("source_type")),
            author_or_publisher=sanitize_retrieved_text(publisher),
            url=url,  # canonical URL preserved verbatim (validated scheme, not free text)
            publication_date=str(item.get("published") or item.get("date") or ""),
            access_level=access,
            permitted_use="citation_only",  # a search result carries no verified storage permission
            snippet=sanitize_retrieved_text(snippet_raw),
            selection_reason=sanitize_retrieved_text(str(item.get("selection_reason") or "live web search result")),
            supports=sanitize_retrieved_text(str(item.get("supports") or "")),
            contradicts=sanitize_retrieved_text(str(item.get("contradicts") or "")),
            citation={
                "title": title,
                "url": url,
                "source": publisher,
                "retrieved_at": retrieved_at,
                "accessed": access,
            },
            page_refs="",
            retrieved_at=retrieved_at,
        )


_ADAPTERS = {
    "fixture": FixtureSearchAdapter,
    "live": LiveSearchAdapter,
}


def get_search_adapter(name: str | None = None) -> SearchAdapter:
    key = (name or "fixture").lower()
    cls = _ADAPTERS.get(key)
    if cls is None:
        raise AdapterNotConfigured(f"unknown search adapter '{name}'")
    return cls()
