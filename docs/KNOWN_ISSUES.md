# Known Issues / Sharp Edges

List active problems with reproduction steps and workarounds.

## 🟠 Strategy Lab HTF pullback Part 50 — consolidated receipt; #50 binding CONFIRMED; destination + digests NOT verifiable from records (2 Sponsor decisions); cleartext-login hygiene finding (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; `docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md`)

Part 50 (Nuno/Sponsor chat packet) authorized consolidation + adversarial verification only; gate left OFF; no live range
read, image rebuild, operational signing, pin-store write, or NAS publication; the full Part-45 batch stays unused.

- **#50 binding CONFIRMED (resolves the Part-49 "different account" caveat).** The #50 bridge config
  (`C:\GuvFX\tenants\50\bridge.env.bat`, read value-blind) pins login `…32` + server `IS6Technologies-Live`, no
  range-gate flag (OFF); corroborated in-repo. The Part-49 terminal viewer was a **sibling** `IS6Technologies-Live`
  account (`…31`), so the axis facts transfer as **server+symbol** properties. The PM-owned axis Amber is still **not**
  adjudicated.
- **Destination (Blocker B) — gap is LARGER than previously framed.** `verified_from_records=false`: no approved TIM
  admitted-release destination (host/OS/absolute path) is recorded; no `guvfx.nas_admission.v1` object has ever been
  written. Verifier corrections: (1) `research/market_data/storage.py:RawStore` is **synthetic-only** and did NOT write
  the recorded real RAW object — the real RAW writer is **out-of-repo** (`guvfx-windows-history-agent`), unidentified;
  (2) the sealed destination host is **not** broker-server `IS6Technologies-Live` — docs recommend a **separate
  dedicated Linux runner**, OS still an **open proposal**. **Workaround:** Sponsor declares host+OS+absolute
  repo-external path and decides same-as-`GuvFXData`-NAS vs separate sealed root (no-assumption rule forbids reuse).
- **Digests (Blocker C) — recomputed, not match-verifiable.** `verified_from_records=false`: digests are
  operator-supplied, never cross-checked in preflight (pipeline binds only self-consistency). Offline recompute
  (RULE-11 controlled, independently reproduced): contract `001ea4f5…`; validator candidate A `sha256(v0_3)`
  `eb487f13…`; candidate B `sha256(v0_4)` `056fc014…`. Production validator = **candidate B by inference** (v0.4
  manifest + only the v0.4 module carries the v0.4 session validators), NOT a records match; candidate A's value IS
  committed as a C3 file checksum, which cuts against B. Commit-sensitive; the contract bundle still hashes only the
  v0.3 schema list. **Workaround:** Sponsor+operator declare the authoritative bundle + exact commit/tag to pin.
- **Signer transfer + resume fixtures PASS** (22/0/0; fixture-level in-process fake bridge + disposable key only — the
  real #50 bridge / real managed signer / operational key remain unexercised by design).
- **Security hygiene finding (redacted; predates Part 50; NOT fixed here).** Two committed handoff docs
  (`TIM_IS6_50_OPERATOR_VERIFICATION_HANDOFF.md`, `TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md`) carry the #50 MT5 login in
  **cleartext**, contrary to the value-blind posture. Recommend the operator review/redact. Not in any file this packet
  edits; no secret reproduced.

## 🟠 Strategy Lab HTF pullback Part 49 — preflight receipt; gold axis evidence GATHERED firsthand (server-wide, not #50-direct); bundle-selection ambiguity surfaced (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; `docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md`)

Part 49 (Nuno/Sponsor chat packet) authorized evidence collection + fixture preflight only; the full Part-45 batch stays
unused. Gate left OFF; no live range read, image rebuild, operational signing, pin-store write, or NAS publication.

- **NEW — bundle-digest authoritative-selection ambiguity.** `--contract-bundle-digest` / `--validator-bundle-digest` are
  operator-supplied run-time inputs, not pinned. The in-repo recipe scripts DISAGREE for a v0.4 manifest: the v0.3 smoke +
  v3-operational-proof paths hash `tim_contracts_v0_3.py` as the validator bundle, while the v0.4 session builder hashes
  `tim_contracts_v0_4.py`; all reuse the v0.3 schema-file list (`TIM_V0_3_SCHEMA_FILES`) for the contract bundle, and no
  v0.4 schema-file list exists. Which set the #50 v0.4 pilot must hash is a Sponsor/operator decision, unrecorded.
  **Workaround:** Sponsor declares the authoritative bundle; operator computes the two sha256 at run time. Keep separate
  from the calendar pin `e04bb1d7…` (a calendar pin, not a bundle digest).
- **Gold native D1/H4/M15 axis evidence — GATHERED firsthand 2026-12-04 (was access-blocked).** Nuno authenticated and
  authorized the read-only, value-blind terminal inspection (agent entered no credentials). On `IS6Technologies-Live` /
  `XAUUSD.std`: D1 server-day boundary = **00:00 server** (`d1_boundary_local_min=0`), H4 grid **00/04/08/12/16/20**,
  M15 grid **:00/:15/:30/:45**, independent UTC anchor **+2** (real UTC `15:10:20Z` vs server `17:10:21`, skew-corrected
  7200 s). New record `docs/evidence/broker_timezone_evidence_v3_is6live_xauusd_terminal.md`; 3-refuter check CONFIRMED
  offset+grid (high). **Two residuals (do NOT treat as #50-direct):** (1) the terminal-access viewer bound to a
  **different IS6Technologies-Live account, not the TIM #50 terminal** (logins differ by last digit) — the facts transfer
  only because offset/boundary/grid are **server+symbol properties** and #50 is on `IS6Technologies-Live`/`XAUUSD.std`
  *per record*; operator must confirm that binding. (2) The anchor reads the server **display** clock, so it corroborates
  the server-offset premise as a **measurement/consistency note**, NOT a verdict on the PM-owned axis Amber (not
  adjudicated here). **Next:** operator confirms #50's server/symbol binding and formally asserts the three acceptance
  refs; PM adjudicates the Amber. (The proposed gate-on calibration §7, or a #50-direct viewer, would give a #50-direct
  read.)
- **Wording conflation (proposed fix, NOT applied).** `map_source_open_to_event_start_utc` docstring equates the raw
  server-local instant with `event_start_utc` by analogy to the wrong-side M1 reader; the native-path behaviour is correct
  (input is the already-offset-corrected true-UTC open — identity normalization), the docstring wording is not. Proposed
  reviewed correction in receipt §8; held for Sponsor review, not self-applied.

## 🟠 Strategy Lab HTF pullback Part 48 — live pilot BLOCKED on unmet preconditions (acceptance evidence / destination / bundle digests); #752 merged but inert; NO broker read (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-48 addendum)

Part 48 (Nuno/Sponsor chat packet) authorized the #752 merge **and** the single Part-45 pilot batch. The merge is done
(`main` @ `03b25f2d`, branch preserved, post-merge CI success). The live pilot then **failed closed** at real preconditions
and was **not** run. No gate was enabled and **no broker read occurred**.

- **BLOCKER A (governance firewall) — the step-1 operator acceptance evidence is unrecorded and must not be fabricated.**
  `build_native_acceptance_record` requires non-empty `utc_axis_anchor_ref`, `d1_server_day_boundary_ref` +
  `server_day_boundary_local_min`, and `native_grid_alignment_ref`; Programme Control records only the field names, never
  concrete operator-evidenced refs. These are the explicit human axis-safety control. The `utc_axis_anchor` ("the #50
  source timestamps are true UTC") claim rests on the **PM-owned Amber** finding that the governed candle readers treat the
  server-local epoch *as* UTC while the mechanism evidence says it is +2 and must be subtracted ("both cannot be correct");
  an LLM must not adjudicate that. **Workaround:** PM resolves the axis Amber; the authorized operator records the three
  refs + the evidenced D1 boundary minute from #50-native evidence. Not performable by the model.
- **BLOCKER B — production `GUVFX_DATA_ROOT` is UNVERIFIED/UNDECLARED.** `settings.py` reads it with no default (config
  validates absolute + repo-external but pins no value/host); the dev value is `/Users/nunoamaral/GuvFXData`; the sealed
  production root is "pending a Sponsor-named operator/host". With no data-root there is no pin store to install the scoped
  pin (`is6_xauusd_std_pilot_20261104_20261124_v1`, digest `e04bb1d7…`) into, so the pin was **not** installed (installing
  to a guessed path would violate the no-assumption rule). **Workaround:** Sponsor declares the host + absolute sealed root.
- **BLOCKER C — contract/validator bundle digests unresolved.** `--contract-bundle-digest` / `--validator-bundle-digest`
  bind into the v3 signing material; no concrete recorded values were found. **Workaround:** operator supplies the real
  sha256 of the contract + validator bundles at run time.
- **NON-BLOCKER (reconciled) — the hard cap is a DATA bound, not a run-by deadline.** `assert_read_window` compares each
  bar's open/close to `HARD_READ_CAP_UTC=2026-11-26T00:00:00Z`; there is no `datetime.now()` gate. Running now
  (2026-12-04) over historical Nov-1→25 bars is code-consistent — matching the Part-48 instruction — even though the
  checklist's time-relative "perform the read strictly before the cap" prose now reads as past. Flagged for Sponsor
  reconciliation of the checklist wording.
- **GOTCHA (host) — the operator-facing signer handoff is not yet installed on `WIN-RD8VDS93DK7`.** `GuvFX_TimBatchSigner`
  (task) + `C:\ProgramData\GuvFX\TIM\{batch,signing}` exist, but `C:\GuvFX\signer\wf_sign*.ps1` and the staging dir
  `C:\Users\administrator\activation_stage\wf` are absent — the repo's `ops/tim_release_workflow/wf_sign.ps1` must be
  placed (and RULE 9 AST-parse-validated) on the host before out-of-band signing.

## 🟠 Strategy Lab HTF pullback Part 47 — Part-46 runner hardened (durable one-shot acquisition; verified admission reuse; signer/deploy doc reconciliation); review-only / DARK; live read still HELD on operator enable + 4 approvals (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-47 addendum; same PR #752 on `feat/tim-p46-native-pilot-runner`)

Additive to Part 46. Pipeline + command + docs + tests only; no new files, no reused contract changed.
- **RESOLVED (in-repo) — a second broker read on an ordinary rerun is now impossible.** Part 46 re-read the broker
  whenever staging was not *complete*, so a crash mid-stage would re-acquire on a plain rerun. A durable per-root
  marker (`acquisition.oneshot.json`) is now claimed with `os.O_EXCL` **before** the first broker call; a rerun that
  finds it claimed but staging incomplete (interrupted acquisition / concurrent start) **fails closed with a
  value-blind recovery report and never re-reads**. Complete staging short-circuits to sign/admit. Covered by
  `test_partial_staging_rerun_fails_closed_without_second_read`, `test_interrupted_acquisition_fails_closed_without_read`,
  `test_concurrent_start_second_starter_refused_without_read`.
- **RESOLVED (in-repo) — a local admission-manifest hash match is no longer accepted as proof of reuse.** Admission
  reuse now re-establishes the full release→admission binding verified against the **pinned operational public key**
  (`_verify_admission_binding`): a mismatched, tampered, self-consistent-only, or un-pinned-key admission is rejected,
  never silently reused or overwritten. Covered by `test_mismatched_admission_rejected`,
  `test_self_consistent_admission_hash_is_insufficient`, `test_admission_reuse_requires_pinned_key`, and end-to-end
  `test_tampered_admission_refused_on_rerun`.
- **GOTCHA (operator) — re-acquire is deliberate.** The one-shot marker is never auto-removed. If a genuine
  re-acquisition is required (e.g. the first read was bad), the operator must deliberately remove
  `<dest-root>/acquisition.oneshot.json` **and** any partial staging; otherwise the pipeline fails closed rather than
  reading the broker a second time. A resume with *complete* staging is unaffected.
- **GOTCHA (signer) — `--signer-cmd` wraps the managed task, it does not sign.** The per-signature path is the on-demand
  Windows task `GuvFX_TimBatchSigner` whose Ed25519 private key stays in `C:\ProgramData\GuvFX\TIM\signing` and is never
  passed; the wrapper drives the approved `ops/tim_release_workflow/wf_sign.ps1` stage→trigger→retrieve handoff
  (fields-file in → envelope-file out). Not a direct `tim_signing_provider.py sign-release` subprocess.
- **GOTCHA (deploy) — enabling the pilot is a gate re-enable, not a redeploy.** Per the Part-45 receipt the #50 bridge
  code is already deployed, the range gate is disabled (pristine env), and `GuvFX_TenantBridgeWatchdog_50` is active;
  the operator re-enables via `set_range_gate_env.ps1 -Action enable` + a Task-Scheduler restart (RULE 1), ships no code,
  and leaves the watchdog as-is. The PS edit this packet made is comment-only + ASCII-only; AST-parse-check it on the
  host before first run (RULE 9).
- **🟥→HELD BLOCKER (unchanged) — nothing live runs from this packet.** Same as Part 46: the live read waits on the
  operator enable + four PM/Sponsor approvals + pin-artifact install; the gate stays disabled; PR #752 stays review-only.

## 🟠 Strategy Lab HTF pullback Part 46 — the operator-invoked pilot runner now exists (review-only / DARK); the live read is still HELD on the operator deploy+enable + 4 approvals (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-46 addendum; new PR on `feat/tim-p46-native-pilot-runner`)

Additive to Parts 43–45. All new files; no reused module changed. The runner composes the already-reviewed read/
stage/sign/admit + study/reproduce components behind one command.
- **RESOLVED (in-repo) — the missing wiring that blocked the Part-45 pilot.** Part 45 deployed the gated #50 route but
  there was no single command walking the operator through preflight → read → stage → sign → admit → save → reproduce;
  each step was a manual handoff. `python manage.py run_tim_is6_50_native_pilot` now does the whole sequence, fail-closed
  and value-blind, and is fixture-tested (`backtests.tests_tim_is6_50_native_pilot_runner`, 11 OK).
- **🟥→HELD BLOCKER (unchanged) — nothing live runs from this packet.** The runner only reads the broker when run
  against the **deployed + enabled** #50 gate (the Part-45 operator step) and only signs via an out-of-band managed
  signer; both, plus the four PM/Sponsor approvals and the pin-artifact install, remain outside this packet. The gate
  stays disabled; this PR stays review-only.
- **GOTCHA (install-time) — pilot vs the older M1 scoped calendar.** Install the **native** pilot pin
  `is6_xauusd_std_pilot_20261104_20261124_v1` (digest `e04bb1d7…7926e7a`), NOT the earlier **M1** scoped calendar
  `is6_xauusd_std_scoped_20261124_v1` (digest `9731aa27…`). They are different pilots; the runner's preflight pins the
  native one by digest and fails closed on any other. The artifact
  `research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json` is committed but **not
  installed** to any live data root — the PM copies it onto the host and points `--calendar-pinstore` at it.
- **GOTCHA (secrets) — the bridge token is never on the command line.** `run_tim_is6_50_native_pilot` reads it from an
  env var by NAME (`--agent-token-env`, default `GUVFX_AGENT_TOKEN`) and fails closed if unset. `set_range_gate_env.ps1`
  likewise never writes the `#50` login to Git (`-ExpectedLogin` is host-only) and is ASCII-only — AST-parse-check it on
  the host before first run (RULE 9) and restart the tenant task via Task Scheduler, not `Start-Process` (RULE 1).

## 🟠 Strategy Lab HTF pullback Part 44 — the deployed range route is now a disabled-by-default #50 gate (pilot scope enforced at the bridge too); live read HELD on deploy+enable + 4 approvals (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-44 addendum; same review-only / DARK PR #750 on `feat/tim-native-range-read-path`)

Additive to Part 43. Only `scripts/mt5_signal_bridge.py` (route layer) + `tests/test_mt5_bridge_rates_range.py` + the ADR +
handoff docs + the operator checklist changed. The reusable range **primitive is unchanged and internal**; count/M1/tick
paths untouched.
- **RESOLVED (in-repo) — the Part-43 deployment gap (a generic, always-on range route once deployed).** The deployed
  `GET /mt5/snapshots/rates_range` is now the gate `serve_pilot_rates_range`: **disabled by default**
  (`MT5_RATES_RANGE_PILOT_ENABLED` unset → `403`), **fail-closed** `503` if enabled without the expected-identity env, and
  when enabled it enforces the expected #50 identity + `XAUUSD.std` + `D1`/`H4`/`M15` + approved per-TF bounds **before any
  bars** (out-of-scope → `400` before any MT5; wrong/absent account → `403`/`502` before any rates call). Defence in depth:
  the governed caller still enforces the same scope; the bridge now does too. Value-blind; emits no logs.
- **🟥→HELD BLOCKER (unchanged) — the gate is NOT DEPLOYED / NOT ENABLED on the #50 host.** The live native read is **HELD**
  until the gate is **deployed and enabled for #50** (deployment-approval change; evidence = `TestPilotRatesRangeRoute` in
  `tests/test_mt5_bridge_rates_range.py` + `TestRatesRange`) **and** the four PM/Sponsor approvals are granted. See the
  operator checklist "Deploy, confirm, and roll back the #50 range gate" (confirm OFF → `403`; out-of-scope → `400`, no bars)
  and the consolidated approval request. **To fully disable at any time:** `MT5_RATES_RANGE_PILOT_ENABLED=0` + restart via
  the supported task mechanism (RULE 1) → route returns to `403`, no MT5.
- **GOTCHA (deploy-time) — the expected identity is env-only, never committed.** Deploying without
  `MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN` / `_EXPECTED_SERVER` (or with a whitespace-only value — these are stripped) yields
  `503 rates_range_pilot_misconfigured` by design (fail closed); set both on the #50 host process and restart.
- **SHARP EDGE (logging scope, from the Part-44 adversarial review) — the gate code logs nothing, but identity attach
  uses the shared `guarded_initialize`.** On the enabled path, when `MT5_GUARDED_ATTACH=1`, `guarded_initialize` emits
  its standard `guarded_attach ok: {login_masked:'****XXXX', server:'<full server>', trade_mode:…}` audit line (masked
  login, server name — **no price**), exactly as the count/M1/tick routes already do; the pre-fetch identity read + the
  fetch each trigger it (two lines per served request). This is **pre-existing shared behaviour, unchanged by Part 44**
  (not drive-by-modified), and the server is not a credential; the `serve_pilot_rates_range` contract is accurately that
  the **gate code itself** emits no logs and refusals are value-blind. If full silence is ever required on this path, that
  is a shared-logging change to `guarded_initialize` (Amber; affects every route) — not done here.

## 🟠 Strategy Lab HTF pullback Part 43 — range-capable read path built (DARK); the `:8807` route limitation is now RESOLVED IN-REPO but NOT DEPLOYED (live read HELD on deploy + 4 approvals) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-43 addendum; NEW review-only / DARK PR off `main` @ `d7c2713e`)

Additive to Part 42. No shared application file modified; `scripts/mt5_signal_bridge.py` gains an **additive** range
endpoint beside the untouched count/position route; the native module + transport + their fixtures + the ADR + handoff docs
+ the operator checklist changed.
- **RESOLVED (in-repo) — the Part-42 "no date-range path exists" blocker.** A generic
  `GET /mt5/snapshots/rates_range` (`fetch_ohlc_rates_range` → `mt5.copy_rates_range`, validation-first + bars-cap 5000, no
  pilot semantics), a `rates_range` transport method, and a governed `acquire_pilot_native_range(...)` reader (full pilot
  scope bound **before any broker call**; per-page identity + bounds proof; single UTC subtraction) now express the bounded
  request end-to-end, fixture-tested. The count/position `fetch_ohlc_rates` path is **unchanged**.
- **🟥→HELD BLOCKER (transformed) — the range endpoint is NOT DEPLOYED to the #50 bridge host.** The new
  `/mt5/snapshots/rates_range` exists only in the repo (DARK). The live native read is **HELD** until it is **deployed** to
  the host (a deployment-approval change; test evidence = `tests/test_mt5_bridge_rates_range.py` +
  `TestRatesRange` in `tests/test_tim_is6_50_live_bridge_transport.py`) **and** the four PM/Sponsor approvals are granted
  (bounded-read GO < `2026-11-26T00:00:00Z` cap; operational signing GO + key pin; pin placement `…7926e7a`; merge of the
  Part-43 DARK PR). Do **not** fall back to a `start_pos`/`count` read — it cannot honour the bounds.
- **SHARP EDGE (unchanged) — the Part-41 axis "both-can't-be-correct" finding stays PM-owned Amber.** The governed candle
  readers (`tim_is6_50_bridge_reader`, deals endpoint) still treat the MT5 epoch *as* UTC while the tick adapter + this
  native path subtract the offset. The native reader asserts `trade_mode == 2` + server-echo identity but takes the offset
  as an explicit, calendar-reconciled input; the authoritative #50 axis anchor remains the operator's `utc_axis_anchor`
  acceptance evidence. Shared M1 + tick readers untouched.

## 🟠 Strategy Lab HTF pullback Part 42 — the approved `:8807` route cannot express a date range (live read HELD); axis mechanism now proven server-local; count/start_pos=0 read corrected (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-42 addendum; same review-only / DARK PR on `feat/tim-native-bridge-utc-adapter`)

Additive to Part 41. No shared application file modified; the native module + its fixtures + the ADR + handoff docs + the
operator checklist changed only.
- **🟥→HELD BLOCKER — the authorized `:8807` bridge route is position/count-only and cannot honour the authorized date
  bounds.** `fetch_ohlc_rates(symbol, timeframe, count, start_pos, bind_identity)` wraps `mt5.copy_rates_from_pos` only;
  `start_pos=0` is the **most recent** bar and `count` walks backwards, so a count-based read returns ≈ December 2026 and
  overshoots the hard cap — it can never reach the November pilot window by date. There is **no** `copy_rates_range`/
  date-anchored form on the bridge. *Workaround:* the request is now built date-anchored via
  `build_bounded_native_range_request(s)` and proven in-bounds fail-closed, but the **live native read is HELD** until a
  range-capable retrieval path exists at the #50 terminal (operator-performed). Do **not** substitute a `start_pos`/`count`
  read — it cannot honour the bounds. *Repro:* `scripts/mt5_signal_bridge.py` `fetch_ohlc_rates` → `copy_rates_from_pos(...)`
  (no range variant); handler `/mt5/snapshots/rates` parses only `symbol/timeframe/count/start_pos/bind_identity`.
- **CORRECTED (Part 40/41 checklist defect) — "the code refuses at the route" was wrong.** The raw `:8807` route applies
  **no** bounds. The authorized interval `[2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z)` is enforced **downstream**: first by
  `build_bounded_native_range_request` (bounds proof), then by the per-bar `assert_read_window` gate inside
  `native_bridge_pages_to_utc_rows`/prepare. Checklist wording fixed accordingly.
- **SHARP EDGE — single-regime request required.** The acquisition floor `2026-11-01T00:00:00Z` is in the prior +3 regime;
  the pinned calendar's pilot offset starts at `2026-11-01T06:00:00Z`. `date_from` therefore clamps **up** to the regime
  start (via `_regime_start_min`, derived from the calendar rules — never hard-coded), or offset reconciliation fails closed.
- **🟠 ARCHITECTURAL FINDING UPDATE (still Amber, PM-owned) — the `copy_rates` axis mechanism is now proven server-local
  (subtract once), but the repo is still internally inconsistent.** Part 42's two dated probes
  (`broker_timezone_evidence_v1.md` summer +3; `..._v2_winter.md` winter +2) each measured a real MT5 terminal's
  `copy_rates` epoch **ahead** of NTP-UTC by exactly the server offset ⇒ MT5 `copy_rates` epochs are **server-local**; true
  UTC = subtract once (what `native_bridge_pages_to_utc_rows` and the tick adapter do). **RULE 11 scope:** the probes are on
  **TradersWay-Demo**, so they prove the `copy_rates` *mechanism*, not the #50 axis — the #50 anchor stays the operator's
  `utc_axis_anchor`. The governed candle readers (`tim_is6_50_bridge_reader._min_iso`, sealed capture) and the deals endpoint
  still treat the same epoch *as* UTC; characterising those paths as "on the wrong side" is **extrapolation from the mechanism
  evidence, not a dated probe of those exact code paths** (RULE 7). Picking a convention repo-wide stays a PM-gated
  architectural decision — not fixed this packet; the sealed EURUSD M1 path stays sealed. *Repro:* compare
  `tim_is6_50_mt5_tick_adapter` (`ms − self._offset_s * 1000`) against `tim_is6_50_bridge_reader._min_iso`
  (`datetime.fromtimestamp(epoch_min*60, utc)`).
- **UNCHANGED dependency — the gold run is blocked on PM/Sponsor + operator, not on code:** a range-capable retrieval path,
  the bounded-read authorisation (strictly `< 2026-11-26`), the operational-signing GO + operational public-key pin, the
  approved pilot-calendar pin placement (digest `e04bb1d7…7926e7a`), and the #749 repo-only merge. See
  `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`.

## 🟠 Strategy Lab HTF pullback Part 41 — timestamp-axis architectural inconsistency surfaced (Amber, PM-owned); #50→staging handoff proven + smallest UTC adapter built, retrieval HELD (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-04; ADR-0149 Part-41 addendum; NEW review-only / DARK PR on `feat/tim-native-bridge-utc-adapter`, NOT merged)

Additive to Part 40. PR #748 is MERGED (`fbb4f3a9`). No shared application file modified; the native module +
its fixtures + the ADR + handoff docs changed only.
- **🟠 ARCHITECTURAL FINDING (Amber, for PM — not fixed this packet, RULE 2) — the MT5 epoch is interpreted on *two
  incompatible axes* across the codebase.** The `:8807` bridge `fetch_ohlc_rates` (and the deals endpoint) return the **raw
  MT5 epoch** `int(rate[0])`, which is on the **broker-server** clock. The approved tick adapter
  (`research/market_data/tim_is6_50_mt5_tick_adapter.py`, ADR-0140) treats it as server-time and **subtracts** an
  evidence-sourced `server_utc_offset_seconds` to reach true UTC. The governed candle readers
  (`tim_is6_50_bridge_reader._min_iso`, `tim_is6_50_sealed_capture`) and the native identity map instead reinterpret the same
  epoch **as UTC with no offset**. Both cannot be correct. Surfaced as a finding, **not** silently reconciled (picking a
  convention repo-wide is a PM-gated architectural decision). *Repro:* compare `tim_is6_50_mt5_tick_adapter` line ~176
  (`ms - self._offset_s * 1000`) against `tim_is6_50_bridge_reader._min_iso` (`datetime.fromtimestamp(epoch_min*60, utc)`).
- **SHARP EDGE — on the native path the candle axis MUST be true UTC, so bridge rows cannot be fed straight into staging.**
  The smallest reviewed adapter `native_bridge_pages_to_utc_rows(pages_by_tf, *, calendar, server_utc_offset_seconds)`
  (appended to `tim_is6_50_xauusd_native_candles.py`) mirrors the tick-adapter convention: offset is an explicit int with
  **no default** (evidence-sourced from `docs/evidence/broker_timezone_evidence_*.md`; +2 ⇒ `7200` for this window),
  subtracted **exactly once**, then reconciled against the pinned calendar at every converted instant (offset 0 / wrong
  offset / a span crossing the +3→+2 change at 2026-11-01T06:00Z all fail closed). **Limitation:** the downstream
  native-alignment gate confirms grid alignment but is **not** an independent axis safety-net — a consistently-wrong offset
  that still lands on the grid would pass alignment; the step-1 `utc_axis_anchor` acceptance is the human control that closes
  that gap. Fixture-tested only; **no live read performed** (retrieval HELD).
- **UNCHANGED dependency — the gold run is blocked on PM/Sponsor + operator, not on code:** the bounded-read authorisation
  (strictly `< 2026-11-26`), the operational-signing GO + operational public-key pin, the approved pilot-calendar pin
  placement (digest `e04bb1d7…`), and the Part-41 adapter PR merge decision. See
  `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`.

## 🟢 Strategy Lab HTF pullback Part 40 — native-path CI greened + operator path proven end-to-end (scoped, review-only); gold-run dependency UNCHANGED (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03; ADR-0149 addendum; SAME review-only PR #748 on `feat/tim-htf-native-candle-path`, NOT merged)

Additive to Part 39 (same branch/PR). No shared application file modified; `.github/workflows/ci.yml` and the native module +
its fixtures changed only.
- **SHARP EDGE (recurring) — the governance text-scan forbids the literals `UTC+2`/`+02:00`/`7200` anywhere in
  `research/market_data/*.py`, *including prose/docstrings*.** `test_market_data_foundation.TestNoHardcodedOffset` globs the
  whole directory and asserts none contain those literals, so that an offset is only ever read from the pinned calendar's
  `utc_offset_rules`. The Part-39 head `0d899741` failed CI purely because two docstring sentences in
  `tim_is6_50_xauusd_native_candles.py` used the string `UTC+2` — the code never hard-codes the offset. Fixed by rephrasing
  ("two hours ahead of UTC"); **any future edit to a `research/market_data/*.py` docstring must avoid those three literals.**
- **SHARP EDGE (recurring) — required CI (`market-data-foundation`) uses an explicit per-file `-p` allow-list, not broad
  discovery.** A new `test_tim_*`/`test_market_data_*` suite is NOT exercised by required CI until it is added as its own `-p`
  step in that job. The two ADR-0149 suites were missing and have been added; **add new suites there or they run nowhere in
  required CI.** (The backend end-to-end pilot is covered separately by the `backend` job's `manage.py test` discovery.)
- **RESOLVED — the operator path from the #50 terminal to the runner is now named and proven.** Approved native D1/H4/M15 read
  method = the authorised #50 operator's bounded read at the #50 terminal read surface (the app terminal-access page embedding
  the #50 RemoteApp, **not** Guacamole). The `:8807` bridge `fetch_ohlc_rates` is timeframe-capable but no *governed* caller
  drives it above M1, and this packet adds none (read-surface selection is PM-owned — see ADR-0149 addendum "two must-not-drift
  facts"). Exact staging entry point = `acquire_and_stage_pilot_native(native_by_tf, dest_root, …)`, one gated call wrapping
  prepare+stage; the end-to-end test drives through it. `build_native_acceptance_record(…)` records the three operator-evidence
  facts (source UTC ref; broker daily-candle boundary + server-local minute; H4/M15 native-grid ref) and round-trips the
  admission gate; the value-blind record + digest are bound into every staged manifest/request so they travel through the
  managed signature into admission (no-acceptance staging stays byte-identical — regression-guarded). Operator run-book:
  `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`.
- **UNCHANGED dependency — the gold run is blocked on four PM/Sponsor approvals,** not on code: the bounded-read authorisation,
  the operational-signing GO + operational public-key pin, the approved pilot-calendar pin placement (digest `e04bb1d7…`), and
  the PR #748 merge decision. Broad gold `is6_xauusd_std_v1` PENDING; evaluator idle; EURUSD sealed; frozen holdout sealed.

## 🟢 Strategy Lab HTF pullback Part 39 — native higher-timeframe alignment + the signed→admitted bridge RESOLVED (scoped, review-only); gold-data dependency UNCHANGED (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03; ADR-0149; review-only PR on `feat/tim-htf-native-candle-path`, base merged main `1d724007`, NOT merged)

Adds a narrowly-scoped, read-only native D1/H4/M15 candle path for the named November pilot. **All new files; no shared file
modified** (`git diff HEAD` on tracked shared code empty; the M1-only `InstrumentSpec` invariant, the M1 bridge reader, the
fixture-writer validators/writer, the signed-release builder/CLI and the study core are untouched):
- **RESOLVED — native higher-timeframe bars would have been refused by the offset-0 alignment check.** The offline writer's
  `_validate_timeframe_candles` enforces `om % tf_min == 0` on the TRUE-UTC open — correct only for an offset-0 server. Under
  IS6 #50's UTC+2 (whole pilot window), a real native daily bar opens at server-midnight `22:00Z` (`1320 % 1440 ≠ 0`) and
  native H4 at `22/02/06/10/14/18Z` (`% 240 ≠ 0`); both would be wrongly refused, and re-stamping onto the UTC grid would move
  the broker-day boundary. The native path (`tim_is6_50_xauusd_native_candles.assert_native_alignment`) validates NATIVE
  server-grid alignment via the pinned calendar offset: `(open_min+offset) % tf_min == 0` for H4/M15, and for D1 the
  server-local open-minute-of-day must equal an OPERATOR-EVIDENCED server-day boundary (never assumed server-midnight). M15 is
  unaffected (whole-hour offset keeps quarter-hours on-grid). Pinned by `NativeAlignmentTests` (accepts broker-midnight daily
  at +2; rejects UTC-midnight daily + UTC-grid H4), with a positive + negative control (RULE 11).
- **RESOLVED — the signed-release → admitted-release bridge was MISSING.** The only writer of the admitted
  `guvfx.nas_admission.v1` format (`tim_htf_fixture_writer`) went raw-candles → admitted UNSIGNED and verified no signature;
  the signed v0.4 pipeline terminated at a signed release whose Ed25519 signature was never carried into admission. The new
  `tim_native_release_adapter.admit_signed_native_release` verifies the operational signature against the pinned trust store
  (fail-closed: malformed envelope / manifest-digest tamper / K-7 mismatch / unknown-revoked-expired key / synthetic signature
  / invalid signature / canonical_parquet path-escape / unsafe name / malformed `files[]`), re-hashes the parquet against the
  signed digest, enforces output scope (XAUUSD + D1/H4/M15, repo-external dest), and only then writes the admitted release.
  Pinned by `HappyPathTests` + `FailClosedTests` (20 tests). The end-to-end binding (native → stage → sign with a DISPOSABLE
  test key → admit → run → `reproduce` identical digest) is pinned by `backtests.tests_htf_pullback_native_pilot` (2 tests).
- **Fail-closed, single mapping, value-blind.** source open → event_start_utc is the IDENTITY map defined in ONE place; the
  "source axis is true UTC" claim is the `utc_axis_anchor` acceptance check, not a code assumption; OHLC consistency is now
  enforced on the native path (`assert_ohlc_consistent`); all errors carry ids/slots/open_time/counts only, never a raw price.

### 🟠 UNCHANGED — first real gold run still blocked on operator evidence + approved data (out of this packet)
Running the pilot needs, OUT of this packet: the authorised #50 operator asserting the three acceptance checks and performing
the bounded native read (strictly `< 2026-11-26T00:00:00Z`); the managed signer signing the three releases with the
OPERATIONAL key; and the public verification key + approved pilot pin (digest `e04bb1d7…`) placed in the out-of-band
trust/pin stores. The broad `is6_xauusd_std_v1` gold calendar (candidate digest `65939514…`) remains PENDING. No
dealing-desk contact in any of this.

## 🟢 Strategy Lab HTF pullback Part 29 — replay fidelity + cutoff semantics RESOLVED; gold-data dependency UNCHANGED (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03; ADR-0148, amends ADR-0147; review-only PR #746, NOT merged)

Refines the Part-28 work on the same unmerged branch `feat/tim-htf-in-window-gate-and-fixture-writer`:
- **RESOLVED — replay was not version-aware.** Before Part 29, `reproduce()` re-ran the CURRENT evaluator and
  stamped the current revision, so the v1→v2 bump would have broken reproduction of any study saved under v1. Now
  `reproduce()` replays at the record's STORED `evaluator_revision`; a v1 study reproduces its original digest after the
  build is v2; v1 and v2 digests differ yet each reproduces independently. Pinned by `DurableStudyTests` +
  `tests_htf_pullback_study_views`.
- **RESOLVED — the cutoff used the wrong instant.** The Part-28 gate keyed on the setup bar's OPEN; a bar that opens
  in-window but closes at/after `date_to` was wrongly admitted. Now the gate keys on the setup bar's CLOSE
  (confirmation = the instant it becomes knowable). Under the gold calendar this changes no in-session opportunity (the
  only midnight-closing 4H bar is the 20:00Z daily-break bar); it matters for any calendar whose session spans a cutoff
  midnight. Pinned by `InWindowGateTests`.
- **RESOLVED (defensive) — an unreplayable revision now fails closed explicitly.** Unknown OR blank stored revisions
  raise `UnsupportedEvaluatorRevision` → the reproduce endpoint returns `{reproduced:false,
  reason:"unsupported_evaluator_revision", stored/supported revisions}` rather than silently recomputing at current.
- **PARTIAL — native-candle preparation added; real M1→D1 aggregation still uncoded.** `prepare_native_candles`
  (PRIMARY) + `aggregate_m1_to_timeframe` (FALLBACK, H4/M15 UTC-grid only, D1 REFUSED) prepare SOURCE candles for the
  existing release workflow. The real session-aware M1→D1 aggregator (broker server-day boundary) remains uncoded and
  in the excluded broker-retrieval/NAS scope — see the gold-data bullet below.

### 🟠 UNCHANGED — first real gold run still blocked on calendar evidence + approved data (out of this packet)
The corrected `is6_xauusd_std_v1` pin (candidate digest `65939514…`) stays PENDING on the read-only operator handoff
`docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md`: XAUUSD.std broker hours + daily break; 26–27 Nov 2026 Thanksgiving
exceptions; and the warm-up-date (2026-10-29/30) server offset resolving the committed calendar's EU-DST against the
verified IS6 #50 US-DST clock (band `[2026-10-25T01:00Z, 2026-11-01T06:00Z)`). Then: PM accepts the `EVALUATOR_REVISION
v2` bump (ADR-0147 Amber) → the real M1→D1/H4/M15 session-aware aggregator → broker retrieval of native XAUUSD D1/H4/M15
for `[2026-10-29 .. ≤2026-11-27]` → admission + signing + NAS publication. No dealing-desk contact in any of this.

## 🟢 Strategy Lab HTF pullback Part 28 — the in-window gate is RESOLVED; the NAS-writer gap is PARTIALLY closed (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03; ADR-0147; review-only, NOT merged)

Addresses the Part-27 section immediately below. On the review-only branch
`feat/tim-htf-in-window-gate-and-fixture-writer` (NOT merged this packet):
- **RESOLVED — in-window gate.** `detect_opportunities` now enforces `date_from ≤ sb.open < date_to` on the 4H setup
  bar's open; pre-window setups can no longer be silently evaluated. `EVALUATOR_REVISION v1→v2` (re-digests results).
  Boundaries + warm-up-informs + window-end UNRESOLVED pinned by `InWindowGateTests` (6 tests).
- **PARTIAL — NAS writer.** A deterministic offline *fixture* writer now exists
  (`research/market_data/tim_htf_fixture_writer.py`): it stages native D1/H4/M15 `guvfx.nas_admission.v1` releases the
  governed reader reproduces byte-identically, runs the six admission validations, and emits UNSIGNED signing inputs. It
  does **NOT** aggregate raw M1→D1/H4/M15, sign, admit, or publish — the real session-aware aggregation writer + signing
  + NAS publication remain uncoded and in the excluded broker-retrieval/NAS scope. See the two bullets below for the
  residual gap.

## 🟠 Strategy Lab HTF pullback Part 27 — the gold study stack LANDED on main, but two correctness properties are NOT code-enforced (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03) — SEE Part-28 RESOLUTION ABOVE

Stack merged to main (repository-only, Sponsor-approved): #744→#743-branch `dd54f500`, #743→main `505c20dd`,
#745→main after retarget (SHA in Programme Control). DARK; evaluator idle. The Part-26 offset finding below still
blocks the broader gold pin. Two additional sharp edges confirmed from the merged code (the FIRST is now resolved on
the Part-28 review branch; the SECOND is only partially closed — see above):

- **"Only in-window opportunities are evaluated" is NOT code-enforced.** Neither `htf_pullback_study.evaluate_study`
  nor the #745 adapter `htf_pullback_dataset_api.load_approved_bundle` slices candles by `spec.date_from/date_to`;
  `detect_opportunities` treats EVERY complete in-session H4 bar with ≥`pullback_len` H4 and ≥`trend_lookback_days+1`
  D1 visible as a setup candidate. So the invariant holds ONLY if the admitted **H4** release begins exactly
  `pullback_len-1` (=1) in-session H4 bar before `date_from` (that single bar is auto-skipped for lacking pullback
  history). A release carrying extra pre-window in-session H4 bars would SILENTLY evaluate pre-window setups. Repro:
  compose a bundle whose H4 list starts several in-session bars before `date_from` → extra opportunities appear with no
  error. Workaround today: the admitted-release boundary must be exact; there is no guard. Robust fix (deferred, touches
  the just-frozen study → needs ADR + re-digest): an in-window setup gate `date_from ≤ sb.open < date_to`.
- **No in-repo NAS-admission WRITER.** Only the consumer (`htf_pullback_dataset_api.py`) and test helpers
  (`tests_htf_pullback_dataset._write_release`/`_write_parquet`) produce `guvfx.nas_admission.v1` releases. The real
  writer (session-aware M1→D1/H4/M15 aggregation + windowed emission honouring the boundary above + signing) is uncoded
  and sits in the excluded broker-retrieval/NAS-publication scope. The consume path is fully fixture-proven; a real pilot
  cannot run until the writer + real admitted releases + a corrected approved calendar exist.

## 🟠 Strategy Lab HTF pullback Part 26 — gold calendar `is6_xauusd_std_v1` offset rules CONTRADICT the verified IS6 #50 server clock (blocks the broader gold pin) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03)

- **The committed gold calendar's UTC-offset model disagrees with broker reality.** `research/market_data/calendars/is6_xauusd_std_v1.json` encodes **EU-DST** rules (`iana_timezone` `Europe/Athens`; autumn +3→+2 on **2026-10-25**, EU last-Sunday-of-Oct). But the VERIFIED IS6 #50 server clock follows the EET/EEST magnitude (+2/+3) on **US-DST transition timing** — autumn +3→+2 on **2026-11-01** (first Sunday of Nov) — as recorded in ADR-0131 and encoded in the APPROVED EURUSD pin `is6_eurusd_std_v1` (same `source_id mt5_is6_live_50`) and the scoped XAUUSD pilot. `calendars/README.md` incorrectly asserts gold uses the "same broker-server UTC-offset rules as EURUSD"; the committed bytes contradict that across **2026-10-25..2026-11-01** (gold says +2, server is still +3). The timezone-evidence consumer binds a v0.4 record only when its offset rules EQUAL the approved calendar's, so a server-truthful record would be REJECTED against the gold file as written for any window spanning that seam.
- **Impact:** blocks approval of the broader `is6_xauusd_std_v1` pin until the offset rules are reconciled to the server-truthful (US-DST-tracked) model. **Does NOT affect the proposed slice** `[2026-11-02, 2026-11-28)` — it starts after 2026-11-01, so both models agree on +2 inside it.
- **Also still missing to approve the gold pin:** broker trading-hours evidence (the daily break 22:00–23:00 local + week open/close are *representative*, NOT broker-evidenced), metal holidays/date-exceptions (empty placeholders), and PM lifecycle approval into the out-of-band pin store. Direct MT5 verification is unavailable: the `:8807` bridge has no `SYMBOL_SESSION`/`symbol_info` route and the live bridge is Sponsor-gated (RED).
- **Candidate for approval (exact):** id `is6_xauusd_std_v1`, digest `65939514afd1b64ba6cd252c6969f2bdde11f01647278c91d4f081c625711888`, schema_version 1.0, status CANDIDATE. Only approved XAUUSD pin today = scoped `is6_xauusd_std_scoped_20261124_v1` (`9731aa27…`, single 2026-11-24 window) which ≠ the frozen `spec.calendar_id`.
- **Exact run bounds (Part 26):** bar counts are code-derived and FIRM (warm-up 2×D1 + 2×H4 + 0×M15, binding 2×D1; tail 6×H4 else UNRESOLVED; spec `[2026-11-02,2026-11-28)`); the warm-up-start / tail-end UTC timestamps (≈ 2026-10-28T22:00Z / 2026-11-27T20:00Z) are **ALIGNMENT-DEPENDENT ESTIMATES** — they depend on MT5 candle alignment (D1 server-day vs UTC-day; H4 UTC-4h vs broker-4h) which cannot be pinned until native XAUUSD candles are acquired. Fix alignment at acquisition/admission before any retrieval.
- **Admission gaps:** no in-repo WRITER of `guvfx.nas_admission.v1` (only the test fixture + the consumer); no session-aware M1→D1/H4/M15 aggregator; no derived-vs-native spot-check convention.

## 🟢 Strategy Lab HTF pullback Part 25 — Parquet tool is DuckDB (not pyarrow); smallest-useful XAUUSD dataset qualified (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03)

- **pyarrow is NOT a repo dependency — use DuckDB for Parquet.** Part 24's dataset path used pyarrow, which is
  declared in no requirements file; the backend CI job installs only `backend/requirements.txt` and runs
  `manage.py test`, so `import pyarrow` in `backtests.tests_htf_pullback_dataset` broke collection (red backend CI on
  `936fed29`). The repo convention is DuckDB (`read_parquet` / `COPY … (FORMAT PARQUET)`; `duckdb==1.5.4` pinned in
  `requirements-research.txt`). Fixed in `eef79a14`/`facb0e14`: adapter reader + test writer rewritten to DuckDB,
  pyarrow removed, `duckdb==1.5.4` added to `backend/requirements.txt`. **Any new backend code that reads/writes
  Parquet must use DuckDB, not pyarrow.** These Django DB tests can run only in the backend CI job (the only job with a
  Postgres service + Django discovery); the research/market-data jobs are Py3.14, no DB.
- **No session-aware M1→D1/H4/M15 aggregator; no derived-vs-native spot-check (two gaps).** HTF bars are only
  *consumed* as three admitted single-timeframe releases; there is a derived-release *validation* contract
  (coarser-integer-multiple, `bucket_policy=left_closed_right_open`) but no bar-building code, and no codified
  derived-vs-broker-native parity spot-check. Deriving D1/H4/M15 from an approved gold M1 source would require building
  both — a new bounded packet.
- **Smallest useful XAUUSD dataset (still unavailable).** To run the frozen spec once on approved gold history: XAUUSD
  D1+H4+M15 over **[2026-11-02, 2026-11-28) UTC** + warm-up (≥2 D1, ≥2 H4 before 2026-11-02, ≈ back to 2026-10-28) +
  tail (≥6 H4 after the last setup; the 2026-11-28/29 weekend and the 2026-11-30 sealed window truncate late setups),
  under an **approved** `is6_xauusd_std_v1` pin, simulated costs. ~19 gold session-days → clears `min_sessions=10` but
  likely below `min_opportunities=30` ⇒ an honest pipeline run (insufficient_evidence), not a powered verdict (which
  needs ~150–300 setups ≈ 7mo–4yr = a new, holdout-burning spec). Approving `is6_xauusd_std_v1` needs IS6 XAUUSD.std
  broker trading-hours evidence (exact daily break + week open/close) **plus** PM approval (awaiting the IS6FX
  session-continuity reply). The quantitative floor/power doc `docs/TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md`
  lives on #744's branch, not #743/#745's.

## 🟢 Strategy Lab HTF pullback — approved-dataset run path is DARK; no approved gold history; merge is PM-gated (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 24, 2026-12-03)

- **No approved XAUUSD D1/H4/M15 history and no approved gold-calendar pin.** `GUVFX_DATA_ROOT` is set to a real
  root, but it holds no admitted `guvfx.nas_admission.v1` XAUUSD **D1/H4/M15** candle releases, and the approved
  calendar pin store has no `is6_xauusd_std_v1` entry (only the scoped one-day `is6_xauusd_std_scoped_20261124_v1`,
  which does NOT match the frozen `spec.calendar_id`). So the real gold run (`run_htf_pullback_from_dataset`) FAILS
  CLOSED today — 0 eligible session-days vs the 30-session intake floor. This is a data/approval gap, not a code
  bug. Smallest fix: admit + approve one bounded D1/H4/M15 gold slice and an `is6_xauusd_std_v1` pin.
- **The 240-minute pilot is not candle history.** The XAUUSD 240-min pilot (ADR-0141) is a Sponsor-gated live-bridge
  *acquisition boundary* producing no offline candles; it is a pipeline check, never verdict evidence.
- **#743/#744 are merge-ready but NOT merged (PM gate).** Both OPEN, MERGEABLE/CLEAN, all 5 checks green; #744 stacked
  on #743, #743 targets main. Not merged because merging shared branches/main is PM-owned + irreversible and **no
  merge authority is recorded**. Do not merge without a recorded PM authorization.
- **ADR-0146 approved-dataset-reference boundary is Amber, flagged for PM.** The reference shape (three admitted
  single-TF releases + an out-of-band approved calendar pin) is a new, conservative, operator-only boundary into the
  governed study; it is DARK and not self-approved.
## 🟢 Strategy Lab HTF pullback study — UI + dedicated endpoints (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK UI follow-up, ADR-0145, 2026-12-03)

- **UI submits whitelisted SYNTHETIC fixtures only — no market-data path.** The HTF panel on
  `/analytics/strategy-lab` can submit only the two in-code fixtures the endpoint whitelists
  (`htf_pullback_study_views._FIXTURES`); there is no field by which the UI supplies a real dataset, a
  calendar, or a date range. This is deliberate (the study is fixtures-only until an approved untouched
  dataset exists). The verdict is therefore always `insufficient_evidence` from the UI by design.
- **Dedicated endpoints, NOT the generic queue (decision now recorded).** `submit → run → reopen →
  reproduce` is served by `htf_pullback_study_views.py` over the ADR-0144 service API, parallel to the
  generic `StrategyLabJob` flow, which is untouched. `submit_study` runs **synchronously** and persists,
  so a submitted study is `completed` immediately — there is no job-status polling to reuse. The decision
  (reject the generic queue, which would be an Amber change to the shared evaluator) is ADR-0145.
- **`make check` frontend gate has 17 PRE-EXISTING vitest failures (not from this change).** `npm run
  lint` runs a `prelint` vitest pass; on clean `main` 17 tests already fail with
  `localStorage.setItem is not a function` (a jsdom-env issue in `dashboard/localization.test.tsx` ×13,
  `login/page.test.tsx` ×3, `support/page.test.tsx` ×1). Confirmed pre-existing by stashing this branch's
  edits and re-running. `eslint` (0 errors on the new files) and `next build` (succeeds) are clean. The
  vitest failures are unrelated to the HTF panel and are a separate cleanup.

## 🟢 Strategy Lab HTF pullback study — fixtures-only; verdict is `insufficient_evidence` by design (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, 2026-12-03)

- **No eligible dataset for a verdict.** The study (`backtests/htf_pullback_study.py`, ADR-0144) runs on
  deterministic in-code fixtures only. The approved 240-minute XAUUSD release is NOT present in the repository
  (data lives outside Git; `GUVFX_DATA_ROOT` is unset and the real path fails closed), so it is used only as a
  pipeline check when present. The study therefore returns `insufficient_evidence` (the shipped fixture has 1
  opportunity vs the 30 opportunities / 20 trades / 10 sessions gates). This is the intended honest outcome, not
  a bug; the study's `coverage_report` estimates the untouched out-of-sample coverage needed for a credible test.
- **Additive record, not the generic queue (design choice).** `submit → replay → reopen → reproduce` is realised
  on a dedicated immutable `HtfPullbackStudy` record (realised-fill precedent), NOT through the generic
  `StrategyLabJob` queue — wiring it through the queue would modify the shared, verdict-owning evaluator (Amber)
  and lose the per-opportunity evidence. PM decision pending (see NEXT.md).
- **Pre-existing migration drift (NOT introduced here).** `python manage.py makemigrations backtests --check`
  reports two un-captured `AlterField` ops on `ResearchObservation` (`id` BigAutoField; `quality_buckets`
  help_text) on clean `main`. They were deliberately excluded from migration `0013_htf_pullback_study` (which
  creates only the new model) and flagged as a separate task. Migration 0013 is additive-only.

## 🟡 TIM validation-receipt issuance ENTRY POINT — dark, pending key provisioning (GFX-TIM-GO2E-RECEIPT-ISSUE, 2026-12-02)

- **Operational path is dark by construction.** `tim_receipt_issuance.main` resolves its signer from a
  `signer_provider`; the committed default is `custody_signer_unavailable`, which fails closed
  (`validator_signer_custody_unavailable`) even for a valid candidate. No validator key is wired. A production
  deployment must inject a provider that loads the validator key from out-of-band custody — a Sponsor-gated step
  (with the producer-side public-key pin), none performed here.
- **CLI default is now the FULL pre-signing validation (part 9).** The operator CLI validates the candidate
  **release directory** via `pre_signing_candidate_verdict` -> `tim_session_consumer.validate_unsigned_candidate_v0_4`
  (file + evidence digests, approved calendar, coverage, quality), not just the manifest schema. Altering or
  removing a referenced Parquet/evidence file refuses the candidate. The signature-inclusive step
  (`consumer_validate_v0_4`, after assembly) stays separate. `default_candidate_verdict` (schema + release id)
  remains only as the library `issue_receipt_for_candidate` default for manifest-only callers — the CLI does not
  use it. The full path needs duckdb + a built candidate, so its proofs run in the research CI lane.
- **Caller cannot assert acceptance (by design).** There is no CLI flag/field/sidecar for a caller to claim
  acceptance; the verdict is re-derived from the candidate. An injected `accepted` field breaks an otherwise-valid
  candidate under the closed-world manifest contract.

## 🟡 TIM authenticated validation receipt — cross-repo adoption pending (GFX-TIM-GO2E-RECEIPT-AUTH, 2026-12-02)

- **Format agreement is one-sided until the producer adopts it.** `tim_receipt_cross_repo_lock.json` pins the
  asymmetric receipt material and names both repos, and the GuvFX side asserts the pinned `shared_material_sha256`.
  The producer repo (`nunoamaral-hue/guvfx-windows-history-agent` PR #28) currently verifies a **symmetric HMAC**
  receipt; it must add the mirrored lock assertion and switch its gate to Ed25519-public-key verification. Until
  then "both repos agree" holds at the **format-spec** level (the lock), not yet at the producer's running verifier.
- **Dark by construction.** No validator key is pinned (`authenticated_receipt_path_dark: true`); a producer verify
  fails closed with `unknown_validator_key`. Operational issuance needs a Sponsor-gated validator key-pair +
  custody + a producer-side public-key pin — none performed here.
- **In-repo issuance cannot sign on its own (by design).** `issue_validation_receipt` requires an injected `sign`
  callable; there is no key or signing primitive in the repository (ADR-0070 boundary). Tests inject a disposable
  key. Wiring the real validator signer from custody into the request-preparation step is a later, gated packet.

## 🟢 TIM IS6FX #50 sealed capture — sharp edges (GFX-TIM-IS6-50-SEAL, 2026-11-30)

- **Retrievability is UNVERIFIED.** Host M1 retention is unmeasured; `copy_rates_from_pos` only returns synced
  history. The capture's own coverage verdict (calendar-reconciled) is what reveals whether 30 Nov bars are
  retrievable — do NOT represent the opening bars as recoverable until that verdict passes.
- **Rates identity echo is OPT-IN and NOT rolled out.** Per-page binding only takes effect once the bridge change
  is deployed AND the caller passes `bind_identity=1`. Until then, bind via the before/after `/mt5/snapshots/account`
  bracket and a single transport; a wrong-bridge rates call without the echo is undetectable per-page.
- **Adapter transport contract is documented, fixture-only.** The real reader must map an ok:false "no rates" at a
  deep position to end-of-history (empty), and a timeout/5xx to a TransportError (a failed page; zero tolerated).
  This mapping is exercised only by the synthetic transport here.
- **Coverage needs an APPROVED pinned calendar.** `capture()` fails closed if `calendar_id` is not an approved pin
  (`tim_calendar_pin_store`); the operator must supply the registered #50 EURUSD session calendar at run time.
- **`tim_is6_50_acquisition` is unmerged (#708).** This path deliberately does NOT import it; shared window/binding
  constants are duplicated and should be unified if/when #708 lands.
- **Sealed files are now owner-only `0600` (dirs/root `0700`) from the first write** (follow-up to #719). This is
  defence-in-depth BELOW the logical access policy. **Cross-OS-identity denial under real service users
  (capture/evaluator/researcher/release_builder) is UNVERIFIED locally** (no distinct OS users / not root) — it is
  confirmed at #50-host provisioning, where the sealed root is owned by the capture service identity with ACLs.

## 🟢 Research Library — sharp edges (GFX-TIM-RESEARCH-LIBRARY / ADR-0133, 2026-11-29)

- **Independent of #709 by design.** The Library emits a Strategy Lab spec-submission PAYLOAD (origin=library +
  citation); it does not import the Strategy Lab models (which live on the unreviewed #709 branch). Citation survival
  is verified at the payload level. When #709 merges, wire the payload to `/api/backtests/lab/specs/` and unify the
  duplicated `research_library/sealed_window.py` constant with the Lab's barrier.
- **Fixtures only; live discovery is inert.** `FixtureSearchAdapter` is deterministic and offline; `LiveSearchAdapter`
  raises `AdapterNotConfigured`. External search credentials and scheduled discovery are out of scope.
- **Fail-closed full-text storage.** `ResearchSource.save()` discards `full_text` unless
  `permitted_use == store_full_text`; citation-only material is never stored even if full text is supplied.
- **Macro event-study claims are blocked.** Point-in-time macro releases and historical forecasts are not yet
  modelled, so a claim like "gold vs US inflation surprises" is correctly BLOCKED with its gaps named — not runnable.
  Building that point-in-time store is later work.

## 🟢 Strategy Lab foundation — sharp edges (GFX-TIM-STRATEGY-LAB-FOUNDATION / ADR-0132, 2026-11-29)

- **A submitted Lab run sits QUEUED until a worker drains it.** `run_strategy_lab_worker` is intentionally **not**
  wired into any live scheduler by this PR (no live scheduling is in scope). Run it manually
  (`python manage.py run_strategy_lab_worker --once`) or rely on the acceptance tests, which drive the full path. The
  UI states the QUEUED state honestly rather than fabricating a result.
- **Datasets are deterministic fixtures only.** `dataset_ref` must start with `synthetic:` / `fixture:`; a real/approved
  dataset raises `DatasetUnavailableError` (the live/approved dataset path is separately gated). The sealed EURUSD
  forward window (30 Nov → 00:00 GMT 19 Dec 2026) is refused by construction at spec creation and inside the evaluator.
- **Pre-existing `backtests` migration drift (NOT introduced here).** `makemigrations --check` locally reports an
  `AlterField` on `researchobservation` (`id` → BigAutoField, `quality_buckets` help_text). This predates this work;
  migration `0011_strategy_lab` deliberately contains **only** the Strategy Lab models, and CI's backend job runs
  `manage.py test` (no `makemigrations --check`), so it is unaffected. Reconcile separately.
- **Local-only frontend test-env flake.** `npm run lint` runs `vitest` via its `prelint` hook; on some local machines
  the jsdom `window.localStorage` mock reports `clear is not a function` in `dashboard/localization.test.tsx` and
  `support/page.test.tsx` (files untouched by this PR), failing at `beforeEach` before any render. CI's clean
  `npm ci` environment passes these. Validate this PR's frontend locally with `npx eslint <files>` + `npm run build`.
## 🟢 TIM IS6 #50 forward evaluator — sharp edges (GFX-TIM-IS6-50-FWD-MEANREV, 2026-11-28)

- **Corrected vs stale slice give the SAME mean-reversion verdict.** The normalization correction that
  produced `99d9912f` from `2644eb08` only relabels 7200 timestamps by −1h; the timestamp-ordered close
  sequence is identical, so the R2-style candidate metrics and verdict are byte-identical on both slices
  (edge +0.3366pp → H0). The ONLY correction-induced difference is in the `model_linear` comparator (3 of
  22280 predictions; ~0.013pp), from a per-step ridge refit over a relabelled boundary day. This is expected,
  not a bug — but do not read "identical result" as "the correction was a no-op": it is a no-op *for this
  metric's candidate*, not in general. Always pin the training slice to `99d9912f` (the guard rejects
  `2644eb08`).
- **The R2 harness was never committed.** `evaluate_r2_style` is a faithful re-implementation of the frozen
  protocol (walk-forward train_days=5 / test_days=1, embargo 5, final_holdout_days=3 held out non-decisional),
  not a byte replay of the original R2 run. Differences from a recorded figure are reported, never forced.
- **Real-slice reproduction needs external data + duckdb.** `tools/tim_forward_evaluator_repro.py` and the
  `TestCorrectedSliceReproduction` test need the parquet (bulk data, outside Git) via
  `TIM_IS6_CORRECTED_PARQUET` and the research venv's duckdb; the test skips in CI. The stdlib fixture suite
  needs neither.
- **It never trades.** The evaluator emits a verdict + metrics only; "promote" means MORE research, never
  paper/live. Do not wire it into any execution/shadow path.

## 🟢 TIM release CLI — sharp edges for operators (GFX-TIM-GO2D-RELEASE-CLI-WORKFLOW / ADR-0127, 2026-11-26)

- **DARK; it never signs.** `tools/tim_release_cli.py` adds no signing primitive (producer signs; TIM verifies —
  ADR-0070). The signature is produced out of band on the producer host; `assemble`/`validate` default to the
  **committed pinned** trust store and fail closed (`unknown_signing_key`) for any non-pinned key — intended, not a
  bug. CI passes an explicit `--trust-store` isolated store for the disposable key.
- **`build` needs DuckDB; `assemble`/`publish`/`validate` do not.** The heavy synthetic generator (DuckDB) is
  imported lazily inside `build` only, so the consumer `validate` command is genuinely standalone (duckdb-free) —
  run it on the Mac mini without the research extras.
- **`build --root` must be OUTSIDE the repository** (`root_within_repo` otherwise): releases live under a configured
  data root, never in Git.
- **Producer-host import resolution + task argument order are proven cross-repo** (producer CI run `45836824153`,
  not in this repo's lane). This change proves the `request.fields.json` contract + argument order from the
  controller side; the GuvFX↔producer signing-material lock is `tests/test_tim_signing_cross_repo_lock.py`.
- **Live run is separately Sponsor-gated.** Operational signing, live task/rights changes, NAS publication and the
  Mac mini acceptance are the GO #2d live execution packet — see `docs/TIM_FIRST_RELEASE_CLI.md`.

## 🟡 Lifetime net P&L + portfolio metrics — unknown currency summed as USD — repository-only, NOT merged/deployed (GFX-DASHBOARD-LIFETIME-PNL-CURRENCY-INTEGRITY-163 / ADR-0122, 2026-11-19)

- **What it fixes.** The governed LIFETIME follow-up to GFX-161 (the remaining blank→USD root pattern). In
  `analytics/portfolio.py`, `build_summary` fed `account_net_pnl` the balance-label currency
  `cur = normalise_currency(snap or account_currency)` (blank→USD) and fed `portfolio_metrics` an `observed_nonusd_ids`
  set derived from that same `cur` (which flags only accounts POSITIVELY known non-USD). An account whose currency could
  not be established (failed live read + no fresh tenant-local snapshot + blank `account_currency`, the prod norm)
  collapsed to USD: `account_net_pnl` returned its native realized as a USD per-account `net_pnl`, and `portfolio_metrics`
  summed its closed trades into net_pnl_total / profit_factor / expectancy / win-loss with `basis="USD"`, `state="OK"`
  (false completeness). Fix: `account_net_pnl` returns None when the caller-resolved `account_ccy == UNKNOWN_CURRENCY`;
  `build_summary` passes the unknown-preserving `rc = realized_ccy[id]` (== `cur` for an established currency →
  byte-identical) and `unknown_ids`; `portfolio_metrics`/`_partition_usd` exclude `unknown_ids` like a non-USD account →
  PARTIAL (USD subset measured) / UNAVAILABLE (net_pnl_total/total_trades null), never a native sum as USD, never a false
  `$0.00`, never cross-tenant. Established-USD + governed FX (ADR-0066) + `rate_unavailable`/`mixed_trade_currency`
  distinctions + the GFX-161 daily path + balance/equity are byte-identical. Frontend: NO runtime change. Migration-free,
  DARK.
- **Scope boundary (follow-up, NOT fixed here).** The per-account trade-history and `/api/analytics/daily-pnl/` series
  are single-account NATIVE figures (not USD-aggregated across accounts) and are structurally immune to the sum-as-USD
  aggregate defect — proven with tests, not rewritten. The broker-server-calendar-day window shared with the daily
  aggregate remains a separate platform-wide follow-up. With this packet, both the DAILY (GFX-161) and LIFETIME (GFX-163)
  USD-aggregate paths now resolve denomination only from an authoritative tenant-local source.
- **Pre-existing follow-up surfaced by the GFX-163 review (NOT a GFX-163 regression).** The ADR-0066 single-currency
  CONVERSION path — a KNOWN non-USD account's `account_net_pnl` non-USD branch and `portfolio_metrics`' single-currency
  branch — lacks the mixed-trade-currency guard that the USD lifetime path (`_trade_currencies_all_usd`) and the daily
  path (`mixed_trade_currency`) already apply. A KNOWN-currency (e.g. GBP) account whose closed-trade legs declare
  DIFFERENT currencies would fold a cross-currency native sum and convert it under one rate (`basis="USD"`, `state="OK"`).
  This is **pre-existing** (not introduced or worsened by GFX-163) and **latent in production** — MT5 ingest populates all
  three per-leg currency fields from the single account deposit currency, so divergent legs do not arise from the live
  path today, but the data model permits them. Fix (future packet): apply the `nonblank trade currencies ⊆ {account_ccy}`
  guard before the non-USD conversion in both functions; withhold (`None` / exclude as `mixed_trade_currency`) when legs
  span denominations.
- **Status.** Repository-only PR on `fix/lifetime-pnl-unknown-currency` off current main `c649c550`; NOT merged, NOT
  deployed. No flag, no schema/DB change, no snapshot fabrication, no broker/host contact.

## 🟡 Daily Realized P&L — unknown currency summed as USD — repository-only, NOT merged/deployed (GFX-DASHBOARD-DAILY-REALIZED-CURRENCY-INTEGRITY-161 / ADR-0120, 2026-11-19)

- **What it fixes.** `analytics/portfolio.py`'s Daily Realized P&L USD aggregate defaulted a blank/unestablished
  account currency to USD (`normalise_currency(None)==USD`). When a live balance read failed AND no fresh tenant-local
  snapshot existed AND `account_currency` was blank (the production norm), a non-USD account's same-day native realized
  was summed into the USD total with `basis="USD"` — false completeness (the open-position path already guarded this
  via `resolve_position_currency`; the realized path did not). Fix: resolve the realized denomination only from an
  authoritative tenant-local source (→ `UNKNOWN_CURRENCY`), exclude as `unknown_currency` → PARTIAL/UNAVAILABLE, native
  surfaced labelled UNKNOWN, never summed as USD, never a false `$0.00`, never cross-tenant. Migration-free, DARK.
- **Scope boundary (follow-up, NOT fixed here).** The LIFETIME `account_net_pnl` and `portfolio_metrics` paths share
  the same blank→USD root pattern via `observed_ccy`/`observed_usd` and are intentionally left for a follow-up packet
  (keep-narrow). The single-account dashboard Daily PnL card uses the `DailyPnlView` NATIVE figure (no USD conversion),
  structurally immune to the sum-as-USD aggregate defect; the summary endpoint's single-account scope inherits the fix.
- **Status.** Repository-only PR on `fix/daily-realized-unknown-currency` off current main `9b14d957`; NOT merged, NOT
  deployed. No flag, no schema/DB change, no snapshot fabrication, no broker/host contact.

## 🟡 Mailbox OAuth-health: member disconnect vs reconsent — repository-only, NOT merged/deployed (GFX-DEADLINE-PRIORITY-REENTRY-158 / ADR-0118, 2026-11-18)

- **What it fixes.** The ADR-0113 operator classifier mapped `ConnectedMailbox.status=REVOKED` to `RECONSENT_REQUIRED`
  (CRITICAL alert + `MISCONFIGURED` subsystem fault). But `REVOKED` is written by exactly one caller — the member's own
  `MailboxRevokeView` (a deliberate disconnect) — so a routine member action fired a false CRITICAL "owner must
  re-authorize" operator alert. The fix adds an eighth status `OWNER_DISCONNECTED` (benign; no alert; non-fault);
  `ERROR` + the REAUTH codes stay `RECONSENT_REQUIRED` (the genuine 7-day-expiry case). Owner-facing banner unchanged.
- **DARK / latent.** The operator probe (`BROKER_INTELLIGENCE_INGEST_ENABLED`) and endpoint
  (`BROKER_MAILBOX_OPERATOR_HEALTH_ENABLED`) are OFF in production, so the false alert was never actually delivered;
  this corrects the deployed code before the operator-health path is armed. Migration-free; no prod/flag/mailbox change.
- **Local test-env quirks (PRE-EXISTING, not this change).** (1) 140 gitignored `* [0-9].{py,json,md}` copy-leaf
  duplicates in the working tree create duplicate migration leaves + duplicate ADR numbers that break local test-DB
  creation and `core.tests_adr_governance`; they are absent from Git/CI. Quarantine them (e.g. move the `* [0-9].*`
  files aside) for a representative local run, then restore. (2) `npm run lint` has a `prelint: vitest run` hook; 17
  vitest tests in 3 untouched files (`support`, `login`, `dashboard/localization`) fail locally on
  `localStorage.setItem/clear is not a function` (node `--localstorage-file` jsdom quirk) — PRE-EXISTING on clean main,
  CI authoritative. ESLint on the changed file and `next build` are clean.

## 🟡 Dashboard daily-realized currency contamination on simultaneous stale-snapshot + live-read failure — diagnosed, NOT fixed (GFX-158 backlog, 2026-11-18)

- **Symptom.** In `analytics/portfolio.py` `build_summary`/`daily_realized_pnl_detail`, when an account's live balance
  read fails AND its latest durable snapshot is stale, `observed_ccy` falls back blank→USD (`normalise_currency`), so a
  non-USD (e.g. GBP) account's same-day realized P&L can be summed as USD via `NullFxRateSource` — a false figure for a
  real GBP account (#4) during an outage. The balance/equity path already fails closed with `UNKNOWN_CURRENCY`
  (`_equity_snapshot_fallback`), and `observed_currency_map` (open-position labelling) reads the snapshot currency with
  no freshness filter — the daily-realized path should do likewise / fail closed rather than default to USD.
- **Status.** Diagnosed by the pkt-158 dashboard defect-hunt; a priority-2 repository-only fix, filed as the next
  dashboard item. Not addressed in the pkt-158 PR (one bounded correction per packet).

## 🟡 Copier production arming pipeline — repository-only, NOT merged/deployed (GFX-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153 / ADR-0117, 2026-11-17)

- **DARK + repository-only.** Nothing is deployed or contacted. The signed host-executor factory stays `None`
  until `HOSTED_HOST_EXECUTOR_ENABLED` + keyring/base_url are set AND the host daemon + the new
  `Set-GuvfxCopierEmitter.ps1` primitive are deployed + certified (a separate Sponsor-gated host step). So a backend
  `arm_copier_live_lifecycle --commit` still fails closed at the real emitter/admission step and rolls the whole
  stack back to DARK — the arm is **certification-ready, not live**. All flags default OFF.
- **Operator sequence requirements for a future live arm** (enforced by the gates; recorded here so they are not
  missed):
  - The ADR-0101 verifier window MUST be opened **uncapped** — `copier_verifier_window --open --max-uses 0` (TTL ≤
    900 s). The arm refuses a use-capped window (`window_use_capped`): a capped window auto-closes + shreds its key
    after the first ingested event and would 503 the follower MODIFY/CLOSE, **stranding a live position** (found by
    adversarial review).
  - The host key and the backend verifier-window key MUST be the **same bytes** (key-id `copier-ingest`, fixed in
    code both sides), each entered once by a human via non-echoing stdin. The key never appears in argv/env/logs/
    Git/Notion/chat.
  - A **dispatch path must be live** before any MODIFY/CLOSE is produced: the ADR-0094 immediate inline path
    (`COPIER_IMMEDIATE_DISPATCH_ENABLED`, the ≤1 s primary) and/or the governed `run_copier_execution_driver`
    (fallback). The arm surfaces this (`dispatch_path`), and copier LIVE MODIFY/CLOSE are owned ONLY by
    `run_copier_mutation_dispatch` (excluded from the generic `next_job` claim) — so if the governed dispatcher is
    off while armed, a containment MODIFY/CLOSE waits PENDING (surfaced in the driver dead-letter) rather than being
    dispatched without the governed authority re-check. This is fail-safe against unauthorized dispatch; the runbook
    must assert a dispatch path is live.
- **Post-expiry containment is poll/reconciliation-gated, by design (review MEDIUM).** The verifier window covers up
  to the authorization expiry; a `close_only_after_expiry` containment CLOSE after that instant is not served by the
  fast emitter path (the window and the host `MT5_LIVE_EXPIRY` both lapse at authz expiry). It is handled by the
  slow observer/reconciliation path (which reads the master directly and needs no window) and by teardown's
  flatness-first halt (`cleanup_required`, mutating nothing) — never silently stranded.
- **2 pre-existing macOS-environmental test failures (NOT this diff).**
  `hosted_workspace.tests_observer_attach.BareTerminalClassifierControlTests.{test_cim_positive_and_negative_controls,
  test_all_enumerators_unavailable_returns_none_fail_closed}` fail on macOS because the test mocks the Windows CIM
  enumerator path but `_bare_terminal_pids` reaches macOS `psutil` first. `observer_attach.py` is untouched by this
  packet (empty diff) and the tests fail in isolation; the Linux CI runner is authoritative.

## ✅ RESOLVED — Copier runtime OPEN gate now enforces no-OPEN-without-executable-CLOSE (ADR-0115 / pkt-149; 2026-11-16)

- pkt-148 (ADR-0114) closed the stranding at the ARMING layer. The residual RUNTIME flag-timing gap —
  `admit_open_live` admitting a LIVE OPEN while `COPIER_LIVE_FULL_CLOSE_ENABLED` (+ mutation dispatch/transport)
  was off — is now closed by **pkt-149 / ADR-0115** (repository-only, DARK, unmerged in PR #676):
  - `open_close_lifecycle_armable` gates `admit_open_live` (and `create_live_open_job` under the lock): no OPEN
    unless `modify_authority` + `full_close_authority`, partial-close excluded, `close_only_after_expiry`, AND the
    MODIFY/FULL_CLOSE/dispatch/transport/close-after-expiry arms are all on. Both arm paths fail closed.
  - Revocation-surviving FULL_CLOSE containment (opt-in `COPIER_LIVE_CONTAIN_AFTER_REVOCATION_ENABLED`, default
    OFF, auto-bounded) so a revocation can never trap an open position.
  - Teardown proves no unflattened copier position remains before declaring DARK, else halts `cleanup_required`.
- **Amber note (carried):** ADR-0115 adds a FOURTH branch to `allow_live_for_account`
  (`copier_live_revocation_containment_authorized`) — a default-OFF, FULL-CLOSE-only, auto-closing-once-flat
  extension of the execution LIVE wall. With the arm OFF (production default) the boundary is byte-identical to
  pre-ADR-0115. A Sponsor arming revocation-containment deliberately keeps `MT5_ALLOW_LIVE` on (close-only) for a
  revoked pair until its position is flat.

## 🟡 Copier independent emitter one-shot attestation — repository-only, NOT merged/deployed (GFX-COPIER-INDEPENDENT-EMITTER-IMPLEMENT-093 / ADR-0104, 2026-11-13)

- **DARK + repository-only.** Nothing is deployed or contacted. The one-shot task is NEVER installed/enabled/
  triggered by this packet; no ADR-0101 verifier window is opened; no host-local ingest secret is provisioned; the
  flag `copier_emitter_oneshot_enabled` stays OFF; follower #48 is never contacted; no broker order is placed. The
  real `COPIER_INGEST_HMAC_KEY` is never requested, generated, received, inferred or displayed.
- **SECRET_UNAVAILABLE is the default.** `run_oneshot_attest.py` reads the ingest secret ONLY from a host-local
  ephemeral key file. This packet does NOT invent/provision that file, so until a separate Sponsor/human-gated step
  places it (ACL'd to `guvfx_u_46`, shredded after one use), the one-shot fails closed with `SECRET_UNAVAILABLE`
  and nothing is attested or posted.
- **Result file is a STATUS RELAY, not an authority.** The host primitive's sanitised verdict (ok/http_status/
  verified/reason) reflects the backend's actual response, but the AUTHORITATIVE attestation verification is the
  backend HMAC check (ADR-0101/ADR-0077). A tenant with write access to its own `accounts\46\_oneshot` dir could
  forge its displayed status, but gains NO trading authority and triggers NO real backend verification (no POST).
- **Account-46 pin is policy, not wire.** The signed op + host dispatcher stay account-generic and Customer-Zero-
  refused (like every sibling op); `== 46` is enforced at the backend command, the executor method, and the `.ps1`.
- **Windows ParseFile/Pester is CI-gated.** `Trigger-GuvfxCopierEmitterOneShot.ps1` could not be ParseFile-validated
  locally (no pwsh/Windows PowerShell on the macOS dev host); ASCII-only + the security-load-bearing shape are
  pinned by static tests, and the authoritative ParseFile gate runs in CI and on the host daemon at startup.
- **2 pre-existing environmental test failures (unrelated).** `hosted_workspace/tests_observer_attach.py`'s
  Windows-CIM bare-terminal classifier tests fail on macOS (no Windows CIM); they fail IDENTICALLY on the
  unmodified base `d800b78d` and are untouched by this packet.

## 🟡 Dashboard auto-monitoring enrolment — repository-only, NOT merged/deployed (GFX-DASHBOARD-AUTO-MONITORING-ENROLMENT-087 / ADR-0103, 2026-11-13)

- **The underlying operational gap is DIAGNOSED + SURFACED, not repaired here.** A connected account only becomes a
  dashboard data source once its per-tenant `HostedExecutionEndpoint` reaches `state=READY` (the hosted-provisioning
  chain that marks it READY is cron+flag-gated and needs host contact — out of scope for this repo-only packet). This
  change makes the dashboard tell the TRUTH about each account's stage and ships the reconciler that will enrol routes,
  but it does not itself bring an endpoint to READY or contact a host.
- **Two-level DARK apply.** The reconciler's route-mutation (`reconcile_monitoring_enrolment --apply`) is inert until
  BOTH `MONITORING_GATEWAY_ENABLED` and `MONITORING_ENROLMENT_RECONCILE_ENABLED` are on; even then it only
  reserves/registers `MonitoringRoute` rows + writes alerts. Marking routes READY + live identity verification remain
  the ADR-0075 gateway's job and a separate Sponsor-gated deploy. The read-only dashboard PROJECTION is always on.
- **LIVE positions demo gate unchanged.** A LIVE account's `/mt5/positions` stays demo-gated (`account_not_demo`,
  ADR-0072) — NOT lifted here. Such an account reads `READY` (equity/deals flow) with a positions-unsupported note.
- **Local-only test-env quirk:** 3 frontend dashboard page test files fail locally with
  `window.localStorage.clear is not a function` — PRE-EXISTING on the clean base commit (verified by stash),
  unrelated to this change; CI's frontend environment is unaffected.

## 🟡 Copy Trading one-action ARM/DISARM — repository-only, NOT merged/deployed (GFX-COPIER-ONE-ACTION-ARM-DISARM-PR-076 / ADR-0097, 2026-11-12)

- **What it adds.** A `CopierLiveArm` (migration `0014`) + `copier_live_arm` command make a single audited,
  authorization-bound, auto-expiring arm the ADDITIONAL route-exact AND the LIVE admission requires. Until merged
  + deployed + migrated, production is unchanged and the arm has no effect.
- **Operator contract after deployment.** The base `COPIER_*` gates become deployment config; nothing dispatches
  without an engaged arm. ARM requires an ACTIVE unexpired authorization + staff approver + a clean preflight;
  DISARM (`--disengage`) returns the backend to OFF but does NOT restore Windows host admission (run the signed
  `restore_copier_bridge_execution_off` separately). The emergency `copier_live_disarm` engages the kill switch
  AND disengages all arms.
- **Existing LIVE tests** now assert the env+arm contract via a shared `attach_engaged_arm` fixture; a LIVE OPEN /
  MODIFY / FULL_CLOSE without an engaged, route-exact arm fails closed with `no_live_arm`.
- **Still pending (separate Sponsor gates):** merge → DARK deploy + migration 0014 → base-flag config → host
  emitter enablement + secret → `copier_live_arm` + signed host admission → Sponsor-present live demo.

## 🟡 Copy Trading real-time SOURCE not yet wired to #46; ADR-0096 binding merged-pending (GFX-COPIER-REALTIME-SOURCE-AND-RECONCILE-073 / ADR-0096, 2026-11-12)

- **The real-time chain still has no master-side source on production #46.** `ingested_revisions_total = 0`: every
  #46 master event is POLL-sourced because the ADR-0077 emitter bundle (`deploy/copier-emitter/`) is NOT installed or
  armed on the host. This is **host-side operational only** (no repo change): install the DISABLED
  `GuvFX_CopierEmitter_46` task, provision `COPIER_INGEST_HMAC_KEY` by env-var name, point it at #46's read-only
  bridge + `api.guvfx.com/api/copy-trading/event-ingest/`, arm `COPIER_IMMEDIATE_DISPATCH_ENABLED` + the per-worker
  stack, enable the task. Ordered, Sponsor-gated steps: `docs/COPIER_REALTIME_SOURCE_ACTIVATION.md`.
- **ADR-0096 post-fill binding is repository-only, NOT merged/deployed.** `bind_open_result` binds the follower
  ticket from the OPEN fill result event-driven. Until merged + deployed, production is unchanged.
- **Order-vs-position ticket on a netting follower (adversarial MEDIUM-1; fails SAFE).** The bind reads the OPEN
  result's ticket (the opening ORDER ticket for the signal bridge). For a **position-clean** follower (the governed
  route precondition) it equals the position ticket MODIFY/CLOSE resolve by. A **netting** follower already holding a
  same-symbol position would diverge → the bound ticket resolves to NOTHING at `positions_get` → MODIFY/CLOSE fail
  CLOSED (never the wrong position) and the ADR-0057 operator-manual-close fallback applies. `_result_ticket` prefers
  an explicit `position`/`position_ticket` field when a bridge surfaces one; surfacing it in every bridge OPEN result
  is a bridge-side follow-up. The #46→#48 route's position-clean precondition forecloses the divergence.
- **Follower-read now optional for the common path.** `COPIER_FOLLOWER_READONLY_POSITIONS_ENABLED` is no longer
  required for MODIFY/CLOSE when the OPEN result carries the ticket; it remains the fallback for an UNKNOWN OPEN and
  for read-only follower monitoring.

## 🟡 Copy Trading one-shot attestation — operator wrapper prepared, NOT executed (GFX-COPIER-ATTESTATION-OPERATOR-WRAPPER-021 / ADR-0077, 2026-11-06)

- **Why it exists.** Packet-020 (the one-shot attestation) halted at preflight: the emitter's `COPIER_INGEST_HMAC_KEY`
  and `GUVFX_AGENT_TOKEN` are not provisioned on the host, and an agent must not provision/handle production secrets.
  This wrapper lets a HUMAN operator enter the secrets locally over RDP so the attestation can run without any agent
  touching a secret.
- **Still PENDING.** The wrapper is repository tooling only — not executed, not run against production. Running it is a
  separate Sponsor-gated step (the attestation packet) using `docs/COPIER_ONE_SHOT_ATTESTATION_RUNBOOK.md`. The
  operator must have the emitter credentials to enter (the `COPIER_INGEST_HMAC_KEY` value must match the backend's, or
  verification returns 401 bad_signature).
- **Byte-preservation (hardened, packet-022).** The wrapper now submits the emitter's ORIGINAL envelope bytes
  VERBATIM (a brace-scan extraction of the `envelope` object from stdout) and parses only a SEPARATE copy to validate;
  it does NOT deserialize/re-serialize the request body, so formatting, property order and large integers survive
  byte-for-byte and the HMAC signature always verifies. Still confirm `verified` (HTTP 200) on the Windows Pester mock
  and on the real run. The behavioural Pester test + mock emitter/verifier require a Windows + Pester runner (not CI);
  CI runs the Python static/mutation-killing assertions only.
- **Durable follow-up.** Production-grade continuous operation must use an approved secret store (Windows Credential
  Manager / DPAPI or a governed service identity), not interactive entry. `GUVFX_AGENT_TOKEN` remains scheduled for
  project-closure rotation and must never be displayed or copied.

## 🟡 Node-capacity primitive `set_node_capacity` — repository-only, NOT deployed, Taurex NOT recovered (GFX-NODE-CAPACITY-PRIMITIVE-001 / ADR-0082, 2026-11-06)

- **Prerequisite only — recovery still pending.** This PR adds the audited `set_node_capacity` primitive but does
  NOT run it, does NOT deploy, and does NOT recover Taurex account #59. After merge + deploy, re-run
  `GFX-TAUREX-CAPACITY-REPAIR-002` (node 2 `max_accounts` 16→17 via this command, allocator places workspace #43,
  verify `WAITING_FOR_LOGIN`, freeze host at 18/18).
- **`certified_safe` is enforced only for capacity CHANGES here; the runtime allocator still enforces
  `max_total_occupants` (ADR-0069), unchanged.** So this command can refuse an unsafe ceiling raise, but it does
  not retrofit a certified-safe cap onto live allocation — a node could still be filled toward the absolute
  ceiling by the allocator. Tightening the runtime guard to `certified_safe` is a separate, out-of-scope decision.
- **No staleness window for `HostCapacity`.** Per the existing ADR-0069 contract there is no certification-expiry
  concept; this primitive requires a present `HostCapacity` row with a non-null `certified_safe` and reads it live,
  failing closed when either is missing. It does NOT invent a staleness rule.
- **Single physical host remains near its safe ceiling.** Host `100.79.101.19` is at occupancy 17 / certified-safe
  18; this primitive lets a raise consume the last safe slot but does not add capacity. Durable expansion still
  requires a separately certified non-CZ node/host (not in this packet).

## 🟡 Broker-Intelligence Stream C — public withdrawal intelligence repository-only, DARK, UNCERTIFIED (GFX-BROKER-INTELLIGENCE-STREAM-C-004 / ADR-0080, 2026-11-06)

- **The whole public surface is DARK and UNPOPULATED.** The endpoint 404s until
  `BROKER_PUBLIC_WITHDRAWAL_INTELLIGENCE_ENABLED` is armed AND the broker is `is_published`; even then, with
  `CERTIFIED_BROKERS` empty (production default) every broker reports `UNAVAILABLE`/`NOT_CERTIFIED`. Nothing is
  certified, published, or served until an operator certifies a broker through the governance path (RED) and publishes
  it (editorial). The seed command (`seed_public_broker_pages`) only creates `is_published=False` rows + the metric
  category; it certifies/publishes nothing and is NOT auto-run (no migration, no cron, no deploy).
- **Live compute-on-read (no recompute/caching).** The endpoint computes the aggregate per request (read-only, never
  persisted), so there is no stale state but also no caching; it is throttled (`public` scope, 60/min) and acceptable
  only while DARK/unpopulated. If ever armed at scale, a cached/recomputed path should be added (Amber).
- **Conservative floors can make figures UNAVAILABLE/SUPPRESSED.** With the seeded thresholds (≥3 contributors, ≥5
  observations, ≥5 completed; min_bucket 5) a small cohort yields reason-coded SUPPRESSED/PARTIAL/UNAVAILABLE rather
  than numbers — by design (truthful, never zero/fabricated). Outcome rates publish per-group percentages only when a
  group clears the k-anon floor; otherwise they fold into a `suppressed_pct`.
- **EXISTING WITHDRAWAL_PROCESSING timestamps not coarsened (flagged, not changed).** The pre-existing
  `_aggregate_json` still emits exact `last_update`/`window_end` on its PUBLISHED path. Stream C's NEW contract emits
  only date-granular timestamps; coarsening the old projection is a behaviour-affecting follow-up left undone to
  preserve its tests.
- **Frontend full vitest suite fails LOCALLY on Node 25.** `npm run lint`'s `prelint` (full vitest) fails on this
  machine's Node v25.2.1 with `window.localStorage.clear is not a function` on UNRELATED dashboard
  (`localization.test.tsx`) tests — a Node-25 jsdom/Web-Storage incompatibility, reproduced on unchanged files. CI
  runs an LTS Node where it passes (sibling Stream B passed CI). Stream C's own vitest + eslint + build are green
  locally. Workaround: run under Node LTS, or rely on CI for the full suite.

## 🟡 Copy Trading host-emitter parity validator — Windows runtime PENDING after PS 5.1 fix (GFX-COPIER-PARITY-VALIDATOR-FIX-013 / ADR-0077, 2026-11-06)

- **Context.** Packet 012 (the DARK reinstall for account 46) STOPPED safely at Phase 2 with NO install: the reviewed
  `deploy/copier-emitter/tests/Test-TaskXmlSchtasksParity.ps1` could not complete on the host's Windows PowerShell 5.1.
  Two defects, both now fixed in the repo (this PR): (1) `$ErrorActionPreference='Stop'` + `schtasks /delete …2>$null`
  of a non-existent temp task **throws** on PS 5.1 (its `$PSNativeCommandUseErrorActionPreference` guard is PS7.3+-only,
  inert on 5.1); (2) the principal was derived from the current-user domain/name, which over SSH was `WORKGROUP\
  administrator` → schtasks "No mapping between account names and security IDs".
- **Fix (repository-only, test tooling).** Native `schtasks` calls route through an `Invoke-Schtasks` helper scoping
  EAP to `Continue` (safe on 5.1 and 7.4+); missing-task cleanup is a no-op; an explicit `-Principal` is REQUIRED and
  SID-verified before any task is created (fail-closed `exit 2`, no current-user fallback). No vendored-bundle hash
  change (the validator is not in `MANIFEST.json`).
- **STILL PENDING (mandatory pre-install gate).** The corrected validator has **not** been executed on a real Windows
  PowerShell 5.1 runtime. There is no safe non-production Windows runner in this environment and the production host is
  out of scope for this packet, so ParseFile/runtime acceptance is **PENDING** — it must be run on a scratch Windows box
  or CI Windows runner, with an explicit resolvable local principal (e.g. `WIN-RD8VDS93DK7\guvfx_u_46`), **before** any
  re-attempt of the packet-012 disabled install. Static testing is NOT Windows runtime acceptance. The corrected task XML
  itself was already proven schtasks-valid in packet 012 via a RULE-11 manual control with the real principal.

## 🟡 Broker-Intelligence Stream B — adapters & lifecycle repository-only, DARK (GFX-BROKER-INTELLIGENCE-STREAM-B-002 / ADR-0079, 2026-11-06)

- **The three adapters are SYNTHETIC-calibrated and the sender domains are UNVERIFIED.** Pepperstone / Dominion
  Markets / Vantage parsers are validated only against committed synthetic fixtures, not a genuine broker sample;
  migration `0026` seeds their broker-config rows `is_active=False` (PROVISIONAL domains). They do NOT widen the live
  sender allowlist / authserv trust set / catalogue reconciliation until an operator verifies the real notification
  domain + auth posture against genuine email and flips `is_active=True` (recording provenance `OPERATOR_VERIFIED`).
  Parsers register only via the worker-only `register_default_parsers`, so nothing is active on import.
- **Correlation scan surface extended (pass 2b).** A rail-less neutral (effective category UNKNOWN) non-completion
  lifecycle follow-up now ADVANCES — never creates — the existing external withdrawal it references. Restricted to
  UNKNOWN so an internal-transfer/deposit is never scanned; runs before the completion pass. Externality is still
  asserted only by the opening event's positive rail evidence, so no advance can create or inflate a withdrawal.
- **External destination identifiers are deliberately not captured.** The adapters extract only an internal
  trading-account number into `source/destination_account`; an external card PAN / bank / wallet number is never
  stored (it would be an unredactable PII leak into the write-once `BrokerEvent`). An external-rail withdrawal
  therefore records no destination account — by design.
- **Member-facing buckets updated.** `metrics.py` / `withdrawal_speed.py` now bucket CONFIRMATION_REQUIRED/CONFIRMED
  as in-flight and EXPIRED/FAILED as terminal; a coverage test asserts every status maps to exactly one bucket. If a
  future status is added, update both tuples or that test fails.
- **Not merged / not deployed.** Repository-only PR, auto-merge OFF, STOP before merge. No real withdrawal, Gmail,
  broker/MT5/NAS/Wayond, production or dev-DB mutation.

## 🟡 Copy Trading host emitter task XML — RestartOnFailure/PT0M defect (FIXED in repo, PR open, NOT yet re-installed) (GFX-COPIER-HOST-EMITTER-TASKXML-FIX-009 / ADR-0077, 2026-11-05)

- **Symptom (packet-008 Option C, on the real Windows host):** `schtasks /create` rejected the emitter task XML
  with `(11,40):Interval:PT0M — The task XML contains a value which is incorrectly formatted or out of range`.
  Cause: `<RestartOnFailure><Interval>PT0M</Interval><Count>0</Count></RestartOnFailure>` — a zero `Interval` is
  out of range. The installer fail-closed (no task registered) and the host was fully restored.
- **Fix (this packet, repository-only):** omit the `RestartOnFailure` element entirely (Task Scheduler default is
  no-restart) in `deploy/copier-emitter/Install-GuvfxCopierEmitter.ps1` and `emitter_task_template.xml`; updated
  the two `MANIFEST.json` hashes; added regression + a Windows `schtasks` host-parity validator under
  `deploy/copier-emitter/tests/`.
- **RULE-9 lineage:** source review + PowerShell `ParseFile` both passed because `ParseFile` does NOT validate the
  embedded Task Scheduler XML — only the real `schtasks` validator rejects it. The host-parity validator closes
  that gap and MUST be run on a scratch Windows box / CI Windows runner before the next install attempt.
- **Still open / NOT done:** the corrected bundle has NOT been re-vendored or re-installed; the PR is open with
  auto-merge OFF, STOP before merge. Re-running the DARK Option-C disabled install is a separate packet-008
  follow-up (Sponsor-gated). Deployed backend unchanged at `fb4ee402`.

## 🟡 Copy Trading host emitter — repository-only, DARK, NOT installed (GFX-COPIER-HOST-EMITTER-BUILD-006 / ADR-0077, 2026-11-05)

- **Nothing is installed or armed.** The emitter is a repository artefact (`deploy/copier-emitter/` + the
  Django-free `trade_copier/emitter/` modules). No Windows host was touched; no auth material provisioned; the
  scheduled-task template is DISABLED/no-trigger/no-auto-restart; all gates (`attestation_allowed`,
  `observation_allowed`, `delivery_allowed`, backend `COPIER_ATTESTATION_VERIFY_ENABLED`) default OFF. Adds NO
  model/migration. Install, credential provisioning, attestation on a live host, and any enablement are SEPARATE
  Sponsor gates.
- **PowerShell ParseFile is host-side.** Repo tests mirror it with a structural balance + ASCII/no-BOM check;
  the authoritative `[...Parser]::ParseFile()` gate must run on the TARGET Windows PowerShell before first
  execution (RULE 9/11) — a host step at bundle-build/install time.
- **Read path is `snapshot_transport` `/mt5/positions`, not the #613 gateway.** The ADR-0075 gateway is
  DARK/undeployed and its client returns readiness counts, not position rows; it is composed only as an optional
  readiness gate. Migrating the snapshot read behind `monitoring_gateway_routing_enabled()` is a follow-up.
- **Per-change `broker_event_time` is not in the positions feed** — the emitter leaves it None and carries the
  position's broker `open_time` (from the `time` field) as the no-late-OPEN admissibility reference. A true
  per-change time would require the `/mt5/snapshots/deals` feed (optional, not wired here).
- **Bundle `source_sha` is a placeholder** (`STAMP_AT_PACKAGE_TIME`) stamped at the separate bundle-build step;
  `lib/` is vendored from `MANIFEST.json.lib_subset` at that step (not committed as a duplicated copy).

## 🟡 Copy Trading hybrid completion — DARK, chain complete (GFX-COPIER-HYBRID-COMPLETION-003 / ADR-0074, 2026-11-05)

- **RESOLVED — the fast EVENT path now drives the lifecycle.** The gated `event_projection` promotes accepted
  `CopierIngestedRevision` rows into the authoritative `MasterEvent` ledger via an OVERLAY on the shared
  `last_poll` baseline (one ledger, one sequence space, no competing event truth); a stale OPEN is ruled
  `ENTRY_FAILED_FINAL` by the unchanged state machine (true `broker_event_time` threaded) — no late entry. The
  marker's `_MODELED` now denotes SHADOW (execution OFF), not absent propagation.
- **RESOLVED — partial-close SHADOW dispatch is modeled, not deferred.** `model_partial_close` models the
  reduction against the durable opened follower volume (no live read, no job); the live follower read is needed
  only for the gated/armed execution-time lot (`admit_partial_close`, unchanged).
- **RESOLVED — `CopierIngestNonce` pruning exists** (`prune_copier_ingest_nonces`, dry-run default, expired-only,
  unscheduled). (Former adversarial L2.)
- **RESOLVED — alert DELIVERY is governed** (`alert_delivery`): a raised alert enqueues a durable
  `CopierAlertDelivery`; a default-OFF dispatcher sends via an inert dry-run transport with NO real destination;
  backlog/failed/dead counts are on the ops summary.
- **Nothing is wired to deploy/arm.** All FIVE new flags default OFF; the endpoint is 503 when off; the bridge
  emitter is default-OFF and NOT installed on Windows; all new commands are UNSCHEDULED. Migrations
  `trade_copier/0010`+`0011` (+ choices-only `reliability/0005`) are NOT applied in production. Deploy,
  flag-arming, emitter installation, and a real alert transport are SEPARATE Sponsor/operator gates.
- **Delayed projection collapses to the net state (by design).** If several changes to one ticket accumulate
  between projection passes, the fold records the NET change (e.g. the latest SL), not each intermediate — this
  is correct copy semantics (the follower only needs the current state). Per-change events require the fast-path
  projection to run promptly.
- **`MasterEvent.reason` is always blank** (the poll `diff` never observes a broker close reason), so
  "close by SL/TP vs manual" is NOT distinguishable today — recorded honestly, never guessed.
- **Pre-existing local test artifact (NOT introduced here):** the full `trade_copier` suite reports 27F/33E in
  this local environment (APPEND_SLASH / `SECURE_SSL_REDIRECT` 301 in the DRF API test modules) — identical on a
  pristine `2f859cac` probe; these pass in CI. New view tests set `SECURE_SSL_REDIRECT=False` (test-scoped) to be
  deterministic in both environments.
- **Expected doc conflict:** PR #601 (ADR-0049 bridge provisioning, open/CONFLICTING) also edits STATUS/HANDOFF/
  NEXT/KNOWN_ISSUES — union-resolve on whichever merges second; no code-file overlap.

## 🟠 Stale/poisoned `BrokerServer` env rows need a governed correction path (GFX-ACCOUNT-ONBOARDING-P0-001, 2026-11-04)

- Prod `BrokerServer "DominionMarkets-Live"` is `environment=demo, source=inferred` (poisoned by tombstoned demo
  account #40) and `DominionMarkets` is also demo/inferred. The code fix stops these from BLOCKING a live add
  (they now route to review), but the rows remain mislabelled until corrected. **A support@ user still cannot
  complete the live add on prod until the stale row is corrected AND/OR this fix is deployed.**
- **No clean supported one-shot repair primitive exists.** The governed correction is multi-step and
  approval-gated: operator attestation → add a verified `BrokerServerCatalogue` entry (`build_catalogue_version`
  + `activate_catalogue_version`) → correct the stale `BrokerServer` row to `environment=live, source=OPERATOR`
  (otherwise the verified branch then returns `REQ_SERVER_METADATA_INCONSISTENT`). Requires a PM/operator decision
  that `DominionMarkets-Live` is genuinely live (only the user's broker evidence attests it). Deferred to a
  separate Sponsor GO; do NOT hand-edit columns or mark the catalogue verified without attestation.
- The `bind_broker_identity` sibling path still treats an inferred row as an authoritative demo/live gate
  (`BIND_LIVE_FORBIDDEN`) at identity-bind time. Not the user's blocker (the add-path gate fires first; after a
  governed correction the row is OPERATOR/consistent), so left unchanged by this focused fix — flagged for a
  possible follow-up to apply the same inferred-not-authoritative rule there.
## 🟡 Dashboard freshness — deferred items after GFX-DASHBOARD-DATA-INTEGRITY-001 (2026-11-04)

- **Closed-deal freshness is bounded by the `*/15` `ingest_monitored_deals` cron + per-account cooldown.** A trade
  closed just after a tick appears on the next tick (worst case ~15 min + cooldown + async apply). The equity-snapshot
  fallback does NOT change this — realized P/L comes from `Trade` rows ingested by the monitored-deals path, not from
  snapshots. Proposal (NOT applied; do not change prod cadence silently): tighten the cadence or add an event-driven
  re-poll on position close; measure capacity first.
- **Live OPEN-position aggregation stays a live bridge read** (there is no durable position ledger). A slow/down bridge
  makes that account honestly `stale` in `open_pl_usd` (PARTIAL; surfaced in `stale_accounts`) — working-as-designed
  honest-partial. A durable position snapshot would be a separate feature.
- **Realized/metrics currency honesty:** with the snapshot fallback the per-account observed currency now resolves from
  the durable snapshot (e.g. GBP for #49/#52), so `daily_realized`/`metrics` classify those accounts' native currency
  honestly (PARTIAL/native) rather than summing GBP as USD — an intended correctness improvement, covered by tests.
## 🟡 LIVE `/mt5/positions` withheld in prod; repo de-gate was merged-but-undeployed (2026-11-04; ADR-0072)

- **Symptom:** `GET /mt5/positions` returns `HTTP 400 {"ok":false,"error":"account_not_demo"}` for every LIVE
  terminal (confirmed #58 + control #48). The dashboard withholds individual live-position rows; equity is
  unaffected (the account snapshot is ungated and reflects floating P/L).
- **Root cause (corrected):** PR #472 de-gated the read **unconditionally** (no in-code flag). It *was* activated
  in Oct as **out-of-band per-slot host edits** (per-slot script minus the 2 refusal lines; 46/48/49 → `200`
  then), but that **reverted** by 2026-11-04 (#48 + new #58 → `400`) — a per-slot script edit does not survive
  the host **reboot-recovery gap** or the **Nov-3 #603/#606 node2 re-provisioning** (both regenerate a slot from
  the canonical re-gated bridge). #58 is new, never de-gated. (Current per-slot bundle/task state NOT read on the
  host — RED/out of scope.)
- **Governance finding:** the capability had **no durable, default-safe, version-controlled gate**, so it flips
  silently in BOTH directions — reverts on reboot/re-provision (observed), and would turn LIVE reads ON for all
  live accounts if the shared de-gated bridge were deployed — invisibly, because the read fails to *stale*, not
  loud. ADR-0072's durable env flag emitted by the renderer is the fix.
- **Fix status:** ADR-0072 adds a default-OFF read flag `MT5_LIVE_READONLY_POSITIONS_ENABLED` (DARK PR, NOT
  deployed/enabled). With it OFF the behaviour above is unchanged; enabling it per-tenant is a separate RED gate.
- **Scope caveat (RULE 7):** `fetch_deals_snapshot` / `fetch_account_snapshot` remain UNCONDITIONALLY ungated for
  LIVE (out of this packet's scope; #472 unchanged). Whether they should also be flag-gated is a separate decision.

## 🟡 Copier hybrid lifecycle (ADR-0071) — accepted bounds while DARK (2026-11-03)

- The EVENT path has a **contract + pure fold only — no bridge emitter and no ingestion endpoint yet**. Until a
  signed account-scoped ingestion endpoint is built (its own gate/ADR), the lifecycle is fed by the authoritative
  **poll** path only; `revisions.py` is exercised by tests, not by production.
- **Sub-second reconciliation cadence is refused** without a REAL `CapacityProfile`; the default floor is 1000 ms.
  Do not lower it by assumption — record a measurement first (`cadence.CapacityProfile`).
- **Concurrent first-creation** of the same `CopierPositionLifecycle` row can raise `IntegrityError` (the unique
  constraint); the per-ticket try/except contains it and the next pass completes it. The projection pass is meant
  to run single-threaded (cron); do not fan it out per-ticket in parallel without adding get-or-create handling.
- The lifecycle **records decisions only** — it creates no `ExecutionJob`. It is not wired to the producers; the
  execute/arm flags remain the sole order authority.

## ⚪ Local `trade_copier` test env: pre-existing APPEND_SLASH `301`/`403` API-test failures (2026-11-03)

- Running `manage.py test trade_copier` in **this local dev environment** reports **27 failures + 33 errors**,
  concentrated in the API test modules (`tests_matrix_api`, `tests_config_api`, …) as `HttpResponsePermanentRedirect`
  (301) / 403. Proven PRE-EXISTING: a pristine `origin/main` worktree shows the **identical** 27F/33E signature with
  no local changes. These pass in CI (`make check`) — the local failure is an environment/settings artifact
  (APPEND_SLASH on the DRF routes), **not** a code regression. When adding copier tests, compare the failure
  *signature* against clean main rather than the absolute pass/fail.

## 🟠 `SAFE_FOR_12` capacity record is STALE (pre-upgrade); host-wide guard is DARK until armed (2026-11-03; ADR-0069)

- The MT5 host `100.79.101.19` was upgraded to **8 cores / 16 logical / 64 GB**; the `SAFE_FOR_12` verdict in
  `STATUS.md`/`KNOWN_ISSUES.md` and `reference_windows_host_capacity` was measured on the pre-upgrade 4c/8L/32 GB box.
  Treat the OLD `SAFE_FOR_12` / "ceiling 16" numbers as superseded for this box; recertification target is
  host-wide **20** (node2→16, total 17 incl CZ), set via `set_host_capacity`.
- Until `HOSTED_HOST_CAPACITY_GUARD_ENABLED` is armed AND a `HostCapacity` row is seeded for `100.79.101.19`, the
  allocator still enforces ONLY per-node `max_accounts` — raising a node's `max_accounts` or adding a same-host
  logical node can over-subscribe the physical box. Arm the guard before/with any raise.
- **Sharp edge:** the guard FAILS CLOSED when ON and a host has nodes but a blank `rdp_host` or no `HostCapacity`
  row (`host_capacity_unconfigured`). Seed every active host's ceiling BEFORE arming, or allocation stops.
- **Separate standing P0 (not fixed here):** RDS CAL licensing grace ~**2026-12-07** — each hosted terminal runs in
  its own disconnected RDP session; after grace expiry the whole hosted estate's multi-session RDP reverts to the
  2-session admin limit regardless of CPU/RAM capacity. Must be resolved independently before/again near that date.

## 🟠 Catalogue V3 staging/attestation require a host dispatcher redeploy before use (2026-10-30; ADR-0068)

- The two new account-independent ops (`STAGE_CATALOGUE_ARTEFACT`, `ATTEST_CATALOGUE_ARTEFACT`) and their `.ps1`
  primitives exist in the repo + `stage-manifest.json`, but the **Windows host executor must be re-staged and its
  `GuvFXHostedExecutor` service restarted** (RULE 1 supported-service mechanism; RULE 8 launcher validation; RULE 9
  ParseFile gate at daemon startup) before they can run. Until then `activate_catalogue_version --attest-host` is
  **fail-closed** (`_attest_executor()` → None when the executor is DARK/unconfigured) and staging has no transport.
- The TradersWay source account **#46**'s live `servers.dat` currently still hashes to the approved SHA but is a live
  mutable terminal file (account #52 already drifted). The immutable pin `tradersway_v1_20261030T094626Z` was
  captured for exactly this reason — **always stage V3 from the pins, never from the live account file.**

## ✅ (historical) `--attest-host` had no transport — RESOLVED by ADR-0068

- Previously `activate_catalogue_version._attest_executor()` returned `None` unconditionally (no production
  attestation transport), so `--attest-host` could never succeed. It is now wired to the fail-closed
  `broker_catalogue.host_catalogue.resolve_catalogue_attest_executor()` (ATTEST op). It still refuses when the host
  executor is DARK/unconfigured — intended fail-closed behaviour, not a defect.

## 🟠 39 false "GuvFX automation" historical cards already transmitted (2026-10-30; fixed forward by ADR-0067)

- **Was.** Monitored/historical ingestion (ADR-0065) created `Trade` rows for externally-executed broker trades; the
  trade-result pipeline treated any closed `Trade` as a GuvFX execution and transmitted **39** WIN stakeholder cards
  ("Automated strategy" / "Trade completed automatically") for monitoring-only accounts — **37 for #46, 2 for #49**
  (`NOTIFICATION_DISPATCH_ENABLED=true`). False provenance.
- **Now.** ADR-0067 gates every notification boundary on a verified same-account GuvFX execution-job link; external
  trades no longer notify. 0 candidates were PENDING at fix time, so no further false cards queue.
- **Residual (not auto-remediable).** The 39 already-transmitted Telegram messages are historical and were left
  untouched per packet constraint (do not delete/edit/resend). If a correction/retraction is desired it is a
  separate, human-authored communication — not performed here.
- **Reproduce (read-only, counts only).** `NotificationDelivery.objects.filter(candidate__outcome_record__trade__account_id__in=[46,48,49,50,51,52], transmitted=True).count()` and group the candidates'
  `outcome_record__execution_job__isnull`.

## 🟢 Packet-baseline P/L figures for #49/#52 included deposits — RECONCILED (2026-10-29)

- A packet reported #49 "source trade P/L +517.28" and #52 "+784.99". The DB after ingestion shows #49 **+£17.28**
  and #52 **−£15.01**. The difference is exactly the broker **BALANCE deposit** on each account (#49 +£500 on
  2026-10-22; #52 +£800 on 2026-10-27). The ingest pipeline correctly excludes deposits/withdrawals/credits from
  trading P/L (`build_positions_from_deals` keeps only deals with a `position_id`), so the DB matches trading-only
  truth. This is correct behaviour, not a defect — do not "reconcile" by adding the deposit back.

## 🟢 Per-account realized GBP was rendered native with no FX disclosure — FIXED in UI (2026-10-30; ADR-0066 follow-up)

- **Was.** The backend converted single non-USD realized P/L to USD and disclosed the basis, but the dashboard
  per-account performance strip still showed the native GBP figure with no BoE source/rate/effective-date (observed
  authenticated on #49/#52, 2026-10-30), which invalidated the earlier "UI acceptance" claim.
- **Now.** `lib/realized-fx.ts` + `dashboard/page.tsx` render, for a single non-USD scope with a vetted rate, the
  converted USD realized net P/L primary + native secondary + a payload-sourced disclosure line ("Converted from GBP
  using BoE GBP/USD 1.3301, effective 2026-10-28"). No vetted rate ⇒ native + "USD conversion unavailable". ALL scope
  stays PARTIAL. Frontend-only; no backend/flag/migration change.
- **Residual.** Point-in-time-vs-current-rate approximation is unchanged (see the amber note below). Authenticated
  production UI acceptance still pending Nuno's post-deploy screenshots.

## 🟠 Realized GBP conversion uses the current governed rate, not point-in-time (2026-10-29; ADR-0066)

- Per ADR-0066, a single non-USD account's realized metrics are converted to USD with the SAME current governed
  prior-day BoE rate used for equity (a display convention, disclosed via `fx_rate`/`fx_rate_as_of`/`fx` block), not
  each trade's close-date rate. For historical multi-day P/L this is a disclosed approximation consistent with the
  equity display; a true point-in-time realized conversion is a documented future option, not required for V1.
- Only activates for a user with the vetted FX feed enabled (founder cohort) and a single-currency scope; otherwise
  realized stays honest UNAVAILABLE (non-founder) or PARTIAL (mixed), unchanged.

## 🟠 Stale per-host bridge refuses live deal reads on #48/#49/#51/#52 (2026-10-29)

- **Symptom.** `GET {per-tenant-bridge}/mt5/snapshots/deals?username=…` returns `{"ok": false, "error":
  "account_not_demo"}` for accounts #48 (IS6-Live), #49 (Pepperstone-Live), #51 (IS6-Live), #52 (Vantage-Live),
  so their closed-trade history cannot be ingested and the dashboard shows "no closed-trade history" / N/A.
- **Cause.** Those hosts run a pre-`LIVE_READONLY_MONITORING` bridge that still carries the old `trade_mode != 0`
  (demo-only) refusal in `fetch_deals_snapshot`. `scripts/mt5_signal_bridge.py` (and the bridges on #46 & #50)
  have that gate removed and serve live deals — proven: #46 (TradersWay-Live, trade_mode=2) returned 99 deals via
  the SAME endpoint/token. `account_not_demo` does not exist in the current `fetch_deals_snapshot`.
- **Impact.** Read-only; no trade/order effect. The account snapshot (balance/equity) endpoint is unaffected
  (it never had the gate), so equity/balance stay truthful; only the *deals* read is refused.
- **Fix (out of dashboard/data code scope).** Update those four bridges to the current version (an MT5-host
  action — restart via the supported service mechanism, never an interactive SSH `Start-Process`; see security
  RULE 1). Sponsor-gated. Once updated, the ADR-0065 monitored-deals cron ingests their history automatically
  within one cooldown — no further code change.
- **Reproduce.** Read-only: resolve each account's bridge via `execution.snapshot_transport.resolve_account_snapshot_base`
  and GET `/mt5/snapshots/deals?username=<wu>`; compare #46/#50 (serve deals) vs #48/#49/#51/#52 (`account_not_demo`).

## 🟠 Copy Trading residual review gates after execution-OFF closure (2026-10-29)

- Pepperstone #49 directions remain intentionally non-SAFE-EXACT (GBP spread-bet, contract 1, minimum 1.0 lot);
  none were auto-persisted as safe or granted execution authority.
- Vantage #52 has `XAUUSD+` enabled (contract 100, 0.01 step) while `XAUUSD247` is disabled and materially
  different (contract 1, minimum/step 1.0). Ambiguous follower directions remain blocked for human pinning.
- SAFE-EXACT discovery approval is not execution verification. `CopierSymbolMap` still has exactly one verified
  row (`46→48`); `InstrumentMapping` remains off the execution path.
- Unrelated pending migrations (`broker_public.0001/0002`, `signal_intake.0010–0012`) were discovered during
  the deployment plan and deliberately not applied. They require their own governed rollout.
- LIVE copier execution is still unauthorized and all seven flags remain OFF.

## 🟢 Copy Trading UI truthfulness gaps — fixed (2026-10-29; ADR-0064; PR #592 merged, not yet deployed)

- **Was.** The read-only Copy Trading UI asserted execution-OFF via a hardcoded constant (would stay
  "EXECUTION OFF" if DEMO were armed), and the monitoring overview showed follower sizing with no validity
  marker (0.01 could read as set-up on a follower whose broker `volume_min` is 1.0).
- **Now.** Fixed (ADR-0064): flag-derived `execution_status` / `execution_banner`, and the overview carries
  the same fail-closed per-follower readiness as the config page ("not execution-ready — &lt;reason&gt;").
  Repo-only; **merged to `main` via PR #592** but **not yet deployed** — the deployed backend `193348f5`
  predates it, and its banner is accurate today because all flags are OFF. Production deploy is a separate
  single-owner step (the production closure deploy was performed concurrently by another session).
- **Local test note.** `npm run lint` (vitest) shows ~12 `localStorage.setItem is not a function` failures in
  `dashboard/localization`, `login`, `support` tests — a known local-only environment flake, **absent in CI**;
  CI is the authoritative gate.

## 🟠 Account #50 gold (`XAUUSD.std`) not visible on its headless terminal (2026-10-29)

- **Symptom.** #50's OWN bridge reports `XAUUSD.std` `visible=false` / `tradeable=false` despite
  `trade_mode=FULL` and a valid spec (contract 100, USD), so it is captured `enabled=False` and cannot become
  a copier candidate. An operator "Show" attempt did not register.
- **Cause.** The terminal runs **headless** (background Windows session, no interactive Market Watch GUI), and
  the bridge attaches to THAT session. The read route is pure-read; the only `symbol_select(True)` in the
  codebase was on the order path. So there was no supported, execution-free way to reveal it, and an
  Administrator-console "Show" acts on a different session the bridge never reads.
- **Workaround / fix.** ADR-0063 adds `ensure_symbol_visible` (bridge op + governed command,
  `docs/ENSURE_SYMBOL_VISIBLE_RUNBOOK.md`). The capability is DARK (repo-only). **Not yet run against
  production** — it requires a separate Sponsor GO. Until then #50 gold stays `enabled=False`. Do NOT restart
  the terminal/bridge to work around this.

## 🟠 Production source carried an untracked hotfix diverging from main (2026-10-26)

- **Symptom.** Prod `/home/ubuntu/guvfx-app` was a **detached** checkout at `ee0697a`
  *"fix: refresh withdrawal intelligence automatically"* (7 files: 3 Withdrawal Intelligence frontend
  components + 4 docs), **not an ancestor of main**, with **no associated PR**. Deploying plain `main` over it
  would regress the live WI auto-refresh behaviour (and `main` touches that do-not-touch surface).
- **Resolution (repo side).** This reconciliation PR upstreams the hotfix *intent* onto current main
  (+ a mounted-guard improvement on Panel/History). Until that PR is **merged AND prod is redeployed** from a
  main that includes it, the prod checkout remains a detached untracked hotfix.
- **Workaround / rule.** Do **not** deploy plain `main` over the prod checkout until this PR is merged; the
  Copy Trading #581/#582 deploy must rebase on the reconciled main. **No production mutation** was performed.

## 🔴 Broker-email ingestion wedged — Gmail fetch failing (observed 2026-10-15; `docs/GUVFX_WITHDRAWAL_V1_P0_2026_10_15_REPORT.md`)

- **Symptom.** `guvfx-broker-ingest.timer` is active+enabled and the systemd **unit exits 0**, but every
  pass since **2026-10-14 20:12:54 UTC** fails: `mailbox ingest failed for mailbox 1: RuntimeError`
  (`events=0 ingested=0 failed=1`). `ConnectedMailbox.last_successful_sync` frozen at 2026-10-14 20:12:54 UTC.
- **Repro (read-only).** `ssh ubuntu@100.119.23.29 'journalctl -u guvfx-broker-ingest.service --since "-1h" --no-pager'`
  → each pass shows `failed = 1` + the `RuntimeError` line. DB: `ConnectedMailbox.pk=1` cursor_state `3204241`
  has **not** advanced (fail-closed; no data loss / no mis-ingest — recovers idempotently once fetch works).
- **Cause (hedged).** Error class is `RuntimeError`, **not** `GmailOAuthError`, so the token-refresh path is
  not failing → one of the `gmail_source.py` REST sites (`no stored credential` L362 / `gmail api http {status}`
  L379 / `gmail profile http {status}` L495). Persistent ~12h + unchanged container ⇒ most-probably a non-200
  from Gmail (consent/token revoked, 401/403). **Exact status unconfirmed** — confirming needs token decryption
  or a live Gmail call (both out of bounds; RULE 11: not asserted as fact).
- **Fix.** BLOCKER-1 = operational Gmail **re-auth** (read-only scope only) — Sponsor/ops, not an engineering
  action; self-heals afterwards (recovers idempotently from the unadvanced cursor). BLOCKER-2 (product) = the worker
  logged only `type(exc).__name__` (dropping the non-secret HTTP status) AND a single-mailbox hard-fail does not fail
  the unit → the wedge stayed green.
- **R1 status (2026-10-16, branch `fix/broker-ingest-diagnostics`, DARK, NOT deployed).** BLOCKER-2 **Green** is now
  IMPLEMENTED: `broker_intelligence/ingest_diagnostics.py` (secret-free classifier — `history.list` 404 =
  `GMAIL_HISTORY_CURSOR_INVALID`, distinct from a `messages.get` 404; a bare `RuntimeError` → `UNKNOWN_FAILURE`, never
  inferred), typed Gmail-source exceptions, worker logs `code+http_status+operation+mailbox` only, `health.py` +
  `broker_mailbox_health` command (5 states; staleness flags the ~35 h stale mailbox WITHOUT decrypting a credential),
  migration 0011 (6 nullable health columns, separately gated). 35 new + 383 broker_intelligence tests pass. The §11
  **Amber** (persistent hard-fail → non-zero exit / alert) is **prepared, NOT implemented** — live exit semantics
  unchanged; needs a Programme Director/Sponsor decision. Deploying R1 makes the exact failure code one-glance (the
  next pass self-labels), which is the prerequisite to choosing the right BLOCKER-1 response (re-auth vs
  cursor-recovery). See `docs/WITHDRAWAL_V1_INGESTION_INCIDENT_R1.md`.

## 🔴 Production database recovery posture (verified 2026-10-14; `docs/DB_RECOVERY_FOUNDATION.md`)

- **P0 — root filesystem 96% full (9.2 GB free).** `/dev/sda1` (193 GB) holds the Postgres data volume
  AND all 104 on-host `pg_dump` artifacts (~1.7 GB). A full FS halts Postgres writes (availability
  incident) and makes on-host backup/restore of the 2.84 GB DB unsafe. Needs capacity expansion and/or
  governed pruning of stale dumps. **Gates any on-host backup activation.** (Not actioned — inspection only.)
- **No off-host backup / no disaster recovery.** Every backup is on the same host as the DB → a host or
  storage loss is total. Off-host replication (NAS `100.73.130.98` / object store) is **designed, not
  provisioned** (Sponsor-gated). `PRODUCTION_BACKUP_ACTIVE` = BLOCKED.
- **No automated backup, no PITR.** `archive_mode=off`; backups are manual pre-deploy dumps only →
  corruption RPO is "since the last manual dump" (hours–days); host-loss RPO is total. PITR would need
  a config change + restart + off-host WAL + FS headroom.
- **`data_checksums=off`.** Silent on-disk corruption is undetectable by Postgres. Enabling needs a
  dump/restore or `pg_checksums` with downtime (Sponsor-gated).
- **`core_auditevent` dominates the DB (2.24 GB / 79%, ~4.8M rows).** Drives DB + backup growth. An
  audit retention/archival policy (separate packet) would bound it — archived off-DB, **never deleted**
  (immutable evidence, data.md).
- **Recovery tooling is DARK** (`ops/recovery/`): certified in isolation (synthetic, **97/97** = 64
  recovery + 20 provisioner + 13 cleanup, R3 CLOSEOUT+FINAL, least-privilege role). Cluster protection is AUTHORITATIVE (live
  `system_identifier` vs attested isolated cluster + positive marker; a class label cannot override);
  the certification harness can no longer self-attest/self-mark (independent `tests/attest_isolated.sh`);
  **the privileged provisioner `tests/setup_isolated_cluster.sh` now `initdb`s its OWN ephemeral cluster
  (private socket, no TCP) — no DDL against a shared cluster; teardown VERIFIES the postmaster stopped
  before any `rm` (refuse + preserve evidence otherwise — R3 CLOSEOUT MEDIUM-B); prod id mandatory on
  setup AND teardown; harness cleanup tracking is subshell-safe via `tests/eph_tracking.sh` (MEDIUM-A)**;
  a destructive restore also requires
  per-DATABASE authorization (exact allowlist + ownership + non-superuser, non-admin/non-prod);
  encrypted backups STREAM `pg_dump|gpg` (no plaintext) and encrypted verify validates the PG
  archive FORMAT (`gpg|pg_restore --list`, not just decryptability); restore requires a verified-EMPTY
  target (no `--force`); capacity is a conservative estimate + enforceable `ulimit -f` ceiling; audit
  `--gate` is inventory-only while `--gate-usable` proves integrity. Certified on local **PG 17** only —
  a **PG 15/Linux** parity run and `PRODUCTION_RECOVERY_VERIFIED` against a production-representative
  dataset remain **BLOCKED**
  (Sponsor follow-up). Not wired to any scheduler; never targets production.

## 🟡 T1 source-aware identity — residuals (recorded 2026-10-13, PR #495, DARK; R1-updated)

- **Channel-switch cutover is BLOCKING on a watermark reset.** The dedup fix alone does not make a switch safe: the
  per-provider `watermark_last_message_id` is a chat-blind catch-up floor (`iter_messages(min_id=…)`), so a new
  chat's lower-numbered messages are skipped *before* acquisition unless the watermark is reset. BOTH operator
  mutation paths are now guarded: `onboard_provider` **fails closed** on a chat switch without `--reset-watermark`,
  and `SignalProviderAdmin` **locks `telegram_chat_id`** once a watermark exists (R1). A raw shell/ORM edit is still
  below any guard — the cutover runbook uses the command. Full contract in `docs/T1_SOURCE_AWARE_IDENTITY.md`.
- **Downstream `execution` plan chat is gated DARK (R1 HIGH-3).** `execution/signal_planning.py` carries
  `approval.chat_id` into the plan only when `SIGNAL_INTAKE_CHAT_AWARE_DOWNSTREAM_ENABLED` is on; default OFF keeps
  `SignalExecutionPlan.chat_id` `''` (byte-identical to pre-T1) so the DARK provider-command engine's
  `resolve_target_plan` behaves exactly as on `main`. The cutover packet sets the flag on (and switches the channel)
  together — see the cutover contract.
- **Pre-existing ProviderCommand index-name drift.** `makemigrations signal_intake` wants a spurious `RenameIndex`
  (`signal_inta_status_pc_idx` → auto-hash) because migration 0009 hand-named the index while the model Meta leaves it
  unnamed. From PR #128, unrelated to T1; `make check` does not run `makemigrations --check` so it is not surfaced.
  Fix = name the model index to match 0009 (no schema change). Tracked as a separate task. (Confirmed still the ONLY
  drift after migration 0012 — see below.)
- **Catch-up resume cursor is NOT status-aware, and there is no per-chat uniqueness constraint (LOW; recorded
  2026-10-14, PR #497).** `WayondListener.provider_for_chat` resolves a chat id to a single provider by stable slug
  order, and `catch_up_all` de-dupes + WARNs when two active providers share a chat id — but if a chat carried two
  active providers of differing status, catch-up would run on the slug-least one regardless of ARMED state. In
  production every provider has a distinct chat id, so this is latent only. Proper fix (a per-`telegram_chat_id`
  uniqueness constraint for active providers, or status-aware owner resolution) is a schema/semantics change
  (AMBER) tracked as a separate follow-up — deliberately NOT done in the DARK catch-up packet.
- **Catch-up durable checkpoint (migration 0012, PR #497, DARK).** `SignalProvider.catchup_checkpoint_message_id` is
  the resume floor (distinct from the contaminable `watermark_last_message_id`); it advances only past a GENUINE
  acquisition AND never past the earliest UNACCOUNTED retrieval of a pass (R2: ignored/non-genuine ids can't be
  masked by a later genuine id). Migration `0012` backfills it from the watermark (first-deploy behaviour unchanged).
  The deploy migration path is now `0009→0010→0011→0012`; 0012 is unconditionally reversible. Not deployed.
- **`SignalUpdate` has no DB unique constraint — a fully-concurrent double-create race remains (LOW; recorded
  2026-10-14, PR #497 R2).** `_record_update` is now idempotent against crash/restart/replay (it skips the create when
  a row for `(provider, chat_id, message_id, edited)` already exists — matching `ProviderCommand`'s dedup). That
  closes the catch-up crash path. A genuinely concurrent double-create (two workers both pass `.exists()==False` then
  both `.create()`) is still possible because `SignalUpdate` has no unique constraint (migration 0004 created it
  without one; 0010/0011 widened the other ledgers but not this). The update-consuming engine is DARK
  (`PROVIDER_COMMANDS_ENABLED` OFF), so a duplicate is latent today. A proper fix is a unique constraint on
  `SignalUpdate`, but it must be a **data-reconciled** migration (the ledger is append-only/immutable per `data.md`, so
  pre-existing duplicates must be reconciled, never silently deleted) — tracked as a separate follow-up, not done in
  the DARK catch-up packet. (A single message edited MULTIPLE times with distinct text now collapses onto one
  `edited=True` `SignalUpdate` row; the full edit history is still retained in the immutable `MessageAmendment` ledger.)
- **Production checkpoint-initialization reconciliation is a mandatory pre-deploy gate (PR #497 R2 §6).** Migration
  0012 seeds the checkpoint from the watermark: behaviour-preserving (identical to the pre-T1 resume cursor) but NOT a
  proof of historical completeness (a past live event could have advanced the watermark; the pre-pagination 200-cap
  could have abandoned a backlog). DB evidence CANNOT prove completeness (Telegram ids are non-contiguous). Run the
  read-only `manage.py reconcile_catchup_checkpoint --gate` BEFORE applying 0012; a REVIEW verdict (or an unverifiable
  watermark) blocks the deploy fail-closed. Closing a suspected gap below the seed needs a watermark reset (separate
  Sponsor-gated cutover), never a code path.

## 🟠 BROKER SERVER environment data-quality issues (recorded 2026-10-12, read-only reconciliation)

Surfaced by the Broker Server Environment Governance reconciliation (`docs/BROKER_SERVER_ENV_GOVERNANCE.md` §3).
**Recorded, not fixed** — each belongs to the Sponsor-gated governed correction packet (that doc §C), not to the
corrective PR (which is additive/DARK and touches no prod row):

- **`IS6Technologies-Live` recorded `demo` (poisoned).** It is a verified LIVE server; 3 demo accounts (ids 30/31/34,
  all `is_active=False`, users 34/35/38) pinned it demo and block onboarding IS6FX LIVE `51763830`. Correction =
  re-point to `live` (§C.1) **after** deciding the 3 accounts' disposition (§C.2 — recommended: leave as inactive
  historical, do not flip `is_demo`).
- **`TradersWay-Live` vs `Tradersway-Live` case collision.** Two `BrokerServer` rows, same broker identity, 3 accounts
  split. Needs a governed merge (§C.3).
- **`WIMS-Demo` env stored as `DEMO`** (non-canonical casing). Migration `0020` normalises it to `demo` (lossless) when
  applied in prod (§C.0/R3).
- **UNRESOLVED servers** (`DominionMarkets(-Live)`, `FortressFX(-Trade)`, `PepperstoneUK-Demo`, `Taurex-Demo`): env not
  operator-verified → deliberately NOT classified (suffixes are not authoritative). They keep onboarding via the legacy
  inferred path until an operator verifies them into the catalogue. `DominionMarkets` additionally has a live account on
  a demo-recorded server. Do **not** arm `BROKER_SERVER_CATALOGUE_STRICT_ENABLED` until the catalogue covers the estate.

## 🟡 P3 HOSTED OBSERVER — first-run popup churn residual + observer requires psutil OR wmic (recorded 2026-09-29)

Context: the never-launch fix (STATUS 2026-09-29) stops the observer from creating a bare terminal, but two residuals remain:

- **[RESIDUAL — self-healing] First-run DENY-popup churn.** While a NEW account's `/portable` terminal is in first-run
  (not yet IPC-attachable), each observe cycle's `mt5.initialize(path=)` may still briefly launch a bare terminal that
  the gate detects and kills within the 8s bounded attach — so the customer may see the "couldn't create data
  directory" popup FLASH a few times during first-run (≤ a few minutes), then it self-heals to CONNECTED. This is
  strictly better than the previous PERMANENT stuck+popup. If it proves customer-visible in practice, the clean
  fast-follow is a short per-account attach backoff after a `would_launch` hold (host-side marker in the observer's
  `_obs` dir), or surfacing the tenant `guarded_attach_would_launch` reason so the backend can back off. NOT done now
  (avoids added host-side state on a live box; frozen-visibility alerts if it ever fails to self-heal).
- **[RESOLVED 2026-09-29] The never-CREATE gate's process enumerator.** First deploy attempt used psutil→wmic; the
  host (Windows Server 2025) has **neither** psutil nor wmic (wmic is removed on Server 2025), so `_bare_terminal_pids`
  returned `None` for EVERY account → the guard would have failed closed for the whole estate. Caught by a live
  host positive/negative control BEFORE it could affect trading (the estate was rolled back within ~2 min; 25/35/36
  never stopped advancing). FIX: enumeration order is now psutil → **PowerShell `Get-CimInstance Win32_Process`** (the
  modern Windows enumerator, verified working on the host: healthy accounts → empty set, acct 37 → its stray pid) →
  wmic → `None` (fail closed only if ALL fail). Kill safety rests on NTFS per-account dir isolation + the OS
  only letting the observer terminate its own processes (owner filter dropped as fragile). RULE-11 control test covers
  the CIM parser. LESSON: a host-environment assumption (psutil/wmic present) must be verified on the target before a
  guard depends on it — the live control run is the positive control.
- **[OUT OF THIS CALL'S WINDOW] MT5 self-fork after the observe call** (e.g. LiveUpdate staging a second non-portable
  terminal) is not caught by the single before/after diff; it is handled by the existing LiveUpdate exe-immutability
  containment + the LocalSystem `duplicate_terminal` fail-closed + the new `frozen` alert (operator-visible).

## 🟠 P2 MEMBER LIFECYCLE + CAPACITY (recorded 2026-09-28) — Remove teardown, entitlement 5→20, host upgrade

Start/Stop/Remove reconciled + Stop hardened (see STATUS 2026-09-28). Remaining, all gated behind the Sponsor's
Fasthosts Windows upgrade:

- **[RESOLVED 2026-09-29] Remove now triggers governed physical host teardown (STAGE 2).** `remove_account` flips
  `HostedMt5Workspace.cleanup_state=PENDING` inside the tombstone txn; `hosted_workspace.decommission.
  run_workspace_cleanup` (minute cron) drives the async, retryable teardown via governed signed-executor primitives:
  `REMOVE_OBSERVER` + `REMOVE_REMOTEAPP` + `REMOVE_APPLOCKER_TENANT` + the consolidated `DECOMMISSION_RUNTIME`
  (`Decommission-GuvfxRuntime.ps1`: tenant bridge+watchdog+port, terminal64 by owner+path, session, tenant+runtime
  dirs, disable identity). Fail-closed (never un-tombstones; open-position re-check; CZ refused; per-tenant port +
  owner+path process targeting; canonicalized dir removal). Ships behind the existing hosted master flag. Cert vs
  acct 37 residual pending (Phase 21). NOTE: `DECOMMISSION_RUNTIME` DISABLES (not deletes) the Windows user +
  removes runtime/tenant dirs (broker-session material) — full user/profile deletion deferred (ProfSvc lock needs a
  reboot, which is forbidden mid-service); the disabled identity + removed dirs already satisfy "cannot relaunch / no
  reusable broker-login state."
- **[FOLLOW-UP] Remove open-position gate trusts the DB Trade mirror**, not a live broker read (`account_removal.py`:
  `Trade.close_time IS NULL` count). If ingestion is stale, a truly-open position could be missed. Consider a live
  broker position read before decommission for extra safety.
- **[DESIGN, NOT APPLIED] support@ entitlement 5 → 20.** Caps come from `admin_ops.EntitlementOverride` rows (runtime
  data). support@ (user 29) has `max_trading_accounts={value:5}` + `concurrent_broker_account_limit={value:5}` +
  `account_mode={value:concurrent}` + `concurrent_accounts_enforcement={granted:true}` (enforcement is LIVE).
  **Exact change to raise to 20: set both numeric `override_value`s to {value:20}** (update the two rows, or add
  superseding active rows), keeping account_mode/enforcement. Reversible; no code, no migration, no UI-only change.
  entitlement-summary then reports 3/20 and provisioning caps at 20 backend-side. **Activation gate:** (1) Sponsor
  upgrades the Windows server; (2) measure new resources; (3) capacity assessment passes for 20 MT5 with safe
  headroom; (4) THEN update the two override rows; (5) verify entitlement-summary = active/20; (6) confirm the
  per-node `TerminalNode.max_accounts` cap also permits it. **NOT changed in this packet.**
- **[HANDOFF] Windows host capacity baseline (2026-09-28, pre-upgrade, read-only).** Win Server 2025 Datacenter;
  8 vCPU (1 socket, 8 logical); 32 GB RAM (23.9 GB free ≈ 8 GB used at 6 terminals); C: 479 GB (396 free); 6
  `terminal64` processes (~97 MB working set each, 585 MB total); 373 processes; ~22% CPU load mid-session
  (guacd/RemoteApp run on the separate Linux stack). Documented ceiling: safe=12 / hard-ceiling=16 concurrent MT5 on
  THIS box (binding constraint = CPU on correlated XAUUSD-tick bursts; RAM/disk hugely spare). **20 concurrent MT5
  exceeds this box → the upgrade must add vCPU (target ≥16 vCPU), keep ≥32 GB RAM (20×~100 MB ≈ 2 GB WS, RAM is not
  binding). Post-upgrade, RE-MEASURE:** vCPU/RAM/disk/Windows build, then a CPU load test under 20 concurrent
  XAUUSD-tick terminals (the binding metric) confirming headroom at peak, and the RDS CAL/grace status
  (grace ends ~2026-12-07). Only then raise the entitlement.

## 🟠 P2 EQUITY LEDGER + BROKER-TIME (recorded 2026-09-28) — decisions & follow-ups

Part A (equity snapshot ledger + curves) shipped backend-only + DARK. Part B (broker-time) ships a DARK mechanism +
recommendations; no data change. Decisions and residuals:

- **[DECISION] Broker-time canonical-UTC storage — DEFERRED.** Proven: MT5 `deal.time` is broker SERVER wall-time
  (all three brokers UTC+3 now), stored via `utcfromtimestamp` with no offset. The DST-aware IANA tz per broker is
  NOT authoritatively knowable from the bridge (it doesn't expose `server_timezone`; +3 now could be +2 in winter).
  Per packet B3/B5, history is NOT migrated and the ingest conversion is NOT changed. Mechanism is in place:
  `BrokerServer.server_timezone` (IANA, blank=unset→no conversion) + `analytics/broker_time.py` (DST-aware, fail-safe)
  + `measure_broker_offset` (evidence). **To activate:** establish each server's authoritative IANA zone (confirm the
  DST rule, not just the current offset), set `server_timezone`, then wire an idempotent per-broker migration with
  before/after audit counts (never altering profit/volume/symbol/ticket/magic/ownership).
- **[DECISION] Daily reporting window — KEPT STABLE.** `daily_realized_pnl` still uses the UTC calendar date on the
  (broker-time) close_time. Recommend the **broker-trading-day** frame (what the stored data already is; most
  defensible for FX) or member-local day (needs per-member tz) — a product decision, surfaced not changed. #432
  reconciled numbers unaffected (mid-day trades).
- **[FOLLOW-UP] Snapshot source pipeline.** Capture currently reuses the on-demand identity-firewalled account read
  (attach to the persistent terminal — not a new terminal/login). The zero-attach ideal is to extend the persistent
  capability observer (`run_hosted_observations` / `run_observer.py`, host-side) to carry balance/equity and persist
  from its existing every-minute cycle. Deferred (host-side change).
- **[FOLLOW-UP] Snapshot floating_pnl is `equity − balance`** (approx; OVERSTATES by broker credit; the bridge
  account snapshot exposes neither credit nor a direct floating figure). Exact for the current credit-free demo
  estate. The Open-Trades panel is the authoritative floating source. Add a bridge credit/profit field to make it
  exact.
- **[FOLLOW-UP] Historical FX for non-USD equity curves.** FX is USD-identity only; a non-USD account's portfolio
  curve points are honestly PARTIAL. A point-in-time historical FX source (seam: `portfolio_fx.FxRateSource`) is
  needed before non-USD historical equity can be shown in USD.
- **[FOLLOW-UP] Merge the two `build_positions_from_deals` copies** (carried from #432).
- **[FOLLOW-UP] Equity/realized drawdown.** #432 Max Drawdown is realized-trade peak-to-trough. Once the ledger has
  data, consider ALSO exposing an observed-equity drawdown (label the two distinctly); do not silently change #432's.

## 🟠 P2 DASHBOARD FINANCIAL ANALYTICS (recorded 2026-09-28, P0 stage-filter fix + adversarial review) — follow-ups

The P0 (dashboard reported $0 Daily/Net/WinRate despite real broker profits) is FIXED: the portfolio analytics
filtered `Trade.source_stage='LIVE'` but real broker-ingested trades are `UNKNOWN` (a comment-tag classifier, not a
performance dimension) — now defaults to `ALL` (matches the trade-history endpoint). Broker↔GuvFX↔balance
reconciled (acct36 9.65, acct35 10.41, acct25 -7963.75; $50k deposits are MT5 BALANCE deals, excluded). The
adversarial review's remaining findings are all LATENT (no impact on today's reconciled numbers) and tracked here:

- **[FOLLOW-UP, platform-wide] Broker-time stored as UTC.** `trading.position_ingest.deal_time_to_utc` (and the
  worker copy) do `utcfromtimestamp(deal.time)` with NO offset, so `Trade.close_time` is broker SERVER wall time
  (broker ≈ UTC+3) mislabeled UTC. The dashboard's Daily window (`close_time__date == timezone.now().date()`, UTC)
  therefore mixes a true-UTC "now" with broker-time close_time and can bucket a trade a day off within ~3h of
  midnight. Mid-day trades (the norm) are unaffected; today's numbers are correct. The root fix (store true UTC at
  ingest + backfill migration, or anchor every analytics window to a single documented frame) is platform-wide
  (affects all `close_time` readers) and needs a Sponsor decision on the member-facing frame: **recommend the
  broker-trading-day frame** (what the stored data already is; most defensible for FX P&L) or member-local (needs
  per-member tz). NOT changed under this P0 (per "surface before changing").
- **[FOLLOW-UP] Member-local (UK/BST) Daily.** No `timezone.activate`; Daily is a UTC calendar date. If the product
  wants the member's local day, resolve/activate the member tz before the window. Decision pending with the above.
- **[FOLLOW-UP] Win-rate breakeven rule differs across screens.** Dashboard `portfolio_metrics` treats net==0 as
  breakeven (not a win, kept in total); `views_trade_history.observed_stats` counts pnl>=0 as a win; `DailyPnlView`
  excludes breakeven from the denominator. Same account can show different win rates on different screens. Canonical
  rule = the dashboard's (net>0 win / net<0 loss / net==0 breakeven). Aligning the established screens changes
  numbers members already see, so it is a separate change (breakeven trades are rare in FX → low practical impact).
- **[FOLLOW-UP] Merge the two `build_positions_from_deals` copies.** The dedup guard is now applied to BOTH
  `trading/position_ingest.py` and the inline copy in `mt5_trade_ingest_worker.py`, but they remain two
  implementations; collapse the worker onto the shared builder so future fixes have one surface.
- **[FOLLOW-UP] Portfolio equity curve (Phase 22 verdict = `EQUITY_CURVE_REQUIRES_SNAPSHOT_LEDGER`).** ALL-scope
  shows an honest placeholder ("per-account equity curves are on each account's page"), not a fabricated curve. A
  truthful combined intraday equity curve needs a durable per-account equity-snapshot ledger (GuvFX has none).
  Specific-account scope already shows a real per-account curve from trade-history. Do not synthesize a portfolio
  curve until the snapshot ledger exists.

## 🔵 P3 PORTFOLIO DASHBOARD (recorded 2026-09-28, PR #431 adversarial review) — residual follow-ups

The blocking HIGH/MEDIUM findings are fixed on `feat/portfolio-dashboard` (see STATUS 2026-09-28). These residuals
are deferred (latent today: the whole estate is USD and hosted per-tenant, and account counts are small):
- **[FOLLOW-UP] Deprecate the legacy global-agent READ fallback for balance / balance-ops.** M2 was closed only for
  the NEW open-positions reader (`_fetch_mt5_open_positions`, `require_server=True` on the legacy path). The
  pre-existing `_fetch_mt5_account_balance` (:104) and `_fetch_mt5_balance_ops` (:232) still use the login-only
  firewall on the endpoint-less global path — NOT hardened here because Customer Zero's trade-history depends on that
  exact path and a blank-server refusal could regress it. Durable fix: make endpoint-less accounts fail closed
  (stale) so the shared global agent is never read. Preconditions for the leak are narrow (two legacy accounts on
  different brokers sharing a login); the hosted estate is unaffected.
- **[FOLLOW-UP] Parallelise per-account live reads.** M3: `build_summary`/`open_positions` read each account's bridge
  sequentially on the request thread (each urllib GET has a 10s timeout). Bounded today by small account counts + the
  row cap; at ~20 accounts, parallelise the HTTP GETs (keeping Django ORM on the main thread — the fetchers currently
  resolve the endpoint via ORM, so naive threading would put ORM on worker threads). Trigger: estate approaching ~20
  accounts per user.
- **[FOLLOW-UP] Per-account trading-health.** M6: the header "Trading" availability line is trader-global
  (`/api/reliability/trading-health/`, no account param); in a specific scope it does not reflect the selected
  account. Setup/onboarding status IS now scope-aware. A per-account health signal needs a backend contract change.
- **[FOLLOW-UP] Route realized P&L through a real FX feed.** H1 currently DEGRADES non-USD to PARTIAL (honest, never
  fabricated). When a vetted FX-rate source exists, route each account's realized net through `to_usd`/`aggregate_usd`
  like the balance path so non-USD accounts contribute a converted figure instead of being excluded.

## ✅ RESOLVED (2026-09-28, Broker-Catalogue Hardening) — catalogue mechanism gaps

The PR-D adversarial review's pre-existing broker-catalogue **mechanism** gaps are now closed generically (for the
40-broker scale), backward-compatible with the live v1 (legacy manifest algo preserved → v1 keeps verifying):
- **manifest covers bytes+metadata** — `compute_manifest_sha` strong algo (`servers_v2`) binds broker_id + sha256 +
  sorted servers + size + kind + sanitisation; a servers/size mutation (not only a byte change) alters the manifest.
  Per-version `manifest_algo` keeps legacy v1 verifying; `resolve_broker_preseed` re-verifies integrity and falls
  back native on mismatch.
- **immutable active versions** — `CatalogueArtefact.save()` model-layer guard refuses create/update once the version
  is non-DRAFT; admin fields readonly for non-DRAFT; resolution re-verifies the manifest.
- **content sanitiser** — `broker_catalogue/sanitiser.py` (byte identity scan in 8+ encodings + entropy sweep,
  bounded language) + `sanitise_broker_artefact` command; activation requires `metadata.sanitiser.passed==True`.
- **approval binds exact bytes** — activation cross-checks artefact sha/size/servers against the approval.
- **single-APPROVED build** — `build_catalogue_version` selects the one APPROVED row per broker (no last-write-wins).
- **host attestation** — `activate --attest-host` reads back each staged SHA (fail-closed); `--allow-byte-change`
  guards carried-over brokers; atomic activation transaction; `rollback_catalogue_version` restores a RETIRED version.
- **server-name uniqueness** — build + activate reject a server claimed by two artefacts.

48 broker_catalogue tests (incl. the packet's activation/mutation/sanitiser/collision/attestation/rollback matrix).

## 🔵 P3 BROKER CATALOGUE (recorded 2026-09-28, hardening adversarial review) — residual defense-in-depth (full-trust actor)

The catalogue hardening's remaining findings are all behind the DB-write / shell trust boundary (management commands
are shell-only; `approvals.decide` is `is_staff`-gated) — i.e. a full-trust actor, not a remote vuln. Tracked for a
follow-up (some need an Amber/ADR decision):
- **[FOLLOW-UP] HMAC/sign the manifest** with a key held OUTSIDE the DB, so recomputation alone cannot forge
  `verify_version_integrity`. Today the manifest is a plain (unkeyed) SHA-256 — it detects accidental/partial drift
  (docstrings corrected to say exactly this), not a DB-write forger. Needs an out-of-DB key decision (ADR).
- **[FOLLOW-UP] DB-level immutability** (trigger/constraint rejecting UPDATE/DELETE of a non-DRAFT version's
  artefacts) — the model `save()` guard covers the ORM path but not raw `QuerySet.update()`/`bulk_update`.
- **[FOLLOW-UP] Real `--attest-host` transport** — implement `attest_broker_artefact` on the signed host executor +
  wire `_attest_executor()`. Until then `--attest-host` fails closed (not a silent no-op); without it, activation
  relies on consumption-time read-back verification. Finalized at Taurex v2 activation time.
- **[LOW] `.ps1` reparse-point check** on the preseed destination `config` dir (bytes are SHA-bound + fresh-runtime
  only, so low risk).
Fixed in-branch: sanitiser verdict bound to exact bytes (H1), activation artefact locking (M1), manifest covers
host_relpath/artefact_ref (M2), legacy re-stamp + strong-algo-required verification (M3, migration 0003),
server-ownership guard (M4), rollback gate parity (M5).

## ✅ RESOLVED (2026-09-28, PR C #427 CERTIFIED) — launcher console shell

*Was:* clicking "Open MT5" for a launcher-armed account (30/31/33/34/35/36) showed a black console window with
`LAUNCH-VERDICT reuse <id>` in front of MT5. *Root cause (PROVEN from the host artefact, RULE 11):* the deployed
`C:\GuvFX\launcher\guvfx_launch.exe` (built 2026-08-24, `CE209728…`) was PE **subsystem 3=CONSOLE**; the repo
source had been the windowless `/target:winexe` + Event-Log design since commit `180538f` but the host binary was
never rebuilt. Account 25 was never affected (RemoteApp → its own terminal64 directly). *Fix (merged `6ded665`,
host-installed + certified):* rebuilt the same source GUI-subsystem (installed `C1A97266…`, **subsystem 2=GUI**);
re-pinned manifest + AppLocker (added exact-hash rule `GuvFX-NativeLauncher-GUI` `0x2D8A2893…`, old kept for
rollback); re-asserted ACL; added a `subsystem_is_gui` fail-closed gate (`Verify-GuvfxNativeLauncher.ps1` +
`slot_preparation`) so a console launcher can never be re-certified. All 6 verify checks true for 35/36; negative
tests pass; **Sponsor human visual acceptance PASS on 35 (Pepperstone) and 36 (Taurex)** — MT5 opens with no
shell. Rollback artefacts in `C:\GuvFX\launcher\_rollback_prc\`. *Residual note:* on a currently-held pre-fix
session the old console persists until the session is fully closed and reopened (verified with the Sponsor);
fresh launches are windowless immediately.

## 🔴 SECURITY (recorded 2026-09-28) — prod DB / Django SECRET_KEY / GUAC secrets exposed to a session transcript

*What:* running `docker compose config` in `/home/ubuntu/guvfx-prod` inlines the stack `.env` and printed the DB
password, `DJANGO_SECRET_KEY`, and GUAC admin/db/mt5 secrets into an assistant session transcript. *Impact:* these
values must be treated as compromised. *Workaround / rule:* never run `docker compose config` (or any full env dump)
in that stack; use targeted `docker inspect --format` / service-scoped queries. *Fix (out of scope here; scheduled):*
rotate DB + Django `SECRET_KEY` + GUAC secrets in a maintenance window (see the DB-rotation plan; ~9 consumers).
Extends the earlier note to rotate the DB password (also previously leaked).

## 🟡 P2 EXECUTION (recorded 2026-09-25, B1.2) — hosted breakeven / TP-protection MODIFY never enqueues

*What:* `execution/breakeven.py::_enqueue_modify` resolves the Windows identity via `_windows_username`
(mt5_instance-only). Hosted Provider-B accounts (support@ id25, beta id33, Brian id30, Patrick id31) have
`mt5_instance=None`, so it returns None and no `MODIFY_POSITION` job is ever created. Confirmed empirically:
these accounts have zero MODIFY/CLOSE ExecutionJobs. *Impact:* the breakeven / TP2-lock SL-advance ladder
cannot fire for hosted accounts (their orders still carry SL/TP at open, so it is a **functional** protection
gap, NOT a safety gap — a job never created cannot hit the wrong account). *Fix (out of B1.2 scope; touches
the money path → Amber):* resolve the hosted Windows identity via the same authoritative `AccountProvisioning`
source the identity pin uses (a hosted-aware `_sync_windows_username` already exists but is deliberately not
used by the MODIFY path). Tracked as a spawned follow-up task.

## 🔵 P3 DOC DRIFT (recorded 2026-09-25, B1.2) — `execution/order_transport.py` docstring says Customer Zero is non-hosted

*What:* the `resolve_order_transport` docstring (lines ~68-70) states "Customer Zero / Provider A unaffected …
byte-identical to the pre-seam path", implying CZ classifies non-hosted. The production DB shows CZ (acct 1) is
`readiness_provider=persistent_workspace` / `is_hosted_workspace_account=True`, so CZ actually routes down the
HOSTED branch. *Impact:* none today — CZ has a **READY** per-tenant `HostedExecutionEndpoint` on its node, so a
CZ order resolves `order_transport_node_ok` to CZ's own pin-enforcing bridge (never the global bridge), and CZ
is AUTO_SHADOW so no real order dispatches anyway. It is stale documentation, not a behavioural bug. *Fix (out
of scope):* correct the docstring; before ever promoting CZ from AUTO_SHADOW to real orders, re-confirm its
endpoint READY state + identity pin (both currently hold).

## 🔵 P3 OPERATIONAL (recorded 2026-09-25, B1.2) — `guvfx-mt5-trade-ingest-worker` image is ~5 weeks behind backend

*What:* the container `guvfx-mt5-trade-ingest-worker` runs an image started 2026-08-19; the backend runs
`df33826b` (2026-09-25). The node2-order worker shares the same Aug-19 image. Backend trade-ingestion changes
since Aug 19 (incl. the B1.2 `DEAL_ENTRY_INOUT` quarantine merged in PR #405) are NOT live in the worker.
*Impact:* the merged INOUT quarantine is dormant on the current all-hedging estate anyway, so no functional
effect today; but it means worker-side hardening cannot be deployed without a large, unreviewed version jump.
*Fix (out of scope; Amber/Red — Nuno-gated):* controlled worker rebuild+recreate to the current backend image
with a rollback tag + post-recreate ingest validation. Tracked as a spawned follow-up task.

## 🔵 P3 DOC DRIFT (recorded 2026-09-24) — `DEPLOY_ISOLATED.md` Phase-4 `docker run` omits `bridge-agent.env`

*What:* `deploy/wayond-listener/DEPLOY_ISOLATED.md` (a 2026-07-05 artefact) documents starting the listener with a
bare `docker run` whose `--env-file` set does NOT include `bridge-agent.env`, so it would lack
`GUVFX_WINDOWS_AGENT_TOKEN`. *Impact:* if followed, the auto-router `order_check` returns HTTP 401 →
`margin_unverifiable` → fail-closed → no PLACE_ORDER (silent). *Status:* the **canonical** deploy path is now the
compose overlay in `RUNBOOK.md` (loads `wayond-listener.env` + `bridge-agent.env` via `env_file`, with a
`--project-directory` pin and a presence-only pre-recreate config gate proving the token + 5 functional keys). The
overlay + its key contract are CI-enforced (`backend/execution/tests_wayond_listener_deploy.py`). *Fix (out of
current scope):* reconcile or retire the `DEPLOY_ISOLATED.md` Phase-4 `docker run` block to match the compose path.

## 🔵 P3 OPERATIONAL (recorded 2026-09-24) — ownership sweep will not auto-attribute trades ingested during a `>window` monitor-chain outage

*What:* the forward-safe ownership sweep (`sweep_trade_ownership`) only attributes trades whose `Trade.created_at`
is within `STRATEGY_OWNERSHIP_SWEEP_WINDOW_HOURS` (default 72h). If the monitor-chain is down longer than the window
while trades keep ingesting, those trades age out of the window and are not auto-stamped. *Impact:* rare; a few
`strategy_assignment=NULL` rows (attribution only — no money-path effect). This is the **intended** governance
trade-off (the window is what prevents an implicit unbounded historical backfill). *Workaround:* run the explicit
`backfill_execution_ownership` command (dry-run first, then `--commit`) to stamp the gap, or raise the window via
`STRATEGY_OWNERSHIP_SWEEP_WINDOW_HOURS` env for a known long outage (no deploy needed). Mitigated by the
`monitor_chain` heartbeat alert (`reliability_tick`) that fires if the chain stops.


## 🔵 P2 OBSERVABILITY (recorded 2026-09-16) — daemon dispatch-time denials surface to the backend as generic `unknown_key_id`

*What:* the hosted host-executor daemon signs SUCCESS responses but returns validation/authorization denials as an
**unsigned** sanitised body — `200 {"outcome":"denied","reason_code":<code>}` (`deploy/hosted-executor/daemon.py`
`except HostProtocolError -> return 200, {...}`). The backend's `SignedHostExecutor._send`
(`backend/hosted_workspace/host_executor.py`) always runs `verify_hosted_response` first, which requires a signed
`key_id`; an unsigned denial has none, so verify raises `HostProtocolError("unknown_key_id")` and `_send` returns
`{"ok": False, "reason": "unknown_key_id"}` — **masking the real `reason_code`** (e.g. `params_not_allowed`,
`operation_not_allowed`). *Impact:* diagnostics only. The behaviour is **fail-closed and correct** (any daemon-side
rejection → `ok:false`, and provisioning consumers fall open to native discovery); it only appears in adversarial
negative tests, never on the server-derived-params happy path. It is **pre-existing**, not introduced by Broker
Catalogue V1. Surfaced during the catalogue PRESEED primitive certification (path-traversal negative returned
`unknown_key_id` instead of `params_not_allowed`; the confinement was proven separately at the dispatch layer).
*Priority:* **P2 (observability), not a fix in the current packet.* *Possible future fix (out of scope here):* have
the daemon sign denial responses too (or the backend inspect an `outcome:denied` shape before signature verify) so
the real `reason_code` reaches operators. Do NOT weaken response-signature verification to achieve this.

## 🟢 RESOLVED + DEPLOYED (2026-09-14) — armed AUTO_DEMO workspace could sit terminal-less (disarmed) for days

*Was:* when an ARMED hosted AUTO_DEMO tenant's MT5 `terminal64` exited (MetaTrader LiveUpdate, crash, or session
teardown), nothing relaunched it — `capability_recovery` only targets a CONNECTED-but-capability-stuck terminal so
it **cannot recover from zero**, and no watchdog watched terminal liveness. The terminal stayed down → observer got
no fresh canonical decision → `last_decision_at` stale → readiness `workspace_observation_stale` →
`hosted_execution_armed=False` → every PLACE_ORDER refused pre-dispatch, **silently**. support@ (acct25) was down
~24d, beta (acct33) ~11d. *Fixed (PR #399, deployed + armed):* `hosted_workspace/liveness_recovery.py` (DARK
`HOSTED_LIVENESS_RECOVERY_ENABLED`) relaunches an ARMED zero-terminal workspace via the certified RELAUNCH_TERMINAL
primitive (bounded/loop-safe; CZ+acct18 excluded; observer re-proves before re-arm; never arms/logs-in/orders), with
an operator `AlertEvent` (MT5_TERMINAL) on disarm and recovery. Both terminals were relaunched + re-armed under the
authorized bounded recovery; acct25 certified on a natural signal.

## 🟠 SHARP EDGE (partially fixed 2026-09-14) — per-tenant order bridge (:8802) was unsupervised

`Activate-GuvfxTenantBridge.ps1` staged the **node-only** `node2_bridge_watchdog.ps1` (hardcodes :8789, has NO
`param()` block so it ignores the `-Port 8802 -Task GuvFX_TenantBridge_<id>` args) as each tenant's watchdog —
so a dead per-tenant bridge was never restarted (acct33 :8802 down → PLACE_ORDER `agent_unreachable`). *Fixed in
Git (PR #399):* new port-targeted `deploy/node2-order-bridge/tenant_bridge_watchdog.ps1` + `Activate-GuvfxTenant
Bridge.ps1` repointed to it. *Applied on host for acct33* (watchdog task repointed; :8802 re-activated + healthy).
**Follow-up:** re-stage the shared bridge package + re-register the `Activate-GuvfxTenantBridge.ps1` contract SHA so
future per-tenant bridges pick up the correct watchdog.

## 🟢 RESOLVED + DEPLOYED (2026-08-31) — Trading Workspace "Broker account: Not yet" was a dead read-model field

*Was:* the Trading Workspace summary showed "Broker account: Not yet" for EVERY hosted customer even when
EXECUTION_READY + matched (e.g. the beta knew acct 62139344 / PepperstoneUK-Demo in Linked Accounts). Root cause:
the summary read `active_login_masked` -> `HostedMt5Workspace.currently_attached_login`, a field with **no
production writer anywhere** (only ever set in test helpers), so it is always "". **Fixed + deployed (PR #398, main
`3f429f8`):** the read model now derives the detected account from the authoritative write-once bound identity
(`account_number` + `broker_server.server_name`) gated on `proj_account_match=True`, exposing `active_login_masked`
+ new `active_server`. Live: beta ws20 -> `active_login_masked='***344'`, `active_server='PepperstoneUK-Demo'`.
Secondary latent occurrence remains (staff-only): `backend/hosted_workspace/read_model.py:51-59` masks the same dead
field — harmless (always empty) — a follow-up, not customer-facing.

**⚠ TWO PREPARED-BUT-NUNO-GATED items from this packet (do NOT self-approve):**
1. **Broker Catalogue promotion.** The Pepperstone `servers.dat` candidate (SHA `AFD6D65B43B5DF45...072C6B`, staged
   `C:\GuvFX\catalogue\candidates\pepperstone\...`) is registered as `ArtefactApproval id=1` PENDING. It is NOT
   approved (human gate); `APPROVALS_ENABLED` is DARK; A6 provisioning integration is NOT built. Until Nuno approves
   + A6 ships, Pepperstone tenants still do the ~5-min native discovery.
2. **Launcher windowless switch.** The GUI-subsystem binary (SHA `320F4311...`) is compiled + staged
   (`C:\GuvFX\_launcher_stage\`) but the live launcher (`C:\GuvFX\launcher\guvfx_launch.exe`, SHA `CE2097...94765`)
   is UNCHANGED. The switch re-mints a live AppLocker FileHashRule (Amber→Red) and the active beta uses this
   launcher, so it needs a gated interactive RDP single-instance + no-console cert first. Until then the customer
   still sees the console window on RemoteApp open.

## 🟢 RESOLVED + DEPLOYED (2026-08-27) — Telegram "still not connected" was a silent cross-user rejection

*Was:* a fresh-beta customer opened the Telegram deep link, pressed Start, and GuvFX still showed NOT CONNECTED.
**Root cause (proven, not frontend-only):** the Telegram chat used was already actively bound to ANOTHER GuvFX
account, so `redeem_connection_token` raised `TelegramChatAlreadyBound`; the webhook ACKs deterministic rejections
with HTTP 200 (the earlier deadlock fix), so the token stayed `consumed=None`, no binding was created, and the
browser received no signal — it polled forever. Prod evidence: webhook log `reason=chat_already_connected`; the beta
user's single token was unconsumed + expired; no binding row. Isolation was working correctly; the defect was the
**silent, unexplained failure** (PR #397, main `939eeeb`): the connect card now shows an actionable help message
after the poll window (expired link → reconnect; already linked to another account → disconnect there first), the
connect opens in a NEW tab (no self-navigation), and DARK operator telemetry records the rejection reason.

**⚠ STANDING OPERATIONAL CONSTRAINT (by design — do NOT "fix" by weakening isolation):** one Telegram chat binds to
at most one GuvFX customer (`cust_tg_one_active_chat` partial unique on `telegram_chat_id WHERE is_active`). The
Sponsor's personal Telegram (`NunoRAmaral`) is bound to **Customer Zero (user 2)**. To connect the same Telegram to
a *different* account, the old binding must first be disconnected (or the account owner uses a different Telegram).
"Moving" a chat from a **disconnected** (is_active=False) binding already works (no conflict); moving from an
**active** binding is intentionally refused. For a clean beta Telegram test, the Sponsor uses a different Telegram
account OR disconnects CZ's Telegram himself first. Never auto-disconnect a sacred tenant's binding.

## 🟢 MITIGATED + DEPLOYED (2026-08-27) — fresh-beta account-detection ~5-min cadence → bounded observation

*Was:* fresh-beta "Detecting your account" stuck >2 min because the `run_hosted_observations` cron was SERIAL over
all workspaces with an UNCAPPED `mt5.initialize` and two OBSERVE round-trips/ws; a busy first-run tenant timed out
the host observer, the ~5-min cycle overran the 60s cron, and subsequent ticks SKIPPED on the singleton lock.
**Fixed + deployed + armed (PRs #395/#396, main `4041f7d`, `HOSTED_BOUNDED_OBSERVATION_ENABLED=1`):** bounded,
tenant-isolated, de-duplicated concurrent observe cycle (one host round-trip drives canonical + delivery; pool
hard-capped ≤ Node-2 12); per-observe deadlines (HTTP 25s / host 18s / attach 8s); fast onboarding re-poll (≤~30s
detection); capability-recovery skips unconfirmed onboarding tenants (no false-relaunch). Live evidence: concurrent
3.52s wall vs 8.38s serial, `bounded: workers=8`, typed reasons incl. `observation_timeout`, `recovery:
relaunched=0`, `re-poll passes=2`. See STATUS/HANDOFF 2026-08-27.

**⚠ Residual (open):** the shortened host deadlines (18s host wait, 8s `mt5.initialize` attach) were **not
reproduced firing under a genuinely COLD first-run busy tenant** — TA32 is now warm (observe ≈3.5s). One natural
`observation_timeout` was captured, proving the typed-reason path, but a staged cold first-run (broker discovery +
MQL5 compile + symbol sync racing the 8s attach) was NOT run (would need a fresh provision; Sponsor-gated). If a
future first-run tenant's legitimate warm-up exceeds 8s, its FIRST observe would classify `observation_timeout` and
detection would wait for a later cycle (still ≤~30s via re-poll, not stuck) — acceptable, but the attach cap is
tunable via `GUVFX_OBSERVER_ATTACH_TIMEOUT_MS` if cold-start proves tighter. Also: the Detecting-slow frontend copy
is deployed but not visually confirmed in a live logged-in beta session.

## 🟢 RESOLVED + DEPLOYED (2026-08-26) — per-tenant LiveUpdate containment was ineffective; now closed

*Was:* the 2026-08-20 per-tenant LiveUpdate containment (`HOSTED_LIVEUPDATE_CONTAINMENT_ENABLED=1`) was proven
ineffective by **natural evidence** — a tenant MT5 6073 downloaded + applied build **6140** to
`%APPDATA%\MetaQuotes\Terminal\<hash>\liveupdate` and swapped its binaries on restart. Root cause: the containment
enumerated only the `Terminal\<hash>` per-instance staging dirs that **existed at provisioning**, but provisioning
runs **before first launch**, so none exist and `<hash>` (one-way hash of the install path) is unknowable in
advance; the update staged to an uncovered path. **Fixed (PR #392, main `54f9448`, host-script-only):** PRIMARY W^X
exe-immutability (tenant `Deny Write,Delete,ChangePermissions,TakeOwnership` on `terminal64/MetaEditor64/
metatester64.exe`, Read/Execute retained) blocks the binary **swap** regardless of staging path; SECONDARY parent-
`Terminal` container-inherited deny closes the per-hash staging gap. Interactive stale-build cert (non-admin, 11
min: no swap, staging=0, no UAC, MT5 usable) + RULE-11 positive control + 2270 tests. Deployed to
`C:\GuvFX\hosted\scripts`, daemon `verify_scripts` clean. **Effective for FUTURE tenants only** — existing tenants
(CZ/support@/Brian/Patrick) are **not** auto-migrated (see the migration recommendation in the session handoff).
Rollback: host `*.preLUCONTAIN.bak`. NB: this is the per-tenant **runtime** control; the separate Beta-Agent
**golden-image** LiveUpdate drift (below, `C:\GuvFX\golden\newMT5`) is a different layer and remains open.

## 🔴 P0 PRODUCT POLICY (2026-08-20) — deployed customer pilot can still send trade-open notifications

The certified transport is live for the closed-beta pilot, but its deployed pre-policy revision observes and
projects newly created trades. Historical evidence includes three delivered Japanese trade-open messages.
This is no longer an accepted customer product behavior: customer Telegram is outcome/account-status only.

The focused implementation on `feat/customer-telegram-policy-preferences` removes the Trade observer and
reconciliation source and adds strict enqueue/delivery allow-lists. It is not deployed. There is no narrow
existing production switch for only trade-open events, and this packet did not authorize disabling the whole
pilot or mutating production. Workaround: do not broaden the pilot or rely on customer Telegram as
product-policy compliant. Required closure: merge, separately deploy with the additive migration, and prove
trade-open/raw/unknown delivery suppression on the deployed SHA. Historical pilot evidence must not be changed.

## 🟡 HISTORICAL BASELINE (2026-08-19) — pre-activation customer Telegram gate

This section records the pre-activation posture and is superseded by the current P0 above. The closed-beta
transport was subsequently activated; its transport certification remains valid, but its deployed trade-open
product behavior is now noncompliant. Do not use the historical DARK wording below as current production state.

The customer notification release candidate is implemented and verified but intentionally inert. No approved dedicated customer bot,
production bot token, webhook secret/registration, worker service activation, or completed pilot exists.
Initial alert thresholds are documented, but alert routing/retention still require an activation decision.
`CUSTOMER_TELEGRAM_NOTIFICATIONS_ENABLED` defaults false, and
an incomplete configuration returns unavailable/404 rather than falling back to provider or stakeholder Telegram
credentials. Both `CUSTOMER_TELEGRAM_NOTIFICATIONS_ENABLED` and
`CUSTOMER_TELEGRAM_WORKER_ENABLED` default false. The at-most-once worker deliberately leaves a post-send/DB-failure row in `PROCESSING` for operator
review instead of automatically retrying and risking a duplicate. Do not manually replay ambiguous rows. See
`docs/product/CUSTOMER_TELEGRAM_NOTIFICATIONS_POC.md`.
Durable TP/progress and aggregate final-outcome messages are implemented without modifying execution semantics;
the verified private-chat payload may contain only that owner's full MT5 account number. The production pilot is
`beta.guvfx01@gmail.com` (or another disposable acceptance customer) using an existing durable event—never
Customer Zero, WIMs, or a manufactured trade.
While DARK, Settings explicitly reports unavailability in EN/JA and has no actionable Connect control. A stopped
dedicated worker and absent heartbeat are expected. See the separately gated
[`PRODUCTION_ACTIVATION_RUNBOOK.md`](operations/customer-telegram/PRODUCTION_ACTIVATION_RUNBOOK.md).

## 🟢 RESOLVED + CERTIFIED (2026-08-17, AJ#6.4) — LiveUpdate-safe relaunch

The P0 below is **fixed and certified in production** by AJ#6.4 (`882bb37`). `Relaunch-GuvfxTerminal.ps1` applies
the certified Variant-A LiveUpdate containment (kill own updater + purge `%APPDATA%\MetaQuotes\WebInstall` +
`Terminal\<hash>\liveupdate` + Deny-write for the tenant SID) **before** relaunch, and accepts success only for
the canonical trading terminal (fail-closed). Host reality: the tenant is under **AppLocker deny-by-default**, so
containment runs **LocalSystem-inline** (the tenant cannot run PowerShell and cannot create a junction) with
defence-in-depth reparse-rejection. Three adversarial rounds; fixed a HIGH confused-deputy and a HIGH SACRED-gap
(account 18 now reserved: `_RESERVED_ACCOUNT_IDS=frozenset({1,18})`). **Certified on support@/account 24:** stuck
updater killed, staged build-6090 purged, real trading terminal restored → EXECUTION_READY / trade_allowed=True,
while unauthorised + unarmed (0 jobs/assignments/orders) through armed cycles; CZ Golden byte-identical; account
18 untouched. `HOSTED_CAPABILITY_RECOVERY_ENABLED` is **armed** (now LiveUpdate-safe). Residual accepted
constraint: MT5 portable singleton ⇒ close-before-relaunch ⇒ a *persistent* relaunch failure transiently downs a
CONNECTED terminal — fail-closed, bounded to one occurrence, self-recovering, retried once. See
`docs/operations/hosted-workspace/AJ64_LIVEUPDATE_SAFE_RELAUNCH.md`.

## ✅ CLOSED (2026-08-17) — AJ#6.3 Shape-3 relaunch was NOT LiveUpdate-safe — FIXED + CERTIFIED by AJ#6.4 (above)

`terminal_provisioning/windows/Relaunch-GuvfxTerminal.ps1` (host op `RELAUNCH_TERMINAL`, driven by
`hosted_workspace/capability_recovery.py`) gracefully closes the tenant's running `terminal64.exe`, then
relaunches `terminal64.exe /portable`. When the portable MT5 has a **pending MetaTrader LiveUpdate**, that
launch starts the **updater** (`...\liveupdate\terminal64.exe /update`), not the trading terminal — so the
recovery **closes a healthy, connected, algo-disabled terminal and does not bring it back**, regressing the
workspace to `terminal_not_running`. Proven live on support@/acct 24 (2026-08-17): terminal log shows
`Terminal exit code 0` → `LiveUpdate start ...\liveupdate\...\ /update` → updater exits; observer flips
`applied=1→0`. Loop-safety limited blast radius (freshness gate stopped further attempts; `rec_count` capped at
1). **Flag `HOSTED_CAPABILITY_RECOVERY_ENABLED` is now DARK** — do **not** re-arm until fixed. Repro: portable
MT5 with a pending LiveUpdate, then invoke Shape-3 recovery. Fix: detect/complete/contain LiveUpdate before
relaunch (prior art `apply_liveupdate_containment`); verify the reappeared process is the *trading* terminal
(cmd line has no `\liveupdate\` / `/update`) and reaches `trade_allowed=True` before reporting success; emit
`relaunch_hit_liveupdate` fail-closed otherwise. Full evidence:
`docs/operations/hosted-workspace/AJ63_SHAPE3_CERTIFICATION_RESULT.md`.

## 🟡 TEST FLAKE (found 2026-08-06) — `reliability.tests_operations_summary` fails within ~10 min after UTC midnight

`SignalExecutionBlockTests` (e.g. `test_stuck_pending_flips_all_accounted`, and the sibling tests indexing
`_signal_execution_block(...)["ti_signals"]`) back-date a plan by `now - 600s` and expect it inside today's
window. `_signal_execution_block` filters `created_at__gte=_today_start(now)` (UTC midnight), so when the test
runs between 00:00–00:10 UTC the back-dated plan falls into *yesterday*, the source is omitted, and indexing
`["ti_signals"]` raises `KeyError`. **Not a production bug** (the today-window is intentional) and unrelated to
the validation-agent hardening (that code isn't imported here). Repro: run near UTC midnight. Workaround: run
`make check` outside the 00:00–00:10 UTC window. Fix (spawned task): freeze time in the tests, or shrink the
back-date delta so it can't cross midnight.

## 🟡 PRE-EXISTING MIGRATION DRIFT (observed 2026-08-07) — `strategies` index-name rename not migrated

`manage.py makemigrations --check` reports pending changes in **`strategies`** (rename several
auto-generated indexes on `strategyruntimeevent` / `strategyruntimestate`, e.g.
`strategies_ev_assignm_key_sym` → `strategies__assignm_367366_idx`). Verified **pre-existing on pristine
`main`** (present with all local work stashed), i.e. the model `Meta.indexes` and the committed migrations
disagree on generated names. **Not a runtime bug** and **not** touched by the hosted-workspace work; `make
check` does not run `makemigrations --check`, so CI is unaffected. Left as-is (no drive-by). Fix when
`strategies` is next edited: run `makemigrations strategies` and commit the rename migration.

## 🟡 DEFERRED (2026-08-05) — Customer-journey product items NOT changed in the consolidation packet

Recorded from the journey review (`docs/product/beta-journey-consolidation.md` §5–7). These are product /
marketing decisions or larger refactors, deliberately left for a Sponsor-owned follow-up rather than changed
in the DARK consolidation:

- **Optimistic RUNNING vs strict `runtime_ready` divergence.** `account_status.rt_running` /
  `resolve_setup_stage` render "terminal available / ready" on `state==RUNNING` alone, while the marketplace
  (and the new readiness endpoint) use the strict `account_runtime_ready` predicate (RUNNING + fresh heartbeat
  + verification report). A RUNNING-but-stale runtime can read "ready" on the account page yet be blocked at
  arm. **Left optimistic on purpose** (tightening broke existing tests + strands the RUNNING-before-first-
  report window); the arm gate is the authority. Recommended follow-up: converge both surfaces on
  `account_runtime_ready`.
- **Seed strategy identity leaks** (`mp-010` name "Wayond WIM Strategy"; tags/authors Ali / ALTS / SCE / TBP /
  TC1). Customer-facing names need curation; `mp-010`'s name is coupled to the arm flow (it keys the created
  `Strategy`), so a rename needs a coordinated migration + Sponsor sign-off.
- **Marketplace — Timeframes rendered twice per card** (cosmetic). The Preview no-op button, the hardcoded
  "Preview metrics unavailable" strip, and the empty "Structure" category filter were **REMOVED 2026-08-05**
  (Sponsor-directed), and every blocked state now explains what's missing + the next action.
- **Navigation — partially closed 2026-08-05** (Sponsor-directed). DONE: the ordered "Get started" story
  (Broker Accounts → Marketplace → Live Trading), destination de-duplication, and the single "Broker Accounts"
  label/page-H1 alignment. Still open: no top-level Home/Dashboard entry; "Live Trading" page copy is demo-only
  but named as live; "Terminal Access" empty state has no CTA.
- **Onboarding gate**: email verification is genuine for every user (ADR-0021 retired the beta auto-flip); if
  SMTP is not configured for the pilot cohort a tester can be stranded. Environment/Sponsor decision.

## 🟠 ACTIVE (2026-08-01) — Customer Zero slot-2 orphan + deferred provisioning hardening

- **Orphaned slot-2 occupancy (Sponsor-gated cleanup).** After the CZ MATERIALISE incident the agent slot store
  has **slot 2 → CZ uuid `66972e0e-…`, generation 4, fully materialised** (`stage_copy COMPLETED`, markers
  valid), while the backend runtime/job are `FAILED` — a data-plane/control-plane divergence. It is contained
  (no process, no broker, no order) and **must be left untouched** until the cleanup authorisation. Reclaim =
  signed **STOP→TOMBSTONE→RELEASE** (never manual `slots.sqlite`/DB edits). Full read-only analysis + plan:
  `docs/POST_INCIDENT_CZ_MATERIALISE_TIMEOUT.md` §4–6.
- **Backend RELEASE driver + reclaim/recovery tooling — engineering-complete (ADR-0024), not deployed.** The
  missing `mgmt_client.release()` (→ agent `op_release`) + governed `reclaim_beta_runtime` (Phase 1) +
  `recover_beta_runtime` (Phase 2) commands are built on `feat/cz-orphan-reclaim-recovery` (dry-run by default,
  fail-closed, provisioner stays DARK). The **stale `win_mutations.precheck_cleanup` docstring** — it claims
  `no_runtime_handles` "can never hold", but the deployed Restart-Manager `open_handles` answers it — is a
  **doc-only agent follow-up**, deferred here to avoid manifest drift. (`reconcile_beta_provisioning` still only
  re-drives `NOT_PROVISIONED`, by design.)
- **Deferred agent `put`-inside-lock hardening (ADR-0023).** `mgmt_agent_core.handle` stores the idempotency
  result *after* releasing the runtime lock. The post-completion re-execution window is **benign today** (every
  `_MUTATING` op is internally idempotent), but a future non-idempotent op would reopen a real hazard. **Binding
  invariant until the put-inside-lock change ships (next agent re-stage): every `_MUTATING` agent op must be
  re-entrant/idempotent.**


## ✅ RESOLVED (2026-07-31) — orphaned PLANNED plans blocked Telegram trading (prod acct #1)

- **Symptom (was):** prod acct #1 (nuno.amaral@live.com) stopped opening Telegram trades from 2026-07-31 02:06 UTC
  (every signal `concurrent_limit_exceeded`); last pre-incident trade 2026-07-30 19:03.
- **Root cause:** `count_active` counts `PLANNED`-only plans; a promotion-rejected (e.g. `daily_drawdown_hit`)
  plan was left `PLANNED` forever → 10 orphans saturated the acct #1/XAUUSD concurrency gate (cap 10). Drawdown
  gate behaved correctly; the `PromotionRejected` lifecycle did not. NOT caused by CZ / ADR-0021 / Golden / Beta.
- **Fix + resolution:** PR #247 (`04c6656`) — Part A reclaim command, Part B transition-on-reject (`PLANNED→VOIDED`),
  Part C gated monitor-chain self-heal + saturation alert + ops metrics. **Deployed** (backend `d5461b63`, listener
  `731528ab`); the 10 orphans reclaimed (`count_active` 10→0); **live-proven** by signal 165 (real MT5 orders
  230672–230674 + Trades + breakeven). Post-incident review: `docs/PIR_ORPHANED_PLANNED_PLAN_CONCURRENCY_LEAK.md`.
- **Open follow-ups (separate tasks):** (1) regularise the out-of-Git wayond-listener launch path into compose;
  (2) review whether `MULTI_ACCOUNT_ROUTING_ENABLED=ON` in prod is intentional (docs/architecture review only).

## ⛔ BLOCKER — beta golden image drifted from its pinned digest (Phase-4 gate, 2026-07-30)

- **Symptom:** the on-disk beta golden at `C:\GuvFX\golden\newMT5` no longer matches its recorded pin.
  Authoritative tree digest (from `install_pool.ps1 -VerifyOnly`, and independently reproduced read-only) =
  `8a6480f40ce8340b3d65e6a106a21ab0d4bce0a18d9eb52ef75d9515a51c679b`; pinned
  `BETA_AGENT_GOLDEN_DIGEST` (`deploy/beta-agent/config.example.json:16`) =
  `3a7fa6638e9eb9a0989edcaaff5b0c9ec93b15a6c62b9ee9b5f5f420d6313f10`. The installer prints:
  *"a difference means the image changed — STOP."*
- **Root cause (mtime evidence):** `metatester64.exe` and `MetaEditor64.exe` were modified **2026-07-27 11:54**
  (all other 582 files dated 07-23 staging). Two binaries changed in place; file count still 584, so structure
  and cleanliness (no broker creds/history/EA) still pass RULE-10 — only the digest drifted.
- **Corroborating concern:** a Windows firewall rule registers `C:\GuvFX\golden\newMT5\metatester64.exe` as the
  live "MetaTrader 5 Strategy Tester Agent" — evidence the golden's binaries have been launched/used, in tension
  with RULE-10 ("dedicated clean install, never runtime-used"). `terminal64.exe` itself is unchanged.
- **Impact:** a `MATERIALISE` would fail `source_digest_matches` and be BLOCKED. This gates Beta-Agent Phase 4.
- **Provenance verdict (2026-07-30, read-only investigation): RE-STAGE REQUIRED — do NOT re-pin.** The golden
  `terminal64.exe` (pid 5912) was launched **interactively via Explorer** on 2026-07-27 11:48 (no `/portable`,
  no broker login) and is still running; 6 min later **MT5 LiveUpdate replaced `metatester64.exe` +
  `MetaEditor64.exe` in place with build 5.0.0.6061** (terminal64 stayed 6036 → mixed-build tree). All three
  binaries are Authenticode-Valid MetaQuotes (genuine, not tampered), and the golden `metatester64.exe` is the
  registered live Strategy Tester Agent. So the image is used + shared + auto-updating — its digest is a moving
  target and cannot be pinned. Credential/history/config cleanliness is intact; dedication/immutability is not.
- **Remediation (gated host mutation, Red/Sponsor):** sever the golden from runtime/tester use (stop pid 5912,
  remove the Strategy-Tester-Agent firewall rule), then **re-stage a fresh dedicated never-launched golden** of
  a single pinned build (decision: 6061 recommended vs 6036), LiveUpdate denied, and re-pin
  `BETA_AGENT_GOLDEN_DIGEST` to the fresh digest. Full plan in the evidence file.
- **Evidence:** `evidence/beta-agent-phase3-cert/PHASE3_CERT_2026-07-30.md` +
  `evidence/beta-agent-phase3-cert/GOLDEN_PROVENANCE_2026-07-30.md`.
- **Related non-blocking hygiene:** residual pywin32 DLLs — see `docs/OPERATIONAL_EXCEPTIONS.md` (OE-1).

## ✅ RESOLVED — per-slot tasks are now ENABLED but TRIGGERLESS (on-demand model, ADR 0017, 2026-07-25)

*Was:* the per-slot tasks were registered install-only **Disabled** and nothing enabled them, so the native
`STOP`/`START` lifecycle failed at `precheck` with `task_definition_drift` (installed `enabled:false` vs approved
`enabled:true`). **Decision (Nuno):** the eight beta tasks are **ENABLED but TRIGGERLESS** at rest — on-demand
execution capabilities, not scheduled jobs (see [ADR 0017](ADRs/0017-beta-task-enabled-triggerless-on-demand.md)).
Enabled is not scheduled: with zero triggers nothing starts a task on its own; the only caller is a signed agent
request. The installer now registers the tasks enabled (no `Disable-ScheduledTask`), a credential-free
`install_pool.ps1 -EnableTasksOnly` migrates an already-provisioned pool, the runtime gate adds a **zero-triggers**
invariant, and both the VERIFY and enable paths assert **no non-service principal can Run a task** (RULE 11,
host-measured: the slot identity holds read-only `0x120089`, no run bit). No task write/modify right is granted to
the service or the slot identity.

## ⚠️ ADR-0016 launch wrapper: two host preconditions unproven off-host (2026-07-25)

The launch-time process-ACL grant (`slot_launch.ps1`) is code-complete and reviewed, but two properties can
only be established ON the host, as the slot identity, and MUST be checked before commissioning:
- **Constrained Language Mode (CLM).** If the host enforces PowerShell CLM for non-admin identities
  (AppLocker/WDAC), `Add-Type` (and reflection P/Invoke) are forbidden, so the wrapper's embedded C# cannot
  compile as `guvfx_b_slot<n>`. This is invisible to an admin-run test. Run the wrapper (or a minimal Add-Type
  probe) **as the slot identity**; if CLM blocks it, fall back to a hash-pinned precompiled exe (WinSW pin
  model). The wrapper already fails closed (Add-Type failure → non-zero, terminal64 never launched).
- **Object-owner == account SID.** Observe compares the process **object owner** SID to the slot identity SID;
  this equivalence holds only for a non-admin creator (`TokenOwner` defaults to `TokenUser`). Prove it with a
  host positive control before trusting a PRESENT; NEVER reuse for an admin identity or under a "Default owner
  = Administrators group" policy.
- **RULE 9:** the wrapper is a new PS artefact — `[Parser]::ParseFile` it under Windows PowerShell 5.1 (with a
  negative control) before first execution. The embedded C# is NOT validated by ParseFile; the wrapper's own
  interop self-test (GetKernelObjectSecurity on its own process) runs before it touches terminal64.

**Deferred hardening (documented, not shipped):** an agent-side runtime re-hash of the wrapper. Its residual
value is admin-vs-admin only (only an admin can write the admin-owned launcher), and it would require granting
the service Read on the launcher (it has none today). Install-time SHA-256 pin + admin-only ACL + a VERIFY
read-back (both `-Apply` and `-VerifyOnly`) are the shipped protections.

## ⚠️ Backend does not yet SEND RELEASE — a backend-driven deprovision tombstones without freeing (2026-07-24)

The agent supports RELEASE (ADR 0014, PR #200) and NEGOTIATE advertises it, but the backend's
`provisioner._drive_deprovision` still calls only `teardown` (→ TOMBSTONE). No backend path issues RELEASE, so
a *backend-driven* deprovision would tombstone the slot without advancing its generation or freeing it — after
`pool_size` teardowns the pool exhausts. **Scope:** this is the **CVM-Inc-5** increment ("disable + remove beta
runtime cleanly"). **No live impact today:** `BETA_RUNTIMES_ENABLED` is OFF and the beta deprovision path is
not exercised; the slot-1 lifecycle proof is driven agent-side (signed RELEASE), not via the backend flow.
**When wiring it:** the backend must map "RELEASE → `runtime_not_assigned` for a runtime it tombstoned" to
*already-released* (idempotent crash-window semantics — safe, fail-closed, never double-advances).

## ⚠️ RELEASE is a fail-closed co-deployed capability — re-stage the agent bundle before/with the backend (2026-07-24)

`mgmt_client.assert_compatible` requires the agent to advertise the **entire** `PROVISIONING_OPERATIONS` set
(`issubset`). Since RELEASE is now in that set, a backend that knows RELEASE will refuse the **whole** channel
(`unsupported_operations`) against an agent that does not advertise it. That is the safe direction, but it means
the agent bundle (RELEASE present, `manifest.supported_operations` includes it) must be re-staged **before or
with** any backend that expects it. A drift-guard test pins `manifest.supported_operations ==
PROVISIONING_OPERATIONS` so NEGOTIATE can never advertise an op the host's integrity manifest lacks.

## ⚠️ `secedit /export` into an existing file writes UTF-16 with **no BOM** (2026-07-23)

This produced a **false finding** in the B3P-2 install baseline that the programme then relied on. Any
future policy capture must avoid it.

```powershell
$tmp = [IO.Path]::GetTempFileName()          # <-- CREATES the file
secedit /export /areas USER_RIGHTS /cfg $tmp | Out-Null
Get-Content $tmp | Where-Object { $_ -match "^SeBatchLogonRight" }   # matches NOTHING, for any right
```

`GetTempFileName()` creates the file; `secedit` writing into an existing path omits the byte-order mark;
`Get-Content` has no BOM to detect, falls back to ANSI, and every line comes back NUL-interleaved. Exit code
is 0 and the file is non-empty, so nothing looks wrong. First bytes tell them apart — `5B 00 50 00` (no BOM)
versus `FF FE 5B 00`.

**Workaround:** export to a path that does **not** already exist, or read with
`[Text.Encoding]::Unicode.GetString([IO.File]::ReadAllBytes($p))`. Verify a positive control before
believing a negative result. Full write-up: `evidence/b3p2-install/baseline_2026-07-22.md`.

## ⚠️ Beta onboarding is NOT ready — keep external onboarding CLOSED (2026-07-20)

- The platform is **single-tenant**. 21 Critical + 14 High blockers (see `docs/BETA_ONBOARDING_V1_PROGRAMME.md`).
  External beta onboarding **must not be enabled** until the Phase-4 isolation gates pass (per-user terminal +
  per-account runtime isolation, user-scoped routing/sizing, user-scoped Guacamole/RemoteApp, no shared AUTO_DEMO
  routing ambiguity, no cross-tenant operational data, load + adversarial isolation tests, existing production
  unaffected).
- **It is safe today only because onboarding is hard-blocked** — email verification is required but the backend
  never sends a code. **Do NOT bypass email verification / unblock onboarding before per-user isolation exists** —
  doing so would arm dangerous paths against Nuno's live account (account-create could drive his terminal; the
  shared VNC desktop is write-enabled on his live MT5).
- Phase 0 hardening shipped so far (additive, onboarding stays closed): `_get_user_mt5_instance` is **fail-closed**
  (a no-lease user resolves to None, never a shared/other instance); reliability alerts/recommendations/trading-health
  are tenant-scoped for non-staff; global ops endpoints (health-matrix, recovery-attempts, recovery-status, and the
  circuit-reset mutation) are admin-only. Target architecture = Option A (Windows RDS/RemoteApp host pool), pending
  Nuno's cost approval before any procurement.
## api.guvfx.com 502 / login outage — watcher inherited backend's traefik route — FIXED (2026-07-17)

- **Symptom:** `guvfx.com/login` → "Failed to fetch" + browser CORS error on
  `https://api.guvfx.com/api/auth/cookie/csrf/` (`net::ERR_FAILED`). The real cause was a traefik **502**;
  the CORS message is a downstream symptom (a 502 error page carries no `Access-Control-Allow-Origin`).
- **Root cause:** `guvfx-tp-protection-watcher` `extends guvfx-backend`, so it **inherited the backend's
  traefik labels** — the `guvfx-api` router/service on `Host(api.guvfx.com)`. But the watcher runs
  `manage.py run_tp_protection_watcher` (no web server on :8000), so traefik registered it as a **second,
  dead server** for `guvfx-api` and load-balanced ~half of api.guvfx.com onto it → connection refused → 502.
- **Fix:** add `traefik.enable=false` to the watcher overlay (`deploy/tp-protection-watcher/
  docker-compose.tp-watcher.yml`), exactly like `guvfx-mt5-trade-ingest-worker` /
  `guvfx-mt5-shadow-worker` already do; recreate only the watcher. Verified: api.guvfx.com stable 200/400
  with CORS, 0 502s; watcher stays armed. PR #146.
- **LESSON — any service that `extends guvfx-backend` inherits ALL its traefik labels.** A non-web
  container (worker/watcher/one-shot) MUST set `traefik.enable=false`, or it silently becomes a dead
  backend for `guvfx-api` → intermittent 502s. Check this on every new `extends guvfx-backend` service.
  (Also: restarting traefik makes it re-read all labels — it does NOT fix a duplicate-router
  misconfiguration, it re-applies it.)

## Chronic `VALIDATE_WORKER` heartbeat flap — Windows-side, NOT caused by backend deploys (2026-07-16)

- **Chronic `VALIDATE_WORKER` heartbeat flap (WARN, dedup `VALIDATE_WORKER:0:0`)** — the Windows-side
  MT5 validate worker/EA intermittently stops posting its heartbeat (observed `age_s` ~342s vs 60s
  expected), raising a WARN that **auto-resolves** when it resumes. On 2026-07-16 it opened/resolved
  ~5× (alerts 36/38/40/41) on a ~1–2h cadence; 42 re-opened at 14:20 near an unrelated backend recreate.
  It is **not** caused by backend deploys (a ~6s backend blip cannot produce a multi-minute heartbeat
  gap) and is orthogonal to signal execution / TP protection / notifications (all green during the flap).
  Root fix is on the Windows validate EA (one of the known "2/11 healthchecks" gaps), not the backend.

## Worker claim priority is MODIFY > CLOSE > PLACE > SYNC (packet lists PLACE before CLOSE) (2026-07-16)

- The ingest worker's single prioritized claim order (running code) is
  `MODIFY_POSITION, CLOSE_TRADE, PLACE_ORDER, PLACE_TEST_ORDER, SYNC_POSITIONS`. The
  TI-SIGNAL-EXECUTION-VALIDATION packet text expected `MODIFY, PLACE, CLOSE, SYNC`. The two **hard
  invariants hold**: MODIFY is first (protection MODIFYs are never starved) and SYNC is last (bookkeeping
  never blocks execution). Only the middle CLOSE-vs-PLACE order differs. CLOSE-before-PLACE (exit an
  existing position before entering a new one) is arguably the *safer* default, so it was **left unchanged**
  rather than silently reordering a live execution path. **Flagged for Nuno's decision** — reorder to match
  the packet, or ratify the current (safer) order.

## Plan-layer silent gaps are now alerted (stuck_promotion) (2026-07-16)

- `detect_stuck_promotions` (minute-chain `sweep_execution_health`) raises a deduped WARN
  (`stuck_promotion:plan:{id}`) when an auto_demo-source plan reaches PLANNED but gets NEITHER a PLACE_ORDER
  job NOR a PROMOTION_REJECTED reason within 300s — the plan-layer complement to the approval-layer
  `unplanned_tradeable_signal` alert. Normal `daily_drawdown_hit` rejections carry a PROMOTION_REJECTED audit
  and are excluded (0 false-positives, verified live). Alert-only, fail-open, auto-resolving. Tunable via
  `STUCK_PROMOTION_ALERT_SECONDS`.

## "MT5 bridge stall" was a self-inflicted 429 throttle storm — FIXED (2026-07-16)

- The intermittent stalls were the ingest worker **rate-limiting itself**: 5 `jobs/next/` calls per
  loop (~150/min) > the backend `user` throttle (100/min) → HTTP 429 → `claim_next_job` raised → the
  blanket `except` left the claimed job RUNNING (false "orphaned: worker gone") + tight-retried.
- FIXED: `next_job` prioritized `job_types` CSV → one claim/loop (~30/min); 429 → exponential backoff;
  idempotent jobs completed FAILED on error (never orphaned); `worker_throttle_storm` alert.
- Residual (documented, not a defect): the worker is still **single-threaded**, so a genuinely *hung*
  (not errored) agent call blocks the next claim for up to the ~15s HTTP timeout. Evidence shows this
  is bounded and protection MODIFYs still get through; a dedicated SYNC lane was NOT warranted by the
  evidence. The `agent_get` snapshot timeout is 15s; the be_sync lease is 60s.

## Protection latency is now durably instrumented; broker floor is the irreducible part (2026-07-16)

- `execution/protection_latency.py` + `Trade.close_ingested_at` give per-plan/leg segment latencies
  (A–H) from durable data; `/operations.tp_protection` surfaces them + the broker soft-deferral floor
  + an SLA status. **Missing datapoints show UNKNOWN, never zero.**
- Two broker-anchored segments (A broker-close→ingestion, H broker-close→verified) depend on the
  **assumed +3h broker offset** (`BROKER_UTC_OFFSET_HOURS`, **unverified** until the timezone probe);
  the offset-independent ingestion→verified segment is authoritative regardless.
- The broker stops/freeze soft-deferral (`sl_within_stops_level`) is the **irreducible** latency floor
  (empirical TP2_LOCKED ~243 s); it is correctly soft-deferred + retried, never clamped, never counted
  as a hard failure. Reducible system latency (cadence + ingestion stall) is what the watcher + short
  lease address.
- **SOAK-IN-PROGRESS:** aggregate 24/48/72h latency accrues on natural trades — no trade forced.

## TP2_LOCKED is now broker-PROVEN; residual latency has two floors (2026-07-16)

- **First natural TP2_LOCKED broker proof:** plan 33 leg 3, job **#405** verified SL 4028.92→4025.30
  (the TP2 price); leg 3 then closed at 4025.30 (+$144.80). The ladder is correct.
- The **adaptive watcher** cuts the *cadence* floor (~1 min → ~1 s in-window) and the **short
  protection-sync lease** cuts the *ingestion-stall* floor (~6 min → ~1 min). The **broker
  stops/freeze band** (`sl_within_stops_level`) remains an **irreducible** floor — a TP2-price SL
  sits inside the band until price moves off it (was ~4 min for plan 33); this is soft-deferred and
  retried, never clamped/forced.
- Intermittent **MT5 bridge/SYNC stalls** (SYNC #392/#406 ran 358/359s; PLACE_ORDER #386 354s) are
  the underlying cause of the ingestion stall. The short lease + watcher reclaim BOUND the impact and
  a deduped alert (`protection_sync_stall`) now surfaces it, but the bridge-side hang itself is a
  separate item worth diagnosing if it recurs.
- The watcher is deployed **dark** first (`TP_WATCHER_ENABLED=0`) then armed; the minute monitor
  chain remains the fallback, so disarming loses nothing.

## Daily-drawdown circuit-breaker re-scaled to $2,000 (2026-07-16)

- `RISK_MAX_DAILY_DRAWDOWN_ABS` was unset in prod → the **$100 default**. At ti_signals' 1.20-lot
  sizing one stop-out ≈ $500, so the breaker halted the strategy after the first losing signal each
  UTC day (plans 28–31 on 07-16 were all `PROMOTION_REJECTED: daily_drawdown_hit` after plan 27
  realised −$502.80). **Nuno approved re-scaling to $2,000** (~4 losing signals). Set durably in
  `telegram.env` (backend/worker) AND `wayond-listener.env` (promotion runs in the listener). The
  breaker is unchanged — only the threshold. NOTE the drawdown "day" uses **UTC** midnight while
  `Trade.close_time` is broker-server time (~UTC+3, stored as-if-UTC); this ~3h skew is a known,
  separate item (does not cause false blocks — a real intra-day loss still counts).

## TP2-always-wins — the ladder was unproven in prod until now (2026-07-16)

- The reported "leg 3 at breakeven after TP2" (plan 24) actually ran on the **pre-#131 breakeven-only
  code** (jobs 179/180 have `stage=None`); the incremental ladder merged ~70 min later. The new
  ladder is now proven by deterministic tests and hardened with `_supersede_pending_breakeven` (a
  still-PENDING breakeven is retired the moment a leg locks TP2). Residual physical floor: if TP1 and
  TP2 close in **different** sync cycles and price reverses within that ~60s window, leg 3 can still
  close at a breakeven SL before the TP2 lock lands — inherent to a poll-based ladder; the bridge
  refuse-widen backstop guarantees the *steady-state* SL is always the TP2 lock. Broker evidence of a
  TP2_LOCKED modify is still **EVIDENCE-PENDING** (awaits the first natural eligible close).

## TP incremental protection — armed but broker evidence still EVIDENCE-PENDING (2026-07-16)

- The ladder (`INITIAL→BREAKEVEN→TP2_LOCKED`) is DEPLOYED + ARMED for ti_signals (BREAKEVEN_ENABLED=1,
  incremental_protection_enabled=True), Wayond unchanged. Only the 2 old MODIFY jobs exist (179/180
  from plan #24); **no new eligible plan has closed TP1 since deploy**, so the two headline broker
  proofs (TP1→remaining SL at entry; TP2→TP3 SL at the TP2 price) remain **EVIDENCE-PENDING**. Not
  forced. Auto-captured on the first natural eligible close.

## Orphaned RUNNING PLACE_ORDER is reconciled, not re-run (2026-07-16)

- A worker recycle can strand a `PLACE_ORDER` job `RUNNING` with an expired lease. It is **never
  re-enqueued** (a place-order is not idempotent — re-running risks a duplicate broker order).
  `execution_health.reconcile_orphaned_place_orders` reconciles it against the broker: leg Trade
  exists → mark the job SUCCESS with the ticket; no trade → a deduped WARN `orphaned_place_order:job:{id}`
  for an operator (verify on the broker and place manually if genuinely absent). Surfaced on
  `/operations` as `execution_jobs.place_order.orphaned_running`.

## Soak-cron log directory is root-owned (2026-07-16, worked around)

- `/var/log/guvfx` is `root:root 755`, so the ubuntu-user hourly crons can only append to
  **pre-created** ubuntu-owned log files, not create new ones. The soak cron silently produced no
  snapshots for hours because `soak_report.log` did not exist (its `>>` redirect failed before the
  command ran). Worked around by pre-creating the file (`sudo touch + chown ubuntu:ubuntu`). Any NEW
  cron that writes a new log file under `/var/log/guvfx` must have its log pre-created the same way
  (or the dir made group-writable).

## Deploy parity: rebuild the wayond-listener on planning/model/migration changes (2026-07-15)

- The **`guvfx-wayond-listener`** is a SEPARATE container/image (backend image **+ telethon**, built via
  `deploy/wayond-listener/Dockerfile --build-arg BACKEND_IMAGE=<backend image>`). It runs the
  **synchronous auto-routing + planning + leg-creation** on signal acquisition — so it executes
  `auto_router` + `signal_planning` + the `execution.models` ORM.
- **A migration that adds a NOT-NULL column WITHOUT a DB-level default breaks it** if the backend
  migrates before the listener image is rebuilt: Django drops the DB default after back-fill, so a
  listener running a model that predates the column INSERTs without it → NOT-NULL violation. This
  caused the TI non-execution incident. **Always** (a) give new NOT-NULL columns a DB-level default,
  AND (b) rebuild the listener whenever backend planning/routing/models change.
- **Gotcha:** tagging the plain backend image as `guvfx-wayond-listener:latest` CRASHES the listener
  (`CommandError: Telethon not installed`) — it needs the telethon layer. Build it via the listener
  Dockerfile. Recreate: `docker run -d --name guvfx-wayond-listener --network guvfx-prod_default
  --restart unless-stopped --env-file /home/ubuntu/guvfx-prod/wayond-listener.env
  guvfx-wayond-listener:latest python manage.py run_wayond_listener --live --health-file /tmp/wayond_health`.

## Two pre-existing CRITICAL alerts remain OPEN (reliability core dormant) (2026-07-15)

- `RECOVERY_CIRCUIT:global` (stale, first seen **2026-07-07**) and `EXECUTION_PIPELINE:0:0`
  (first seen **2026-07-15 14:29**, before the TI-non-execution deploy). Neither is caused by that
  deploy. They stay OPEN because the reliability-core supervisor is dormant
  (`RELIABILITY_CORE_ENABLED=false`) so nothing auto-resolves them. Operator (PM) action to
  ack/clear + decide on enabling the core.

## Provider trade-management commands — deployed DARK, arming is Nuno-gated (2026-07-15)

- WS-E (PR #128) is **deployed but inert**. Follow-up commands are RECORDED (`ProviderCommand` rows,
  always-on, harmless) but NOT acted on. **Arming = Red**: set `PROVIDER_COMMANDS_ENABLED=1` AND
  `SignalSourceConfig(source="ti_signals").command_engine_enabled=True`. It is a new execution path
  that can close/cancel live (demo) positions from parsed Telegram; MODIFY/CLOSE are by design NOT
  kill-switch-blocked (risk-reducing), so the ONLY stops are those two gates + the demo-only bridge.
  Arm only in a controlled window under Nuno, with Wayond untouched (source-isolated).
- Residual NIT (bridge-backstopped, not a live risk): a MOVE_SL_PRICE judged against `plan.stop_loss`
  can enqueue a widen vs an already-engine-moved SL; the bridge `would_increase_risk` re-read refuses
  it (job FAILs), so no risk reaches the broker — but the command may read APPLIED. Documented.
- Deliberate safe-direction loss: "cancel it" / "ignore it" no longer classify as CANCEL ("ignore" is
  bidirectional). Unambiguous "cancel/void/disregard <noun>" still cancels.

## Incremental TP-protection ladder — armed, natural broker evidence pending (2026-07-15)

- The auto-breakeven step is now the full **incremental TP-protection ladder**
  (`INITIAL → BREAKEVEN → TP2_LOCKED`, monotonic, per-source). It is ARMED
  (`BREAKEVEN_ENABLED=1`) and TP2-lock is enabled for `ti_signals` only
  (`SignalSourceConfig.incremental_protection_enabled=True`); **Wayond stays at state-1 breakeven**
  (flag OFF, behaviour unchanged). Broker evidence (a `MODIFY_POSITION` `result.verified_sl` for each
  of the BREAKEVEN and TP2_LOCKED stages) is captured automatically on the first natural eligible
  plan — NOT forced. Until a natural TP1/TP2 close occurs the two headline claims read
  EVIDENCE-PENDING.
- **Broker stops/freeze-band deferral is expected, not a failure.** A TP2-lock SL equals the TP2
  price, which sits at live market right after TP2 closes; the bridge returns a `retryable`
  `sl_within_stops_level` and the sweep DEFERS (re-enqueues, no page) until price moves toward TP3.
  These show as `deferred_today` (not `failed_today`) on `/operations`; `breakeven[deferred=…]` in the
  monitor-chain log.

## Accepted risk — protection in-flight guard is not atomic (F4, 2026-07-15)

- `breakeven._protection_inflight` is a check-then-create, and `idempotency_key` is not a DB
  constraint. Two *concurrent* sweeps could both enqueue a MODIFY for the same (ticket, stage).
  **Why it is accepted:** the monitor chain is single-flight (one cron, sequential steps, ~sub-second
  sweep), and the bridge is idempotent — a duplicate modify hits the eps "unchanged" no-op or the
  `would_increase_risk` refusal, so no double risk reaches the broker. If the chain is ever run
  concurrently, add a `unique` constraint or `select_for_update`.
- **Latent twin (not fixed — out of scope):** the CLOSE_TRADE benign-no-op completion in
  `mt5_trade_ingest_worker.py` uses the same `{"ok": True, …, **result}` spread order that clobbers
  `ok` (fixed for MODIFY in this packet). CLOSE_TRADE is the disabled provider-command path; the
  self-contradictory stored result is cosmetic there. Fix alongside the next provider-command change.

## Reliability core dormant + stale circuit breaker (2026-07-15)

- **`RELIABILITY_CORE_ENABLED=false` on prod** — the `reliability_tick` supervisor (continuous
  component-health evaluation, alert delivery, auto-recovery) is DORMANT. `ComponentHealth` /
  `operations-summary` are still aggregated on demand, and app code paths still create `AlertEvent`s
  directly (e.g. auto-breakeven failure, undelivered-WIN), but there is **no continuous health/alert
  tick**. Enabling it turns on automated recovery actions — a deliberate Amber/Red decision (Nuno/PM),
  not flipped in this packet.
- **Stale `Recovery circuit breaker tripped` alert (CRITICAL, dedup `RECOVERY_CIRCUIT:global`)** —
  open since ~2026-07-07 ("5 recovery actions in 900s exceeded threshold; auto-recovery suppressed
  pending manual reset"). While the reliability core is dormant this is functionally inert, but it is
  why orphaned jobs were never auto-reclaimed. Needs a deliberate operator **manual reset** (not done
  here — PM owns lifecycle).
- **Orphaned RUNNING SYNC on worker recreate** — `docker compose up --force-recreate` on the ingest
  worker orphans any in-flight `SYNC_POSITIONS` job (RUNNING, lease expires, never completes); with
  auto-recovery suppressed these accumulate and read as `EXECUTION_PIPELINE DEGRADED`. Harmless to
  function (SYNC is idempotent; new SYNCs run), but should be cleaned. **Workaround:** force-fail
  lease-expired RUNNING SYNC jobs (`status=FAILED`). Cleared 6 such orphans on 2026-07-15.
- **Broker health `MT5_BROKER`/`MT5_TERMINAL` = UNKNOWN** and `latest_trade_age_s` negative — the
  UNKNOWN follows from the dormant core (no terminal probe); the negative age is the known broker-
  server-timezone offset (bar/deal times are broker-server time, ~2h ahead — see data-acquisition tz).

## Auto-breakeven — broker evidence pending first TP1 close (2026-07-15)

- Auto-breakeven (WS-B) is DEPLOYED + ARMED (`BREAKEVEN_ENABLED=1`). The pipeline is verified at the
  endpoint level (`/mt5/modify-position` returns `missing_fields` for a token'd probe → endpoint live)
  and by unit tests, but the **broker-side SL-move evidence** (`MODIFY_POSITION` job `result.verified_sl`)
  is captured only on the FIRST natural TP1 close — not force-tested (no stray demo orders, no premature
  live-position SL change). To watch: `MODIFY_POSITION` jobs + legs with `breakeven_applied_at` set, and
  the `breakeven[…]` counters in the monitor-chain log.

## Execution worker — shadow polling throttle (2026-07-01)

- **Fixed (EXEC-E2b-R1): unconditional shadow poll tripped the request throttle.**
  As shipped in E2b, `mt5_trade_ingest_worker` claimed four job types per loop
  (`PLACE_TEST_ORDER`, `PLACE_ORDER`, `PLACE_ORDER_SHADOW`, default sync). At the
  ~2 s loop cadence the fourth (shadow) claim pushed the poll rate to ~120/min,
  over the 100/min `GuvFXUserRateThrottle`, so the live worker looped on HTTP 429.
  Observed during the E2b-DEPLOY-D1 dry-run; mitigated then by reverting the worker
  script. **Fix:** the `PLACE_ORDER_SHADOW` claim is now opt-in behind the
  `MT5_SHADOW_WORKER` env flag (default OFF), so the normal worker keeps its
  pre-E2b 3-claim sequence. The next_job endpoint still independently requires
  `worker_permissions.shadow_worker`. Deployment of the dedicated shadow worker
  remains a separate, gated operational action.
- **Fixed (EXEC-E2b-R2): dedicated shadow worker is now shadow-only.**
  E2b-DEPLOY-D2 preflight found that with R1 a shadow worker (flag ON) still made
  the unconditional `PLACE_TEST_ORDER`/`PLACE_ORDER` claims, so run persistently
  alongside the live worker it could win a real order and route it to the live
  `order_send` path (→ real demo ticket), failing the D2 no-order gates. R2 makes
  `claim_worker_job()` branch: flag ON claims **only** `PLACE_ORDER_SHADOW` (no
  executable claims, no default sync — 1 claim/loop), so a shadow worker
  structurally cannot place an order; flag OFF is unchanged. Unblocks a re-run of
  the D2 persistent-shadow-worker deployment.

## Execution observability (2026-07-01)

- **`shadow_queue_depth` metric runs a COUNT per shadow claim.** `next_job` emits a
  `ExecutionJob.objects.filter(status=PENDING, job_type=PLACE_ORDER_SHADOW).count()`
  on every `PLACE_ORDER_SHADOW` claim (one extra query per claim, outside the atomic
  claim). It is fail-open, observational only (never consulted for an execution
  decision), gated to shadow claims, and cheap on the small shadow queue — fine for
  the pilot. If many shadow workers poll concurrently at scale, consider sampling the
  metric or moving it off the hot claim path. Not a behaviour/order risk.

## Backend migrations / tests (2026-06-29)

- **Pre-existing migration drift in `research` + `strategies`.** `manage.py
  makemigrations --check --dry-run` reports unmade migrations for
  `research.researchobservation` (id / quality_buckets field alters) and
  `strategies` (StrategyRuntimeEvent/State index renames). This predates EXEC-E1a
  (the `execution` app is clean) and was observed, not introduced. Out of scope to
  fix here; flag for a dedicated `chore:` migration-reconciliation packet.
- **Execution-app tests require PostgreSQL.** The trading apps carry Postgres-only
  RunSQL migrations, so the WIMS SQLite shim cannot run them. To run
  `execution`/`signal_intake` tests locally, point at a local Postgres `dev`
  database (a throwaway local fixture — never a real credential). CI already runs
  the full suite on Postgres.

## Programme / data-acquisition (2026-06-27)

- **Storage not provisioned — data workstream blocked.** `GUVFX_DATA_ROOT` /
  `GuvFXData` does not exist on the controller; GFX-PKT-006D-A2-P5 correctly stops
  at its storage gate. Resolved only by owner action GFX-PKT-006D-S1 (NAS creds).
- **Broker-server timezone — summer offset VERIFIED (UTC+3), winter re-probe pending.**
  GFX-PKT-006D-TZ-PROBE (2026-07-01, read-only) evidenced TradersWay-Demo server time
  = **UTC+3** (EEST) via a fresh EURUSD M1 bar vs NTP-synced UTC — see
  `docs/evidence/broker_timezone_evidence_v1.md`. **DST-dependent:** this is the
  summer offset only; likely UTC+2 in winter. Re-probe after the EU DST transition
  (late Oct 2026) for a year-round mapping. Downstream must READ the recorded offset,
  never hardcode; no winter entry exists yet, so do not rely on the mapping across a
  DST boundary.
- **2026-10-24 winter pre-check is PARTIAL / TIME-GATED.** Sponsor authority was
  granted and the strictly read-only controls passed: Tailnet/bridge reachable,
  unauthenticated request rejected with 401, authenticated M1 path returned three
  60-second bars, bridge healthy, and Windows clock NTP-synchronised. The market was
  closed and the EU DST transition had not yet occurred, so the bar was stale and
  no winter offset can be inferred. Bridge payloads also did not independently
  expose the current broker account identity. Complete after market open with a
  broker-truth TradersWay-Demo identity check; evidence is in
  `docs/evidence/broker_timezone_evidence_v2_pretransition.md`.
- **MT5 runtime is desktop-session dependent.** `initialize()` succeeds only with
  the autologon/kiosk console session present (H1 confirmed a single logoff is
  re-created by autologon within seconds). Headless/service-managed model unproven
  (ADR-DATA-017). A console logoff is a live-impacting action (it disrupts the MT5
  terminal + signal bridge until on-logon tasks restore them — R0 verified recovery).
- **Read-only MT5 boundary is design/test-enforced only.** `order_send`/`login`
  live in the same package surface as `copy_rates_range`; the prohibition currently
  rests on adapter design + tests, not a verified CI/network control (backlog item E).
- **Live Trading path not reconciled with the target architecture.** The GREEN
  *Trading* domain places real orders today; Blueprint doc 06 requires reconciling
  it before any execution-layer packet (backlog item G).

## Example
- **Tests fail: permission denied to create database**
  - Symptom: `permission denied to create database`
  - Likely cause: DB user lacks CREATE DATABASE privilege
  - Workaround: grant permission or configure tests to use an existing DB
  - Next step: document exact local DB roles and update RUNBOOK

- **`pyenv: python: command not found` when running `make check`**
  - Symptom: backend-test previously failed because `python` shim wasn’t configured.
  - Fix: Makefile now invokes `backend/.venv/bin/python` when available so manual activation isn’t needed.
  - Remaining requirement: ensure `backend/.venv` exists (e.g., `python -m venv backend/.venv` + install deps).

- **Backend tests blocked: PostgreSQL connection to 127.0.0.1:5432 is denied**
  - Symptom: `make check` fails during the Django test setup with `psycopg2.OperationalError: connection to server ... Operation not permitted`.
  - Likely cause: PostgreSQL server is not running locally or sandbox prevents TCP connections on 127.0.0.1:5432.
  - Workaround: Start PostgreSQL (or allow TCP access) so Django can hit the database before rerunning `make check`.
  - Next step: ensure the database is reachable and then rerun `make check`.

- **MT5 mouse unreliable via Guacamole**
  - Symptom: Mouse clicks inside the MT5 UI served at `https://guac.guvfx.com/guacamole/` sometimes stop working while keyboard controls remain usable; the pointer often wakes up after opening the File menu or reconnecting.
  - Reproduction: Launch Guacamole, start the MT5 desktop, wait for the Login dialog, and repeatedly click fields/buttons—mouse input intermittently freezes even though typing and tabbing succeed.
  - Workarounds tried: restarting `guacd`/Guacamole containers, reconnecting the Guacamole tunnel, reopening the Login dialog, and using keyboard navigation (`Tab`/`Enter`) when the mouse is dead.
  - Next steps: stream Guacamole and `guacd` logs during a failure, inspect x11vnc/VNC cursor mode or scaling options, monitor `mt5free-desktop` output, and consider switching VNC server flags or evaluating alternate remote protocols if hits persist.

- **MT5 Free Desktop quirks**
  - **MT5 Login popup appears on first run**
    - Cause: Broker credentials not yet saved.
    - Resolution: Log in once via XRDP and tick “Save password”.
  - **`Login failed for display 0` messages in logs**
    - Cause: XRDP initial handshake occurs before a proper Xorg display is allocated.
    - Impact: None as long as the session eventually starts.
  - **VNC (:99) does not show MT5**
    - Cause: MT5 intentionally bound to the XRDP display (e.g. `:10`); VNC is kept as a fallback desktop.
  - **Multiple Wine processes on rebuild**
    - Cause: Old wineserver instances still running during restart.
    - Resolution: `autostart-rdp.sh` calls `wineserver -k` to terminate stale processes.
- **MT5 mouse input unreliable via Guacamole**
  - Symptom: Mouse clicks inside the MT5 client (served via `https://guac.guvfx.com/guacamole/`) can stop responding even though keyboard navigation continues to work; clicks briefly resume after opening the File menu or restarting the Guacamole/`guacd` stack.
  - Reproduction: Open the Guacamole MT5 desktop, wait until the automation brings up the Login dialog, and try clicking fields/buttons—mouse focus sometimes disappears until a menu hotkey or toggle reactivates it.
  - Workarounds tried: restarting the `guacd`/Guacamole containers, recreating the `mt5free-desktop` service, resetting the VNC resolution and scaling, and relying on keyboard navigation to complete flows.
  - Next steps: stream Guacamole and `guacd` logs while the issue is happening, adjust x11vnc/VNC parameters (cursor mode, forcing hardware/software scaling), inspect window manager focus handling, and consider swapping to an alternate VNC/RDP backend if the current server cannot deliver reliable mouse events.

- **Resolved: pyenv `python` not found**
  - Status: Makefile runs backend tests via `backend/.venv/bin/python`, so `make check` works without activation.
  - Requirement: keep `backend/.venv` in place (see `docs/RUNBOOK.md` for setup steps).

- **`make check` backend tests**
  - Status: runs `backend/.venv/bin/python manage.py test`, so no manual activation is needed.
  - Remaining requirement: ensure `backend/.venv` exists (see `docs/RUNBOOK.md` for how to prepare it).

- **Resolved: Traefik stale backend routing causing intermittent 502 / auth failures (2026-03-17)**
  - Symptom: Intermittent 502 Bad Gateway from `api.guvfx.com`, browser login failure ("Failed to fetch"), CORS preflight failures — with no backend application errors.
  - Root cause: Traefik routing table retained a stale container IP alongside the valid one after container recreation. Requests randomly routed to the dead container.
  - Resolution: `docker compose down --remove-orphans && docker compose up -d` from `/home/ubuntu/guvfx-prod`.
  - Operational rule added to `docs/RUNBOOK.md`: if intermittent 502s occur with no backend errors, suspect stale Traefik routing and run the above command before investigating application-level issues.
  - Status: RESOLVED — no architecture or infrastructure changes required.

## 🟢 DEFERRED BY DESIGN (2026-08-08) — ADR-0034 Execution Engine: canonical EXECUTING + capstone consumer

Two intentional non-defects, recorded so the next reader does not mistake them for gaps:

1. **Canonical `EXECUTING` enum is not driven from the execution path.** The G12 completion records the
   EXECUTING lifecycle as durable provenance (`execution.HostedWorkspaceExecution`) + order-driven telemetry
   (`workspace.execution_started/finished`), but deliberately does NOT mutate
   `HostedMt5Workspace.canonical_state` to `EXECUTING`. Canonical state stays OBSERVATION-owned by the single
   M3c writer, so the M3c single-writer invariant, the observation-version staleness sequencing, and the
   certified readiness gate are untouched (the M3a manager already excludes EXECUTING from observation
   derivation). Driving the canonical enum (with its readiness single-flight coupling) is an ADR-level change,
   deferred — not a defect.
2. **The produce→claim→execute loop is intentionally open at the capstone.** Binding a workspace to a
   `TerminalNode` at provisioning + running a node-aware hosted worker (and the reconcile driver's live broker
   evidence source) are the execution-plane "make it real" step. The code is DARK-safe to build; **arming it
   requires explicit Sponsor authority and must never be armed on merge.** Until then a hosted mutation job is
   created + pinned but FAILS closed at the claim seam (`ER_ROUTE_MISSING`/`ER_WORKER_NOT_ENTITLED`) — safe.

## 🟡 POST-BETA ENGINEERING (2026-08-15) — broker-connectivity flag bypasses the Hosted Workspace /accounts adaptation

Identified by the "Hosted Workspace mental model" journey verification and recorded per Sponsor direction
(document only; **do NOT fix during Closed Beta**).

- **Coupling:** `frontend/src/app/(app)/accounts/page.tsx` gates the whole page with
  `if (brokerConnectivityEnabled()) return <BrokerAccountsContent/>;` **before** the hosted-vs-traditional
  detection inside `AccountsContent`. The context-aware Hosted Workspace status experience (the `hostedMode`
  machine + `HostedWorkspaceStatus`) lives only in the flag-OFF `AccountsContent` branch.
- **Impact if enabled:** turning `NEXT_PUBLIC_BROKER_CONNECTIVITY_ENABLED` ON renders `<BrokerAccountsContent/>`
  (the WP4 broker-connect-to-GuvFX journey) for **every** user, including Hosted Workspace customers — bypassing
  the hosted status page entirely and dropping hosted customers back into the traditional broker-link model.
- **Why it is not a beta defect:** the flag is OFF (DARK) throughout the Closed Beta, so the path is unreachable;
  the hosted adaptation is correct and fail-closed for all live beta journeys.
- **Post-beta remediation (deferred):** make `BrokerAccountsContent` itself hosted-aware (or move the hosted
  detection above the flag gate) so the Hosted Workspace experience survives enabling broker connectivity.
- **Status:** DOCUMENTED, POST-BETA — not fixed. A code comment marks the coupling at the gate site.
# EN/JA customer-surface parity (2026-08-18)

The P0 activation journey now has practical EN/JA parity and visual evidence. P1 customer routes remain
partially or wholly English: billing/subscription, profile/settings, analytics/charts, and residual account,
dashboard, strategy-detail, and Terminal Access management copy outside the hosted ready-state. A native
Japanese editorial pass and mobile-width visual certification also remain. Full scope and evidence are in
`docs/product/BETA_EN_JA_AUDIT_2026-08-18.md`.
# LIVE-copied position is not auto-managed (ADR-0057, recorded 2026-10-30)

- **What:** the governed LIVE copy capability implements **OPEN only**. LIVE follower close/modify/
  partial-close remain fail-closed (`follower_not_demo`) — GuvFX will NOT automatically close, move the SL/TP
  of, or partially close a copied LIVE position.
- **Impact:** a copied LIVE OPEN on the follower is left for the operator to manage. If the master closes,
  the follower position does NOT auto-close.
- **Why it is gated, not a defect:** the capability was deliberately scoped to a single bounded acceptance
  order — `max_orders=1`, `max_concurrent_positions=1` per authorization — so at most one small (0.01)
  unmanaged position can exist, and the acceptance runbook requires the operator to close it manually. An
  unprotected master position (no SL+TP) is additionally rejected, so a copied LIVE position always carries a
  stop.
- **Status:** DOCUMENTED, BY DESIGN for this increment. LIVE close/modify/partial-close under the same
  authorization + ownership checks is the revisit trigger in `docs/ADRs/0057-live-copier-exact-pair.md`.
- **Operational note:** `MT5_ALLOW_LIVE` reaches a follower runtime only after re-provision/attach; the PR
  does not touch the host. The DARK default (`COPIER_LIVE_EXECUTE_ENABLED` OFF, no authorization row) means
  the path is unreachable until the runbook's Sponsor-gated steps are run.

# Evidence factuality verifier limitations (recorded 2026-10-24)

- The authoring-time verifier proves that recorded files, checksums, tracked-file
  counts, and saved unittest summaries match an immutable commit. It does not
  execute manifest commands and does not prove semantic correctness of a test or
  document. Independent review remains required where the packet calls for it.
- Existing historical manifests remain schema/format checked in CI. They are not
  retroactively required to contain the optional `factuality` block, and current
  tree content is intentionally not compared with older point-in-time checksums.

# LIVE bridge integrator — host wiring now exists; lifecycle limitation stands (ADR-0049/0057, 2026-10-30)

- **Resolved gap:** the per-tenant LIVE bridge render/restart (ADR-0049 "future provisioning integrator") is now
  implemented and DARK — a signed, account-scoped `ACTIVATE_TENANT_BRIDGE_LIVE_AUTHORIZED` deploys the
  backend-rendered `MT5_ALLOW_LIVE=1` env to one tenant and restarts only its task; `RESTORE_TENANT_BRIDGE_EXECUTION_OFF`
  reverses it. No more manual `.bat` edit is required (that path was forbidden by RULE 1).
- **Standing limitation (unchanged):** LIVE close / modify / partial-close remain **unimplemented and
  fail-closed**. A copied LIVE OPEN is NOT auto-managed; the operator manually closes it. The one-order
  acceptance caps the exposure (`max_orders=1`, `max_concurrent_positions=1`, protected master order required).
- **Host-side real-parse caveat (RULE 9/11):** the two new `.ps1` are ASCII-only and off-host parse-gated in CI
  (`tests_host_primitive_runner.ParseGateTests`); the authoritative `ParseFile` runs host-side at daemon startup
  (`primitive_runner.verify_scripts`). They have not been executed on a Windows host (DARK; no deploy).
- **Enablement is multi-gate + Sponsor-RED per step** (arm flags, grant, `--commit`, then one manual master
  order) per `docs/MT5_COPIER_LIVE_EXACT_PAIR_RUNBOOK.md`.

- **Real-time latency (ADR-0094, resolved in design; enablement gated).** Before ADR-0094 the ONLY copy trigger
  was the ~2-min poll observer (the 2026-11-12 demo detected the master OPEN ~84s late). ADR-0094 adds the DARK
  `COPIER_IMMEDIATE_DISPATCH_ENABLED` synchronous trigger on the signed ingestion endpoint (target ≤1s, ceiling
  ≤2s source→submission). It is **default-OFF and repository-only**: not deployed, not armed; production still
  copies only on the slow observer until a separate Sponsor-gated deploy + enablement.
- **LIVE MODIFY/FULL-CLOSE — governed path now exists, but the follower read is gated.** The previous "LIVE
  close/modify unimplemented, operator closes manually" limitation is superseded by ADR-0083/0086 (producers +
  dispatcher) + ADR-0094 (the real-time trigger). The remaining blocker is that `reconcile` cannot link the
  follower ticket while the LIVE bridge refuses `/mt5/positions` (`account_not_demo`). ADR-0094 adds a
  **route-scoped, default-OFF** read authority (`COPIER_FOLLOWER_READONLY_POSITIONS_ENABLED` + an active
  authorization for that exact follower); **production enablement + backend recreate is a separate Sponsor-gated
  deploy packet**, so governed LIVE MODIFY/CLOSE is not yet effective in production and a copied LIVE OPEN still
  requires manual close there until that gate is passed. PARTIAL_CLOSE remains out of scope.
