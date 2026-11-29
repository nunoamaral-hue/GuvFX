# ADR-0135 — Bid/ask quote-tick contract + deterministic tick→bid-bar replay

- **Status:** Proposed (repository + fixtures only; DARK; STOP before merge — new contract surface = Amber, Sponsor review required)
- **Date:** 2026-11-29
- **Area:** GuvFX-TIM market-data foundation (`research/market_data`)
- **Supersedes / conflicts:** none. Additive sibling of the v1 `bid_ohlc` bar export contract (`research/market_data/contracts.py`); touches no existing module, fixture or validator.

## Context

The native v1 market-data export contract models **bid OHLC bars only** (`representation=bid_ohlc`, `price_basis=bid`, timeframe M1). The GuvFX-TIM roadmap ("extend the existing benchmark and replay work") calls for **bid/ask quote ticks** and **deterministic benchmark/replay** checks so that research/replay sees the same, reproducible inputs and derived bars. A quote-tick representation is the prerequisite for later spread/slippage realism; it does not change the registered EURUSD study, authorise new dependencies, data acquisition, or live execution.

The whole contract library is deliberately **pure Python, dependency-free, and float-free** (`UtcInstant` avoids binary floating point entirely). The tick contract keeps that discipline.

## Decision

Add `research/market_data/tick_contracts.py` — a self-contained, dependency-free module.

### Record shape — a bid/ask quote-tick export
`{schema_version:"1.0", representation:"bid_ask_tick", symbol, source_id, account_scope, price_basis:"quote", range_start_utc, range_end_utc, range_semantics:"[start,end)", ticks:[…], limitations:[…]}`. Each tick: `{sequence, time_utc, bid, ask, bid_size?, ask_size?}`.

### Timestamp precision
`time_utc` is a **canonical UTC 'Z' instant with any number of sub-second digits**, parsed by the existing `parse_canonical_utc_instant` into a `UtcInstant` (integer epoch second + normalised decimal-digit fraction). No float, no dependence on CPython's int↔str digit limit. Comparison is exact. The range bounds are parsed the same way; the range is **half-open `[start,end)`** and every tick must satisfy `start ≤ t < end`.

### Ordering
Ticks must be **strictly increasing in `time_utc`** (exact `UtcInstant` comparison) **and** strictly increasing, unique, non-negative integer `sequence`. A tie or inversion in either is a contract error — the export is rejected, not reordered.

### Duplicate and gap treatment
- **Duplicates:** a repeated `sequence` is rejected (`sequence must be unique`); a non-increasing `time_utc` is rejected. The contract does **not** silently de-duplicate — a duplicate is a producer error surfaced at validation. (Duplicate *delivery* at the execution layer is handled separately by the order-state reconciler, ADR-0136, by event id.)
- **Gaps:** the contract is **gap-tolerant by construction** — ticks are sparse events, so a minute with no tick simply produces **no bar** (see bar availability). There is no interpolation and no "missing tick" error; absence of ticks is absence of bars, never a fabricated value.

### Bar availability (replay)
`replay_ticks_to_bid_bars(export)` derives **M1 bid OHLC bars point-in-time**: a bar for minute `m` is built **only** from ticks whose whole-second minute floor equals `m` (sub-second fraction never carries a tick into another minute). `open` = first bid in the minute (input order), `close` = last, `high`/`low` = max/min bid (ties resolve to the first occurrence). A minute with no tick yields **no bar** — bar availability follows tick availability, so the replay can never invent a bar where no quote existed. Prices are the ticks' own canonical decimal **strings**, emitted verbatim (no float, no reformatting).

### Replay digest (deterministic benchmark)
`replay_digest(bars)` = `sha256` over canonical JSON of the replayed bars. Identical inputs always yield the same digest; the test pins a **golden** digest (`30640b5e…188f75`) so any change to the replay output is caught. `validate_replayed_bars` checks the output's own structural invariants (dense/ordered sequence, minute-aligned, in-range, `low ≤ open/close ≤ high`) on decimal-string terms — deliberately **not** the native-bar v1 validator, which requires numeric (float) OHLC.

### Non-crossed + positivity
`ask ≥ bid`; both are canonical positive decimals (`^[0-9]+\.[0-9]{1,12}$`, value > 0); sizes are canonical non-negative integers. The prohibited-key scan (credentials/account numbers) runs over the whole payload. Error messages never echo payload values.

### CI (additive — flagged Amber)
One discover step added to the `market-data-foundation` job: `python -m unittest discover -s tests -p 'test_market_data_tick_contract.py'`. It only **adds** coverage; it changes no existing step and cannot weaken the gate.

## Consequences

- A reproducible quote-tick input and a byte-stable derived-bar benchmark exist, independent of any live data source. No scheduling; the sealed EURUSD forward window is untouched (the replay is over synthetic fixtures only).
- A new contract surface is **Amber**: this ADR + Sponsor review are required before merge. A real quote-tick source and the tick↔native-bar reconciliation are **separate, later** packets.
- QuantStats / external reporting libraries are **not** introduced (not an authorised dependency); metric parity (ADR to follow) is proved against hand-calculated expectations in pure Python.

## Verification

`tests/test_market_data_tick_contract.py` (pure Python, no network, no DuckDB) — **20 tests**: positive fixture validates; replay matches expected OHLC; determinism (two runs identical); pinned golden digest; point-in-time (dropping a later minute's ticks leaves earlier bars byte-identical); replayed-bar structural validation; and negatives — crossed quote, non-monotonic time, duplicate / non-increasing sequence, tick at range end, tick before range start, non-canonical/zero price, bad size, unknown export/tick field, empty ticks. Existing `market-data-foundation` (141) + `research-foundation` (35) suites unaffected.

Fixtures: `tests/fixtures/market_data/tick/synthetic_bid_ask_ticks_v1.json` (+ `negative/crossed_quote.json`).

## Review fixes (2026-11-29)

Two low-severity findings from the #712 review (one author, one independent subagent review), both now fixed on the branch:

1. **Minute-aligned range bounds enforced.** `validate_tick_export` previously accepted a sub-minute `range_start_utc`/`range_end_utc` (it parsed with `parse_canonical_utc_instant`), which was inconsistent with the minute-floored replay bars — `validate_replayed_bars` would then reject the module's *own* replay output whose first bar's minute label preceded a non-aligned start. Range bounds are now required to be minute-aligned (`MINUTE_UTC_RE`, matching the M1/v1 intent and the fixtures), so the three functions agree on every accepted input.
2. **`replay_ticks_to_bid_bars` is self-validating.** It now calls `validate_tick_export` first, so it is fail-closed on any input: a bad price raises `ContractError` (not a raw `decimal.InvalidOperation`) and an out-of-order export is rejected rather than producing a silently-wrong `open`/`close`. The "caller must validate first" precondition is now enforced, not merely documented.

Tests: **22** (adds non-minute-aligned-range rejection and replay self-validation). Pinned golden digest unchanged (the fixture is already minute-aligned and valid).
