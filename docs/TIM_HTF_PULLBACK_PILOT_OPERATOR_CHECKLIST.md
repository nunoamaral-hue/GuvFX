# GuvFX-TIM — HTF-pullback November XAUUSD pilot: operator checklist

**Status: review-only / DARK.** This is the single operator run-book for the scoped native-candle pilot
(ADR-0149). Nothing here is authorised to run yet. Every step below is bounded by the pilot scope; the
code fails closed on any departure. The broad gold calendar `is6_xauusd_std_v1` stays **pending** — the
pilot needs only the scoped pilot calendar.

**Part 41 update.** PR #748 (the native staging / signature / admission / replay path) is MERGED to
`main` at `fbb4f3a9`. Part 41 adds one bounded piece: the handoff from the authorised #50 terminal to
`acquire_and_stage_pilot_native`. The only timeframe-capable export at the #50 terminal (the `:8807`
bridge `fetch_ohlc_rates`) emits bars on the **MT5 server-time** epoch, so step **2b** below converts them
to true-UTC rows **exactly once** with the smallest reviewed adapter, `native_bridge_pages_to_utc_rows`.
That adapter is review-only / DARK (its own PR is **not** authorised to merge); retrieval stays **HELD**.

**Who does what.** The authorised IS6 Live #50 **operator** performs the read and the staging; the
**managed signer** signs out-of-band with the operational key; the **PM/Sponsor** owns the four approvals
in the last section. No LLM and no automation places, sizes, or approves anything.

**Pinned scope (fail-closed constants — the code enforces all of these):**

| Item | Value |
|------|-------|
| Pilot name | `xauusd-pilot-2026-11-04-24` |
| Pilot calendar id | `is6_xauusd_std_pilot_20261104_20261124_v1` |
| Pilot calendar digest | `e04bb1d7ef622ab8ef4b46fa172cbb1eec18fadb74189f5d54fe7784f7926e7a` |
| Symbol | `XAUUSD` (broker-native `XAUUSD.std`) |
| Source | `mt5_is6_live_50`, REAL/LIVE (`trade_mode == 2`) |
| Timeframes | `D1`, `H4`, `M15` (never M1 on this path) |
| Setup window | 2026-11-04 → 2026-11-24 |
| Acquisition floor | `2026-11-01T00:00:00Z` (no read before) |
| Hard acquisition cap | `2026-11-26T00:00:00Z` (every bar: open **<** cap **and** close **≤** cap) |
| Keep | the evidenced warm-up daily bars + the latest variant-B M15 entry and its H4 exit tail |

### Pinned per-timeframe read bounds

Derived from two in-repo authorities: the frozen spec's window + warm-up + exit tail
(`backtests/htf_pullback_pilots.py` — 2 warm-up dailies **2026-11-02 Mon** + **2026-11-03 Tue**, setup
window `[2026-11-04, 2026-11-24)`, ≤6-H4 variant-B exit tail that ends before 2026-11-26) and the pinned
scoped calendar (digest `e04bb1d7…`), whose **only** offset in force across the whole pilot window is
**+2** (the +3 October rule is present-but-inert). Under +2 the broker server-day / H4 / M15 grid opens at
true-UTC **22:00Z** of the prior calendar day. The true-UTC columns below are therefore the *pinned model*;
the **step-1 acceptance** is the positive, operator-evidenced confirmation that the live #50 grid matches
it, and the native-alignment gate + floor/cap checks fail closed on any disagreement.

| TF | Broker days to read | Earliest bar open (true-UTC, +2 model) | Latest bar close (true-UTC, +2 model) |
|----|---------------------|-----------------------------------------|----------------------------------------|
| D1 | 2026-11-02 … 2026-11-24 (2 warm-up + window frame) | `2026-11-01T22:00:00Z` | `2026-11-24T22:00:00Z` |
| H4 | first H4 of 2026-11-04 → the ≤6-H4 variant-B exit tail | `2026-11-03T22:00:00Z` | **<** `2026-11-26T00:00:00Z` |
| M15 | setup-window M15 across 2026-11-04 … exit tail | `2026-11-03T22:00:00Z` | **<** `2026-11-26T00:00:00Z` |

Every bound sits strictly inside `[2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z)`. Reading a few extra
*complete* in-cap bars is harmless: the evaluator windows internally by the calendar + spec, and the floor
/ cap checks reject anything outside the interval.

---

## Operator checklist

### 1. Record the three alignment facts (operator-evidence acceptance)

The native broker grid is not on the UTC grid under the +2 offset; the facts code cannot prove are
positively asserted by you, from #50 terminal evidence, before admission. Build the record with:

```
build_native_acceptance_record(
    utc_axis_anchor_ref=<evidence ref: the source axis is true UTC>,
    d1_server_day_boundary_ref=<evidence ref: the broker daily-candle boundary>,
    server_day_boundary_local_min=<server-local minute-of-day the broker day opens, e.g. 0 for broker-midnight under +2>,
    native_grid_alignment_ref=<evidence ref: H4/M15 sit on the native server grid>,
)
```

- [ ] `utc_axis_anchor` — the **source UTC reference**: evidence that the #50 source timestamps are true UTC.
- [ ] `d1_server_day_boundary` — the **broker daily-candle boundary**: the ref **and** the evidenced
      server-local boundary minute (`server_day_boundary_local_min`, in `[0, 1440)`).
- [ ] `native_grid_alignment` — the **H4/M15 alignment**: evidence they sit on the broker's native grid.

The builder round-trips the record through the same fail-closed gate admission applies; a blank ref or an
out-of-range boundary raises here.

### 2. Bounded native read at the #50 terminal

- [ ] Read native **D1/H4/M15** XAUUSD at the **#50 terminal read surface** (the application's
      terminal-access page embedding the #50 RemoteApp — not Guacamole). This is operator-performed; there
      is no governed programmatic HTF reader (by design — see ADR-0149 addendum).
- [ ] **Export procedure.** The only timeframe-capable export at the #50 terminal is the `:8807` bridge
      `fetch_ohlc_rates(symbol="XAUUSD.std", timeframe=<D1|H4|M15>, count=…, start_pos=0, bind_identity=True)`.
      It returns `{time, open, high, low, close, tick_volume}` per bar with an identity echo. Read the
      bounds pinned in the per-timeframe table above, per timeframe, as `pages_by_tf = {"D":…, "H4":…, "M15":…}`.
- [ ] **Architectural note (read before trusting `time`).** The bridge's `time` is the **raw MT5 epoch**,
      which is on the **broker-server clock**, not UTC. The approved tick adapter
      (`tim_is6_50_mt5_tick_adapter`, ADR-0140) treats this epoch as server-time and subtracts an
      evidence-sourced offset to reach true UTC; the current governed candle readers instead reinterpret the
      same epoch *as* UTC with no offset. Both cannot be correct — this is a recorded Amber architectural
      finding for the PM (ADR-0149 Part-41 addendum). On the native path the axis **must** be true UTC, so
      step 2b applies the offset exactly once (mirroring the tick adapter). Do **not** feed raw bridge rows
      straight into staging.
- [ ] Every bar strictly within `[2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z)` — the code refuses anything
      at/after the hard cap or before the floor.
- [ ] Keep the warm-up daily bars and the latest variant-B M15 entry + its H4 exit tail.

### 2b. Convert bridge server-time pages to true-UTC rows (exactly once)

- [ ] Call `native_bridge_pages_to_utc_rows(pages_by_tf, calendar=<pilot calendar>,
      server_utc_offset_seconds=<explicit int from approved broker-timezone evidence>)`.
      - The offset has **no default**: pass the evidence-sourced value
        (`docs/evidence/broker_timezone_evidence_*.md`). For this pilot window the pinned calendar's only
        in-force offset is **+2** ⇒ `7200`.
      - The adapter subtracts the offset **once** (`utc = server_epoch − offset`), rebuilds each row as a
        true-UTC `open_time` + OHLC (carrying `tick_volume` when present), and **reconciles** the offset
        against the pinned calendar at every converted instant: an offset of `0`, a wrong offset, or a span
        crossing the +3→+2 change (i.e. any read straying before 2026-11-01T06:00Z) **fails closed**.
- [ ] The result is `native_by_tf`, keyed `"D"`/`"H4"`/`"M15"` — the input to step 3.
      *Limitation:* the downstream native-alignment gate confirms grid alignment but is **not** an
      independent axis safety-net; a consistently-wrong offset that still lands on the grid would pass
      alignment. The step-1 acceptance (true-UTC axis anchor) is the human control that closes that gap.

### 3. Stage the signing inputs (one call)

- [ ] Call `acquire_and_stage_pilot_native(native_by_tf, dest_root, calendar=…, acceptance_evidence=<step 1>,
      identity_probe=<#50 identity/health probe>, signing_key_id=…, contract_bundle_digest=…,
      validator_bundle_digest=…, created_at_utc=…, key_validity=…)`.
      - `native_by_tf` = the **step-2b converted** rows, keyed `"D"`/`"H4"`/`"M15"`.
      - `dest_root` = an isolated, **repo-external** root. (The code refuses an in-repo destination.)
- [ ] This gates (identity / calendar id+digest / acceptance / native alignment / read window) then stages,
      per timeframe, the **UNSIGNED** v0.4 signing inputs: `staging/<release_id>/{xauusd_<tf>.parquet,
      manifest.json, request.fields.json}`. The acceptance record + its digest are bound into every
      manifest. No live read, signature, admission, pin write, or publication happens here.

### 4. Managed operational signing (out-of-band)

- [ ] Hand the **three** `manifest.json` / `request.fields.json` to the managed signer. It signs each with
      the **operational** key and returns `manifest.sig.json` per release. The operator never signs.

### 5. Admit the three signed releases

- [ ] For each of the three releases, run `admit_signed_native_release(staging_dir, dest_root,
      name=release_id, trust_store=<operational trust store>)`. Admission verifies the operational
      signature against the pinned public key, re-hashes the canonical parquet against the signed digest,
      enforces the XAUUSD + D1/H4/M15 scope and a repo-external destination, and writes the
      `guvfx.nas_admission.v1` admitted release. Any tamper / wrong-or-expired key / scope breach fails closed.

### 6. Run the governed Strategy Lab runner

- [ ] `submit_study_from_dataset(user, dataset_ref=<the three admitted release ids>,
      calendar_pinstore_path=<approved pin store>, spec=PILOT_XAUUSD_2026_11_SPEC,
      idempotency_key=…, environ={DATA_ROOT: <admitted dest>})`. One study is saved under the pilot
      calendar, owner-scoped.

### 7. Reopen and reproduce

- [ ] `reproduce(study)` → confirm the `result_digest` is **identical** to the saved study's. This is the
      one saved, reproducible pilot result.

---

## Remaining approval needed before the real run (PM/Sponsor-owned)

The repository path is built, fixture-proven and review-only. Four gates remain, none of which this packet
performs:

1. **Bounded-read authorisation.** Sponsor GO for the authorised #50 operator to perform the bounded
   native read (step 2), strictly before the `2026-11-26T00:00:00Z` cap.
2. **Operational signing GO + public-key pin.** Sponsor GO for the managed signer to sign the three
   releases with the operational key, and placement of the matching **operational public key** in the
   out-of-band operational trust store (step 5). Distinct from the disposable test key used in fixtures.
3. **Approved pilot-calendar pin placement.** The approved pin entry
   (`is6_xauusd_std_pilot_20261104_20261124_v1`, digest `e04bb1d7…`, status `approved`) written to the
   PM/Sponsor-owned out-of-band pin store the run supplies via `--calendar-pinstore` (step 6). The scoped
   pin artifact is prepared and proven; physical placement is the PM's step.
4. **Merge of the Part-41 adapter PR.** PR #748 is already MERGED (`fbb4f3a9`). The remaining open PR is
   the Part-41 handoff adapter (`native_bridge_pages_to_utc_rows` + the ADR-0149 Part-41 addendum). It is
   review-only / DARK; merging it is a PM/Sponsor decision and is **not** performed by this packet.

Scheduling and trading stay OFF, the prospective evaluator stays IDLE, the sealed EURUSD forward window
`[2026-11-30, 2026-12-19)` and the frozen study + its holdout stay sealed, and the broad gold
`is6_xauusd_std_v1` stays PENDING throughout.
