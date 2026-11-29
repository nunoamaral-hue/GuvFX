"""
Replaceable source-search adapter.

A `SearchAdapter` turns a research question into ranked candidate sources.  The
default `FixtureSearchAdapter` is deterministic and offline; original papers,
official statistics and broker documentation are prioritised.  A `LiveSearchAdapter`
seam exists but is inert (external search credentials and live discovery are
outside this build).  Retrieved snippets are sanitised on the way out.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Protocol

from research_library.fixtures_data import FIXTURE_CORPUS
from research_library.sanitize import sanitize_retrieved_text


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

    def to_dict(self) -> dict:
        return asdict(self)


class AdapterNotConfigured(RuntimeError):
    """Raised when a requested adapter cannot run (e.g. live search without credentials)."""


class SearchAdapter(Protocol):
    name: str

    def search(self, question: str) -> list[SearchResult]:
        ...


# Lower number = higher priority. Original research and official sources first.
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


class LiveSearchAdapter:
    """Inert seam for live discovery — external credentials are outside this build."""

    name = "live"

    def search(self, question: str) -> list[SearchResult]:
        raise AdapterNotConfigured(
            "live search requires external credentials and is not configured in this build"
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
