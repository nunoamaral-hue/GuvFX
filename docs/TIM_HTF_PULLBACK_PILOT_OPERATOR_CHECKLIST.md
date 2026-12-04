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

**Part 42/43 update.** PR #749 (the Part-41 staging adapter **and** the Part-42 date-anchored bounded-range
request builder + dated-evidence UTC axis) is **MERGED** to `main` at `d7c2713e`. Part 43 then qualified **one
executable, date-bounded read path** for the native pilot: because the deployed `:8807` route is count/position
only (it cannot express a date range — see step 2), Part 43 adds a generic bridge `copy_rates_range` primitive
(`GET /mt5/snapshots/rates_range`), a `rates_range` transport method, and a governed research-side reader
`acquire_pilot_native_range` that binds the **full pilot scope before any broker call**, verifies identity and
bounds on every page, and reuses the merged range builder + the single-subtraction UTC adapter. This path is
**fixture-tested and review-only / DARK**. Retrieval **remains HELD**: the new range endpoint is **not deployed**
to the #50 bridge, and the four PM/Sponsor approvals below are outstanding.

**Part 44 update.** The deployed `GET /mt5/snapshots/rates_range` route is now a **disabled-by-default,
#50-scoped gate** (`serve_pilot_rates_range`): off unless `MT5_RATES_RANGE_PILOT_ENABLED` is set, and when on it
requires the expected #50 account+server identity, `XAUUSD.std`, a `D1`/`H4`/`M15` timeframe, and a window inside
the approved per-timeframe bounds **before any bars are requested** — the pilot scope is now enforced at the
bridge **as well as** in the governed caller (defence in depth). The reusable range primitive stays generic and
internal; the count/M1/tick paths are unchanged. This is **review-only / DARK** on #750; the route is **not
deployed** and the approvals below are unchanged. A route-confirmation and a #50-only deploy/rollback procedure
are added (see "Deploy, confirm, and roll back the #50 range gate").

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

Derived from three in-repo authorities: the frozen spec's window + warm-up + exit tail
(`backtests/htf_pullback_pilots.py` — 2 warm-up dailies **2026-11-02 Mon** + **2026-11-03 Tue**, setup
window `[2026-11-04, 2026-11-24)`, ≤6-H4 variant-B exit tail that ends before 2026-11-26); the pinned scoped
calendar (digest `e04bb1d7…`), whose offset in force from **2026-11-01T06:00:00Z** across the whole pilot
window is **+2** (the +3 October rule is present-but-inert); and the hard cap `2026-11-26T00:00:00Z`.

**The read is a DATE-ANCHORED historical range, not a count from the latest bar (Part 42 correction).**
Build it with `build_bounded_native_range_requests(calendar=<pilot calendar>, server_utc_offset_seconds=<+2>)`,
which returns, per timeframe, the bounded request below **and proves fail-closed that every bar it can
return is in-bounds**. `date_from` clamps to the **+2 regime start** `2026-11-01T06:00:00Z` — **not** the
acquisition floor `2026-11-01T00:00:00Z`, which lies in the prior +3 regime (a single-regime request is
required, so the offset reconciliation holds). `date_to` = the hard cap minus the timeframe duration (the
latest bar-open whose close is still ≤ the cap).

| TF | `date_from` (true-UTC) | `date_to` (true-UTC) = cap − TF |
|----|------------------------|----------------------------------|
| D1 | `2026-11-01T06:00:00Z` | `2026-11-25T00:00:00Z` |
| H4 | `2026-11-01T06:00:00Z` | `2026-11-25T20:00:00Z` |
| M15 | `2026-11-01T06:00:00Z` | `2026-11-25T23:45:00Z` |

By monotonicity, both endpoints in-bounds ⇒ every bar with an open in the closed interval passes the per-bar
`assert_read_window` gate (open ≥ floor, open **<** cap, close ≤ cap). The window contains the two warm-up
dailies (opens `2026-11-01T22:00Z`/`2026-11-02T22:00Z`), the setup window and the exit tail, and **excludes**
the broker-day-2026-11-01 daily (open `2026-10-31T22:00Z`, before the floor and in the +3 regime). Reading the
few extra complete in-regime bars before the first warm-up daily is harmless — the evaluator windows
internally by the calendar + spec.

**Axis (Part 42, established from dated evidence).** The `:8807` bridge forwards each bar's `time` as the raw
MT5 `copy_rates` epoch. The dated read-only probes `docs/evidence/broker_timezone_evidence_v1.md` (summer) and
`..._v2_winter.md` (winter) measured a real MT5 terminal's bar epoch **ahead** of an independent NTP-UTC
instant by exactly the server offset — proving MT5 `copy_rates` epochs are **server-local** and that true UTC
is reached by **subtracting** the offset (step 2b). Scope honesty (RULE 11): those probes are on a
TradersWay-Demo terminal, so they prove the `copy_rates` *mechanism*, not the #50 axis itself; the #50 offset
is first-hand/pin-corroborated, and the final #50-native anchor is your step-1 `utc_axis_anchor` evidence.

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

- [ ] Read native **D1/H4/M15** XAUUSD. Two paths now exist; the gate differs:
      - **Operator-performed** at the **#50 terminal read surface** (the application's terminal-access page
        embedding the #50 RemoteApp — not Guacamole), or
      - **Governed programmatic** via `acquire_pilot_native_range(...)` (Part 43) through the live-bridge
        `rates_range` transport. This reader enforces the full pilot scope **before any broker call** and is
        fixture-proven, but it targets the new `GET /mt5/snapshots/rates_range` endpoint, which is **not yet
        deployed** to the #50 bridge — so this path is **HELD** pending that deployment (see the HELD bullet).
- [ ] **Build the bounded request (Part 42).** Before any read, construct the date-anchored request set with
      `build_bounded_native_range_requests(calendar=<pilot calendar>, server_utc_offset_seconds=<+2 = 7200>)`.
      It returns, per timeframe, a `historical_range` request carrying `date_from_utc`/`date_to_utc` (the
      per-timeframe table above), their server-local echoes (`date_from_server_epoch`/`date_to_server_epoch`
      = true-UTC **+** offset), and the floor/cap. The builder proves fail-closed that both endpoints — and
      therefore every returnable bar — sit inside `[floor, cap)`; a wrong/zero/pre-transition offset or a
      span crossing the +3→+2 change raises here, before any network call.
- [ ] **HELD — the *deployed* `:8807` route cannot express this request; the range-capable path is built but
      not deployed (Part 43).** The deployed bridge exposes only
      `fetch_ohlc_rates(symbol, timeframe, count, start_pos, bind_identity)` → `mt5.copy_rates_from_pos(...)`,
      a **count from the most recent bar** (`start_pos=0` = the *latest* candles, i.e. ≈ December 2026 — it
      overshoots the hard cap and cannot reach the pilot window by date). It has **no** `copy_rates_range`/
      date-anchored form. Part 43 adds exactly that — a generic range primitive
      (`fetch_ohlc_rates_range` → `mt5.copy_rates_range(...)`, validation-first, bars-capped) plus the governed
      `acquire_pilot_native_range` reader; **Part 44** then makes the deployed `GET /mt5/snapshots/rates_range`
      route a **disabled-by-default, #50-scoped gate** (`serve_pilot_rates_range`) that enforces the pilot
      identity/symbol/timeframe/bounds at the bridge too — all **fixture-tested and DARK**. **The live native
      read stays HELD** until that gate is **deployed to the #50 bridge host and enabled for #50** (a
      deployment-approval change — see the ADR-0149 Part-43/44 addenda, the "Deploy, confirm, and roll back"
      procedure, and the approvals section) **and** the PM/Sponsor approvals are granted. Do **not** substitute a
      `start_pos`/`count` read — it cannot honour the authorized bounds.
- [ ] **Architectural note (read before trusting `time`).** When a range-capable read exists, the returned
      `time` is still the **raw MT5 epoch**, which is on the **broker-server clock**, not UTC. The approved
      tick adapter (`tim_is6_50_mt5_tick_adapter`, ADR-0140) treats this epoch as server-time and subtracts an
      evidence-sourced offset to reach true UTC; the current governed candle readers instead reinterpret the
      same epoch *as* UTC with no offset. Both cannot be correct — this is a recorded Amber architectural
      finding for the PM (ADR-0149 Part-41/42 addenda). On the native path the axis **must** be true UTC, so
      step 2b applies the offset exactly once (mirroring the tick adapter). Do **not** feed raw bridge rows
      straight into staging.
- [ ] Every bar strictly within `[2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z)`. This is enforced **downstream**
      by the request builder (bounds proof) and then by the per-bar `assert_read_window` gate inside
      `native_bridge_pages_to_utc_rows`/prepare, which refuses any converted bar at/after the hard cap or
      before the floor — **not** by the raw `:8807` route, which applies no bounds of its own.
- [ ] Keep the warm-up daily bars and the latest variant-B M15 entry + its H4 exit tail.

### 2a. (DARK / HELD) Governed programmatic range read — the one executable procedure (Part 43)

Once the range endpoint is deployed (approval gate 5) and the bounded-read GO is given (gate 1), the whole
of step 2 + step 2b is performed by a **single governed call** that enforces the full pilot scope before any
broker contact and returns true-UTC rows directly:

```
from research.market_data.tim_is6_50_live_bridge_transport import LiveBridgeTransport
from research.market_data.tim_is6_50_xauusd_native_candles import acquire_pilot_native_range

transport = LiveBridgeTransport(base_url=<#50 bridge base>, agent_token=<agent token>, timeout_s=<positive>)
result = acquire_pilot_native_range(
    calendar=<pilot calendar>,            # id + pinned digest enforced
    server_utc_offset_seconds=7200,       # +2; explicit, reconciled against the calendar; no default
    identity_probe=<#50 identity/health probe>,   # Live #50 + XAUUSD.std, trade_mode == 2
    transport=transport,
    timeout_s=<positive>,
    # pilot_name defaults to the named pilot; the call fails closed on any other value
)
native_by_tf = result["native_by_tf"]     # keyed "D"/"H4"/"M15"; feed straight into step 3
```

- The call order is fail-closed: **pilot name → identity bind → bounded in-bounds requests (all three TFs) →
  only then the broker is touched.** Each page is bound to the verified terminal (echoed
  `account_server`/`trade_mode == 2`, non-empty login, same login across all pages), its symbol/timeframe/
  `mode`/bounds echo are confirmed, and **every returned bar's epoch is proven within the authorised
  `[date_from, date_to]`** (the upper bound especially). The UTC subtraction happens exactly once inside.
- `result["provenance"]` (per-TF ids/labels/UTC+epoch bounds/`bar_count`) and `result["identity"]` are
  **value-blind** — no price, no raw login.
- **Alternative (operator-performed) path:** if the read is done by hand at the terminal surface, skip 2a and
  do step 2 + step 2b manually. Either path yields the same `native_by_tf` shape for step 3.

### 2b. Convert bridge server-time pages to true-UTC rows (exactly once) — manual path only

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

The repository path is built, fixture-proven and review-only. Five gates remain, none of which this packet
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
4. **Merge of the Part-43 range-read PR.** PR #748 is MERGED (`fbb4f3a9`) and PR #749 (Part-41 staging
   adapter + Part-42 bounded-range builder + dated-evidence axis) is MERGED (`d7c2713e`). The remaining open
   PR is the **Part-43 range-read path** (bridge `rates_range` primitive + `rates_range` transport +
   `acquire_pilot_native_range` + fixture tests + ADR-0149 Part-43 addendum). It is review-only / DARK;
   merging it is a PM/Sponsor decision and is **not** performed by this packet.
5. **Deploy *and enable* the #50 range gate (deployment-approval change).** The governed read targets
   `GET /mt5/snapshots/rates_range`, now the pilot gate `serve_pilot_rates_range`
   (`scripts/mt5_signal_bridge.py`), which is **not yet deployed** to the #50 bridge host. Deploying it **and
   enabling it for #50** (`MT5_RATES_RANGE_PILOT_ENABLED` + the expected-identity env) is the specific change the
   live read needs; its test evidence is `tests/test_mt5_bridge_rates_range.py` (the generic validation-first /
   bars-cap / bind-identity default tests **and** `TestPilotRatesRangeRoute`: disabled-by-default, fail-closed
   misconfigured, out-of-scope refused before any MT5, wrong account refused before any rates call, allowed
   reaches the primitive) and `tests/test_tim_is6_50_live_bridge_transport.py` (`TestRatesRange`). The gate
   changes nothing on the shared M1 / count-position / tick paths. Follow "Deploy, confirm, and roll back the #50
   range gate" below; confirm the route is gated (OFF → `403`; out-of-scope probe → `400`, no bars) before the
   first governed read.

Scheduling and trading stay OFF, the prospective evaluator stays IDLE, the sealed EURUSD forward window
`[2026-11-30, 2026-12-19)` and the frozen study + its holdout stay sealed, and the broad gold
`is6_xauusd_std_v1` stays PENDING throughout.

## Consolidated approval request (deployment + bounded pilot) — PM/Sponsor, one decision

This is the single request the PM/Sponsor needs to act on for the first governed native read. Granting it
authorises **both** the #50-only deployment **and** the one bounded pilot read; it does **not** authorise signing,
pin placement, the PR merge, or anything on the live/paper trading path (those remain their own gates 2–4 above).

- [ ] **Deploy + enable the #50 range gate.** Deploy the updated `scripts/mt5_signal_bridge.py` to **only** the
      #50 bridge host and set `MT5_RATES_RANGE_PILOT_ENABLED=1`, `MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN=<#50 login>`,
      `MT5_RATES_RANGE_PILOT_EXPECTED_SERVER=IS6Technologies-Live` for that process only. Evidence:
      `tests/test_mt5_bridge_rates_range.py` (incl. `TestPilotRatesRangeRoute`) +
      `tests/test_tim_is6_50_live_bridge_transport.py::TestRatesRange`, both green in CI on the #750 head.
- [ ] **Bounded pilot read GO.** Authorise the authorised #50 operator to perform the single bounded native read
      (step 2a) over the approved per-timeframe windows, strictly **before** `2026-11-26T00:00:00Z`.

Scope reminder (unchanged, enforced in code on both layers): `XAUUSD.std` only; `D1`/`H4`/`M15` only; windows
within the approved per-timeframe bounds; identity pinned to the #50 login on `IS6Technologies-Live`, live
(`trade_mode==2`); read-only; value-blind. No merge, signing, pin-store write, or NAS publication is requested here.

## Deploy, confirm, and roll back the #50 range gate (operator; after approval gate 5)

**Deploy (to the #50 bridge host only).**

1. On the #50 bridge host, place the updated `scripts/mt5_signal_bridge.py` (the reviewed #750 head) and set,
   for the bridge process environment **only**:
   - `MT5_RATES_RANGE_PILOT_ENABLED=1`
   - `MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN=<#50 login>`  (never committed; host env only)
   - `MT5_RATES_RANGE_PILOT_EXPECTED_SERVER=IS6Technologies-Live`
2. Restart the bridge via its **supported service/task mechanism** (its scheduled task / service), never an
   interactive SSH `Start-Process`/`nohup` (permanent RULE 1). No other host, and no other route, is changed.

**Confirm the route is gated before any retrieval** (the operator runs these read-only probes against the #50
bridge, with the bridge token; each is a single GET and pulls **no** pilot bars):

3. **Enablement on:** a correctly-scoped probe returns `200` with `mode":"range"` **and** the identity echo equal to
   the #50 login on `IS6Technologies-Live`. (If it returns `403 rates_range_pilot_disabled`, the flag is not set;
   if `503 rates_range_pilot_misconfigured`, the expected-identity env is missing — fix the env and restart.)
4. **Gate active (positive control for the refusal path, per RULE 11):** an **out-of-scope** probe must be refused
   with **no** bars pulled — e.g. `symbol=EURUSD` (or `timeframe=H1`, or a `date_to` one second past the approved
   per-timeframe bound) returns `400`. This proves the gate is enforcing, not merely that a well-formed request
   happened to pass.
5. **Wrong-account safety:** if the terminal is (or is ever) logged into any account other than #50, a correctly
   scoped probe returns `403 account_identity_mismatch` with no bars — the gate refuses before the rates call.

Only after 3–5 read as expected does the operator proceed to the governed read (step 2a). Keep the probes
value-blind: do not paste the echoed login/server or any price into logs, chat, or evidence; record only the
status code and the `ok/error` field.

**Roll back (if anything is wrong).**

6. Set `MT5_RATES_RANGE_PILOT_ENABLED=0` (or unset it) in the bridge process env and restart via the supported
   mechanism. The route immediately returns to `403 rates_range_pilot_disabled` and touches no MT5 — the pilot is
   fully disabled with a one-variable change, no code change. To fully revert, redeploy the previous
   `scripts/mt5_signal_bridge.py`; the count/M1/tick routes are unaffected either way. No data is written by a
   read, so there is nothing to clean up.
