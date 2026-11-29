# ADR-0137 — Fills → shared metrics ledger + application metric parity

- **Status:** Proposed (repository + fixtures only; DARK; STOP before merge — Sponsor review required)
- **Date:** 2026-11-29
- **Area:** GuvFX-TIM research/market-data foundation + analytics/backtests parity
- **Depends on:** **#713** (`research/market_data/order_state.py`, `metric_parity.py`, ADR-0136) — **unmerged**. This change is stacked on the reviewed #713 head `b19a65c0`; the integration diff is reviewable on top of it. Do not merge this before #713.

## Context

Packet J found the integration gap: `metric_parity` computes from a realised-P&L event ledger, while Strategy Lab and reporting use different inputs and observation points. A standalone fixture proves the *calculation*; it does not prove the three **application paths** agree. This packet connects reconciled fills to one canonical ledger and proves agreement through the actual code paths.

## Decision

### 1. Versioned fills → ledger bridge — `research/market_data/fill_ledger.py`
Turns a reconciled intent/order/acknowledgement/fill stream into a **versioned, timestamped realised-P&L ledger** (`ledger_version "1.0"`, `curve "realised_only"`). Pinned conventions:
- **Inventory / cost basis:** weighted-average cost (WAC) per symbol.
- **Realised P&L** is recognised at a position-**reducing** fill: `closed_qty × (fill_price − avg_cost) × direction`.
- **Fees** are attributed to the round-trip and realised **at close** (a reducing fill releases the proportional share of the position's accumulated open fees plus its own fee). An **open position** at period end contributes **nothing** to the realised curve — its fees are deferred to its eventual close. This matches the broker `Trade` model (commission lives on the closed trade) and reporting (counts only closed trades).
- **Ordering rule:** `(time_utc, sequence)`, deduplicated by `event_id`; an identical re-delivery is idempotent, a **conflicting** duplicate (same id, different payload) is rejected. Each ledger event's id is `"ledger:<fill id>"` (stable, tied to its fill).
- **Provenance:** every ledger event carries `{order_id, fill_event_id, closed_qty, avg_cost, fill_price}`.
- **Equity** = `start_equity + Σ realised net`; **net return** = `Σ realised net / start_equity`; **max drawdown** = peak-to-trough on the realised equity curve. A position **flip** (a fill crossing through zero) and multi-currency are **out of scope for v1** (flip rejected).
- Float-free (`Decimal`, canonical strings). `to_metric_ledger` projects to the `metric_parity` ledger; `ledger_digest` pins it.

### 2. Realised-only equity curve + mark-to-market note
The parity proof uses the **realised-only** curve (explicitly labelled `curve: "realised_only"`): equity steps only at realised P&L events; open positions are not marked. **Mark-to-market** equity would add, at each boundary, `open_qty × (mark_price − avg_cost)` using price marks; GuvFX's existing broker-equity curve (`analytics/equity_snapshots.py`) already reports MTM equity from broker-reported marks, and reporting's drawdown already uses the **trade-only** curve (deposits excluded) — the realised-only convention here matches that trade-only curve, so existing report semantics for callers/records using a different (MTM / balance) curve are preserved.

### 3. Parity through the three real application paths
One frozen fill stream → one ledger → the three **actual** functions, compared at the same observation boundaries (per closed round-trip):
- **replay** — `research.market_data.metric_parity.compute_metrics` (Decimal).
- **Strategy Lab** — `backtests.strategy_lab._max_drawdown` (the evaluator's **own** drawdown helper, the one that produces `StrategyLabResult.max_drawdown`), driven on the realised cumulative.
- **reporting** — `analytics.portfolio._closed_trade_stats` over **real `Trade` DB rows** built from the ledger (`profit = gross`, `commission = −fee` ⇒ `_net = realised net`).

All three share the peak-to-trough-on-cumulative drawdown convention, so they agree on **realised net P&L** and **max drawdown (money)**; the starting-equity offset cancels. Equity and net return are the replay/ledger representation (they need a starting equity). Precision is kept exact internally (Decimal) and compared at the **display boundary (2 dp)**, matching the float application paths.

**Expected vs actual (committed fixture):**

| metric | expected | replay | strategy_lab | reporting |
| --- | --- | --- | --- | --- |
| realised net P&L | 371.00 | 371.00 | 371.00 | 371.00 |
| max drawdown | 305.00 | 305.00 | 305.00 | 305.00 |

Replay additionally: final equity 100371.00, net return 0.37%. Fixture digest (`ledger_digest`): `3889a83c…d3d5d6`.

## Consequences / remaining integration gaps (reported, not hidden)

Parity is **proven** for realised net P&L and max drawdown through the three real functions. Two gaps remain before the paths consume the canonical ledger **natively** in production:

1. **Namespace collision.** The ledger code lives in the repo-root `research` **namespace** package (`research/market_data/*`, no `__init__`), which the Django process cannot import as `research.market_data` because the backend ships its own regular package `backend/research/` that shadows the name (a regular package always wins). The integration test loads the modules by file path into `sys.modules` as a shim and documents this. **Remaining work:** relocate/package the canonical modules to an importable location so reporting / Strategy Lab can consume the ledger without the shim.
2. **End-to-end ingestion.** Strategy Lab does not ingest a fill stream (it simulates a rule over bars); only its drawdown **helper** is shared here. Reporting consumes `Trade` rows, not the ledger directly (the test synthesises the rows from the ledger). **Remaining work:** a `ledger → Trade`/report adapter and a Strategy-Lab fill-ingestion (or agent-emitted ledger) entry point for native end-to-end consumption. A position **flip** and multi-currency are deferred to a later ledger version.

Scope: repository + synthetic fixture only; no scheduling; sealed EURUSD forward window untouched. New surfaces are **Amber** → ADR + Sponsor review before merge.

## Verification
- `tests/test_market_data_fill_ledger.py` (pure Python) — **13 tests**: ledger shape, four realised events + open-position exclusion, fee-at-close, provenance, partial-fill averaging, projected metrics vs hand-calc, pinned digest, order-independence, idempotent + conflicting duplicates, flip rejected, and negatives. CI: additive `market-data-foundation` step.
- `backend/backtests/tests_metric_parity_integration.py` (Django, real `Trade` rows) — **4 tests**: three-path agreement vs hand-calc, open-position exclusion, duplicates/out-of-order ledger stability, checkpoint recovery. Runs in the existing `backend` CI job.
- #713's own suites unaffected (order_state 18, metric_parity 12).
