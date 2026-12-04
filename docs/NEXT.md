# NEXT — Priorities (keep this list short)

## ★ STRATEGY LAB HTF PULLBACK — PART-50 CONSOLIDATED RECEIPT produced (gate OFF, read-only + fixtures); #50 binding CONFIRMED; destination + digests NOT verifiable from records; 2 Sponsor decisions surfaced (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 50; ADR-0149; `docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md`)
**DONE this packet (consolidation + adversarial verification; no state changed):** (1a) **#50 binding CONFIRMED** —
#50 bridge config (value-blind) pins login `…32` + `IS6Technologies-Live`, gate OFF; corroborated in-repo
(`SERVER_IDENTITY`/`BROKER_NATIVE_SYMBOL="XAUUSD.std"`/`bind_pilot_identity`). Part-49 viewer was a **sibling** account
(`…31`) → axis facts transfer as **server+symbol** properties; Part-49 caveat (1) closed; PM axis Amber unchanged.
(1b) **§7 calibration CORRECTED** — compare one in-window November candle's raw time to an **external dated UTC
reference for that same candle**; both interpretations + exact smallest M1 request + RULE-11 controls + pass criteria
recorded (gate stays OFF; no permission sought to enable). (2-B) **destination** `verified_from_records=false` — no
approved TIM destination recorded; mechanism verified; verifier **widened** the gap (`RawStore` synthetic-only, real
RAW writer out-of-repo; destination host + OS undecided — a **separate Linux runner** recommended, NOT the broker
server). (2-C) **digests** `verified_from_records=false` — operator-supplied, no cross-check; recomputed offline
(RULE-11, independently reproduced): contract `001ea4f5…`, validator-B(v0.4) `056fc014…`; production validator =
candidate B **by inference**, not a records match. (2-signer) **transfer + resume fixtures PASS** 22/0/0 (fixture-level,
disposable key). **Security finding:** two committed handoff docs carry the #50 login in cleartext (redacted/flagged,
not fixed). No live range read, rebuild, operational signing, pin-store write, or NAS publication; gate OFF; Part-45
batch UNUSED.

**ONE bounded next action (Nuno/Sponsor + operator — records cannot settle these):** (B) declare the capture-runner
**host + OS** (a dedicated Linux runner is recommended, distinct from the Windows MT5 bridge) and the sealed absolute
repo-external `GUVFX_DATA_ROOT`, and decide **same-as-`GuvFXData`-NAS vs a separate sealed root**; (C) declare the
authoritative bundle (validator = `sha256(tim_contracts_v0_4.py)`=B? ; is the v0.3-schema contract bundle authoritative
for v0.4, or author a v0.4 list?) + the **exact commit/tag** to pin. Axis residual A (PM Amber + operator's 3 acceptance
refs on a #50-window candle via §7) is separate and lower-risk. Gate stays OFF until a deliberate, separately-permissioned
operator enable.

## ★ STRATEGY LAB HTF PULLBACK — PART-49 PREFLIGHT RECEIPT produced (gate OFF, read-only + fixtures); live gold axis evidence GATHERED firsthand (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 49; `docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md`)
**DONE this packet (evidence collection + fixture preflight; no state changed):** produced ONE preflight receipt —
(1) **axis** raw-vs-normalized separated and confirmed: the deployed #50 range route returns RAW server-local epochs
(bridge adds no offset, makes no UTC claim); staging normalizes with a single −7200 subtraction
(`native_bridge_pages_to_utc_rows`), calendar-reconciled, fail-closed. All retained repo evidence is
TradersWay-Demo/EURUSD/M1/count-route → proves the mechanism only (RULE 11), NOT the #50 gold axis. (2) **runner +
destination** identified; merged `run_tim_is6_50_native_pilot` executes at `03b25f2d` (imports resolve, wired;
fixtures 22/0/0); destination = `--dest-root`→`GUVFX_DATA_ROOT` (fail-closed absolute+repo-external), production value
still UNDECLARED; no prior `guvfx.nas_admission.v1` release (writer↔reader reconciles structurally). (3) **bundle
digests** = operator-supplied run-time inputs, not pinned; surfaced a NEW v0.3/v0.4 authoritative-bundle ambiguity.
(4) **signer** `GuvFX_TimBatchSigner` Ready; transfer + resume fixtures pass; real `wf_sign.ps1` handoff not yet
host-installed. (5) **scoped pin** fixture-verified (NOT installed). (6) ONE docstring wording correction proposed
(`map_source_open_to_event_start_utc`; behaviour correct). No live range read, image rebuild, operational signing,
pin-store write, or NAS publication; gate OFF.

**UPDATE (same day) — gold-axis inspection DONE.** Nuno authenticated and authorized the read-only, value-blind
terminal inspection (agent entered no credentials). Axis facts on `IS6Technologies-Live`/`XAUUSD.std` recorded:
D1 boundary 00:00 server (`d1_boundary_local_min=0`), H4 00/04/08/12/16/20, M15 :00/:15/:30/:45, UTC anchor +2
(`docs/evidence/broker_timezone_evidence_v3_is6live_xauusd_terminal.md`; 3-refuter CONFIRMED). **Caveat:** the viewer
bound to a *different* IS6Technologies-Live account, not #50 — facts transfer as server-wide properties; the PM axis
Amber is NOT adjudicated.

**ONE bounded next action (Nuno/Sponsor + operator):** (A) operator confirms #50's `IS6Technologies-Live`/`XAUUSD.std`
binding and formally asserts the three acceptance refs from the new evidence record, and PM adjudicates the axis Amber;
(B) declare the sealed `GUVFX_DATA_ROOT` (host + absolute path); (C) declare the authoritative contract/validator
bundle (v0.3 vs v0.4). Those three close Part-48 Blockers A/B/C.

## ★ STRATEGY LAB HTF PULLBACK — #752 MERGED (authorized); LIVE PILOT FAILS CLOSED on unmet preconditions — NO broker read (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 48; ADR-0149 Part-48 addendum)
**DONE this packet:** #752 merged to `main` at `03b25f2d` (branch preserved; reconciled `42a4cc6d`, 5/5 checks green;
post-merge CI success). Verified gate-off preconditions firsthand: bridge hash matches the Part-45 receipt; bridge
Running / `:8807` up / watchdog Ready / gate disabled / `:8788` untouched; managed signer Ready + approved operational
key active. **No gate enabled, NO broker read, nothing signed/admitted, pin NOT installed.**

**Why the live pilot stopped (fail closed; Part 48 accepts insufficient evidence):** three preconditions cannot be met
with real evidence and must not be fabricated — (A) the step-1 operator acceptance evidence (`utc_axis_anchor` /
`d1_server_day_boundary`+minute / `native_grid_alignment`) is unrecorded and is the human axis-safety control (the
`utc_axis_anchor` true-UTC claim rests on the PM-owned Amber axis finding); (B) the production `GUVFX_DATA_ROOT`
destination is UNVERIFIED/UNDECLARED; (C) the contract/validator bundle digests are unresolved.

**ONE bounded next action (PM/Sponsor + authorized operator):** resolve the axis Amber and record the three step-1
#50-native acceptance-evidence refs + the evidenced D1 server-day boundary minute, **and** declare the sealed
repo-external `GUVFX_DATA_ROOT` (host + path) with its contract/validator bundle digests. With those in hand the
authorized operator enables the #50 gate via `set_range_gate_env.ps1 … -Action enable` + `GuvFX_TenantBridge_50`
restart (confirm OFF→403 / out-of-scope→400 first), installs the scoped pin, and runs the single command, then
disables the gate and re-verifies `:8807`/watchdog. Until then PR scope is merged-but-inert; nothing live proceeds.

## ★ STRATEGY LAB HTF PULLBACK — PART-46 RUNNER HARDENED (Part 47): durable one-shot acquisition + verified admission reuse + signer/deploy doc reconciliation; REVIEW-ONLY / DARK; same PR #752; LIVE READ STILL HELD on operator deploy+enable (Part 45) + 4 APPROVALS (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 47; ADR-0149 Part-47 addendum)
**DONE this packet (additive; pipeline + command + docs + tests; no reused contract changed):** (1) **One-shot
acquisition** — `acquire_stage_sign_admit` atomically claims a durable per-root marker (`acquisition.oneshot.json`,
`os.O_EXCL`) before the first broker call; a rerun with the marker claimed but staging incomplete (interrupted
acquisition / concurrent start) fails closed with a recovery report and **never re-reads the broker**; complete
staging still short-circuits (resume / idempotent). (2) **Verified admission reuse** — `_verify_admission_binding`
rebinds an existing admission to the staged, signed release **verified against the pinned operational public key**
(a local-manifest hash match alone is now insufficient); mismatched / self-consistent-only / un-pinned-key reuse is
rejected; study stays idempotent. (3) **Signer + deploy reconciliation** — `--signer-cmd`, the runner doc, and the
`set_range_gate_env.ps1` header now match the existing managed signer `GuvFX_TimBatchSigner` (key stays in
`C:\ProgramData\GuvFX\TIM\signing`, never passed; `wf_sign.ps1` handoff) and the Part-45 receipt (code deployed, gate
off, watchdog active → **re-enable, not redeploy**). Verification: `backtests.tests_tim_is6_50_native_pilot_runner`
**22 OK**; `backtests` **189 OK**; `tests/` market-data/native/adapter/pilot **270 OK**.

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** unchanged from Part 46 — the live pilot is
gated on the Part-45 operator step (**deploy is done; operator must enable** the #50 range gate, confirm OFF → `403`
/ out-of-scope → `400`) and the four PM/Sponsor approvals in `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`.
Once granted, the operator installs the scoped pin artifact on the host and runs the single command (before the
`2026-11-26T00:00:00Z` cap), then disables the gate. PR #752 stays review-only; nothing live proceeds without
operator / managed-signer / PM action.

## ★ STRATEGY LAB HTF PULLBACK — OPERATOR-INVOKED PILOT RUNNER BUILT + FIXTURE-TESTED (Part 46); REVIEW-ONLY / DARK; LIVE READ STILL HELD on operator deploy+enable (Part 45) + 4 APPROVALS (new PR on `feat/tim-p46-native-pilot-runner`) (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 46; ADR-0149 Part-46 addendum)
**DONE this packet (additive; all new files, no reused module changed):** The one command that walks the operator
through the whole pilot — `python manage.py run_tim_is6_50_native_pilot` — now exists and is fixture-tested end to end:
preflight (7 fail-closed pre-broker gates) → the single bounded D1/H4/M15 native read → stage → injected managed
signing → verified admission (×3) → owner-scoped Strategy Lab study pinned to the frozen spec → reproduce. Two-phase
`--stage-only`/`--resume` supports out-of-band signing; the one broker read happens **only when staging is absent**,
and resume signs+admits from staged files with **no second read, no duplicate publication, no second study**. The
bridge token is read from an env var by NAME (never on the CLI); the managed signer is an out-of-band `--signer-cmd`
subprocess seam. Also prepared (not installed/run): the scoped pin artifact (digest `e04bb1d7…7926e7a`) and the
ASCII-only (RULE 9) `set_range_gate_env.ps1` that toggles only the three gate keys while preserving
token/base-URL/identity/watchdog (starts no service — RULE 1). Verification:
`backtests.tests_tim_is6_50_native_pilot_runner` **11 OK**.

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** this changes nothing already queued — the live
pilot is still gated on the Part-45 operator step (**deploy + enable** the #50 range gate, confirm OFF → `403` /
out-of-scope → `400`) and the four PM/Sponsor approvals in `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`. Once
those are granted, the operator installs the scoped pin artifact on the host and runs the single command above (before
the `2026-11-26T00:00:00Z` cap), then disables the gate. This PR stays review-only; nothing live proceeds without
operator / managed-signer / PM action.

## ★ STRATEGY LAB HTF PULLBACK — PILOT SCOPE NOW ENFORCED AT THE BRIDGE ROUTE TOO (disabled-by-default #50 gate; defence in depth) (Part 44); LIVE RETRIEVAL HELD on DEPLOY+ENABLE + 4 APPROVALS (same REVIEW-ONLY / DARK PR #750 on `feat/tim-native-range-read-path`) (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 44; ADR-0149 Part-44 addendum)
**DONE this packet (additive to Part 43):** Closed the deployment gap. The deployed `GET /mt5/snapshots/rates_range`
route is now the pilot gate `serve_pilot_rates_range` (`scripts/mt5_signal_bridge.py`): **disabled by default**
(`MT5_RATES_RANGE_PILOT_ENABLED` unset → `403`), **fail-closed** `503` if enabled without the expected-identity env, and
when enabled it requires the expected #50 account+server identity, `XAUUSD.std`, a `D1`/`H4`/`M15` timeframe, and a window
inside the approved per-TF bounds (hard cap `2026-11-26T00:00Z`) — out-of-scope symbol/timeframe/window refused `400`
**before any MT5 contact**; wrong/absent account refused `403`/`502` **before any rates call**. The reusable range
**primitive stays generic/internal** (Windows-primitive boundary intact); count/M1/tick **untouched**; gate body
emits **no logs** (no price ever logged), refusals value-blind. Fixture tests `TestPilotRatesRangeRoute` (19) +
`TestPilotScopeConstants` (5) in the already-CI-wired `tests/test_mt5_bridge_rates_range.py` prove the fetcher is
reached only on an allowed request and never on a refusal, pin `trade_mode==2` and the governance window/offset/cap
to independent literals, and drive the real env `config=None` path. **4-dim adversarial review (verified): 0
gate-bypass findings**; 9 nits/minors folded in (whitespace identity → `503`; corrected the "never logged" wording;
test hardening, each load-bearing by positive control). Verification: `test_mt5_bridge_rates_range` **42 OK**;
transport+native+market-data (forbidden-literal scan) **252 OK**; bridge-reader **17 OK**; no regressions.

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** act on the **consolidated approval request** in
`docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` — **deploy + enable** the #50 range gate
(`MT5_RATES_RANGE_PILOT_ENABLED=1` + expected-identity env on the #50 host only), confirm it is gated via the
route-confirmation probes (OFF → `403`; out-of-scope → `400`, no bars), then grant the bounded-read GO (before the
`2026-11-26T00:00:00Z` cap). Signing GO + key pin, pilot-calendar pin placement `…7926e7a`, and the #750 merge remain
their own gates. Everything live remains HELD on operator / managed-signer / PM; #750 stays review-only.

## ★ STRATEGY LAB HTF PULLBACK — ONE EXECUTABLE, DATE-BOUNDED NATIVE READ PATH QUALIFIED (Part 43); LIVE RETRIEVAL HELD on DEPLOY + 4 APPROVALS (NEW REVIEW-ONLY / DARK PR off `main` @ `d7c2713e`) (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 43; ADR-0149 Part-43 addendum)
**DONE this packet (additive to Part 42):** Confirmed the deployed `:8807` route (`copy_rates_from_pos`, count/position)
**cannot** express a date range → built one focused, fixture-tested **DARK** path: a generic bridge
`GET /mt5/snapshots/rates_range` (`fetch_ohlc_rates_range` → `mt5.copy_rates_range`; validation-first, bars-cap 5000, no
pilot semantics — the Windows-primitive boundary holds), a `rates_range` transport method, and a governed
`acquire_pilot_native_range(...)` reader enforcing the **full pilot scope before any broker call** (named pilot → registry
identity bind → proven-in-bounds `build_bounded_native_range_requests`), then per-page identity binding (server +
`trade_mode == 2` + non-empty login, same login across pages), symbol/timeframe/`mode`/bounds echo checks, **per-bar epoch
within `[date_from, date_to]`** (upper bound tested), and the single UTC subtraction via the merged Part-41 adapter.
Value-blind output. Shared M1 / count-position / tick paths untouched. Both new test files wired into CI; forbidden-literal
scan still green. Verification: native **83 OK**, transport **26 OK** (`TestRatesRange`), bridge-range **10 OK**,
`tim_is6_50_* 321 OK`, `market_data_* 184 OK`, no regressions.

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** **deploy** `GET /mt5/snapshots/rates_range` to the
#50 bridge host (the deployment-approval change; test evidence = `test_mt5_bridge_rates_range.py` +
`TestRatesRange`), then grant the four approvals (bounded-read GO before the `2026-11-26T00:00:00Z` cap; operational signing
GO + public-key pin; pilot-calendar pin placement `…7926e7a`; merge of the Part-43 DARK PR) → the operator runs
`docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` step 2a (`acquire_pilot_native_range`) → steps 3–6. Everything live
remains HELD on operator / managed-signer / PM.

## ★ STRATEGY LAB HTF PULLBACK — READ CORRECTED TO A BOUNDED DATE RANGE + AXIS ESTABLISHED FROM DATED EVIDENCE; #749 AUTHORIZED TO MERGE REPO-ONLY AFTER 5 GREEN CI CHECKS; LIVE RETRIEVAL HELD (Part 42; SAME REVIEW-ONLY / DARK PR on `feat/tim-native-bridge-utc-adapter`); GOLD RUN STILL BLOCKED ON PM/SPONSOR + OPERATOR (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 42; ADR-0149 Part-42 addendum)
**DONE this packet (additive to Part 41):** **(Task 1)** corrected the operator read: the Part 40/41
`fetch_ohlc_rates(count, start_pos=0)` reads the **latest** bars and overshoots the hard cap, so it can never reach the
November window by date. Replaced with a **source-side historical range** per TF — new `build_bounded_native_range_request(s)`
(`date_to` = cap − one TF; `date_from` = `max(floor, +2-regime-start = 2026-11-01T06:00:00Z)`, regime start derived from the
calendar, so the request is single-regime; both endpoints proven in-bounds via `assert_read_window`, fail-closed on
wrong/zero/pre-transition/non-minute offset, unknown slot, or a +3→+2-crossing span, **before any network call**). Per-TF
true-UTC request bounds: D1 `[…06:00Z, 2026-11-25T00:00:00Z]`, H4 `[…, 2026-11-25T20:00:00Z]`, M15 `[…, 2026-11-25T23:45:00Z]`.
The deployed `:8807` route wraps `copy_rates_from_pos` only (no date-range form), so the adapter is **fixture-tested and the
live read stays HELD**. Corrected the checklist's "code refuses" wording to attribute bounds to the downstream gate, not the
raw route. **(Task 2)** established the axis from dated evidence: the two probes prove MT5 `copy_rates` epochs are
**server-local** (subtract once); RULE 11 scope — the probes are TradersWay-Demo (mechanism, not the #50 anchor), so the #50
axis stays the operator's `utc_axis_anchor`; M1 + tick readers unchanged; the "both axes can't be correct" finding stays
PM-owned Amber, the "wrong side" characterisation flagged as extrapolation (RULE 7). **(Task 3)** #749 authorized to merge
**repository-only** after Corrections 1–2 land and the five required CI checks pass, branch preserved. Verification: native
staging **60 OK** (+10), full `tim_*` **813 OK** (skip 1), hard-coded-offset guard OK. **Everything live beyond the merge —
operator range-capable retrieval, managed signature, scoped pin placement (`…7926e7a`), admission, the single pilot run —
remains HELD on operator / managed-signer / PM.**

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** provide a **range-capable** retrieval path at the
#50 terminal (the deployed `:8807` bridge is count/position-only and cannot honour the authorized date bounds), then grant the
checklist approvals — bounded native-read authorisation (strictly `< 2026-11-26`), operational-signing GO + operational
**public-key** pin, approved pilot-calendar pin placement (digest `e04bb1d7…7926e7a`), and the #749 repo-only merge — so the
authorised #50 operator can run the checklist end to end.

## ★ STRATEGY LAB HTF PULLBACK — #748 MERGED + #50→STAGING HANDOFF PROVEN, SMALLEST UTC ADAPTER BUILT & FIXTURE-TESTED, RETRIEVAL HELD (Part 41; NEW REVIEW-ONLY / DARK PR on `feat/tim-native-bridge-utc-adapter`, NOT merged); GOLD RUN STILL BLOCKED ON PM/SPONSOR + OPERATOR (2026-12-04; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 41; ADR-0149 Part-41 addendum)
**DONE this packet (additive to Part 40):** **(Task 1)** merged PR #748 at the exact reviewed head `3fca185b`
(`--match-head-commit`; merge `fbb4f3a9`; branch preserved) after requiring all five checks to finish successfully on that
head; re-verified native staging **42 OK**, sig-verify+admission **20 OK**, replay **2 OK** on merged `main`. **(Task 2)**
proved the #50 handoff: the only timeframe-capable export is the `:8807` bridge `fetch_ohlc_rates`, which emits bars on the
**MT5 server-time** epoch; recorded an **Amber architectural finding** (the approved tick adapter subtracts an offset to reach
UTC while the candle readers treat the same epoch as UTC — both cannot be correct; surfaced, not fixed — RULE 2); built the
smallest reviewed adapter `native_bridge_pages_to_utc_rows` (explicit no-default evidence-sourced offset, subtracted exactly
once, reconciled against the pinned calendar, fail-closed on 0/wrong/DST-crossing offsets) and **fixture-tested it only —
retrieval HELD** (Part 41: "prepare and fixture-test the smallest adapter and hold retrieval"). Pinned the exact per-TF read
bounds (D1 broker days 11-02…11-24; H4/M15 open `2026-11-03T22:00:00Z` → close **<** `2026-11-26T00:00:00Z`; all inside the
floor/cap). Updated `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` (export procedure, step 2b conversion, per-TF bounds,
architectural note). Native staging suite **50 OK** (+8); governance scan **141 OK**; backend end-to-end **2 OK**; full
`tim_*` **803 OK** (skip 1). **(Tasks 3 & 4) HELD — structurally not mine:** the bounded native read is the named #50
operator's step (credential/production access); operational signing uses the managed signer in place (I never hold the
operational key); the pin-store write is PM-owned. The three admitted releases cannot exist without the live read + managed
signature, so the pilot RUN holds. Posture held: adapter PR NOT to be merged; evaluator idle; scheduling/trading off; EURUSD +
frozen holdout sealed; gold calendar PENDING.

**ONE bounded next action (PM/Sponsor + operator; out of this packet):** grant the four approvals in
`docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` — (a) bounded native-read authorisation (strictly `< 2026-11-26`),
(b) operational-signing GO + operational **public-key** pin, (c) approved pilot-calendar pin placement (digest `e04bb1d7…`),
(d) the Part-41 adapter PR merge decision — then the authorised #50 operator runs the checklist (read via `:8807`
`fetch_ohlc_rates` → `native_bridge_pages_to_utc_rows` with the evidenced +2 offset `7200` → `acquire_and_stage_pilot_native`).

## ★ STRATEGY LAB HTF PULLBACK — OPERATOR PATH PROVEN END-TO-END + CI GREENED (Part 40; SAME REVIEW-ONLY PR #748, DARK, NOT merged); GOLD RUN STILL BLOCKED ON 4 PM/SPONSOR APPROVALS (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 40; ADR-0149 addendum)
**DONE this packet (repository-only, review-only; additive to Part 39):** (1) fixed the `market-data-foundation` CI failure on
`0d899741` — the governance text-scan tripped on two *prose* `UTC+2` mentions in the module docstring (the code reads the
offset from the pinned calendar, never hard-codes it); rephrased, no logic change — and wired the two new ADR-0149 suites into
required CI (per-file `-p` allow-list had omitted them). (2) Named the approved native read method (authorised #50 operator's
bounded read at the #50 terminal read surface — the app terminal-access page embedding the #50 RemoteApp, not Guacamole; the
`:8807` bridge is timeframe-capable but no governed caller drives it above M1, and this packet adds none — read-surface
selection is PM-owned) and the exact staging entry point (`acquire_and_stage_pilot_native`, one gated call wrapping
prepare+stage; the end-to-end test now drives through it). (3) Added `build_native_acceptance_record(…)` (three
operator-evidence facts → round-trips the admission gate) and bound the value-blind acceptance record + digest into every
staged manifest/request so the assertions travel through the managed signature into admission (no-acceptance staging stays
byte-identical). Delivered `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`. Research `test_tim_is6_50_xauusd_native_candles`
**42 OK** (+11); full `tim_*` **795 OK** (skip 1); governance scan **141 OK**; backend end-to-end **2 OK**. All additive to the
native module + its fixtures; no shared file modified. PR #748 still **NOT to be merged** (review-only). Evaluator idle;
scheduling/trading off; EURUSD sealed; gold calendar PENDING.

**ONE bounded next action (PM/Sponsor; out of this packet):** grant the four remaining approvals in
`docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` — (a) the bounded native-read authorisation (strictly `< 2026-11-26`),
(b) the operational-signing GO + placement of the operational **public key** in the out-of-band trust store, (c) placement of
the approved pilot calendar pin (`is6_xauusd_std_pilot_20261104_20261124_v1`, digest `e04bb1d7…`) in the PM-owned pin store,
and (d) the PR #748 merge decision. Then the authorised #50 operator runs the checklist. The broad gold `is6_xauusd_std_v1`
stays PENDING; nothing retrieved, signed operationally, published, pin-written or deployed on this packet.

## ★ STRATEGY LAB HTF PULLBACK — SCOPED READ-ONLY NATIVE D1/H4/M15 CANDLE PATH FOR THE NOVEMBER XAUUSD PILOT (Part 39; REVIEW-ONLY PR, DARK, NOT merged); GOLD RUN STILL BLOCKED ON OPERATOR EVIDENCE + APPROVED DATA (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 39; ADR-0149)
**DONE this packet (repository-only, review-only):** ADR-0149 + a narrowly-scoped native higher-timeframe candle path for the
named pilot `xauusd-pilot-2026-11-04-24` — a gated acquisition/staging module (`tim_is6_50_xauusd_native_candles.py`) that
validates NATIVE server-grid alignment (accepts a broker-midnight daily bar at UTC+2; rejects a UTC-midnight daily + a
UTC-grid H4), defines the single source→UTC mapping once, gates on three explicit operator-evidence acceptance checks, and
fails closed on scope/identity/calendar/OHLC/read-window; and the previously-MISSING signed→admitted adapter
(`tim_native_release_adapter.py`) that verifies a signed v0.4 release via the REAL operational verifier and writes the
admitted `guvfx.nas_admission.v1` release. All new files; NO shared file modified (`git diff HEAD` on shared code empty;
M1 invariant preserved). Research modules **31 + 20 OK**; backend end-to-end native pilot **2 OK** (native→stage→sign-with-
test-key→admit×3→run→`reproduce` identical digest). 5-dimension adversarial review (4 LOW fixed). PR on
`feat/tim-htf-native-candle-path` (base merged main `1d724007`) — **NOT to be merged on this packet** (review-only).
Evaluator idle; scheduling/trading off; EURUSD sealed; broad gold calendar PENDING.

**ONE bounded next action (operator + PM/Sponsor; out of this packet):** the authorised #50 operator asserts the three
acceptance checks (`utc_axis_anchor`, `d1_server_day_boundary`, `native_grid_alignment`) and performs the bounded native
read (strictly `< 2026-11-26T00:00:00Z`); the managed signer signs the three releases with the OPERATIONAL key; and the
public verification key + the approved pilot pin (digest `e04bb1d7…`) are placed in the out-of-band trust/pin stores the run
supplies. Then the pilot runs. The broad `is6_xauusd_std_v1` gold calendar stays PENDING; nothing retrieved, signed
operationally, published, pin-written or deployed on this packet.

## ★ STRATEGY LAB HTF PULLBACK — VERSION-AWARE REPLAY + CONFIRMATION-TIME CUTOFF + NATIVE-CANDLE PATH (Part 29; REVIEW-ONLY PR #746, DARK, NOT merged); GOLD RUN STILL BLOCKED ON CALENDAR EVIDENCE + DATA (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 29; ADR-0148, amends ADR-0147)
**DONE this packet (repository-only, review-only):** version-aware `reproduce()` (replays at the STORED revision; v1 keeps
its original digest after the v2 bump; unknown/blank revision fails closed explicitly), the confirmation-time (bar-CLOSE)
cutoff for the in-window gate, and the native-candle data path (`prepare_native_candles` PRIMARY + `aggregate_m1_to_timeframe`
H4/M15 fallback; D1 refused). `backtests` **139 OK** / pure writer **29 OK**; new tests proven load-bearing by positive control;
6-lens adversarial review (1 confirmed LOW fixed + 2 hardenings). `make check` = SAME 4 pre-existing failures (stash-proven).
PR on `feat/tim-htf-in-window-gate-and-fixture-writer` — **NOT to be merged on this packet** (review-only). Evaluator idle;
scheduling/trading off; EURUSD sealed. Closes the Part-27/28 open-instant-vs-confirmation and version-aware-replay gaps.

**ONE bounded next action (PM/Sponsor):** accept (or redirect) the `EVALUATOR_REVISION v1→v2` bump recorded Amber in
ADR-0147 — it is the gate that unblocks the corrected-calendar + data work below. Everything else (gold-pin correction, the
real M1→D1 aggregator, broker retrieval, admission/signing/NAS) stays out of scope until that and the read-only operator
calendar-evidence handoff are in hand.

## ★ STRATEGY LAB HTF PULLBACK — IN-WINDOW GATE + OFFLINE FIXTURE WRITER (Part 28; REVIEW-ONLY PR, DARK, NOT merged); GOLD RUN STILL BLOCKED ON CALENDAR EVIDENCE + DATA (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 28; ADR-0147)
**DONE this packet (repository-only, review-only):** the in-window evaluator gate (`[date_from,date_to)` on the 4H setup
open; `EVALUATOR_REVISION v1→v2`) and the deterministic offline fixture writer (`tim_htf_fixture_writer.py`, UNSIGNED,
isolated-root, 6 validations, governed-reader round-trip byte-identical). backtests app **129 OK** (HTF 86) + pure writer **18 OK**; finished diff adversarially reviewed (1 confirmed nit fixed: validate-all-before-write + regression test).
PR on `feat/tim-htf-in-window-gate-and-fixture-writer` — **NOT to be merged on this packet** (review-only). Evaluator
idle; scheduling/trading off; EURUSD sealed. Closes the two Part-27 "not code-enforced" gaps (gate; and the
*fixture*-writer half of the NAS-writer gap).

**ONE bounded next action (operator, read-only — no dealing desk):** complete the calendar-evidence handoff
`docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md` — the three facts (XAUUSD.std hours/daily break; 2026-11-26/27
Thanksgiving exceptions; the actual server offset on warm-up dates **2026-10-29 / 2026-10-30** to resolve EU-DST vs
US-DST). The broader `is6_xauusd_std_v1` pin stays PENDING until these are verified.

**Remaining for a first real run (all PM/Sponsor/data; out of this packet):** (a) corrected gold-pin from the evidence
above + PM lifecycle approval + acceptance of the `EVALUATOR_REVISION v2` bump (ADR-0147 Amber); (b) the real
session-aware **M1→D1/H4/M15 aggregation writer** (the offline writer stages native fixtures; it does NOT aggregate raw
M1 — that remains uncoded, in the excluded broker-retrieval/NAS scope); (c) broker retrieval of native XAUUSD D1/H4/M15
for `[2026-10-29 .. ≤2026-11-27]`; (d) admission + signing + NAS publication authority. See HANDOFF Part 28.

## ★ STRATEGY LAB HTF PULLBACK — STACK LANDED ON MAIN (Part 27); GOLD RUN BLOCKED ON THE CORRECTED CALENDAR + DATA (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 27; ADR-0144/0145/0146)
**LANDED (repository-only, Sponsor-approved in chat; DARK):** #744→#743-branch (`dd54f500`), #743→main (`505c20dd`),
#745→main after retarget (merge SHA in Programme Control). Five-checks gate honoured on each exact head vs its base;
all 3 branches preserved; migration `0013` applied; **121 backtests tests OK**; authenticated bearer walkthrough green
(digest `e61da266…`). ResearchObservation `0014` left BACKLOGGED. Evaluator idle, scheduling/trading off, EURUSD forward
window sealed.

**ONE bounded next action (PM/Sponsor):** authorise the **gold-pin correction** — a corrected XAUUSD calendar that
(1) uses the IS6 #50 **US-DST** offset rules (the candidate currently encodes EU-DST — wrong), (2) carries
**broker-hours-evidenced** weekly sessions + daily break, and (3) includes the **2026-11-26/27 Thanksgiving**
holiday/early-close. Everything downstream (broker retrieval, the NAS admission writer, deployment) follows that and
stays out of scope until approved.

**Remaining DATA approvals (all PM/Sponsor; out of this packet):** (a) corrected gold-pin + PM lifecycle approval;
(b) 3 smallest read-only #50 operator checks — `symbol_info("XAUUSD.std")` sessions/break, native XAUUSD 11-25..27 for
Thanksgiving, one `copy_rates_range` on 10-29 vs NTP-UTC for the warm-up-day offset (no dealing desk); (c) broker
retrieval of native XAUUSD D1/H4/M15 for [2026-10-29 .. ≤2026-11-27]; (d) NAS admission writer (uncoded) + publish
authority honouring the in-window boundary contract. See HANDOFF Part 27.

---

## ★ (superseded) STRATEGY LAB HTF PULLBACK — LAND-READY TURNKEY, GOLD RUN BLOCKED ON 3 PM/SPONSOR DECISIONS (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 26; ADR-0144/0145/0146)
Land-gate re-checked: **no recorded merge authority** → nothing merged/retargeted/pushed; all 3 branches preserved
(origin #745 head `ab57cac6`; local `fb616723` + the Part-26 docs commit held/unpushed). Land-readiness verified
**turnkey** via a local dry-run integration onto main `928e8d9e` (never pushed): additive-only; single new backtests
migration `0013` (no collision; #744/#745 add none); only conflict = the 4 handoff docs (prepend, trivially reconciled);
drift (ResearchObservation + index renames) proven PRE-EXISTING on main; **121 backtests tests OK**; authenticated
fixture walkthrough green (submit 201 `insufficient_evidence`, reproduce digest-match, unauth 401). **One bounded next
action (PM/Sponsor, in order):** (1) **record merge authority** for #743/#744/#745+ADR-0146 → land #744→#743→main,
retarget #745 (+push `fb616723` first, reconcile the 4 docs); (2) **approve `is6_xauusd_std_v1`** (digest `65939514…`):
needs broker trading-hours evidence (daily break + week open/close) **+ offset-rule reconciliation** (gold file EU-DST
`Europe/Athens` autumn 2026-10-25 **contradicts** the verified IS6 #50 US-DST server clock autumn 2026-11-01 used by the
approved EURUSD pin + scoped pilot) + metal holidays/exceptions + PM lifecycle approval; (3) **admit 3 native XAUUSD
D1/H4/M15 releases** over [warm-up 2026-10-28·22:00Z-est … tail 2026-11-27·20:00Z-est, cap `date_to` 2026-11-28T00:00Z]
(Sponsor-gated acquisition + the uncoded `guvfx.nas_admission.v1` writer; no M1→HTF aggregator exists). Exact bar counts
FIRM (warm-up 2×D1+2×H4+0×M15; tail 6×H4 else UNRESOLVED); UTC timestamps are **estimates** pending broker candle
alignment (pin at acquisition). Then run once (DARK, fail-closed), save+reproduce in Strategy Lab, keep `insufficient_evidence`.
Direct MT5 session verification NOT available (`:8807` has no SYMBOL_SESSION route; live bridge Sponsor-gated RED).

## ★ STRATEGY LAB HTF PULLBACK — #745 CI FIXED + SMALLEST XAUUSD DATASET QUALIFIED (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 25; ADR-0146)
On `feat/tim-htf-dataset-run` (PR #745), commits `eef79a14`→`facb0e14`. #745 backend CI was red because Part 24 used
**pyarrow** (declared in no requirements file); rewrote the adapter reader + test writer to **DuckDB** (the repo's
Parquet tool, TOCTOU-safe pattern from `tim_forward_evaluator._load_bars_from_bytes`), removed pyarrow, added
`duckdb==1.5.4` to `backend/requirements.txt` so the Django dataset tests run in the backend job; 104 tests green,
byte-identical equivalence preserved; a 5-agent workflow confirmed the fix. Merge gate UNCHANGED (no recorded
authority → #743/#744/#745 not merged, not retargeted; all preserved). **Smallest useful XAUUSD dataset** (to run the
frozen spec once): XAUUSD D1+H4+M15 over **[2026-11-02, 2026-11-28) UTC** + warm-up (≥2 D1, ≥2 H4 before 2026-11-02,
≈ back to 2026-10-28) + tail (≥6 H4 after last setup; weekend/sealed-window truncates late setups) under an **approved**
`is6_xauusd_std_v1` pin. That window (~19 gold sessions) clears `min_sessions=10` but likely stays below
`min_opportunities=30` → honest pipeline run, not a powered verdict (which needs ~150–300 setups ≈ 7mo–4yr, a new
holdout-burning spec). **One bounded next action:** PM/Sponsor to (1) record merge authority (land #744→#743→main, then
#745→main) and (2) authorise the smallest-useful acquisition — approve `is6_xauusd_std_v1` (needs IS6 XAUUSD.std
broker trading-hours evidence: exact daily break + week open/close, plus PM approval) and admit one padded XAUUSD
D1/H4/M15 slice. No session-aware M1→HTF aggregator or derived-vs-native spot-check exists (two gaps), so deriving from
the single-day gold M1 pilot is not viable here. STOP before any live acquisition, calendar approval, scheduling,
deployment, or promotion.


## ★ STRATEGY LAB HTF PULLBACK — APPROVED-DATASET RUN PATH + MERGE/DATA GATES (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 24; ADR-0146; repository + fixtures)
On `feat/tim-htf-dataset-run` off #743 head `e1140fc3`. #743 (`e1140fc3`→main) and #744 (`5cffaf0e`→#743's branch)
are both OPEN, MERGEABLE/CLEAN, **all 5 checks green**, and merge-ready — but **NOT merged**: merging is PM-owned and
irreversible and **no merge authority is recorded**; both branches preserved. **No approved XAUUSD D1/H4/M15 history
and no approved `is6_xauusd_std_v1` pin exist** (only the scoped one-day `is6_xauusd_std_scoped_20261124_v1`), so the
real gold run is blocked (0 eligible sessions vs the 30 floor) — a data/approval gap, not code. Built the packet's
fallback: a fail-closed governed runner (`htf_pullback_dataset_api.submit_study_from_dataset` + command
`run_htf_pullback_from_dataset`) that takes an approved dataset reference (3 admitted `guvfx.nas_admission.v1`
releases + approved calendar pin) and runs the frozen study via the UNCHANGED `submit_study`; 17 fixture tests +
104 app tests green; dataset run byte-identical to inline submit; ADR-0146. No migration/UI/view/scheduler.
**One bounded next action:** PM decision to record merge authority for #744→#743→main (and to accept the ADR-0146
approved-dataset boundary). The smallest data step toward a real run is admission + approval of ONE bounded XAUUSD
D1/H4/M15 slice (≥30 session-days, warm-up, complete, point-in-time) + an approved `is6_xauusd_std_v1` pin. STOP
before any live acquisition, scheduling, deployment, or promotion.

## ★ STRATEGY LAB — HTF PULLBACK STUDY: UI + DEDICATED ENDPOINTS (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK UI follow-up; ADR-0145; repository + synthetic fixtures)
Follow-up to ADR-0144 on `feat/tim-htf-study-lab-ui`, **stacked on PR #743**. Adds the HTTP + frontend surface
the core study deferred, without touching the generic evaluator / bar flow / `StrategyLabJob` queue (realised-fill
DRF-views precedent). The integration question ADR-0144 left for the PM is now **decided and built**: route-through-
the-generic-queue is rejected (hard-wired dispatch `payload = evaluate(view)`, no evaluator discriminator; the
per-minute result shape can't carry paired A/B evidence; it would be an Amber change to the protected boundary) —
chosen instead are **dedicated parallel endpoints** over the unchanged service API (submit runs synchronously and
persists → `completed` on submit, no job lifecycle to reuse). New `htf_pullback_study_views.py` (submit/reopen/
reproduce/fixtures, owner-scoped, fail-closed error map), 4 URL routes, a second synthetic fixture, and a sibling
`HtfPullbackStudy.tsx` panel on `/analytics/strategy-lab`. **No new migration.** 17 DRF tests + 61 HTF tests + full
`backtests` app (104) green; authenticated browser walkthrough proved submit→run→reopen→reproduce (persisted result
ids **#1** both-take edge 0R, **#2** B-invalidated edge **+1.03R**; reproduce digest match `05eb9c29…`). **One bounded
next action:** PM review of ADR-0145 (confirm the dedicated-endpoints decision) and merge the stacked PR **into PR
#743's branch `feat/tim-htf-pullback-study`** (not main) so the two land together; auto-merge OFF. Gold-history data
dependency unchanged (see `TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md`). STOP before live data acquisition,
scheduling, or promotion.

## ★ STRATEGY LAB — XAUUSD HTF PULLBACK / 15-MIN CONFIRMATION STUDY (2026-12-03; GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0144; repository + fixtures)
Additive Strategy Lab study on `feat/tim-htf-pullback-study` (generic evaluator/queue untouched; realised-fill
precedent): does a 15-minute confirmation improve ENTRY on 4H XAUUSD pullbacks vs a 4H-confirmation entry?
Frozen setup/trigger/invalidation/exit/risk before comparing; point-in-time replay; gold calendar
`is6_xauusd_std_v1` gates entry; R-multiple PnL; simulated spreads labelled; sealed window refused;
deterministic submit→replay→reopen→reproduce. On fixtures the verdict is honestly `insufficient_evidence`
(1 opportunity vs 30/20/10 gates). Core + fixtures + owner-scoped api + immutable `HtfPullbackStudy` model +
migration 0013 (additive-only) + ADR-0144; 44 study tests + 87 app tests green; 5-dimension adversarial review
(4 fixed, 2 dismissed). **One bounded next action:** PM review of ADR-0144 and the additive-record-vs-generic-queue
design choice — decide whether to accept the dedicated immutable record as the submit/reopen surface, or commission
a separate bounded packet to wire the study through the generic `StrategyLabJob` queue (an evaluator-dispatch
change). No live/approved XAUUSD 240-min dataset exists in the research environment for a credible untouched test;
the study's coverage report states the quantity needed. STOP before any live data acquisition, scheduling, or
promotion.


## ★ TIM RECEIPT-ISSUANCE ENTRY POINT — FULL PRE-SIGNING VALIDATION (2026-12-02; GFX-TIM-GO2E-RECEIPT-ISSUE; repository + CI PR)
Packet CC (parts 8–9) §3 remaining-wiring item (2): the operator-invoked caller that independently validates an
unsigned candidate and issues an authenticated Ed25519 receipt only if it passes, injecting a custody key into
`issue_validation_receipt` (primitive merged dark `f5a8e0cb`). **Part 9**: the default CLI path was only schema +
release-id; now it runs the FULL pre-signing validation over the candidate **release directory** (file + evidence
digests, approved calendar, coverage, quality) via the shared `tim_session_consumer.validate_unsigned_candidate_v0_4`
(factored out of `consumer_validate_v0_4`, behavior-preserving). Release-signature + READY stay post-assembly.
CLI dir-based (`--candidate-dir`, `--calendar-store`); dark/fail-closed by default. Proven: altered/removed
referenced Parquet or evidence file → refused, signer never called, no receipt; valid control accepted by the
producer verifier. `tests/test_tim_receipt_issuance_presigning.py` (5 duckdb-lane) + `test_tim_receipt_issuance.py`
(21 stdlib) + 2 CI steps + `docs/TIM_RECEIPT_ISSUANCE_ENTRYPOINT.md`. On `feat/tim-receipt-issuance-entrypoint`,
PR #739, auto-merge OFF. **One bounded next action:** PM/Sponsor review of the entry point (and the receipt
trust-direction ADR, if not yet recorded), THEN the Sponsor-gated provisioning — generate the validator key pair
in custody, supply a production `signer_provider`, pin the validator PUBLIC key on the producer side. STOP before
merge, validator-credential provisioning, deployment, or task registration.

### prior — TIM authenticated validation receipt primitive (GFX-TIM-GO2E-RECEIPT-AUTH) — MERGED dark `f5a8e0cb`
Verify-only + issuer-with-injected-signer (`tim_validation_receipt.py`) + asymmetric cross-repo lock + 26 tests.
Still DARK (`authenticated_receipt_path_dark: true`); producer-side HMAC→asymmetric adoption remains
Sponsor-gated (pin the validator public key; switch the PR #28 gate's receipt verify to this contract).

## ★ TIM IS6FX #50 ONE-TIME SEALED OPENING CAPTURE (2026-11-30; GFX-TIM-IS6-50-SEAL; repository + synthetic fixtures PR)
A precautionary, read-only, one-time SEALED capture of the OPENING bars of the sealed EURUSD forward window, built
on the EXISTING count-based `/mt5/snapshots/rates` through a bounded position adapter — SEPARATE from the post-close
acquisition engine and the evaluator. New `tim_is6_50_sealed_capture.py` + `tim_is6_50_sealed_store.py` + an opt-in
read-only identity echo on the rates route (Amber, authorized, NOT rolled out). 38 stdlib fixtures green. Off main
`20edcc2b` on `feat/tim-is6-50-sealed-capture`; DARK. **One bounded next action:** drive CI to terminal at the full
head, then Sponsor review of the PR **and** the separate live-capture approval
(`docs/TIM_IS6_50_SEALED_CAPTURE.md` §4). STOP before merge, deployment, live identity/rates calls, real storage
writes; scheduling off; window sealed.

## ★ BENCHMARK/REPLAY FOUNDATION — FROZEN-LEDGER METRIC PARITY + ORDER-STATE RECONCILIATION (2026-11-29; GuvFX-TIM roadmap; ADR-0136; ADDITIVE)
Two pure-Python, float-free modules: `metric_parity.py` (frozen event ledger → equity/net-return/max-drawdown; path-independent replay from a checkpoint; hand-calc + pinned digest) and `order_state.py` (intent/order/ack/fill reconciliation; idempotent/order-independent/resumable; partial fills, duplicates, out-of-order, restart; pinned digest). Fixtures under `tests/fixtures/market_data/{metric_parity,order_state}/`; 10 + 13 tests green; foundations (141 + 35) unaffected. Additive CI steps in `market-data-foundation` (Amber). Off main on `feat/tim-benchmark-replay-fixtures`; DARK; no PR. **One bounded next action:** record these surfaces (with ADR-0135/0136) as governance decisions and get Sponsor review before any merge; STOP before merge. Calibration against separately-authorised broker records + matched quote ticks, and true avg-cost PnL, are later packets.

## ★ RESEARCH LIBRARY — SOURCES + ONLINE DISCOVERY + CITED HYPOTHESES (2026-11-29; GFX-TIM-RESEARCH-LIBRARY; ADR-0133; repository + fixtures PR)
Deliverable 2 of the Strategy Lab / continuous-research programme, built **INDEPENDENTLY** on main (not stacked on
the unreviewed #709). New `research_library` app: fail-closed source storage, a replaceable fixture search adapter
(original papers / official statistics / broker docs prioritised; inert live seam), retrieved-text sanitation, and a
deterministic proposer that emits a cited Strategy Lab spec payload (origin=library, citation carried) or a BLOCKED
hypothesis with explicit gaps. `/api/library/` + a `/analytics/research-library` route (parity-registered). 19
fixtures-only tests green; frontend ESLint + build green. Off main `a09f3311` on `feat/research-library`; DARK (no
external search credentials, scheduled discovery or live execution). **One bounded next action:** drive required CI
to terminal at the full head, then Sponsor review; STOP before merge. On #709 merge, wire the Library `spec_payload`
straight to `/api/backtests/lab/specs/` and unify the duplicated sealed-window constant.

## ★ STRATEGY LAB FOUNDATION — END-TO-END RESEARCH WORKFLOW (2026-11-29; GFX-TIM-STRATEGY-LAB-FOUNDATION; ADR-0132; repository + fixtures PR)
The keystone build of the Strategy Lab / continuous-research programme. Persisted hypothesis → editable, versioned
test spec → durable queued run → deterministic verdict, extending `backtests` (migration `0011_strategy_lab`),
reusing the atomic-claim queue + grafting the `execution.ExecutionJob` lease for restart recovery; the deterministic
evaluator owns the verdict and fails closed on the sealed EURUSD forward window. Owner-scoped `/api/backtests/lab/`
API, bounded worker + reclaim (not scheduled live), dashboard hand-off + "Design & Test" panel. 18 acceptance tests
(fixtures only) green; full backend suite green; frontend ESLint clean + `next build` green. Off main `a09f3311`
on `feat/strategy-lab-foundation`; DARK (no live scheduling/acquisition/shadow/broker). **One bounded next action:**
drive required CI to terminal at the full head, then Sponsor `GO — merge PR`; STOP before merge. The Research Library
(deliverable 2) and the continuous discovery loop (deliverable 3) then build on this subsystem's spec + registry
interfaces.
## ★ TIM IS6FX #50 FORWARD-TEST EVALUATOR (2026-11-28; GFX-TIM-IS6-50-FWD-MEANREV; repository + CI PR)
Deterministic, standard-library evaluator (`research/market_data/tim_forward_evaluator.py`) implementing the
FROZEN preregistered methods exactly (fit-once majority + model_linear on the last 5 trading days of the frozen
prior slice; parameter-free rule_meanreversion/rule_momentum/persistence; embargo 5; 8e-05/bar cost; promote
to FURTHER RESEARCH iff OOS edge ≥ best_baseline+1.0pp AND cost-aware PnL>0 else H0). **No execution path.**
Training slice pinned to the corrected `99d9912f`; stale `2644eb08` rejected. 20 stdlib fixture tests green on
CPython 3.11 + 3.14 (replay, leakage/embargo/shuffle/look-ahead, insufficient-sample abort, PASS+REJECT,
pinning); prospective window (2026-11-30..12-18) excluded from all data. Corrected-slice R2-style reproduction:
mean-reversion **+0.3366pp / PnL −1.766 → H0** (reproduces the recorded +0.33pp noise). Off main `a09f3311` on
`feat/tim-is6-50-forward-evaluator`; 4 files + CI step + evidence manifest; migration-free; DARK. **One bounded
next action:** drive required CI to terminal at the full PR head, then route to PM/Sponsor for review. STOP
before merge. The PROSPECTIVE forward evaluation (acquire fresh #50 data after the window closes, admit it, run
ONCE) is a later, separately Sponsor-gated step — NOT part of this packet.

## ★ TIM FIRST GOVERNED RELEASE — OPERATIONAL CLI WORKFLOW (2026-11-26; GFX-TIM-GO2D-RELEASE-CLI-WORKFLOW; ADR-0127; repository + CI PR)
GO #2d continuation (deadline mode). Four fail-closed, value-blind CLI entry points (`tools/tim_release_cli.py`:
build / assemble / publish / validate) turn the merged in-process GO #2d proof into the real producer↔consumer
release handoff, reusing the merged synthetic generator, signing-field builder and verifiers; **no signing primitive**
added (producer signs; TIM verifies — ADR-0070). `tests/test_tim_release_cli.py` drives the actual entry points
end-to-end (disposable key, isolated store, local mount substitute) with the full handoff + every packet-named failure
check (interrupted publication, missing READY, tampering, wrong key, expired window, altered files, overwrite, mount
identity, write-free consumer): 17 OK; GO #2d proof (7) unchanged; `make governance-check` green; secret + evidence
clean. Live staging inventory + custodian handoff + Mac mini acceptance in `docs/TIM_FIRST_RELEASE_CLI.md`. Off main
`1878c881` on `feat/tim-release-cli`; 5 files (2 new tools/tests + ci.yml + doc + evidence manifest); migration-free;
DARK. **One bounded next action:** drive required CI to terminal at the full head, then Sponsor `GO — merge PR`. STOP
before merge. Then the separately Sponsor-gated **GO #2d live execution** (operational signing, task/rights, NAS
publication, Mac mini acceptance) runs on the pins already verified.

## ★ WITHDRAWAL CORRELATION: ACCOUNT-LESS REFERENCE COLLISION FAILS CLOSED (2026-11-24; GFX-WITHDRAWAL-REFCOLLISION-FAIL-CLOSED-169; ADR-0126; repository-only PR)
Closes filed backlog item (c). One owner can legitimately hold two withdrawals sharing a `broker_reference_id` across
different accounts (`uniq_withdrawal_account_reference` is per-account). `correlation._find_by_reference`'s account-LESS
bridge did `filter(owner, ref).first()` and advanced an ARBITRARY one — so an account-less COMPLETION (genuine payout
email, category UNKNOWN) on a collision advanced the WRONG withdrawal to COMPLETED. Fix part 1: the account-less bridge
fetches `[:2]` and returns the row only when exactly one matches, else None (fail closed) — the advance-only completion/
neutral passes then leave the event UNRESOLVED (never fabricated, re-evaluable), the module's own "ambiguous ⇒ never
guess" rule. Fix part 2 (from the adversarial-review MEDIUM): the create-capable pass 1 (`_correlate_by_reference`)
guards the ambiguous account-less collision → marks AMBIGUOUS + `OUT_AMBIGUOUS`, never fabricating a phantom
account-NULL row (mirrors `_correlate_by_heuristic`'s `len(cands)>=2 ⇒ AMBIGUOUS`). Account-resolved bridge, cross-owner
isolation, idempotency, and zero/single-match create all unchanged. Off current main `1c05b7b0` on
`fix/account-less-ref-collision-fail-closed`; `broker_intelligence` `OwnerBridgeIsolation` 6 OK (+4 incl. a reproduction
that fails pre-fix) + 96-test correlation suite green; migration-free; exactly 2 files + ADR-0126 + evidence manifest.
**One bounded next action:** exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP before merge. **Backlog after this:**
none of the three filed items (a/b/c) remain — (a) GFX-161, (b) GFX-168, (c) GFX-169.

## ★ MONITORING_RECONCILE: NEVER FABRICATE A ROLLBACK FAILURE FOR A NEVER-DISPATCHED APPLY (2026-11-24; GFX-MONITORING-RECONCILE-ROLLBACK-ACCOUNTING-168; ADR-0125; repository-only PR)
Closes filed backlog item (b). `hosted_workspace.monitoring_reconcile.reconcile_account` fails closed to a baseline
rollback on an attestation failure. The pre-fix branch was entered whenever the attestation did not verify — including
when the signed env was **never dispatched** (`apply_ok=False`, e.g. the host-gated DORMANT path where the signed
executor is unavailable and the adapter returns `(False, None, "host_executor_unavailable")` *before* touching the
host). It then made a second doomed baseline "rollback" dispatch and reported `rollback_reason="rollback_failed"` — a
**fabricated failure** implying a dirty tenant bridge for a reconcile that mutated nothing (a false operator alarm on
every dormant-host `--commit`). Fix splits the branch on `apply_ok` (the transport's "did I dispatch" signal):
`apply_ok=False` ⇒ truthful `apply_not_dispatched:<reason>`, `applied=False`, `rolled_back=False`,
`rollback_reason=None`, **no** rollback attempted; `apply_ok=True` + unverified attestation ⇒ the existing fail-closed
rollback (genuine `rollback_failed` preserved). Read-back-failure rollback branch unchanged (only reached after a
verified apply, so its rollback is genuine). Adapter contract documented: `ok=False` MUST mean never-dispatched. Off
current main `de98027f` on `fix/monitoring-reconcile-rollback-accounting`; `hosted_workspace.tests_monitoring_reconcile`
35 OK (+7 incl. the reproduction that fails before the fix); full `hosted_workspace` app no new regression; migration-
free; exactly 2 files (module + test) + ADR-0125 + evidence manifest. No execution/flag/order/`MT5_ALLOW_LIVE` touched
(monitoring-only, execution-OFF). **One bounded next action:** exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP
before merge.

## ★ LIFETIME NET P&L + PORTFOLIO METRICS: UNKNOWN CURRENCY NEVER USD (2026-11-19; GFX-DASHBOARD-LIFETIME-PNL-CURRENCY-INTEGRITY-163; ADR-0122; repository-only PR)
The governed LIFETIME follow-up to GFX-161 (the documented remaining blank→USD root pattern). `build_summary` fed
`account_net_pnl` the balance-label `cur` (blank→USD) and fed `portfolio_metrics` an `observed_nonusd_ids` set derived
from that same `cur`, so an account whose currency could not be established (failed live read + no fresh snapshot +
blank `account_currency`) collapsed to USD: its native realized was returned as a USD per-account `net_pnl` and summed
into the lifetime metrics (net_pnl_total / profit_factor / expectancy / win-loss) with `basis="USD"`, `state="OK"`.
Fix: `account_net_pnl` returns None for an `UNKNOWN_CURRENCY` account; `build_summary` passes the unknown-preserving
`rc` (== `cur` for established → byte-identical) and `unknown_ids`; `portfolio_metrics`/`_partition_usd` exclude
`unknown_ids` like a non-USD account → PARTIAL/UNAVAILABLE, never a native sum as USD, never a false `$0.00`, never
cross-tenant; established-USD + governed FX (ADR-0066) + balance/equity byte-identical; frontend NO runtime change. Off
current main `c649c550` on `fix/lifetime-pnl-unknown-currency`; `analytics` 325 OK (+14), migration-free, ADR-0122
unique. **One bounded next action:** exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP before merge. **Remaining
root-pattern follow-up:** none in the lifetime/daily USD-aggregate paths; the per-account trade-history + daily-pnl
series are native (immune) and the broker-server-calendar-day window is a separate platform follow-up.

## ★ DAILY REALIZED P&L: UNKNOWN CURRENCY NEVER USD (2026-11-19; GFX-DASHBOARD-DAILY-REALIZED-CURRENCY-INTEGRITY-161; ADR-0120; repository-only PR)
The Daily Realized P&L USD aggregate defaulted a blank/unestablished account currency to USD, so a non-USD account
whose live read failed with no fresh tenant-local snapshot had its native same-day realized summed as USD with
`basis="USD"` (false completeness). Fix resolves the realized denomination only from an authoritative tenant-local
source (`resolve_position_currency` → `UNKNOWN_CURRENCY`), excludes it as `unknown_currency` → PARTIAL/UNAVAILABLE,
never a false `$0.00`, never cross-tenant; balance/equity/metrics byte-identical. Off current main `9b14d957` on
`fix/daily-realized-unknown-currency`; `analytics` 310 OK (+12), migration-free. **One bounded next action:**
exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP before merge. **Follow-up (NOT in this PR):** lifetime
`account_net_pnl` + `portfolio_metrics` share the same blank→USD root pattern (narrow-scope boundary). The earlier
backlog item (b) `monitoring_reconcile` rollback-accounting is **FIXED by GFX-168 (ADR-0125, MERGED → main 1c05b7b0)**;
(c) account-less withdrawal ref-collision is **FIXED by GFX-169 (ADR-0126, PR open)**.

## ★ MAILBOX OAUTH-HEALTH: OWNER_DISCONNECTED ≠ RECONSENT (2026-11-18; GFX-DEADLINE-PRIORITY-REENTRY-158; ADR-0118; repository-only PR)
Re-entry packet selected the highest-priority unblocked repo-only item: a member's deliberate mailbox disconnect
(`status=REVOKED`, written only by `MailboxRevokeView`) was classified `RECONSENT_REQUIRED` → a false CRITICAL operator
alert + `MISCONFIGURED` subsystem fault (latent/DARK, but in deployed code). Adds an eighth truthful status
`OWNER_DISCONNECTED` (benign, no alert, non-fault); `ERROR`+REAUTH codes stay `RECONSENT_REQUIRED`. Off main `3cd71e70`
on `fix/oauth-owner-disconnect-classification`; migration-free, DARK; `broker_intelligence`+`core` 1304 OK; governance +
frontend build clean. **One bounded next action:** adversarial review + exact-head CI 5/5, then Sponsor `GO — merge PR`.
STOP before merge. **Backlog (filed, NOT in this PR):** (a) dashboard daily-realized currency contamination on a stale
snapshot + live-read failure (`analytics/portfolio.py` blank→USD) — priority-2 repo fix; (b) `monitoring_reconcile`
rollback-accounting reports `rollback_failed` when the apply was never dispatched (host-gated dormant path) — **FIXED
by GFX-168 (ADR-0125), MERGED**; (c) account-less withdrawal completion advancing the wrong same-owner withdrawal on a
reference collision is **FIXED by GFX-169 (ADR-0126, PR open)**
(`correlation.py`, LOW). The six LIVE-position accounts + OAuth app publish remain host/human-gated (unchanged).

## ★ COPIER PRODUCTION ARMING PIPELINE (2026-11-17; GFX-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153; ADR-0117; repository-only PR)
Wires the missing governed production actuators + driver so the atomic arm can move #46→#48 from DARK to ARMED with
no partial arm and no stranded follower, off main `ea085ee1` on `feat/copier-production-actuators`. Removes the
`emitter_enabler=None` dead end (4 #46-pinned signed-host emitter ops + `Set-GuvfxCopierEmitter.ps1` host primitive +
`live_host_actuators` adapters, DARK-gated → `--commit` still fails closed truthfully + full rollback); adds the
ADR-0101 verifier-window arm gate (`VERIFIER_WINDOW_NOT_READY`, incl. the use-cap refusal) + teardown shred; adds the
governed single-flight `run_copier_execution_driver` + the dispatcher-ownership split (copier LIVE MODIFY/CLOSE are
`copier_governed`, excluded from `next_job`, owned only by `run_copier_mutation_dispatch`). Immediate-push/fallback/
reconciliation dedup reused (ADR-0074/0094). 3 adversarial lanes → 1 HIGH + 1 MEDIUM + LOWs fixed. Migration-free,
DARK, execution gates OFF by default. **One bounded next action:** exact-head Linux CI 5/5 + the Windows PS5.1
ParseFile gate for `Set-GuvfxCopierEmitter.ps1`, then Sponsor `GO — merge PR`. **Separate Sponsor-gated step (NOT this
PR):** deploy + certify the signed host-executor daemon + the new primitive; the single human hidden-key entry (host
key + backend verifier window opened `--max-uses 0`); the bounded live window + master trade. STOP before merge.

## ★ COPIER RUNTIME CLOSE-AUTHORITY GUARD (2026-11-16; GFX-COPIER-RUNTIME-CLOSE-AUTHORITY-GUARD-149; ADR-0115; extends PR #676)
Closes PR #676's residual RUNTIME gap: `admit_open_live` admitted a LIVE OPEN without a durable, armed
MODIFY+FULL_CLOSE path. Adds `open_close_lifecycle_armable` (gates `admit_open_live` + under-lock
`create_live_open_job`: no OPEN without modify+full-close authority, no partial-close, close-survives-expiry, and
the MODIFY/FULL_CLOSE/dispatch/transport/close-after-expiry arms); opt-in default-OFF auto-bounded
revocation-surviving FULL_CLOSE containment (copier admission + a FOURTH `allow_live_for_account` branch — **Amber**,
execution LIVE wall); and a teardown flatness proof (halts `cleanup_required` rather than DARK over an open
position). Repository-only, migration-free, DARK. Updated the ADR-0057/0094 OPEN fixtures (the Amber change
ADR-0114 deferred) + new `tests_runtime_close_authority_guard` (48 OK). **One bounded next action:** governed
adversarial review + exact-head Linux CI, then Sponsor `GO — merge PR #676`. STOP before merge.

## ★ COPIER LIFECYCLE-ARMING SAFETY (2026-11-16; GFX-COPIER-LIFECYCLE-ARMING-SAFETY-CORRECTION-148; ADR-0114; repository-only PR)
Closes the two pkt-147 #46->#48 live-demo blockers (no emitter ingest key; OPEN armable without executable MODIFY/FULL_CLOSE ->
stranded-position risk) off main `600d7f3d` on `feat/copier-lifecycle-arming-safety`. Adds a fail-closed `lifecycle_arm_contract`
(no-OPEN-without-executable-CLOSE; partial-close excluded), an atomic `arm_copier_live_lifecycle` (full DARK rollback), an
idempotent `teardown_copier_live_dark`, a value-blind standing emitter-key readiness contract + reviewed account-46-pinned
`Provision-GuvfxCopierEmitterKey.ps1`, and a hardened preflight `arm_readiness`. Migration-free, DARK, execution gates
unchanged; `tests_lifecycle_arming` 38 OK, trade_copier 1085 OK, governance green. **One bounded next action:** governed review
+ exact-head Linux CI + Windows PS5.1 gate, then Sponsor `GO — merge PR`. **Separate Sponsor-gated step (NOT this PR):** a real
arm/teardown wiring the signed-host actuators + the single hidden key entry. STOP before merge.

## ★ MONITORING HEALTH OBSERVABILITY (2026-11-13; GFX-DASHBOARD-AUTO-FRESHNESS-AND-ENROLMENT-099; ADR-0106; repository-only PR)
Read-only prod diagnosis found the scalable dynamic monitoring mechanism ALREADY exists (dynamic `capture_equity_snapshots`
`*/5` + `ingest_monitored_deals` `*/15`, flags ON; new accounts auto-appear). The 6 stale accounts are an INFRASTRUCTURE
condition (per-tenant bridges not serving — one-time repair, out of scope), not a code gap. Added the missing observability
layer off main `10f89d0d`: per-dimension freshness age (`equity_age_s`) + pure read-only `monitoring_health` rollup
(eligible/stale-by-dimension/unreachable/recovery/by_dimension) under `coverage_rollup['health']`. Additive, observation-only,
migration-free, execution gates byte-identical; enrolment 55 OK, frontend 29 OK (unchanged), governance clean.
**One bounded next action:** governed review + exact-head CI 5/5, then Sponsor `GO — merge PR`. **Separate one-time PRODUCTION
repair (NOT code):** restore the per-tenant bridges for accounts 50,53,54,56,57,58 so the existing `*/5` collector resumes
fresh reads (they then auto-recover). STOP before merge.

## ★ COPIER ONE-SHOT TASK INSTALLER (2026-11-13; GFX-COPIER-ONESHOT-TASK-INSTALLER-097; ADR-0104; repository-only PR)
Governed installer `deploy/copier-emitter/Install-GuvfxCopierEmitterOneShotTask.ps1` off main `10f89d0d` — the sole
blocker from the pkt-095 DARK deploy. PS 5.1; PLAN default; account-46 pinned (refuses 48/CZ/reserved + non-python
exe); manifest-hash + ParseFile gated; renders the reviewed template; registers the task DISABLED/triggerless;
authoritative read-back fail-closed; idempotent + rollback-on-drift; never enables/runs, never handles the key,
never alters the run-mode task. 25+1 Pester cases; bundle+packaging 44 OK; secret-scan clean; evidence-lint PASS;
Windows PS 5.1 ParseFile+Pester on a throwaway non-production windows-latest gate. Repository-only/DARK; prod stays
`355d88ab`.
**One bounded next action:** governed review and, on a Sponsor `GO`, the pinned squash-merge; then the separately
Sponsor/human-gated Windows-host rollout (stage the bundle on the #46 host, run this installer `-Apply` to register
the DISABLED task), host-local ephemeral secret, ADR-0101 verifier window, flag enable, single trigger. STOP before
merge.

## ★ MONITORING STAGE-ACCURACY FIX (2026-11-13; GFX-DASHBOARD-MONITORING-STAGE-ACCURACY-FIX-095; ADR-0105; repository-only PR)
Corrects the ADR-0103 projection deployed in PR #651 off canonical main `d800b78d`. The stage no longer gates on
`workspace_confirmed_at` (an ADR-0034 execution-arming ACK, not a monitoring-data precondition); monitored == connected
+ matched + READY endpoint + fresh equity. The production-shaped support@ cohort now reads **5 monitored / 6 snapshot
stale / 1 not connected** (#58 = SNAPSHOT_STALE, not LOGIN_REQUIRED), ending the "Monitoring 0 of 12" line that
contradicted the shown equity. Per-dimension `detail['coverage']` keeps live positions on their own axis (fresh equity
never implies positions). Every EXECUTION confirm gate is preserved and proven intact by a regression test; component
source unchanged. Migration-free; system check clean, `execution+analytics` 1908 OK, enrolment 47 OK, frontend 29 OK,
build OK, eslint clean, evidence-lint PASS, secret-scan clean. Repository-only; prod untouched.
**One bounded next action:** governed review + exact-head CI 5/5, then on a Sponsor `GO — merge PR` the pinned
squash-merge; a DARK re-deploy of the corrected projection (replacing the d800b78d projection; existing figures
unchanged) is a separate Sponsor-gated step. STOP before merge. (The 6 snapshot-stale accounts' stale bridges are a
SEPARATE infrastructure gap, not this packet.)

## ★ COPIER INDEPENDENT EMITTER ONE-SHOT ATTESTATION (2026-11-13; GFX-COPIER-INDEPENDENT-EMITTER-IMPLEMENT-093; ADR-0104; repository-only PR)
Signed host-executor op `TRIGGER_EMITTER_ONESHOT_ATTEST` off base `d800b78d`, so an authorized operator can run
account #46's emitter identity attestation WITHOUT an interactive PowerShell desktop (the #46 web workspace is
MT5-only; packet 090 proved only the backend verifier). Account-generic + Customer-Zero-refused on the wire;
account-46 pinned at the command + executor + `.ps1`. The host primitive enables a pre-installed DISABLED one-shot
task for ONE invocation and ALWAYS re-disables it in a finally (fail-closed); the entrypoint reads the ingest
secret from a host-local ephemeral key file (absent ⇒ SECRET_UNAVAILABLE), attests + POSTs once, writes a sanitised
result, shreds the key. DARK flag default OFF. Migration-free. new module 30 OK; trade_copier 947 OK;
hosted_workspace+terminal_provisioning 2764 OK (2 pre-existing env failures in untouched tests_observer_attach.py);
evidence-lint PASS; secret-scan clean. Repository-only/DARK; prod untouched.
**One bounded next action:** governed review and, on a Sponsor `GO — merge PR`, the pinned squash-merge; then (each
a separate Sponsor/human-gated step) a DARK deploy, pre-installing the DISABLED one-shot task on the #46 host,
provisioning a host-local ephemeral ingest secret, opening the ADR-0101 verifier window, enabling the flag, and the
real one-shot #46 emitter attestation. STOP before merge.

## ★ DASHBOARD AUTO-MONITORING ENROLMENT (2026-11-13; GFX-DASHBOARD-AUTO-MONITORING-ENROLMENT-087; ADR-0103; repository-only PR)
Generic idempotent monitoring-enrolment reconciler + truthful dashboard enrolment projection off canonical main
`5c1eda76`. Fixes "a newly connected account (acceptance #58) does not auto-become a dashboard data source": one
record (per-tenant `HostedExecutionEndpoint` READY) gates all three ingest paths; the ADR-0075 enrolment primitives
existed but were unwired. Migration-free; Layer-1 read-only projection (production-safe, no host contact) + Layer-2
two-level-dark reconciler (`--apply` needs `MONITORING_GATEWAY_ENABLED` + new `MONITORING_ENROLMENT_RECONCILE_ENABLED`,
reserves/registers routes only, never marks READY / contacts a host / touches Copy Trading) + default-OFF cron.
`execution` 1620 OK (+31 new), `analytics` 272 OK (no regression), frontend panel 26 OK, build OK, evidence-lint PASS,
secret-scan clean. 2-lens+ adversarial review. Repository-only/DARK; prod untouched.
**One bounded next action:** governed review and, on a Sponsor `GO — merge PR`, the pinned squash-merge; then (each a
separate Sponsor-gated step) a DARK deploy of the truthful projection, the read-only `report` dry-run, and only later
flipping the two flags for the apply backfill. STOP before merge.

## ★ BROKER-INTELLIGENCE STREAM C (2026-11-06; GFX-BROKER-INTELLIGENCE-STREAM-C-004; ADR-0080; repository-only PR)
Privacy-safe PUBLIC broker withdrawal intelligence, built ADDITIVELY on the `broker_public` engine, off main
`4408241733` (Stream B). A central disclosure layer (reason codes, complete 11-status lifecycle map, text/URL safety,
date coarsening, stage-interval chokepoint, k-anon cohort gate), a live read-only aggregation contract (three SEPARATE
lifecycle-stage durations never combined, per-stage winsorise + distinct-contributor floor, outcome rates over an
explicit terminal denominator with the rate groups k-anonymised, unconditional small-bucket suppression), a DARK
endpoint + DARK-graceful page + `robots.ts`, hardened `_broker_json`, and an idempotent `seed_public_broker_pages`
command (Pepperstone/Dominion Markets/Vantage/TradersWay, `is_published=False`). NO migration. `broker_public` 64
tests OK; full backend 881 OK; frontend eslint/build OK + vitest 3/3; 12-lens adversarial review ⇒ 11 CONFIRMED
findings all fixed + regression-pinned. DARK/default-OFF; nothing certified/published/deployed; no real
withdrawal/Gmail/broker/MT5/NAS/Wayond; no prod/dev-DB mutation.
**One bounded next action:** governed review and, on a NEW Sponsor merge GO, the pinned squash-merge of the
repository-only PR. SEPARATE / Sponsor-gated, NOT in scope: broker certification (governance path) + editorial
publication + arming `BROKER_PUBLIC_WITHDRAWAL_INTELLIGENCE_ENABLED`; and Stream D (ADR-0081).

## ★ BROKER-INTELLIGENCE STREAM B — MERGED 2026-11-06 (PR #618 squash `4408241733`; GFX-...-STREAM-B-002; ADR-0079)
Explicit withdrawal lifecycle (CONFIRMATION_REQUIRED/CONFIRMED/EXPIRED/FAILED + stage timestamps; migrations
0025/0026), a neutral advance-only correlation pass (2b), and three DARK deterministic adapters (Pepperstone,
Dominion Markets, Vantage). Repository-only, DARK; now the base for Stream C. SEPARATE / Sponsor-gated, NOT done:
operator verification + activation (`is_active=True`) of the three broker-config rows against genuine broker email.

## ★ BROKER-INTELLIGENCE STREAM B (superseded entry — see MERGED above; GFX-BROKER-INTELLIGENCE-STREAM-B-002; ADR-0079; repository-only PR)
Explicit withdrawal lifecycle (CONFIRMATION_REQUIRED/CONFIRMED/EXPIRED/FAILED + stage timestamps; migrations
0025/0026), a neutral advance-only correlation pass (2b), and three DARK deterministic adapters (Pepperstone,
Dominion Markets, Vantage) with a PII-free Pepperstone GBP-15 confirmation-required scenario. Off main `687bcbb3`;
`broker_intelligence` 816 tests OK; 12-lens adversarial review ⇒ 6 CONFIRMED findings all fixed + regression-pinned.
DARK/default-OFF; no real withdrawal/Gmail/broker/MT5/NAS/Wayond; no prod/dev-DB mutation; no deploy; no publication.
**One bounded next action:** governed review and, on a NEW Sponsor merge GO, the pinned squash-merge of the
repository-only PR. SEPARATE / Sponsor-gated, NOT in scope: operator verification + activation (`is_active=True`,
provenance OPERATOR_VERIFIED) of the three broker-config rows against genuine broker email; and Streams C and D.

## ★ COPY TRADING HOST EMITTER BUILD (2026-11-05; GFX-COPIER-HOST-EMITTER-BUILD-006; ADR-0077; repository-only PR)
The missing Windows host emitter is built, DARK, off main `4aef7bba`: read-only MT5 adapter (no order surface,
no broker credential), one-shot identity attestation + gated backend verifier, gated observe/deliver runner
(reuses ADR-0074 diff + monotonic revisions, no-late-entry via `open_time`), and an account-scoped Windows
bundle (install/uninstall/status/attest PowerShell, DISABLED task, hash manifest). Adds no model/migration; ~51
new tests green; full `trade_copier` 27F/33E pre-existing only. **One bounded next action:** governed review +
(on a NEW Sponsor merge GO) squash-merge of the repository-only PR. SEPARATE / Sponsor-gated, NOT in scope:
(a) bundle-build + vendoring + `source_sha` stamp; (b) host install + identity attestation on the live host;
(c) secure provisioning of the emitter auth material; (d) scheduler/continuous-emission enablement; (e)
ingestion/projection/dispatch/alert flag enablement + a real alert transport; (f) shadow observation; (g) live
one-order acceptance. No host access, no deploy, no credential, no enablement.

## ★ COPY TRADING HYBRID COMPLETION — FULL (2026-11-05; GFX-COPIER-HYBRID-COMPLETION-003; ADR-0074; DARK PR #612)
The full repository-side hybrid chain is now implemented and DARK: signed fast-path ingestion + named change
taxonomy + **bridge emitter** + **authoritative event→`MasterEvent` projection** (overlay; one ledger, no
competing truth; no late OPEN) + lifecycle→producer SHADOW dispatch (incl. **modeled** partial close) +
governed terminal-failure alerting **+ a default-OFF delivery outbox** + bounded nonce pruning + full
emitter→ingest→projection→lifecycle→SHADOW-dispatch→alert end-to-end tests + emitter→dispatch capacity profile.
Additive, behind FIVE default-OFF flags, execution OFF; ZERO `ExecutionJob`; no broker; Sponsor's TradersWay
position untouched. ~47 new tests (plus the first increment's) green; full `trade_copier` 27F/33E =
pre-existing only. **One bounded next action:** governed review + squash-merge of PR #612 (gates: fresh
exact-head CI 5/5, MERGEABLE/CLEAN, auto-merge OFF, zero unresolved threads). SEPARATE / Sponsor-gated (RED),
NOT in scope: (a) rollback-first DARK deploy of `trade_copier/0010`+`0011` + `reliability/0005`; (b) a
synthetic/SHADOW acceptance run behind the flags (no broker); (c) host INSTALLATION of the bridge emitter on
Windows; (d) a REAL alert delivery transport (none configured); (e) a measured host capacity profile before any
sub-second cadence. No deploy, no flag armed.

## ★ GUVFX-TIM v0.3 CANONICAL CONTRACT (2026-11-04; GFX-PKT-TIM-C2; ADR-0073; repository-only PR)
Parquet canonical candles + immutable READY-last releases + hash-bound provenance + separate point-in-time +
supersession + consumer-owned receipts + validator pinning + synthetic signature envelope (G1–G9). Strictly
additive; 006C v1 + v0.2 byte-identical; 27 tests + genuine-Parquet smoke green. **One bounded next action:**
governed review + merge of the repository-only PR, then Sponsor routing of the INFORMATION-ONLY TIM follow-up
packet (merged SHA, contract inventory, consumer requirements, fixture/validator commands, acceptance criteria,
deprecated temporary-adapter assumptions). SEPARATE / RED and NOT in scope: real source licensing + account
capacity, NAS ACL, operational signing-key custody/algorithm, and the TIM-side consumer implementation. No deploy.

## ★ LIVE READ-ONLY OPEN-POSITIONS MONITORING GATE (2026-11-04; GFX-LIVE-POSITIONS-READONLY-001; ADR-0072; DARK PR)
Default-OFF, purpose-specific read flag `MT5_LIVE_READONLY_POSITIONS_ENABLED` in the bridge `fetch_positions`
(refines #472's unconditional, undeployed de-gate) + fail-closed execution-independent emission gate. DEMO
unchanged; LIVE refused unless flagged; `order_send` unreachable from reads; adversarial matrix 1–18 green
(execution 1409 / copier+portfolio 576 green). **One bounded next action:** governed review of the DARK PR.
Then a SEPARATE Sponsor/operator gate (RED) to deploy the refined bridge bundle (behaviourally a no-op with the
flag OFF) and, one account at a time, arm `MT5_LIVE_READONLY_POSITIONS_ENABLED` — negative control #48 (withheld),
positive control #58 (positions visible; its live position NEVER modified/closed). Runbook:
`docs/LIVE_POSITIONS_READONLY_BUNDLE_AND_ROLLBACK.md`. Residual (separate decisions): host-bundle hash read-only
check; whether `deals`/`account` LIVE reads should be flag-gated too (currently ungated, out of scope).

## ★ GUVFX-TIM CONTRACT v0.2 REPOSITORY FOUNDATION (2026-11-03; GFX-PKT-TIM-C1; ADR-0070; MERGED (#604 -> main 26a2f6f0))
Repository-only / synthetic-only: 12 additive JSON Schemas + dependency-free validators + synthetic fixtures +
offline 7-day EURUSD M1 release smoke + CI lane, all green locally; existing 006C v1 schemas byte-identical.
No MT5/NAS/broker/real-data/deploy/TIM/training. **One bounded next action:** a later packet wires acquisition/publication, performs the Synology ACL assessment, and
selects the operational signing key/algorithm (replacing the injected synthetic verifier). Separate from PR #603.
## ★ COPIER HYBRID CHANGE PROPAGATION — lifecycle layer (2026-11-03; ADR-0071; DARK PR #605)
Additive, DARK, execution-OFF per-master-ticket lifecycle state machine + hybrid detection contract + bounded
rapid-cadence/latency model (flag `COPIER_LIFECYCLE_ENABLED` OFF). 74 new tests green; zero new failures vs clean
main. **One bounded next action:** governed review of the DARK PR. Deferred, each a SEPARATE gate (do NOT bundle):
a signed account-scoped event-ingestion endpoint + bridge emitter (API/host surface — needs its own ADR); wiring
the lifecycle decision to the producers; alert delivery for ENTRY_FAILED_FINAL / CONTAINED_FAILURE; and a REAL
measured capacity profile before any sub-second cadence. Copy Trading stays PAUSED; #46 untouched; execution OFF.
Runbook: ADR-0071.

## ★ WINDOWS HOST RECERTIFICATION + CAPACITY GUARD (2026-11-03; ADR-0069; DARK PR ready)
The MT5 box was upgraded (8c/16L/64 GB; `SAFE_FOR_12` is stale pre-upgrade). A physical-host-wide capacity guard
(`HostCapacity` + fail-closed allocator check, flag `HOSTED_HOST_CAPACITY_GUARD_ENABLED` OFF) is built + green
(13 tests incl. a race). **One bounded next action:** governed squash-merge → rollback-first DARK backend deploy →
`set_host_capacity --host-key 100.79.101.19 --max 20 --apply` (records basis+audit) → arm the flag → raise node2
`max_accounts` 12→16 → provision #54–#57 ONE AT A TIME with host observation to `READY_FOR_LOCAL_BROKER_LOGIN`
(stop at the MT5 login screen; Nuno logs in locally). Separate standing P0: RDS CAL grace ~2026-12-07 estate-wide
session cliff. Copy Trading stays PAUSED; #46 untouched; execution OFF. Runbook: ADR-0069 + HANDOFF 2026-11-03.

## ★ BROKER CATALOGUE V3 (2026-10-30; ADR-0068; DARK PR ready)
Repository mechanism for promoting ACTIVE v2 → v3 is complete and DARK: fail-closed carry-forward-active builder +
two account-independent host ops (STAGE/ATTEST) + two ASCII `.ps1` + attest wiring + exact-inventory activation gate.
Approved-byte immutable pins captured for TradersWay + Vantage. **One bounded next action:** governed squash-merge +
rollback-first BACKEND deploy, then the human-gated live sequence — build DRAFT v3, **redeploy the Windows host
dispatcher/service (RULE 1/8/9)**, stage + attest, activate v3, disposable-workspace accept. Production stays v2
ACTIVE / no DRAFT until then. Runbook: `docs/BROKER_CATALOGUE_V3_RUNBOOK.md`.

## ★ GBP REALIZED CONVERSION UI (2026-10-30; ADR-0066 follow-up; PR pending)
The per-account performance strip showed native GBP realized P/L with no BoE disclosure (the backend already converts).
Fixed frontend-only: single non-USD account renders converted USD primary + native secondary + payload-sourced BoE
disclosure (helper `lib/realized-fx`), with an honest "conversion unavailable" fallback; ALL stays PARTIAL. No backend
change; helper 7 + dashboard component tests green; tsc + build green. **One bounded next action:** governed squash-merge
+ rollback-first FRONTEND deploy (no migration, no backend), then Nuno supplies authenticated screenshots for final UI
acceptance. Markers: `GBP_REALIZED_CONVERSION_RENDERED`, `FX_SOURCE_AND_DATE_DISCLOSED`, `ALL_ACCOUNTS_REMAINS_PARTIAL`.

## ★ NOTIFICATION PROVENANCE + COOLDOWN RECOVERY (2026-10-30; ADR-0067; PR pending)
Historical/monitoring ingestion must never announce externally-executed trades as GuvFX automation (39 false cards
already sent: 37 #46, 2 #49). Fixed: strategy-result notifications require a verified same-account GuvFX execution-job
link at every boundary (candidate, customer enqueue, dispatch); linkage account-scoped. Cooldown now clears on a
successful recovery. #46 reconciled to exactly 49 closed (source=DB, exact). Full execution/customer/intelligence
tests green; execution untouched. **One bounded next action:** governed squash-merge + rollback-first BACKEND deploy
(no migration; no frontend), then production acceptance (confirm no new candidates for external trades, recovered
accounts scheduled, 0 broker orders). Markers: `NOTIFICATION_PROVENANCE_TRUTHFUL`, `RECOVERED_ACCOUNTS_SCHEDULED_IMMEDIATELY`.

## ★ DASHBOARD INGESTION CLOSURE + GBP REALIZED + OPEN TRADES UX (2026-10-29; ADR-0066; PR pending)
All six accounts ingested and reconciled source→DB (deposits correctly excluded from trading P/L). Single-currency
GBP realized metrics now convert+disclose for #49/#52 (ALL unchanged, no silent mixing); Open Trades tile is
height-stable (matches Market Focus desktop/tablet; capped internal scroll mobile; a11y + truncation). Backend 82/249
+ frontend 20 tests green; build green. **One bounded next action:** governed squash-merge + rollback-first deploy of
BOTH changed images (backend + frontend; no migration needed for this PR — `trading/0022` already deployed), then
authenticated production acceptance per account. Execution untouched. Marker: `DASHBOARD_METRICS_TRUTHFUL`.

## ★ DASHBOARD TRADE-HISTORY INGEST — DEPLOY + ARM (2026-10-29; ADR-0065; PR pending)
Root cause of the "0 trading / N/A metrics" dashboard was found and the durable repair is implemented+tested:
monitoring-only accounts never had their broker closed-trade history ingested (`SYNC_POSITIONS` enqueued only
for open-plan accounts). Account #46's 48 real closed trades (+$163.92) are already ingested via one read-only
sync; the new `ingest_monitored_deals` command + `deploy/monitored-deals` cron make it durable (DARK until
`MONITORED_DEALS_INGEST_ENABLED`). Additive, idempotent, no order path; 8 tests green; entrypoint inventory
updated. **One bounded next action:** single-owner backend deploy of the PR, then install the cron and set
`MONITORED_DEALS_INGEST_ENABLED=1` (backend recreate). THEN the single remaining gate: a Sponsor-gated update of
the four STALE bridges (#48/#49/#51/#52 — `account_not_demo` on the live deals read; see KNOWN_ISSUES) so their
history becomes readable; the cron ingests it automatically afterward. Frontend unchanged. Marker:
`DASHBOARD_TRADE_HISTORY_ROOT_CAUSE_FIXED`.


## COPY TRADING — EXECUTION-OFF PRODUCTION READY (2026-10-29)

Canonical `193348f5` is deployed; rollback evidence is verified; required Copy Trading migration `0007` is
applied; all six founder catalogues are fresh; all 30 ordered directions are available with SAFE-EXACT-only
discovery persistence; follower-specific gold sizing is validated; and the SHADOW canary/regression suite passed.
All execution flags remain OFF and `46→48` remains the sole verified execution map. **One bounded next action:**
human review/pinning of blocked AMBIGUOUS/materially different directions (especially Pepperstone #49 and Vantage
gold alternatives) without creating execution authority. LIVE execution requires a separate explicit Sponsor
authorization and is not part of this state. Marker: `COPY_TRADING_EXECUTION_OFF_PRODUCTION_READY`.

## ★ COPY TRADING — UI TRUTHFULNESS (2026-10-29; ADR-0064; PR #592 merged)
Closes two audit-found gaps so the read-only Copy Trading UI never reads as more ready than it is: execution
status/banner DERIVED LIVE from the execute flags (not a constant; OFF output unchanged, "DEMO EXECUTION
ARMED" when armed), and the monitoring overview now shows per-follower "not execution-ready — &lt;reason&gt;"
using the SAME fail-closed readiness as the config page. Additive; no model/migration/flag/execution change.
74 backend UI tests green (incl. an adversarial armed-DEMO guard); frontend green; adversarial review NO
CRITICAL/HIGH. Merged to `main` via PR #592. **One bounded next action:** a single-owner production deploy of
this UI change (backend + frontend rebuild/recreate, no migration) once the concurrent execution-OFF closure is
confirmed idle — the deployed backend remains `193348f5`; execution OFF; banner accurate while flags OFF.

## ★ COPY TRADING — ACCOUNT-SCOPED SYMBOL VISIBILITY (2026-10-29, DARK PR, repo-only; ADR-0063)
Execution-free capability to make ONE Market Watch symbol visible on ONE account's OWN identity-verified
terminal (bridge op `ensure_symbol_visible` + `POST /mt5/ensure-symbol-visible`; governed
`manage.py ensure_symbol_visible` with dry-run default, identity firewall before+after, fail-closed,
secret-free audit). Unblocks #50 `XAUUSD.std` (headless terminal had no supported Show path). No order-path
code; no `ExecutionJob`/order/trade; flags OFF. 23 new + 130 existing bridge/order-safety tests green; no new
migration. **One bounded next action:** separate Sponsor GO to run the documented production sequence
(`docs/ENSURE_SYMBOL_VISIBLE_RUNBOOK.md`): dry-run → `--commit` for #50 `XAUUSD.std` → `sync_broker_instruments
--account 50`. Execution OFF; production unchanged.

## ★ COPY TRADING — REVIEWED MAPPING CONTROLS (2026-10-27, DARK PR, repo-only)
Adds a human discovery-approval layer to `InstrumentMapping` (`review_status`/`reviewed_by`/`reviewed_at`/
`review_evidence_ref`/`review_note`, migration `trade_copier/0007`) + a governed `--safe-exact-only` mode on
`refresh_instrument_mappings` that persists ONLY reviewer-approved SAFE-EXACT candidates, kept strictly
separate from execution authority (never marks VERIFIED, never writes `CopierSymbolMap`; `InstrumentMapping`
stays off the execution path — ADR-0062). 345 trade_copier tests green; migration reverses cleanly on PG15.
**One bounded next action:** separate Sponsor GO to persist the 12 reviewed non-Pepperstone directions in
production (Pepperstone #49 excluded/MATERIAL-RISK; acct 50 not gold-ready). Execution OFF; production unchanged.

## WITHDRAWAL INTELLIGENCE AUTO-REFRESH RECONCILIATION — PR READY (2026-10-26, DARK, repo-only)
Upstreams the live production hotfix `ee0697a` (WI auto-refresh, never on main) onto current main so the Copy
Trading #581/#582 DARK deploy can proceed without regressing live Withdrawal Intelligence. 15s visibility-gated
polling (Section/Panel/History) + load-once stale protection + unmount cleanup (+ a restored mounted-guard on
Panel/History). No backend change; 39 focused tests green. **One bounded next action:** merge-GO review, then the
Copy Trading deploy rebases on a main that no longer diverges from prod. Auto-merge OFF; production untouched.

## ★★★ MT5 MASTER/FOLLOWER COPIER — backend foundation ENGINEERING COMPLETE + DARK (2026-10-20, PR #528)
Packet `GUVFX_MT5_LIVE_MASTER_FOLLOWER_COPY_TRADING` (P0; PD scope GO = DARK observer-first; ADR-0051).
`trade_copier` app: **PR A** read-only master observer + append-only event ledger (+additive bridge sl/tp
read field); **PR B** follower config + replication **intent** engine (sizing/symbol-map/SL-TP translation/
idempotency) that creates **ZERO ExecutionJobs**. All DARK (default-OFF flags); `trade_copier` 64 tests +
full regression **6188 OK**. PR #528 open, auto-merge OFF, **merge gated on governance ratification**;
**Activation NO-GO**; no prod deploy/migration. **LIVE follower execution NOT authorized (RED); LIVE
follower close/SL-TP has NO bridge path (demo-locked).** Monday demo = LIVE master read-only observation +
DEMO/shadow followers, clearly labelled (packet §15 fallback) — a genuine LIVE-money copy demo is NO-GO.
**One bounded next action:** build **B-exec** — the gated DEMO `ExecutionJob` creation from recorded
intents (enqueue-only, DEMO followers only, LIVE blocked) — then PR C (Copy Trading UX) and PR D
(cross-broker cert + real-MT5 DEMO rehearsal; infra reachable: VPS + bridge :8788 up 2026-10-20).
Detail: `docs/MT5_COPIER_DAY1_CAPABILITY_MAP.md`, `docs/ADRs/0051-mt5-master-follower-copier.md`.
## ★★★ BROKER INTELLIGENCE CUSTOMER PILOT — ENGINEERING COMPLETE + DARK-MERGED, ACTIVATION NO-GO (2026-10-20, main `8125770f`)
Seven DARK PRs (#522–#527) complete the multi-account customer subsystem (§2–§6) + public privacy posture. Report:
`docs/GUVFX_BROKER_INTELLIGENCE_CUSTOMER_PILOT_REPORT.md`. All flags default OFF; no prod migration/activation. The
genuine TradersWay external-withdrawal pilot is **BLOCKED on the raw genuine RFC822 evidence** (not in repo; not
fabricated — the parser has a structural no-prose→EXTERNAL invariant) and on operator certification
(`CERTIFIED_BROKERS` empty). **One bounded next action:** the Sponsor/ops provide the genuine withdrawal RFC822 (or
run `extract_sanitised_fixture` on the production blob) so the EXTERNAL_WITHDRAWAL classifier can be certified against
genuine evidence — every other §6 step is gated behind that. Activation (public metrics, routing/attribution/
consent flags) remains PM/Sponsor-gated behind genuine data + scoring/consent governance + migration-first deploy.
## ★★★ WV1 BOARD-DEMO CRITICAL PATH — DELIVERED + DARK-MERGED, PRODUCTION NO-GO/GATED (2026-10-20, main `2d6c3f1a`)
Four DARK PRs (#530–#533) make Withdrawal Intelligence a functioning, visible demo: certified external-withdrawal
parser; owner-attributed/account-UNRESOLVED schema+correlation (ADR-0050, mig 0016); owner-scoped member API+UI;
isolated board-demo env (seed + demo-visible flag + env plumbing). **The genuine-evidence blocker is RESOLVED** — the
pilot pair IS in the prod evidence store (authenticated, 33m01s, owner-29/account-UNRESOLVED) and the parser is
certified against it (read-only, RULE-11). Report `docs/GUVFX_WV1_FRIDAY_BOARD_DEMO_REPORT.md`; runbook
`docs/WV1_BOARD_DEMO_RUNBOOK.md`. **One bounded next action:** run the Board demo per the runbook on the isolated demo
DB (Monday 2026-10-26). Production activation stays human-gated: **G1** prod migration 0011→0016 NO-GO until off-host
DB-recovery verified restore; **G2** production certification needs a genuine Sponsor-initiated withdrawal observed
live (GuvFX never initiates/confirms/cancels); **G3** Google OAuth publish; **G4** confirm the WAYOND preview surface.

## ★★★ T1 SOURCE-AWARE IDENTITY — MERGED, NOT DEPLOYED. `T1_PRODUCTION_DEPLOYMENT_NOT_AUTHORIZED` (2026-10-13, PR #495)
`T1_IMPLEMENTATION_COMPLETE` + `T1_CERTIFIED_IN_TESTS` + `T1_MERGED` (`main` `48db801`, CI 10/10). DARK-deployment
readiness assessed (read-only prod inspection + isolated rehearsal): **GO conditional on a controlled maintenance
window** — mixed-version is UNSAFE so deploy = stop listener → migrate → recreate backend+listener (watermark
catch-up; flag stays OFF). Runbook + report: `docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md`,
`docs/T1_PRODUCTION_DARK_DEPLOYMENT_READINESS.md`.
**CATCH-UP COMPLETENESS (readiness HIGH-1) — code correction DONE + certified DARK (R1+R2, 2026-10-14, PR #497).**
`catch_up` paginates beyond 200 and resumes from a durable per-provider CHECKPOINT (migration **0012**,
watermark-backfilled, DARK — path now `0009→0010→0011→0012`); bounds pages/wall-clock/flood-wait. **R2:** the
checkpoint is the highest SAFELY-ACCOUNTED boundary — never advances past the earliest unaccounted (ignored/
non-genuine) retrieval; FloodWait rejects oversized server waits (no premature retry); migration 0012 init is gated by
the read-only `reconcile_catchup_checkpoint --gate` (DB can't prove historical completeness). Two renewed adversarial
reviews: R1 4 + R2 3 confirmed defects fixed + re-verified. **PR #497 MERGED to `main` (`ac4f6b4`, squash, PD-authorized,
CI 10/10) 2026-10-14 — still DARK, NOT deployed, migration 0012 NOT applied to prod.** Overall production DARK-deployment
remains **NO-GO**, gated by **HIGH-2 (production DB recovery)** — now being addressed by the DB Recovery Foundation below.
One bounded next action: **progress the DB Recovery Foundation → then PD governs production DARK deployment separately.**

## ★★★ DB RECOVERY FOUNDATION — ENGINEERING+DESIGN DONE, ACTIVATION NO-GO (2026-10-14, DARK; R3)
Addresses HIGH-2. Design + certified DARK tooling (`docs/DB_RECOVERY_FOUNDATION.md`, `ops/recovery/`, isolated cert
**97/97** = 64 recovery + 20 provisioner + 13 cleanup, least-privilege role). **R3 correction (final bounded safety):** the
privileged provisioner `tests/setup_isolated_cluster.sh` now `initdb`s its OWN dedicated ephemeral cluster (private
socket, no TCP) instead of doing DDL against a shared cluster; setup AND teardown require the production id and act
only on the stamped ephemeral dir they own; `tests/certify_provisioner.sh` (20 cases) certifies the trust
boundary. **R3 CLOSEOUT (two harness-safety MEDIUMs):** subshell-safe cleanup tracking via `tests/eph_tracking.sh`
(a `$(mktroot)` subshell no longer loses the trap's root list) + `tests/certify_cleanup.sh` (6); teardown now
**verifies the postmaster stopped before any `rm`** (refuse + preserve evidence otherwise). R2 (retained): independent harness attestation; per-database restore-target authorization; encrypted-archive
FORMAT verification; `--gate` vs `--gate-usable`; enforceable `ulimit -f` ceiling. PR #498 DARK,
NOT merged, auto-merge OFF. **`PRODUCTION_BACKUP_ACTIVE` / `PRODUCTION_RESTORE_TESTED` BLOCKED.** Remaining Sponsor decisions (none done here):
(1) provision **off-host** storage (NAS/object store); (2) resolve the **root FS 96%** P0 (expand / governed prune of
~1.7 GB stale dumps); (3) authorize an automated backup schedule + its passphrase secret; (4) decide if sub-hour RPO
(→ PITR) is required; (5) OVH snapshots for host-loss DR; (6) optional `data_checksums` + audit-retention policy.
**Do NOT** create/run a production backup or restore, change PITR/WAL/DB config, or recreate containers.
**Do NOT** deploy, apply prod migrations, switch the Telegram channel, reset the watermark, restart the listener, or
change any flag. The Telegram **source switch remains a separate, future Sponsor-authorised cutover packet**
(`docs/T1_SOURCE_AWARE_IDENTITY.md`: reset watermark via `onboard_provider --reset-watermark`; set
`SIGNAL_INTAKE_CHAT_AWARE_DOWNSTREAM_ENABLED=1`; ONE continuous repurposed provider).


## ★★★ WITHDRAWAL V1 — ENGINEERING COMPLETE; CONTINUOUS INGESTION LIVE; EVIDENCE-BLOCKED on the positive classifier (2026-10-13)
All engineering DONE and DARK (PR1 #487 … PR4 #490, #493 — MERGED+DEPLOYED). **Superseded/completed next-actions
corrected:** continuous read-only **dual-broker ingestion is LIVE + CERTIFIED** (`BROKER_INTELLIGENCE_INGEST_ENABLED=1`
in backend-only `broker_intel.env`; systemd `guvfx-broker-ingest.timer`, 5-min flock; `DUAL_BROKER_CONTINUOUS_INGESTION_PASS`),
and **IS6/acct47 broker identity is already BOUND** (id=2). Do NOT re-arm ingestion or re-run that onboarding.
**The ONE remaining item is a Sponsor/human act — GuvFX never initiates/confirms a transaction:**
1. **A genuine external withdrawal** (IS6 USD 10 and/or TradersWay), Sponsor-initiated, to certify the positive
   `EXTERNAL_WITHDRAWAL` classifier. Withdrawal V1 **remains EVIDENCE-BLOCKED** for positive external-withdrawal
   classification until one exists: parsers emit only DEPOSIT/INTERNAL_TRANSFER/UNKNOWN and **0 `Withdrawal` rows
   surface** (expected). Do not alter `BROKER_INTELLIGENCE_INGEST_ENABLED`, the 5-min timer, or enable withdrawal
   correlation / customer-facing withdrawal UI.

## ★★ CONSOLIDATED PACKET (Sponsor, 2026-10-08) — P0 = Withdrawal Intelligence V1, TradersWay primary pilot
**Immediate target: `TRADERSWAY_WITHDRAWAL_PILOT_READY`** — then STOP and ask the Sponsor to perform a genuine external
withdrawal (GuvFX NEVER initiates/confirms a financial transaction). Done so far: WP1✓ WP2✓ WP3a✓ (all MERGED +
DARK-DEPLOYED + certified); WP4 (TradersWay parser #1 + transaction classification + internal-transfer NEGATIVE test +
token redaction) BUILT, in review → PR→deploy. Design: `docs/WITHDRAWAL_V1_EMAIL_ARCHITECTURE.md`.
**Build order (DARK, governed):** WP4✓ WP5✓ (correlation, #473) WP6✓ (metrics #474 + member UX #475) and **WP3b✓
standalone ingestion worker + Gmail OAuth (readonly) connection flow + encrypted credential store** — on branch
`feat/gmail-ingestion-worker` (`c2676af`), synthetic-certified + adversarially reviewed, **not yet merged/deployed**;
see `docs/GMAIL_INGESTION_CONSENT_READY.md`. **Remaining before pilot-ready:** (1) a GENUINE external-withdrawal email
sample to build+certify the positive `EXTERNAL_WITHDRAWAL` classifier — the parser structurally emits only UNKNOWN/
INTERNAL today, so no `Withdrawal` is produced yet (biggest gap); (2) Google Cloud OAuth client + backend credential
provisioning (human); (3) real readonly consent for `nrfda1111@googlemail.com` (human); (4) deliberate arming of the
connect → ingest → correlation → metrics → UX flags with verification at each step.
Sample-independent work is complete; live receipt gated on Gmail OAuth consent (human) + a genuine external-withdrawal
email. **Processing-duration (broker ack→processed) is V1's metric; funds-receipt is separate; no completion ⇒ PENDING,
never FAILED.** Public WAYOND scoring OUT. Targets unchanged (demo 5–7 / pilot 7–10 working days).
**T1 Telegram (separate, must not block V1):** new channel `-1003840218545` (format-correct from `t.me/c/3840218545/11`);
A2 source-aware dedup `(provider, chat_id, message_id)` + chat-aware PendingSignalApproval — Sponsor-APPROVED, build as
governed PR; switch gated on live-verify (BLOCKED: 2nd Telethon client risks `AuthKeyDuplicatedError` → needs a
controlled listener-maintenance window or Sponsor out-of-band verify), parser-compat, dedup+replay cert.
**OUTSTANDING SPONSOR:** (a) T1 live-verify method (listener-maintenance window vs out-of-band); (b) **Gmail OAuth
consent** for `guvfx01@gmail.com`/`nrfda1111@googlemail.com` (create Google Cloud OAuth client + grant readonly —
human); (c) ingestion-service deploy sign-off; (d) genuine external-withdrawal email (after pilot ready); (e) Part-C
first-LIVE-monitoring cert account (support@, Add Account→Live, not 43/44/45); (f) **LIVE read-only monitoring bridge
deploy** — operational safety gate + maintenance plan to redeploy Account 46's per-tenant bridge (code merged on
`feat/live-readonly-monitoring`; backend is DARK-safe to deploy first; bridge restart = operational mutation, NOT done;
prereqs: guarded-attach armed, `MT5_ALLOW_LIVE` unset, per-tenant only, flat window — see
`docs/LIVE_READONLY_MONITORING_SAFETY_DESIGN.md` §7).

## ◆ BROKER SERVER ENVIRONMENT GOVERNANCE (2026-10-12) — corrective PR open, DARK; unblocks IS6 LIVE onboarding
Fixes first-registration env poisoning (`IS6Technologies-Live` pinned `demo`, blocking IS6FX LIVE `51763830`).
Catalogue-authoritative resolution + `environment_source` + mig `0020` + strict DARK flag; regression 1615 OK.
Doc: `docs/BROKER_SERVER_ENV_GOVERNANCE.md`. **One bounded next action:** Sponsor reviews the corrective PR and the
§C governed-correction plan; merge is DARK-safe, but the prod correction (re-point `IS6Technologies-Live`→live +
decide the 3 inactive demo accounts + TradersWay case-collision merge) and any strict arming are **separate
Sponsor-gated packets** and MUST NOT run without explicit approval. Does not displace P0 (Withdrawal V1).

## ★ PROGRAMME PIVOT (Sponsor, 2026-10-07) — finish MINIMUM LIVE monitoring cert, then P0 = Withdrawal Intelligence V1
Complete ONLY the minimum LIVE work to prove: fresh LIVE account created via UI → provisions → CONNECTED/MONITORING
→ balances/equity/positions visible → automated execution impossible. **Then STOP all LIVE feature expansion** and
pivot to **Withdrawal Intelligence V1** (investor-demonstrable 5–7 working days; production pilot 7–10). Do NOT start
LIVE execution/ceremony/recovery activation, Cold-Boot V2, broker-catalogue waves (E/F) or discovery UX until
Withdrawal V1 reaches the investor-demonstrable milestone. Plan: `docs/WITHDRAWAL_INTELLIGENCE_V1_PLAN.md`.
**Phase A status:** environment ready + certified-path proven on the deployed backend; AWAITING the Sponsor to
create the fresh LIVE cert account via the UI (support@, Add Account → Live; not acct 43/44/45; do NOT log in until
monitoring enabled). Cert flags: `HOSTED_LIVE_MONITORING_ENABLED=1`, recovery/execution OFF, self-connect OFF; no
authz; no MT5_ALLOW_LIVE; no order. **Withdrawal V1 immediate Sponsor deps:** pilot broker = TradersWay (approved) + real sample emails
(REQUESTED+COMPLETED) + pilot-mailbox decision + ingestion-service deploy target (plan §13).
**STATUS (2026-10-07):** WP1 **MERGED #464 (`f37ca0f`) + DARK-DEPLOYED + verified** (`broker_intelligence` app +
`BrokerEmailAlias` + mint/retire hooks + DARK flag `BROKER_EMAIL_IDENTITY_ENABLED`, mig `0001` applied; flag OFF,
0 rows, backend healthy). Review → 1 CONFIRMED HIGH fixed (`a39f27e`): retire hook savepoint-isolated so a DB
error can't silently revert the tombstone; regression added. **WP2 (evidence + event/withdrawal schema) BUILT
(DARK), awaiting review→PR→deploy:** `EvidenceBlob` (content-addressed write-once, pointer-not-inline), `BrokerEvent`
(append-only evidence; DB trigger blocks evidential edits, only `correlation_status` mutable; money Decimal; nullable
= never fabricated; provenance SYNTHETIC-default), `Withdrawal` (durable, idempotent partial-unique), mig `0002` +2
triggers. **WP2 MERGED #465 (`f33779e`) + DARK-DEPLOYED + CERTIFIED** (mig 0002; 4 immutability triggers live; tables
0/0/0; flag OFF; review 2 CONFIRMED (MED+LOW) bulk-delete-bypass fixed pre-PR via BEFORE-DELETE triggers). **NOW: WP3
isolated ingestion service** (MailSource + alias→account resolver + raw-store + parser invoke; separate deploy, own
mailbox credential via `core/credentials.resolve_secret`, no trading coupling) → WP4 parser → WP5 correlation/metrics
→ WP6 UX. Targets unchanged: investor-demo 5–7 working days / pilot 7–10.
correlation/metrics → WP4 APIs → WP5 UX → WP6 isolated ingestion skeleton. **T1 Telegram migration = STOPPED
(`SIGNAL_SOURCE_SAFETY_AMBIGUITY`):** `AcquiredMessage` dedup lacks chat_id → new-channel ids (low) collide with
recorded 15–889 → signals would be dropped; smallest fix = add chat_id to the dedup; awaiting Sponsor authorize-fix
+ confirm new immutable channel ID.

## ▶ Stream D (Real/LIVE MT5) — D1–D4e SHIPPED/DARK; NEXT = first LIVE-MONITORING cert (2026-10-07)
**D4e (dedicated LIVE-recovery flag) built+reviewed+DARK:** new `HOSTED_LIVE_RECOVERY_ENABLED` (default OFF)
decouples LIVE infrastructure recovery from LIVE monitoring — `liveness_recovery._live_recovery_enabled()` now
reads the dedicated flag, not `HOSTED_LIVE_MONITORING_ENABLED`. Monitoring ON ≠ recovery ON; recovery OFF ⇒ LIVE
recovery inert; DEMO + flag-off byte-identical; review 0 code defects (1 LOW flag-name-collision, mitigated by
docstrings). Regression 2805 OK. **D4e MERGED #457 `e937f13` + DARK-DEPLOYED + CERTIFIED** (image `5703cecc`;
rollback `rollback-preD4e`=`c3845f40`; no migration; decouple proven — demo masters ON but LIVE recovery OFF).
**UPDATE 2026-10-07 — first cert attempt surfaced a prerequisite defect (Account 44).** The Sponsor created a
"Live" hosted account via the UI but it persisted as DEMO (`is_demo=True`): the hosted Add-Account path ignored D2's
`account_type` (frontend demo-locked + backend `is_demo` default True + `BrokerServer` default env=demo). No safety
breach (fail-closed; 0 ExecutionJobs; 25/35/36 intact; monitoring never enabled). **Stream D5 (built, branch
`fix/hosted-live-onboarding-account-type`) fixes it end-to-end** behind DARK `HOSTED_LIVE_ONBOARDING_ENABLED`
(creation gate only). **D5 MERGED #459 `9b67c07` + DEPLOYED (BE `66dfbdc4` + FE `c69a0af4`) + CERTIFIED; gate ARMED;
Account 44 REMOVED (Model-A lifecycle; `Tradersway-Live` server corrected→LIVE); monitoring/recovery/execution OFF.**
**UPDATE 2026-10-07b — the replacement (Account 45) ALSO came out DEMO + provisioning stalled → recovery D5.1 +
capacity-leak fix (branch `fix/hosted-capacity-leak-and-d51`, review 0 confirmed, regression 2825 OK).** (A) D5's
LIVE gate never reached MULTI-account users (the `multiple_accounts` journey omitted `live_onboarding_available`);
(B) node-2 counted full because 5 tombstoned accounts' workspaces still held slots (Stage-2 SUCCEEDED didn't
release `execution_node`). Fixes: expose the gate on the chooser response (backend-only); release node slot +
retire endpoint on decommission SUCCEEDED (gated, idempotent) + defensive allocator count + `reclaim_node_allocations`
+ `hosted_capacity_report`. **Single next action:** merge → backend deploy → **data-ops** (remove Account 45 via
Model-A; reconcile the 3 case-variant TradersWay servers to one canonical LIVE after proving no active dep; run
`reclaim_node_allocations --apply` to free the 5 tombstone slots after eligibility) → verify node-2 reusable
capacity + zero unexpected tombstoned allocations → **STOP; Sponsor creates the next fresh LIVE account via the
now-truly-fixed UI** (Add Account → Live; real server; DO NOT log in until monitoring enabled) → then the first
LIVE-monitoring cert per `docs/FIRST_LIVE_MONITORING_RUNBOOK.md`
(config: LIVE monitoring ON, LIVE recovery OFF, LIVE execution OFF, self-connect
OFF; first account = a FRESH Model-A instance, NOT acct43, real MT5 zero/negligible balance; cert target =
provisioning→human login→exact LIVE identity/env match→CONNECTED/MONITORING→balances/equity/positions/manual-trade
visibility→dashboard/analytics, while PROVING automated execution impossible; no real order). Activation of that
config is a SEPARATE Sponsor step — do NOT enable. In parallel (design/read-only ONLY, NOT implemented): the
Broker Email Identity stream (`docs/BROKER_EMAIL_IDENTITY_DESIGN.md`) — one opaque never-reused
`<opaque>@accounts.guvfx.com` alias per Model-A instance; journeys (A) connect-existing, (B) open-new
(alias minted before brokerage registration, MT5 bound back later); NO mailbox ingestion yet. After LIVE
monitoring cert, priority = BrokerEmailAlias → BrokerEvent/Withdrawal foundation → isolated email ingestion →
Withdrawal Intelligence V1. Streams E/F + P2 decommission fix stay QUEUED unless prerequisites. Cold-Boot V2 paused.

## ▶ (SUPERSEDED by the line above) Stream D D1–D4d — SHIPPED + DARK-DEPLOYED + CERTIFIED (2026-10-07)
Sponsor-governed, each sub-PR DARK + adversarial-reviewed + CI + DARK-deployed, independently rollbackable.
MERGED + DARK-DEPLOYED + CERTIFIED: **D1** centralized `account_policy` (#449); **D2** explicit required
Add-Account `account_type` (#450, `cce9d04`); **D3** LIVE monitoring (#451, `HOSTED_LIVE_MONITORING_ENABLED`);
**D4a** `LiveExecutionAuthorization` model + `is_live_execution_authorized` + readiness condition-11 (#452, mig
0034); **D4b** router/exec + per-runtime `MT5_ALLOW_LIVE` + bridge rails (#453, `HOSTED_LIVE_EXECUTION_ENABLED`);
**D4c** the explicit HUMAN ceremony + revoke/disarm + arm-gate + material-change invalidation (#454, `0c90695`).
All flags DEFAULT OFF; DEMO + flag-off byte-identical (proven); no authorization exists in prod (0 rows); no real
order possible. **D4d** (built, branch `feat/stream-d4d-live-recovery`): widen the two PURE-INFRA recovery
predicates — `liveness_recovery` (terminal relaunch) + `session_reconciler` (RDS session restore) — from
demo-only to (demo OR clean-LIVE with a VALID §3 authz) via the shared `_armed_and_matched` gate + both candidate
queries, behind `HOSTED_LIVE_MONITORING_ENABLED`; recovery restores INFRASTRUCTURE ONLY, never creates an authz
and never arms. Adversarial review **0 confirmed** (3 raised, all REFUTED); adopted the one LOW defense-in-depth
suggestion: a LIVE candidate must ALSO hold a currently-valid §3 authz (`_is_live_authorized`), so
revoked/unapproved/mismatched/UNKNOWN/materially-invalidated LIVE accounts are fail-closed. `capability_recovery`
LEFT demo-only (writes AllowLiveTrading=1 — Amber). **D4d MERGED #455 `496e20a` + DARK-DEPLOYED + CERTIFIED**
(backend image `c3845f40`; rollback `rollback-preD4d`=`2c0320ba`; `--force-recreate --no-deps guvfx-backend`, no
migration, no `--remove-orphans`; certified DARK no-op — all LIVE flags False, demo recovery byte-identical, live
recovery inert, authz rows=0). **Single next action:** STOP — the D4a→D4d DARK foundation is COMPLETE; await an
explicit Sponsor decision to cross any activation boundary. Invariants held: no real-money order; self-connect
OFF; Account 33 quarantined; Cold-Boot V2 paused; entitlement 20; 25/35/36 untouched. **Amber (future Sponsor decision, NOT defects):** optional dedicated
`HOSTED_LIVE_RECOVERY_ENABLED` to decouple recovery from the D3 monitoring flag; P4-c re-assessment of LIVE
self-connect session restore when the self-connect flag is eventually armed. **STOP (genuinely new Sponsor-level
live-money decisions):** enabling LIVE monitoring/execution for a REAL account, making the ceremony available for
real execution, granting a prod runtime `MT5_ALLOW_LIVE`, selecting the FIRST LIVE account (per the D1-checkpoint:
a fresh Model-A account, monitoring-only, NOT Account 43), the `capability_recovery` LIVE widening, or any real order.

## ▶ Cold-boot recovery P0-P5 DEPLOYED + probe-only CERTIFIED; reboot-READY pending flat window + arm (2026-09-30)
Sponsor-authorized deploy DONE: (1) P4/P5 backend deployed DARK (mig 0014, flags present+OFF, 25/35/36 untouched);
(2) PROBE_SESSION host-deployed (staged .ps1 PARSE_OK -> libs -> dry-run VERIFY_SCRIPTS_OK+parity -> restart
GuvFXHostedExecutor; real probes 25/35/36->DISCONNECTED accurate); (3) reconciler cron `*/5` installed (DARK no-op
verified). **Probe-only PRODUCTION CERTIFIED** (`HOSTED_SESSION_RECONCILER_ENABLED=1` in hosted-executor.env,
backup `.preSESSIONRECON`; 2 idempotent cycles: 25/35/36 skipped_healthy, 1 stale ws->DISCONNECTED->skipped_not_armed
= ZERO self-connect/decryption, nothing altered). Fresh gates: bridge-health GREEN, identity/magic/sizing GREEN
untouched, recovery-readiness GREEN; flat-estate = reboot-TIME WAIT (25/35/36 live-trading, not flat now).
**`FASTHOSTS_UPGRADE_REBOOT_READY` (deployment+subsystem) = GREEN but CONDITIONAL** on a fresh authoritative
immediately-pre-reboot exposure gate (doc sec 5A: BROKER-authoritative 0 positions + 0 pending/RUNNING jobs + no
active host-mgmt plans + reconfirm invariants; reconcile stale rows vs broker). NOT permission to reboot now — the
estate has open exposure (live trading). `ARM_SELFCONNECT` stays OFF until the final supervised reboot. Manual
RemoteApp = fallback only. **WAIT for NATURAL flatness (never force/close/manufacture trades); when genuinely flat,
return the final immediate-pre-reboot snapshot + STOP for Sponsor reboot authorization.** **Single next action:**
monitor exposure (read-only) for natural flatness -> then run the sec 5A gate + return the snapshot.
All of P0-P5 merged DARK (P4-a #443 `cfa25e3`, P4-b #444 `b41cd1c`, P4-c #445 `caff68d`, P5 #446 `244f1ba`; P4-prep
#442 `2ab7d65`). Automatic cold-boot SESSION recovery is built + adversarially certified + unit-tested; two OFF
flags `HOSTED_SESSION_RECONCILER_ENABLED` (probe-only) + `HOSTED_SESSION_RECONCILER_ARM_SELFCONNECT_ENABLED`
(guacd self-connect). **`FASTHOSTS_UPGRADE_REBOOT_READY` = WITHHELD** (`docs/FASTHOSTS_UPGRADE_REBOOT_READINESS.md`
+ evidence `GFX-EVD-FASTHOSTS-UPGRADE-REBOOT-READINESS.json`, status PARTIAL). Fresh gates GREEN: 25/35/36 flat
(0 open/0 plans, magic 1000000010/16/19 untouched), bridges 8788/8789/8804/8805 LISTENING; arming machinery proven
in prod (host executor armed, GUAC configured, delivery_ready + workspace_node + node-agree for all three). **3
DEPLOY BLOCKERS (Sponsor-gated, none done):** (1) P4/P5 backend not deployed (flags NO_FLAG in running container);
(2) PROBE_SESSION host-op not deployed (.ps1 not staged; daemon lib lacks it -> reconciler cannot probe); (3)
reconciler cron not scheduled. Target reboot config = reconciler ON + self-connect ON (NOT probe-only, which is
degraded/rollback). Both flags OFF; nothing deployed/enabled/rebooted. **Single next action:** await Sponsor
review of the withheld cert + authorization of the deploy+arm sequence (doc §8), then re-gate.



## ✅ Reboot-recovery readiness P3 — read-only PROBE_SESSION host-op MERGED DARK (2026-09-29) = PR#441 `2ab679b`
Evidence: `evidence/manifests/GFX-EVD-P3-PROBE-SESSION-HOSTOP.json` (PASS; DARK/unarmed; deploy + arming Sponsor-gated). A NEW read-only host-op that
reports THIS account's OWN RDS session state (qwinsta) so a FUTURE human-gated recovery reconciler can tell which
per-tenant terminals need re-establishing after a cold boot (the P0-gap in `project_host_reboot_recovery_gap.md`).
Wired across all four signed-contract layers (host_protocol `HOSTED_OPERATIONS`, dispatch `OP_PRIMITIVES`->
`probe_session`, runner `CONTRACT`->`Probe-GuvfxSession.ps1`, stage-manifest) + a new ASCII-only read-only .ps1.
Guards: Customer Zero refused at BOTH layers (.ps1 reserves `@(1, 18)` matching sibling identity-ops); identity is
server-derived `guvfx_u_<id>` only; `params_allow=()` blocks all caller input (no caller username/session target);
RULE-11 blind-vs-negative (0 rows -> fail-closed `qwinsta_no_output`). 16 tests + 1105-test app suite green;
**host ParseFile-validated under Windows PowerShell 5.1.26100 with positive+negative controls (RULE 9 + RULE 11)**;
adversarial review (9 agents) SHIP-AS-IS on 3 lenses, 2 LOW test-hardening findings FIXED (positive control +
source-order assertions). **DEPLOY GATE (Sponsor-gated, NOT this packet):** the daemon `verify_scripts()` fails
closed if the .ps1 is missing, so stage the .ps1 (manifest) BEFORE redeploying the executor lib + restarting the
daemon. Arming a caller = P4/P5 (unauthorized). **Single next action:** await Sponsor direction (P0-P3 complete;
P4/P5 unauthorized).

## ✅ Reboot-recovery readiness P0 — bridge resilience MERGED DARK (2026-09-29) = PR#440 `4da49d5`
Evidence: `evidence/manifests/GFX-EVD-P0-BRIDGE-THREADING-RESILIENCE.json` (PASS; CI 10/10 green; DARK-merged, NOT
armed, NO live-bridge restart). Arming prerequisites preserved as a future explicit gate (see below). **NEXT = P3.**
Fixes the ALIVE-BUT-WEDGED bridge variant (P1 #439 fixed the DEAD variant). Root cause: the per-tenant bridge served
HTTP on a single-threaded `HTTPServer`, so a slow/wedged MT5 IPC call head-of-line-blocks `/health` and the tenant
watchdog's liveness probe times out — a busy-but-alive bridge looks dead. Fix (`scripts/mt5_signal_bridge.py`), DARK
behind `MT5_BRIDGE_THREADED` (default OFF ⇒ byte-identical): `ThreadingHTTPServer` + ONE reentrant lock serialising
ALL MT5 access; `/health` NEVER takes the lock (adds `threaded` + `mt5_last_ok_age_s`); read-only GET snapshots
fail-fast to 503 `mt5_busy` on a wedge; MUTATING POST order routes WAIT (block=True, like the poll-loop order path)
so a live order is never bounced by transient contention; armed-only per-request socket timeout (60s) bounds a stalled
connection under the lock. 14 SimpleTestCase tests green; adversarial review = SHIP-WITH-FIXES, all cheap fixes applied
(#5 non-finite timeout→503 not 500; #3 liveness-proxy docstring corrected; #2 armed-only socket timeout; #6 RLock is a
documented deliberate defensive choice). **ARMING GATES (NOT this packet, Sponsor-gated) before `MT5_BRIDGE_THREADED=1`:**
(1) the tenant watchdog must consume `mt5_last_ok_age_s` + gain a poll-loop stall detector — armed threaded mode
otherwise MASKS a persistent wedge behind a green `/health`; (2) narrow the lock off socket I/O (full fix; socket
timeout only bounds it); (4) verify the comment-idempotency guard covers the timeout-retry path for the live brokers.
**DARK live deploy DEFERRED on purpose:** the DARK code is inert (byte-identical), so restarting live order bridges
25/35/36 to pre-position it is pure risk for zero behavioural change, and arming needs more code first anyway.
**Single next action:** P3 (read-only `PROBE_SESSION` host-op).

## ✅ MT5 first-launch broker-discovery UX safeguard — SHIPPED + CERTIFIED (2026-09-29) = PR#438 `47d0aac`
`MT5_BROKER_DISCOVERY_MEMBER_UX_SAFE`. Merged → migration 0013 (backfill) → recreated ONLY guvfx-backend +
guvfx-frontend (latch writer runs inside the backend via `exec run_hosted_observations`; no worker needed the new code,
none recreated) → certified: 25/35/36 latched `broker_ever_matched=True` (no first-launch warning), delivery-state
HTTP serves the field secret-free, deployed bundle has the exact en+ja copy, observations advancing errors=0/frozen=0,
entitlement counter 3/5 intact, 15 containers Up. Rollback anchor `e360cec` + images `:pre438`. Pre-existing (flagged,
out of scope): `SYNC_POSITIONS` URLError failures (MT5-agent connectivity) — identical before/after the deploy.
**Single next action:** await Sponsor direction on the next packet.

## ✅ Remove Broker Account STAGE-2 physical decommission — SHIPPED + CERTIFIED (2026-09-29) = PR#437 `b8bb22f`
Governed host teardown (DECOMMISSION_RUNTIME + REMOVE_OBSERVER, reuse REMOVE_REMOTEAPP/APPLOCKER) via async retryable
cleanup_state (mig 0012) from the minute cron; + tombstone list-hiding + live-op guard + owned/limit counter.
Merged + deployed (backend + host daemon + frontend) + Phase-21 certified against account 37's residual (footprint
fully reclaimed; 25/35/36 untouched; 37 stays tombstoned). Rollback anchor `a68c733`. Remaining pre-20-scale items
(still gated, NOT in this packet): the generic MT5 broker-discovery warning (next UX item); Fasthosts capacity
upgrade; support@ entitlement 5→20; full Windows-user/profile DELETION (currently disabled-not-deleted, ProfSvc
reboot constraint). **Single next action:** await Sponsor direction on the next packet.

## ▶ Hosted observer never-launch fix — CI → deploy → recover Account 37 (2026-09-29)
Fixes the account-37 WebView popup + stuck WAITING_FOR_LOGIN (observer's `mt5.initialize(path=)` self-launched a bare
non-`/portable` terminal during first-run → DENY popup + `duplicate_terminal` freeze). Backend-only, additive: observer
forces the guard via `force=True` (no env leak), `guarded_initialize` gets a spawn-detect+neutralise attachability gate
(bare-only, own-user, diff-scoped kill; psutil→wmic; fail-closed), frozen-observation visibility. Branch
`fix/observer-never-launch-guard`. Full backend suite 5045 green; adversarial review addressed. **Single next action:**
open PR → on GREEN CI merge → deploy the staged observer harness (`run_observer.py` + `observer_attach.py`) to
`C:\GuvFX\observer` + recreate the backend/worker images → verify 25/35/36 keep advancing observations + stay TRADING →
terminate ONLY the proven acct-37 stray (bare `terminal64` pid, currently 19012-class) → confirm 37 transitions
WAITING_FOR_LOGIN → CONNECTED with the FortressFX 70195397 identity → STOP for the Sponsor (then Phase-F Remove).

## ▶ Member account lifecycle — reconciled + Stop hardened; SPONSOR interactive test then capacity upgrade (2026-09-28)
Start/Stop/Remove reconciled (all work in prod). Stop hardened (fail queued new-exposure jobs + txn ordering; NO
disarm — an adversarial-caught regression that would have broken Stop→Start). Remove (PR #425) is production-ready
end-to-end EXCEPT physical host teardown (capacity-prerequisite; KNOWN_ISSUES). Entitlement 3/5; 5→20 = update two
`EntitlementOverride.override_value` to {value:20} (design only, NOT applied). Windows baseline recorded. Branch
`fix/member-lifecycle-stop-hardening`. **Single next action:** PR the Stop hardening → CI green → merge → deploy;
then STOP and hand to the Sponsor: (E) pick one of 25/35/36 and click Stop→Start for interactive certification
(I certify read-only, don't mutate the estate myself); (F) decide whether to create a disposable 4th account to test
destructive Remove or defer; (G) upgrade Fasthosts Windows (≥16 vCPU) and I re-measure; (H) then update the two
override rows 5→20. Entitlement NOT yet changed.

## ✅ Analytics integrity — equity ledger + broker-time — CERTIFIED + DEPLOYED (2026-09-28) = `EQUITY_LEDGER_LIVE`
#433 merged `2a26262`; deployed backend+worker `0a479b0` (rollback `rollback-pre433`); migrations trading.0018 +
analytics.0001 applied; `EQUITY_SNAPSHOT_LEDGER_ENABLED=1` armed + `*/5` cron installed; capturing for 25/35/36
(portfolio curve reconciles to 142,056.31; correct provenance; no dups). #432 numbers unchanged; estate untouched.
Part B (broker-time) shipped DARK (mechanism + recommendations). **Building next:** history accrues on the cron;
once ≥2 buckets exist, the ALL-scope curve renders truthfully. Follow-ups (KNOWN_ISSUES): canonical-UTC migration
(needs authoritative per-broker IANA tz + Sponsor decision), pipeline-B zero-attach source, historical FX,
floating-credit exactness, equity-vs-realized drawdown split, builder-copy merge.

## ✅ P0 dashboard financial correctness — CERTIFIED + DEPLOYED (2026-09-28) = `DASHBOARD_FINANCIAL_ANALYTICS_BROKER_RECONCILED`
Root cause: portfolio analytics filtered `Trade.source_stage='LIVE'` but real broker-ingested trades are `UNKNOWN` →
$0. Fixed to default `ALL`. #432 merged `202acab`; deployed backend+worker (`85e0456e`, rollback `rollback-pre432`).
Production reconciled: 36=+9.65 (exact), 35=+10.41, 25=-7964.74, Daily +282.06, Net -7944.68; estate 25/35/36
untouched, catalogue v2 ACTIVE, MAGIC OFF, nothing manufactured. Adversarial fixes: H-CURRENCY (observed snapshot
currency), M-DEDUP (deal-ticket dedup both builders), M-DRAWDOWN (deterministic order). Follow-ups (latent) in
`docs/KNOWN_ISSUES.md`: broker-time daily window (platform-wide), member-local daily, win-rate cross-screen, builder
merge, portfolio equity curve = REQUIRES_SNAPSHOT_LEDGER.

## ✅ Portfolio dashboard (#431) — CERTIFIED + DEPLOYED (2026-09-28) = `MULTI_ACCOUNT_PORTFOLIO_DASHBOARD_CERTIFIED`
Merged squash → main `379f000`; deployed backend `187e1f83` + frontend `f9029baa` (rollback `rollback-pre431` =
backend `63189ae8` / frontend `088952`). All 3 HIGH + 6 MEDIUM adversarial findings fixed; CI green on `87b63a0`;
Phase-24 (support@ ALL=3 accts USD, equity/balance Σ=142,056.31 == aggregate, per-account re-scoping, IDOR 404,
Open Trades honest empty, POST 405) + Phase-25 (25/35/36 identity/state/magic/sizing/armed intact, catalogue v2
ACTIVE, MAGIC flags OFF, nothing manufactured) both PASS. Follow-ups tracked in `docs/KNOWN_ISSUES.md`.

## ▶ Member launch — PR C CERTIFIED; PR D Taurex preseed (git done, prod v2 activation pending) (2026-09-28)
PR B (#426, `d30a713`) + PR C (#427, `6ded665`) both merged/deployed. **PR C `PR_C_WINDOWLESS_LAUNCHER_CERTIFIED`**
(host launcher GUI subsystem 2, `C1A97266…`; manifest+AppLocker+ACL re-pinned; backend gate `292e33d4`; Sponsor
visual PASS on 35+36). **PR D (`feat/broker-preseed-taurex`):** Taurex `servers.dat` captured credential-free from
Account 36 (`23fd33b8…`, 47384B, login `830227146` absent), DEMO-only tests added (`broker_catalogue/tests.py`,
26 pass), runbook `docs/operations/hosted-workspace/TAUREX_CATALOGUE_PRESEED_2026-09-28.md`. **Hardening MERGED+DEPLOYED (#429 `9f38cbb`, backend `63189ae8`, mig 0002+0003; v1 re-stamped strong, no prod break)
and TAUREX v2 ACTIVE** = `PR_D_TAUREX_PRESEED_HARDENED_AND_ACTIVE` (v2 ACTIVE algo servers_v2 manifest `839a194a…`;
v1 RETIRED rollback_to=v1; Taurex-Demo preseeds, Live→native, Pepperstone/IS6 preserved; estate 25/35/36 unchanged).
**Single next action:** begin the 40-broker capture programme in waves per
`docs/operations/hosted-workspace/BROKER_CATALOGUE_40_ROADMAP.md` — Wave 1 = brokers with authoritative evidence +
imminent member demand; capture on a disposable runtime → `sanitise_broker_artefact` (bound verdict) → staff-approve
`<broker>/v3` (+ re-approve pepperstone/is6/taurex `/v3` to carry them) → stage `versions/v3/...` → build v3 →
`activate --label v3 --require-certified` (one version per wave, not per broker). Rollback any version:
`rollback_catalogue_version --to <label>`. Residual catalogue follow-ups (Amber): HMAC-sign manifest, DB-trigger
immutability, real machine-level `--attest-host` transport. DB/Django/GUAC secret rotation = maintenance window only.
MAGIC READ/ENFORCE OFF; no server ids invented.


## ▶ Phase C / WAYOND POC — support@ TWO concurrent DEMO accounts LIVE; natural-signal cert pending (2026-09-26)
Account B (TradingAccount 35) broker login CERTIFIED (`62145672`/`PepperstoneUK-Demo`/DEMO, HEDGING, CONNECTED)
and armed for concurrent execution: StrategyAssignment **#16** (Wayond WIM, `AUTO_DEMO`/`LIVE`/`ti_signals`,
active), deterministic magic **1000000016**, EXPLICIT conservative sizing `0.01`/leg (NOT A's 0.40). The
ADR-0020 fan-out already routes `ti_signals` to both support@ accounts (25 + 35) with **no new code**; Account 35
endpoint `:8804 READY`. Account A (asn #10 / magic 1000000010 / no sizing / Myfxbook) fully unchanged.
`HOSTED_REMOTEAPP_MULTI_ACCOUNT_ISOLATION = CERTIFIED`. Phase-6 adversarial routing tests added
(`execution/tests_support_two_account_fanout.py`, 13 tests; N=5/N=20 scalability proves no new code for 3→5).
**Single next action:** wait for a NATURAL `ti_signals` signal and certify simultaneous 2-account execution
(broker readback per account: distinct magic, WAY comments, 0.01 vs 0.40 sizing, SL/TP, cross-account writes = 0)
— do NOT manufacture a signal; if none in-window, return `NATURAL_SIGNAL_PENDING`. Then Telegram/Myfxbook-B
attribution. MAGIC READ/ENFORCE stay OFF; do NOT create accounts C/D/E; do NOT touch CZ/Brian/Patrick/Nuno.

## ▶ Phase C / WAYOND POC — C4 + per-user enforcement DEPLOYED DARK; support@ at activation boundary (2026-09-26)
C4 (#409) + per-user enforcement scope (#410) merged AND **deployed to prod DARK/inert**. support@ (user 29)
entitlement set to **CONCURRENT / limit 5** via reversible EntitlementOverrides (ids 1/2/3), proven inert
(`enforcement_enabled(29)` still False). **STOPPED at the support@ activation boundary.** The exact single
mutation to activate: `grant_concurrent_enforcement(user 29)` (one EntitlementOverride row; reversible via
`revoke_concurrent_enforcement`). **Single next action (Sponsor-gated):** grant support@ per-user enforcement,
then create Account B via C3 `POST /api/hosted-workspace/accounts/add/` (a NEW Pepperstone DEMO account — acct A
is IS6) → provisions runtime/SID/endpoint → **WAITING_FOR_LOGIN** (human broker demo login; never a password in
chat). Then: Account B strategy + magic → arm → 2-account simultaneous + natural-execution + TP/SL cert →
(separate return) 3→5. RemoteApp isolation CERTIFIED (structural + host icacls); only live 2-terminal coexistence
is INTERACTIVE_PENDING. Capacity: box safe 12; 6 runtimes today + B = 7 (headroom OK). Do NOT flip the global
frontend UX flag (whole-site, member-launch gate) or the master kill; do NOT migrate CZ/Brian/Patrick/Nuno.

## ▶ Phase C (Concurrent Broker Accounts) — C1+C2+C3+C4 DARK merged (superseded by the line above) (2026-09-26)
C1 (entitlement) + C2 (funnel/BETA cap re-scope) + C3 (Add Broker Account API + `.first()` removal) + C4
(customer-visible multi-account UX/API) all built DARK (`CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` OFF; per-account
SID/magic/pin kept; no migration; no money-path; MAGIC READ/ENFORCE untouched). **C4 shipped:** masked account #
+ active-strategy count + `entitlement-summary` action + `set_active` STANDARD/CONCURRENT semantics (armed-only,
flag-OFF byte-identical, never arms execution) + account-EXPLICIT View-MT5 (`_resolve_launch_account`, launch
`.first()` removed) + Telegram broker attribution (server-derived, masked) + per-account Myfxbook metadata +
Broker-Accounts UX (cards, entitlement header, STANDARD switch-confirm modal). 3-agent adversarial review all
CLEAN; two LOW items actioned. Remaining launch `.first()` in `mt5/views.py` = removed; the ONLY `.first()`-style
account selection left is the intentional no-selector fallback (owner-scoped active account) for legacy
single-account clients. **Proposed C5 scope (DARK, hard-rollback gate):** migrate `support@` to the multi-account
model as the FIRST real occupant — verify its existing single account renders correctly under the new UX/API with
enforcement STILL OFF, add its 2nd DEMO broker account via the C3 Add path, confirm both provision isolated
runtimes/magics/endpoints with no ownership leakage, and prove a clean rollback (flag stays OFF ⇒ legacy behaviour
byte-identical). Do NOT arm enforcement; do NOT migrate Nuno/CZ/Brian/Patrick. Then C6 2-acct cert, C7 scale to 5
(+ wire `check_can_activate`/STANDARD switch at the activation boundary = arming gate), C8 Nuno migration, C9
10-acct POC. Gated deps unchanged (isolation cert for co-residency, RDS licensing ~2026-12-07). **Single next
action:** return to Sponsor for C5 go-ahead.

## ▶ Phase C — earlier C1/C2 sequencing note (superseded by the line above)
## ▶ Phase C (Concurrent Broker Accounts) — C1+C2 DARK merged, C3 next (2026-09-25)
C1 (entitlement model) + C2 (funnel + BETA_MAX_ACTIVE_PER_USER re-scoped to the entitlement) built DARK
(`CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` OFF; per-account SID kept; no migration; no money-path). **Proposed
C3 scope (DARK):** provisioning "Add Broker Account" — support first-account-then-add flow so a user provisions
ONLY accounts they actually add (never auto-5); each new account gets its own runtime/catalogue-preseed/observer/
bridge-endpoint/identity-pin/RemoteApp metadata via the existing per-account path (reuse, don't rebuild); enforce
ownership + entitlement at the add API; and fix the onboarding `.first()` funnels (`onboarding/services.py:482,537`,
`hosted_workspace/onboarding_views.py _own_workspace`) to take an explicit `account_id`/workspace selector (the
armed-latent gap the C2 review flagged) — pattern already correct in `hosted_workspace/delivery_views.py:66,127`.
Still gated (not code): isolation cert (co-residency), RDS licensing ~2026-12-07. C4 UI/APIs + Telegram/myfxbook,
C5 support@ migration (hard rollback gate), C6 2-acct cert, C7 scale to 5, C8 Nuno migration, C9 10-acct POC.
Enforcement stays OFF until an explicit arming gate. **Single next action:** return to Sponsor for C3 go-ahead.

## ▶ Phase C — earlier C0/C1 notes (superseded by the line above)
1 GuvFX user → N broker accounts → concurrent MT5. Sponsor decisions locked: **Direction A** (keep per-account
Windows SID — do NOT collapse to 1-SID-per-user), **isolation cert = separate packet**, build phased. C0 collision
map done (cap-and-funnel problem, not a runtime rearchitecture). **C1 built DARK on branch
`feat/concurrent-accounts-entitlement`** (entitlement model + `account_mode`/`concurrent_broker_account_limit` +
override-aware resolver + `trading/account_entitlement` helpers + `CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` flag
default OFF; no migration; account_service cap flag-gated, flag-OFF byte-identical). **Single next action:** run
`make check` → PR → CI → merge C1 DARK. **Then C2:** re-scope the one-workspace-per-user funnel
(`hosted_workspace/provisioning.py:151-180`) + `BETA_MAX_ACTIVE_PER_USER` to the entitlement, DARK. Sequence:
C3 provisioning "Add Broker Account" → C4 multi-account APIs/UI + Telegram attribution + myfxbook fields → C5
support@ migration (hard rollback) → C6 2-account concurrent cert → C7 scale support@ to 5 → C8 Nuno migration
(preserve CZ carve-outs) → C9 10-account POC cert. Gating deps (not code): isolation cert (co-residency), RDS
licensing (~2026-12-07). Each money-path activation = its own gate. Do NOT enable enforcement until C-arming gate.

## ▶ Phase B2 MAGIC_SEND — CERTIFIED (support@ + beta). READ/ENFORCE next-gated (2026-09-25)
`MAGIC_SEND_PRODUCTION_CERTIFIED_SUPPORT_BETA` (natural T1 16:35Z; Trade.magic_number 1000000010/1000000015 read
from broker deal = readback proven; cross_account 0). DUAL_WRITE ON; MAGIC_SEND ON (listener); READ/ENFORCE OFF.
Rollback = flag-off (magic stays allocated). **Next (separate Sponsor gate):** READ then ENFORCE — each its own
money-path packet; before ENFORCE, keep the close-deal-magic-0 fallback (ownership from position/comment lineage).

## ▶ Phase B1.2 identity pinning + deal lifecycle — merge PR #405, then Sponsor MAGIC_SEND decision (2026-09-25)
Delivered on branch `feat/account-pin-deal-lifecycle` (PR #405): verified in production (read-only) that account
identity pinning is ALREADY satisfied for the whole active estate (server-derived `require_identity_pin` +
login/server/windows_username on every mutating job type; per-tenant transport resolves `order_transport_node_ok`
to each account's own READY endpoint; bridge fails closed) → NO pin code change, NO CZ carve-out (would un-pin
CZ). Added the `DEAL_ENTRY_INOUT` fail-closed **quarantine** (both `build_positions_from_deals` writers, replaces
silent drop; dormant on hedging; full two-row schema returned as a gated item) + identity/ownership tests. Full
suite green (4654). **Verdict: `MAGIC_SEND_EXECUTION_FOUNDATION_CERTIFIED (scoped)`** for support@ + beta.
**Single next action:** merge PR #405 once CI is green (NO deploy — the quarantine is dormant + the ingest worker
runs a drifted Aug-19 image; deploy is deferred to the next worker rebuild). **Then (Sponsor-gated, separate
packet):** decide on a MAGIC_SEND arming packet; before arming, lock `HOSTED_PERSISTENT_MT5_ENABLED` as a
precondition (or confirm the flag-OFF global-bridge backstop), capture CZ/Brian/Patrick margin modes, and rebuild
the listener (img 7dd209f3). Do NOT enable MAGIC_SEND/READ/ENFORCE/symbol_conflict. Follow-ups spawned: hosted
breakeven MODIFY-enqueue gap; ingest-worker image drift.

## ▶ Phase B1 margin-mode authority — merge DARK, then Nuno-gated host observe + Phase-14 verdict (2026-09-25)
Built on branch `feat/mt5-margin-mode-authority` (ADR-0050): authoritative MT5 `margin_mode` capture
(`HostedMt5Workspace.proj_margin_mode`, migration 0011, health-only) + DARK multi-strategy same-symbol
conflict policy (`STRATEGY_SYMBOL_CONFLICT_POLICY_ENABLED` OFF, fail-closed on netting/exchange/unknown) +
capability read-model + read-only host observer script changes. Additive/DARK; MAGIC_SEND stays OFF; full
suite green. **Single next action:** PR → CI → merge → DARK-deploy the backend (+migration; conflict flag
stays OFF). **Then (separate, Nuno-gated — Amber/Red):** redeploy the read-only host observer scripts
(`run_observer.py` + `Invoke-GuvfxObserver.ps1`, ASCII/RULE-9, Parser::ParseFile on host), run a RULE-11
positive control (assert `margin_mode==2` on a known-hedging demo account), then observe support@/beta real
margin mode (Phase 4/13) → Phase-14 MAGIC_SEND readiness verdict. **Deferred (own ADRs):** `DEAL_ENTRY_INOUT`
ingest fix (Trade-keying ADR + needs a real INOUT deal, RULE 11); mandatory identity-pin enforcement for
legacy/CZ (money-path STOP). Do NOT enable MAGIC_SEND/READ/ENFORCE.

## ▶ Phase A1 forward-safety — PR/CI/merge/deploy + ONE natural-signal forward cert (2026-09-24)
Sponsor ACCEPTED the historical ownership attribution (1483 stamped, 0 cross-account, magics NULL — NOT reverted).
Built on branch `feat/dual-write-forward-safety`: forward-safe bounded ownership sweep (`sweep_trade_ownership` now
bounds on `Trade.created_at` within `STRATEGY_OWNERSHIP_SWEEP_WINDOW_HOURS`, default 72h; full-history attribution is
now only the explicit `backfill_execution_ownership` command) + listener deploy hygiene (overlay loads full env via
`env_file: [wayond-listener.env, bridge-agent.env]`, `environment:` block removed; new `wayond-listener.env.example`
key contract + CI test; RUNBOOK `--project-directory` pin + pre-recreate gate). No migration. DUAL_WRITE stays ON;
MAGIC_SEND/READ/ENFORCE stay OFF. **Single next action:** open the PR → CI green → merge → deploy **sweep + hygiene
only** (recreate listener via the RUNBOOK `--project-directory` + presence-only config gate), then observe ONE
NATURAL TI signal end-to-end (support@→asn10 plan+job+trade ownership; beta→asn15; CZ shadow-only) — no replay, no
manufactured trade; if none arrives in the bounded window report `NATURAL_SIGNAL_PENDING`. **STOP before MAGIC_SEND**
(money-path/Red — separate Sponsor gate + live-bridge magic check).

## ▶ TI execution recovered — CERTIFY acct33 natural signal + deploy tenant-watchdog fix (2026-09-14)
Authorized bounded recovery COMPLETE: both AUTO_DEMO terminals relaunched + re-armed naturally; **acct25 certified
on a natural TI signal** (tickets 254845-847); acct33 per-tenant bridge (:8802) re-activated. Durable fix shipped
(PR #399, deployed + armed `HOSTED_LIVENESS_RECOVERY_ENABLED=1`). **Single next action:** confirm acct33 executes
its NEXT natural TI signal (bridge now up) — poll `ExecutionJob(account_id=33, job_type=PLACE_ORDER, status=SUCCESS)`
after the next signal (~hourly at :03/:04 UTC); do NOT replay a signal or manufacture a trade. **Deploy follow-up
(non-blocking):** re-stage the shared bridge package to include `deploy/node2-order-bridge/tenant_bridge_watchdog.ps1`
and re-register the `Activate-GuvfxTenantBridge.ps1` contract SHA so FUTURE per-tenant bridges get the correct
port-targeted watchdog (acct33's watchdog is already repointed on the host). Merge PR #399 after CI green.

## ▶ Beta acceptance polish — DONE except two Nuno-gated steps (2026-08-31)
Natural beta acceptance SUCCEEDED (user37/TA33/ws20 EXECUTION_READY+confirmed). Merged PR #398 (main `3f429f8`):
C broker-account contradiction FIXED + live (`PepperstoneUK-Demo · ***344`); A Pepperstone candidate captured +
sanitised + certified (portability/integrity/provenance) and registered PENDING (ArtefactApproval id=1, SHA
`AFD6D65B…`); A5 approval primitive DARK; B windowless launcher binary compiled + RULE-11-verified (staged). **Two
Nuno-gated next actions (prepared, NOT performed):** (1) approve the catalogue candidate (`decide_artefact_approval
--id 1 --approve --by <staff>`), arm `APPROVALS_ENABLED`, then build A6 (Broker Catalogue V1 provisioning — design
recorded) so future Pepperstone tenants resolve <10s. (2) atomic-switch the launcher to the windowless binary (SHA
`320F4311…`, staged `C:\GuvFX\_launcher_stage\`) after a genuine interactive RDP single-instance + no-console cert —
Amber→Red (re-mints a live AppLocker rule; active beta uses this launcher). Rollback launcher SHA `CE2097…94765`. Do
NOT purge the current beta without a Programme decision. Deferred P1: email-verify UX, event-driven provisioning,
golden reconciliation, MT5 update workflow, stock-Guacamole reconnect.

## ▶ BETA_ACCEPTANCE_CLEAN_RERUN_READY — Sponsor registers next (2026-08-27)
Disposable beta (user 36 / TA 32 / beta.guvfx01@gmail.com) is PURGED (DB + host, negative-existence proven, sacred
preserved, email free) and the Telegram connect/UX/discoverability/telemetry fixes are deployed (main `939eeeb`,
backend `e0f343868153`, frontend `41630ed64863`). **Single next action:** the Sponsor registers the new beta customer
himself and runs the beginning-to-end journey — DO NOT create the replacement customer. **Tell him:** his personal
Telegram (`NunoRAmaral`) is bound to Customer Zero, so to test Telegram end-to-end on the new beta he must use a
DIFFERENT Telegram account, or first disconnect Telegram from CZ himself (CZ is sacred — do not touch it). Optional
follow-ups (not blocking): arm `OPERATIONS_EVENTS_ENABLED` for the full operator timeline (Amber — enables the whole
operational-events subsystem); a bot-reply-on-rejection for in-Telegram feedback. Deferred P1 remain: email-verify
UX, event-driven provisioning, Pepperstone catalogue, golden reconciliation, MT5 update workflow, stock-Guacamole
reconnect UX.

## ▶ Bounded Account Observation — DEPLOYED + ARMED + VERIFIED; watch natural detection (2026-08-27)
P0 fix for fresh-beta detection latency is live (main `4041f7d`, PRs #395/#396; `HOSTED_BOUNDED_OBSERVATION_ENABLED=1`).
Read-only production evidence is captured (bounded concurrent cycle, typed reasons, `recovery: relaunched=0`,
re-poll passes=2, attach-only, pins intact). **Single next action:** allow TA32 to complete its own manual "I confirm
this is my trading account" step (customer action — do NOT click it) and confirm from the ops log that the next fresh
login→CONNECTED stays ≤~30s. Do NOT stage a synthetic cold first-run reproduction without Sponsor sign-off. Deferred
(explicitly out of this packet's scope): Pepperstone broker-catalogue preseed, provisioning-pickup latency,
email-verify UX. Rollback = flip the flag OFF + recreate backend (legacy path is byte-identical).

## ▶ Customer Telegram product policy — P0 implementation candidate; NO DEPLOYMENT (2026-08-20)

Local release gates and adversarial review are green (0 HIGH / 0 MEDIUM) on
`feat/customer-telegram-policy-preferences`. Open the focused draft PR, obtain exact-head CI, and merge only
while those gates remain green. Production still runs the pre-policy pilot with both flags ON, so broader beta
notification use is blocked. After merge, a separate explicit release packet must back up, migrate, deploy,
and prove that direct/historical trade-open rows suppress before broadening access. Do not deploy, alter flags,
restart the worker, replay history, or begin another workstream under this packet.

## ▶ Customer Telegram notifications — RECONCILED RC; DARK install gate (2026-08-19)
Draft PR #371 is reconciled onto main `cd05c03f`, DARK/default-OFF, with no execution-plane file changes.
Private numeric-chat binding, no WIMs/global fallback, durable TP/final-outcome messages, full owner MT5 account
number, EN/JA Settings, at-most-once outbox, secret-free heartbeat/binding monitoring, and adversarial proof
(**0 HIGH / 0 MEDIUM**) survive the rebase; fresh Wayond acquisition still seeds 0.01/leg. Next: full gate,
exact-head CI, merge, verified backup, additive migration, backend/frontend DARK deploy, and install the worker
definition stopped. Then STOP. Bot creation, credentials, webhook, flags, worker start, messages, and pilot
remain human-gated by the production activation runbook; never manufacture a trade.

## ▶ ADR-0048 Execution-path readiness + stale reconciler — BUILT, STOP for Sponsor (2026-08-18)
Branch `feat/node2-execpath-readiness` (`fad465f`), NOT pushed / NOT deployed, DARK, no prod mutation. Fixes
the Node-2 root-cause class: separates MT5 runtime / customer authorization / execution-path availability /
order authorization (ADR-0048). New read-only concept-C surface + `WorkerIdentity.last_seen` (mig 0031) +
`node_execution_operational` gate + `scan_execution_path_health`; stale reconciler cancels PENDING→FAILED +
closes plans to release the exposure cascade (refuses CZ + acct 18). Now also integrated into provisioning:
`execution/node_commission.py` + `commission_execution_node` command (dedicated node-aware worker + verify
operational; refuses CZ/legacy/cross-node/stale) and DARK `HOSTED_EXECUTION_PATH_GATE_ENABLED` gating
`allocate_workspace_node` to an execution-operational node (fail-closed). 50 tests + `make check` green. Live
bridge gate + ADR-0047 unchanged.
**ONE bounded next action → the Sponsor (Red / host-gated):** decide whether to (a) run the stale reconciler
in prod for acct 25 (releases the current `account_exposure_exceeded` cascade — a live bug today; places no
order), then (b) COMMISSION node 2 (`commission_execution_node --apply`; infrastructure only — no customer,
no order), and finally (c) AUTHORIZE the customer + start the live worker/bridge for the first-fill per
`docs/operations/hosted-workspace/NODE2_EXECUTION_ACTIVATION_RUNBOOK.md` (arms live dispatch — fires the next
real signal). Follow-up eng (optional): arm `HOSTED_EXECUTION_PATH_GATE_ENABLED` once nodes are commissioned
up-front; add the customer-facing EXECUTION-PATH tier (future UX packet).

## ▶ AJ#7.2.1 Wayond journey normalization — DEPLOYED to production (2026-08-18)
FF-merged → main `4ddb211` (pushed, CI GREEN); backend `8d1177449218` + frontend `374a51d4d5b0` (DARK),
rollback tags `rollback-preAJ721`, pg backup `guvfx_preAJ721_20260818T052636Z.sql.gz`. **No migration.** Live
read-model: acct 25 Wayond renders ONCE (dedup + `is_signal_copy_backed` "Automated" badge, chip Enabled+Manage,
Configure truthful). Wayond execution UNCHANGED (asn 10 `updated_at` identical, 0 new jobs/trades); CZ + acct 18
Golden AFTER==BEFORE byte-identical. **Live verdict = ENABLED AND LISTENING but ORDER EXECUTION BLOCKED** — 6
`PLACE_ORDER` jobs for acct 25 stuck PENDING (node 2, unclaimed), 0 fills.

**ONE bounded next action → the Sponsor (Red / host-gated):** the customer's Wayond is enabled and correctly
promoting signals to orders, but the **Node-2 order bridge is not dispatching them** (`Activate-Node2Bridge.ps1`
never run for support@). Decide whether to activate Node-2 execution for acct 25 — note this WILL immediately
fire the 6 queued XAUUSD PLACE_ORDER jobs as live demo orders, so it is a deliberate execution-authority step,
not part of this UX packet. Do NOT touch the enabled Wayond assignment (id 10), Customer Zero (acct 1) or acct 18
without that explicit decision.

## ▶ SUPERVISED_SINGLE_TENANT_BETA + autonomous arming — DARK (ADR-0044, 2026-08-14)
Sponsor-authorised bounded interim posture so the FIRST end-to-end beta journey can reach EXECUTION_READY
**without** the full `REMOTEAPP_ISOLATION_CERTIFIED` cert — fail-closed, single non-CZ demo tenant alone on a
dedicated ACTIVE non-CZ node (single-tenancy enforced at the physical-host/rdp_host level, at BOTH the
observation trust anchor and the order/arm gate). Emits **no** cert marker. Plus autonomous customer-specific
arming: `confirm_broker_account` activates the intent account, and `auto_arm_runner` (in the cron cycle) arms
`execution_enabled` via the certified path — no per-user operator CLI. All DARK
(`SUPERVISED_SINGLE_TENANT_BETA_ENABLED` + hosted execution/observation flags default OFF). 6-lens adversarial
review → 0 HIGH / 4 MEDIUM all fixed. branch `feat/supervised-single-tenant-beta`, `make check` green.
**ONE bounded next action → the Sponsor/operational** (needs the provisioned non-CZ beta node from the
co-residency-guard action below): deploy `main`+this branch, then on the beta node flip
`SUPERVISED_SINGLE_TENANT_BETA_ENABLED` + `HOSTED_WORKSPACE_ONBOARDING_ENABLED` + `HOSTED_OBSERVATION_SCHEDULER_ENABLED`
+ `HOSTED_MT5_OBSERVATION_ENABLED` + `HOSTED_MT5_EXECUTION_ENABLED` + `HOSTED_MT5_REMOTEAPP_ENABLED` +
`HOSTED_SLOT_PREP_ENABLED` + `HOSTED_HOST_EXECUTOR_ENABLED` + `HOSTED_TENANT_NODE_ISOLATION_ENABLED`, populate
`INTERNAL_PILOT_ARM_APPROVED_EMAILS`, keep global `signal_execution_mode=DEMO`. Full escape-battery cert still
required before a 2nd tenant / co-residency with Customer Zero / public launch.

## ▶ WAYOND BETA ENABLEMENT — multi-user path repo-complete + hardened, DARK (2026-08-14)
Beta Product Enablement (Sponsor). **Root cause "hosted not taking Wayond trades like before"** = the 2026-08-10
`AUTO_SHADOW` quiesce (0 real orders) + the hosted plane has no order-send transport (host-cert-gated) —
AutoTrading/golden is NOT the cause. **Merged (DARK):** #358 single customer-facing Wayond strategy on the
`ti_signals` production pipeline (`ti_signals` is a functional superset of legacy `wayond`; no execution
migration); #359 multi-user tenant isolation hardening (ADR-0020 amendment) — a Phase-2 adversarial verification
found 6 cross-tenant findings (2 HIGH+4 MED), all fixed + re-reviewed: fan-out configured-source never falls to
an unbound catch-all; fan-out implies terminal-node enforcement (no NULL-node PLACE_ORDER/OPEN_TRADE the shared
worker would run on another tenant's terminal); WIN-card resolution account-scoped. The multi-user path
(routing/assignment/isolation/risk/authority/dashboard/rollback) is now repo-complete + tested + DARK
(`MULTI_ACCOUNT_ROUTING_ENABLED` OFF).
**Deferred (infra/design):** node-aware ingest + per-account deal attribution (separate beta host); per-user
WIN-card delivery (Sponsor notification-destination decision — in-app dashboard already per-user).
**Gates to arm Wayond for beta (Sponsor/infra):** host cert `REMOTEAPP_ISOLATION_CERTIFIED` + separate beta host
+ flip `MULTI_ACCOUNT_ROUTING_ENABLED`/`BETA_SELF_SERVE_ARM_ENABLED` + populate `INTERNAL_PILOT_ARM_APPROVED_EMAILS`.
When the beta host exists, enabling Wayond is an operational action, not an engineering stream.

## ▶ Host-level CO-RESIDENCY GUARD — beta ⟂ Customer Zero (ADR-0043 Addendum B, DARK) (2026-08-14)
Sponsor-authorised allocation guard so a **non-Customer-Zero** hosted workspace can **never** be allocated to
Customer Zero's node. New `hosted_workspace/tenant_isolation.py` + flag `HOSTED_TENANT_NODE_ISOLATION_ENABLED`
(**default OFF → zero behaviour change**). Authoritative fail-closed enforcement at the execution-node single
writer `assign_workspace_execution_node` (covers the allocator **and** the `provision_hosted_execution` command);
the allocator additionally skips forbidden nodes with a distinct reason `ALLOC_CZ_NODE_FORBIDDEN`. **Finding it
closed:** the old allocator picked the lowest-id ACTIVE deliverable node — Customer Zero is node id 1 — so beta
users would have landed on CZ's live host *first*. Tests: `hosted_workspace/tests_tenant_isolation.py` (12).
**ONE bounded next action → the Sponsor** (infra, not repo): provision a **separate beta-pool host** distinct from
`100.79.101.19`, add its rdp_host to `HOSTED_BETA_FORBIDDEN_RDP_HOSTS`, flip the flag ON → a supervised beta can
run isolated from Customer Zero *before* `REMOTEAPP_ISOLATION_CERTIFIED` (it does NOT replace that cert; see
`docs/operations/BETA_READINESS_CHECKLIST.md` §1a).

## ▶ STREAM 10E — W^X host behavioural certification PACKAGE (repository deliverable, DARK) (2026-08-14)
STREAM 10D **MERGED to `main` `83400fa` (PR #354)** after four converging adversarial passes → 0 HIGH/0 MEDIUM/0
LOW. STREAM 10E authored the **complete on-host certification package as a repository deliverable — no host was
contacted** (Sponsor packet 2026-08-14): the turnkey runbook
[`STREAM_10E_HOST_CERTIFICATION_RUNBOOK.md`](operations/hosted-workspace/STREAM_10E_HOST_CERTIFICATION_RUNBOOK.md)
(numbered checklist, complete un-shortened 8004 escape battery, evidence collection, pass/fail, rollback decision
tree, CZ before/after, final cert checklist, disposable-host spec, operator-only manual actions) + the PowerShell
payloads `backend/terminal_provisioning/windows/escape_battery/` (tenant attempt runner, admin evidence collector
with a RULE-11 measurement positive control, before/after fingerprint) + the **reducible-half closure now SHIPPED**
in `applocker_policy.tenant_wx_dll_deny_fragment` (per-tenant Dll `Deny(*)`, fail-closed on empty/wildcard/
covers-writable exceptions) applied via `Set-GuvfxAppLockerTenant.ps1 -Mode MergeWx`.
**Certification environment = a SEPARATE DISPOSABLE host; the Customer Zero prod host is the deployment
environment only** — the escape battery is never run against CZ. **`REMOTEAPP_ISOLATION_CERTIFIED` stays WITHHELD**
until the runbook's §10 checklist is genuinely met on the disposable host.
**Operator (Nuno-only) manual actions before the cert can run:** provision the disposable host; enter the
disposable **demo** broker credentials into MT5 (agents never enter credentials); authorize + perform the Enforce
flip + escape-battery run; observe the two operator cases; later authorize the CZ production roll-out.

## ▶ STREAM 10D — Hosted Workspace W^X native-code elimination / G5v2 (ADR-0043, DARK) (2026-08-12)
Closes the ADR-0042 "load-bearing residual" (MQL5 `#import` native code inside signed `terminal64.exe`) + the
portable-copy vector V5. Canonical invariant **TENANT-WRITABLE ⇒ NON-EXECUTABLE**. Repository FOUNDATION landed
DARK behind `HOSTED_WX_ISOLATION_ENABLED` (default OFF): the pure testable brain — `applocker_policy` W^X
(**positive execution allowlist**: a per-tenant-SID `Deny(*)` excepting only the RX `terminal64` + approved
`%SYSTEM32%` session binaries, so a copied signed `terminal64` runs from nowhere — location-irrelevant; MetaEditor
`BinaryName` pin) + `workspace_acl` **G5v2** inverted ACL (v1 kept untouched; foreign-principal-checked) + 83
focused tests — plus host primitives `Set-GuvfxWorkspaceAclV2.ps1` and `Test-GuvfxGoldenMql.ps1`
(ASCII/RULE-9) + ADR-0043.
**Bounded next actions (repository, within the stream):** (1) wire `slot_preparation` to route to G5v2 + emit the
per-tenant W^X deny fragment when the flag is on; (2) wire `Test-GuvfxGoldenMql` into the `install_pool`
Test-GoldenImage gate. **Then the host behavioural cert (Sponsor/host-gated):** CZ before-fingerprint → apply
G5v2 to a disposable tenant → normal-MT5 validation → W^X escape battery (portable-copy, MetaEditor, `common.ini`
mutation, `#import`, writable EXE/DLL/Script, restart persistence) → rollback → CZ after → only then emit
`REMOTEAPP_ISOLATION_CERTIFIED`.


## ▶ STREAM 9E — Live observation bridge + ADR-0041 trust model (DARK, branch, not merged) (2026-08-12)
The live Hosted Workspace observation bridge is repository-complete on `feat/hosted-live-observation-bridge`
(backend `OBSERVE_WORKSPACE` → session-bound observer → certified chain). **ADR-0041** (Sponsor-accepted):
observation is a bounded readiness signal trusted ONLY after RemoteApp isolation is behaviourally certified,
enforced by the fail-closed anchor `HOSTED_REMOTEAPP_ISOLATION_CERTIFIED` (default OFF). LocalSystem corroboration
(process/owner/session/runtime + enumerated remote endpoints; public/private classified in the tested backend)
is kept as defence-in-depth; execution integrity is independent (order-time runtime-identity validation). Two
adversarial reviews + a final confirmatory pass; `make check` green; DARK; Customer Zero untouched.
**Bounded next action (Sponsor/host-gated):** the observation certification is now blocked on its stated
prerequisite — **`REMOTEAPP_ISOLATION_CERTIFIED`**, i.e. the behavioural RemoteApp/AppLocker escape-attempt
certification on the host (incl. the documented `%WINDIR%` LOLBIN residuals). Once that is certified and the
anchor set, drive workspace 5 / account 18 (demo 1302575 @ IS6Technologies-Demo) through the normal scheduler to
`WORKSPACE_READY` and emit `AUTONOMOUS_ONBOARDING_CERTIFIED` + `FIRST_UNASSISTED_USER_CERTIFIED`.

## ▶ Beta Readiness Stream 7C — Hosted signed-executor DAEMON built (DARK, not deployed) (2026-08-11)
The runnable host end of the Stream 5 signed transport now exists under `deploy/hosted-executor/` (ADR-0039):
an authenticated `/hosted/provision` listener → `dispatch`, a real `run_primitive` (reviewed-`.ps1` allow-list +
ParseFile gate + fixed-argv subprocess + password→stdin), a durable SQLite nonce store, host private-key
envelope-open, and a WinSW installer — all mirroring the proven beta agent. `host_protocol`/`host_agent_dispatch`
stay single-source in `backend/hosted_workspace/`; 72 daemon tests run under `make check`. Execution DARK,
Customer Zero untouched, nothing deployed.
**Bounded next action (Sponsor):** authorise the deployment + disposable-host certification packet
(`docs/operations/hosted-workspace/HOSTED_EXECUTOR_DEPLOY_RUNBOOK.md`) — stage the bundle, provision the
`HOSTED_EXECUTOR_*` machine secrets, install the reviewed service, and run the real `prepare_hosted_slot` on ONE
disposable non-CZ slot with the CZ before/after STOP-check. First resolve the two stated residuals: the client
30s read-timeout vs a long `MATERIALISE_RUNTIME` (poll-not-repost), and `VERIFY_SLOT` (unimplemented, off-path).

## ▶ ADR-0035 Operational Readiness — repository-complete (read-only, additive) (2026-08-09)
A purely read-only operational layer in `core/` unifying the existing health sources into a 7-state rollup
(`operational_health`), an authoritative fail-closed Hosted Workspace pre-flight (`hosted_workspace_preflight`),
a flag-disable rollback PLAN that executes nothing (`rollback_plan`), and schema-conformant evidence
collection (`collect_operational_evidence`), plus a staff-only DARK API `GET /api/operational-readiness/`.
No model, no migration, no write path, no host contact, nothing armed. **No fake READY**: dark subsystems
are AWAITING_SPONSOR and the pre-flight is honest that host certification is the standing external gate.
27 focused tests green; ADR-0035 + `docs/operations/operational-readiness/` (README/checklist/DR/rollback).
**Bounded next action (Chief Architect / Sponsor):** unchanged — the platform-wide open gate is the
disposable Windows/RDS host certification (see the Notion Host Certification Record); Operational Readiness
now gives the read-only console + pre-flight to run the moment that host arrives.

## ▶ ADR-0034 Onboarding — integrated onto merged Workspace Delivery, repository-complete (DARK) (2026-08-09)
**Workspace Delivery #316 is MERGED** to `main`; **Onboarding #318 is rebased + integrated** onto it and
merged-ready. The integration: `delivery_readiness` reads the real `delivery_state` (delivery is read-model
only, never order authority); node allocation binds BOTH `execution_node` (routing) and `workspace_node`
(delivery) on the one host as distinct facts; and the separate `owner` FK was **removed** — ownership is the
single immutable `trading_account.user` (simpler + consistent with the delivery authority; migration `0006`
deleted, graph `0001–0005` clean). Password-free invariant preserved. `hosted_workspace` 325 + `execution`/
`billing` 963 tests green; 10-lens adversarial review at the integrated head. Both flags default OFF; no
order, no host action. Markers: `WORKSPACE_DELIVERY_REPOSITORY_ACCEPTED`, `ONBOARDING_REPOSITORY_ACCEPTED`.
**Bounded next action (Sponsor/Chief Architect):** choose the next Hosted Workspace subsystem to build (all
four state-core/execution/delivery/onboarding boundaries are now repository-complete + DARK), OR authorise
the host-certification gate (RDS/RemoteApp/licensing) that every remaining hosted path waits on. No
host/production/arming action without an explicit Sponsor gate.

## ▶ ADR-0034 Workspace Delivery / RemoteApp — MERGED to main (DARK) (2026-08-09)
PR #316 **rebased onto current `main`** (after the Execution Engine capstone #315/#317) — one coherent
subsystem. The migration collision (#316's `hosted_workspace 0003/0004` vs main's) is resolved: the delivery
migration is regenerated as `0005_workspace_delivery_fields` on main's `0004`; `mt5 0009` dependency
repointed; graph linear + deterministic; fresh-DB migrate proven by the suite. **Two-node authority
invariant** documented + pinned (`tests_delivery_node_authority.py`): `execution_node` (order routing) and
`workspace_node` (RemoteApp delivery) are distinct durable facts — delivery reads only `workspace_node`,
execution only `execution_node`, and a RemoteApp connection never grants execution. Single-writer boundary
re-proved; one accidental cross-write (`last_correlation_id`) removed by giving delivery its own
`last_delivery_correlation_id`. Owner-bound mint (no staff bypass), credential only inside the AES token,
DARK-first, fail-closed `DA_*`. `execution`+`hosted_workspace`+`mt5` **1200 tests green**; adversarial review
(8 lenses) recorded on the PR. Host change (RDS/RemoteApp/licensing/AppLocker/NTFS-ACL) stays a Sponsor gate —
`docs/operations/hosted-workspace/WORKSPACE_DELIVERY_HOST_CERTIFICATION.md`. Architecture §9.
**Bounded next action (Chief Architect):** review/merge the rebased #316; then rebase the parked Onboarding
PR #318 (its `owner`-FK migration renumbers after `0005`). No host/production action without a Sponsor gate.

## ▶ ADR-0034 Execution Engine CAPSTONE — repository-complete (DARK); disposable-demo trade is Nuno's (2026-08-08)
On branch `feat/adr0034-execution-capstone` (off main `cc84117`; #315 merged): the durable workspace→node
binding + provisioning contract + routing/claim enforcement close the produce→claim→execute routing capstone
(one workspace → one authorised node; node drift/unbound/mismatch fail closed). The node-aware hosted worker
= the certified bridge in HOSTED mode + a node-aware `WorkerIdentity` (no fork; single-path proof). DARK,
demo-only, default-OFF; the live bridge stays sole order-time gate. +15 capstone tests; contract/arming/
failure-matrix/cert runbook in `docs/operations/hosted-workspace/EXECUTION_ENGINE_CAPSTONE.md`.
**Bounded next action (Nuno, HARD STOP — human trade):** run the disposable-demo certification — DARK setup
via `manage.py provision_hosted_execution`, Nuno logs into a disposable demo broker + **places the single
minimum-volume demo order + deterministic close through the loop** (Claude never trades, even demo), then
Claude verifies provenance/telemetry/blast-radius. Marker until then: `EXECUTION_ENGINE_REPOSITORY_COMPLETE —
HOST_CERT_PENDING`. Then recommend next subsystem (Delivery/RemoteApp vs Onboarding).

## ▶ ADR-0034 Execution Engine — G12 completion DELIVERED (provenance/telemetry/reconcile, DARK); capstone is Sponsor-gated (2026-08-08)
The Execution Engine subsystem is repository-complete on PR #315: the authority spine (routing/arming/
active-broker/authority/pause-resume) plus the G12 provenance layer — job↔workspace + HWX-key persistence,
append-only `HostedWorkspaceExecution` occupancy, `workspace.execution_started/finished` telemetry at
dispatch/complete, the ambiguous-send reconcile driver (alert+quarantine, never re-sends), and the explicit
no-auto-resend retry stance. DARK/demo-only/default-OFF; the live bridge stays sole order-time gate; the M3c
canonical `EXECUTING` enum is deliberately NOT driven (deferred ADR-level change). 1070 tests green.
**Bounded next action (Sponsor, HARD STOP):** authorise the **capstone** — bind a workspace to a
`TerminalNode` at provisioning and run a **node-aware hosted worker** (+ the reconcile driver's live broker
evidence source). The *code* is DARK-safe to build; **arming/running it on a host is the execution-plane
"make it real" step and requires explicit Sponsor authority — it must never be armed on merge.** Do not begin
it without that authorisation. See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8.1.

## ▶ ADR-0034 Execution Engine — decisions B/C/D RESOLVED; arming + owner-bound routing DELIVERED (DARK, demo-only) (2026-08-08)
Sponsor resolved the gating decisions (still DARK/demo-only/no-arming): **B** demo-only (real=RED, deferred);
**C** one-workspace→one-process→one-account→one-route, owner-bound; **D** layered explicit arming, every
flag/field defaults FALSE, no auto-arm. Implemented on PR #315's branch: new `HOSTED_MT5_EXECUTION_ENABLED`
flag (OFF) + per-workspace `execution_enabled` field (default False, migration `0003` additive/reversible);
Provider-B readiness now ANDs the full backend arm (+ demo-only hard-reject) with distinct fail-closed reason
codes; new `execution/hosted_routing.py` owner-bound route resolver + server-derived identity + result
taxonomy; a structural no-bypass test pins the mutation-job set. Live order-time bridge gate stays the sole
order authority; no order placed/closed/modified. 20 new tests; `make check` green (backend 3203).
**Bounded next action:** the remaining DARK repository work (a follow-up increment, no arming) — G2 scheduled
observation→persist runner (freshness), G4 account↔worker entitlement at the claim seam, G5 gated provisioning
opt-in, G6 bridge-flag startup assertion, G9 pause/resume producer, G10 hosted idempotency-key — then the
demo-only host certification (`docs/operations/hosted-workspace/EXECUTION_ENGINE_HOST_CERTIFICATION.md`).
See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8.

## ▶ (superseded) ADR-0034 Execution Engine — Provider-B enablement DELIVERED (DARK, demo-only); GATED on decisions B/C/D (2026-08-08)
Branch `feat/adr0034-execution-engine` (base fresh main `059b448`, NOT merged). Inventory proved the
order-safety spine already exists + is certified (bridge order-time identity authority + per-job pin +
idempotency = 114 tests; central gate; Provider-B readiness skeleton) — Provider B is *wiring*, not a new
engine. Delivered the two backend gaps: **G1** repointed Provider-B readiness from the legacy cache (which the
M3c writer doesn't maintain → would fail-close forever) to the M3c **canonical** projection; **G3** added the
server-derived per-job identity pin, injected centrally in `ExecutionJob.save()` for every mutation type,
fail-closed. DARK + regression-safe (Provider A / Customer Zero / dark = no-op); order authority stays the
live bridge gate; no order placed/closed/modified. 27 tests + pin mutation; `make check` green (backend 3186).
**Bounded next action (Sponsor decision):** decide **B** (real vs demo-only accounts — RED), **C** (isolation
topology: one-bridge-per-workspace vs shared+entitlement), **D** (per-workspace execution-mode scoping before
any arming). Those unblock the remaining repository work (G2 observation runner, G4 entitlement, G5
provisioning, G9 pause/resume producer, G10 hosted idempotency-key) and the demo-only host certification
(`docs/operations/hosted-workspace/EXECUTION_ENGINE_HOST_CERTIFICATION.md`, prepared/not run). Do NOT arm.
See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8.

## ▶ (superseded) ADR-0034 Hosted Workspace — M3c Workspace Core DELIVERED (DARK); Sponsor picks next subsystem (2026-08-08)
The **Workspace Core** subsystem is complete on branch `feat/adr0034-m3c-workspace-core` (DARK, not merged):
the observation chain now flows Agent→Snapshot→Observation→Manager→Decision → **authoritative persistence**
(single `select_for_update` writer, stale-observation + stale-decision protection, idempotent replay, version
monotonicity, append-only `WorkspaceTransition` provenance) → **telemetry** (emitted only from the write seam,
only on a real state change, secret-free, idempotent via the shared dedup key) → **read model + DARK IDOR-safe
API**. Additive/reversible migration `0002`. 29 focused tests + writer mutation-adequacy; `make check` green
(backend 3167); multi-lens adversarial review in the PR. No production caller wires the consumer/writer; API
404s and telemetry no-ops while flags OFF. Persisted `execution_ready` is read-model only — order authority
stays `evaluate_binding`. See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §7.
**Bounded next action (Sponsor decision):** choose the next subsystem per the stated preference order —
**Execution Engine** (the human-gated control path that would *read* canonical `EXECUTION_READY` and drive
`EXECUTING`, still never letting an LLM place/size/approve an order) → then Workspace Delivery/RemoteApp →
Onboarding → multi-user. Do **not** auto-start the next subsystem. Optional LOW hardening carried forward:
hard PID-pin + DB-sourced expected binding in the host adapter; retire the diagnostic `_tick_present` check.

## ▶ (superseded) ADR-0034 Hosted Workspace — M-series MERGED to main; disposable-HOST cert is the gate (2026-08-08, DARK)
M1→M3b-2 (PRs #305–#310) MERGED to `main` in dependency order; the whole observation chain
(M1 guarded attach → M3b-2 agent → M3b-1 producer → M3a Manager) is on `main`, `make check` green, nothing
deployed. The M3b-2 **integration-cert entrypoint** (branch `feat/adr0034-m3b2-integration-cert`:
`certification.py` + `manage.py certify_workspace_observation`) composes the chain in a single guarded
attach, secret-free, refusing non-disposable paths — repo-certified (166 tests + adversarial review).
**Bounded next action (yours, HARD STOP):** run the **disposable-host certification** — on a disposable,
broker-connected demo MT5 you have **manually logged in** (Claude never enters credentials), execute
`manage.py certify_workspace_observation` per `docs/operations/hosted-workspace/M3B2_HOST_CERTIFICATION.md`
and capture TESTs A–H + never-launch/never-login/blast-radius before/during/after. Success →
`M3B2_HOST_CERTIFIED — OBSERVATION_CHAIN_PROVEN`. Do NOT begin M4 (telemetry emission). Recommended
milestone after cert: the **Workspace Manager persistence/consumer layer** (persist decisions, drive
transitions) BEFORE telemetry emission. No host mutation, no execution, no production enablement.

## ▶ (superseded) ADR-0034 Hosted Workspace — implementation-led M-series; M3b-2 repo-half done (2026-08-08, DARK)
Implementation-led development (Sponsor-authorised). Bounded, independently-certifiable, DARK increments on
stacked branches: M1 Guarded-Attach (PR #305) → M2a state machine (#306) → M2b telemetry (#307) → M3a
Workspace Manager (#308) → M3b-1 Workspace Observation Producer (#309, CERTIFIED) → **M3b-2 Hosted
Workspace Agent** (branch `feat/adr0034-m3b2-workspace-agent`, stacked on M3b-1). M3b-2 = the read-only
observation pipeline (`agent.py` + reference adapter `agent_host.py`): locate → M1 guarded attach →
read-only reads → `RawWorkspaceSnapshot` → producer → `WorkspaceObservation`. Observe-only, fail-closed,
uses ONLY M1 (injected), never launch/login/order. 145 hosted_workspace tests + AST mutation + 10-lens
adversarial review. **Bounded next action:** open the single focused M3b-2 PR (base = M3b-1 branch), confirm
genuine CI green, and **STOP**. Two Sponsor-owned items block full closure: (1) **disposable-host
certification** — needs a broker-connected disposable MT5 (Nuno; credentialed login is prohibited for the
agent) + live-host execution, per `docs/operations/hosted-workspace/M3B2_HOST_CERTIFICATION.md`; (2)
**merge-sequencing** of M1 #305 + the M3b-1 stack onto one integration base (disjoint unmerged branches). Do
NOT begin M4 (telemetry emission) until M3b-2 is certified and the Sponsor authorises it. No consumer wiring,
no migration, no flag, no host mutation, no execution.

## ▶ Hosted Persistent MT5 Workspace — Increment 3 shipped (2026-08-07, DARK); awaiting Sponsor
ADR-0033 accepted-with-conditions. PR #301 (foundation) + #302 (readiness abstraction + hardened opening
gate) MERGED. Increment 3 (branch `feat/adr0033-inc3-pilot-plumbing`) = **complete trade-operation
identity safety**: CLOSE + MODIFY now carry the same identity invariant as PLACE (pre-send
`verify_mutation_identity` before every `order_send`; all 4 mutation sites gated). **Bounded next action:**
the remaining pilot-plumbing (durable routing wiring + server-side producer pin-derivation, observer
pause/resume, host attach probe, read-only API, staff observability) is a SEPARATE follow-up increment —
the repository is NOT yet full-pilot-ready. Then Sponsor approval to open the disposable-host pilot (16
checks) + RULE-11 NTFS-ACL cert + the RDS/licensing decision. No host mutation, no execution enablement.

## ▶ (superseded) Hosted Persistent MT5 Workspace — Increment 2 shipped (2026-08-07, DARK); awaiting Sponsor
ADR-0033 accepted-with-conditions. Increment 1 (PR #301, foundation) MERGED. Increment 2 (branch
`feat/adr0033-inc2-readiness-abstraction`) done DARK: two-provider readiness abstraction + hardened
order-time gate (mandatory identity pin + TOCTOU narrowing), Provider A regression-identical, migration
`trading 0015`. **Bounded next action:** obtain Sponsor approval to open the disposable-host pilot (16
checks) — the single gate that unblocks everything downstream: RULE-11 per-user NTFS-ACL certification,
EXP-1 manual-login attach → IPC, wrong-account order-time rejection, reboot auto-reconnect — plus the
commercial RDS/licensing decision. Repository follow-ups (additive, non-safety, deferred): observer
pause/resume wiring, read-only workspace API, observability projection, routing implementation + producer
pin-plumbing (Tension 2), the host attach probe. No host mutation, no execution enablement until then.

## ▶ Supervised installer — engineering-complete (2026-08-06); NOT deployed; awaiting Sponsor gate
Branch `feat/supervised-installer` (base `main` `be7f215`). Resolves the 2026-08-06 host-deploy blocker:
`install_service.ps1` now takes a mandatory `-InstallProfile Dark|Supervised` and is the **single sanctioned
install mechanism** — it does the post-install `sc config obj=` virtual-account assignment + `SeServiceLogonRight`
grant, verifies `SERVICE_START_NAME == NT SERVICE\GuvFXBetaAgent` (rejecting LocalSystem), uninstalls-first on
re-install (WinSW v2.12 has no in-place update), and **auto-rolls-back (verified)** on any failure. A 7-lens
adversarial review folded in 6 fixes (verified uninstall/removal, refuse-when-baseline-XML-unknown, `$RunAsUser`
pin, exit-code checks). `make check` green; 26 installer tests + contract JSON + ADR-0013 addendum. **Bounded
next action:** obtain Sponsor authorisation to re-attempt the Windows-host-only supervised deploy using the
installer (PLAN then `-Apply`), per `docs/operations/validation-agent/deployment-min-hardening.md §4`. No
host mutation until then; `:8788`/#12/#1 untouched.


## ▶ Validation Agent MINIMUM Production Hardening — engineering-complete (2026-08-06); NOT deployed; awaiting Sponsor gate
Branch `feat/validation-agent-min-hardening` (base `main` `f5d8389`). Implements RR-1/2/3/4/11 as repository
engineering: supervised WinSW target profile, signed-NEGOTIATE readiness probe, durable lifecycle logging,
single-instance + launch enforcement (`agent_supervised`), monitoring + named alert delivery, read-only Ops
surface. A 6-lens adversarial review folded in an **exclusive OS bind** (`allow_reuse_address=False` +
`SO_EXCLUSIVEADDRUSE` — SO_REUSEADDR let a 2nd process hijack `:8791` on Windows), an **advisory lock** (never
vetoes a start), **crash detection** (`AGENT_CRASHED` + non-zero exit so WinSW restarts), and a real
`agent_crash_loop` alert. `make check` green; no DB migration. **Bounded next action:** obtain Sponsor
authorisation for the separately gated Windows-host + backend deployment (`docs/operations/validation-agent/
deployment-min-hardening.md`) — install the supervised profile + provision the readiness probe/alert owner.
Do NOT apply any host/service/firewall change before that authorisation; `:8788`, Customer Zero #12 and live
account #1 stay untouched.


## ▶ Validation-UX packet — engineering-complete (2026-08-05); PR #288 OPEN; NOT deployed
Branch `fix/validation-ux-timeout` (base `main`) turns broker validation into a modal interaction with a
contextual next action, customer-safe errors on every path, a duplicate-click guard, graceful reconnect after
a dropped connection, and the backend gunicorn timeout raised (120→190s) above the 175s VALIDATE_LOGIN budget.
Full timeout chain audited in `docs/VALIDATION_TIMEOUT_CHAIN.md` (reverse proxy needs no change). `make check`
green (backend 2638 OK / frontend 123 / lint 0-err / build). **Bounded next action:** obtain Sponsor
authorisation to deploy — a **backend image rebuild** (for gunicorn 190) **+ frontend rebuild** — after which
Nuno re-runs the browser Test connection on disposable account #13. Do NOT deploy before that authorisation;
Customer Zero #12 and live account #1 stay untouched.

## ▶ Customer Journey Consolidation & Telegram Readiness — engineering-complete (2026-08-05); DARK; awaiting Sponsor gate
Branch `feat/ipr-journey-consolidation` (base `dcea807`) makes `/accounts` the single canonical broker-account
page, adds the read-only signal-copy readiness endpoint + `SignalCopyReadiness` panel (replacing "Not armed"),
maps every arm refusal to customer-safe copy, and removes operator/backend terminology from customer copy —
all behind default-OFF flags. `make check` green; adversarial review no-HIGH. **Bounded next action:** obtain
the Sponsor decision to **merge this DARK** (on CI green) — nothing else. Browser acceptance with a disposable
user is a SEPARATE, Sponsor-authorised packet and additionally depends on the still-outstanding environment
gates (WP6B multi-tenant execution, `BETA_RUNTIMES_ENABLED` on a certified host + broker-login ACL,
`BETA_SELF_SERVE_ARM_ENABLED` + `INTERNAL_PILOT_ARM_APPROVED_EMAILS`). Do NOT arm any flag or deploy here.

## ▶ Broker Connectivity Trusted Beta — WP5.4 ops package + WP6 certification PLAN COMPLETE (2026-08-04); DARK
The full engineering plane (WP1A→WP5.3) is merged DARK; the WP5.4 operations-readiness package and the **WP6
multi-tenant certification PLAN** are authored: `docs/operations/broker-connectivity/` (WP5.4 arming/rollback/
incident/support/monitoring + WP6 `wp6-*` certification matrix/evidence/release-gate), validation tests
`tests_wp54_readiness.py` + `tests_wp6_certification.py`.

**WP6A (shared-environment non-destructive certification) DONE (2026-08-04):** 433 tests executed all-pass;
verdict **GO WITH CONDITIONS** for a tightly-controlled Internal Pilot (docs/operations/broker-connectivity/
wp6a-*). **Bounded next action:** none in the repository — **WP6B (isolation/concurrency/load/failure/capacity)
remains OUTSTANDING and needs the disposable environment** (a Nuno-provided disposable demo account + the Windows host; task #108) and is
Sponsor-gated. Do **not** arm any flag, deploy, or invite beta users. When Nuno authorises WP6 execution, run
the `wp6-test-matrix.json` cases in the disposable env, capture evidence per `wp6-evidence.json`, complete
`wp6-release-gate.json`, and only then does the Sponsor decide GO / GO-WITH-CONDITIONS / NO-GO. Execution-gate
arming (arming stage 6) + invitation (stage 7) require **WP6 PASS + explicit Sponsor approval**.

## ▶ Customer Zero MATERIALISE remediation — engineering-complete (2026-08-01); awaiting merge + Sponsor gate
Remediation of the CZ MATERIALISE timeout/idempotency/retry defect is engineering-complete on branch
`fix/cz-materialise-timeout-idempotency` (client-side only, NO migration, NO agent change; `make check` green;
ADR-0023; `docs/POST_INCIDENT_CZ_MATERIALISE_TIMEOUT.md`). Provisioner is DARK; slot-2 orphan left untouched.

**Bounded next action:** the remediation is deployed (PR #252, image `d06b13e`), and the governed cleanup +
recovery tooling is engineering-complete (ADR-0024, branch `feat/cz-orphan-reclaim-recovery`: `reclaim_beta_runtime`
+ `recover_beta_runtime`, dry-run by default). Merge the tooling through normal governance, then request the
single Sponsor decision **"Customer Zero – Orphaned Slot Cleanup Dry-Run"** (`reclaim_beta_runtime … --probe-agent`
read-only, no `--apply`). Do **not** apply cleanup, recover, arm, or retry without that authorisation.

## ▶ Customer Zero + Trusted Beta — Phase A COMPLETE (2026-07-31); Phase B next
Programme directive widened Customer Zero to a full **trade-execution → ingestion → analytics** journey and
made the golden the permanent baseline. Full phased plan (A golden re-stage → B Phase-4 keyring → C execution
plane → D trading validation → E Trusted-Beta readiness): **`docs/TRUSTED_BETA_CZ_IMPLEMENTATION_PLAN.md`**.

**✅ Phase A DONE (2026-07-31): golden re-staged + promoted.** Build **5.0.0.6073** is the active beta golden at
`C:\GuvFX\golden\newMT5` (585 files, tree digest **`db54d94a…`**); prior golden retired-but-retained
(`newMT5.retired-20260731T072529Z`); Machine env re-pinned `BETA_AGENT_GOLDEN_DIGEST` + `BETA_AGENT_GOLDEN_MANIFEST_VERSION=5.0.0.6073`
(both required — B2 correction); agent Running. Nuno estate untouched. Blocker A REMOVED. Installer mode
`-ApplyGoldenAclOnly` shipped via PR #246. Evidence: `evidence/beta-agent-phase3-cert/GOLDEN_PROMOTION_2026-07-31.md`.

**One bounded next action — authorise Phase B (signing-key/keyring infrastructure):** provision the matching
agent + provisioner keyrings so `guvfx-beta-provisioner` stops logging `unknown_key_id` and ProvisioningJob #1
advances QUEUED → NEGOTIATE → runtime RUNNING for account #12. This is now the SOLE remaining blocker to the
"Runtime Running" milestone. Key finding still stands: the beta **execution plane is unbuilt** (Phase C) — a beta
slot "RUNNING" is view-only/broker-independent; Session-0 `order_send` on a slot is **unproven**. Do NOT begin
Phase B without Sponsor authorisation; DECISION GATE C0 (per-slot-bridge vs per-VM) deliberated in parallel.

## B3P-2 — on-demand task model decided + implemented; final slot-1 lifecycle next (2026-07-25)
TSV task-discovery is complete (`#212`/`#213`/`#214`). The follow-on task-enablement blocker is **resolved by
[ADR 0017](ADRs/0017-beta-task-enabled-triggerless-on-demand.md)**: the eight beta tasks are ENABLED but
TRIGGERLESS at rest. Installer registers them enabled (no `Disable-ScheduledTask`); credential-free
`-EnableTasksOnly` migrates an already-provisioned pool; runtime gate adds a zero-triggers invariant; both VERIFY
and enable paths assert no non-service principal can Run a task (RULE 11, host-measured safe). One bounded step:
- [ ] **Apply on host + run the full native slot-1 lifecycle.** Re-stage `install_pool.ps1`, RULE-9 parse, run
  `-EnableTasksOnly` (credential-free) to enable the eight tasks, then the signed
  `NEGOTIATE→VERIFY ABSENT→START→VERIFY PRESENT→STOP→VERIFY ABSENT→TOMBSTONE→RELEASE→Available` on slot 1 (the
  ADR-0016 occupancy `1f1b4b83…` gen 1 releases first, gen → 2). Production MT5 (4336) + bridge (13292) untouched.

## B3P-2 ADR-0016 Option A — merged + re-staged, host proof gated on Nuno (2026-07-25)
The launch-time process-ACL grant that makes unprivileged PRESENT attribution work. **Merged** (main
`23f38d8` #209 + parse-fix `fd716b8` #210), **re-staged** to the host, all install/wrapper scripts parse
**0 errors** under PS 5.1. One credentialed step blocks the rest:
- [ ] **Nuno: run `install_pool.ps1 -Apply`** on the host (prompts for the 4 slot `TASK_LOGON_PASSWORD`s,
  which the model must never see). It re-registers the 4 launch tasks with the wrapper action, creates + ACLs
  `C:\GuvFX\beta\launcher`, stages the hash-pinned `slot_launch.ps1`, and runs the VERIFY read-backs.
  **Re-stage the bundle first is already done** (byte-identical to main; manifest INTEGRITY_OK).
- [ ] **Then (autonomous):** CLM check **as `guvfx_b_slot1`** (if CLM enforced → hash-pinned precompiled exe
  fallback); PRESENT proof under `NT SERVICE\GuvFXBetaAgent` (before-grant `OpenProcess(slot)` DENIED →
  after-grant ALLOWED at `PQLI|READ_CONTROL` yielding the slot path + `guvfx_b_slot1` object-owner SID ==
  account SID; production stays denied/session-excluded; STOP still terminates a granted runtime = ACE
  additive); then slot-1 VERIFY→STOP→TOMBSTONE→RELEASE→Available, gen +1. Production MT5 (4336) + bridge
  (13292) untouched.

## B3P-2 RELEASE operation — SHIPPED to PR, host proof pending (2026-07-24)
`op_release` (ADR 0014, PR #200) closes the two lifecycle gaps below: it is the RELEASE protocol op that
advances the per-slot generation and frees the slot after TOMBSTONE, sourcing its proofs from a live
`observe_process → ABSENT`. 639 tests + `make check` green; real `build_agent` E2E proven offline.
- [ ] **Re-stage the agent bundle to the host, then prove slot 1** through the native lifecycle:
  `NEGOTIATE → VERIFY → STOP (only if VERIFY finds it running) → TOMBSTONE → RELEASE → Available`, gen 1→2,
  complete audit chain, production MT5 (pid 4336) + bridge (pid 13292) untouched. No manual intervention.
- [ ] **Deploy ordering:** the agent bundle (RELEASE present) must re-stage before/with any backend that
  expects it — `assert_compatible` requires the full `PROVISIONING_OPERATIONS` set (fail-closed).
- [ ] **Deferred to CVM-Inc-5:** wire the backend to SEND RELEASE after TOMBSTONE (`_drive_deprovision`),
  else a backend-driven deprovision tombstones without freeing. No live impact (`BETA_RUNTIMES_ENABLED` off).

## B3P-2 Phase 2A — waiting at the APPLY gate (2026-07-23)
Golden image approved and pinned; `install_pool.ps1` PLAN is clean; nothing is installed.
- [ ] **Nuno: accept the PLAN, then run `-Apply` locally** — it prompts for four passwords, which the model
  must never see, request, log or store. Invoke with **`-GoldenDir C:\GuvFX\golden\newMT5`**; the built-in
  default `C:\GuvFX\beta\golden` does not exist and aborts.
- [ ] **Re-stage the bundle first.** PR #181 adds a comment-only correction to `install_pool.ps1`, so the
  host copy no longer matches Git. Merge, re-copy, re-verify the checksum, parse-validate (RULE 9).
- [ ] After APPLY: Phase 3 verification → Phase 4 service-start gate → Phase 5 observation probe →
  Phase 6 bounded MT5 viability trial (**the trial question — does a GUI MT5 run under a
  `TASK_LOGON_PASSWORD` task with no interactive session — is still unanswered**).
- [x] ~~`open_handles()` has no supported Windows implementation~~ — RESOLVED by WS-B (PR #199): Restart
  Manager probe, host-proven with positive/negative controls.
- [x] ~~`release()` implemented but unwired (pool exhausts after `pool_size` tombstones)~~ — RESOLVED by the
  RELEASE operation (ADR 0014, PR #200); see the RELEASE section at the top. Backend-SEND wiring is the
  only remaining piece (CVM-Inc-5).

## Beta Onboarding — headless co-hosted vertical slice (2026-07-21) — onboarding stays CLOSED
Architecture is now **non-interactive headless co-hosting on the existing box** (no RDS/RemoteApp — supersedes
the 07-20 Option A plan); execution is a **vertical slice**. Increments 1–4 shipped (runtime state machine +
capacity + provisioning driver + Verification Report + broker-independent decoupling + broker abstraction).
- [ ] **Broker-login verification stage** — the ONE deferred part of the first slice. Blocked on Nuno providing
  a **separate disposable demo broker account** (NOT prod / existing demo). When available: wire a real MT5
  `verify_login` on the broker abstraction, flip `PROVISIONING_REQUIRE_BROKER_LOGIN=1` for beta, prove a runtime
  reaches RUNNING with `broker_login_verified=True` + exact identity match (control 8).
- [ ] **Finish the broker-independent slice wiring:** strategy assignment → 0.01 per-assignment sizing →
  AUTO_DEMO-ready state → truthful Account Status + Dashboard for a beta runtime (no broker connectivity needed).
  Each: test + adversarial review + controlled deploy with gates OFF.
- [ ] **Do NOT enable onboarding** until Phase 4 isolation gates pass (see KNOWN_ISSUES). No procurement without Nuno's approval.


## TI execution-gap follow-ups (2026-07-16)
- [ ] **Watch the daily-drawdown behaviour across a full day** — today's cumulative TI realised PnL
  reached −772.80 (still < $2000). If a losing streak pushes past −$2000, `daily_drawdown_hit` will
  correctly halt for the rest of the UTC day; confirm that reads correctly on `/operations.risk_state`.
- [ ] **Broker-time/UTC boundary for the drawdown day** — plan 27 closing at broker-03:07 (UTC 00:07)
  counts in the correct UTC day here, but the ~3h broker offset means the drawdown "day" and the
  broker trading day differ; tied to the pending broker-timezone probe.

## Bridge-stall follow-ups (2026-07-16)
- [ ] **After deploy, confirm the 429 storm stops** — worker `loop_error`/`rate_limited` rate → ~0,
  orphaned-SYNC count → ~0. SOAK the claim rate under active trading (signal-time burst).
- [ ] **Consider a dedicated worker throttle scope** if, under heavy concurrent load, one prioritized
  claim/loop plus other internal clients still approaches 100/min (evidence did not warrant it yet).

## TP-protection finalisation follow-ups (2026-07-16)
- [ ] **Complete the 24/48/72h soak** — the durable latency instrumentation (`close_ingested_at` +
  `protection_latency`) is live; aggregate before/after latency + soft-deferral distribution from
  natural trades. SOAK-IN-PROGRESS; do not force a trade.
- [ ] **Verify the broker UTC offset** (`BROKER_UTC_OFFSET_HOURS`, currently assumed +3, unverified) —
  the two broker-anchored latency segments (A, H) depend on it; the offset-independent
  ingestion→verified segment does not. Tied to the pending broker-server-timezone probe.

## TP-protection latency follow-ups (2026-07-16 watcher packet)
- [ ] **After arming the watcher, capture before/after latency** on the next natural TI trade where
  TP1/TP2 close while TP3 runs (target: TP2-lock verified within seconds of ingestion, not ~1 min).
- [ ] **Diagnose the intermittent MT5 bridge SYNC/PLACE_ORDER ~6-min hang** if `protection_sync_stall`
  fires again — the short lease bounds the symptom but the bridge-side stall is the root.

## Post-deploy stabilisation follow-ups (2026-07-16 packet)
- [ ] **Capture the first natural TP2_LOCKED broker proof** now that the ladder is armed + hardened
  (leg 3 SL → the TP2 price on a signal where TP1 and TP2 both close while TP3 runs). Do not force.
- [ ] **Confirm the re-scaled drawdown admits the next post-loss signal** on the next day ti_signals
  takes an early loss then signals again (expect promotion, not `daily_drawdown_hit`).
- [ ] **Broker-server timezone probe** (still Red/Nuno) — also aligns the drawdown "day" boundary.

## Post-incident stabilisation follow-ups (2026-07-16 packet)
- [ ] **Capture the first natural incremental-TP-protection broker proof** on the next eligible
  ti_signals plan (TP1→remaining SL at entry; TP2→TP3 SL at the TP2 price). Auto-captured; still
  EVIDENCE-PENDING. Do not force a trade.
- [ ] **Operator (PM): the 2 stale OPEN CRITICAL alerts** — `RECOVERY_CIRCUIT:global` (2026-07-07)
  and `EXECUTION_PIPELINE:0:0` (2026-07-15 14:29, pre-dates the packet). Ack/clear; decide on
  enabling the dormant reliability core.
- [ ] **Confirm the soak cron now accumulates** hourly snapshots (log-perm fixed 2026-07-16); read
  48–72h trends once available.

## Current next action (single)
- [ ] **Complete the approved winter broker-timezone probe after market open following
  the 2026-10-25 DST transition.** Pre-transition controls passed on 2026-10-24,
  but Saturday's latest M1 bar was stale and current bridge account identity was
  not independently exposed. Re-confirm TradersWay-Demo broker identity and capture
  a fresh M1 bar vs NTP-synchronised UTC. Until then, do not add a winter offset,
  normalise across the DST boundary, or run a broad backfill. See
  `docs/evidence/broker_timezone_evidence_v2_pretransition.md`.

> ✅ Done 2026-06-28: **S1** (approved `GuvFXData` storage root provisioned) and
> **GFX-PKT-006D-A2-P5** (first durable immutable raw object + provenance manifest,
> SHA-256-verified in GuvFXData; idempotent). This is the first real GuvFX
> market-data object.

> The synthetic 006C foundation arc is fully merged (PR #36, `main` `148437a`). The
> live frontier is the **006D** real-data acquisition workstream in the dedicated
> `guvfx-windows-history-agent` repo + governed VPS probes — see
> `docs/PROGRAMME_STATE.md`. Notion (*Current State v0.52*) is authoritative.

## Phase-2 hardening + signal-copy follow-ups (2026-07-15 packet — separate track)
- [ ] **Nuno decision (Red): arm the provider-command engine** — `PROVIDER_COMMANDS_ENABLED=1` +
  ti_signals `command_engine_enabled=True`, in a controlled window (see KNOWN_ISSUES). Until then it
  records commands but takes no action.
- [ ] **Capture the first natural incremental-TP-protection broker proof** — on the first eligible
  ti_signals plan, confirm a `MODIFY_POSITION` `result.verified_sl` for BOTH stages: TP1→remaining
  legs' SL at entry (BREAKEVEN) and TP2→TP3 SL at the TP2 price (TP2_LOCKED). Auto-captured, not
  forced. Until then the two headline claims read EVIDENCE-PENDING (see KNOWN_ISSUES).
- [ ] **Soak result becomes meaningful after ≥24–72h** continuous armed operation — read
  `SoakSnapshot` trends (hourly cron installed).
- [ ] **Operator (PM): reliability core + circuit breaker** — enabling `RELIABILITY_CORE_ENABLED` and
  resetting the stale `RECOVERY_CIRCUIT:global` breaker (carried over from the prior packet).

## Production-stabilisation follow-ups (2026-07-15 packet — separate track)
- [ ] **Capture auto-breakeven broker evidence** on the first natural TP1 close (`MODIFY_POSITION`
  job `result.verified_sl` + leg `breakeven_applied_at`) — the one pending WS-B verification.
- [ ] **Operator decisions (PM/Nuno):** reset the stale `RECOVERY_CIRCUIT:global` circuit breaker and
  decide whether to enable `RELIABILITY_CORE_ENABLED` (turns on automated recovery) — see KNOWN_ISSUES.
- [ ] **Optional:** add an `/operations` nav link (page is deployed, URL-only today).

## PM improvement backlog (in progress, Claude-as-PM)
Green/Amber items proceed autonomously; Red items are flagged for Nuno's approval.
- [x] **A — reconcile these stale handoff docs** to the true 006D/S1 state.
- [x] **B — `docs/PROGRAMME_STATE.md`** consolidated packet→repo→status→evidence index.
- [x] **C — `GUVFX_DATA_ROOT` preflight validator** — `scripts/check_data_root.py`
  + `tests/test_data_root.py`, wired into `make governance-check` + CI.
- [x] **D — evidence-factuality linter** (file/test counts, clean-tree, checksums).
- [ ] **E — enforce read-only MT5 boundary** (verify/added CI AST guard).
- [ ] **F — broker-server timezone probe** — **NEEDS NUNO APPROVAL (Red, data)** — *next gate*.
- [ ] **G — live Trading path standing risk-watch** (kill-switch, failure modes).
- [ ] **H — ratify the Blueprint** (Proposed → Approved) — **NEEDS NUNO SIGN-OFF**.
- [ ] **I — reconcile role vocab + ADR-009 numbering collision**.
- [x] **J — backup & DR** — decided: Phase-1 NAS-local (RAID); offsite deferred.
- [x] **K — record PM governance state in Notion** (operating model + S1/P5 records).

## P0 (historical)
1. [x] Resolve local docs diffs cleanly: either (a) commit `docs/HANDOFF.md` + `docs/STATUS.md` on a small `docs/...` branch and open a PR to `main`, or (b) restore them if they are outdated. — done 2025-12-16
2. [x] Confirm repo health: run `make check` on `main` and on the active feature branch. — done 2025-12-16
3. [x] Broker autocomplete MVP: define acceptance criteria and implement debounced broker search + selection flow. — done 2025-12-16
4. [x] Add tests/guardrails for broker autocomplete (minimum: type-safe API response handling + basic UI state tests if available). — done 2025-12-16

## P1
1. [ ] Cleanup follow-ups: ensure `.trash_duplicates/` stays ignored and remove any remaining duplicate “(1)” / “ 2” files if they reappear.
2. [x] Switch login reason parsing to a lazy `useState` initializer so the client-only `window` lookup happens safely.
3. [x] Silence the remaining frontend ESLint warnings in `accounts`, `backtests`, and `profile` so `make check` stops failing because of lint.
4. [x] Track keyboard navigation edge cases (wrap, visibility, focus) as follow-up work before the next release; `fix/broker-autocomplete-edgecases` re-applied the debounce/keyboard nav/abort flow for broker suggestions and now needs verification on real data. — done 2025-12-16
5. [x] VPS deployment + domains + Traefik + Guacamole routing completed and serving production traffic (live 2025-12-16).
6. [ ] Verify MT5 handoff automation end-to-end (multiple accounts) using the shared `/srv/guvfx/mt5_handoff` configs.
7. [ ] Investigate/fix MT5 mouse input reliability through Guacamole (mouse clicks freeze until File menu is toggled).
8. [ ] Harden MT5 automation (secure password handling, per-account JSON, and optional `SUBMIT=1` gating for `apply-account-config`).
9. [ ] Bake the `apply-account-config` automation + Openbox autostart into the `mt5free-desktop` image once the workflow stabilizes.
10. [x] Decision: continue using host bind mounts for MT5 automation scripts rather than baking them into the container images. — done 2025-12-16

## Parking lot (later)
- Ideas/notes that are **not** committed work

## Backlog (documented, not scheduled)
- [ ] **Registration Flow Enhancement** — Multi-step registration with email verification, hosting selection, compliance acknowledgments, and 2FA. See [`docs/REGISTER_FLOW_TODO.md`](./REGISTER_FLOW_TODO.md) for full plan.

## 2026-10-30 — LIVE copier exact-pair (ADR-0057, DARK PR)

One bounded next action: **Sponsor review of the DARK PR and a go/no-go on Phase 1 (DARK deploy +
`trade_copier/0008` migration) of `docs/MT5_COPIER_LIVE_EXACT_PAIR_RUNBOOK.md`.** Everything downstream
(enable the follower runtime LIVE boundary, grant the authorization, arm, the one-order acceptance) stays
Red/Sponsor-gated per-step and must not proceed on this packet. Do not merge, deploy, migrate, enable flags,
create an authorization, change `is_active`, restart bridges, or place an order.

## 2026-10-30 — ADR-0049 LIVE bridge provisioning integrator (DARK PR)

One bounded next action: **Sponsor review + merge decision on the DARK integrator PR**, then (separately
Red-gated, not on this packet) a DARK backend deploy carrying it so `provision_authorized_live_copier_bridge`
/ `restore_copier_bridge_execution_off` exist on the host, and finally the Sponsor-gated per-step one-order
acceptance in `docs/MT5_COPIER_LIVE_EXACT_PAIR_RUNBOOK.md`. Nothing is armed/deployed by this packet. LIVE
close/modify/partial-close remain fail-closed.
