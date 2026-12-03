# ADR-0144 — XAUUSD HTF pullback / 15-minute-confirmation study (deterministic, fixtures-only)

- **Status:** Proposed — DARK (repository + fixtures only; no live scheduling, acquisition, shadow/demo,
  or broker execution). Lifecycle status is PM-owned; this ADR does not advance it.
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK
- **Builds on:** ADR-0132 (Strategy Lab foundation) and the realised-fill study pattern
  (ADR-0138/0139). Git is authoritative for this implementation and its evidence.
- **Supersedes / replaces:** nothing. Additive study inside the `backtests` app; the generic Strategy
  Lab evaluator, bar flow, and durable queue are untouched.

## Context

Strategy Lab's generic evaluator (ADR-0132) scores a single per-minute return series and owns the
`insufficient_evidence` / `evidence_of_edge` / `no_edge_demonstrated` verdict. It cannot express a
multi-timeframe discretionary question. We need to answer, on fixtures only and with honest governance:

> Does waiting for a 15-minute confirmation improve ENTRY on the same 4-hour XAUUSD pullback
> opportunities, versus entering at the next 4-hour candle after the 4-hour setup confirms?

The accepted precedent for adding a study without touching the generic evaluator is the realised-fill
study (ADR-0138 core + ADR-0139 durable record): a self-contained module that REUSES Strategy Lab
primitives and persists an immutable, owner-scoped, idempotency-keyed record. This ADR follows that
precedent exactly.

## Decision

Add a self-contained, deterministic, pure-stdlib study as an ADDITIVE sibling:

1. **Core** (`backtests/htf_pullback_study.py`): point-in-time replay over a daily/4H/15M candle bundle.
   It REUSES `strategy_lab.assert_window_excludes_sealed_forward` (the sealed-window barrier) and
   `strategy_lab._max_drawdown`, the gold session calendar `is6_xauusd_std_v1` via
   `tim_session_calendar.is_in_session`, and the canonical digest helpers in `research.market_data.contracts`.
   The full setup / trigger / invalidation / exit / risk / verdict / coverage specification is **frozen**
   before any comparison (research.md: hypothesis first, trivial baseline first) and pinned as module
   constants. PnL is reported in **R-multiples** (no money, lot size, or balance invented); every fill
   applies a **simulated** half-spread, labelled as such (`fill_source = "simulated_from_candles"`,
   `spread_is_simulated = True`).
2. **Durable record** (`backtests/models.py` `HtfPullbackStudy`, migration `0013_htf_pullback_study`):
   an immutable, owner-scoped row keyed `(owner, idempotency_key)` storing the spec/input/result digests,
   both variants' metrics, the paired edge, cost sensitivity, the coverage report, and the exact
   `{spec, bundle}` preimage (`input_ref`) retained verbatim for reproduction.
3. **Owner-scoped API** (`backtests/htf_pullback_study_api.py`): `submit_study` (auth + size bound +
   deterministic run, then persist; retry-safe per owner; same key + different input ⇒ conflict),
   `get_study` (owner-scoped reopen), `reproduce` (recompute from `input_ref`).

### Frozen design (summary; the module is authoritative)

- **Setup** (point-in-time, completed candles only): daily trend = sign of `dclose[-1]` vs
  `dclose[-1-L_d]` (`L_d=1`); a 4H pullback = a run of `pullback_len=2` counter-trend 4H closes; a
  retracement guard vs the last completed daily open (not a reversal).
- **Trigger / variants**: A (baseline) enters at the immediately next 4H open; B (candidate) waits for a
  15M close beyond the setup extreme within `16` in-session 15M candles, then enters at the next 15M open.
- **Shared invalidation / exit / risk**: risk unit `R` = setup-bar 4H range; stop `1.0R`, target `1.5R`,
  time-stop `6` 4H bars; both variants managed on 4H candles to ISOLATE the entry effect; ambiguous
  intra-candle (target and stop both in range) resolved pessimistically as a stop; full round-trip
  simulated spread (`0.30` price units).
- **Dispositions recorded**: taken / expired (A) / missed (B) / invalidated / unresolved.
- **Metrics**: net expectancy per opportunity and per trade (R), win rate, drawdown, sample size,
  stderr uncertainty, and cost sensitivity at 0.5x/1.0x/2.0x spread.
- **Verdict**: `insufficient_evidence` unless `opportunities >= 30`, `min(A,B) trades >= 20`, and
  `sessions >= 10`; else `evidence_of_edge` iff `(B-A) per-opportunity edge >= 0.10R` and B expectancy
  `> 0`; else `no_edge_demonstrated`.

## Consequences

- **Governance invariants in code:** the sealed EURUSD forward window (`[2026-11-30, 2026-12-19)`) is
  refused at spec build AND inside the run; the study is deterministic (`result_digest` stable across
  submit → replay → reopen → reproduce); it has no scheduler, no broker-order authority, no live or
  approved dataset path. The approved 240-minute XAUUSD release is used ONLY as a pipeline check when
  present in the research environment (it is not present in the repository).
- **A profitable result is not promotion** (research.md). The study returns `insufficient_evidence`
  until an untouched out-of-sample dataset of the stated coverage exists; on the shipped fixtures it
  does.
- **Scope limits:** fixtures only; no API views / frontend in this change (those are a separate, gated
  follow-on, as realised-fill's were). The durable record is the submit/reopen surface.
- **Separation preserved:** the generic evaluator, bar flow, and queue are unchanged; this is an
  additive sibling.

## Verification

`backend/backtests/tests_htf_pullback_study.py` (44 tests, fixtures only): setup detection + rejections;
point-in-time (incomplete/future candles never read); gold session calendar respected (incl. setup bars on
fully-closed days excluded, and a supplied calendar pinned to `spec.calendar_id`); every disposition
(taken/expired/missed/invalidated/unresolved/time-stop); pessimistic tie-break; the edge mechanism (B
sidesteps a loser via invalidation); downtrend symmetry; sample standard-error; cost-sensitivity
monotonicity; simulated-spread labelling; verdict decision-rule branches + `insufficient_evidence` default
on fixtures; determinism (stable `result_digest`; reproduce with an explicit matching calendar);
sealed-window refusal (spec + run + API); owner-scoping; input bounds + type-malformed spec mapped to a
validation error; and the durable submit → replay → reopen → reproduce round-trip. Full `backtests` app
suite green (87 tests).

An adversarial multi-dimension review (look-ahead · calendar · determinism · trade-math · verdict/governance,
each finding independently verified) was run before merge; its confirmed findings (a calendar/reproduce
consistency gap; setup-bar session filtering; sample vs population stderr; a type-error contract) were
fixed, and two findings were adversarially dismissed as point-in-time-correct deliberate behaviour.
