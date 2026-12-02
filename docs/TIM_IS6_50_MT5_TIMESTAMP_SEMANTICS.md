# TIM IS6FX #50 — MT5 timestamp semantics (verified against primary docs + IS6 evidence)

Scope: settle the exact timestamp semantics the read-only historical tick adapter
(`tim_is6_50_mt5_tick_adapter`) depends on, and record what is **verified** vs **UNVERIFIED** as
real-sample prerequisites. Primary sources are the MetaQuotes MetaTrader5 Python docs; the
operator evidence is `docs/evidence/broker_timezone_evidence_v1.md` (summer) and
`..._v2_winter.md` (winter). Nothing here reads a feed.

## 1. Request bounds `date_from` / `date_to` (`copy_ticks_range`)
- **Primary doc (mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py, ...copyratesrange_py):** build the
  `datetime` in **UTC**. The docs note that Python uses the local time zone when constructing a `datetime`, that
  the terminal stores tick/bar open time in UTC "without the shift", and therefore datetimes passed to time
  functions "should be created in UTC". The example constructs `datetime(..., tzinfo=pytz.timezone("Etc/UTC"))`.
- **Explicitness:** the pages do **not** state, as a direct rule, which clock the bounds are compared against;
  they only prescribe building the datetime in UTC. (Ambiguous as a direct statement; UTC is the implied intent.)

## 2. Tick `time` / `time_msc` fields (`MqlTick`)
- **Primary doc (mql5.com/en/docs/constants/structures/mqltick):** `time` is a `datetime` (seconds), `time_msc`
  is a `long` in **milliseconds**. The page gives **no epoch and no time zone** for either field.
- **Primary doc (Python range pages):** the general claim is that data received from the terminal "has UTC time".
  This sentence is about tick/bar time broadly; **`time_msc` is never named by time zone**. The
  `copy_ticks_range` example's epoch values are *consistent* with UTC, but the page states no rule.
- **Verdict:** **AMBIGUOUS for `time_msc` specifically.** The docs assert UTC in general and never mention
  trade-server time — but they describe the idealized API, not any particular broker's server clock.

## 3. The doc↔evidence reconciliation (RULE 11 — measurement governs)
The idealized "data has UTC time" claim is **contradicted in practice for this broker** by the GuvFX IS6
evidence, which **measured** completed M1 bar timestamps against NTP-synced UTC:
- Summer (`broker_timezone_evidence_v1.md`, 2026-07-01): offset **UTC+3** (whole-hour), `VALID`.
- Winter (`broker_timezone_evidence_v2_winter.md`, 2026-11-19): offset **UTC+2** — **verified only for
  `TradersWay-Demo`**, a different broker; the evidence forbids generalising it.

So for the brokers GuvFX actually reads, the terminal returns tick/bar times in **broker-server time**, not the
UTC the docs promise. Per **RULE 11**, a measured positive result governs over a doc's idealized claim. The
adapter is therefore correct to:
- take an **explicit, evidence-sourced** `server_utc_offset_seconds` (never hardcoded),
- map UTC request bounds → server wall-clock for the call, and each returned `time_msc` → true UTC by the same
  offset.

This is exactly why the adapter has no default offset: trusting the doc's "UTC" for IS6 would be wrong by the
measured whole-hour offset.

## 4. Distinct same-millisecond ticks — CONFIRMED by the primary doc
The `copy_ticks_range` **example output on the primary page** returns two consecutive ticks that share one
`time_msc` (1578614401128) with **different bids** — primary-doc confirmation (not inference) that MT5 can
return distinct ticks inside one millisecond. `time_msc` millisecond resolution is coarser than tick arrival in a
fast market. This is the grounding for the additive contract change: quotes are keyed by
`(event_time_utc, intra_ms_seq)` so distinct same-ms ticks are **preserved**, never silently dropped or refused.
(`COPY_TICKS_INFO` returns bid/ask-change ticks; the docs note each tick is filled with both sides regardless of
which changed.)

## 5. Real-sample prerequisites (each separately Sponsor-gated; UNVERIFIED here)
1. **Establish/confirm the IS6-Live offset** for the sample's season from approved evidence. There is **no
   verified `IS6Technologies-Live` winter offset in-repo** (the winter UTC+2 is `TradersWay-Demo` only).
2. **Confirm the MT5 time semantics on the #50 host with a positive + negative control** (RULE 11): prove the
   measurement path returns a known value before trusting it — because the doc's "UTC" cannot be trusted for this
   broker and the offset is whole-hour and DST-dependent.
3. Keep any sample within a **single offset regime** (no DST boundary inside the span) — the adapter applies one
   offset uniformly.

The fake-MT5 fixtures prove only the **mapping arithmetic** (offset applied to request datetimes and subtracted
from returned `time_msc`) and the same-ms preservation — deterministically, with no network. The real-MT5
time-basis stays an operator-verified precondition.
