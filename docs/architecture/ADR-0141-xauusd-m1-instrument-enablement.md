# ADR-0141 — XAUUSD (metal) instrument enablement + first pilot-batch acquisition boundary (TIM)

- **Status:** Proposed (repository-only; REVIEW PR — no merge, deployment, real market-data retrieval, or
  operational signing under this packet)
- **Date:** 2026-11-30
- **Supersedes / relates to:** Additive over ADR-0130 (session-aware releases) and ADR-0131 (session
  timezone-evidence successor). Does not change the signer interface (ADR-0124) or the producer-signs /
  TIM-verifies boundary (ADR-0070). Depends, for the acquisition-engine constant adoption, on PR #708
  (GFX-TIM-IS6-50-ACQ — the IS6 #50 M1-rates engine), which is not yet on `main`.

## Context

The TIM Programme Control blocker report of 2026-11-30 ("XAUUSD M1 batch: `:8807` Live #50 gate PASS …")
records that the Live #50 identity, the broker-native gold symbol `XAUUSD.std` and its specs, and the
Live-#50 winter UTC offset (+2) are **verified**, but the governed v0.4 workflow is **EURUSD-pinned** and fails
closed on any other symbol:

- `tools/tim_session_release_builder.py` hard-codes `SYMBOL = "EURUSD"`, `broker_native_symbol = "EURUSD.std"`,
  `asset_class = "fx"`, and the `eurusd_m1.*` file names;
- `research/market_data/tim_session_consumer.py` reads the canonical Parquet / raw NDJSON by those fixed names;
- the IS6 #50 acquisition engine (`research/market_data/tim_is6_50_acquisition.py`, PR #708) pins
  `CANONICAL_SYMBOL = "EURUSD"` / `BROKER_NATIVE_SYMBOL = "EURUSD.std"`;
- there is **no approved XAUUSD/gold session calendar** in git; gold's schedule has a daily session break that
  FX 24/5 does not.

The `asset_class` enum already allows `metal` (`research/market_data/tim_contracts.py`), and the calendar
machinery already supports a daily break as two spans per weekday — so the schema and the calendar primitives
are ready; the **code is symbol-pinned** and the **gold calendar is absent**.

## Decision

Introduce an **explicit approved-instrument registry** as the single authority for which instruments the IS6FX
#50 historical-M1 path may acquire/build/release, parametrise the v0.4 builder + consumer by it (EURUSD default
byte-identical), add a **candidate gold session calendar**, and gate the **first XAUUSD pilot batch** behind an
exact-window acquisition boundary. All additive; all fail-closed; all synthetic-tested.

1. **Approved-instrument registry** (`research/market_data/tim_instrument_registry.py`). `InstrumentSpec`
   binds, per instrument, the canonical + broker-native symbol, `asset_class`, canonical file stem, currency
   precision, the IS6 #50 source/account/server identity labels, and the `required_calendar_id`.
   `APPROVED_INSTRUMENTS = {EURUSD, XAUUSD}`; `resolve_instrument` / `resolve_by_broker_native` fail closed on
   anything unapproved; `verify_identity_probe` enforces the Live #50 account/server/symbol binding
   (value-blind; `trade_mode`, when present, must be `2` = REAL/LIVE); `require_matching_calendar` refuses an
   instrument/calendar mismatch. The module carries **no UTC offsets** (they live in the pinned calendars).

2. **Candidate gold session calendar** (`research/market_data/calendars/is6_xauusd_std_v1.json`, with a
   companion `is6_eurusd_std_v1.json`). Same broker-server offset rules as EURUSD (one server), **plus a daily
   session break** (two spans per weekday). Marked **CANDIDATE** — promotion to the approved pin store requires
   IS6 `XAUUSD.std` broker trading-hours evidence **and** PM approval of the calendar lifecycle (the PM owns
   that lifecycle; this PR does not advance it).

3. **v0.4 builder + consumer parametrised by the registry.** `build_session_release` /
   `build_session_release_from_parquet` take an optional `instrument` (default `None` = the behaviour-preserving
   legacy EURUSD path, byte-identical output, no calendar-id enforcement). An explicit approved instrument
   activates the registry identity + file stem **and binds the required session calendar** (a mismatched
   calendar fails closed). The consumer resolves the canonical Parquet / raw NDJSON from the manifest
   `files[]` roles rather than a fixed symbol name. EURUSD releases are unchanged (regression: the existing
   `test_tim_session_aware.py` / `test_tim_session_realdata.py` pass verbatim).

4. **First XAUUSD pilot-batch acquisition boundary** (`research/market_data/tim_is6_50_xauusd_pilot.py`). The
   first historical `XAUUSD.std` M1 bid-OHLC batch is bounded to **exactly**
   `[2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z)` (240 in-session minutes; historical; pre forward-window).
   The module `enforce`s that exact window **before any request is built or sent** (an interval extending past
   either boundary is refused even if it still contains the 240 minutes), verifies the Live #50 identity via
   the registry (fail-closed), validates returned rows (in-window only, minute-aligned, unique; missing minutes
   surfaced not filled; out-of-window / duplicate rows fail closed), reusing the SAME read-only transport
   contract the IS6 #50 rates engine drives (`reader.probe_identity()` / `reader.export_rates()`). It then hands
   off to the unchanged v0.4 builder, **stages** the exact-window coverage evidence for PM review while the
   calendar pin is pending, and **refuses to release an operational signing request** until the matching
   approved calendar pin exists **and** session-release validation passes.

## Scope (what is, and is NOT, in this PR)

- **In this PR (on `main`):** the registry, the candidate calendars, the v0.4 builder + consumer
  parametrisation, the pilot acquisition boundary, two synthetic test suites, and this ADR + runbook.
- **Companion, NOT in this PR (bound to PR #708):** the IS6 #50 acquisition engine's two pinned constants
  (`CANONICAL_SYMBOL` / `BROKER_NATIVE_SYMBOL`) should be replaced by a `resolve_instrument(...)` lookup and
  its `verify_identity_probe` should delegate to `tim_instrument_registry.verify_identity_probe`. That file is
  not on `main` and PR #708 is a separate, owner-reviewed workstream; this PR does **not** modify it. The
  pilot boundary module is designed to drive the same operator reader, so the engine adoption is mechanical
  once #708 is current.
- **Not done (separately gated):** gold-calendar PM approval + broker-hours evidence; any real retrieval,
  deployment, or operational signing.

## Consequences

- **Positive:** XAUUSD (and any future approved instrument) flows through the governed v0.4 path from an
  explicit, fail-closed configuration; the first pilot is bounded to a single audited window and cannot acquire
  outside it; coverage evidence is reviewable before the calendar is approved; signing stays gated on the
  approved pin + passing validation. EURUSD behaviour and signed-release compatibility are preserved.
- **Negative / residual:** the gold calendar hours are a representative candidate pending evidence; the
  acquisition-engine constant swap is a companion that cannot land until #708 is current. Both are recorded,
  not papered over (RULE 7).

## Safety

Review only — STOP before merge, deployment, real market-data retrieval, and operational signing. No real key,
NAS, network, MT5, or broker action occurs (fake transport, synthetic fixtures). Scheduling + trading off; the
prospective evaluator idle; the EURUSD forward window sealed. PM-owned lifecycle status unchanged.
