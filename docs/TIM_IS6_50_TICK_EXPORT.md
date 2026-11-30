# TIM IS6FX #50 — read-only historical bid/ask tick export (GFX-TIM-IS6-50-TICKS)

> **STOP line.** Library + synthetic fixtures only. **No merge, deployment, or any real retrieval.** The real
> `copy_ticks_range` read against the #50 terminal is a separate Sponsor-gated step (it reuses the bar path's
> agent-authenticated transport and the #50 identity binding). Scheduling + trading stay off; the prospective
> evaluator stays idle; the EURUSD forward window `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` stays sealed.

`research/market_data/tim_is6_50_tick_export.py` reads broker **ticks** (not bars) over an explicit half-open UTC
interval for an explicit symbol and emits a paired **bid/ask quote series** that validates against the merged
`tim_bid_ask_quote_contract_v1` contract, plus a metadata-only **provenance** receipt. The Sponsor has authorized
internal retrieval and retention of historical IS6FX MT5 data (EURUSD, XAUUSD, and other available instruments)
for internal research only.

## Guards (all fail-closed)
- **Explicit symbol** — only a VERIFIED canonical→broker-native mapping (currently `EURUSD` → `EURUSD.std`, 5 digits).
- **Explicit half-open UTC bounds** `[start, end)` — `start < end`; a tick at exactly `end` is excluded.
- **Bounded request/response** — an explicit positive `timeout_s` and a hard `max_ticks` cap; a truncated response is
  **refused** (`ResponseLimitError`), never silently dropped.
- **Sealed EURUSD window** — a `EURUSD` interval overlapping the sealed forward window is **refused**
  (`SealedWindowError`). (The window is EURUSD-specific; it does not gate other symbols.)
- **Identity bracket** — the #50 `(login, server, trade_mode)` is verified BEFORE and AFTER and on the response echo
  (reusing the bar path's checks); the raw login is compared constant-time and **discarded** (never in output/logs).
- **Same-timestamp preservation** — distinct ticks in the same second keep distinct millisecond `event_time_utc`;
  distinct ticks that share a **millisecond** keep distinct `intra_ms_seq` (an additive within-ms ordinal), so the
  contract keys quotes by `(event_time_utc, intra_ms_seq)` and preserves them (MT5's own `copy_ticks_range` example
  returns same-`time_msc` ticks). Byte-identical ticks (same ms + price) are deduped; nothing is silently dropped or
  refused for sharing a millisecond.
- **No execution** — `fill_source` is `modeled_from_quotes` only; nothing here places/sizes/approves an order.

## Output
`export_ticks(...)` returns `{"status", "quote_series"?, "provenance", "contract_summary"?}`:
- `quote_series` — the contract series (`schema_version`, `representation=bid_ask_quote`, `source_id`,
  `canonical_symbol`, `broker_native_symbol`, `timeframe`, `price_basis=bid_ask`, `fill_source`,
  `expected_step_seconds`, `max_stale_seconds`, `quotes[{event_time_utc(ms), bid, ask}]`). It passes
  `tim_bid_ask_quote_contract_v1.validate_quote_series`.
- `provenance` — source identity, bounds, `price_digits`, `timestamp_precision="millisecond"`, counts, coverage
  verdict, and the login-free identity bracket. No prices-as-secrets, no raw login, no order fields.
- `status` is `OK` (series emitted, coverage `COMPLETE`), `INCOMPLETE` (series emitted but coverage gaps exceed
  `max_stale_seconds` — the series is **retained** with provenance `coverage_status=INCOMPLETE`, so a caller never
  reads `OK` for a series that would itself quarantine on re-validation), or `EMPTY` (no ticks in range — a valid
  outcome, not an error).

## First sample (parameters; the live read is Sponsor-gated)
- Account **#50**, login `51763832`, server `IS6Technologies-Live`; symbol `EURUSD` → broker-native `EURUSD.std`.
- Interval `[2026-11-26T08:00:00Z, 2026-11-26T16:00:00Z)` — a single session, strictly **before** the sealed window.
- Suggested bounds: `expected_step_seconds` and `max_stale_seconds` chosen from the session's expected tick density
  (e.g. `1` / `60` for a liquid FX session); `timeout_s` explicit positive; `max_ticks` a safe cap for an 8h window.

Invocation (with the Sponsor-gated agent-authenticated transport — the same transport the bar path uses; this PR
ships only the synthetic fake transport):

```python
from research.market_data import tim_is6_50_tick_export as TX
out = TX.export_ticks(
    transport,                               # authenticated #50 transport (Sponsor-gated; NOT in this PR)
    symbol="EURUSD",
    start_utc="2026-11-26T08:00:00Z", end_utc="2026-11-26T16:00:00Z",
    code_commit="<rev>", expected_step_seconds=1, max_stale_seconds=60,
    max_ticks=2_000_000, timeout_s=30.0,
)
# out["quote_series"] validates against tim_bid_ask_quote_contract_v1.validate_quote_series;
# out["provenance"] is the metadata-only receipt. The token lives in the transport, never here.
```

## Supporting XAUUSD (and other instruments)
The same exporter supports XAUUSD **once its mapping and contract specs are verified** — no code change beyond one
entry in `VERIFIED_SYMBOLS`:
1. Verify the broker-native symbol for gold on the #50 terminal (e.g. `XAUUSD` → `XAUUSD.std` or the broker's actual
   suffix) and its **price digits** (metals typically 2–3) and tick size against the broker's contract specs.
2. Add `"XAUUSD": {"broker_native": "<verified>", "asset_class": "metal", "digits": <verified>}` to
   `VERIFIED_SYMBOLS`. An unverified symbol is refused (`SymbolError`) until then.
3. The EURUSD sealed-window rejection does **not** apply to XAUUSD (it is EURUSD-specific); all other guards
   (identity bracket, half-open bounds, limits, metadata-only, no execution, same-timestamp preservation) apply
   unchanged. Pick a `timeframe`/`expected_step_seconds`/`max_stale_seconds` appropriate to the instrument's density.

**Retention** is internal-research-only (`internal_research_only`); the exported series + provenance are retained
by the authorized operator. Retention adequacy is unmeasured until validated against the contract's coverage verdict.
