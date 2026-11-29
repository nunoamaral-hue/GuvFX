# ADR-0134 — Research Library replaceable live search provider

- **Status:** Accepted — provider seam wired but **INERT** (no approved provider credential configured); the live UI proof is **PENDING** a credential + a deployed authenticated test environment. Scheduling DISABLED. Repository + fixtures only. STOP before merge.
- **Ticket:** GFX-TIM-RESEARCH-LIBRARY-LIVE-SEARCH
- **Approving record:** Notion *TIM Programme Control and Research Operations* — "Real web search in the GuvFX Research Library".
- **Builds on:** ADR-0133 (Research Library), ADR-0132 (Strategy Lab), both merged to main (`20edcc2b`, `be03fae5`).

## Context

The prior proof passed real search results from an external agent into the merged code. This change must let a **user initiate the search from GuvFX itself** through a real provider. The packet's fallback: if no approved provider/credential is available, complete the integration + fixtures and report the exact blocker, marking the live proof pending.

**Provider decision (reconciled):** GuvFX has **no approved external search provider and no governed credential configured** — no `SEARCH_PROVIDER`/API-key in settings, environment, or `docs/SECRET_INVENTORY.md`. Therefore the live adapter is inert and the live UI proof is pending.

## Decision

Extend the replaceable adapter in `research_library/search_adapter.py`:

- **`SearchProvider` protocol** + **`HttpJsonSearchProvider`** — the real provider. Credential resolved **server-side** via the governed `core.credentials.resolve_secret` (fail-closed, never logged/substituted). Sends **only** the query + result limit; bounded timeout + retries; rate-limit (HTTP 429) handling. **Inert** (`AdapterNotConfigured`) without `RESEARCH_LIBRARY_SEARCH_ENDPOINT` + credential.
- **`LiveSearchAdapter`** (name `live`) — maps untrusted provider results into sanitised `SearchResult`s: every text field through `sanitize_retrieved_text`; canonical URL preserved but **scheme-validated** (http/https only; `javascript:` dropped); access level labelled `snippet`/`metadata_only` (**never `full_text` from a search**); `permitted_use = citation_only`; retrieval timestamp recorded. **Never returns fixture results.** Raises `SearchUnavailable` on provider failure.
- **API/UI:** `DiscoverSerializer.adapter_name` is now a `fixture`/`live` choice; `LibraryDiscoverView` returns **503 `live_search_unavailable`** (clear, honest) on `AdapterNotConfigured`/`SearchUnavailable`, never a fixture fallback. The `/analytics/research-library` page gains a **Fixture / Live source selector** so a user initiates the search from GuvFX.
- **Fixture mode is unchanged** (default) and remains available for automated tests.

## Consequences

- Credentials stay server-side (governed resolver); retrieved content is treated as untrusted (sanitised, citation-only, access-labelled, URL-scheme-validated); the sealed EURUSD forward window is untouched (the proposer is unchanged); scheduling is disabled.
- **Pending (Sponsor/infra-gated):** an approved provider + governed credential, and a deployed authenticated test environment with the merged code, to run the real search from the GuvFX UI and capture the receipt + screenshot. A script replay / out-of-band search does not count for that acceptance.

## Verification

`research_library/tests.py` (fixtures / injected fake provider — **no network**): provider response mapping; sanitation of all provider fields; `javascript:` URL dropped; access-level labelling; `citation_only` + fail-closed full-text; result-limit; empty results; unavailable (inert adapter → 503); runtime failure → `SearchUnavailable`; unknown adapter → 400; owner isolation; and **live-result citation survival** discovery → Strategy Lab spec. Backend suite green (29 tests); frontend ESLint clean + `next build` green (parity OK).
