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

`research_library/tests.py` (fixtures / injected fake provider — **no network**): provider response mapping; sanitation of all provider fields; `javascript:` URL dropped; access-level labelling; `citation_only` + fail-closed full-text; result-limit; empty results; unavailable (inert adapter → 503); runtime failure → `SearchUnavailable`; unknown adapter → 400; owner isolation; and **live-result citation survival** discovery → Strategy Lab spec. Backend suite green (44 tests); frontend ESLint clean + `next build` green (parity OK).

## Review update (2026-11-29) — provider hardening + Brave + storage terms

Following the #711 security review, the HTTP layer was hardened and a Brave-specific provider was added:

- **HTTPS enforced** (`_bounded_json_get` refuses a non-https endpoint); **redirects refused** (`allow_redirects=False` — the auth/subscription header never follows a redirect); **response read under a byte cap** (`RESEARCH_LIBRARY_SEARCH_MAX_RESPONSE_BYTES`); **retries bounded** to timeout / HTTP-429 only; the credential and query are never logged.
- **`BraveSearchProvider`** (name `brave`, the default via `RESEARCH_LIBRARY_SEARCH_PROVIDER`): `X-Subscription-Token` auth, `count` (≤ 20), parses `web.results`, maps `description` → snippet and `meta_url.hostname` → source. A missing `web`/`web.results` is **malformed** (`SearchUnavailable`); `web.results: []` is a **valid empty** result.
- **Per-user rate limit** on live search (`RESEARCH_LIBRARY_LIVE_SEARCH_RATE_LIMIT` per window; counts attempts incl. failures) → **429 `rate_limited`**.
- **Provider-terms storage gate:** Brave's standard terms prohibit persisting results; saving live results requires an explicit storage-rights plan, gated by `RESEARCH_LIBRARY_SEARCH_STORAGE_RIGHTS` (default OFF → live results are fetched for transient display only, never saved). A displayed result's citation can still be carried **inline** (title + URL + retrieval timestamp) into a Strategy Lab draft as attribution, not caching.

**Provider recommendation:** Brave Web Search API (`https://api.search.brave.com/res/v1/web/search`). **What GuvFX may persist on the standard plan: nothing from the raw results** — fetch + display transiently; carry only a minimal citation into a user's draft. Persisting titles/URLs/snippets requires a Brave storage-rights plan ("Data for AI" or equivalent) and `RESEARCH_LIBRARY_SEARCH_STORAGE_RIGHTS=1`; confirm with Brave first.

## Storage-off API boundary (2026-11-29) — server-enforced; attestation model

A pre-provisioning review of the storage-off path found that the first safeguard was **not a server-enforced boundary**: `_sanitize_inline_citation` only stripped a citation marked `provenance=live_search` and honoured a client-set `verified=true`. Because the inline `citation` on `POST /api/library/propose/` is **client-controlled** (`ProposeSerializer.citation`, a free `DictField`), a direct request could persist a live result by (1) **omitting/forging `provenance`**, (2) **setting `verified=true`**, or (3) passing provider text via **`source_title`**, which flows into `spec_payload["title"]`.

**Server-controlled vs client-controlled.** `spec_payload` is **server-built** by `proposer.propose` from the *already-sanitised* citation (it is not a serializer field), so it cannot be set directly. `citation`, `source_title`, and `claim` **are** client-controlled.

**Hardened boundary (server-enforced; does not trust client flags).** With `RESEARCH_LIBRARY_SEARCH_STORAGE_RIGHTS` off:
- `_sanitize_inline_citation` strips every provider-shaped field **and** the `provenance`/`verified` markers from an inline citation **unconditionally**; the draft is marked `citation_pending_verification`.
- `propose_from_claim` drops a client-supplied `source_title` on the inline path, so `spec_payload["title"]` falls back to the user's own `claim`.
- `run_discovery` never writes a `ResearchSource` from a `live` search without storage rights (unchanged).

**Separate manual path for canonical citations.** The **only** way to persist a citation is a `ResearchSource` created through `POST /api/library/sources/` (`add_source`) and cited by `source_id`. That is an explicit, user-created record (full text fail-closed at the model `save()`), distinct from the live-search pipeline. The frontend **"I verified this citation from the canonical source"** action now creates a source through this manual path and cites it — it no longer sends an inline `verified` flag.

**Documented attestation boundary.** The server cannot distinguish user-typed text from copied provider text in the two genuinely user-authored inputs — the free-text **`claim`** and the **manual add-source** fields — and treats their submission as the user's attestation. This is acceptable because the compliance invariant GuvFX enforces is *"the live-search pipeline never automatically persists a provider's result, and an inline live result never persists provider fields with storage rights off"*; persisting a canonical citation is always a separate, deliberate, user-attested action. Enabling a confirmed storage-rights plan (`…STORAGE_RIGHTS=1`) is the only switch that lets inline live citations persist as-is.

**Verification (added to `research_library/tests.py`):** direct-submission bypass attempts — omit `provenance`, set `verified=true`, and provider text via `source_title` — each fail to persist (provider fields stripped, `spec_payload["title"]` falls back to the claim); the manual source path persists a cited canonical citation; storage-rights-on still persists inline. Backend suite green (52 tests); frontend ESLint clean + `next build` green.
