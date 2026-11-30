# TIM IS6FX #50 — real read-only historical MT5 tick adapter (GFX-TIM-IS6-50-TICKS)

> **STOP line.** Library + fake-MT5 fixtures only. **No merge, deployment, or any real tick retrieval.** The real
> `copy_ticks_range` read against the #50 terminal is a separate Sponsor-gated operator step. Scheduling + trading
> stay off; the prospective evaluator stays idle; the EURUSD forward window
> `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` stays sealed.

`research/market_data/tim_is6_50_mt5_tick_adapter.py` (`Mt5TickAdapter`) is the **missing wiring** below the #729
orchestration layer. #729's `export_ticks(transport, …)` takes a transport exposing `account_snapshot()` and
`copy_ticks_range(…)` but ships only a **synthetic fake**. This adapter is the **real** transport: it drives a live
MetaTrader5 terminal, returns the same `{ok, symbol, ticks, truncated, …identity echo…}` shape `export_ticks`
consumes, and converts broker-server time to UTC — so `export_ticks` can emit a contract-valid bid/ask series from a
real historical read.

It is **prepared, not wired**: the real `MetaTrader5` module is **never imported at module scope**; an operator
injects a live client only under a gated step. The tests inject a fake MT5 and run with external network blocked.

## Guards (all fail-closed)
- **Identity binding** — the #50 `(login, server, trade_mode)` is read from `account_info()` and verified
  **constant-time BEFORE** every read; the raw login is compared and **discarded** (never logged). Each response
  carries the identity echo `export_ticks` re-verifies.
- **Symbol binding** — only a VERIFIED broker-native symbol (`EURUSD.std`) is read; anything else → `SymbolError`.
- **Bounded request/response** — explicit positive `timeout_s`, hard `max_ticks` cap; a response over the cap sets
  `truncated=1` so the caller fails closed — ticks are **never silently dropped**.
- **Sealed EURUSD window** — a EURUSD interval overlapping the sealed forward window is refused **here too**
  (defense in depth), so no real read can touch the sealed window even if the adapter is driven directly; no MT5
  call is made for a refused interval.
- **No order path** — only `account_info` and `copy_ticks_range` are ever called; nothing selects, sizes, places,
  or approves an order, and nothing mutates terminal/MarketWatch state.
- **`COPY_TICKS_INFO`** — the read requests **bid/ask-change ticks only** (a quote series), never trade ticks.

## Distinct ticks in the same millisecond — verified, and how they are preserved
**The source can return distinct ticks in the same millisecond.** MT5 timestamps ticks at **millisecond**
resolution (`time_msc`), which in a fast session is coarser than tick arrival, so two *different* quote updates can
share one `time_msc`. `COPY_TICKS_INFO` returns them as **separate rows in arrival order**.

Preservation, end to end, **without silently losing events**:
1. **Adapter layer — preserved.** The adapter keeps **every** tick in source order and attaches a monotonic `seq`;
   it never collapses, reorders, or drops. (`test_source_distinct_same_ms_preserved_by_adapter` returns both ticks
   with distinct `seq`.)
2. **Contract layer (#729) — fail-closed, never silent.** `export_ticks` keys quotes by millisecond
   `event_time_utc`. Two same-ms ticks that are **byte-identical** (same bid/ask) **dedupe**; two same-ms ticks with
   **different** bid/ask are a **conflict** and `export_ticks` **refuses the whole batch** (`QuoteIntegrityError`) —
   a hard stop, **not** a silent drop. (`test_same_ms_distinct_price_fails_closed_end_to_end`.)
3. **Remaining decision (out of scope here).** Representing same-millisecond **distinct-price** ticks *through* to a
   retained series needs a **within-millisecond ordinal** added to the merged `tim_bid_ask_quote_contract_v1`. That
   contract is shared structure, so the extension is a **separate PM-gated decision**, not taken in this focused
   adapter PR. Until then, a sample containing same-ms distinct-price ticks will fail closed and must be re-scoped
   (narrower window) or await that decision.

## Broker-server ↔ UTC time (governed; NOT hardcoded)
MT5 reports a tick's `time_msc` in **broker-server time**, and the server's UTC offset is **DST-dependent and
per-broker** — an **evidenced** quantity (`docs/evidence/broker_timezone_evidence_v1.md` summer **UTC+3**;
`…_v2_winter.md` winter **UTC+2**, verified only for `TradersWay-Demo`). The adapter therefore **requires an
explicit** `server_utc_offset_seconds` from approved evidence and **has no default**; it maps UTC request bounds →
server wall-clock for the MT5 call and each returned `time_msc` → true UTC with that one offset.

- **There is no verified `IS6Technologies-Live` *winter* offset in-repo** (the winter UTC+2 observation is
  `TradersWay-Demo`, a different broker, and the evidence explicitly forbids generalising it). Establishing the
  IS6-Live winter offset is a **prerequisite** of the first real sample (below).
- A span crossing a DST boundary needs a per-interval offset; this adapter applies **one** offset uniformly and the
  caller is responsible for keeping a span within a single offset regime.
- Per **RULE 11**, the real-MT5 datetime semantics (that the passed datetimes and returned `time_msc` are
  broker-server time) must be confirmed with a **positive and a negative control** before the first real read; the
  fake-MT5 tests prove only the **mapping arithmetic**, deterministically.

## Operator steps — first EURUSD bid/ask sample (all Sponsor-gated; this PR runs none of them)
Target: account **#50**, server `IS6Technologies-Live`, symbol `EURUSD` → broker-native `EURUSD.std`, interval
**`[2026-11-26T08:00:00Z, 2026-11-26T16:00:00Z)`** — one winter session, strictly **before** the sealed window.

1. **Confirm the IS6-Live winter offset** for 2026-11-26 from approved timezone evidence (establish it via the
   governed probe with positive+negative controls if not yet on record). Record `server_utc_offset_seconds`.
2. **Confirm MT5 time semantics** (RULE 11 positive+negative control) on the #50 host before any range read.
3. On the #50 terminal host, in a gated session, inject the real client and run the #729 orchestration over this
   adapter — **no scheduler, no trading, evaluator idle**:
   ```python
   import MetaTrader5 as mt5                      # real module, host-only (NOT imported in this PR)
   from research.market_data import tim_is6_50_mt5_tick_adapter as A
   from research.market_data import tim_is6_50_tick_export as TX
   # mt5.initialize(path=…#50…)  # ATTACH to the already-running #50 terminal (read-only); do not authenticate here
   adapter = A.Mt5TickAdapter(mt5, server_utc_offset_seconds=<from step 1>)
   out = TX.export_ticks(adapter, symbol="EURUSD",
                         start_utc="2026-11-26T08:00:00Z", end_utc="2026-11-26T16:00:00Z",
                         code_commit="<rev>", expected_step_seconds=1, max_stale_seconds=60,
                         max_ticks=2_000_000, timeout_s=30.0)
   # out["quote_series"] validates against tim_bid_ask_quote_contract_v1.validate_quote_series
   ```
4. If the batch fails closed on a same-ms price conflict, re-scope to a narrower window (or await the within-ms
   ordinal decision above); **never** relax the conflict rule to force a pass.
5. Retain `out["quote_series"]` + `out["provenance"]` as **internal-research-only**; coverage adequacy is
   **unmeasured** until validated against the contract's coverage verdict.

## The #728 HTTPS route (separate confirmation)
This adapter is the **direct MetaTrader5-module** route (runs **on** the #50 terminal host). It is distinct from the
route **#728** governs — the **remote authenticated HTTPS bridge** used by the one-shot runner's
`--source live-bridge`:

- **#728** — PR head `13591e65`, base `main`, **OPEN**; CI run `46442852672` — **all five required checks PASS**
  (backend, frontend, governance, market-data-foundation, research-foundation).
- **Approved route:** `GUVFX_BRIDGE_ALLOWED_ENDPOINT` pins the **full endpoint — scheme (which must be `https`),
  normalized host, and effective port** (comma-separated `https://host[:port]`; case / trailing-dot / default-vs-
  explicit-port normalized). The agent token lives **only** in `GUVFX_AGENT_TOKEN` (never a CLI argument, URL, or
  log). The run fails closed **before the token is sent** on a scheme downgrade (`http`), a different port, userinfo
  smuggling (`https://ok@evil`), or a host mismatch; HTTP redirects are refused. The approved host value is
  operator-provisioned and **redacted** here.

Both routes are DARK and reach the **same** read-only `copy_ticks_range` semantics; each first real read is a
separate Sponsor-gated step. This PR wires neither to a live terminal.

## Supporting XAUUSD (and other instruments)
The adapter is symbol-agnostic over the verified set: it reads whichever broker-native symbol is in
`tim_is6_50_tick_export.VERIFIED_SYMBOLS`. Adding XAUUSD is the **same one-entry** step documented in
`docs/TIM_IS6_50_TICK_EXPORT.md` (verify broker-native symbol + price digits + contract specs first); no adapter
change is needed, and the EURUSD sealed-window rejection does not apply to it (it is EURUSD-specific).
