# TIM IS6FX #50 — gated, historical-only tick export entry point (GFX-TIM-IS6-50-TICKS)

> **STOP line.** Library + fake-MT5 fixtures only. **DISABLED by default. No merge, rollout, or real tick
> retrieval.** A real read is a separate Sponsor-gated operator step. Scheduling + trading stay off; the
> prospective evaluator stays idle; the EURUSD forward window `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` stays
> sealed.

`research/market_data/tim_is6_50_tick_runner.py` (`run_historical_tick_export` + a `main()` CLI) is the single
operator entry point that ties the #729 orchestration (`export_ticks`) to the #730 real transport
(`Mt5TickAdapter`) behind a **gate** and a **historical-only** guard. It performs ONE bounded, read-only historical
tick export and returns the contract-valid series + metadata-only provenance for the operator to retain
(`internal_research_only`). It does **not** schedule, trade, or touch the evaluator.

## Gate — disabled by default (fail-closed)
- Without `activate=True` **and** an injected `mt5_client`, the entry point performs **no read**: it returns a
  `{"status": "DISABLED", "read_performed": false, ...}` verdict with **zero** adapter construction and **zero** MT5
  touch. The CLI prints DISABLED and exits `rc=1`.
- The real `MetaTrader5` module is **never imported at module scope** (AST-asserted); the CLI imports it **lazily,
  only when `--activate` is passed**. Tests inject a fake MT5 and run with external network blocked.

## Historical-only guard (fail-closed, before the gate)
Inputs are validated **before** the gate, so even a disabled call reports a malformed or non-historical request:
- **Ends before the sealed window** — `end_utc` must be at or before the sealed forward window open
  (`2026-11-30T00:00:00Z`), for **every** symbol (not only EURUSD) — the leakage barrier.
- **Not in the future** — `end_utc` must not exceed `now` (injectable for deterministic tests).
- **Bounded span** — `end − start` ≤ `max_span_seconds` (default ~32 days); a larger batch is refused so the
  operator narrows it. Half-open `[start, end)`, `start < end`.
- **Verified symbol only** — the canonical symbol must be in `tim_is6_50_tick_export.VERIFIED_SYMBOLS`.

All the #730 adapter guards still apply on the activated path (identity bracket, native-symbol binding, bounded
request/response, read-only, broker-server→UTC offset), and the #731 contract preserves distinct same-millisecond
ticks via `intra_ms_seq`.

## CLI (DISABLED by default)
```bash
# DISABLED (no read, rc=1) — the safe default:
python -m research.market_data.tim_is6_50_tick_runner \
    --symbol EURUSD --start 2026-11-26T08:00:00Z --end 2026-11-26T16:00:00Z \
    --offset-seconds <from approved evidence> --commit <rev>

# A real read is a SEPARATE Sponsor-gated step; it additionally requires --activate (which lazily imports
# MetaTrader5 on the #50 host) and a reachable agent. Output is metadata-only (status + provenance; never prices,
# never the raw login).
```

## First sample + prerequisites (each separately Sponsor-gated; this entry point runs none of them)
First EURUSD bid/ask sample: account **#50**, server `IS6Technologies-Live`, `EURUSD` → `EURUSD.std`,
`[2026-11-26T08:00:00Z, 2026-11-26T16:00:00Z)` — one winter session, strictly before the sealed window.

Remaining real-sample prerequisites (unchanged by this PR; see the linked docs):
1. **Agent reachability** — the authorized caller must reach the #50 agent on `:8788`. The connectivity diagnosis
   found the agent up but the authorized Mac blocked at the **Tailscale ACL** (grants the Mac only `:22`); run from
   the backend (which already has the `:8788` grant + credential) or add the one ACL grant. See the Programme
   Control connectivity entry.
2. **Evidence-sourced offset** — supply `--offset-seconds` from approved timezone evidence; **no verified IS6-Live
   winter offset exists in-repo**. Confirm it with a RULE-11 positive+negative control. See
   `docs/TIM_IS6_50_MT5_TIMESTAMP_SEMANTICS.md`.
3. **Managed credential** — the agent token (`GUVFX_AGENT_TOKEN`) is supplied to the transport by its launch
   context, never a CLI argument, never printed.

XAUUSD (and other instruments) reuse this same entry point once their broker-native mapping + price digits are
added to `VERIFIED_SYMBOLS` (see `docs/TIM_IS6_50_MT5_TICK_ADAPTER.md`).
