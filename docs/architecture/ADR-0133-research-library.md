# ADR-0133 — Research Library: sources, replaceable search adapter, cited-hypothesis proposer

- **Status:** Accepted — DARK (repository + fixtures only; no external search credentials, no scheduled discovery, no live execution).
- **Ticket:** GFX-TIM-RESEARCH-LIBRARY
- **Approving record:** Notion decision *"Continuous learning and controlled execution"* (29 November 2026), on *TIM Programme Control and Research Operations* — "Research Library and online source discovery" workstream.
- **Independence:** built on `main`, NOT stacked on the unreviewed Strategy Lab branch (PR #709). The link into Strategy Lab is at the *spec-payload contract* level (the proposer emits a Strategy Lab specification-submission payload); no import of the Strategy Lab models. ADR-0132 is reserved by #709, so this is numbered 0133.

## Context

Strategy Lab (ADR-0132) turns a test specification into a deterministic verdict. The Research Library supplies the *front* of that pipeline: sources the user already has, and sources found online for a research question, turned into cited, editable hypotheses. The build must demonstrate the capabilities with fixtures only and keep external search credentials, scheduled discovery and live execution out of scope.

## Decision

New Django app `research_library` (separation of concerns):

1. **Models** (`0001_initial`): `ResearchSource` (kind, title, author/publisher, publication + retrieval dates, edition, url, document sha256, structured `citation`, page refs, `permitted_use`, `access_level`, selection reason, supports/contradicts, snippet, `full_text`), `SourceDiscoveryQuery`, and `CitedHypothesis` (claim, rule, baseline, required/available data, gaps, status, citation, `spec_payload`). **Fail-closed storage:** `ResearchSource.save()` discards `full_text` unless `permitted_use == store_full_text`, so citation-only material is never stored.
2. **Two entry points** (owner-scoped `/api/library/`): `sources/` (add a source I have) and `discover/` (find sources online).
3. **Replaceable search adapter** (`search_adapter.py`): a `SearchAdapter` protocol with a deterministic offline `FixtureSearchAdapter` (default) that prioritises original papers, official statistics and broker documentation, tracks read access (`full_text` / `snippet` / `metadata_only`) and surfaces contradictory findings; a `LiveSearchAdapter` seam exists but is **inert** (`AdapterNotConfigured`).
4. **Cited-hypothesis proposer** (`proposer.py`): turns a supported claim into a hypothesis with a frozen rule, trivial baseline, explicit `required_data` and the `gaps` that block it. When every input is available it emits a Strategy Lab `spec_payload` (origin=library) **carrying the citation**; a macro event-study claim (e.g. "gold vs US inflation surprises") is **blocked** because point-in-time releases and historical forecasts are not yet modelled. The proposer consumes only **structured** inputs — never retrieved free text — so an injected instruction in a source cannot steer it. Proposed spec windows are held to the sealed-forward-window barrier.
5. **Retrieved text is research material** (`sanitize.py`): instruction/role markers are detected and neutralised on storage/display, and no retrieved text reaches a control path.
6. **Frontend**: a `/analytics/research-library` route with both entry points, the propose flow and the spec payload; a nav entry; registered in `parity/routes.json`.

## Consequences

- The sealed EURUSD forward window is excluded by construction (independent barrier mirroring the Lab's; unified when #709 lands).
- Citations survive from discovery through to the Strategy Lab specification payload (tested).
- No external search credentials, scheduled discovery, or live execution; the live adapter is inert.
- When #709 merges, the Library's `spec_payload` can POST straight to `/api/backtests/lab/specs/`; the duplicated sealed-window constant is then unified.

## Verification

`backend/research_library/tests.py` (19 tests, fixtures only): add-source (full-text vs citation-only fail-closed), fixture discovery (prioritisation + access level + contradictory findings), ready vs blocked proposals, citation survival discovery→spec, sealed-window refusal, retrieved-text sanitation + proposer-ignores-text, cross-user denial, inert live adapter, and the API flow. Backend green; frontend ESLint clean + `next build` green (parity passes).
