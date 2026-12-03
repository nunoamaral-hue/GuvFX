# ADR-0148 — HTF-pullback study: version-aware replay, confirmation-time cutoff, native-candle data path

- **Status:** Proposed — DARK (repository + fixtures only; no live scheduling, acquisition,
  shadow/demo, or broker execution; the prospective evaluator stays idle, the sealed EURUSD forward
  window stays sealed). Review-only: this ADR's PR (#746, Part 29) is NOT to be merged on this
  packet, and no signing, admission receipt, calendar approval, NAS publication, broker read, or
  deployment is performed. Lifecycle status is PM-owned; this ADR does not advance it.
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 29)
- **Builds on / refines:** ADR-0147 (Part 28 — the in-window gate + the deterministic offline
  fixture writer), ADR-0144/0145/0146 (the frozen study core, the Strategy Lab panel, and the
  governed approved-dataset-reference run path). Git is authoritative for this implementation and
  evidence.
- **Supersedes / replaces:** nothing is deleted. Three additive refinements to the as-yet-unmerged
  #746 work: (1) a revision-aware replay path, (2) the in-window gate's cutoff moved from the setup
  bar's OPEN instant (ADR-0147 as first written) to its CONFIRMATION (close) instant, and (3) a
  native-candle preparation step feeding the existing release workflow. ADR-0147's gate paragraph is
  amended by item (2) below; because #746 has never merged and no v2 study has ever been persisted,
  this refines the definition before it lands rather than changing an established pattern.

## Context

Part 28 (ADR-0147) landed the in-window gate on #746 but left three correctness gaps a first real
XAUUSD run would hit:

1. **Replay was not version-aware.** `reproduce()` always re-ran the *current* evaluator and stamped
   the *current* `EVALUATOR_REVISION`, even though each record stores the revision it was produced
   at. The v1→v2 bump therefore silently broke reproduction of every study saved under v1: the
   recomputed `result_digest` (hashing the v2 revision) no longer matched the stored v1 digest. The
   frozen-study contract (submit → reopen → reproduce = identical digest) was not preserved across an
   evaluator upgrade.
2. **The cutoff used the wrong instant.** The gate admitted a setup by its bar's *open* instant. A
   4H setup is only *knowable* when its bar *closes* (confirms); a bar that opens in-window but
   closes at/after `date_to` was wrongly treated as in-window.
3. **No native-candle preparation.** The offline writer (ADR-0147) consumes `candles_by_tf` dicts
   carrying both `open_time` and `close_time`, but native broker candles are keyed by their open
   only. Nothing prepared native D1/H4/M15 *source* candles for the existing release workflow, and
   the M1→HTF relationship (native primary, aggregation fallback) was unstated.

## Decision

### 1. Version-aware replay (`backtests/htf_pullback_study.py`, `..._api.py`, `..._views.py`)

The evaluator revision is now an explicit parameter threaded through evaluation:

- `SUPPORTED_EVALUATOR_REVISIONS = (v1, v2)`; `_REVISION_WINDOW_GATE` maps each revision to whether
  the in-window gate applies (v1 = no gate — the original ADR-0144 study; v2 = gated). `EVALUATOR_REVISION`
  (current) stays `v2`.
- `evaluate_study(spec, bundle, calendar=None, *, revision=EVALUATOR_REVISION)` stamps `revision`
  into **both** `spec_digest` (via `HtfPullbackSpec.canonical(revision)` / `digest(revision)`) and
  the `result_digest` core, and selects detection behaviour by `revision`. New submissions use the
  current revision; a cold `reproduce()` passes the study's **stored** `evaluator_revision`
  **verbatim** — a blank/missing or unknown stored revision is **not** coalesced to the current one
  (that would silently recompute at v2); it is "a revision that cannot be replayed" and fails closed
  below. The v1→v2 behaviour difference (gate OFF vs ON) is pinned by a test where v1 **admits** a
  setup v2 **excludes**, so `_REVISION_WINDOW_GATE[v1]=False` is load-bearing, not merely a hashed
  string.
- An unreproducible revision (e.g. a record written by a newer build) fails closed with
  `UnsupportedEvaluatorRevision` — an **explicit** outcome, never a silent recompute at the current
  revision. The reproduce endpoint reports it as `{reproduced: false, reason:
  "unsupported_evaluator_revision", stored_evaluator_revision, supported_evaluator_revisions}` and
  fabricates no digest; a normal reproduce additionally surfaces `evaluator_revision`.
- `submit_study(..., revision=EVALUATOR_REVISION)` gains the kwarg for replay/migration/tests; the
  HTTP submit path always uses the current revision. The record and its `input_ref` reflect the
  revision actually used, so a later reproduce is faithful.

**Consequence:** a v1 study reproduces its original v1 digest after the build moves to v2, and v2
studies reproduce independently. Saved results and digests are preserved.

### 2. Confirmation-time cutoff (the in-window gate)

`detect_opportunities` now admits a setup **iff its 4H bar CLOSES (confirms) inside
`[date_from 00:00Z, date_to 00:00Z)`** — the cutoff is pinned at the instant the setup becomes
knowable. A bar that opens in-window but closes at/after `date_to` is **not** a study opportunity.
Warm-up candles before the window still inform the trend/pullback of in-window setups (via the
point-in-time `_visible`), and the post-window **exit tail** is used only for exits; neither creates
an opportunity. This is enforced only for revisions that declare the gate (v2+); v1 reproduces
without it.

Under the current gold calendar the confirmation-time cutoff changes **no in-session opportunity**:
the only 4H bar whose close is a midnight `date_to` is the 20:00Z→00:00Z bar, which opens in the
gold **daily break** and is already out of session (verified from the calendar bytes, both controls).
The refinement makes the cutoff semantically correct and matters for any calendar whose session
spans a cutoff midnight; it leaves the shipped-fixture digests unchanged (their setups open and
close inside the window).

### 3. Native-candle data path (`research/market_data/tim_htf_fixture_writer.py`)

The smallest fixture-tested preparation step feeding the existing release workflow:

- `prepare_native_candles(native_by_tf)` — **PRIMARY**: normalises native D1/H4/M15 source rows
  (canonical UTC 'Z' `open_time` + OHLC; optional `close_time` cross-checked) into the writer's
  candle shape by deriving `close_time = open + TF duration`, then re-runs the admission timeframe /
  alignment / ordering / OHLC validators so a malformed source fails closed before any release is
  written.
- `aggregate_m1_to_timeframe(m1_rows, slot)` — **FALLBACK**, used only when native candles for a
  timeframe are unavailable. Aggregates M1 onto the UTC timeframe grid for **H4/M15 only** (whose
  bars are exact UTC-grid multiples — the same grid the admission validator enforces), emitting only
  full, contiguous buckets. It validates **each source M1 bar's OHLC consistency** at the minute
  (`high ≥ max(open,close)`, `low ≤ min(open,close)`, `high ≥ low`) — symmetric with the native
  path's validator — so a malformed bar whose mislabelled extremes are interior to a bucket (and
  would otherwise fold into a consistent-looking aggregate) is refused. **D1 is refused**: a gold
  daily bar is a broker SERVER-DAY boundary, not
  a UTC midnight, and that boundary — with the daily break, holidays and the historical clock — is
  exactly the evidence still pending in `docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md`. So D1
  must be supplied as native candles and **the corrected XAUUSD calendar stays pending**.

No broker read, signing, admission receipt or NAS publication happens here; the writer remains the
unsigned, isolated-root, value-blind fixture producer of ADR-0147.

## Consequences

- **Reproducibility is now durable across evaluator versions**, by construction and by test; the
  immutable record keeps its original digest after an upgrade.
- **The study cutoff is semantically correct** (knowable-at-close) and still a code invariant.
- **The native data path is defined**: native D1/H4/M15 primary, M1→H4/M15 UTC-grid aggregation
  fallback, D1 always native. The real session-aware M1→D1 aggregator and the corrected gold pin
  remain out of scope / pending broker evidence.
- **Still fail-closed today:** no approved XAUUSD history and no approved `is6_xauusd_std_v1` pin
  exist, so the governed real path still refuses; only synthetic fixtures run, in an isolated root.

## Remaining evidence / approval for the first real run (PM / next step; not code)

1. **Corrected gold calendar pin** — resolve the candidate's EU-DST vs the IS6 #50 US-DST clock, add
   broker-hours sessions + the daily break, and the 26–27 November 2026 (Thanksgiving) holiday /
   half-day exceptions. The read-only operator handoff is
   `docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md` (no dealing-desk contact). The broader pin
   stays pending until verified.
2. **Approved history:** three admitted `guvfx.nas_admission.v1` releases for XAUUSD D1/H4/M15 over
   `[2026-11-02, 2026-11-28)` plus warm-up, point-in-time correct.
3. **PM acceptance** of the `EVALUATOR_REVISION v1→v2` bump (recorded Amber in ADR-0147).
4. If native D1/H4/M15 are unavailable, the real **session-aware M1→D1** aggregator (a new governed
   subsystem; the UTC-grid fallback here deliberately refuses D1).

## Verification

- `backtests` app: **139 tests** (129 prior + 10 new), green, no `--parallel`.
  - Replay: `DurableStudyTests` — a v1 study still reproduces its original digest after the v2
    upgrade; v1 and v2 digests differ yet each reproduces independently; reproduce refuses an
    unsupported stored revision; reproduce refuses a **blank** stored revision (fails closed rather
    than coalescing to current). `tests_htf_pullback_study_views` — the reproduce endpoint reports
    the replayed revision and the explicit unsupported-version outcome (no fabricated digest).
  - Cutoff: `InWindowGateTests` — a setup that opens in-window but confirms at/after the cutoff is
    excluded (isolated with a 24/7 calendar); the post-cutoff exit tail is used for exits but is
    never an opportunity (with a drop-the-tail control → UNRESOLVED); the v1 revision is **un-gated**
    and admits a setup v2 excludes (same bundle, revision the only variable); the six prior boundary /
    warm-up / revision tests still hold.
  - Round-trip: `tests_htf_pullback_dataset` — native source rows → `prepare_native_candles` → the
    existing release workflow → governed reader reproduce the inline study byte-identically
    (`input_digest` + `result_digest`).
- Pure writer: `tests/test_tim_htf_fixture_writer.py` — **29 tests** (18 prior + 11 new): native
  prepare reproduces the fixture candles exactly and feeds the release workflow; disagreeing
  close_time / missing slot / non-canonical time / missing OHLC fail closed; M1→M15 and M1→H4
  aggregate correctly; M1→D1, an incomplete bucket, and an **inconsistent (interior-swap) M1 source
  bar** are refused. (Run in the duckdb-enabled env.)
- Session membership for the cutoff finding was verified from the gold calendar bytes with both a
  positive and a negative control (RULE 11): 00/04/08/12/16Z in-session, 20:00Z out (the daily
  break), offset +2h throughout November.
- The finished diff was adversarially reviewed (6 lenses — replay, cutoff, native path, test
  adequacy, governance/value-blindness, packet conformance → per-finding adversarial verify). Cutoff
  and governance lenses were clean. One confirmed finding (LOW): the v1/v2 replay tests discriminated
  only on the hashed revision string, not on the gate-OFF *behaviour* — fixed by the v1-un-gated test
  above. Two refuted-but-aligned findings (the `reproduce()` blank-revision coalesce, and the M1
  fallback's missing per-bar OHLC check) were both hardened anyway (verbatim pass-through + the
  symmetric per-bar validator) because each matches the packet's own wording. Each new discriminating
  test was proven load-bearing by a positive control: it **fails** when its production change is
  reverted.
