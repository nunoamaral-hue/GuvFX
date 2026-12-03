# ADR-0147 — HTF-pullback study: in-window evaluator gate + deterministic offline fixture writer

- **Status:** Proposed — DARK (repository + fixtures only; no live scheduling, acquisition,
  shadow/demo, or broker execution; the prospective evaluator stays idle, the sealed EURUSD forward
  window stays sealed). Review-only: this ADR's PR is NOT to be merged on this packet, and no
  signing, admission receipt, calendar approval, NAS publication, or deployment is performed.
  Lifecycle status is PM-owned; this ADR does not advance it.
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 28)
- **Builds on:** ADR-0144 (the frozen HTF-pullback study core + durable, owner-scoped record),
  ADR-0145 (the fixture-only Strategy Lab panel), ADR-0146 (the governed approved-dataset-reference
  run path and the `guvfx.nas_admission.v1` admitted-release contract), the pinned session calendar
  (`research.market_data.tim_session_calendar`), and the fail-closed data-root resolver
  (`research.market_data.config`). Git is authoritative for this implementation and evidence.
- **Supersedes / replaces:** nothing. Two additive changes: a gate inside the existing evaluator
  (behaviour-preserving for the shipped in-window fixtures) and a new writer module. The durable
  record, Strategy Lab queue/UI, `submit_study`, and the governed reader are all untouched.

## Context

Two gaps remained before a first historical XAUUSD study could be run honestly:

1. **The admissible study interval was a property of the candle bundle, not a code invariant.** The
   frozen evaluator (ADR-0144) detected a setup on any complete, in-session 4H bar in the supplied
   bundle; "only study-window opportunities are evaluated" held only because the fixtures' candles
   happened to start inside `[date_from, date_to)`. A real multi-month D1/H4/M15 slice carries
   warm-up candles *before* `date_from`; without an explicit gate those warm-up bars could create
   opportunities, and the window boundaries were never pinned by a test.
2. **There was no deterministic offline producer of native XAUUSD D1/H4/M15 fixtures** in the
   admitted-release shape the governed reader (ADR-0146) consumes. The dataset tests built releases
   with an in-test helper; nothing reusable staged releases, ran the six admission validations, or
   prepared inputs for the signing/admission workflow.

## Decision

### 1. In-window gate inside the frozen evaluator (`backtests/htf_pullback_study.py`)

> **Amended by ADR-0148 (Part 29):** the gate's eligibility instant moved from the setup bar's
> **open** (below) to its **confirmation (close)** instant, replay became version-aware (v1 studies
> reproduce their original digest after the v2 upgrade), and a native-candle preparation step was
> added. Both ADRs are on the same unmerged PR (#746); nothing here had been persisted or merged.

`detect_opportunities` now admits a setup **iff its 4H setup bar OPENS inside the half-open UTC
interval `[date_from 00:00Z, date_to 00:00Z)`**. The eligibility timestamp is the setup bar's open
instant (epoch minutes); `date_from` is inclusive, `date_to` exclusive. Warm-up candles outside the
interval remain fully visible to the point-in-time `_visible()` helper, so they still inform the
daily trend and the 4H pullback run of in-window setups — they simply never become opportunities
themselves. This makes "only in-window opportunities are evaluated" a **code invariant** instead of
a property the bundle's boundaries had to establish. The M15 trigger/entry, the 4H exit tail and the
sealed-window barrier are unchanged; a window-end setup whose exit tail is truncated is still carried
as `UNRESOLVED` (excluded from expectancy, surfaced in `data_limitations`).

`EVALUATOR_REVISION` is bumped `v1 → v2` (recorded on every result and hashed into `result_digest`).
The shipped fixtures' setup bars open inside the default window, so the gate is a **no-op** for them:
their opportunity counts, dispositions and metrics are unchanged; only the recorded revision stamp
(and therefore the opaque digests) changes — an intended, explained consequence, not a behaviour
change. No test asserts a hard-coded digest literal, so none breaks.

### 2. Deterministic offline fixture writer (`research/market_data/tim_htf_fixture_writer.py`)

A pure (stdlib + DuckDB; no Django, no backend import) writer that stages, per timeframe, the flat
`guvfx.nas_admission.v1` admitted release the governed reader already consumes:
`write_fixture_release_set(tmp_root, *, calendar, candles_by_tf, symbol="XAUUSD") -> summary`.

- **Isolation:** writes ONLY under `config.synthetic_data_root(tmp_root)` (absolute, repo-external;
  never the environment, never the repo).
- **Contract reuse:** the admitted DuckDB OHLC parquet schema (`event_start_utc`/`event_end_utc`
  TIMESTAMP, OHLC `DECIMAL(38,18)`, `tick_volume` BIGINT, `quality_flags` UINTEGER), the flat
  admission manifest, the pinned session calendar, the approved-instrument registry, and the
  deterministic digest primitives (`contracts.canonical_json_bytes` / `sha256_hex`).
- **Six admission validations, fail-closed before any byte is written and re-checked after:**
  canonical symbol (registry); timeframe (label + per-bar duration: D1=1440, H4=240, M15=15 min);
  session alignment (timeframe-grid alignment + strict ordering + OHLC consistency); calendar digest
  (structural validation + bound id/digest); coverage (in-session vs scheduled-closure bar counts;
  refuse a release entirely out of session); file hashes (SHA-256 of the parquet on disk, bound in
  the manifest). Any failure raises `FixtureWriterError` and stages nothing.
- **Signing/admission inputs, UNSIGNED:** a root-level `signing_inputs.unsigned.json` records, per
  release, `manifest_digest = sha256(canonical_json_bytes(admission_manifest))` (the exact bytes a
  signer binds), the parquet/content digests, coverage, and a **CANDIDATE** (not approved) calendar
  pin. It carries `signed: false` and no signature field.
- **Value-blind:** every emitted record carries ids, digests, timeframe labels and counts only —
  never a raw price. A content digest over the canonical candle rows is the host-independent
  reproducibility anchor.

### Explicitly OUT of scope (review-only boundary, honoured in code)

No release signature (synthetic or operational), no admission receipt, no calendar approval, no NAS
publication, no deployment, no scheduler, no broker-order authority, no model/migration/API/frontend
change. The writer emits a candidate pin; **approval is a PM/admission step performed only by the
tests to prove reproduction.**

### Governance decision flagged for the PM (Amber)

The gate changes `EVALUATOR_REVISION` (a frozen-study version bump) and therefore every HTF study's
`result_digest`. This is the correct, documented way to version a computation change, but it is a
change to a frozen artifact and is recorded here for an explicit PM decision rather than self-approved.

## Consequences

- **Correctness of a first real run:** a real D1/H4/M15 slice with warm-up before `date_from` now
  produces opportunities only inside the admissible interval, by construction and by test.
- **Reproducibility preserved:** the governed reader reproduces the inline study byte-identically
  (`input_digest` + `result_digest`) from writer-staged releases; two independently staged release
  sets reproduce each other.
- **A profitable result is still not promotion** (research.md). This only makes a bounded,
  point-in-time slice *runnable* and *in-window-correct*; promotion remains the governance path.
- **Still fail-closed today:** no approved XAUUSD history and no approved `is6_xauusd_std_v1` gold
  pin exist, so the governed real path still refuses. The writer only produces synthetic fixtures in
  an isolated root.

## Exact remaining evidence / approval for the first real run (for the PM / next step)

Code to run and gate a bounded gold slice is landed and fixture-proven. Still required, as approved
artefacts / human decisions (not code):

1. **Calendar evidence** (read-only operator handoff prepared this packet —
   `docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md`): the actual **XAUUSD.std** trading hours and
   daily break, the **26–27 November 2026** (Thanksgiving) holiday/half-day exceptions, and the
   historical **server-time + candle alignment for the warm-up dates** — resolving the candidate
   calendar's EU-DST assumption against the documented IS6 #50 **US-DST** clock. The broader gold
   calendar pin stays **pending** until these are verified. No dealing-desk contact.
2. **Approved history:** three admitted `guvfx.nas_admission.v1` releases for XAUUSD **D1/H4/M15**
   covering the `[2026-11-02, 2026-11-28)` pilot window **plus warm-up**, point-in-time correct.
3. **An approved `is6_xauusd_std_v1` gold-calendar pin** matching the frozen `spec.calendar_id`.
4. The frozen-study **`EVALUATOR_REVISION v2`** bump (and the Amber decision above) accepted by the PM.

## Verification

- `backend/backtests/tests_htf_pullback_study.py::InWindowGateTests` (6 tests): pre-window setup
  excluded only by the window boundary (same bundle, wider window → admitted); pre-window candles
  inform an in-window setup without being opportunities; lower bound inclusive at `date_from 00:00Z`;
  upper bound exclusive at `date_to 00:00Z`; window-end truncated-tail setup carried `UNRESOLVED`
  into `data_limitations`; `EVALUATOR_REVISION v2` stamped and reproduction byte-stable.
- `tests/test_tim_htf_fixture_writer.py` (18 tests, no DB): three admitted releases staged and
  reader-consumable; `manifest_digest` is SHA-256 of the exact manifest bytes; calendar digest bound;
  coverage counts (3 in-session + 1 break for the Wed H4); signing inputs unsigned with a candidate
  pin; value-blind; deterministic. Fail-closed: unapproved/non-canonical symbol, in-repo/relative
  root, wrong bar duration, misaligned open, inconsistent OHLC, missing slot, entirely-out-of-session
  release, malformed calendar, and validation atomicity (a later-slot failure leaves nothing on disk).
- `backend/backtests/tests_htf_pullback_dataset.py::HtfPullbackFixtureWriterRoundTripTests` (2
  tests): the governed reader reproduces the inline study byte-identically from writer-staged
  releases (after the test admits the candidate pin); two independently staged sets reproduce each
  other.
- Full suites green: `backtests` app 129 tests (HTF modules 86); pure writer 18 tests. The finished
  diff was adversarially reviewed (5 dimensions → verify); the one confirmed finding (an overstated
  fail-closed/atomicity docstring) is fixed by validating every slot before any write, plus a
  regression test.
