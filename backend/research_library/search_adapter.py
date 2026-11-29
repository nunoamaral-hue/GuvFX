"""
Replaceable source-search adapter.

  * `FixtureSearchAdapter` (name "fixture", default) — deterministic, offline.
  * `LiveSearchAdapter` (name "live") — a REAL provider-backed adapter. It calls a
    replaceable `SearchProvider`; the default is chosen by
    ``RESEARCH_LIBRARY_SEARCH_PROVIDER`` (``brave`` default, or ``generic``). The
    credential is resolved SERVER-SIDE via the governed `core.credentials.resolve_secret`.

Hardening (reviewed): the endpoint MUST be https; redirects are NOT followed (the
Authorization/subscription header never leaks to a redirect host); the response is
read under a byte cap; retries are bounded (timeout / HTTP 429 only); the credential
and query are never logged; malformed responses are distinguished from a valid empty
result. Retrieved content is untrusted: every text field is sanitised, canonical URLs
are scheme-validated, access level is labelled (snippet / metadata_only — never
full_text from a search), and permitted_use defaults to citation_only.
"""
from __future__ import annotations

import datetime as dt
import json as _json
import os
import re
from dataclasses import asdict, dataclass, field
from typing import Protocol

from research_library.fixtures_data import FIXTURE_CORPUS
from research_library.sanitize import sanitize_retrieved_text

# ── configuration (env-driven; unset => the live adapter is inert) ──
ENDPOINT_ENV = "RESEARCH_LIBRARY_SEARCH_ENDPOINT"
CREDENTIAL_ENV = "RESEARCH_LIBRARY_SEARCH_API_KEY"
PROVIDER_ENV = "RESEARCH_LIBRARY_SEARCH_PROVIDER"
BRAVE_ENDPOINT = "https://api.search.brave.com/res/v1/web/search"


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
MAX_RESPONSE_BYTES = _env_int("RESEARCH_LIBRARY_SEARCH_MAX_RESPONSE_BYTES", 2_000_000)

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
    """Live search is not configured (missing/insecure endpoint, missing credential, unknown adapter)."""


class SearchUnavailable(RuntimeError):
    """The live provider failed at runtime (redirect, HTTP error, oversize, non-JSON, retries exhausted)."""


class _RetryableError(Exception):
    """Internal: a transient failure (timeout / 429) the provider may retry."""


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


def _bounded_json_get(url: str, *, params: dict, headers: dict, timeout: float,
                      max_bytes: int = MAX_RESPONSE_BYTES) -> dict:
    """
    One hardened GET returning parsed JSON.

    Enforces https, refuses redirects, caps the response body, and never logs the
    credential/query. Raises `_RetryableError` for timeout / HTTP 429 (so the caller
    may retry), `SearchUnavailable` for a redirect / 4xx / 5xx / oversize / non-JSON,
    and `AdapterNotConfigured` for a non-https endpoint.
    """
    if url[:8].lower() != "https://":
        raise AdapterNotConfigured(f"{ENDPOINT_ENV} must be an https:// URL; refused")
    import requests

    try:
        resp = requests.get(
            url, params=params, headers=headers, timeout=timeout,
            allow_redirects=False, stream=True,
        )
    except requests.Timeout:
        raise _RetryableError("search provider timed out")
    except requests.RequestException:
        raise SearchUnavailable("search provider request failed")

    try:
        status = resp.status_code
        if 300 <= status < 400:
            raise SearchUnavailable("search provider returned an unexpected redirect")
        if status == 429:
            raise _RetryableError("search provider rate-limited")
        if status >= 400:
            raise SearchUnavailable(f"search provider returned HTTP {status}")
        total = 0
        chunks: list[bytes] = []
        for chunk in resp.iter_content(chunk_size=8192):
            if not chunk:
                continue
            total += len(chunk)
            if total > max_bytes:
                raise SearchUnavailable("search provider response too large")
            chunks.append(chunk)
        body = b"".join(chunks)
    finally:
        resp.close()

    try:
        data = _json.loads(body.decode("utf-8", "replace"))
    except ValueError:
        raise SearchUnavailable("search provider returned non-JSON")
    if not isinstance(data, dict):
        raise SearchUnavailable("search provider returned an unexpected shape")
    return data


# ---------------------------------------------------------------------------
# Fixture adapter (deterministic, offline) — unchanged behaviour.
# ---------------------------------------------------------------------------
_KIND_PRIORITY = {
    "paper": 0, "official_statistics": 1, "broker_doc": 2,
    "book": 3, "pdf": 4, "url": 5, "other": 6,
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
        scored.sort(key=lambda se: (-se[0], _KIND_PRIORITY.get(se[1]["kind"], 9), se[1]["title"]))
        results: list[SearchResult] = []
        for _, e in scored:
            results.append(SearchResult(
                title=e["title"], kind=e["kind"], author_or_publisher=e.get("author", ""),
                url=e.get("url", ""), publication_date=e.get("publication_date", ""),
                access_level=e.get("access_level", "metadata_only"),
                permitted_use=e.get("permitted_use", "unknown"),
                snippet=sanitize_retrieved_text(e.get("snippet", "")),
                selection_reason=sanitize_retrieved_text(e.get("selection_reason", "")),
                supports=sanitize_retrieved_text(e.get("supports", "")),
                contradicts=sanitize_retrieved_text(e.get("contradicts", "")),
                citation=dict(e.get("citation", {})), page_refs=e.get("page_refs", ""),
            ))
        return results


# ---------------------------------------------------------------------------
# Real HTTP providers + live adapter.
# ---------------------------------------------------------------------------
class HttpJsonSearchProvider:
    """
    Generic HTTP JSON provider (Bearer auth; top-level ``results`` array).

    Inert unless an endpoint + governed credential are configured. Subclass to
    support a specific provider's auth header, parameters and response shape.
    """

    name = "http-json"

    def __init__(self, endpoint: str | None = None, credential_name: str = CREDENTIAL_ENV,
                 max_retries: int = DEFAULT_MAX_RETRIES):
        self.endpoint = endpoint if endpoint is not None else _env(ENDPOINT_ENV)
        self.credential_name = credential_name
        self.max_retries = max_retries

    def _api_key(self) -> str:
        from core.credentials import CredentialError, resolve_secret

        try:
            return resolve_secret(self.credential_name, purpose="research library web search", min_length=8)
        except CredentialError as exc:
            raise AdapterNotConfigured(str(exc))  # value is never in the message

    # --- overridable per provider ---
    def _params(self, query: str, limit: int) -> dict:
        return {"q": query, "limit": int(limit)}

    def _headers(self, api_key: str) -> dict:
        return {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}

    def _extract(self, data: dict, limit: int) -> list[dict]:
        items = data.get("results")
        if not isinstance(items, list):
            raise SearchUnavailable("malformed response: top-level 'results' is not a list")
        return [i for i in items[: int(limit)] if isinstance(i, dict)]

    def fetch(self, query: str, *, limit: int, timeout: float) -> list[dict]:
        if not self.endpoint:
            raise AdapterNotConfigured(f"{ENDPOINT_ENV} is not configured")
        api_key = self._api_key()
        last = ""
        for _ in range(self.max_retries + 1):
            try:
                data = _bounded_json_get(self.endpoint, params=self._params(query, limit),
                                         headers=self._headers(api_key), timeout=timeout)
            except _RetryableError as exc:
                last = str(exc)
                continue
            return self._extract(data, limit)
        raise SearchUnavailable(f"search provider unavailable ({last})")


class BraveSearchProvider(HttpJsonSearchProvider):
    """
    Brave Web Search API provider.

    Auth: ``X-Subscription-Token``. Param: ``count`` (<= 20). Response: ``web.results``
    with ``title`` / ``url`` / ``description`` / ``meta_url.hostname``. A missing
    ``web``/``web.results`` is MALFORMED (SearchUnavailable); ``web.results: []`` is a
    valid EMPTY result ([]).
    """

    name = "brave"

    def __init__(self, endpoint: str | None = None, credential_name: str = CREDENTIAL_ENV,
                 max_retries: int = DEFAULT_MAX_RETRIES):
        super().__init__(endpoint=endpoint if endpoint is not None else (_env(ENDPOINT_ENV) or BRAVE_ENDPOINT),
                         credential_name=credential_name, max_retries=max_retries)

    def _params(self, query: str, limit: int) -> dict:
        return {"q": query, "count": min(int(limit), 20)}

    def _headers(self, api_key: str) -> dict:
        return {"X-Subscription-Token": api_key, "Accept": "application/json"}

    def _extract(self, data: dict, limit: int) -> list[dict]:
        web = data.get("web")
        if not isinstance(web, dict):
            raise SearchUnavailable("malformed Brave response: no 'web' object")
        results = web.get("results")
        if not isinstance(results, list):
            raise SearchUnavailable("malformed Brave response: 'web.results' is not a list")
        items: list[dict] = []
        for r in results[: int(limit)]:
            if not isinstance(r, dict):
                continue
            hostname = ""
            mu = r.get("meta_url")
            if isinstance(mu, dict):
                hostname = str(mu.get("hostname") or "")
            items.append({
                "title": r.get("title"),
                "url": r.get("url"),
                "description": r.get("description"),  # LiveSearchAdapter maps description -> snippet
                "source": hostname,
                "published": r.get("page_age") or r.get("age") or "",
                "kind": "url",
            })
        return items


def _default_provider() -> SearchProvider:
    sel = _env(PROVIDER_ENV, "brave").lower()
    if sel == "generic":
        return HttpJsonSearchProvider()
    return BraveSearchProvider()


class LiveSearchAdapter:
    """
    Real provider-backed live search. Maps untrusted provider results into sanitised
    `SearchResult`s and NEVER returns fixture results.
    """

    name = "live"

    def __init__(self, provider: SearchProvider | None = None,
                 max_results: int = DEFAULT_MAX_RESULTS, timeout: float = DEFAULT_TIMEOUT_SECONDS):
        self.provider = provider or _default_provider()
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
            url=url,
            publication_date=str(item.get("published") or item.get("date") or ""),
            access_level=access,
            permitted_use="citation_only",
            snippet=sanitize_retrieved_text(snippet_raw),
            selection_reason=sanitize_retrieved_text(str(item.get("selection_reason") or "live web search result")),
            supports=sanitize_retrieved_text(str(item.get("supports") or "")),
            contradicts=sanitize_retrieved_text(str(item.get("contradicts") or "")),
            citation={"title": title, "url": url, "source": publisher,
                      "retrieved_at": retrieved_at, "accessed": access,
                      "provenance": "live_search"},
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
