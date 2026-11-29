# ADR-0136 — Deterministic benchmark/replay: frozen-ledger metric parity + order-state reconciliation

- **Status:** Proposed (repository + fixtures only; DARK; STOP before merge — Sponsor review required)
- **Date:** 2026-11-29
- **Area:** GuvFX-TIM research/market-data foundation (`research/market_data`)
- **Relation:** extends the existing benchmark/replay work (ADR-0135 tick contract). Additive; touches no existing module, fixture or validator. Independent of the live-search PR (#711) and the tick PR (#712).

## Context

The GuvFX-TIM roadmap asks for two deterministic cross-checks over **frozen, synthetic** fixtures, so that research, replay and reporting agree at the same observation boundaries before any real data or execution is involved:

1. **Metric parity** — one frozen event ledger with hand-calculated expected equity, net return and maximum drawdown; QuantStats named only as an *optional* independent cross-check.
2. **Execution simulator** — order-state reconciliation fixtures and a deterministic replay covering partial fills, duplicate or out-of-order reports, and restart recovery, verifying identical order states, positions and PnL without double-counting fills.

Both must honour the library's standing discipline: pure Python, **no new dependency**, **float-free**. QuantStats is therefore **not** introduced (it is not an authorised dependency); the expected metrics are hand-derived and asserted in pure Python.

## Decision

### Metric parity — `research/market_data/metric_parity.py`
A frozen ledger is an immutable, strictly-ordered series of realized-PnL events applied to a starting equity. `compute_metrics` folds it (all money as `decimal.Decimal`, emitted as canonical strings) into an equity curve, peak curve, net return and maximum drawdown (absolute and ratio; ratios quantized at 1e-12, ROUND_HALF_EVEN). The fold rejects duplicate `event_id`, non-increasing `sequence` and non-increasing `time_utc`. **Parity properties:** the metrics equal the hand-calculated expectations, and are **path-independent** — folding the whole ledger equals a replay resumed from a mid-ledger checkpoint (`fold`→`finalize` on a shared, serialisable `LedgerState`). A pinned `metrics_digest` makes any change visible.

### Order-state reconciliation — `research/market_data/order_state.py`
A synthetic stream of `intent` / `order` / `acknowledgement` / `fill` events (stable `event_id`, `order_id`, `symbol`, `side`, `size`, `price`, `fee`, timestamp, sequence) is folded into order states, positions and realized PnL. The reconciler is:
- **idempotent** — a repeated `event_id` is ignored (no double-counting of fills);
- **order-independent** — events are folded in `(time_utc, sequence)` order, so out-of-order delivery reconciles identically;
- **resumable** — the fold state is serialisable, so reconciling a prefix then the suffix equals reconciling the whole stream (restart recovery);
- **status-monotonic** — `intended → working → acknowledged → partially_filled → filled`; a late/duplicate lower-rank event never regresses status; an overfill (cumulative fill > order size) is rejected.

PnL is **cash-basis**: `realized_pnl = Σ(sell proceeds − buy cost) − fees`; it is the true realized PnL when a symbol is flat, and positions are reported so a non-flat book is explicit. A pinned `state_digest` fixes the reconciled summary.

### CI (additive — Amber gate-touch)
Two discover steps added to the `market-data-foundation` job (`test_market_data_metric_parity.py`, `test_market_data_order_state.py`). They only **add** coverage.

## Consequences

- Research, replay and reporting can be checked for parity against frozen, hand-verified references with no live data, broker collection or scheduling. The sealed EURUSD forward window is untouched (fixtures are synthetic and unrelated).
- New surfaces are **Amber**: this ADR + Sponsor review are required before merge. Calibration against separately-authorised broker records and matched quote ticks, and a true per-lot avg-cost PnL, are **later** packets.
- QuantStats / Riskfolio-Lib and any other reporting/optimisation dependency remain **out** until separately decided.

## Verification

- `tests/test_market_data_metric_parity.py` — **10 tests**: hand-calculated equity/net-return/max-drawdown over `frozen_ledger_v1.json`, path-independent replay from checkpoints, pinned digest, recompute stability, and negatives (duplicate id, non-increasing sequence/time, float PnL, prohibited key, empty).
- `tests/test_market_data_order_state.py` — **13 tests**: hand-calculated reconciliation over `canonical_stream_v1.json` (flat book, realized PnL 490.00), out-of-order identical, duplicate fills not double-counted, restart recovery at several checkpoints, partial-then-filled status, pinned digest, and negatives (overfill, unknown-order fill, order field mismatch, prohibited key, bad side, float price, missing field).
- Existing `market-data-foundation` (141) + `research-foundation` (35) suites unaffected.

## Review fixes (2026-11-29, #713)

Independent + author review found no blocking bug; the worthwhile minor findings are fixed:
- **order_state:** a missing ordering field now raises `ContractError` (not `KeyError`) — `_sort_key` checks presence before sorting; a **conflicting duplicate** (same `event_id`, different payload) is **rejected** while an identical re-delivery stays idempotently skipped (dedup now keyed by canonical bytes); an **acknowledgement** symbol is verified against its order; decimal math runs at a fixed wide precision (`localcontext`, prec 60); `finalize` exposes **`all_flat`** and the docstring states `realized_pnl` is cash-basis (true only when flat). Golden `state_digest` updated for the new `all_flat` field.
- **metric_parity:** the direct `fold` (restart) path now screens each event for prohibited keys; `start_equity` must be non-negative. The two modules' duplicate semantics are intentionally distinct: a **frozen ledger rejects all duplicate ids** (append-only artifact), while the **order stream dedups identical re-deliveries** and rejects only conflicting ones (at-least-once delivery).
- Open as a documented limitation: `order_state` "out-of-order tolerance" and "restart recovery" compose only when the restart split is at a time boundary (the realistic crash-resume model); the cash-basis `realized_pnl` is superseded by the weighted-average-cost realised-P&L fills→ledger bridge (ADR-0137) for open-position accounting.

Tests: order_state **18**, metric_parity **12** (adds conflicting-duplicate, missing-field, ack-mismatch, all_flat, prohibited-key-on-resume, negative-start-equity).
