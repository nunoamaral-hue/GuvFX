# ADR-0142 — IS6FX #50 bridge reader: connect the #734 pilot to the host's real routes

- **Status:** Proposed (repository-only; REVIEW PR — no merge, deployment, real market-data retrieval, or
  operational signing under this packet)
- **Date:** 2026-11-30
- **Builds on:** ADR-0141 (XAUUSD enablement + pilot acquisition boundary, PR #734) and ADR-0140 (sealed
  capture / live-bridge transport). Additive; changes no existing behaviour, contract, or signer interface.
- **Base:** stacked on `feat/tim-xauusd-m1-enablement` (PR #734); retargets to `main` when #734 merges.

## Context — does the deployed `:8807` bridge support `POST /mt5/history/rates/export`?

The #734 reader investigation left one empirical question: does the deployed Live #50 bridge expose
`POST /mt5/history/rates/export` (a `copy_rates_range` export returning native identity + UTC bounds), so a
concrete reader can be wired? Inspected **read-only, with no call to any endpoint**:

- `docs/ARCHITECTURE.md`, `docs/DATA_CONTRACTS.md`, and `evidence/manifests/GFX-EVD-006C-synthetic-market-data-foundation.json`
  all record that the `POST /mt5/history/rates/export` **server** endpoint is **not present in this repository** —
  only the client transport boundary (`research/market_data/agent_client.py`) exists.
- `research/market_data/tim_is6_50_sealed_capture.py` states the host **does not implement** a `copy_rates_range`
  endpoint; it reads the **existing count-based** route `/mt5/snapshots/rates` (`copy_rates_from_pos`) through a
  bounded position adapter, plus `/mt5/snapshots/account` for identity, with an opt-in identity echo
  (`bind_identity=1`).
- `research/market_data/tim_is6_50_live_bridge_transport.py` is the concrete, reviewed HTTP client for exactly
  those two existing routes (`account_snapshot()` / `rates(symbol, timeframe, count, start_pos, timeout_s)`).

**Finding:** the `copy_rates_range` export route is **NOT supported** on the deployed bridge. The host's real
market-data surface is the count-based `/mt5/snapshots/account` + `/mt5/snapshots/rates`.

**Limitation (RULE 7 / evidence rule).** The deployed host bridge's running route table was **not** live-inspected:
that requires production/host access (RED, Sponsor-gated) and risks calling the endpoint, which the packet forbids.
This determination rests on the repository's authoritative, reviewed client code and architecture/contract docs
that bind the host contract — the strongest read-only evidence available without host access.

## Decision

Because the `copy_rates_range` route is missing, the **smallest reviewed change that supplies a bounded historical
read is a client-side reader adapter** — no new bridge route, no host change. Add
`research/market_data/tim_is6_50_bridge_reader.py`: `Is6Live50BridgeReader` adapts the **existing** count-based
bridge transport into the #734 pilot reader contract:

    probe_identity()                 -> reads /mt5/snapshots/account + a bounded count=1 symbol-presence page
    export_rates(copy_rates_range)   -> bounded newest->oldest count paging over /mt5/snapshots/rates,
                                        assembled into a copy_rates_range-shaped response

It reuses the proven sealed-capture discipline: per-page identity echo verified fail-closed (login compared
constant-time and never persisted/returned/logged), in-window completed bars only, conflicting overlap bars fail
closed, hard page/row/timeout caps and zero failed pages, missing minutes surfaced (never filled). The response is
bound to the pinned Live #50 / `XAUUSD.std` identity three times (account snapshot, per-page echo, and the
assembled response the pilot re-verifies). The transport is **injected** and the module is **network-gated**: it
performs no live call on import or in its tests (a fake in-process bridge drives it); `make_live_bridge_reader(...)`
builds the live variant over `LiveBridgeTransport` but performs no network on construction.

## Scope

- **In this PR:** the reader adapter, one synthetic fake-bridge test suite, this ADR, a runbook update, and one CI
  step. Additive; EURUSD and #734 behaviour unchanged.
- **NOT in this PR (separately gated):** any real `:8807` read (Sponsor-gated), gold-calendar PM approval +
  broker-hours evidence, operational signing. The adapter never schedules, trades, retrieves real data on its own,
  or signs.

## Consequences

- **Positive:** the #734 pilot can reach the host's *actual* routes with a single small, reviewed, fail-closed
  client change — no bridge-route addition, no host deployment. The bounded historical read is proven end to end
  against a fake bridge, including window-gate-before-network, identity binding, fail-closed paths, staging while
  the calendar is pending, and the signing gate.
- **Negative / residual:** a count-based backward read pages past newer bars to reach a historical window; the hard
  page budget (default 64 × 1000) bounds how far back one call reaches (ample for the ~6-day-old pilot window). If a
  future need requires a true range export, adding a host-side `copy_rates_range` route is a separate, Sponsor-gated
  change — recorded, not done here (RULE 7).

## Safety

Review only — STOP before merge, deployment, real market-data retrieval, and operational signing. Fake in-process
bridge + synthetic fixtures; no real key, NAS, network, MT5, or broker action. Scheduling + trading off; the
prospective evaluator idle; the EURUSD forward window sealed. PM-owned lifecycle status unchanged.
