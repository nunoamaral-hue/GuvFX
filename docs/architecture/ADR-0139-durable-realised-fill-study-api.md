# ADR-0139 — Durable realised-fill Study API + live-report isolation

- **Status:** Proposed (repository + synthetic fixtures only; DARK; STOP before merge — Sponsor review required)
- **Date:** 2026-11-29
- **Area:** backend `backtests` (Study API), `trading`/`analytics` (isolation)
- **Depends on:** #713 (ADR-0136) → #714 (ADR-0137/0138, native ledger + image packaging). **Dependency order: merge #713, then #714, then this API PR.** Stacked on #714; do not merge before it.

## Context

Packet L proved parity through real entry points; Packet M makes it durable: an authenticated, owner-scoped API to submit a realised-fill study and reload its persisted result, and proper isolation so study/test trades never reach live reports. (The image-level packaging proof — the ledger shipping in the backend image — is ADR-0138.)

## Decision

### 1. Live-report isolation (account-level, single chokepoint)
The live portfolio dashboard scopes with `stage="ALL"` (no `source_stage` filter), so stage alone cannot isolate research trades. Instead: a new `TradingAccount.is_research` flag (default `False`, additive; migration `trading/0023`). `analytics.portfolio.owned_accounts` — the single canonical row source for every live portfolio report (via `resolve_scope`) — now **excludes `is_research` accounts**, so research/study trades never appear in a live report; `research_accounts(user)` is the explicit research scope. Every existing account keeps its exact semantics (default `False`).

### 2. Durable Study API
- **Model `RealisedFillStudy`** (`backtests`, migration `0012`, immutable): `owner`, `idempotency_key` (unique per owner via `rfs_owner_idem_uniq`), `input_digest` (sha256 of the canonical input preimage), `input_ref` (the exact digest **preimage** `{fills, start_equity, symbol, currency}`, retained verbatim — see §3), `ledger_digest`, `accounting_convention` (`realised_only_wac_v1`), `evaluator_version` (`strategy-lab-eval-v1`), `provenance` (per-event order/fill ids), and the **four metrics** as **Decimal** (`realised_pnl`, `final_equity`, `net_return` fraction, `max_drawdown`) plus `start_equity`, `observation_count`.
- **Service `realised_fill_study_api.submit_study(user, …)`** — authenticated, owner-scoped. Validates input **before saving** (size-bounded: ≤ `MAX_FILLS` 10000; shape; positive `start_equity`). **Retry-safe per owner:** the same `(owner, idempotency_key)` + same `input_digest` returns the SAME study; the same key with a DIFFERENT input raises `StudyConflict` (HTTP 409). Build + compute happen before any write, and the create is atomic (a concurrent collision is caught on the unique constraint), so a **partial failure leaves no record**. `get_study` reloads owner-scoped.
- **DRF**: `POST /api/backtests/realised-fill-studies/` (submit), `GET /api/backtests/realised-fill-studies/<id>/` (reload). Authenticated; 403 unauth, 409 conflict, 400 invalid, 404 foreign/absent.
- **Decimal internally, round at display:** metrics are stored exact (Decimal) from the canonical ledger (`fill_ledger` + `metric_parity`); the response adds a `display` block rounded to 2 dp. v1 realised-only convention; mark-to-market, flips and multi-currency remain out of v1.

### 3. Reproduction, not copy-verification (input retention)
A sha256 `input_digest` lets a reader *verify a copy* it already holds; it cannot be inverted to *recover* the input, and the scalar columns re-format it (the `DecimalField(…,5)` turns a submitted `start_equity` of `"100000.00"` into `"100000.00000"`), so neither the input nor the ledger digest is byte-reproducible from the columns alone. The study therefore retains `input_ref` — the **exact preimage** the `input_digest` is taken over (`{fills, start_equity, symbol, currency}`, raw strings verbatim). A cold reader reloads the study, resolves `input_ref`, recomputes `input_digest = sha256(canonical_json_bytes(input_ref))`, rebuilds the ledger from `input_ref["fills"]` under the recorded convention, and recovers the ledger digest and all four metrics **byte-exact** — reproduction from recovered input, not a digest copy. Retention is owner-scoped (this row) and size-bounded at submit (`MAX_FILLS`).

## Parity (submit → reload → compare) + evidence

| metric | expected | study (reloaded) | replay | research reporting |
| --- | --- | --- | --- | --- |
| realised net P&L | 371.00 | 371.00 | 371.00 | 371.00 |
| max drawdown | 305.00 | 305.00 | 305.00 | 305.00 |

Final equity 100371.00; net return **0.371%** before display rounding (0.37% at 2 dp). Ledger digest `3889a83c…`.

## Consequences / remaining gaps
- **Isolation verified** through the real reporting: research-ingested trades (even ingested twice → one set, idempotent) stay out of the live universe (`owned_accounts`), a research scope sees them, and a different user cannot access or ingest them. Live reports preserve prior semantics (an UNKNOWN-stage live trade is still counted).
- The **research-scoped report** is exercised as a scoped query (`research_accounts` + `_closed_trade_stats`); a dedicated research-report endpoint is a follow-up.
- The fill→Trade **ingestion is a new additive path** (not the broker MT5 worker). Flip, multi-currency and MTM are out of v1.
- The backend image build-context change (ADR-0138) requires the **release build command to be updated** (Sponsor-gated); not deployed here.

## Verification
`backend/backtests/tests_realised_fill_study_api.py` — **12 tests**: four-metric persistence + metadata; reload-from-DB; **reproduction from recovered input** (resolve `input_ref` → recompute `input_digest`, ledger digest and all four metrics byte-exact, cross-checked vs replay + research reporting); idempotency; conflict; empty/malformed rejection with no record (partial-failure atomicity); ownership (foreign reload 404, foreign ingest `PermissionDenied`); unauthenticated 401; **API parity** (study/replay/research-reporting agree); **isolation** (ingest-twice one-set, live excludes research, research scope sees it). `manage.py check` clean; `analytics.tests_portfolio` + `backtests.tests_metric_parity_integration` unaffected (154 Django tests OK; 184 research-venv market-data OK). Image-level packaging proof: ADR-0138.
