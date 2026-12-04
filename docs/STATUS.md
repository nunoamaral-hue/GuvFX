# GuvFX — Project Status

> **2026-12-04 — Strategy Lab HTF pullback Part 50: consolidation + adversarial verification (gate OFF) — ONE
> consolidated receipt; #50 binding CONFIRMED; §7 calibration corrected; destination + digests NOT verifiable from
> records; signer fixtures PASS (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 50; ADR-0149;
> `docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md`).**
> **Identity (Task 1a) — CONFIRMED:** the deployed #50 bridge config (`C:\GuvFX\tenants\50\bridge.env.bat`, read
> value-blind) pins `MT5_EXPECTED_LOGIN` = recorded #50 (`…32`) + `MT5_EXPECTED_SERVER=IS6Technologies-Live`, no
> range-gate flag (OFF); corroborated in-repo (`SERVER_IDENTITY`, `BROKER_NATIVE_SYMBOL="XAUUSD.std"`,
> `bind_pilot_identity`, the #50 pilot docstring). So #50 = `…32`/`IS6Technologies-Live`/`XAUUSD.std`; the Part-49 viewer
> was a **sibling** account (`…31`) → the axis facts transfer as **server+symbol** properties. Part-49 caveat (1)
> resolved; PM-owned axis Amber unchanged. **§7 (Task 1b) CORRECTED:** calibrate by comparing one in-window November
> candle's raw time to an **external dated UTC reference for that same candle** (not a current NTP instant); both
> interpretations tabled (A treat-as-UTC → +2 h mismatch; B subtract → match); exact smallest M1 request + RULE-11
> controls + pass criteria given; gate stays OFF. **Destination (Task 2, Blocker B):** `verified_from_records=false` —
> no approved TIM admitted-release destination recorded; mechanism verified (`GUVFX_DATA_ROOT` fail-closed,
> `--dest-root`-driven). Verifier widened the gap: `storage.py:RawStore` is synthetic-only (real RAW writer out-of-repo),
> and the destination **host + OS are undecided** (docs recommend a **separate Linux runner**, NOT the broker server
> IS6Technologies-Live); same-as-`GuvFXData` vs separate root undecided. **Digests (Task 2, Blocker C):**
> `verified_from_records=false` — operator-supplied, no preflight cross-check; recomputed offline (RULE-11 controlled,
> independently reproduced): contract `001ea4f5…`, validator-A(v0.3) `eb487f13…`, validator-B(v0.4) `056fc014…`;
> production validator = **candidate B by inference** (not a records match); verifier noted candidate A IS committed as a
> C3 checksum (cuts against B). **Signer fixtures PASS** 22/0/0 (transfer + resume; fixture-level, disposable key).
> **Security finding (redacted, flagged not fixed):** two committed handoff docs carry the #50 MT5 login in cleartext —
> operator to review. Gate OFF; no live range read / rebuild / signing / pin-store write / NAS publication; Part-45 batch
> UNUSED; posture SEALED; lifecycle PM-owned.**

> **2026-12-04 — Strategy Lab HTF pullback Part 49: evidence + fixture preflight (gate OFF) — one preflight receipt
> produced; live gold axis evidence ACCESS-BLOCKED; no live range read (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 49;
> `docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md`).**
> Nuno (Sponsor) authorized evidence collection + fixture preflight; the full Part-45 batch stays unused. **Axis:**
> confirmed the deployed #50 range route returns RAW server-local epochs (bridge adds no offset / makes no UTC claim);
> staging NORMALIZES with a single −7200 subtraction (`native_bridge_pages_to_utc_rows`), calendar-reconciled,
> fail-closed. All retained repo evidence (`broker_timezone_evidence_v1/v2`) is TradersWay-Demo / EURUSD / M1 /
> count-route → proves the mechanism only (RULE 11), NOT the #50 gold axis; the gold D1 boundary minute, H4/M15 grid,
> and an independent in-band UTC anchor remain UNVERIFIED. **Runner/destination:** merged `run_tim_is6_50_native_pilot`
> executes at `03b25f2d` (imports resolve, wired; fixtures 22/0/0); destination = `--dest-root`→`GUVFX_DATA_ROOT`
> (fail-closed absolute+repo-external), production value UNDECLARED; no prior `guvfx.nas_admission.v1` release
> (writer↔reader reconciles structurally). **Bundle digests:** NOT pinned — operator-supplied run-time inputs; NEW
> ambiguity — the repo disagrees on the authoritative bundle for a v0.4 manifest (v0.3 vs v0.4 validator module; no
> v0.4 schema-file list) → Sponsor decision. **Signer:** `GuvFX_TimBatchSigner` Ready; transfer + resume fixtures pass
> (22/0/0); real out-of-band `wf_sign.ps1` handoff not host-installed. **One wording conflation** proposed-for-review
> (`map_source_open_to_event_start_utc` docstring; behaviour correct). **Blockers:** (A) gold axis evidence → needs the
> authorized terminal inspection (ACCESS-BLOCKED: `guvfx.com` is the public unauthenticated landing page; agent won't
> enter credentials) or the proposed un-run range calibration (receipt §7); (B) sealed `GUVFX_DATA_ROOT` undeclared;
> (C) authoritative bundle undeclared. Gate OFF; no live range read / image rebuild / operational signing / pin-store
> write / NAS publication performed. Posture SEALED. Lifecycle PM-owned.**
>
> **UPDATE (same day) — Blocker A axis evidence GATHERED firsthand.** Nuno authenticated and authorized the read-only
> terminal inspection (agent entered no credentials, value-blind). On `IS6Technologies-Live` / `XAUUSD.std`: D1
> server-day boundary = **00:00 server** (`d1_boundary_local_min=0`), H4 grid **00/04/08/12/16/20**, M15 grid
> **:00/:15/:30/:45**, independent UTC anchor **+2** (real UTC `15:10:20Z` vs server `17:10:21`). New record
> `docs/evidence/broker_timezone_evidence_v3_is6live_xauusd_terminal.md`; 3-refuter check CONFIRMED offset+grid.
> **Two caveats:** (1) the viewer bound to a **different IS6Technologies-Live account, not the #50 terminal** — facts
> transfer as **server-wide** properties, operator to confirm #50's server/symbol binding; (2) the anchor reads the
> server **display** clock and is a **measurement/consistency note**, NOT an adjudication of the PM-owned axis Amber.
> Residual A = operator confirms #50 binding + formally asserts the 3 acceptance refs; PM adjudicates the Amber.

> **2026-12-04 — Strategy Lab HTF pullback Part 48: authorized merge of #752 DONE; live pilot FAILS CLOSED on unmet
> preconditions — NO broker read; gate left disabled (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 48; ADR-0149 Part-48 addendum).**
> Nuno (Sponsor) authorized — via the Part-48 chat packet — the repository merge of #752 and the single Part-45 XAUUSD
> pipeline batch (scoped-pin install, managed signing in place, admission of the three releases). **Phase 1 DONE / GREEN:**
> #752 reconciled at `42a4cc6d` (clean superset of `main`; 5/5 checks green on the exact reviewed head), merged to `main`
> at merge commit `03b25f2d` with the branch `feat/tim-p46-native-pilot-runner` **preserved**; post-merge CI on `main`
> **success**. **Phase 2 preconditions (read-only, gate off):** live #50 bridge hash `87d3a3e1…f5f4e7` **matches** the
> Part-45 receipt; `GuvFX_TenantBridge_50` Running, `:8807` listening, watchdog `GuvFX_TenantBridgeWatchdog_50` Ready,
> **gate disabled** (`MT5_RATES_RANGE_PILOT_ENABLED` absent → route 403), `:8788` untouched; managed signer
> `GuvFX_TimBatchSigner` Ready, approved operational key `ed25519-ff37421d…` active (valid 2026-11-26→2027-11-26, prior
> real signing recorded Packet-AA 2026-12-01). The hard cap `2026-11-26T00:00:00Z` is a DATA bound (per-bar
> `assert_read_window`), **not** a wall-clock deadline, so running now over historical bars is code-consistent (matches
> the Part-48 intent). **BLOCKED — fail closed, no fabrication:** (A) the three step-1 operator **acceptance-evidence
> refs** (`utc_axis_anchor` / `d1_server_day_boundary`+evidenced boundary-minute / `native_grid_alignment`) are **not
> recorded** — they are the explicit human axis-safety control, and the `utc_axis_anchor` true-UTC claim rests on the
> PM-owned Amber axis finding ("both cannot be correct") an LLM must not adjudicate; (B) the production `GUVFX_DATA_ROOT`
> destination is **UNVERIFIED / UNDECLARED** (no data-root pin store exists to install the scoped pin into); (C) the
> contract/validator bundle digests are **unresolved** to real values. **Phase 3 NOT performed:** no gate enable, **NO
> broker read**, no signing, no admission, pin NOT installed. Scheduling/trading OFF; evaluator IDLE; EURUSD forward
> window + frozen holdout SEALED; broad gold PENDING. Lifecycle PM-owned (recorded, **not advanced**). Deliverable
> (study id / replay verdict / 3 release ids / coverage / unresolved setups) = **NONE** — the pipeline stopped before the
> read, which Part 48 accepts ("insufficient evidence is acceptable for this pipeline check").**

> **2026-12-04 — Strategy Lab HTF pullback Part 47: hardened the Part-46 runner on the same REVIEW-ONLY / DARK PR
> (#752, `feat/tim-p46-native-pilot-runner`) — durable one-shot acquisition, verified admission reuse, and signer/
> deploy doc reconciliation; no merge, live read, operational signing, pin-store write, or gate change
> (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 47; ADR-0149 Part-47 addendum).**
> **Change (additive; pipeline + command + docs + tests):** (1) `acquire_stage_sign_admit` now atomically claims a
> durable per-root marker (`acquisition.oneshot.json`, `os.O_EXCL`) **before the first broker call**; a rerun that
> finds the marker claimed but staging incomplete — interrupted acquisition or a concurrent start that lost the race —
> **fails closed with a value-blind recovery report and never re-reads the broker** (complete staging still
> short-circuits to sign/admit; the marker is never silently removed → re-acquire is deliberate). (2) Admission reuse
> replaced the weak "hash matches the local admission manifest" check with `_verify_admission_binding`: the staged
> signed release re-verifies against the **pinned operational public key** (K-7 bind; key only from the trust store),
> the staged canonical parquet matches its signed digest, and the admitted parquet equals that **same signed,
> trust-verified digest** — a mismatched / self-consistent-only / un-pinned-key admission is **rejected**, never
> reused or overwritten (study stays idempotent on `(owner, idempotency_key)`). (3) Reconciled `--signer-cmd` + the
> runner doc + `set_range_gate_env.ps1` header to the **existing managed signer** `GuvFX_TimBatchSigner` (key stays in
> `C:\ProgramData\GuvFX\TIM\signing`, never passed; approved `wf_sign.ps1` stage→trigger→retrieve handoff) and to the
> Part-45 receipt (#50 code **already deployed**, gate **disabled**, watchdog **active** → enabling is a gate
> **re-enable, not a redeploy**). **Tests:** `backtests.tests_tim_is6_50_native_pilot_runner` **22 OK** (11 new: one-shot
> partial/interrupted/concurrent fail closed with no second read + fresh-run marker; admission binding uninterrupted/
> valid-resume/tampered/self-consistent-only/un-pinned-key + end-to-end tampered refusal; signer-handoff disposable-key
> rehearsal → trust-verifiable envelope). Regression: `backtests` **189 OK**, `tests/` market-data/native/adapter/pilot
> **270 OK**. `set_range_gate_env.ps1` change was comment-only + ASCII-only; the RULE 9 host AST-parse gate is unchanged
> and still required before first run (pwsh absent locally). **HELD (unchanged):** gate disabled; first live read waits
> on the operator deploy+enable (Part 45) and the four PM/Sponsor approvals; PR stays review-only. Scheduling/trading
> OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad gold PENDING.**

> **2026-12-04 — Strategy Lab HTF pullback Part 46: built + fixture-tested the operator-invoked runner that wires the
> whole Part-45 pilot (preflight → bounded D1/H4/M15 read → stage → managed signing → verified admission → save →
> reproduce) as ONE command; REVIEW-ONLY / DARK; no live read, no operational signing, no pin-store write, no gate
> change (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 46; ADR-0149 Part-46 addendum; new PR on `feat/tim-p46-native-pilot-runner`).**
> **Change (additive, all new files):** `research/market_data/tim_is6_50_native_pilot_pipeline.py` (Django-free
> `preflight` [7 fail-closed pre-broker gates] + `acquire_stage_sign_admit` [the single bounded read, then stage, the
> injected managed-signer seam, verified admission]); `backtests/tim_is6_50_native_pilot_runner.py` (Django-aware
> compose → `submit_study_from_dataset` pinned to `PILOT_XAUUSD_2026_11_SPEC` → `reproduce`); the one operator command
> `backtests/management/commands/run_tim_is6_50_native_pilot.py` (token read from an env var by NAME, out-of-band
> `--signer-cmd`, `--stage-only`/`--resume`); the scoped pin artifact
> `research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json` (digest `e04bb1d7…7926e7a`,
> **not installed**); the safe Part-45 tenant env edit `deploy/tim-50-range-gate/set_range_gate_env.ps1` (ASCII-only
> RULE 9; toggles only the 3 gate keys, preserves token/base-URL/identity/watchdog; starts no service, RULE 1); and
> `docs/TIM_HTF_PULLBACK_NATIVE_PILOT_RUNNER.md`. The one broker read happens **only when staging is absent**; resume
> signs+admits from staged files with **no second read, no duplicate publication, no second study**. One small
> hardening: an identity-bind failure (`InstrumentError`, not `ValueError`) is mapped to a clean value-blind
> `CommandError` in the command; **no reused module changed.** **Tests:** `backtests.tests_tim_is6_50_native_pilot_runner`
> **11 OK** (full path runs/signs/admits/saves + reproduces byte-identically; bad pin/dest/offset/identity/untrusted-key
> each stop before the transport is called; stage-only→resume no second read; idempotent no second read/study; resume
> w/o staging refuses; pin artifact loads + digest matches; report value-blind). **HELD (unchanged):** the gate stays
> disabled; the first live read waits on the operator deploy+enable (Part 45) and the four PM/Sponsor approvals; this
> PR stays review-only. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad
> gold PENDING.

> **2026-12-04 — Strategy Lab HTF pullback Part 44: closed the deployment gap — the pilot scope is now enforced at the
> bridge route **as well as** in the governed caller (defence in depth); live retrieval still HELD (same REVIEW-ONLY /
> DARK PR #750 on `feat/tim-native-range-read-path`; evaluator idle; trading/scheduling off; EURUSD + frozen holdout
> sealed) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 44; ADR-0149 Part-44 addendum; additive to Part 43).**
> **Change:** the deployed `GET /mt5/snapshots/rates_range` route is now a **disabled-by-default, #50-scoped gate**
> (`serve_pilot_rates_range` in `scripts/mt5_signal_bridge.py`): inert unless `MT5_RATES_RANGE_PILOT_ENABLED` is set;
> fail-closed `503` if enabled without the expected-identity env; when enabled it requires the expected #50 account+server
> identity, `XAUUSD.std`, a `D1`/`H4`/`M15` timeframe, and a window inside the approved per-TF bounds (hard cap
> `2026-11-26T00:00Z`) — an out-of-scope symbol/timeframe/window is refused `400` **before any MT5 contact**, and a wrong/
> absent account is refused `403`/`502` **before any rates call**. The reusable range **primitive stays generic/internal**;
> the count/M1/tick paths are **untouched**; the gate emits **no logs** and refusals are value-blind. The `+7200` offset
> lives only in `scripts/` (outside the forbidden-literal scan). **Tests:** +`TestPilotRatesRangeRoute` (19) +
> `TestPilotScopeConstants` (5) in the already-CI-wired `tests/test_mt5_bridge_rates_range.py` — disabled/misconfigured
> (incl. whitespace identity) refused with no MT5; out-of-scope refused before any MT5; wrong account **and non-live
> `trade_mode`** refused with the **rates fetcher never called**; allowed reaches the primitive once with the exact
> args; the real `config=None` env path driven through serve; window/offset/hard-cap pinned to independent literals;
> `assertNoLogs(DEBUG)`. Local: `test_mt5_bridge_rates_range` **42 OK**; transport + native + market-data
> (forbidden-literal scan) **252 OK**; bridge-reader **17 OK**; no regressions. **Adversarial review (4-dim,
> verified): 0 gate-bypass findings** (no out-of-scope request reaches `copy_rates_range`, no bars leak, primitive
> generic, count/M1/tick unchanged); 9 confirmed nits/minors folded in — stripped the expected-identity env (whitespace
> → `503` not `403`), **corrected the "never logged" wording** (gate emits no logs / no price ever logged; the shared
> `guarded_initialize` masked-login+server audit line is pre-existing/unchanged), and hardened the tests (pin
> `trade_mode==2`, pin the governance constants, drive the real env path), each proven load-bearing by a positive
> control. **HELD on (unchanged):** deploying **and enabling** the gate on the #50 host, plus the four PM/Sponsor
> approvals; #750 stays review-only. A #50-only deploy/confirm/rollback procedure and a consolidated approval request
> are in the operator checklist.

> **2026-12-04 — Strategy Lab HTF pullback Part 43: qualified ONE executable, date-bounded native read path; live
> retrieval still HELD (NEW REVIEW-ONLY / DARK PR off `main` @ `d7c2713e`; evaluator idle; trading/scheduling off; EURUSD +
> frozen holdout sealed) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 43; ADR-0149 Part-43 addendum; additive to Part 42).**
> **Finding:** the deployed `:8807` route is `copy_rates_from_pos` (count/position) only — it **cannot** express a date
> range, so the existing route cannot meet the requirement. **Built (fixture-tested, DARK):** a generic bridge
> `GET /mt5/snapshots/rates_range` (`fetch_ohlc_rates_range` → `mt5.copy_rates_range`, validation-first + bars-cap 5000, no
> pilot semantics), a `rates_range` transport method, and a governed `acquire_pilot_native_range(...)` reader that binds the
> **full pilot scope before any broker call** (named pilot → registry identity bind → proven-in-bounds requests), then
> per-page binds identity (server + `trade_mode == 2` + same login across pages), confirms symbol/timeframe/`mode`/bounds
> echo, proves **every bar's epoch within `[date_from, date_to]`** (upper bound especially), and converts to true UTC once
> via the merged Part-41 adapter. Value-blind (no price/raw login). Shared M1 / count-position / tick paths untouched.
> **Tests:** +new `tests/test_mt5_bridge_rates_range.py` (10), +`TestRatesRange` in the transport suite (6),
> +`AcquirePilotNativeRangeTests` in the native suite (~22). Both new files wired into CI; forbidden-literal scan still
> passes. Local: native **83 OK**, transport **26 OK**, `tim_is6_50_* 321 OK`, `market_data_* 184 OK`, no regressions.
> **HELD on:** (a) **deploying** the range endpoint to the #50 bridge host (deployment-approval change; evidence = the two
> bridge/transport suites), and (b) the four PM/Sponsor approvals (bounded-read GO < cap; signing GO + key pin; pin
> placement; merge of the Part-43 DARK PR). Part-41 axis "both-can't-be-correct" finding unchanged PM-owned Amber.
> **Post-implementation review:** a 4-dimension adversarially-verified review returned 5 confirmed (1 minor + 4 nits),
> all FIXED in commit `11e14873` (epoch-domain validation now MT5-free/fail-closed; bars-cap fails closed on `_TF_SECONDS`
> drift; message fix; +3 test-honesty tests); a reviewer "major" was refuted as the deliberate value-blind default.
> Affected suites after the fixes: **133 OK**.

> **2026-12-04 — Strategy Lab HTF pullback Part 42: request corrected to a bounded date range + axis established from
> dated evidence; #749 authorized to merge repo-only after CI green; live retrieval HELD (same REVIEW-ONLY / DARK PR on
> `feat/tim-native-bridge-utc-adapter`; evaluator idle; trading/scheduling off; EURUSD + frozen holdout sealed) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 42; ADR-0149 Part-42 addendum; additive to Part 41).**
> **(Task 1 — correct the read, DONE; live read HELD.** The Part 40/41 export used `fetch_ohlc_rates(count, start_pos=0)`,
> which reads the **latest** bars (≈ Dec 2026) and overshoots the hard cap — it can never reach the November window by date.
> Replaced it with a **source-side historical range** per TF via new `build_bounded_native_range_request(s)` (appended to
> `tim_is6_50_xauusd_native_candles.py`): `date_to` = hard cap − one TF duration; `date_from` = `max(acquisition floor,
> +2-regime-start)` — the floor `2026-11-01T00:00:00Z` sits in the prior +3 regime, so `date_from` clamps **up** to the
> regime start `2026-11-01T06:00:00Z` (derived from the calendar rules, never hard-coded) so the request is single-regime.
> Per-TF true-UTC request bounds: D1 `[2026-11-01T06:00:00Z, 2026-11-25T00:00:00Z]`, H4 `[…, 2026-11-25T20:00:00Z]`,
> M15 `[…, 2026-11-25T23:45:00Z]` — all strictly inside `[floor, cap)`; both endpoints run through `assert_read_window`, so
> by monotonicity every returnable bar is in-bounds. Wrong/zero/pre-transition/non-minute offset, unknown slot, or a
> +3→+2-crossing span all raise **before any network call**. The request also carries server-local echoes (true-UTC + offset)
> = the inverse of the response subtraction. **The deployed `:8807` route cannot express a date range** (it wraps
> `copy_rates_from_pos` only, no `copy_rates_range`), so the request-bounding adapter is fixture-tested and the **live native
> read remains HELD** pending a range-capable retrieval path. Corrected the checklist's "the code refuses" wording: bounds
> are enforced **downstream** (request builder + `assert_read_window`), **not** by the raw route.
> **Task 2 — axis established from dated evidence, DONE.** The two dated read-only probes (`broker_timezone_evidence_v1.md`
> summer +3; `..._v2_winter.md` winter +2, VERIFIED) each measured a real MT5 terminal's `copy_rates` epoch **ahead** of an
> independent NTP-UTC instant by exactly the server offset ⇒ MT5 `copy_rates` epochs are **server-local**; true UTC = subtract
> once (the direction `native_bridge_pages_to_utc_rows` and the tick adapter already take). RULE 11 scope: the probes are on
> **TradersWay-Demo**, so they prove the `copy_rates` *mechanism*, not the #50 axis — the authoritative #50-native anchor
> stays the operator's step-1 `utc_axis_anchor` evidence. Native daily boundary + H4/M15 alignment confirmed by the module's
> grid gates; shared **M1 + tick readers unchanged**. The Part-41 "both axes can't be correct" finding stands as **PM-owned
> Amber**; calling the governed candle readers / deals endpoint "wrong side" is extrapolation from the mechanism evidence, not
> a dated probe of those exact paths (RULE 7).
> **Task 3 — #749 merge: authorized repo-only after 5 green CI checks, branch preserved.** Everything live beyond the merge —
> operator range-capable retrieval, managed signature, scoped pin placement (`…7926e7a`), admission, the single named pilot
> run — remains HELD on operator / managed-signer / PM.
> Verification (venv py3.11): native staging `test_tim_is6_50_xauusd_native_candles` **60 OK** (+10); full `tim_*` **813 OK**
> (skip 1); hard-coded-offset guard `TestNoHardcodedOffset` **OK** (module clean of `UTC+2`/`+02:00`/`7200`).)**

> **2026-12-04 — Strategy Lab HTF pullback Part 41: #748 MERGED + bounded #50→staging handoff proven, smallest UTC
> adapter built & fixture-tested, retrieval HELD (new REVIEW-ONLY / DARK PR on `feat/tim-native-bridge-utc-adapter`,
> base merged main `fbb4f3a9`; evaluator idle; trading/scheduling off; EURUSD + frozen holdout sealed; gold calendar
> PENDING) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 41; ADR-0149 Part-41 addendum; additive to Part 40).**
> **(Task 1 — merge, DONE.** Reconciled PR #748 at `3fca185b` against `main` via authoritative `gh` reads; required all
> five checks to finish successfully on the exact reviewed head; merged with `--match-head-commit 3fca185b` (merge commit
> `fbb4f3a9`); branch `feat/tim-htf-native-candle-path` preserved. Re-verified on merged `main`: native staging
> `test_tim_is6_50_xauusd_native_candles` **42 OK**; signature-verify + admission (`test_tim_native_release_adapter`)
> **20 OK**; replay/reproduce **2 OK**.
> **Task 2 — handoff proof + adapter, DONE; retrieval HELD.** Proved the only timeframe-capable export at the authorised
> #50 terminal is the `:8807` bridge `fetch_ohlc_rates(symbol, timeframe, count, start_pos, bind_identity=True)` →
> `{time, open, high, low, close, tick_volume}` + identity echo; no governed D1/H4/M15 reader exists (M1-pinned by
> `InstrumentSpec.__post_init__`, by design). **Architectural finding (Amber, for PM — RULE 2):** the bridge `time` is the
> raw MT5 epoch on the **broker-server** clock; the approved tick adapter (`tim_is6_50_mt5_tick_adapter`, ADR-0140)
> subtracts an evidence-sourced offset to reach true UTC, while the governed candle readers reinterpret the same epoch *as*
> UTC with no offset — both cannot be correct. Recorded as a finding, **not** silently fixed. Because the native path axis
> must be true UTC, built the smallest reviewed adapter `native_bridge_pages_to_utc_rows(pages_by_tf, *, calendar,
> server_utc_offset_seconds)` (appended to `tim_is6_50_xauusd_native_candles.py`): mirrors the tick-adapter convention —
> offset is an explicit int with **no default** (evidence-sourced), subtracted **exactly once** (`utc = server − offset`),
> then reconciled against the pinned calendar at every converted instant (offset 0 / wrong offset / a span crossing the
> +3→+2 change all fail closed). Per Part 41 ("if there is no usable approved transfer method, prepare and fixture-test
> the smallest adapter and hold retrieval") the adapter is fixture-tested only; **no live read performed**.
> **Pinned per-TF read bounds (Task 3 prerequisite, pinned; read NOT performed):** from the frozen spec (2 warm-up dailies
> 2026-11-02/03, window `[2026-11-04,2026-11-24)`, ≤6-H4 variant-B exit tail <2026-11-26) under the pinned +2 regime —
> D1 broker days 2026-11-02…2026-11-24 (true-UTC opens `2026-11-01T22:00:00Z`…`2026-11-23T22:00:00Z`, closes ≤
> `2026-11-24T22:00:00Z`); H4 & M15 earliest open `2026-11-03T22:00:00Z`, latest close **<** `2026-11-26T00:00:00Z`; all
> strictly inside `[2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z)`. (See `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`.)
> **Tasks 3 & 4 — HELD (structurally not mine).** The bounded native read is the named #50 **operator's** step (real-broker
> OHLC = credential/production access, operator-gated); operational signing uses the **managed signer** in place (I never
> hold the operational key); the operational pin-store write is **PM-owned**/out-of-band. The three admitted releases cannot
> exist without the live read + managed signature, so the pilot RUN holds. **Verification:** native staging suite **50 OK**
> (was 42, +8 bridge-adapter fixtures); module clean of forbidden offset literals; governance scan
> `test_market_data_foundation` **141 OK**; backend end-to-end **2 OK**; full `tim_*` discovery **803 OK** (skip 1).
> **Posture held:** review-only; adapter PR NOT authorised to merge; no retrieval / operational-signing / pin-write / NAS /
> deploy / dealing-desk outreach; evaluator idle; EURUSD `[2026-11-30,2026-12-19)` + frozen study holdout sealed; gold
> `is6_xauusd_std_v1` PENDING.)**
>
> ---
>
> **2026-12-03 — Strategy Lab HTF pullback Part 40: operator path proven end-to-end + CI greened (same REVIEW-ONLY PR #748
> on `feat/tim-htf-native-candle-path`; DARK; NOT merged; evaluator idle; trading/scheduling off; EURUSD sealed; gold calendar
> PENDING) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 40; ADR-0149 addendum; additive to Part 39).**
> **(1) CI fixed on the native path.** The `market-data-foundation` job failed on `0d899741` because the governance text-scan
> (`test_market_data_foundation.TestNoHardcodedOffset`, which forbids the literals `UTC+2`/`+02:00`/`7200` in
> `research/market_data/*.py` so an offset is only ever read from the pinned calendar) tripped on two *prose* mentions in the
> module docstring — the code never hard-codes the offset. Rephrased the prose (no logic change). Also wired the two new
> ADR-0149 suites into required CI (`market-data-foundation` uses an explicit per-file `-p` allow-list that omitted them):
> `test_tim_is6_50_xauusd_native_candles.py` + `test_tim_native_release_adapter.py` now run there; the backend end-to-end pilot
> is already exercised by the `backend` job. **(2) Operator path named + proven.** Approved native D1/H4/M15 read method = the
> authorised #50 operator's bounded read at the #50 terminal read surface (the app terminal-access page embedding the #50
> RemoteApp, not Guacamole); the `:8807` bridge is already timeframe-capable but no *governed* caller drives it above M1 and
> this packet deliberately adds none (read-surface selection is PM-owned). Exact entry point into the staging code =
> `acquire_and_stage_pilot_native(native_by_tf, dest_root, …)`, one gated call wrapping prepare+stage; the end-to-end test now
> drives through it. **(3) Acceptance recording + binding.** `build_native_acceptance_record(…)` assembles the three
> operator-evidence facts (source UTC ref, broker daily-candle boundary + minute, H4/M15 native-grid ref) and round-trips the
> admission gate; staging binds the value-blind record + its digest (`operator_acceptance` + `operator_acceptance_digest`) into
> every manifest/request so the assertions travel through the managed signature into admission (no-acceptance staging stays
> byte-identical — regression-guarded). Delivered: `docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md` (single operator
> checklist + the four remaining PM/Sponsor approvals). **Verification:** research `test_tim_is6_50_xauusd_native_candles.py`
> **42 OK** (was 31, +11); full `tim_*` discovery **795 OK** (skip 1); governance scan `test_market_data_foundation.py` **141
> OK**; backend end-to-end **2 OK**. All additive to `tim_is6_50_xauusd_native_candles.py` + its fixtures; no shared file
> modified. Posture held: review-only; no merge/retrieval/operational-signing/pin-write/NAS/deploy; evaluator idle; EURUSD
> `[2026-11-30,2026-12-19)` + frozen holdout sealed; gold `is6_xauusd_std_v1` PENDING.**
>
> ---
>
> **2026-12-03 — Strategy Lab HTF pullback Part 39: scoped read-only native D1/H4/M15 candle path for the November XAUUSD pilot
> (REVIEW-ONLY PR on `feat/tim-htf-native-candle-path`, base merged main `1d724007`; DARK; NOT merged; evaluator idle;
> trading/scheduling off; EURUSD forward window sealed; broad gold calendar PENDING) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK,
> Part 39; ADR-0149; additive — supersedes nothing).**
> Repository implementation + fixture testing ONLY of a narrowly-scoped, read-only native higher-timeframe candle path for
> the named November pilot. **All new files; NO shared file modified** (the M1-only instrument registry, the M1 bridge
> reader, the fixture-writer validators/writer, the signed-release builder/CLI and the study core are UNTOUCHED — `git diff
> HEAD` on tracked shared code is empty; the path reuses the shared helpers' IDENTITY fields + candle-shape coercion only).
> **The correctness fact it resolves (code-grounded, RULE 11):** the offline writer's alignment validator checks `om % tf_min
> == 0` on the TRUE-UTC open (D1 at UTC-midnight, H4 at UTC-4h), which holds only for an offset-0 server. IS6 #50 runs at
> UTC+2 across the pilot window, so a real native DAILY bar opens at server-midnight = `22:00Z` (`1320 % 1440 ≠ 0`) and native
> H4 at `22/02/06/10/14/18Z` (`% 240 ≠ 0`) — both would be REFUSED, and re-stamping them onto the UTC grid would move the
> broker-day boundary. The native path validates NATIVE (server-grid) alignment via the pinned calendar offset:
> `(open_min+offset) % tf_min == 0` for H4/M15, and for D1 the server-local open-minute-of-day must equal an
> OPERATOR-EVIDENCED server-day boundary (never assumed server-midnight). M15 is unaffected (a whole-hour offset keeps
> quarter-hours on-grid). The governed reader + evaluator impose no grid (`is_in_session: local = UTC + offset`), so these
> off-UTC-grid opens flow through correctly. **(1) ADR-0149 + acquisition module** (`research/market_data/
> tim_is6_50_xauusd_native_candles.py`): reachable ONLY for pilot `xauusd-pilot-2026-11-04-24`, XAUUSD/XAUUSD.std, source
> `mt5_is6_live_50`, the pilot calendar (id AND pinned digest `e04bb1d7…`) and bounded dates; identity bound by the registry's
> own `verify_identity_probe` (source/account/server/symbol + connected + `trade_mode==2` REAL); fail-closed on unsupported
> timeframe, out-of-range, OHLC-inconsistent bar, and any read at/after the hard cap `2026-11-26T00:00:00Z` (open `<` cap AND
> close `≤` cap) or before the floor `2026-11-01`; the M1-only `InstrumentSpec` invariant is preserved (native timeframe is a
> concept of this module only). **(2) Single UTC mapping + operator-evidence acceptance checks:** source open → event_start_utc
> is the IDENTITY map defined in ONE place; the "source axis is true UTC" claim is the `utc_axis_anchor` acceptance check, not
> a code assumption; `d1_server_day_boundary` + `native_grid_alignment` are the other two explicit checks, all asserted
> fail-closed before admission. **(3) The MISSING signed→admitted bridge, built** (`research/market_data/
> tim_native_release_adapter.py`): consumes a SIGNED v0.4 release (`manifest.json` raw bytes + `manifest.sig.json` + canonical
> parquet), VERIFIES via the REAL `verify_operational_release_signature_v3` against the pinned trust store (fail-closed on
> malformed envelope / manifest-digest tamper / K-7 mismatch / unknown-revoked-expired key / synthetic signature / invalid
> signature / path-escape / malformed `files[]`), re-hashes the parquet against the signed digest, enforces output scope
> (XAUUSD + D1/H4/M15, repo-external dest), then writes the admitted `guvfx.nas_admission.v1` release the governed reader
> consumes — reusing the ONE admitted-format definition. The native module also STAGES the UNSIGNED v0.4 signing inputs the
> managed signer consumes (it never signs). **End-to-end fixture:** native pilot candles → staged signing inputs → signed with
> a DISPOSABLE test Ed25519 key (out-of-band managed signer stands in) → adapter verify+admit ×3 → the governed runner
> persists a study under the pilot calendar and `reproduce()` yields the IDENTICAL `result_digest` (one saved, reproducible
> pilot result), value-blind. **Tests:** research venv — the two new modules **31 + 20 OK** (`tests/
> test_tim_is6_50_xauusd_native_candles.py` + `tests/test_tim_native_release_adapter.py`); backend — the end-to-end native
> pilot **2 OK** (`backend/backtests/tests_htf_pullback_native_pilot.py`). **5-dimension ultracode adversarial review:** 3
> dimensions clean, 4 LOW findings all FIXED — OHLC-consistency now enforced on the native path (`assert_ohlc_consistent`);
> the adapter presents a single value-blind error type on an unsafe dest (wraps `DataRootError`); path-escape guards
> (traversal `relative_path`, unsafe `name`) now tested; adapter fail-closed branches (missing/non-JSON/array manifest,
> missing parquet, malformed `files[]`) now tested. **Scoped pin artifact (recovered + proven):** the approved pilot pin
> (digest `e04bb1d7…`) is regenerated from its canonical Part-36 source and proven against the repo's fail-closed loader
> (positive + negative control); the reviewed candidate is ALSO added as a repository review-candidate calendar file so the
> run path (approved pin store) and the `reproduce` path (registry candidate) bind identical bytes. **STILL fail-closed for
> real gold:** the broad `is6_xauusd_std_v1` gold calendar stays PENDING; nothing retrieved, signed operationally, published,
> pin-written or deployed. **ONE bounded next action (PM/Sponsor):** the authorised #50 operator asserts the three acceptance
> checks + performs the bounded native read (strictly `< 2026-11-26`), the managed signer signs the three releases with the
> operational key, and the public key + approved pilot pin are placed in the out-of-band stores; then the pilot runs.
> Programme Control appended with a Part-39 evidence block (lifecycle Status untouched — PM-owned).**

> **2026-12-03 — Strategy Lab HTF pullback Part 29: version-aware replay + confirmation-time cutoff + native-candle data path
> (REVIEW-ONLY PR #746 on `feat/tim-htf-in-window-gate-and-fixture-writer`; DARK; NOT merged; evaluator idle; trading/
> scheduling off; EURUSD forward window sealed) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 29; ADR-0148, amends ADR-0147).**
> Three additive refinements to the as-yet-unmerged #746 work, closing the correctness gaps a first real gold run would hit.
> **(1) Version-aware replay:** `reproduce()` now replays at the record's STORED `evaluator_revision` (threaded through
> `evaluate_study`/`submit_study`), stamped into BOTH `spec_digest` and `result_digest`. A v1 study reproduces its ORIGINAL
> digest after the build moved to v2; v2 reproduces independently; a revision that cannot be replayed (unknown OR blank)
> fails closed with `UnsupportedEvaluatorRevision` — an explicit `{reproduced:false, reason:"unsupported_evaluator_revision",
> stored/supported revisions}` outcome, never a silent recompute, never a fabricated digest. **(2) Confirmation-time cutoff:**
> the in-window gate's eligibility instant moved from the setup bar's OPEN to its CLOSE (confirmation) — a bar that opens
> in-window but closes at/after `date_to` is excluded (knowable-at-close). Warm-up still informs trend/pullback; the
> post-cutoff exit tail resolves exits; neither creates an opportunity. Under the gold calendar this changes NO in-session
> opportunity (the only midnight-closing 4H bar is the 20:00Z→00:00Z daily-break bar, out of session; verified from calendar
> bytes with +/- controls, RULE 11). **(3) Native-candle data path:** `prepare_native_candles` (PRIMARY — derives close_time
> from TF duration, re-runs the admission validators) + `aggregate_m1_to_timeframe` (FALLBACK — H4/M15 UTC-grid only, now
> per-bar OHLC-validated; D1 REFUSED — server-day boundary pending broker evidence) feed the EXISTING release workflow.
> **Tests:** `backtests` app **139 OK** (+10); pure writer **29 OK** (+11); each new discriminating test proven load-bearing by
> a positive control (fails when its production change is reverted, RULE 11). **6-lens ultracode adversarial review**
> (replay/cutoff/native/tests/governance/conformance → adversarial verify): cutoff + governance lenses clean; 1 confirmed LOW
> (replay tests discriminated only on the hashed revision STRING, not gate-OFF behaviour) FIXED (a v1-un-gated test where v1
> admits a setup v2 excludes) + 2 refuted-but-packet-aligned hardenings applied (blank/unknown revision fails closed; M1
> fallback per-bar OHLC symmetry). **`make check` = SAME 4 pre-existing backend failures PROVEN via `git stash` control**
> (untracked dup ADR `" N.md"` files → ADR-governance; macOS host CIM → 2 `hosted_workspace` observer controls; untracked
> `oneshot_attest_task_template 2.xml` → emitter AppleDouble hygiene) — all 4 fail IDENTICALLY without the Part-29 diff;
> frontend stages not reached (backend-test stops make); zero frontend changes in the diff; pure writer (not in `make check`)
> 29 OK separately. **STILL fail-closed for real gold:** the corrected `is6_xauusd_std_v1` pin (EU-DST→US-DST + broker-hours
> sessions/break + 26–27 Nov Thanksgiving) stays PENDING on the read-only operator handoff
> `docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md`; the real session-aware M1→D1 aggregator + broker retrieval + admission/
> signing/NAS publication remain OUT of scope. No merge, broker read, signing, admission, calendar approval, or NAS
> publication this packet. Programme Control appended with a Part-29 evidence block (lifecycle Status untouched — PM-owned).**

> **2026-12-03 — Strategy Lab HTF pullback Part 28: in-window evaluator gate + deterministic offline fixture writer
> (REVIEW-ONLY PR on `feat/tim-htf-in-window-gate-and-fixture-writer`; DARK; NOT merged; evaluator idle; trading/
> scheduling off; EURUSD forward window sealed) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 28; ADR-0147).**
> Closes the two correctness gaps the Part-27 handoff flagged. **(1) In-window gate:** `detect_opportunities` now admits
> a setup IFF its 4H setup bar OPENS in `[date_from 00:00Z, date_to 00:00Z)` (lower incl / upper excl); warm-up candles
> outside the interval still inform trend/pullback via `_visible` but create no opportunity; window-end truncated-tail
> setups stay `UNRESOLVED` and surface in `data_limitations`. `EVALUATOR_REVISION` bumped `v1→v2` (hashed into
> `result_digest`); shipped in-window fixtures are a gate NO-OP (counts/metrics unchanged, only the revision stamp →
> digests move; no test asserts a hard-coded digest). **(2) Offline writer** (`research/market_data/tim_htf_fixture_writer.py`,
> pure, no-DB): stages per-TF `guvfx.nas_admission.v1` admitted releases under an isolated `synthetic_data_root` only,
> runs the six admission validations fail-closed (symbol, timeframe label+duration, session alignment, calendar digest,
> coverage, file hashes), and emits UNSIGNED signing inputs (per-release `manifest_digest` + a CANDIDATE pin) — NO
> signature/receipt/publication. The governed reader reproduces the inline study BYTE-IDENTICALLY from writer-staged
> releases (`input_digest`+`result_digest`), proven in a Django round-trip. **Tests:** backtests HTF modules **86 OK**
> (+6 gate, +2 round-trip; full `backtests` app 129 OK); pure writer **18 OK**. The finished diff was adversarially
> reviewed (5 dimensions → adversarial verify); the one confirmed finding (an overstated fail-closed/atomicity docstring)
> is fixed — the writer now validates every slot BEFORE any write (+ a regression test). **STILL fail-closed for real
> gold:** the broader `is6_xauusd_std_v1`
> pin stays PENDING on the read-only operator calendar-evidence handoff (XAUUSD.std hours/break; 26–27 Nov exceptions;
> warm-up-date 10-29/10-30 server offset resolving EU-DST vs US-DST) — `docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md`.
> The real session-aware M1→D1/H4/M15 *aggregation* writer + broker retrieval + admission/signing/NAS remain OUT of scope.
> No merge, no deployment this packet.**

> **2026-12-03 — Strategy Lab HTF pullback Part 27: gold study stack LANDED on main (repository-only merges,
> Sponsor-approved in chat; DARK; evaluator idle; trading/scheduling off; EURUSD forward window sealed)
> (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 27; ADR-0144/0145/0146).**
> **Merges — five-checks gate honoured on each EXACT head vs its INTENDED base:** #744→#743-branch merge `dd54f500`
> (head `5cffaf0e` 5/5 vs feature base, run 47060388369); #743→main merge `505c20dd` (combined head `dd54f500` 5/5 vs
> main, run 47083799954); #745 retargeted to main, main merged into its branch, 4 handoff docs union-resolved, re-gated
> 5/5 vs main, then merged (merge SHA recorded in Programme Control). All 3 branches preserved
> (`deleteBranchOnMerge=false`); main unprotected so the gate was enforced manually; CI runs on every `pull_request`
> (checkout merges head into base) so each run tests the head against its intended base. **Re-verify on resulting main
> (run on the byte-identical integrated tree):** migration `0013` present/applied; only the pre-existing
> ResearchObservation drift pends (`0014`) — left BACKLOGGED per packet; **121 backtests tests OK** (12.4s); authenticated
> bearer walkthrough GREEN — submit 201 `insufficient_evidence`, reproduce `matches=true` digest `e61da266…`, idempotent
> replay same id, unauth 401. **Calendar reconciliation (read-only; approved evidence only):** candidate gold
> `is6_xauusd_std_v1` encodes EU-DST (Europe/Athens, fall-back 2026-10-25T01:00Z) but the verified IS6 #50 clock is
> US-DST (fall-back 2026-11-01T06:00Z, per approved `is6_eurusd_std_v1` + scoped pilot); the candidate's README says it
> SHOULD match EURUSD → the file CONTRADICTS its own intent. Disagreement band [2026-10-25T01:00Z, 2026-11-01T06:00Z):
> pilot in-window (Mon 11-02→) is +2 under BOTH (clean); warm-up D1 (Thu 10-29, Fri 10-30) fall INSIDE the band. Session
> hours/break NOT evidenced (README: "representative"); only approved XAUUSD pin is scoped
> `is6_xauusd_std_scoped_20261124_v1` (single 2026-11-24 14:00-18:00 window); US Thanksgiving Thu 2026-11-26 + Black
> Friday 11-27 are IN-window and ABSENT from the candidate. Read-only `:8807` bridge exposes no session route → evidence
> INSUFFICIENT (exact missing items + smallest operator checks in HANDOFF/KNOWN_ISSUES). **Pilot bounds (frozen study):**
> window [2026-11-02 incl, 2026-11-28 excl); warm-up = 2 D1 (`trend_lookback_days+1`) + 1 pre-window H4
> (`pullback_len-1`), M15 forward-only, and warm-up DOES inform the setup (`_visible`); exit tail ≤6 H4 (`max_hold_bars`),
> full horizon required else UNRESOLVED, and the tail cannot cross the sealed window (11-30+) → late-Fri entries are
> UNRESOLVED by construction. **"Only in-window opportunities are evaluated" is NOT code-enforced** (no `date_from/date_to`
> slice in the study OR the #745 adapter) — it is a property of the admitted-release boundary. **NAS admission:** NO
> in-repo WRITER (only the consumer + test helpers); the consume path is fully fixture-proven; the real writer
> (session-aware M1→D1/H4/M15 aggregation + windowed emission + signing) is a NEW governed subsystem in the EXCLUDED
> broker-retrieval/NAS-publication scope → NOT built this packet; contract + gaps documented, recommended as the bounded
> next action.**

> **2026-12-03 — Strategy Lab HTF pullback Part 26: land-gate re-checked (STILL PM-gated → nothing landed),
> stack land-readiness verified TURNKEY, XAUUSD calendar evidence + exact run bounds + admission plan
> (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 26; ADR-0144/0145/0146; read-only + local verification; DARK; PM owns
> lifecycle; auto-merge OFF).**
> **Merge-authority gate STILL NOT RECORDED** for #743/#744/#745+ADR-0146 (re-fetched Programme Control; page ended at
> Part 25; Part 24's two PM decisions still pending; packet conditional). So nothing merged/retargeted/pushed; all 3
> branches preserved; origin #745 head `ab57cac6`; local docs commit `fb616723` held/unpushed (certified head pinned).
> **Step 1 — land-readiness TURNKEY (local dry-run integration onto main `928e8d9e`, never pushed):** combined diff
> ADDITIVE-ONLY (0 deletions); single new backtests migration `0013` (#744/#745 add none, no collision); only cross-branch
> conflict = the 4 handoff docs (prepend; trivially reconciled); makemigrations drift (ResearchObservation + index renames)
> proven PRE-EXISTING (identical on plain main) → stack adds zero drift (RO stays backlog); **121 backtests tests OK**
> (study 44 + views 17 + dataset 17 + pre-existing); **authenticated fixture walkthrough on the integrated tree** (live
> :8000, JWT): submit 201 `insufficient_evidence`, reproduce `matches=true` (digest `e61da266…`), idempotency same-id,
> unauth 401. #745 CI still 5/5 green @ `ab57cac6` (run 47073295411). **Step 2 — calendar:** CANDIDATE to approve =
> `is6_xauusd_std_v1` digest `65939514…` (CANDIDATE), Europe/Athens Mon-Fri `[00:00-22:00)+[23:00-24:00)` break
> 22:00-23:00, week Mon 00:00→Fri 24:00; only approved XAUUSD pin is scoped `is6_xauusd_std_scoped_20261124_v1`
> (`9731aa27…`, single 2026-11-24 window) which ≠ frozen `spec.calendar_id`. MISSING for pin: (1) broker trading-hours
> evidence, (2) metal holidays/exceptions, (3) **NEW: offset reconciliation** — gold file EU-DST (Athens; autumn 2026-10-25)
> CONTRADICTS verified IS6 #50 server clock (US-DST +2/+3; autumn 2026-11-01) encoded in the approved EURUSD pin + scoped
> pilot (slice offset unaffected, both +2 after 2026-11-01; blocks the broader pin), (4) PM approval. Direct MT5 session
> verification NOT available (`:8807` has no SYMBOL_SESSION route; live bridge unwired → Sponsor-gated RED; no live query).
> **Step 3 — exact bounds for `[2026-11-02,2026-11-28)`:** code-derived FIRM = warm-up 2×D1 + 2×H4 + 0×M15 (binding 2 D1),
> tail 6×H4 else UNRESOLVED; UTC timestamps ALIGNMENT-DEPENDENT ESTIMATES (pin at acquisition) ≈ warm-up start
> 2026-10-28T22:00Z (server-day) / 2026-10-29T00:00Z (UTC-day), tail end ≈ 2026-11-27T20:00Z, hard cap `date_to`
> 2026-11-28T00:00Z (weekend+sealed truncate→UNRESOLVED); `date_from/date_to` are PROVISIONING bounds, not code setup gates.
> **Admission plan** (`guvfx.nas_admission.v1`, 3 TF dirs under `<GUVFX_DATA_ROOT>/admitted/`) laid out; GAPS: no in-repo
> admission WRITER, no M1→HTF aggregator, no derived-vs-native spot-check. **Run NOT performed** (fail-closed: no approved
> pin + no admitted XAUUSD releases). **Decisions still needed:** (1) record merge authority, (2) approve `is6_xauusd_std_v1`
> (hours+offset-reconcile+holidays+PM), (3) admit 3 native XAUUSD D1/H4/M15 releases. Scheduling+trading off; evaluator idle;
> EURUSD window sealed.

> **2026-12-03 — Strategy Lab HTF pullback Part 25: #745 backend-CI fix (pyarrow→DuckDB) + smallest-useful XAUUSD
> dataset qualification (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 25; ADR-0146; on `feat/tim-htf-dataset-run`;
> additive; DARK; PM owns lifecycle; auto-merge OFF).**
> **Step 1 — #745 backend CI FIXED.** Root cause: Part 24 wrote/read admitted Parquet with **pyarrow**, declared in
> no requirements file; the backend CI job installs only `backend/requirements.txt` and runs `manage.py test`, so the
> top-level `import pyarrow` in `tests_htf_pullback_dataset` broke test collection (on `936fed29`). The repo's Parquet
> tool is **DuckDB** (`read_parquet` / `COPY … (FORMAT PARQUET)` in `tim_session_consumer`/`tim_forward_evaluator` and
> every `tests/` Parquet test; `duckdb==1.5.4` pinned in `requirements-research.txt`). Fix: rewrote the adapter reader +
> the test writer to DuckDB (TOCTOU-safe: hash the bytes → write to a private temp → `read_parquet` it, mirroring
> `tim_forward_evaluator._load_bars_from_bytes`), matched the canonical admitted schema (TIMESTAMP naive-UTC,
> DECIMAL(38,18) OHLC, tick_volume BIGINT, quality_flags UINTEGER), removed pyarrow entirely, and added `duckdb==1.5.4`
> to `backend/requirements.txt` so these Django DB tests run in the backend job (the only CI job with a DB). All
> approved-release / canonical-parquet-SHA256 / symbol·timeframe·read_only / calendar-pin / sealed-window checks
> preserved. Verified: with pyarrow import-blocked both modules load on DuckDB; **104/104 backtests tests green**;
> dataset run stays byte-identical to the inline submit. A 5-agent workflow adversarially confirmed the fix (no
> residual pyarrow, TOCTOU preserved, value-blind, 1.5.4-compatible, runs in backend CI); a value-blind nit (wrap the
> COUNT query) was applied. Commits `eef79a14`→`facb0e14`→`ab57cac6` (docs). **CI CONFIRMED GREEN** on #745 head
> `ab57cac6` (run 47073295411, completed 2026-12-03): backend PASS (10m07s — ran the new `tests_htf_pullback_dataset`
> module with `duckdb==1.5.4` installed), frontend PASS, governance PASS, market-data-foundation PASS,
> research-foundation PASS → **5/5**. **Step 2 — merge gate
> UNCHANGED:** fresh Programme Control shows no recorded repository merge authority for #743/#744/#745 and the Part 25
> packet is conditional, so no merge and no retarget of #745 to main; all three branches preserved and merge-ready.
> **Step 3 — smallest-useful XAUUSD dataset QUALIFIED (still unavailable):** no approved/admitted XAUUSD candle dataset
> at any timeframe exists (only EURUSD M1 `rel_is6_50_eurusd_m1_v0_4`; the 240-min pilot yields no offline candles; the
> gold calendar `is6_xauusd_std_v1` is CANDIDATE-only, not approved). Smallest useful dataset to run the FROZEN spec:
> XAUUSD D1+H4+M15 over the body **[2026-11-02, 2026-11-28) UTC** plus warm-up (≥2 completed D1 and ≥2 completed H4
> before 2026-11-02, ≈ back to 2026-10-28) and a tail (≥6 completed H4 + ≤16 M15 per open trade after the last setup),
> under an **approved** `is6_xauusd_std_v1` pin, costs simulated. That window (~19 gold session-days) clears
> `min_sessions=10` but likely stays **below** `min_opportunities=30` → an honest pipeline/plumbing run, not a powered
> verdict. A credible/powered verdict needs **~150–300 independent 4H setups** (≈7 months optimistic to ~2–4 years
> selective) — beyond the frozen window, i.e. a new (holdout-burning) spec = a separate governance decision. Approving
> `is6_xauusd_std_v1` needs IS6 XAUUSD.std broker trading-hours evidence (exact daily break + week open/close) **plus**
> PM approval (awaiting the IS6FX session-continuity reply). No session-aware M1→D1/H4/M15 aggregator and no
> derived-vs-native spot-check exist in the repo (two gaps) → deriving from the (single-day) gold M1 is not viable here;
> native acquisition + calendar approval are Sponsor/PM-gated and outside this packet. Scheduling + trading off,
> prospective evaluator idle, EURUSD forward window sealed.

> **2026-12-03 — Strategy Lab HTF pullback: approved-dataset-reference run path + merge-gate / data-gap findings
> (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 24; ADR-0146; on `feat/tim-htf-dataset-run` off #743 `e1140fc3`;
> repository + fixtures; additive; DARK; PM owns lifecycle; auto-merge OFF).**
> **Merge gate (step 1):** #743 (`e1140fc3`→main) and #744 (`5cffaf0e`→`feat/tim-htf-pullback-study`) are both
> OPEN, MERGEABLE/CLEAN, **all 5 checks green** (backend·frontend·governance·market-data-foundation·research-foundation).
> They are **merge-ready but NOT merged** — merging shared branches/main is the PM-owned, irreversible action and
> **no merge authority is recorded**; both branches preserved. Migration 0013 upgrade + 104 backtests-app tests +
> the authenticated fixture walkthrough were verified on the reviewed heads in Part 23 (study #3 both-take edge 0R +
> reproduce-digest match; study #4 B-invalidated edge +1.03R). **Data gap (step 2):** no approved XAUUSD **D1/H4/M15**
> candle release and no approved `is6_xauusd_std_v1` gold-calendar pin exist in the research root (`GUVFX_DATA_ROOT`
> is set to a real root, but holds no such artefacts); the only approved XAUUSD calendar is the scoped one-day
> `is6_xauusd_std_scoped_20261124_v1`, which does not match the frozen spec — so the real run (step 3a) is blocked and
> no eligible/≥30-session dataset exists. **Step 3b built (fallback):** a fail-closed governed runner that takes an
> **approved dataset reference** (three admitted `guvfx.nas_admission.v1` D1/H4/M15 releases + an approved calendar
> pin) and runs the frozen study via the UNCHANGED owner-scoped `submit_study` — new `htf_pullback_dataset_api.py`
> adapter + `run_htf_pullback_from_dataset` command + 17 fixture tests (synthetic admitted dataset in a temp
> repo-external root; dataset run byte-identical to inline submit; every trust boundary fails closed) + ADR-0146. No
> new migration, no API view, no UI, no scheduler, no broker authority. **104 backtests-app tests green** (17 new
> included). Evaluator, queue, UI and `submit_study` untouched. Scheduling + trading off, prospective evaluator idle,
> EURUSD forward window sealed.
> **2026-12-03 — Strategy Lab HTF pullback study: UI + dedicated DRF endpoints (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK
> UI follow-up; ADR-0145; on `feat/tim-htf-study-lab-ui`, stacked on PR #743; repository + synthetic fixtures only;
> additive; DARK; PM owns lifecycle).** Follow-up to ADR-0144: adds the HTTP + frontend surface the core study
> deliberately deferred, **without touching the generic evaluator, bar flow, or `StrategyLabJob` queue** (the
> realised-fill DRF-views precedent, ADR-0139). The integration decision was explicit: routing the study through the
> generic queue (Option B) is **rejected** — the worker dispatch is hard-wired (`strategy_lab_services.py`
> `payload = evaluate(view)`, no evaluator discriminator) and the per-minute-return result shape cannot carry the
> paired A/B per-opportunity evidence; wiring it in would be an **Amber** change to the exact boundary ADR-0144
> protects. Chosen (Option A): **dedicated parallel endpoints** over the unchanged ADR-0144 service API
> (`submit_study` runs **synchronously** and persists, so status is `completed` on submit — no job lifecycle to
> reuse). New `htf_pullback_study_views.py` (owner-scoped, `IsAuthenticated`; submit `201` → full study dict,
> reopen, reproduce, whitelisted-synthetic fixtures; fail-closed error map incl. `sealed_window` → 400 and a
> defensive bad-date-range → 400 not 500), 4 additive URL routes, a second synthetic fixture promoted into
> `htf_pullback_fixtures.py` (B invalidated out of a loser A takes), and a sibling React panel `HtfPullbackStudy.tsx`
> on the existing `/analytics/strategy-lab` page (A-vs-B table, dispositions, nested after-cost sensitivity,
> coverage, result id + digests, `simulated fills/spread` label, EN/JA). **No new migration** (ADR-0144's model/0013
> reused unchanged). **17 new DRF tests + 61 HTF tests (17 view + 44 core) + full `backtests` app suite 104 tests
> green** on PostgreSQL. **Authenticated browser walkthrough** (localhost dev, synthetic fixtures, test user)
> demonstrated submit → run → reopen → reproduce: study **#1** (both variants take; edge `0.0000R`; A/B `+1.4667R`)
> and study **#2** (A takes and loses `−1.0300R`; B invalidated → edge **`+1.0300R`**; disposition B `invalidated=1`);
> reproduce showed stored == recomputed `result_digest` (`05eb9c29e59db60a…`); reopen fetched persisted study #1 by
> id. **Persisted result ids: study #1 and study #2.** Scheduling + trading off, evaluator idle, EURUSD forward window
> sealed; no live/approved dataset reachable from the UI (fixtures whitelisted). Gold-history data dependency
> unchanged — `docs/TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md` quantifies the untouched out-of-sample coverage
> still needed for a credible verdict.

> **2026-12-03 — Strategy Lab XAUUSD HTF pullback / 15-minute-confirmation study (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK;
> ADR-0144; on `feat/tim-htf-pullback-study`; repository + fixtures only; additive; DARK; PM owns lifecycle).**
> Additive Strategy Lab study — the generic evaluator, bar flow, and durable queue are untouched (realised-fill
> precedent) — answering, on fixtures only: does waiting for a 15-minute confirmation improve ENTRY on the same
> 4-hour XAUUSD pullback opportunities? Setup / trigger (A = next 4H open vs B = 15M-confirmed) / invalidation /
> exit / risk were **frozen before any comparison** (research rule). Point-in-time replay (a candle is visible only
> if complete AND closed at the decision time; incomplete/future candles never read); gold session calendar
> `is6_xauusd_std_v1` gates entry and setup formation; both variants managed on 4H to ISOLATE the entry effect;
> PnL in **R-multiples** (no money/lot invented); simulated spreads/fills labelled; sealed EURUSD forward window
> refused by construction; deterministic submit→replay→reopen→reproduce (stable `result_digest`). On the shipped
> fixture the verdict is honestly **`insufficient_evidence`** (1 opportunity vs the 30/20/10 gates; both variants
> +1.467R, cost-sensitivity monotone); a coverage report estimates the untouched out-of-sample data needed.
> New `htf_pullback_study.py` (pure core) + `_fixtures` + `_api` (owner-scoped submit/reopen/reproduce) + immutable
> `HtfPullbackStudy` model + migration `0013` (additive-only; a **pre-existing** `ResearchObservation` migration
> drift was deliberately excluded and flagged as a separate task). **44 study tests + 87 backtests-app tests green.**
> A 5-dimension adversarial review (look-ahead · calendar · determinism · trade-math · verdict/governance, each
> finding independently verified) was run: 4 confirmed findings fixed (calendar/reproduce consistency pinned to
> `spec.calendar_id`; setup bars on fully-closed days excluded; sample-stderr; type-error→validation-error), 2
> adversarially dismissed. Approved 240-minute XAUUSD release used only as a pipeline check if present (absent from
> the repo). Scheduling + trading off, evaluator idle, EURUSD forward window sealed.

> **2026-12-02 — TIM receipt-issuance entry point wired to FULL pre-signing validation (GFX-TIM-GO2E-RECEIPT-ISSUE,
> part 9; on `feat/tim-receipt-issuance-entrypoint`, PR #739; repository + CI; migration-free; Amber; DARK/fail-closed;
> STOP before merge, production validator-credential provisioning, deployment, or task registration).** Review found
> #739's default CLI path validated only the manifest **schema + release id** — a schema-valid manifest with an
> altered/missing referenced Parquet or evidence file would have passed. Fixed: the CLI now runs the **full
> pre-signing validation** over the candidate **release directory**, reusing the single authority
> `tim_session_consumer.validate_unsigned_candidate_v0_4` — the pre-signing subset **factored out of**
> `consumer_validate_v0_4` (behavior-preserving; the consumer now delegates to it) so issuance and the consumer
> cannot drift. It requires the manifest schema + the candidate's **file and evidence digests** (every referenced
> file re-hashed) + the **approved calendar** + coverage + quality to pass; final **release-signature and READY**
> checks stay **post-assembly** (not imported, not folded in). CLI is now dir-based: `--candidate-dir`,
> `--calendar-store` (approved pin store); config + custody signer resolve first (dark fails closed before any
> candidate work). New `tests/test_tim_receipt_issuance_presigning.py` (**5 duckdb-lane tests**, real built
> candidate: valid control accepted by the producer verifier; **altering or removing a referenced Parquet or
> evidence file → refused, signer never called, no receipt**; release-id binding) + additive research-lane CI step;
> `test_tim_receipt_issuance.py` retargeted to the dir CLI (**21 stdlib tests**). Behavior preservation proven:
> consumer suites (`session_aware`/`realdata`/`release_cli`/`timezone_v2`/`is6_50_pilot`) all pass. No validator key
> wired; EURUSD forward window sealed; scheduling + trading off; PM owns lifecycle status.

> **2026-12-02 — TIM validation-receipt issuance ENTRY POINT (GFX-TIM-GO2E-RECEIPT-ISSUE; off main `f5a8e0cb`
> on `feat/tim-receipt-issuance-entrypoint`; repository + CI; migration-free; Amber; DARK/fail-closed; STOP
> before merge, production validator-credential provisioning, deployment, or task registration).** Packet CC
> (part 7) §3's remaining-wiring item (2): the operator-invoked caller that injects a custody key into
> `issue_validation_receipt` for admitted candidates. New `research/market_data/tim_receipt_issuance.py`
> (library + CLI): it **independently validates an unsigned candidate** (`strict_json_loads` → frozen
> `validate_release_manifest` → release-id binding) and issues an authenticated Ed25519 receipt **only if that
> passes**, reusing the primitive + shared cross-repo contract unchanged. The verdict is the validator's own —
> there is **no flag/field/sidecar** by which a caller asserts acceptance (a closed-world manifest contract
> rejects an injected `accepted` field). Signer is **injected**; the committed `signer_provider` is
> `custody_signer_unavailable` → the operational path is **dark/fail-closed** (`validator_signer_custody_unavailable`),
> even for a valid candidate. Signature-inclusive release validation is kept **separate** (not imported, not
> folded in). `tests/test_tim_receipt_issuance.py` (**22 stdlib-only tests**, disposable keys + synthetic
> candidates: valid→accepted-by-producer-verifier lib+CLI; failed-validation→no receipt + signer never called;
> changed candidate→`manifest_digest_mismatch`; caller acceptance claim→refused; custody dark + no key/primitive
> in module; signature-inclusive kept separate). Additive CI step in the `governance` job;
> `docs/TIM_RECEIPT_ISSUANCE_ENTRYPOINT.md` (design + production custody wiring + §6 remaining provisioning /
> §7 rollback). No validator key is wired; EURUSD forward window sealed; scheduling + trading off; PM owns
> lifecycle status.

> **2026-12-02 — TIM authenticated validation receipt (GFX-TIM-GO2E-RECEIPT-AUTH; off main `f715b5bd` on
> `feat/tim-authenticated-validation-receipt`; repository + CI; migration-free; Amber; DARK; STOP before merge,
> production validator-credential provisioning, production policy change, or operational signing).** Closes the
> authenticity axis the producer PR #28 (`nunoamaral-hue/guvfx-windows-history-agent@682f7ec`) left as "future
> hardening": a validation receipt is now a **detached Ed25519 signature by the trusted validator**, verified by
> the producer against the validator's **pinned public key**, so a requester cannot forge an `accepted:true`
> receipt even with the correct manifest digest. Trust direction is **reversed** from release signing (ADR-0070:
> producer signs / TIM verifies) → here **TIM validator signs / producer verifies**, so neither the producer host
> nor a requester can mint a receipt (unlike PR #28's symmetric HMAC, whose secret the producer host also holds).
> New `research/market_data/tim_validation_receipt.py` (verify-only + issuer with an **injected** signer — no
> private key, no signing primitive in-repo), cross-repo format lock
> `research/market_data/trust_store/tim_receipt_cross_repo_lock.json` (asymmetric; both repos pinned;
> `authenticated_receipt_path_dark: true`), `tests/test_tim_validation_receipt.py` (**26 stdlib-only tests**,
> disposable keys + synthetic releases: the 5 proofs + credential isolation + lock agreement + a non-decorative
> signer round-trip), additive CI step in the `governance` job, and `docs/TIM_VALIDATION_RECEIPT_DESIGN.md`
> (threat model + §6 rollout / §7 rollback). Committed state pins **no** validator key (path dark, fail-closed
> `unknown_validator_key`). Scheduling + trading off; evaluator idle; EURUSD forward window sealed; PM owns status.

> **2026-11-30 — Sealed store owner-only hardening (GFX-TIM-IS6-50-SEAL follow-up; off main `f3f0c0c7` on
> `fix/tim-is6-50-sealed-store-0600`; code + synthetic verification; DARK; STOP before merge).** Follow-up to the
> merged #719: `FilesystemSealedStore` now writes sealed payload + receipt + quarantine files **owner-only `0600`
> from the first write** (`os.open` O_EXCL + `fchmod`, umask-independent) and hardens sealed dirs + root to
> `0700`, for BOTH publish and quarantine paths; atomic publication, write-once and metadata-only verify are
> preserved. Tests extended (40 sealed fixtures incl. explicit 0600/0700 + ownership assertions). Synthetic
> verification on the configured destination (`GUVFX_DATA_ROOT`) VERIFIED (self-test cleaned up); cross-OS-identity
> denial under real service users + the production #50-host destination remain **UNVERIFIED** (host provisioning).

> **2026-11-30 — TIM IS6FX #50 one-time SEALED opening-portion capture (GFX-TIM-IS6-50-SEAL; repository +
> synthetic fixtures only; DARK; off main `20edcc2b` on `feat/tim-is6-50-sealed-capture`; STOP before merge).**
> Precautionary read-only capture of the OPENING bars of the sealed EURUSD forward window
> `[2026-11-30 … 2026-12-19)`, via the EXISTING count-based `/mt5/snapshots/rates` through a bounded position
> adapter — SEPARATE from the post-close acquisition engine and the evaluator; the leakage barrier is preserved.
> New `research/market_data/tim_is6_50_sealed_capture.py` (identity bracket before/per-page/after; explicit
> minute-aligned EXCLUSIVE cutoff; overlapping minute-keyed pages ≤1000 rows / ≤64 pages / explicit timeout /
> zero failed; dedupe + conflict + calendar-reconciled coverage) and `…_sealed_store.py` (write-once/atomic;
> capture-identity-only writer; evaluator/researcher blocked from rows until window close; verify-without-rows;
> metadata-only receipts; quarantine preserves prior). Part-1 safeguard: an OPT-IN read-only identity echo on the
> rates route (`bind_identity=1`; default byte-identical) — Amber decision authorized by the packet, NOT rolled
> out. **Tests:** 34 + 4 = 38, stdlib-only, no network/MT5/broker/evaluator. **DARK:** no live identity or rates
> call, no real storage write, no schedule, no evaluator run, no forward-window bar accessed. Live capture needs
> separate Sponsor approval (`docs/TIM_IS6_50_SEALED_CAPTURE.md` §4).

> **2026-11-29 — TIM backend build-context fixes + release image proof re-run (GuvFX-TIM; ADR-0138; ADDITIVE;
> repository + isolated build; DARK; STOP before merge).** On `fix/tim-backend-build-context` (base = #715
> `1e06c134`; new PR stacked on #715). Corrected every forward-looking backend build command still using the
> `backend/` context to the **repo-root context** (`docker build -f backend/Dockerfile … .`, so `research/`
> ships): `OPERATIONS_RUNBOOK.md`, `OPERATIONS_DASHBOARD.md`, `EMAIL_DEPLOYMENT_GUIDE.md`,
> `T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md`, `MT5_MONITORING_SCALE_DARK_DEPLOYMENT.md`,
> `operations/hosted-workspace/DELIVERY_TRANSPORT_AND_DEPLOY_NOTES.md`,
> `operations/broker-connectivity/ipr-deploy-package.md`. **Downstream:** the Wayond listener base
> (`DEPLOY_ISOLATED.md`) now builds repo-root context AND rsyncs `research/`, so the listener (runs the Django
> app) inherits the ledger. **Context hygiene:** `.dockerignore` now excludes `**/.env`, `*.env`, `*.key/*.pem/
> *.p12/*.pfx`, `*.sqlite3/*.sqlite` — `COPY backend /app` would otherwise bake `backend/.env` into `/app/.env`.
> Historical deploy log entries (STATUS/HANDOFF) retain the old command as a dated record (not rewritten). CI
> builds no image, so this is verified by the release image proof below. No compose service has a `build:`
> section. Repository changes only; STOP before merge/deploy; sealed EURUSD window untouched; #711 outside.

> **2026-11-29 — TIM review + build/isolation/reproducibility verification; Study reproduction fix (GuvFX-TIM;
> ADR-0139; ADDITIVE; repository + isolated build + synthetic fixtures; DARK; STOP before merge).** On
> `feat/tim-realised-fill-study-api` (#715). Reconciled #713 `b19a65c0` / #714 `302cdf8e` / #715 (pre-fix
> `ec9abd34`), all 5/5 green; reviewed in dependency order — ledger (`order_state`/`metric_parity`/`fill_ledger`)
> and Study API clean against event identity, conflicting dups, partial fills, fees, open positions, restart
> recovery, realised-only accounting, ownership, bounded validation, atomic + retry-safe submission.
> **Reproducibility gap found + fixed:** the study persisted only `input_digest` (a hash that verifies a *copy*,
> not recovers the input) and the scalar columns re-format `start_equity` (`DecimalField(…,5)`), so neither the
> input nor the ledger digest was byte-reproducible from the row. Added `RealisedFillStudy.input_ref` — the exact
> digest **preimage** retained verbatim (owner-scoped, size-bounded) — so a cold reader resolves it and recomputes
> `input_digest`, the ledger digest and all four metrics byte-exact (new `test_reproduce_from_recovered_input`).
> **12 Study-API tests OK**, 154 Django (backtests-integration + analytics-portfolio) OK, 184 research-venv
> market-data OK, `manage.py check` clean. **Build-path finding:** `backend/Dockerfile` ships the ledger
> (repo-root context) but several documented release commands still use `backend/` context (OPERATIONS_RUNBOOK:86,
> OPERATIONS_DASHBOARD:57, EMAIL_DEPLOYMENT_GUIDE:50, T1 runbook:61, MT5-monitoring-dark-deploy:27, wayond-listener
> base) — a `backend/`-context build omits `research/` and (since the package imports at URLconf load) would fail
> to boot once #715 merges; the release command must change to repo-root context (Sponsor-gated). `input_ref`
> amended into migration 0012 (still unmerged/DARK). DARK; sealed EURUSD window untouched; no merge.

> **2026-11-29 — Durable realised-fill Study API + live-report isolation + backend-image packaging (GuvFX-TIM;
> ADR-0138/0139; ADDITIVE; repository + synthetic fixtures; DARK; STOP before merge).** On
> `feat/tim-realised-fill-study-api` (stacked on #714). **Packaging (ADR-0138, committed on #714):** the backend
> image now builds from the repo-root context (`COPY research /research`), so `research.market_data` ships;
> **image-level proof PASSED** (fresh container, no mount/shim — digest `sha256:ae98befd…`, import from
> `/research/market_data/fill_ledger.py`, `manage.py check` clean, frozen fixture digest `3889a83c…` + net 371.00 /
> max dd 305.00). Release build command changes to repo-root context (Sponsor-gated; not deployed). **Study API
> (ADR-0139):** immutable `RealisedFillStudy` model (owner, unique idempotency key, input/ledger digests,
> `realised_only_wac_v1` convention, evaluator version, provenance, four Decimal metrics); `submit_study`
> (retry-safe, 409 conflict on key-reuse-with-different-input, size-bounded validation before save, atomic — no
> partial record) + `get_study`; DRF `POST`/`GET /api/backtests/realised-fill-studies/`. **Isolation:**
> `TradingAccount.is_research` (migration 0023) excluded by `owned_accounts`, so research/study trades never reach
> live reports; `research_accounts` is the research scope. **API parity:** study (reloaded) / replay /
> research-reporting all give net 371.00, max drawdown 305.00, final equity 100371.00, net return 0.371%. **11
> Django tests** (idempotency, conflict, validation, partial-failure atomicity, ownership, parity, isolation);
> `manage.py check` clean; portfolio + integration suites unaffected. Migrations backtests 0012 + trading 0023.
> Dependency: #713→#714→this API PR. DARK; sealed EURUSD window untouched; no merge.

> **2026-11-29 — Native ledger integration + metric parity through REAL entry points (GuvFX-TIM; ADR-0138; ADDITIVE;
> repository + fixtures only; DARK; STOP before merge).** On `feat/tim-fills-ledger-parity` (#714), replacing the
> ADR-0137 shim/seeded-row proof. **Namespace collision resolved natively:** `backend/research/__init__.py` extends
> its package path to the repo-root `research`, so `import research.market_data` resolves in Django, replay tools and
> CI with **no sys.modules/file-path shim** (backend's own `research` submodules unaffected). Two additive,
> authenticated, owner-scoped entry points: `backtests.realised_fill_study.run_realised_fill_study` (Strategy Lab —
> uses the evaluator's own `_max_drawdown`; provenance in the result) and
> `trading.fill_ledger_ingest.ingest_realised_fill_ledger` (reporting — ingests the ledger into `Trade` rows,
> idempotent, `source_stage=TEST`; the real `portfolio._closed_trade_stats` then computes). **Parity through the
> three REAL entry points** on one fill stream: Strategy Lab / reporting / replay all give net **371.00**, max
> drawdown **305.00**, final equity 100371.00, net return 0.371% (0.37% display). **9 Django tests** (ownership,
> provenance, prior-report-semantics TEST∉LIVE, conflicting-dup reject, checkpoint recovery, idempotent re-ingest);
> `manage.py check` clean; strategy_lab + portfolio suites unaffected. **Limits:** fill→Trade ingestion is a NEW
> additive path (not the broker MT5 worker); no persistence/migration (result returned); flip/multi-ccy/MTM out of
> v1. Stacked on #713→#714; DARK; sealed EURUSD window untouched; no merge.

> **2026-11-29 — Fills → shared metrics ledger + application metric parity (GuvFX-TIM roadmap; ADR-0137; ADDITIVE;
> repository + fixtures only; DARK; STOP before merge).** Branch `feat/tim-fills-ledger-parity`, **stacked on the
> reviewed #713 head `b19a65c0`** (depends on #713; must not merge before it). `research/market_data/fill_ledger.py`
> turns a reconciled fill stream into a versioned realised-P&L ledger (WAC cost basis, fee-at-close, open-position
> exclusion, stable ids, provenance back to order/fill; `curve: realised_only`; float-free; pinned digest
> `3889a83c…`). The SAME fill stream is proven to agree through the **three real application paths** at the same
> boundaries: `metric_parity.compute_metrics` (replay), `backtests.strategy_lab._max_drawdown` (Strategy Lab's own
> helper), and `analytics.portfolio._closed_trade_stats` over real `Trade` rows (reporting) — all give realised net
> **371.00** and max drawdown **305.00** vs hand-calc; replay adds equity 100371.00 / net return 0.37%. **Tests:**
> `test_market_data_fill_ledger.py` (13, pure Python) + `backtests/tests_metric_parity_integration.py` (4, Django,
> real Trade rows). **Reported gaps:** the ledger lives in the repo-root `research` namespace pkg that the backend
> `research` app shadows (test loads it via a `sys.modules` shim; prod needs the modules packaged/relocated);
> Strategy Lab doesn't ingest fills end-to-end (only its drawdown helper is shared) and reporting consumes `Trade`
> rows synthesised from the ledger — native consumption needs a ledger→Trade adapter + a fill-ingestion entry.
> Flip + multi-currency deferred. Also folds #713 review fixes. DARK; sealed EURUSD window untouched; no merge.

> **2026-11-29 — Benchmark/replay foundation: frozen-ledger metric parity + order-state reconciliation
> (GuvFX-TIM roadmap; ADR-0136; ADDITIVE; repository + fixtures only; DARK; STOP before merge).** Off main on
> `feat/tim-benchmark-replay-fixtures`, independent of #711 and the tick PR #712. Two pure-Python, dependency-free,
> float-free modules. `research/market_data/metric_parity.py`: folds a **frozen event ledger** into an equity/peak
> curve, net return and max drawdown (abs + ratio, Decimal, 1e-12 quantized); **path-independent** (full fold ==
> replay resumed from a checkpoint) and matched to hand-calculated expectations; pinned digest `401da2e7…`.
> `research/market_data/order_state.py`: reconciles intent/order/acknowledgement/fill events into order states,
> positions and cash-basis realized PnL — **idempotent** (dup `event_id` ignored → no double-counted fills),
> **order-independent** (folds in (time,sequence) order), **resumable** (restart recovery), status-monotonic,
> overfill-rejecting; pinned digest `dbc4d515…`. Fixtures under `tests/fixtures/market_data/{metric_parity,
> order_state}/`. **Tests:** `test_market_data_metric_parity.py` (10) + `test_market_data_order_state.py` (13), all
> green; existing market-data (141) + research (35) foundations unaffected. **CI:** two additive discover steps in
> `market-data-foundation` (Amber gate-touch — coverage only). **DARK:** no data source, no scheduling, sealed
> EURUSD window untouched. QuantStats/Riskfolio NOT introduced (unauthorised deps). No PR opened.

> **2026-11-29 — Research Library: sources + replaceable search adapter + cited-hypothesis proposer
> (GFX-TIM-RESEARCH-LIBRARY; ADR-0133; repository + fixtures only; DARK; governed PR; auto-merge OFF; STOP before
> merge).** Off canonical main `a09f3311` on `feat/research-library` — **INDEPENDENT** of the unreviewed Strategy
> Lab PR #709 (the Lab link is at the spec-payload contract level; no import of #709's models; ADR-0132 reserved by
> #709, so this is 0133). New `research_library` app (`0001_initial`): `ResearchSource` (fail-closed full-text
> storage), `SourceDiscoveryQuery`, `CitedHypothesis`. Two owner-scoped entry points under `/api/library/`: add a
> source I have, and find sources online via a replaceable `FixtureSearchAdapter` (original papers / official
> statistics / broker docs prioritised; read access level tracked; contradictory findings surfaced; inert
> `LiveSearchAdapter` seam). The deterministic proposer turns a supported claim into a cited, editable Strategy Lab
> spec payload (origin=library, **citation carried**) or a BLOCKED hypothesis naming the gaps (the gold/inflation
> example needs point-in-time releases + forecasts). Retrieved text is sanitised and never steers the proposer
> (structured inputs only); the sealed EURUSD forward window is excluded. Frontend: `/analytics/research-library`
> route + nav entry (parity-registered). **Tests:** `research_library/tests.py` — 19, fixtures only. Backend green;
> frontend ESLint clean + `next build` green. **DARK:** no external search credentials, scheduled discovery or live
> execution. Pins: base `a09f3311`.

> **2026-11-29 — Strategy Lab end-to-end research workflow (GFX-TIM-STRATEGY-LAB-FOUNDATION; ADR-0132; repository
> + fixtures only; DARK; governed PR; auto-merge OFF; STOP before merge).** Off canonical main `a09f3311` on
> `feat/strategy-lab-foundation`. The keystone of the Strategy Lab / continuous-research programme: a persisted
> **hypothesis → editable, versioned test specification → durable queued research run → deterministic verdict**
> (Evidence of edge / No edge demonstrated / Insufficient evidence), extending `backtests`
> (migration `0011_strategy_lab`; `StrategyLabSpecification` / `StrategyLabJob` / immutable `StrategyLabResult`).
> Reuses the `BacktestStatus` enum + the atomic `select_for_update(skip_locked)` claim and grafts the
> `execution.ExecutionJob` lease (`lease_expires_at` / `recovered` / `recovery_reason`) for **restart recovery**.
> The deterministic evaluator (`backtests/strategy_lab.py`) **owns the verdict** and **fails closed** on any
> dataset overlapping the sealed EURUSD forward window (30 Nov → 00:00 GMT 19 Dec 2026). Owner-scoped API under
> `/api/backtests/lab/` (per-user quota, duplicate-safe submission, cancellation); bounded worker
> `run_strategy_lab_worker` + `reclaim_stale_lab_jobs` (**not** wired to any live scheduler). Frontend: dashboard
> "Research this setup" hand-off + a self-contained "Design & Test" panel. Each completed run is recorded into the
> `ResearchObservation` registry. **Tests:** `backtests/tests_strategy_lab.py` — 18, fixtures only
> (completed / blocked-insufficient / sealed-window refusal / restart recovery / cross-user denial / duplicate-safe
> / deterministic repeatability / quota / cancel / versioning / worker command); full backend suite green; frontend
> ESLint clean (0 errors) + `next build` green. **DARK:** no live scheduling, acquisition, shadow/demo or broker
> execution; any language-model adapter has **no verdict or order authority**. Pins: base `a09f3311`.
> **2026-11-28 — TIM IS6FX #50 forward-test EVALUATOR (GFX-TIM-IS6-50-FWD-MEANREV; repository + CI only;
> internal_research_only; governed PR; auto-merge OFF; STOP before merge).** Off main `a09f3311` on
> `feat/tim-is6-50-forward-evaluator`. A deterministic, standard-library evaluator implementing the FROZEN
> preregistered methods EXACTLY (`research/market_data/tim_forward_evaluator.py`): baseline_majority /
> baseline_persistence, rule_momentum, rule_meanreversion (UP iff sum of last 5 contiguous 1-min returns < 0 —
> fade), model_linear (ridge K=5, λ=1e-08). Fit-once (majority + model_linear) on the last 5 trading days of the
> frozen prior slice and NEVER refit on fresh data; contiguity-gated next-bar labels (flats excluded); embargo
> 5 bars; ~0.8 pip (8e-05) per-directional-bar cost → cost_aware_pnl. Decision: promote to FURTHER RESEARCH iff
> OOS accuracy ≥ best_baseline + 1.0pp AND cost_aware_pnl > 0, else H0 — promotion means MORE research only,
> NEVER paper/live. **No execution path**: emits a verdict + metrics only; never places/sizes/approves an order.
> Training slice pinned to the corrected `99d9912f`; the superseded `2644eb08` rejected. 20 stdlib fixture tests
> (byte-identical replay; leakage/embargo/shuffle/look-ahead rejection; fit-independent-of-test;
> frozen-config-tuning rejection; insufficient-sample abort; a PASS and a REJECT; 99d9912f pinning) green on
> CPython 3.11 and 3.14; the prospective window (2026-11-30..12-18 UTC) is excluded from all dev + test data.
> R2-style reproduction on the corrected `99d9912f` slice: mean-reversion edge **+0.3366pp** (< 1.0pp margin),
> cost-aware PnL **−1.766** → **H0_RETAINED** (reproduces the recorded +0.33pp "noise"). Scope: the EVALUATOR
> only; running the prospective forward evaluation is a later, separately Sponsor-gated step. 4 files (+ CI step
> + evidence `GFX-EVD-TIM-IS6-50-FORWARD-EVALUATOR`). Migration-free. DARK; auto-merge OFF; STOP before merge.

> **2026-11-28 — TIM v0.4 session timezone-evidence successor (GFX-TIM-TZV2; ADR-0131; repository + CI only;
> DARK; governed PR; auto-merge OFF; STOP before merge).** Off canonical main `0cf6db6f` (PR #704 landed) on
> `feat/tim-timezone-evidence-v2`. Closes the ninth evidence role for the IS6FX #50 pilot: the v0.3
> `timezone_evidence` names one real IANA zone, but the IS6 server clock uses EET/EEST magnitude (+2/+3) on
> **US-DST timing** (1 Nov change) — no IANA zone matches across the window. Adds a **v0.4 successor**:
> `validate_session_timezone_evidence_v2` (explicit dated UTC-offset rules bound to the approved calendar;
> complete/unambiguous coverage; rejects overlapping, uncovered, redundant and non-VERIFIED) +
> `validate_session_timezone_against_calendar` (consumer binds the rules to the APPROVED calendar — wrong
> transition / conflicting / unapproved rejected). The real-data builder now accepts verified broker /
> timezone / mapping / watermark directly and **fails closed** (`BuilderError`) for a production build missing
> real evidence; a cross-record check binds all nine roles to one identity (corrected a pre-existing mapping
> `broker_native_symbol` `EURUSD`→`EURUSD.std`). v0.3 and the signer interface unchanged. **CI
> (market-data-foundation lane):** `tests/test_tim_timezone_v2.py` — 12 tests: contract validation + full
> build→sign→assemble→publish→validate SPANNING an offset change + wrong-transition/conflicting/placeholder
> rejection + production fail-closed, disposable key + synthetic data. Full TIM suite green (v0.2 12, v0.3 56,
> op-proof 7, CLI 17, session-aware 20, realdata 3, tz-v2 12, signing-v3 56, key-pin 25). **DARK:** no
> operational signing, NAS publication, forward-test fitting; account #50 live monitoring unchanged. Pins:
> base `0cf6db6f`, op-key `ed25519-ff37421d2467768a7cc8050932ef6833`.

> **2026-11-26 — TIM first governed release: operational CLI workflow (GO #2d continuation;
> GFX-TIM-GO2D-RELEASE-CLI-WORKFLOW; ADR-0127; repository + CI only; DARK; governed PR; auto-merge OFF; STOP
> before merge).** Off main `1878c881` (the merged builder/consumer proof) on `feat/tim-release-cli`. Turns
> the in-process GO #2d proof into the real producer↔consumer handoff via four fail-closed, value-blind CLI
> entry points in `tools/tim_release_cli.py` — **build** (one synthetic v0.3 release + `request.fields.json`,
> UNSEALED), **assemble** (verify the returned `release.signature.json` vs the exact candidate manifest +
> the PINNED trust store, then seal READY-last), **publish** (authenticated mount, verify identity/scope,
> refuse overwrite, READY-last after every destination hash verifies, cleanup path on failure), **validate**
> (standalone read-only consumer: READY binding + operational signature + all nine evidence references +
> every file hash). It adds **NO signing primitive** (the producer signs; TIM verifies — ADR-0070); the
> signature is produced out of band. **CI (market-data-foundation lane):** `tests/test_tim_release_cli.py`
> drives the actual entry points end-to-end with a disposable pure-python Ed25519 key, an isolated test
> trust store and a local mount substitute, covering the full handoff + interrupted publication, missing
> READY, tampering, wrong key, expired window, altered files, overwrite, mount identity, and a write-free
> consumer — 17 tests OK; the GO #2d proof (7) unchanged; `make governance-check` green; secret + evidence
> linter clean. Live staging inventory + custodian handoff + Mac mini acceptance in
> `docs/TIM_FIRST_RELEASE_CLI.md`. **DARK:** no operational signing, live task/rights change, NAS
> publication, Mac mini acceptance, or real data — all the separately Sponsor-gated live execution packet.
> Pins: builder/consumer `1878c881`, producer signer `836cfd3c`, op-key
> `ed25519-ff37421d2467768a7cc8050932ef6833`.

> **2026-11-25 — Owner-demo asymmetric window-open authorization + #48 admission probe
> (GFX-COPIER-OWNER-DEMO-ASYM-VERIFIER-172; ADR-0129; repository-only; migration-free; DARK/contract-only; governed
> PR; auto-merge OFF; STOP before merge).** Off main `834eb540` on `feat/owner-demo-asym-verifier`. Closes ADR-0128's
> two remaining gaps as tested CONTRACTS. **(1)** `verifier_window_authorization.py` — the host-private /
> backend-public window-open authorization: the host signs a bounded Ed25519 attestation; the backend verifies it
> against a PINNED Copy-Trading public key (`COPIER_WINDOW_OPEN_TRUST`, strictly separate from the TIM
> release-signing trust) and binds it to the owner, the #46→#48 route, the `INGEST` purpose, and a bounded window
> that outlives the authorization — with expiry, single-use nonce replay protection, revocation (un-pin) and
> teardown (window close spends it). No symmetric secret crosses the boundary. **(2)** `follower_admission_probe.py`
> — the fail-closed #48 admission/identity/flatness probe: passes only on fresh, authoritative, identity-matched,
> flat, admission-off evidence from an injected read-only reader; fails closed on unavailable/stale/ambiguous/
> mismatched/non-flat/admission-not-off; wired as `host_admission_probe`. **DARK:** `COPIER_WINDOW_OPEN_TRUST` is
> empty, the production admission reader is UNAVAILABLE, and the verifier-window opener stays unprovisioned
> (`verifier_window_opener=None`), so confirm remains fail-closed. **Tests:** 87 (16 synthetic-key authorization
> cases + 14 admission-probe cases + 44 + 13 owner-demo green) + full `trade_copier` suite; check/secret/evidence
> clean. **Integration gap (ADR-0129):** wire a host opener to the contract + migrate INGEST event verification
> HMAC→Ed25519 for the full no-symmetric end state; a durable nonce store; the signed #48 admission reader; trust
> provisioning + flag/host enablement; the live #46→#48 Sponsor real-money GO. No host/key/window/broker contact.
> **Migration-free.**

> **2026-11-25 — Owner-demo EXECUTION wiring (GFX-COPIER-OWNER-DEMO-EXECUTION-WIRING-171; ADR-0128; repository-only;
> migration-free; DARK; default-OFF; governed PR; auto-merge OFF; STOP before merge).** Off current main
> `9f8b0a58` on `feat/owner-demo-execution-wiring`. Wires the owner-demo `confirm`/`stop` to the EXISTING signed
> host-actuator factories through a narrow fail-closed provider (`trade_copier/owner_demo_actuators.py`,
> `build_demo_actuators`), reusing the `DemoActuators`/arm/teardown interfaces unchanged. A NEW default-OFF flag
> `copier_owner_demo_execution_enabled()` (ANDs the master + owner-demo-control gates) gates the risk-INCREASING arm
> actuators; the risk-REDUCING teardown actuators stay flag-independent so a `stop` disarms the host after a
> mid-session flag toggle. `DemoActuators` gains a `verifier_window_opener` that `provisioned()` requires; the
> production provider DELIBERATELY leaves it UNPROVISIONED (this PR adds **no standing-key transfer channel**), so
> `confirm` fails closed (`EXECUTION_ACTUATORS_UNPROVISIONED`) in every environment even with the flag on — DARK.
> At confirm the opener (when a future rollout provisions it) opens the INGEST window host-side before the atomic
> arm and is torn down on any non-armed outcome; `stop` retains the acceptance lease on failed OR unverified host
> teardown after an arm (`host_dark` required once an arm engaged the host). **Tests:** 57 (44 existing green +
> 13 new synthetic — provider structure, window lifecycle, partial-failure rollback + value-blindness, expiry,
> interruption/TTL, idempotent retry, unverified-teardown exclusion retention). ADR-0128 includes the
> interim-symmetric vs asymmetric host-private/backend-public addendum (key-byte locations, access, expiry,
> revocation) and the remaining production integration (the opener, the #48 admission read-back, flags/host
> rollout, the Sponsor real-money GO). No production/host/key/window/broker contact. **Migration-free.**

> **2026-11-24 — Owner-operable governed #46→#48 demonstration control (GFX-COPIER-TENANT-OWNER-DEMO-CONTROL-170;
> ADR-0127; repository-only; migration-free; DARK; governed PR; auto-merge OFF; STOP before merge).** Off current
> main `795aa3a2` on `fix/owner-demo-control`. Lets the authenticated tenant OWNER of the governed #46→#48 route
> check readiness, prepare, deliberately confirm, and stop a bounded live demonstration **without staff access and
> without pasting shell commands or secrets**. **Backend:** new `trade_copier/owner_demo_control.py` (orchestration
> + fail-closed route-OWNERSHIP authz — not an email string; staff is not privileged) + `owner_demo_api.py` (four
> endpoints under `/api/copy-trading/owner-demo/`) + flag `copier_owner_demo_control_enabled()` (ANDs the master
> gate, DEFAULT OFF ⇒ every endpoint 503s). It reuses the EXISTING primitives unchanged (bounded
> `CopierLiveAuthorization` with server-side caps 0.01/1-order/modify+full_close/**partial-close excluded**/15-min;
> the KIND_RECOVERY acceptance lease for deploy/recovery + second-operator mutual exclusion; the atomic
> `lifecycle_arming.arm_live_lifecycle`; idempotent `teardown_copier_live_dark`) — **no new model, no migration**.
> **Confirm requires a FRESH re-authentication proof** (owner re-submits their password, verified server-side with
> `check_password`; never stored/logged) + a signed single-use confirm token. **Secrets:** the browser never
> receives/submits a signing secret; the signing material stays host-side (standing ingest key + file-first
> hosted-executor keyring `hx-20261115`); in production the host actuators are UNPROVISIONED so confirm fails closed
> (DARK). The preferred host-private/backend-public asymmetric evolution is the deferred one-time provisioning
> decision (ADR-0127 §4). **Frontend:** new `/copy-trading/demo` page + `OwnerDemoControlContent.tsx` (four stages,
> EN/JA, responsive, re-auth password modal) + typed client. **Tests:** `tests_owner_demo_control.py` (38 cases:
> owner allow; member/staff-other/anon denial + non-disclosure; method/recent-auth enforcement; token
> invalid/expired/wrong-user; readiness master-open/follower-job/kill/arm; route not-sole/not-live/unconfigured;
> lease conflict; prepare caps; confirm dry-run/unprovisioned-DARK/provisioned-arm/idempotent; teardown→DARK + own-
> lease-only release; no-secrets) — **38/38 PASS**; frontend tsc+eslint clean on the new files; `manage.py check`
> clean. **DARK:** no deploy, no flag enablement, no authorization/arm/window/host/#48/broker action by this packet;
> production unchanged. **One bounded next action:** exact-head CI green, then Sponsor `GO — merge PR`; the real
> #46→#48 execution remains a separate, explicit, head/runtime-pinned Sponsor real-money GO. See
> `docs/architecture/ADR-0127-owner-operable-demo-control.md`.

> **2026-11-24 — Real-arm readiness closure: pin the #46→#48 real-arm prerequisites in the authoritative runbook
> (GFX-COPIER-REAL-ARM-READINESS-167; docs-only; migration-free; DARK; governed PR; auto-merge OFF; STOP before
> merge).** Off current main `de98027f` on `fix/copier-real-arm-runbook-prereqs`. Read-only preflight removed every
> remaining technical uncertainty before the separately-gated real arm and found **no new code defect**: production
> is comprehensively DARK (backend `f047cf5e`; 30 copier flag accessors all OFF; 0 open verifier windows / arms /
> active authorizations / #48 dispatch; kill switch clear; #46 clean; recovery lease ABSENT), identities route-exact
> (#46 Tradersway-Live → #48 IS6Technologies-Live, both LIVE, owner 29), symbol map XAUUSD→XAUUSD.std, sole route;
> the hosted-executor daemon is file-first and keyring-current (`daemon_config.py a4193d0d`, keyring file present with
> the reviewed ACL, active id `hx-20261115` == backend `HOSTED_EXECUTOR_KEY_ID`, pkt-166C held, no overnight drift);
> emitter tasks Disabled, standing ingest key present + ACL-correct, no #48 task; the atomic arm is fail-closed with
> full rollback and the deployed `covers_live_authorization` gate makes even a keyless window **refuse the arm**
> (never strand a position). **The one residual** is that the GFX-164 verifier-window key-lifecycle fix (squash
> `97d21765`) is merged to main but prod is one commit short (`f047cf5e`) — a robustness/deploy-currency matter, plus
> two operational hazards the runbook did not document (container-recreate tmpfs window loss; teardown not closing the
> window / clearing base ingestion flags). **Fix (this PR):** a surgical amendment to
> `docs/COPIER_46_48_DEMO_RUNBOOK.md` encoding the three proven prerequisites (deploy GFX-164 or clear-before-open;
> open the window only after the final backend recreate; daemon file-first keyring currency) plus a teardown-
> completeness note. Secret scan clean; evidence-manifest lint PASS (107); no code/migration/workflow/credential
> change. **One bounded next action:** exact-head CI green, then a separate Sponsor decision — deploy `97d21765`
> (preferred) or run the documented clear-before-open path — before the real arm. STOP before merge. No deploy / host
> mutation / key handling / verifier window / flag / arm / #48 / broker contact by this packet.

> **2026-11-19 — Stale verifier-window reap must never shred a freshly opened key
> (GFX-COPIER-VERIFIER-WINDOW-KEY-LIFECYCLE-FIX-164; ADR-0101 addendum; repository-only; migration-free; DARK;
> governed PR; auto-merge OFF; STOP before merge).** Off current main `c649c550` on `fix/verifier-window-key-lifecycle`.
> **Defect (confirmed in the pkt-162 production acceptance):** the operator command wrote the ingest key to a FIXED
> default `/dev/shm` path BEFORE calling `open_window`, and `open_window` reaped expired windows as its first act —
> so opening a fresh window reaped an expired prior window sharing that path and `_shred_file`'d the just-written key,
> yielding an OPEN but **keyless** window (`key_file_present == false`). **Fix:** `open_window` now reaps → runs the
> single-flight check → writes the key ITSELF (new `key=` param), all inside the atomic block, so stale cleanup runs
> before any new key exists; with no explicit `--key-path` the key goes to a PER-WINDOW-UNIQUE tmpfs path
> (`_unique_key_path`) so two windows never share key material; it owns cleanup of its own key and never shreds a path
> an existing/concurrent-winner window references. The command no longer pre-writes or blindly shreds a fixed path
> (which, on `window_already_open`, would delete the EXISTING window's live key). **Not weakened:** fail-closed
> resolution, single-flight, TTL bounds, shred-on-close/reap/exhaustion, purpose separation, replay/`max_uses`, the
> 0600/ownership/symlink/placeholder hardening, window-only (no-env) resolver — all intact; key still never enters DB,
> argv, env, logs or output. **Evidence:** new `VerifierWindowKeyLifecycleTests` (8 cases) proven defect-first (the
> command/default-path test FAILS pre-fix: `key_file_present == false`); `trade_copier` **1196 OK**, verifier module
> 30 OK; `make governance-check` green; migration-free; secret scan clean. ADR-0101 addendum + attestation-runbook
> arm-before-open callout document the recreate-wipes-tmpfs ordering (unchanged by this fix). **One bounded next
> action:** exact-head CI green, then Sponsor `GO — merge PR`. STOP before merge. No deploy/host/key/window/flag/#48/
> broker contact.

> **2026-11-19 — Lifetime net P&L and portfolio metrics never denominate an unknown currency as USD
> (GFX-DASHBOARD-LIFETIME-PNL-CURRENCY-INTEGRITY-163; ADR-0122; repository-only; migration-free; DARK; governed PR;
> auto-merge OFF; STOP before merge).** Governed LIFETIME follow-up to GFX-161 (ADR-0120), off current main `c649c550`
> (= GFX-161 squash `70c26724` + one disjoint TIM #686 / ADR-0121, zero analytics overlap) on
> `fix/lifetime-pnl-unknown-currency`. **Defect (proven; same blank→USD root pattern):** `build_summary` fed
> `account_net_pnl` the balance-label currency `cur = normalise_currency(snap or account_currency)` (blank→USD) and fed
> `portfolio_metrics` an `observed_nonusd_ids` set derived from that same `cur` — which flags only accounts POSITIVELY
> known non-USD. An account whose currency could not be established (failed live read + no fresh snapshot + blank
> `account_currency`, the prod norm) collapsed to USD: `account_net_pnl` returned its native realized as a USD `net_pnl`
> (38.04 "USD"), and `portfolio_metrics` summed its closed trades into net_pnl_total/profit_factor/expectancy/win-loss
> with `basis="USD"`, `state="OK"` (false completeness). **Fix:** `account_net_pnl` returns None when the caller-resolved
> `account_ccy == UNKNOWN_CURRENCY`; `build_summary` passes each account's unknown-preserving `rc = realized_ccy[id]`
> (`rc == cur` for an established currency → byte-identical) and computes `unknown_ids`; `portfolio_metrics` /
> `_partition_usd` exclude `unknown_ids` exactly like a non-USD account → PARTIAL (USD subset measured) / UNAVAILABLE
> (net_pnl_total/total_trades null), never a native sum as USD, never a false `$0.00`, never cross-tenant. Established-USD,
> governed FX (ADR-0066), `rate_unavailable`/`mixed_trade_currency` distinctions, the GFX-161 daily path, and
> balance/equity are byte-identical. Frontend: **one truthfulness label change** — the `currency_unconvertible` metrics
> context label is made denomination-neutral (EN+JA) because an UNKNOWN-currency account can now drive that state and the
> old copy wrongly asserted "non-USD"; everything else renders via the existing GFX-161 machinery (UNAVAILABLE→N/A,
> PARTIAL→measured + "N included · M excluded", null `net_pnl`→"—"). `analytics` 326 OK (+15 new); migration-free;
> frontend 3 label tests OK + eslint 0 errors + next build clean; ADR-0122 unique. **8-lens adversarial review: 0
> CRITICAL/HIGH** — 2 lenses CLEAN; 3 findings FIXED (UNKNOWN-sentinel conversion guard + denomination-neutral label +
> comment precision); 4 dispositioned with rationale in ADR-0122/KNOWN_ISSUES (zero-trade consistency; a PRE-EXISTING,
> LATENT mixed-trade-leg fold in the ADR-0066 non-USD CONVERSION path filed as a follow-up; a minor no-history copy
> follow-up). **One bounded next action:** exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP before merge.

> **2026-11-19 — Daily Realized P&L never denominates an unknown currency as USD
> (GFX-DASHBOARD-DAILY-REALIZED-CURRENCY-INTEGRITY-161; ADR-0120; repository-only; migration-free; DARK; governed PR;
> auto-merge OFF; STOP before merge).** Off current main `9b14d957` (= packet-expected `6184a859` + disjoint TIM #683)
> on `fix/daily-realized-unknown-currency`. **Defect (proven):** the Daily Realized P&L USD aggregate defaulted a
> blank/unestablished account currency to USD (`normalise_currency(None)==USD`), so when a live balance read failed AND
> no fresh tenant-local snapshot existed AND `account_currency` was blank (the prod norm), a non-USD account's same-day
> native realized was summed as USD with `basis="USD"` — false completeness. The open-position path already guarded
> this via `resolve_position_currency` (blank→UNKNOWN); the realized path did not. **Fix:** `_account_realized_currency`
> resolves via `resolve_position_currency` (blank→`UNKNOWN_CURRENCY`); `build_summary` passes the realized call a
> separate unknown-PRESERVING `realized_ccy` map (balance/equity/metrics keep `observed_ccy` — byte-identical); the
> daily path excludes `UNKNOWN_CURRENCY` with reason `unknown_currency` → aggregate PARTIAL/UNAVAILABLE, native surfaced
> labelled UNKNOWN, never summed as USD, never a false `$0.00`, never cross-tenant. Known-USD + governed FX (ADR-0066)
> preserved; `rate_unavailable` stays distinct. `analytics` 310 OK (+12 new); migration-free; frontend daily-pnl card 6
> OK. Narrow: lifetime `account_net_pnl`/`portfolio_metrics` share the root pattern and are a documented follow-up.
> **One bounded next action:** exact-head CI 5/5, then Sponsor `GO — merge PR`. STOP before merge.

> **2026-11-18 — Member-disconnected mailbox is OWNER_DISCONNECTED, not a reconsent fault
> (GFX-DEADLINE-PRIORITY-REENTRY-158; ADR-0118; repository-only; migration-free; DARK; governed PR; auto-merge OFF;
> STOP before merge).** Off canonical main `3cd71e70` on `fix/oauth-owner-disconnect-classification`. Re-entry packet
> selected the highest-priority UNBLOCKED repository-only item (withdrawal truthful-state observability) after three
> read-only defect-hunt agents + direct verification. **Defect:** the ADR-0113 operator OAuth-health classifier mapped
> a mailbox with `status=REVOKED` to `RECONSENT_REQUIRED` → CRITICAL "owner must re-authorize" alert + `MISCONFIGURED`
> subsystem fault — but `status=REVOKED` is written by EXACTLY ONE caller, the member's own `MailboxRevokeView` (a
> deliberate disconnect that also deletes the credential); no automated/error path writes it, and the genuine ~weekly
> grant-expiry keeps `status=CONNECTED` and surfaces as a REAUTH code. So a routine member disconnect fired a CRITICAL
> operator alert and degraded ingestion health — the inverse of the module's purpose (crying wolf). Latent today
> (operator probe + endpoint flags OFF) but baked into deployed code; fixed before the operator-health path is armed.
> **Fix:** an eighth truthful status `OWNER_DISCONNECTED` (SEV_OK, recovery_required=False, no alert) for `REVOKED`;
> `ERROR` + REAUTH codes stay `RECONSENT_REQUIRED` (the genuine case preserved); `decide_alert` treats it like HEALTHY
> (never OPEN; RECOVER-once if previously alerting); `probe_mailbox_ingest` maps it → non-fault; `aggregate_oauth_health`
> adds `owner_disconnected_count` and keeps it visible (quarantine-don't-destroy); the DARK operator page renders it in a
> muted non-alert colour. Owner-facing `health.customer_mailbox_status` / `MailboxIngestionNotice` deliberately
> UNCHANGED. Verified: `broker_intelligence`+`core` **1304 OK** / 15 skip (incl. updated+new OWNER_DISCONNECTED cases),
> migration-free, `check_no_secrets`/`check_evidence_manifests` PASS (146 manifests), ADR-0118 unique, frontend `build`
> clean (eslint on the changed file clean; the 17 local vitest failures are the PRE-EXISTING jsdom `localStorage` env
> issue in 3 untouched files, CI authoritative). 4 files, +124/-17. NO production/host/flag/mailbox/withdrawal mutation;
> production stays `9ce6ceab`. **One bounded next action:** multi-lens adversarial review + exact-head CI 5/5, then
> Sponsor `GO — merge PR`. STOP before merge.

> **2026-11-17 — Copier production arming pipeline (GFX-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153; ADR-0117;
> repository-only; migration-free; DARK; governed PR; auto-merge OFF; STOP before merge).** Off canonical main
> `ea085ee1` on `feat/copier-production-actuators`. Implements the missing governed production wiring so ONE atomic
> command can move the exact #46→#48 route from DARK to ARMED with no partial arm and no stranded follower. (1)
> Removes the `emitter_enabler=None` dead end that made `arm_copier_live_lifecycle --commit` always fail closed: four
> **#46-pinned signed-host emitter ops** (ENABLE/DISABLE/REMOVE_COPIER_EMITTER_KEY/READ_COPIER_HOST_STATE) in
> `host_executor`/`host_protocol`/`host_agent_dispatch` + their host primitive `Set-GuvfxCopierEmitter.ps1` (one
> `-Mode` script, ASCII/RULE-9, RULE-11 state reads) + `primitive_runner.CONTRACT`/stage-manifest, and production
> adapters `trade_copier.live_host_actuators` (DARK-gated `resolve_signed_host_executor`; a real `--commit` still
> fails closed for the TRUTHFUL reason + full rollback). (2) **ADR-0101 verifier-window arm gate**
> (`VERIFIER_WINDOW_NOT_READY`): the arm refuses unless an OPEN window covers INGEST, outlives the authz, has its
> key file present, and is **not use-capped** (adversarial-review HIGH: a `max_uses`-capped window strands the
> follower CLOSE); teardown closes + shreds it. (3) Governed single-flight, bounded, crash-safe **execution driver**
> `run_copier_execution_driver` (new DARK flag + own lease file) + **dispatcher-ownership fix**: copier LIVE
> MODIFY/CLOSE are marked `copier_governed`, excluded from the generic `next_job` claim (NULL-safe), and claimed ONLY
> by `run_copier_mutation_dispatch`. (4) Immediate-push-authoritative + fast-poll fallback + slow reconciliation-only
> dedup already exist (ADR-0074/0094) and are reused. 3 independent adversarial review lanes (safety/security/host)
> → 1 HIGH + 1 MEDIUM + several LOW confirmed + fixed; no CRITICAL. Full `trade_copier`+`execution`+`hosted_workspace`
> +`core` regression green except 2 PRE-EXISTING macOS-environmental `observer_attach` CIM failures (untouched file;
> Linux CI authoritative). Repository-only, DARK; NO prod/host/flag/key/window/admission/task/#48/broker mutation;
> production stays `dc1f7685`. STOP before merge.

> **2026-11-16 — Copier runtime close-authority guard (GFX-COPIER-RUNTIME-CLOSE-AUTHORITY-GUARD-149; ADR-0115;
> repository-only; migration-free; DARK; extends PR #676 before merge; auto-merge OFF; STOP before merge).**
> Closes the residual RUNTIME gap PR #676's review found: `admit_open_live` admitted a LIVE OPEN without a durable,
> armed MODIFY+FULL_CLOSE path (a flag-timing stranding on the legacy arm). Adds (1) `open_close_lifecycle_armable`
> gating `admit_open_live` + `create_live_open_job` — no OPEN unless modify+full-close AUTHORITY, no partial-close,
> `close_only_after_expiry`, AND the MODIFY/FULL_CLOSE/dispatch/transport/close-after-expiry arms are all on (both
> arm paths fail closed; legacy OPEN-only authz now denied); (2) opt-in, default-OFF, auto-bounded
> revocation-surviving FULL_CLOSE containment (`COPIER_LIVE_CONTAIN_AFTER_REVOCATION_ENABLED`; copier admission +
> a FOURTH `allow_live_for_account` branch `copier_live_revocation_containment_authorized` — **Amber**, execution
> LIVE wall, byte-identical with the arm OFF); (3) teardown proves no unflattened copier position before DARK, else
> halts `cleanup_required` with no mutation. Fixtures updated (the Amber change ADR-0114 deferred): the ADR-0057/0094
> OPEN suites now use complete lifecycle-armed authorizations. New regression `tests_runtime_close_authority_guard`
> **48 OK**. Repository-only, DARK; execution gates OFF by default; no prod/host/key/flag mutation. STOP before merge.

> **2026-11-16 — Copier lifecycle-arming safety (GFX-COPIER-LIFECYCLE-ARMING-SAFETY-CORRECTION-148; ADR-0114;
> repository-only; migration-free; DARK; governed PR; auto-merge OFF; STOP before merge).** Off canonical main
> `600d7f3d`, on `feat/copier-lifecycle-arming-safety`. Closes the two pkt-147 live-demo blockers: (1) the standing
> immediate emitter had **no ingest signing key** so the <=1s path could not run; (2) `provision_authorized_live_copier_bridge`
> arms OPEN but NOT the per-op LIVE MODIFY/FULL_CLOSE execution flags, so a copied OPEN could **strand a real #48 position**.
> Delivers one fail-closed `lifecycle_arm_contract` (MODIFY+FULL_CLOSE authority AND execution-flag coherence; the central
> **no-OPEN-without-executable-CLOSE** invariant; partial-close excluded; new codes `EMITTER_KEY_ABSENT`,
> `MODIFY/FULL_CLOSE_EXECUTION_NOT_ARMABLE`, `LIFECYCLE_AUTHORITY_FLAG_MISMATCH`, `FOLLOWER_FLAT_HUMAN_CONFIRM_REQUIRED`,
> `TEARDOWN_NOT_PROVEN`); one **atomic** `arm_copier_live_lifecycle` (validate-all -> provision admission -> enable emitter ->
> create arm LAST, **full rollback to DARK on any failure**; host effects injected); an idempotent `teardown_copier_live_dark`;
> a **value-blind** emitter-key readiness contract (`run_emitter.py` auto-loads a protected standing key file; reviewed
> account-46-pinned `Provision-GuvfxCopierEmitterKey.ps1` with value-blind `-Verify`, idempotent `-Remove`, tenant READ-ONLY
> ACL, #48/CZ/arbitrary refusal); and a hardened `copier_live_demo_preflight` `arm_readiness` section (legacy `blockers`
> untouched). Verified: `tests_lifecycle_arming` **42 OK**, full `trade_copier` **1086 OK**, bundle **67 OK**, check clean,
> **migration-free**, ADR-0114 unique, governance-check + secret-scan + evidence-lint green. **Independent adversarial
> review** found 2 HIGH + 1 MEDIUM confirmed defects — all fixed: PS `tenant_read_only` Synchronize-bit false positive
> (granular write/delete bits; the Windows gate caught it), post-arm re-verify re-requiring the flipped entry
> preconditions (`check_host_entry=False`), and a rollback that did not restore provisioned host admission (now injects
> signed `restore_off`). Also added a **legacy `copier_live_arm` authority guard**; the runtime `admit_open_live`
> no-executable-close guard is **DEFERRED** (Amber core-gate change; KNOWN_ISSUES + ADR). NO production/host/flag/key/
> admission/task/#48/broker mutation. **One bounded next action:** exact-head Linux CI + Windows PS5.1 gate green, then
> Sponsor `GO — merge PR`. STOP before merge.

> **2026-11-13 — Monitoring health observability (GFX-DASHBOARD-AUTO-FRESHNESS-AND-ENROLMENT-099; ADR-0106;
> repository-only; migration-free; observation-only; governed PR; auto-merge OFF; STOP before merge).** Off canonical
> main `10f89d0d`, on `feat/monitoring-health-observability`. **Read-only prod diagnosis (no host contact) found the
> scalable DYNAMIC monitoring mechanism ALREADY EXISTS and runs:** `capture_equity_snapshots` (dynamic
> `filter(disconnected_at__isnull=True)`, `*/5` cron, `EQUITY_SNAPSHOT_LEDGER_ENABLED=1`) + `ingest_monitored_deals`
> (`*/15`) + live positions — a new connected+matched account with a serving bridge auto-enters monitoring (5 fresh
> accounts ~150s old prove it; no hard-coded ids). The **6 stale accounts (50,53,54,56,57,58)** have READY endpoints +
> matched identity but their **per-tenant bridges stopped serving reads days ago** (54/56/57 share ~7.0d = a shared
> host event) — an **INFRASTRUCTURE** condition (one-time bridge repair, out of this packet's HARD STOP), NOT a code
> gap; #58's live trade is absent for the same reason (bridge→backend reachability), classification SNAPSHOT_STALE is
> correct. The genuine code gap = no durable per-dimension/aggregate operational-health surface. **Fix (additive,
> observation-only, migration-free):** per-dimension freshness age (`equity_age_s`) + a pure read-only
> `monitoring_health(statuses)` rollup (eligible/monitored/snapshot_stale/unreachable/identity_mismatch/
> recovery_candidates/by_dimension) carried under `coverage_rollup['health']`, surfaced by the dashboard `monitoring`
> block + the read-only report. No new model/flag/scheduler; execution gates byte-identical (only
> `monitoring_enrolment.py` changes). Verified: system check 0, migrations none (execution/analytics/trading),
> enrolment suite **55 OK** (+7 observability), frontend **29 OK** (unchanged), evidence-lint PASS (77), secret-scan
> clean. **One bounded next action:** governed review + exact-head CI 5/5, then Sponsor `GO — merge PR`; the 6 stale
> bridges are a SEPARATE one-time production repair. STOP before merge.

> **2026-11-13 — One-shot task installer (GFX-COPIER-ONESHOT-TASK-INSTALLER-097; ADR-0104; repository-only;
> migration-free; DARK; governed PR; auto-merge OFF; STOP before merge).** Off canonical main `10f89d0d`. Removes
> the sole blocker from the pkt-095 deploy: there was no governed installer for the DISABLED, triggerless,
> account-46-pinned task `GuvFX_CopierEmitterOneShot_46` that the ADR-0104 primitive triggers. Adds
> `deploy/copier-emitter/Install-GuvfxCopierEmitterOneShotTask.ps1` (PS 5.1): PLAN is the default (installs nothing
> unless `-Apply`); pinned to account 46 (refuses 48, Customer Zero and every reserved id; refuses a non-python
> interpreter; accepts no arbitrary task name / exe / script / endpoint / account / operation / command — all
> derived from account 46 + the reviewed staged package); validates the required runtime files against
> `MANIFEST.json` SHA-256 and ParseFile-gates the bundle `.ps1` before touching the scheduler; renders only the
> reviewed template placeholders (XML-escaped); registers DISABLED; and **authoritatively reads the task back**,
> failing closed unless it is exactly named, disabled, triggerless, carries the fixed action, is pinned to
> `guvfx_u_46`, and holds no secret (XML booleans, not locale text — RULE 11). Idempotent (byte-identical ⇒
> no-change; drift needs `-Replace`, which first exports a rollback; a failed replacement restores it disabled);
> a `try/finally` with no `exit` in the register/read-back region means the cleanup/rollback can never be skipped.
> It never enables/runs the task, never provisions/reads the real key, never opens a verifier window or contacts
> the backend/broker, and never alters the run-mode emitter task. 25+1 Pester cases + the installer registered in
> the bundle manifest. Verified: bundle+packaging **44 OK**, secret-scan clean, evidence-lint PASS; Windows PS 5.1
> ParseFile + Pester on a throwaway non-production windows-latest gate (run IDs in HANDOFF). No Windows-host
> contact, no task install, no secret, no deploy. Production stays `355d88ab` DARK (main advanced to `10f89d0d`
> via the disjoint dashboard #653). STOP before merge.

> **2026-11-13 — Monitoring stage-accuracy fix (GFX-DASHBOARD-MONITORING-STAGE-ACCURACY-FIX-095; ADR-0105;
> repository-only; migration-free; governed PR; auto-merge OFF; STOP before merge).** Off canonical main
> `d800b78d`, on `fix/dashboard-monitoring-stage-accuracy`. Corrects the ADR-0103 Layer-1 projection deployed in
> PR #651: it short-circuited to `LOGIN_REQUIRED` whenever `TradingAccount.workspace_confirmed_at` was `None`,
> which is an **execution-arming** ACK (ADR-0034), not a monitoring-data precondition. The read-only packet-094
> production report proved all 12 support@ accounts are unconfirmed, so the deployed projection reported them all
> `LOGIN_REQUIRED` / `monitored 0` while 5 have a READY endpoint + fresh equity the dashboard still shows — the
> "Monitoring 0 of 12" line contradicted the equity. **Fix:** `execution.monitoring_enrolment` no longer reads
> `workspace_confirmed_at`; the monitoring stage follows connection → identity → endpoint → equity-snapshot
> freshness, and `monitored` == connected + matched + READY endpoint + fresh equity. Each status now carries
> `detail['coverage']` — independent per-dimension coverage (connection/endpoint/identity/equity/positions/deals/
> route) so live POSITIONS are reported on their own axis (`structurally_unavailable` for a LIVE account even when
> equity is fresh — fresh equity never implies positions, never a zero). The production-shaped cohort now resolves
> **5 monitored / 6 snapshot stale / 1 not connected** (#58 = SNAPSHOT_STALE, not LOGIN_REQUIRED). **Preserved:**
> every `workspace_confirmed_at` EXECUTION gate (`readiness.evaluate` → RW_NOT_CONFIRMED, `readiness.evaluate_monitoring`,
> `hosted_workspace.provisioning`/`capability_recovery`/`liveness_recovery`/`eligibility`, `trading.managed_start`) is
> untouched; a regression test proves the SAME unconfirmed account is READY/monitored for the dashboard yet
> `RW_NOT_CONFIRMED` for arming. Component source UNCHANGED (the deployed panel already renders the corrected
> numbers and is skew-safe). Migration-free; system check 0 issues, `execution+analytics` **1908 OK**, enrolment
> suite **47 OK**, frontend panel **29 OK**, build OK, eslint clean, evidence-lint PASS (75), secret-scan clean.
> Repository-only; prod untouched. **One bounded next action:** governed review + exact-head CI 5/5, then on a
> Sponsor `GO — merge PR` the pinned squash-merge; a DARK re-deploy of the corrected projection is a separate
> Sponsor-gated step. STOP before merge.

> **2026-11-13 — Independent host-emitter one-shot attestation trigger (GFX-COPIER-INDEPENDENT-EMITTER-IMPLEMENT-093;
> ADR-0104; repository-only; migration-free; DARK; governed PR; auto-merge OFF; STOP before merge).** Off base
> `d800b78d`. Adds the signed host-executor op `TRIGGER_EMITTER_ONESHOT_ATTEST` so an authorized operator can run
> account #46's emitter identity attestation WITHOUT an interactive PowerShell desktop (the #46 web workspace is
> MT5-only; packet 090 proved only the backend verifier mechanism). Mirrors the read-only `OBSERVE_WORKSPACE` op:
> no caller surface on the wire (empty params, no payload), the host derives identity from `account_id`, Customer
> Zero is refused; the exact-account-46 pin lives at THREE defence-in-depth policy edges (backend command +
> executor method + the `.ps1`). The host primitive `Trigger-GuvfxCopierEmitterOneShot.ps1` proves the
> pre-installed one-shot task exists, is currently DISABLED, and its action targets `run_oneshot_attest.py` + the
> `attest-verify` route (never `event-ingest`); enables it for ONE invocation; triggers it; and ALWAYS re-disables
> it in a `finally` (locale-independent read-back, RULE 11; no `exit` in the enable region, which would skip the
> finally; an unverifiable re-disable ⇒ `ok:false`). The task entrypoint `run_oneshot_attest.py` reads the ingest
> secret ONLY from a host-local EPHEMERAL key file (absent ⇒ `SECRET_UNAVAILABLE`; this packet provisions no
> secret store), attests (identity only) + POSTs ONCE (no retry) to the backend verifier, writes a SANITISED
> result (no envelope/secret), and shreds the key. DARK flag `copier_emitter_oneshot_enabled` default OFF, ANDed
> with the master gate. Verified: new oneshot module **30 OK**; `trade_copier` **947 OK**; bundle **33 OK** +
> daemon-packaging/probe parity OK; `hosted_workspace`+`terminal_provisioning` **2764 OK** (2 PRE-EXISTING
> environmental Windows-CIM failures in the UNTOUCHED `tests_observer_attach.py`, proven to fail identically on
> base `d800b78d`); migration-free (only a pre-existing unrelated `strategies` index drift); secret-scan clean;
> evidence-lint PASS (74). Windows ParseFile/Pester is CI-gated (no local pwsh); frontend untouched/byte-identical.
> No deploy, no host contact, no task install/enable/trigger, no verifier window opened, no secret handled, no
> flag enabled, no follower #48 contact, no broker order. Residual (documented): the primitive's result file is a
> STATUS RELAY — the authoritative verification is the backend HMAC check; a tenant could forge its own displayed
> status but gains NO trading authority and triggers NO real backend verification. STOP before merge.

> **2026-11-13 — Dashboard auto-monitoring enrolment (GFX-DASHBOARD-AUTO-MONITORING-ENROLMENT-087; ADR-0103;
> repository-only; migration-free; DARK route-mutation / default-safe projection; governed PR; auto-merge OFF;
> STOP before merge).** Off canonical main `5c1eda76`. Fixes the systemic defect that a newly broker-connected MT5
> account (acceptance case #58, DominionMarkets-Live) does not automatically become a complete dashboard data
> source. **Root cause (code-derived):** one record — the per-tenant `HostedExecutionEndpoint` in `state=READY`
> with a non-empty `base_url` — gates all three ingest paths (deals ingest filters `state=READY`; equity read fails
> closed `ST_ENDPOINT_NOT_READY`/`ST_HOSTED_NO_ENDPOINT`; positions -> `endpoint_unavailable`), while the account
> stays counted in the universe (`owned_accounts` filters only `disconnected_at IS NULL`) — "counted but not
> covered". **No allowlist/static route/env gate** exists; the gap is a missing lifecycle wire. The ADR-0075
> monitoring-gateway foundation already built the enrolment primitives but left `reserve_route_for_workspace`
> unwired (zero callers). **Solution — two additive layers, NO new model/field (migration-free):** (Layer 1)
> `execution/monitoring_enrolment.evaluate_account_enrolment` / `evaluate_enrolment_for_accounts` — a PURE,
> read-only projection mapping each account to a monitoring STAGE (READY/PROVISIONING/LOGIN_REQUIRED/
> ENDPOINT_MISSING/UNREACHABLE/IDENTITY_MISMATCH/SNAPSHOT_STALE/STRUCTURALLY_EXCLUDED/TEMPORARILY_UNAVAILABLE/
> UNKNOWN) + safe UI copy + `monitored`/`structural` flags, from durable records (endpoint state, workspace
> `proj_*`/`canonical_state`, latest `AccountEquitySnapshot` freshness, and `MonitoringRoute` readiness when the
> gateway is on). No host contact; never shrinks the account universe; `account_not_demo` never demotes below
> READY. The summary carries per-account `monitoring_stage`/`monitoring_ui_state`/`monitored` + a `monitoring`
> coverage rollup; the open-trades endpoint enriches `unavailable_accounts` + exposes the same block; the frontend
> renders "Monitoring N of M accounts . 2 setting up monitoring . 1 login required". (Layer 2)
> `reconcile_enrolment` + the governed `reconcile_monitoring_enrolment` command (dry-run default; `--apply`
> TWO-LEVEL DARK via `MONITORING_GATEWAY_ENABLED` + new default-OFF `MONITORING_ENROLMENT_RECONCILE_ENABLED`):
> idempotently reserves/registers a `MonitoringRoute` from each eligible account's existing endpoint via the
> ADR-0075 primitive + raises governed `reliability.AlertEvent`s; NEVER marks a route READY, contacts a host,
> mutates a bridge/ACL/account/workspace, places an order, or touches Copy Trading. New default-OFF
> `deploy/monitoring-enrolment-scheduler/` cron (inert until both flags flipped). Verified: `execution` **1620 OK**
> (incl. 31 new `tests_monitoring_enrolment`), `analytics` **272 OK** (no regression), `check` clean,
> `makemigrations --check` no drift, frontend `OpenTradesPanel.test.tsx` **26 OK** (+2 ADR-0103), `npm run build`
> OK, eslint clean, evidence-lint PASS (74), secret-scan clean. Repository-only: NO merge, NO deploy, NO migration
> (there is none), NO host contact, NO flag enablement, NO production reconcile/apply, NO Copy-Trading change. STOP
> before merge.

> **2026-11-12 — Copy Trading one-action ARM/DISARM (GFX-COPIER-ONE-ACTION-ARM-DISARM-PR-076; ADR-0097;
> repository-only / DARK; governed PR; auto-merge OFF; STOP before merge).** Off main `bc2e0c59`. Implements the
> smallest control-plane correction from the 075 preflight: a single audited, authorization-bound, auto-expiring
> backend ARM that replaces the per-demo ~15-flag/7-worker ceremony WITHOUT lowering any gate. **New
> `CopierLiveArm` model** (+ additive migration `0014`) bound to exactly one `CopierLiveAuthorization` with an
> immutable route snapshot, `ENGAGED/DISENGAGED` state, audit fields, and `expires_at` capped at the authorization
> expiry; one engaged arm per route (partial-unique). **`trade_copier/arm.py`** runtime evaluator: fail-closed on
> no-arm / expired / route-drift / owner-drift / duplicate / DB-error; auto-expiry by evaluation only (no cleanup
> command). **`copier_live_arm` command**: one-action ARM (re-runs the preflight fail-closed; requires ACTIVE
> unexpired sole authorization + staff approver + useful window + entry allowance + kill-switch clear + no
> conflicting arm + identity match + no in-flight job + master flat) and `--disengage` one-action return-to-OFF
> (no kill switch). **`copier_live_disarm`** extended: the emergency kill switch ALSO disengages all arms.
> **`reconcile_expired_copier_authorizations`** extended: marks expired arms DISENGAGED (audit; runtime already
> inert). **Gating**: `require_engaged_arm(authz)` threaded as the FINAL additional AND in `admit_open_live` and
> `_live_lifecycle_preamble`, and re-checked UNDER the authorization lock in `create_live_open_job` — env gate is
> condition 1, the route-exact arm is condition 2; never an OR bypass; kill switch always wins; PARTIAL_CLOSE
> unchanged. Existing LIVE tests updated to the env+arm contract (shared `attach_engaged_arm` fixture). New
> `tests_copier_live_arm.py` (arm evaluator + ARM/DISARM command matrix). Verified: full `trade_copier` **894 OK**;
> `check` clean; `makemigrations --check` clean; ADR governance OK. No LLM live-trading path. Repository-only: NO
> merge, NO deploy, NO migration applied, NO host mutation, NO secret, NO flag enablement, NO authorization, NO
> broker order. STOP before merge.

> **2026-11-12 — Copy Trading real-time SOURCE + post-fill reconcile (GFX-COPIER-REALTIME-SOURCE-AND-RECONCILE-073;
> ADR-0096; repository-only / DARK; governed PR; auto-merge OFF; STOP before merge).** Off main `5c6e752c` (ADR-0094
> #642). Closes the two gaps the 072 pre-demo readiness measured. **(1) Post-fill follower-ticket binding
> (ADR-0096).** New `backend/trade_copier/open_result_binding.py` (`bind_open_result`) binds
> `CopierReplication.follower_ticket` **event-driven from the OPEN order's fill result** at the single job-completion
> convergence point (`ExecutionJobViewSet.complete`, wired fail-safe in `execution/views.py`) — with **no
> `/mt5/positions` read**, so it is unaffected by the LIVE `account_not_demo` wall that previously blocked linkage.
> SUCCESS+positive-int ticket → bind + `MATCHED` + `EXECUTION_VERIFIED` (mirrors the ADR-0087 mutation write);
> SUCCESS no/invalid ticket → UNKNOWN (binds nothing, reconcile fallback); FAILED → `EXECUTION_FAILED`. Idempotent;
> conflicting ticket fails closed (never overwrites, logs unconditionally + governed alert); anti-cross-bind (rep must
> own the job); `select_for_update`; fully fail-safe (never breaks completion). Ungated by design: a copier order
> exists only because the gated producer made it, so the hook is inert in DARK and MUST run for containment even after
> a mid-flight disarm. **Consequence:** MODIFY/FULL-CLOSE no longer hard-depend on
> `COPIER_FOLLOWER_READONLY_POSITIONS_ENABLED` for the common path (positions-read reconcile → fallback). No new flag,
> no model, **no migration**. **(2) #46 real-time SOURCE — reuse, not rebuild.** The ADR-0077 emitter bundle
> (`deploy/copier-emitter/`) signs with the SAME `event_ingestion` module the endpoint verifies with; pinned by new
> `tests_emitter_ingest_contract.py` (6, pure verifier) for the exact #46/55442/`Tradersway-Live` lifecycle. What
> remains is host-side operational only (install DISABLED task, provision secret by env NAME, arm flags, enable task) —
> documented in new `docs/COPIER_REALTIME_SOURCE_ACTIVATION.md`. Independent adversarial review (15 vectors): no
> CRITICAL/HIGH; money path fail-closed on every vector; MEDIUM-1 (order-vs-position ticket on a netting follower —
> fails SAFE, route precondition forecloses it) + MEDIUM-2 (silent conflict when alerts OFF) both fixed with
> regression tests (`_result_ticket` prefers an explicit position field + rejects bool/fractional; unconditional
> conflict log). Verified (local Py3.11 + Postgres): binding 12 + dispatch 21 + contract 6 = 39 OK; full trade_copier
> 867 OK; execution suite OK; `check` clean; `makemigrations --check trade_copier execution` clean (no drift); ADR
> governance OK. Repository-only: NO merge, NO deploy, NO host emitter install, NO secret provisioning, NO flag
> enablement, NO authorization, NO broker order. STOP before merge.

> **2026-11-06 — Copy Trading one-shot attestation operator wrapper (GFX-COPIER-ATTESTATION-OPERATOR-WRAPPER-021;
> ADR-0077 reused; repository-only tooling; governed PR; auto-merge OFF; STOP before merge).** Builds a secure,
> HUMAN-operated Windows PowerShell wrapper (`deploy/copier-emitter/operator/Invoke-GuvfxCopierOneShotAttestation.ps1`)
> so a local RDP operator can perform the account-46 identity attestation without any agent handling a secret.
> Security model: non-echoing `Read-Host -AsSecureString` prompts (never arguments); secrets injected into the CHILD
> emitter process environment ONLY (never Machine/User env, registry, task XML, config, disk, history, logs, Notion or
> repo); transcription + Verbose/Debug guards (fail closed); exactly ONE `run_emitter.py attest` invocation and ONE
> in-memory POST with no retry; the envelope/HMAC signature/token/broker login are NEVER printed (only a redacted
> result); guaranteed `finally` cleanup; the scheduled task is never touched. Mock emitter + Pester behavioural test
> (synthetic keys/identities, loopback mock verifier) + Python mutation-killing static tests
> (`OperatorWrapperTests`, 10). Verified: emitter bundle 32 OK, full trade_copier 686 OK, ADR governance OK, secret
> scan clean, no migration drift. Adds no model/migration and nothing to `MANIFEST.json` (operator tooling). Runbook
> `docs/COPIER_ONE_SHOT_ATTESTATION_RUNBOOK.md` (two roles + abort path + durable follow-up: production secret store
> and GUVFX_AGENT_TOKEN rotation). Repository-only: no production contact, no real secret, no verifier enablement, no
> attestation request, no scheduled-task change, no deployment. STOP before merge.

> **2026-11-06 — Node-capacity primitive `set_node_capacity` (GFX-NODE-CAPACITY-PRIMITIVE-001; ADR-0082;
> repository-only; governed PR; auto-merge OFF; STOP before merge).** Off main `ec257ba4`. Adds the supported,
> audited, fail-closed operational primitive to change `TerminalNode.max_accounts` — the per-node analogue of
> `set_host_capacity` (ADR-0069), replacing unaudited Django-admin/ORM/raw-SQL field edits. **Prerequisite** for
> the bounded Taurex recovery (`GFX-TAUREX-CAPACITY-REPAIR-002`, which correctly STOPPED because no such primitive
> existed). New `execution/node_capacity.py` (pure `evaluate` + locked/audited `apply`), command
> `execution/management/commands/set_node_capacity.py` (dry-run default; `--apply` requires `--reason`), append-only
> `execution.NodeCapacityAudit` + migration `0038` (additive; no change to existing tables). Occupancy-based
> host-safe guard (`proposed_max + other_co-resident_occupancy ≤ certified_safe`) reusing the authoritative
> `host_occupant_count`/`node_occupant_count` (counts ALL co-resident nodes of any status — no undercount);
> fail-closed on below-occupancy / out-of-range / missing certification / host-over-safe / would-exceed-safe /
> inactive/unknown/ambiguous node; `select_for_update` on all co-resident node rows + the `HostCapacity` row with
> the guard re-evaluated under the lock; atomic audit (rolls back the field write if the audit cannot be written).
> Changes ONLY `max_accounts`: never touches `HostCapacity`, workspace assignments, tenant isolation, or execution
> controls; places no order; contacts no host. 18 focused tests (incl. a real-path Postgres concurrency test) pass;
> `makemigrations execution --check` clean. Repository-only: NO deploy, NO capacity mutation, NO Taurex recovery in
> this packet; the runtime allocator (ADR-0069, `max_total_occupants`) is unchanged.

> **2026-11-06 — Broker-Intelligence Stream C — privacy-safe public withdrawal intelligence
> (GFX-BROKER-INTELLIGENCE-STREAM-C-004; ADR-0080; repository-only, synthetic-only; DARK/default-OFF; governed PR;
> auto-merge OFF; CI monitor + scoped auto-fix ON; STOP before merge).** Off main `4408241733` (Stream B). Builds
> ADDITIVELY on the existing `broker_public` privacy engine; **no schema change / no migration**. **(1) Central
> disclosure layer** (`disclosure.py`) — reason codes (State/Reason), a COMPLETE 11-status public lifecycle map
> (import-time completeness assert), `safe_public_text`/`safe_public_url` (redact+escape+http(s) allow-list),
> `coarsen_to_date` (date granularity), `stage_seconds` (stage-interval chokepoint mirroring `duration_seconds`'
> impossible-interval guard), `cohort_state` (k-anon gate), and re-exported winsorise/suppress primitives. **(2)
> Aggregation contract** (`withdrawal_intelligence.py`) — live read-only `compute_withdrawal_intelligence` reusing
> `_eligible_withdrawals` (certified∩genuine∩account-resolved∩consenting) + winsorisation; three SEPARATE stage
> durations (request→confirmation, confirmation→completion, total) each per-stage winsorised with a distinct-contributor
> floor and NEVER combined; outcome rates over an explicit terminal denominator with the rate groups themselves
> k-anonymised (no rate-inversion); confirmation-required incidence + per-currency counts; small-bucket k-anon applied
> UNCONDITIONALLY. ≥3 contributors / ≥5 observations / ≥5 completed for a speed figure, else reason-coded
> SUPPRESSED/PARTIAL/UNAVAILABLE (never zero/fabricated). **(3) DARK endpoint** `GET
> /api/public/brokers/<slug>/withdrawal-intelligence/` (flag `BROKER_PUBLIC_WITHDRAWAL_INTELLIGENCE_ENABLED`, default
> OFF; also requires `is_published`; empty `CERTIFIED_BROKERS` ⇒ UNAVAILABLE/NOT_CERTIFIED) + DARK-graceful frontend
> page + `robots.ts` (no indexing while DARK). **(4) `_broker_json` hardened** (safe text/url on the existing
> directory/profile too — behaviour-preserving). **(5) Seed command** `seed_public_broker_pages` (Pepperstone/Dominion
> Markets/Vantage/TradersWay `is_published=False`; the WITHDRAWAL_INTELLIGENCE category; idempotent; certifies/publishes
> nothing). 12-lens adversarial review ⇒ **11 CONFIRMED findings, all fixed + regression-pinned** (2 HIGH-bearing
> clusters: per-stage single-contributor leakage; k-anon default-OFF + rate-inversion). `broker_public` **64 tests OK**;
> full backend **881 OK**; makemigrations clean; ADR-0080 governance-unique; frontend eslint 0 errors + build OK +
> Stream C vitest 3/3. No real withdrawal/Gmail/broker/MT5/NAS/Wayond; no prod/dev-DB mutation; no deploy; no
> publication; no certification. Streams C **(this)** done repo-only; Stream D (ADR-0081) NOT begun.

> **2026-11-06 — Copy Trading parity-validator PowerShell 5.1 fix (GFX-COPIER-PARITY-VALIDATOR-FIX-013; ADR-0077
> reused; repository-only; test-tooling only; governed PR; auto-merge OFF; STOP before merge).** Repairs the Windows
> `schtasks` host-parity validator `deploy/copier-emitter/tests/Test-TaskXmlSchtasksParity.ps1` after packet-012's
> contained STOP found it could not complete on the host's Windows PowerShell 5.1. **Defect 1** — native `schtasks`
> non-zero exits now route through an `Invoke-Schtasks` helper that scopes `$ErrorActionPreference='Continue'` so an
> expected non-zero exit is never a terminating error on 5.1 or 7.4+, and missing-task cleanup is a no-op (the old
> `2>$null` under EAP=Stop threw on 5.1; its PS7.3+ `$PSNativeCommandUseErrorActionPreference` guard was inert).
> **Defect 2** — an explicit `-Principal` parameter is now REQUIRED and SID-verified (`NTAccount.Translate`) BEFORE
> any task is created, failing closed (`exit 2`) with NO fallback to the current user's domain/name (over SSH that
> resolved to the unmappable `WORKGROUP\administrator`). Adds no-`HighestAvailable` readback + installer-shape
> acceptance to the proof sequence; preserves DISABLED/triggerless/least-privilege semantics and the PT0M negative
> control. New mutation-killing regression tests (`ParityValidatorPs51FixTests`). **Windows runtime/ParseFile
> validation is PENDING** (no safe non-production Windows runner; the production host is out of scope this packet) and
> remains a mandatory pre-install gate. No vendored-bundle hash change (the validator is test tooling, not in
> `MANIFEST.json`). Repository-only: no deploy, no host contact, no install, no migration, no secret, no broker order.

> **2026-11-06 — Broker-Intelligence Stream B — explicit withdrawal lifecycle + 3 adapters
> (GFX-BROKER-INTELLIGENCE-STREAM-B-002; ADR-0079; repository-only, synthetic-only; DARK/default-OFF; governed PR;
> auto-merge OFF; STOP before merge).** Off main `687bcbb3` (Stream A). **(1) Explicit lifecycle** — `Withdrawal`
> gains `CONFIRMATION_REQUIRED`/`CONFIRMED`/`EXPIRED`/`FAILED` and stage timestamps
> (`confirmation_required_at`/`confirmed_at`/`processing_started_at`/`funds_received_at`/`last_status_change_at`);
> migration `0025` (additive AddField + status width 12→24). Monotonic rank `REQUESTED<CONFIRMATION_REQUIRED<CONFIRMED
> <PROCESSING<terminals`; the first email of a card confirmation-required withdrawal is `CONFIRMATION_REQUIRED`,
> never `COMPLETED`; completion anchor only on a real `COMPLETED`. **(2) Neutral advance-only pass 2b** — a rail-less
> confirmation/processing/expiry/rejection/cancellation/failure follow-up (effective category UNKNOWN) ADVANCES —
> never creates — the existing external withdrawal it references (sibling of the COMPLETED pass; UNKNOWN-only so an
> internal-transfer/deposit is never scanned; runs before the completion pass so an explicit negative terminal is not
> overridden). **(3) Three DARK adapters** — Pepperstone/Dominion Markets/Vantage (`parsers_stream_b.py`): exact
> registrable-domain sender match, anchored lifecycle phrases, NO prose→external (line-anchored rail field only),
> never captures a URL/token or an external card PAN/bank number, internal-account extraction only; registered solely
> via the worker-only `register_default_parsers`. Migration `0026` seeds the three broker-config rows
> `is_active=False` (PROVISIONAL domains; never widen the live allowlist until operator-verified). **(4) Pepperstone
> GBP-15 card confirmation-required synthetic scenario** (PII-free) end-to-end through the real parser + engine.
> Adversarial review (12 lenses, Ultracode): 6 findings, all CONFIRMED, **all fixed** (1 HIGH PII-capture, plus the
> live metrics-bucket regression, owner-bridge account scoping, COMPLETED-regex over-match, migration-reverse
> append-only guard); each pinned by a regression test. `broker_intelligence` **816 tests OK (skipped 14)**;
> `makemigrations --check` clean; secret scan clean; ADR-0079 governance-unique. DARK: no real withdrawal, no Gmail,
> no broker/MT5/NAS/Wayond, no production/dev-DB mutation, no deployment, no publication. Streams C/D NOT begun.
> **STOP before merge — awaits a separate Sponsor merge GO.**

> **2026-11-05 — Copy Trading HOST EMITTER task-XML fix (GFX-COPIER-HOST-EMITTER-TASKXML-FIX-009; ADR-0077
> reused; repository-only; DARK; PR; STOP before merge).** Corrects the Windows Task Scheduler XML defect found
> on the real host during packet-008 Option C: `schtasks` rejected
> `<RestartOnFailure><Interval>PT0M</Interval><Count>0</Count></RestartOnFailure>` (zero interval out of range).
> Fix = **omit `RestartOnFailure` entirely** (Task Scheduler default is no-restart) in BOTH
> `deploy/copier-emitter/Install-GuvfxCopierEmitter.ps1` (generated heredoc XML) and
> `deploy/copier-emitter/emitter_task_template.xml`; two `MANIFEST.json` hashes updated. The task stays DISABLED,
> triggerless, no-auto-restart, least-privilege, account-scoped. Added regression tests
> (`TaskXmlRestartOnFailureFixTests`, `BundlePackagingHygieneTests` — reject AppleDouble `._*`/trailing-dot/
> unlisted files —, `HostParityAssetTests`) and a **Windows host-parity validator**
> `deploy/copier-emitter/tests/Test-TaskXmlSchtasksParity.ps1` that creates/reads-back/deletes a temp DISABLED
> task from the candidate XML with a parser positive control + a zero-interval negative control (NOT run on the
> production host in this packet). Verified: emitter package 54 tests OK, secret scan clean, no migration drift,
> ADR governance OK, evidence lint PASS (45). RULE-9 lineage (ParseFile does not validate the embedded task XML;
> only `schtasks` does). DARK: no deploy, no host write, no migration, no secret, no broker order. STOP before merge.

> **2026-11-05 — Copy Trading HOST EMITTER build (GFX-COPIER-HOST-EMITTER-BUILD-006; ADR-0077; repository-only,
> synthetic-only; DARK; governed PR; STOP before merge).** Builds the installable Windows host emitter that the
> packet-005 install preflight proved was missing (`fb4ee402` had only the `bridge_emitter.py` signing library).
> Off main `4aef7bba`. **(1) Read-only MT5 adapter** (`emitter/mt5_adapter.py`) — reuses the host bridge's
> read-only `/mt5/positions` + `/mt5/snapshots/account` (mirrors `snapshot_transport`), NO order/modify/close
> method, NO broker credential, preserves missing SL/TP, reads broker `open_time` from `time`. **(2) One-shot
> identity attestation** (`emitter/attestation.py` + backend `attestation_verify.py`/`attestation_api.py`,
> `POST /api/copy-trading/attest-verify/`, flag `COPIER_ATTESTATION_VERIFY_ENABLED` default OFF→503) — signs
> build/host/account/broker/terminal/bridge identity with the emitter's own `COPIER_INGEST_HMAC_KEY` (login
> fingerprinted, never raw); backend cross-checks the DB; creates NO lifecycle/MasterEvent/ExecutionJob/alert;
> full negative-control matrix. **(3) Gated runner** (`emitter/app.py`) — attest/observe-once/run modes, each
> separately gated (attestation/observation/delivery), all default OFF; reuses ADR-0074 diff + monotonic
> revisions; retry never re-stamps `open_time` (no late entry); bounded restart-safe spool. **(4) Windows
> bundle** (`deploy/copier-emitter/`) — launcher + install/uninstall/status/attest PowerShell (ASCII-only,
> ParseFile-valid, `-Apply` dry-run, reserved-id refusal, safe teardown), a DISABLED/no-trigger/no-auto-restart
> task template, a secret-free config template, a hash manifest. Adds NO model/migration. ~51 new tests green
> (incl. emitter→ingest→projection→lifecycle e2e proving stale-OPEN→ENTRY_FAILED_FINAL + 0 ExecutionJob); full
> `trade_copier` 658 = 27F/33E pre-existing only. DARK: no host access, no credential, no install, no
> enablement, no broker; execution OFF. HARD STOP before merge + all host/arming gates.

> **2026-11-05 — Copy Trading hybrid COMPLETION — completion increment (Sponsor hold response; same packet
> GFX-COPIER-HYBRID-COMPLETION-003; ADR-0074; DARK; execution OFF; NOT deployed).** On the Sponsor's hold of the
> first-increment merge, the four previously-deferred capabilities are now IMPLEMENTED and DARK, all additive,
> behind TWO further default-OFF flags (`COPIER_EVENT_PROJECTION_ENABLED`, `COPIER_ALERT_DISPATCH_ENABLED`):
> **(5) the repository-side bridge EMITTER** (`bridge_emitter.py`) — observe-only, monotonic per-ticket
> revisions, signed envelopes that verify against the real verifier, explicit-missing SL/TP preserved,
> open/modify/partial/full-close coverage, bounded durable spool + retry→dead-letter, at-least-once dedup,
> restart/replay via a file spool, and a retry that NEVER rewrites a revision's true `broker_event_time` (so it
> can't extend an entry deadline); default OFF, NOT installed on Windows. **(6) the authoritative
> event→`MasterEvent` projection** (`event_projection.py`, `COPIER_EVENT_PROJECTION_ENABLED`) — folds accepted
> revisions, OVERLAYS them onto the shared `last_poll` baseline, and appends `MasterEvent` rows
> (`source='EVENT'`, true `broker_event_time`) under the SAME row lock + monotone sequence the observer uses:
> ONE ledger, one sequence space, no competing event truth; a stale OPEN is ruled `ENTRY_FAILED_FINAL` by the
> unchanged state machine (no late entry). **(7) partial-close is now MODELED** (`model_partial_close`,
> ledger-only, no live read, no job) — not deferred. **(8) a governed alert-DELIVERY outbox**
> (`alert_delivery.py`, `COPIER_ALERT_DISPATCH_ENABLED`) — durable `CopierAlertDelivery` + per-attempt audit,
> dedup, bounded retry→DEAD, inert dry-run transport with NO real destination, operator-visible backlog on the
> ops summary. **(9) bounded nonce pruning** (`prune_copier_ingest_nonces`, dry-run default). Migration
> `trade_copier/0011` is additive/reversible (two nullable/defaulted `MasterEvent` columns, one `CopierMaster`
> counter, two delivery tables). ~47 new tests green incl. a full bridge→ingest→projection→lifecycle→SHADOW
> dispatch→alert end-to-end; full `trade_copier` 27F/33E = pre-existing only (unchanged baseline). Still DARK:
> no deploy, no flag armed, no `ExecutionJob`, no broker; Sponsor's TradersWay position untouched.

> **2026-11-05 — Copy Trading hybrid COMPLETION (GFX-COPIER-HYBRID-COMPLETION-003; ADR-0074; DARK, backend-only;
> governed PR; NOT deployed; execution OFF).** Completes the five gaps left after ADR-0071, all additive and
> behind three new default-OFF flags (ANDed with `COPIER_ENABLED`): **(1) signed, account-scoped fast-path event
> ingestion** — `POST /api/copy-trading/event-ingest/` (gate `COPIER_EVENT_INGESTION_ENABLED`, 503 when off),
> HMAC-SHA256 over a canonical envelope binding `account_id`+`timestamp`+`expiry`+`nonce`+`key_id`+`payload_digest`
> (mirrors `host_protocol`), single-use nonce burn, 256 KiB cap, dedicated throttle, OWN secret via
> `resolve_secret("COPIER_INGEST_HMAC_KEY")` (never `GUVFX_AGENT_TOKEN`), identity cross-checked via
> `expected_identity`; **persists immutable `CopierIngestedRevision` only** (idempotent on `(master,ticket,revision)`)
> — no `MasterEvent`, no `ExecutionJob`, no broker contact. **(2) normalized state + named change taxonomy**
> (`change_types`, reuses the pure `diff`; floating price/P&L/formatting never emit). **(3) lifecycle→producer
> SHADOW dispatch** (`COPIER_LIFECYCLE_DISPATCH_ENABLED`) — re-checks `admit_*` read-only and records synthetic
> `CopierLifecycleDispatch` rows with the producer's deterministic idempotency key; **never calls `produce_*`, so
> creates ZERO `ExecutionJob`**; PARTIAL admission deferred (no live read). **(4) governed terminal-failure
> alerting** (`COPIER_ALERTS_ENABLED`) via the existing `reliability.AlertEvent` channel (dedup, secret-free,
> retryable-vs-terminal; new `COPY_TRADING` component — NOT critical/terminal-scoped; read-only `_copier_block` on
> the ops summary; no new channel, nothing pushed outward). **(5) synthetic capacity measurement** (p50/p95/p99 +
> per-batch query cost recorded; sub-second cadence stays refused without a measured profile; default cadence
> unchanged). Phase-6 no-late-recovery now records `post_terminal_*_ignored` EVIDENCE. New: migration
> `trade_copier/0010` (3 models) + `reliability/0005` (choices-only, no schema change); `event_ingestion[_api]`,
> `change_types`, `lifecycle_dispatch`, `failure_alerts`, 2 gated (unscheduled) commands, 6 test modules. **The
> ONE deliberately-deferred integration:** unifying the EVENT path into the authoritative `MasterEvent` sequence
> (mutates shared ordering — its own Amber gate); until then the poll path stays authoritative (ADR-0071) and the
> fast path is corroborating detection evidence — hence the honest marker says "MODELED", not "live propagation".
> Green: **62 new tests pass**; full `trade_copier` suite 556 tests = **27F/33E pre-existing** (APPEND_SLASH/SSL
> artifact in the local env's DRF tests; proven identical on a pristine `2f859cac` probe — zero new failures). No
> deploy, no prod migration, no flag armed, no execution, Sponsor's TradersWay position untouched.

> **2026-11-04 — GUVFX-TIM v0.3 canonical contract correction (GFX-PKT-TIM-C2; ADR-0073; repository-only,
> synthetic-only; governed PR; NOT deployed).** Corrects the v0.2 foundation for a persistent TIM consumer per
> GUVFX-TIM-ALIGN-004 / v0.3-RC1 (G1–G9): canonical **Parquet** candles (NDJSON only as raw evidence; NDJSON-only
> rejected), immutable **READY-last** releases with the signature + READY as **external** artefacts (no circular
> digest), hash-bound provenance/eligibility/quality/gap/watermark/mapping/timezone/licensing, **separate**
> point-in-time instants with explicit admissibility, supersession (new immutable release, loop-guarded),
> ACCEPTED/QUARANTINED/REJECTED receipts written **outside** the release, producer+consumer validator pinning and
> an algorithm-agile **synthetic** signature envelope. Strictly ADDITIVE — new `research/contracts/v0_3/` (7
> schemas) + `tim_contracts_v0_3.py` / `tim_fixtures_v0_3.py` / `tim_release_v0_3_synthetic_smoke.py` /
> `test_tim_contract_v0_3.py` + 7 committed fixtures; **006C v1 and v0.2 BYTE-IDENTICAL**. Green: 27 v0.3 tests,
> matrix 11/29, genuine-Parquet smoke; research 35 / market-data 141 / v0.2 12 / governance all pass. No real
> data, MT5, NAS, broker, credential, signing key, deployment, TIM-side code or training.

> **2026-11-04 — Onboarding P0: an unverified (inferred) server env must not be an authoritative conflict gate
> (GFX-ACCOUNT-ONBOARDING-P0-001; backend-only; governed PR; NOT deployed).** A support@ user could not add a
> broker-confirmed LIVE account "Dominion Markets NG02" / server `DominionMarkets-Live`: the add returned "That
> broker server is already registered with a different (demo/live) environment. Use the correct server…". Root
> cause (prod `79f7ab6e`): a prior tombstoned DEMO account (#40) auto-created the `BrokerServer "DominionMarkets-Live"`
> row as `environment=demo, environment_source=inferred`; the catalogue holds no Dominion entry, so
> `resolve_verified_environment` is UNKNOWN and `provisioning.request_hosted_workspace` fell to the `elif server is
> not None` branch (first broken boundary) and treated the UNVERIFIED inferred value as authoritative → false
> `REQ_ENV_MISMATCH`. This contradicts the 2026-10-12 governance ("inferred … never trusted as authoritative") and
> tells the user their server is wrong when GuvFX cannot prove it. **No partial write** from the failed submissions
> (both Dominion rows predate 2026-09-30; no `NG02` account); exec/copier/live-authz all OFF; zero orders. Fix:
> in that branch, an `inferred` (or otherwise non-OPERATOR) disagreement now routes to the governed review path
> `REQ_SERVER_METADATA_INCONSISTENT` ("contact support to correct the server environment"), never a false mismatch
> and never a silent create against the mislabelled row; an OPERATOR-verified disagreement still fails closed
> (`REQ_ENV_MISMATCH`), and verified-catalogue handling is unchanged. New + updated regression tests (uncatalogued
> inferred→review, OPERATOR→mismatch, agreeing→onboards, no-workspace/idempotent, case-variant no-collision,
> cross-tenant→review); targeted onboarding suites 154 green. **Production repair of the stale `DominionMarkets-Live`
> row is DEFERRED to a separate GO** — no clean supported one-shot primitive exists (governed path = operator
> attestation + catalogue entry + `BrokerServer` OPERATOR correction), and it needs a PM/operator approval decision;
> no hand-edit / no falsification performed. Governed PR, auto-merge OFF; deploy NOT authorised.
> **2026-11-04 — Dashboard data-integrity: portfolio-summary durable-snapshot fallback (GFX-DASHBOARD-DATA-INTEGRITY-001;
> backend-only; governed PR; NOT deployed).** Root cause (proven on prod `79f7ab6e`): `analytics.portfolio.build_summary`
> sourced each account's balance/equity ONLY from a LIVE bridge read; when that read was unavailable estate-wide (bridge
> down/slow, or the shared 10s wall-clock budget exhausted by an earlier hung account) every account read `stale` and the
> USD aggregate collapsed to `UNAVAILABLE` (0 included / 10 excluded) **even though** the durable `AccountEquitySnapshot`
> ledger (captured `*/5`, `EQUITY_SNAPSHOT_LEDGER_ENABLED=1`) held FRESH observations — #46/#48/#49 had snapshots <3 min old
> yet reported null/stale. Fix: `build_summary` now falls back, PER ACCOUNT, to that account's OWN latest snapshot when the
> live read is `None`, iff fresh within 900 s (reuses the equity-ledger staleness window), carrying `equity_source` /
> `observed_as_of` for honest disclosure. Live read is still preferred when available (byte-identical when bridges are up).
> Turns the prod ALL-equity `UNAVAILABLE (0/10)` into a truthful `PARTIAL (5/10)` — #46/#48/#51 USD + #49/#52 GBP→USD (BoE
> cohort) included, the rest honestly excluded (stale/missing). No false zero, no cross-tenant read, no FX-provenance
> regression, no order path. New `analytics/tests_portfolio_snapshot_fallback.py` (10) + full analytics suite (254) green.
> Governed PR, **auto-merge OFF**; **production deploy NOT authorised** (main carries #606; #25 unreconciled). Deferred to a
> separate gate: closed-deal `*/15` `ingest_monitored_deals` freshness; live OPEN-position live-read staleness.
> **2026-11-04 — LIVE read-only open-positions monitoring gate, default-OFF (GFX-LIVE-POSITIONS-READONLY-001;
> ADR-0072; governed DARK PR; NOT deployed, NOT enabled).** Production returns `400 account_not_demo` on
> `/mt5/positions` for LIVE accounts (#58, control #48), so the dashboard withholds live-position rows (equity
> still reflects floating P/L via the ungated account snapshot). **Reconciliation (corrected):** PR #472 de-gated the
> live positions read in the repo **unconditionally** (no in-code flag). It *was* activated in prod in Oct — but
> as **out-of-band per-slot host edits** (`C:\GuvFX\tenants\<id>\mt5_signal_bridge.py` minus the 2 refusal lines;
> 46 on 10-08, 48+49 on 10-23 — `200` then, this session's own prior evidence). **As of 2026-11-04 it reverted**
> (#48 + new #58 → `400`): a per-slot script edit does not survive the host **reboot-recovery gap** or the
> **Nov-3 #603/#606 node2 re-provisioning** (both regenerate a slot from the canonical, still-re-gated shared
> bridge); #58 is new, never de-gated. **First broken boundary:** the capability had **no durable, default-safe,
> version-controlled gate**, so it flips silently in BOTH directions — reverts on reboot/re-provision (observed),
> and would turn ON for all live accounts if the shared de-gated bridge were deployed — invisibly, because the
> read fails to *stale*, not loud. Exact revert vector needs a read-only host check (RED/out of scope).
> **Fix (this packet):**
> refine the de-gate into a purpose-specific, default-OFF **read-only** flag `MT5_LIVE_READONLY_POSITIONS_ENABLED`
> (bridge `fetch_positions`) + a fail-closed, execution-independent per-tenant emission gate
> (`bridge_config.readonly_positions_for_account` / `render_bridge_env(readonly_positions=)` /
> `LIVE_READONLY_POSITIONS_MONITORING_ENABLED`). DEMO reads byte-for-byte unchanged; LIVE refused `account_not_demo`
> unless the flag is set; response gains provenance + `observed_at` + bounded/`truncated`; audit logs served/refused
> reads (secret-free). **Execution boundary preserved verbatim:** no `order_send` in any read, every
> order/close/modify demo gate untouched, the read flag can never arm execution (adversarially tested). With the
> flag OFF (default) deploying the refined bridge reproduces EXACTLY today's behaviour. Tests: updated #472 bridge
> suite + new adversarial matrix (`tests_live_readonly_positions_flag`, maps reqs 1–18); focused 39 green; full
> `execution` **1409 green**; `trade_copier`+`analytics.tests_portfolio` **576 green**; secret scan clean. Scope
> note (RULE 7): `deals`/`account` snapshots remain ungated for LIVE (out of scope; #472 unchanged). Governed PR,
> auto-merge OFF; **STOP before merge, deploy, and flag-enablement.** Does not touch #25 / #607 / #608 / Tailscale
> / TIM / copier; execution + copier OFF, zero orders; #58's live position untouched.

> **2026-11-04 — Governed broker-server environment attestation primitive (GFX-DOMINION-SERVER-ATTESTATION-001;
> new management command; governed PR; NOT applied to prod).** The Sponsor attested `DominionMarkets-Live = LIVE`
> from the broker-issued evidence. No runtime primitive existed to record an operator attestation into the
> authoritative `BrokerServerCatalogue` or to reconcile the mirrored `BrokerServer` row (both were migration-only —
> 0020 pilots, 0021 Vantage), and ad-hoc SQL / hand-edits are forbidden. Added `trading` management command
> `attest_broker_server_environment --server <name> --environment demo|live --evidence <text> [--apply]` (dry-run by
> default): in one transaction it upserts the verified catalogue entry (additive `update_or_create` on `name_key` —
> never alters another entry) and reconciles ONLY the exactly-named `BrokerServer` row(s) to
> `environment=<env>, environment_source=operator` via the model's validated save path. It FAILS CLOSED before any
> write when a verified catalogue entry or an `operator`/`catalogue`-stamped row contradicts the attestation;
> NEVER touches other servers, accounts, workspaces, provisioning or entitlement; NEVER performs a broker login or
> records a credential; audit-logs the transition; prints rollback evidence. Tests: 8 command tests + the
> Phase-5 acceptance (after apply, a LIVE add for the server proceeds while a DEMO request still fails closed)
> green; `trading` + broker-server-governance regression **402 green**; secret scan green. On prod (deploy gated):
> `--dry-run` then `--apply` under a separate GO → `DominionMarkets-Live` resolves verified LIVE → the support@
> live add proceeds. Governed PR, auto-merge OFF; **STOP before merge/deploy**. Does not merge/deploy #607 or #608,
> does not change #25.

> **2026-11-03 — GUVFX-TIM Contract v0.2 repository foundation (GFX-PKT-TIM-C1; ADR-0070; repository-only /
> synthetic-only; MERGED (#604 -> main 26a2f6f0); NOT deployed).** Implemented the Sponsor-approved additive contract set: 12 new
> draft-07 JSON Schemas under `research/contracts/` (market_data_source, canonical_instrument,
> source_instrument_mapping, agent_market_data_export_request/response v2, raw_market_data_manifest v2,
> acquisition_watermark, market_data_gap, market_data_quality_report, dataset_release_manifest v2,
> dataset_release_signature, dataset_import_receipt); dependency-free validators `research/market_data/tim_contracts.py`
> (half-open intervals, the 7-instant event→published chain gating PIT on availability, OHLC/finiteness,
> native/derived identity separation, watermark/gap/quarantine fail-closed, no-partial-release, injected SYNTHETIC
> signature verifier); synthetic fixtures `research/market_data/tim_fixtures.py` (16 positive + 21 adversarial) +
> 12 committed fixture JSONs; an offline network-blocked 7-day EURUSD M1 release smoke `tools/tim_release_synthetic_smoke.py`;
> tests `tests/test_tim_contract_v0_2.py`; extended the `market-data-foundation` CI lane + `market-data-check`.
> **Existing 006C v1 schemas byte-identical** (pinned SHA-256; `agent_history_export_*_v1` are the v1 request/response,
> preserved). No MT5/NAS/broker/credential/production/TIM/training/trading action; no real signing key. Governed PR
> open, **auto-merge OFF**, awaiting separate Sponsor merge GO. Separate workstream from PR #603 (capacity guard).
> **2026-11-03 — Copier hybrid change detection & propagation: per-master-ticket lifecycle (ADR-0071; DARK PR).**
> The copier already detected every master change (OPEN/close/partial/SL·TP via the `diff` ledger) and had
> DEMO/SHADOW producers for open/close/modify/partial-close; what was missing was the connective tissue the
> Sponsor's product decisions require. Added (repository-only, DARK, **execution OFF**) an additive lifecycle
> layer behind new flag `COPIER_LIFECYCLE_ENABLED`: a pure per-`(follower, master, ticket)` state machine
> (`lifecycle.py` — OBSERVED_OPEN→ENTRY_PENDING→LINKED⇄MODIFY_PENDING, →CLOSE_PENDING→CLOSED, with
> ENTRY_FAILED_FINAL / CONTAINED_FAILURE terminal) enforcing a bounded **entry-admissibility deadline** (a
> delayed entry is never placed; **no late recovery**), the **close-supersedes-modify** ordering contract,
> stale/out-of-order rejection, and an **open-without-SL/TP** admission; a pure monotonic-revision hybrid
> detection contract (`revisions.py`) that folds a bridge event feed into poll-equivalent snapshots for the
> existing `diff`; a bounded rapid-cadence + latency model (`cadence.py`) whose failures only lengthen the
> interval and whose sub-second floor is refused without a REAL measured capacity profile. Durable projection
> (`CopierPositionLifecycle` + append-only `CopierLifecycleTransition`, migration 0009) via `run_copier_lifecycle`
> — READ-ONLY, creates **no** ExecutionJob. 74 new tests (pure engine + revision gate + cadence + DB projection),
> all green; the full `trade_copier` suite adds **zero** new failures vs clean main (27F/33E are a pre-existing
> local-env APPEND_SLASH artifact, proven identical on a pristine `origin/main` probe). **Next:** governed review
> → (separately gated) a signed event-ingestion endpoint + bridge emitter, alert delivery, and a measured
> capacity profile before any sub-second cadence. #46 position untouched; copier flags all OFF.

> **2026-11-03 — Physical-host capacity guard (ADR-0069; DARK PR) + Windows host recertified for #54–#57.** The
> "second physical host required" conclusion is withdrawn. Read-only CIM proves the MT5 box `100.79.101.19` was
> UPGRADED to **8 cores / 16 logical / 64 GB** (2× the `SAFE_FOR_12` baseline of 4 cores / 8 logical / 32 GB), so
> `SAFE_FOR_12` is **stale pre-upgrade governance**. Node-2 reports 12/12 only because the allocator enforces
> per-node `max_accounts` and NEVER a sum across the two logical nodes co-resident on the one box — a latent
> over-subscription hole. Added (repository-only, DARK): `execution.HostCapacity` (certified host-wide ceiling keyed
> on `rdp_host`) + append-only `HostCapacityAudit`; a fail-closed host-wide guard in `allocate_workspace_node`
> (flag `HOSTED_HOST_CAPACITY_GUARD_ENABLED`, default OFF; race-safe under the existing `select_for_update`);
> `set_host_capacity` primitive; host-wide rollup in `hosted_capacity_report`. 13 new tests incl. a two-thread race;
> hosted_workspace+execution suites green (2777 tests; 2 pre-existing, unrelated `observer_attach` env failures,
> proven pre-existing by stash). **Next:** governed PR → DARK deploy → seed ceiling 20 → arm → incrementally raise
> node2 `max_accounts` 12→16 → provision #54–#57 to `READY_FOR_LOCAL_BROKER_LOGIN` (17 total = 1.06× logical
> oversubscription vs the accepted 1.5× on the old box). UI "11 vs 12": `/accounts`(staff)=`disconnected_at IS NULL`
> hides 4 tombstoned occupants (#25 RETIRED, #30/#31/#34); occupancy counts bindings until `CLEANUP_SUCCEEDED`.
> RDS CAL grace ~2026-12-07 is a SEPARATE estate-wide session cliff. Copy Trading PAUSED; #46 position untouched;
> execution OFF.

> **2026-10-30 — Broker Catalogue V3 carry-forward + governed staging/attestation (ADR-0068; DARK PR).** The shipped
> builder groups approvals by ref-suffix, so it cannot extend ACTIVE v2 with the separately-approved `tradersway/v1`
> + `vantage/v1`. Added, repository-only: (1) `build_catalogue_version --carry-forward-active --include-approved-ref`
> — a fail-closed DRAFT builder that carries the ACTIVE version's approved artefacts byte-for-byte and adds only
> explicitly-named APPROVED refs (no auto-approve, no implicit active-broker replacement); (2) two account-independent
> host ops `STAGE_CATALOGUE_ARTEFACT` / `ATTEST_CATALOGUE_ARTEFACT` (account_id==0; shared catalogue root; payload-
> carried SHA-bound bytes; read-only attest) + two ASCII `.ps1`; (3) `activate --attest-host` wired to the fail-closed
> catalogue attest executor + an exact-inventory (no extra/missing) gate. Hard-STOP cleared: #46's live bytes still
> hash to the approved TradersWay SHA — an immutable pin was captured. Production stays **v2 ACTIVE / no DRAFT**;
> host dispatcher NOT redeployed; execution OFF. Phases 4–7 (backend deploy → build v3 → host redeploy + stage/attest
> → activate + disposable accept) remain human-gated — see `docs/BROKER_CATALOGUE_V3_RUNBOOK.md`.

> **2026-10-30 — GBP per-account realized conversion UI rendering (ADR-0066 follow-up).** Authenticated screenshots
> showed #49/#52 still rendering NATIVE GBP realized P/L with no BoE disclosure, though the backend summary already
> returns the CONVERTED USD value + fx fields. Root cause (frontend-only): the per-account performance strip read the
> account's NATIVE `/api/analytics/trade-history/` instead of the converted summary. Fix: a pure helper
> `lib/realized-fx.realizedMoneyView` decides the single-account realized view — CONVERTED → primary USD + secondary
> native GBP + a payload-sourced disclosure ("Converted from GBP using BoE GBP/USD 1.3301, effective 2026-10-28");
> non-USD with no vetted rate → native + "conversion unavailable"; USD → unchanged. Win rate/PF stay dimensionless,
> max DD stays %, expectancy stays R, %-of-equity computed native (currency-invariant); daily P/L & equity stay native
> (labelled). **All Accounts untouched — remains PARTIAL, no silent mixing.** No backend change. Tests:
> `lib/realized-fx.test.ts` (7) + `dashboard/localization.test.tsx` (converted EN/JA, negative, unavailable); tsc
> clean; next build green. Awaiting Nuno's authenticated screenshots for final UI acceptance. Execution OFF, 0 broker
> orders. Marker: `GBP_REALIZED_CONVERSION_RENDERED + FX_SOURCE_AND_DATE_DISCLOSED`.

> **2026-10-30 — Notification provenance + cooldown recovery + #46 reconciliation (ADR-0067).** A latent defect
> surfaced by ADR-0065 monitored ingestion: the trade-result pipeline treated ANY closed `Trade` as a GuvFX
> execution, so externally-executed HISTORICAL broker trades were announced as GuvFX automation. Audit: **39** false
> WIN stakeholder cards were transmitted (37 for #46, 2 for #49); 0 currently PENDING; `NOTIFICATION_DISPATCH_ENABLED=true`.
> **FIX (ADR-0067):** a strategy-result notification (stakeholder OR customer) now requires a VERIFIED same-account
> GuvFX execution-job link (`TradeOutcomeRecord.execution_job`): `is_delivery_candidate` requires it, the customer
> `enqueue_trade_outcome` suppresses without it, linkage is account-scoped (cross-account prevention), and the
> dispatch boundary refuses a card without it. Externally-executed trades are NOT notified in V1; existing Telegram
> messages left untouched (not deleted/edited/resent). **#46 reconciliation:** source closed position_ids = DB closed
> tickets = **49**, EXACT match (the earlier "48/50" were live-trading snapshots of an actively-trading account — no
> integrity issue). **Cooldown recovery:** a successful sync now clears the backoff immediately (was: wait 180 min);
> account-scoped. Tests: new `tests_notification_provenance` (7 cases) + close_monitor/customer/monitored updated;
> full `execution`+`customer_notifications`+`intelligence` green. Execution UNCHANGED (flags OFF, LEA=0, 0 broker
> orders). Marker: `NOTIFICATION_PROVENANCE_TRUTHFUL + RECOVERED_ACCOUNTS_SCHEDULED_IMMEDIATELY`.

> **2026-10-29 — Dashboard ingestion closure + GBP realized conversion + Open Trades layout (ADR-0066).** With all
> six bridges now serving read-only deal history, the monitored-ingest path ingested every account and the source→DB
> reconciliation is exact: #46 USD 48 closed (+$163.92, idempotent); #49 GBP **4** closed (+£17.28, swap −£3.07);
> #52 GBP **1** closed (−£15.01, comm −£6.00); #48/#50/#51 = 0 (truthful N/A). The packet baseline's "+517.28"/
> "+784.99" for #49/#52 were the trading P/L PLUS a broker **deposit** (+£500 / +£800); the pipeline correctly
> EXCLUDES deposits — DB matches trading-only exactly. **Backend (ADR-0066):** a SINGLE non-USD currency scope now
> converts realized metrics to USD via the same governed prior-day BoE rate as equity, disclosed (`fx_*` + top-level
> `fx`), state OK — so #49/#52 per-account dashboards show their metrics; a MIXED/ALL scope is unchanged (PARTIAL,
> USD-only, non-USD excluded — never a silent cross-currency sum); no vetted rate ⇒ honest UNAVAILABLE. **Frontend:**
> the Open Trades tile is a fixed-height flex column that fills its cell (desktop/tablet: absolute-in-stretched-wrapper
> so it matches Market Focus EXACTLY and never grows — verified 392.91px == 392.91px at 0/1/12 trades; mobile: capped
> 320px internal scroll), header/open-count/floating/freshness fixed, body-only scroll, truncation, keyboard-named
> scroll region (EN/JA), no horizontal overflow. Tests: `analytics.tests_portfolio` 82 (6 new), full `analytics`
> 249; `OpenTradesPanel.test.tsx` 20 (8 new); frontend build green. Execution UNCHANGED (copier flags OFF, LEA=0,
> verified map 46→48, 0 PLACE_ORDER, 0 broker orders). Marker: `DASHBOARD_METRICS_TRUTHFUL + OPEN_TRADES_LAYOUT_STABLE`.

> **2026-10-29 — Monitoring-bridge parity + Pepperstone catalogue + truthful readiness.** (1) The deals-route
> `account_not_demo` gate was upgraded on the four stale tenant bridges (#48/#49/#51/#52) to the reviewed
> env-agnostic read already proven on #50 (`0d36736c`): per-tenant backup → swap → task-restart (no terminal
> restart); all four now return read-only 90-day `history_deals_get` (HTTP 200, `account_match=true`), adjacent
> #46/#50 unaffected, execution flags OFF, zero orders. (2) DARK PR: additive migration `trading/0022` registers
> `PepperstoneUK-Live` as operator-verified LIVE (account #49 attested + bridge-verified). (3) Readiness
> semantics: the eligible-account picker no longer labels data freshness as copy-readiness ("Live data" + note),
> and each configured pair exposes separated readiness dimensions + a precise verdict (blocked→reason /
> awaiting-live-data / Copy-ready SHADOW). No model/flag/execution change; LIVE always blocked.

> **2026-10-29 — Dashboard trade-history integrity: ROOT CAUSE FOUND + repair implemented.** A source-of-truth
> reconciliation (read-only probe of each founder account's OWN per-tenant bridge) **overturned** the earlier
> "submission-ready" conclusion. Account **#46 (TradersWay-Live)** held **48 real closed trades** at the broker
> (net **+$163.92**; 90-day window) while GuvFX had persisted **0** — so the dashboard's "no closed-trade
> history / N/A metrics" was FALSE for it. Root cause: `SYNC_POSITIONS` was enqueued only for accounts holding
> an OPEN execution plan, so monitoring-only accounts never had their broker deal-history ingested. Triggering
> one read-only sync for #46 ingested all 48 (`inserted=48`); the dashboard API now returns `state=OK` — 48
> trades, 75.0% win, PF 2.295, max DD $98.50, expectancy $3.42, net +$163.92. DURABLE FIX (ADR-0065, PR pending):
> `execution/monitored_ingest.py` + `ingest_monitored_deals` command + `deploy/monitored-deals` ~15-min cron
> (DARK until `MONITORED_DEALS_INGEST_ENABLED`) enqueue one read-only sync per monitored account — additive,
> idempotent, fail-closed, **no order path** (8 new tests; entrypoint inventory updated). BOUNDARY: #48/#49/#51/
> #52 run a STALE bridge whose `/mt5/snapshots/deals` still refuses live accounts (`account_not_demo`); their
> history is unreadable at source until their bridges are updated to the version already on #46/#50 (Sponsor-gated
> MT5-host action — reported, not changed). #50 genuinely holds 0 trades (truthful N/A). Equity/balance aggregate
> ($2,831.07) + FX (BoE 1.3313, eff 2026-10-27) verified truthful. Marker: `DASHBOARD_TRADE_HISTORY_ROOT_CAUSE_FIXED`.

> **2026-10-29 — Copy Trading execution-OFF production closure COMPLETE.** Canonical main
> `193348f529e5865e9034b70d7d458b961d2800cf` is deployed to the backend; account #50's reviewed
> `ensure_symbol_visible` bridge capability is deployed only to its account-scoped bridge and made
> `XAUUSD.std` visible after the dry-run identity gate. `trade_copier.0007` was already applied; unrelated
> pending `broker_public`/`signal_intake` migrations were detected and deliberately not applied. Fresh rollback
> image plus gzip-verified/SHA-256 database dump captured. Catalogues for #46/#48/#49/#50/#51/#52 were refreshed
> one account at a time; all 30 ordered mapping directions were reconciled with SAFE-EXACT-only persistence
> (636 approved discovery rows total). The sole execution-authority map remains verified `46→48`; Pepperstone
> and ambiguous/materially different mappings remain blocked. SHADOW canary and Dashboard/FX/Withdrawal
> Intelligence regression probes passed. All seven copier flags OFF; `ExecutionJob=190447`, `Trade=2277`,
> open trades=0, `PLACE_ORDER_SHADOW=0`, 7 SHADOW replications and 0 execution-linked replications.
> Marker: `COPY_TRADING_EXECUTION_OFF_PRODUCTION_READY`.

> Update this file **whenever** project state changes. This is a current-state
> snapshot; deeper operational detail lives in `docs/RUNBOOK.md` and the handoff
> docs.

> **2026-10-29 — Copy Trading UI truthfulness (DARK PR, repo-only; ADR-0064).** Closes two "could-mislead"
> gaps an independent audit found in the read-only Copy Trading UI. (1) Execution-OFF status/banner were a
> hardcoded constant; now DERIVED LIVE from the execute flags via `trade_copier.flags.execution_status()` /
> `execution_banner()` — OFF-state output byte-identical ("SHADOW — EXECUTION OFF" / "Observation mode"), but
> it switches to "DEMO EXECUTION ARMED" the instant the producer is armed, so the UI can never assert
> "EXECUTION OFF" over live DEMO orders. (2) The monitoring overview showed follower sizing with no validity
> signal; it now carries the SAME fail-closed per-follower readiness as the config page
> (`follower_config_readiness`, shared), and the component renders "⚠ Not execution-ready — &lt;reason&gt;"
> (e.g. 0.01 below a 1.0 `volume_min`). Additive; no model/field/migration/flag/execution change. Backend 74
> trade_copier UI tests green (incl. an adversarial armed-DEMO guard); frontend `CopyTradingContent` 10/10 +
> eslint + build green. Not merged; auto-merge OFF; production untouched; execution OFF.

> **2026-10-29 — Account-scoped, execution-free symbol visibility (DARK PR, repo-only; ADR-0063).** Adds a
> narrow administrative capability to reveal ONE Market Watch symbol on ONE account's OWN identity-verified
> terminal, so a later catalogue sync can capture it — unblocking account #50's `XAUUSD.std` (present,
> `trade_mode=FULL`, but `visible=false` on a headless terminal with no GUI and, until now, no supported
> execution-free Show path). Bridge op `ensure_symbol_visible` + authenticated `POST /mt5/ensure-symbol-visible`
> (single symbol; attach-only; proves the postcondition; always detaches) and a governed
> `manage.py ensure_symbol_visible --account --symbol [--commit]` (dry-run default; resolves only the account's
> OWN bridge; identity firewall before+after; fail-closed; secret-free audit). Shares NO code with any order
> path; creates no `ExecutionJob`/order/trade; works while all copier flags are OFF (negative-control test).
> 23 new focused tests + 130 existing bridge/order-safety tests green; `manage.py check` clean; no
> `execution`/`trade_copier` migration; secret scan clean. Not merged; auto-merge OFF; production untouched;
> execution OFF. Live use requires a separate Sponsor GO (`docs/ENSURE_SYMBOL_VISIBLE_RUNBOOK.md`).

> **2026-10-27 — Copy Trading reviewed-mapping controls (DARK PR, repo-only).** `InstrumentMapping` gains a
> human discovery-approval layer (`review_status`/`reviewed_by`/`reviewed_at`/`review_evidence_ref`/
> `review_note`; migration `trade_copier/0007`) and `refresh_instrument_mappings` gains a governed
> `--safe-exact-only` mode that persists only reviewer-approved SAFE-EXACT candidates. Discovery approval is
> separate from execution authority: approval never sets `classification=VERIFIED`, never writes
> `CopierSymbolMap`, and `InstrumentMapping` is not read by the execution path (ADR-0062). 345 trade_copier
> tests green; migration reverses cleanly on PG15; secret scan clean. Production persistence remains blocked
> pending a separate Sponsor GO; execution OFF. Prior context: Phase A persisted the five BrokerInstrument
> catalogues (execution OFF); the Phase-B STOP that prompted this change was accepted as correct.

> **⚠ TRUTH CORRECTION (2026-08-05) — broker-login validation.** Some entries below (notably the
> 2026-08-02 *"Broker Login Validation Primitive: HOST CERTIFICATION COMPLETE — production-ready"* line)
> read as if a **live** broker login was certified. It was **not**: only the **credential-free** validation
> path is host-certified; **no live credentialed `VALIDATE_LOGIN` has ever succeeded** (prod DB: 0
> `HEALTHY`/`demo_ok`; every live attempt failed with `login_timeout`/`validation_runner_unavailable`). The
> `demo_ok`/`HEALTHY` success appears only in **mocked** tests. Historical entries are retained as written;
> for the corrected, authoritative wording see **`docs/VALIDATION_TRUTH_CORRECTION.md`**.

## Execution workstream log

- **2026-10-26 — WITHDRAWAL INTELLIGENCE AUTO-REFRESH reconciled onto main (DARK, repository-only, PR).**
  Production ran an untracked hotfix (`ee0697a` *"fix: refresh withdrawal intelligence automatically"*) that was
  not on main; a Copy Trading deploy correctly stopped on the divergence. This PR brings the hotfix's INTENT onto
  current main: a 15s visibility-gated auto-refresh poll for the Withdrawal Intelligence section, panel and history,
  with load-once stale protection (a transient poll failure after the first successful load no longer hides the card;
  a null history fetch keeps the prior history; the section stays `scope`-keyed so a stale earlier-scope response is
  discarded) and interval cleanup on unmount. The semantic reconciliation additionally restored a mounted-guard on
  `WithdrawalsPanel`/`WithdrawalsHistory` (the production hotfix had dropped Panel's unmount guard) so no state update
  occurs after unmount. #575 WI UX, #580 dashboard account scoping and the Copy Trading navigation are preserved. No
  backend/API/schema change. 39 focused frontend tests green; build + parity + eslint green. Not merged; auto-merge
  OFF; production untouched.

- **2026-10-24 — EVIDENCE FACTUALITY LINTER (D; DARK/repository-only).** Added an
  authoring-time verifier that checks a manifest against immutable bytes at its
  recorded Git commit: artefact existence, SHA-256 values, tracked-file count,
  saved unittest count/PASS output, commit ancestry, safe repository-relative
  paths, and optional clean handoff tree. Manifest commands remain inert data and
  are never executed. Focused tests 5/5 and `make governance-check` passed. No
  application, production, MT5, broker, credential, deployment, or Notion access.

- **2026-10-23 - WV1 RUNTIME-ROLE (F-8) PRODUCTION-PREP — Stage-8 (DARK, CHANGES REQUIRED).** Interim
  `ACCEPT_TRUSTED_MIGRATION_IDENTITY` (conditional, expires before GA; Option D′ = required stronger target) +
  production-prep executed read-only/disposable: fresh encrypted recovery point **certified** (off-host NAS,
  pg15 exact parity, verify PASSED, restore-certified), read-only production manifest **reviewed** (272 objects,
  2 protected; digest recorded), migrations 0011→0022 **rehearsed** on the restored copy, runtime-role separation
  + rollback **proven**. **Blocker:** pgAudit **unavailable** in prod → audit control for evidence
  TRUNCATE/DROP/DELETE unmet; a tested alternative (`log_statement='mod'` + bootstrap SECDEF `sql_drop` event
  trigger) is designed, pending a bounded canary. Production cutover **NO-GO**. Evidence:
  `docs/WV1_RUNTIME_ROLE_STAGE8_RETURN_2026-10-23.md` (+ decision/plan docs + ADR-0054 amendment, PR #557).
- **2026-10-20 - MT5 MASTER/FOLLOWER COPIER — backend foundation (PR #528, DARK, merge-gated).** New
  `trade_copier` app (ADR-0051; packet `GUVFX_MT5_LIVE_MASTER_FOLLOWER_COPY_TRADING`). **PR A** master
  observer + append-only event ledger (read-only; durable `MasterObservationPoll`/`MasterPositionSnapshot`
  incl. sl/tp, `MasterEvent` diff ledger; reuses the snapshot identity firewall, fail-closed, first-poll
  baseline-only) + one additive read-only bridge field (`fetch_positions` now returns sl/tp/time/identifier).
  **PR B** follower config (`CopierFollower` + audit, `CopierSymbolMap`, `CopierReplication`) + a replication
  **intent** engine that records what it would copy (sizing modes FIXED/MULTIPLIER/BALANCE/RISK with
  broker min/step/max; SL/TP translation; verified-only cross-broker symbols; idempotent per
  `(master_event, follower)`; cross-user/self-follow rejected) and creates **ZERO ExecutionJobs**.
  Everything DARK behind default-OFF flags (`COPIER_ENABLED`/`COPIER_OBSERVER_ENABLED`/`COPIER_REPLICATION_ENABLED`);
  no `order_send`; execution LIVE wall + demo-only close/modify handlers untouched; LIVE follower execution
  NOT authorized (RED). Tests: `trade_copier` 64 green; full backend regression **Ran 6188 OK (skipped=1)**.
  **Activation GO/NO-GO: NO-GO.** No prod deploy/migration. Remaining: B-exec (gated DEMO ExecutionJob
  creation), PR C (Copy Trading UX), PR D (cross-broker cert + demo rehearsal). See
  `docs/MT5_COPIER_DAY1_CAPABILITY_MAP.md`.
- **2026-10-20 - WV1 BOARD-DEMO CRITICAL PATH — DELIVERED (P0, all DARK; main `2d6c3f1a`).** Withdrawal Intelligence
  is now a FUNCTIONING, VISIBLE demonstration (verified live on an isolated demo DB; screenshots in
  `docs/wv1_demo_evidence/`). Four DARK PRs: **#530** certified TradersWay external-withdrawal parser (`0f2b4730`);
  **#531** owner-attributed, account-optional Withdrawal schema + correlation (ADR-0050, migration **0016**;
  `983561ab`); **#532** owner-scoped member API + "Account unresolved" UI + public-aggregation guard (`ece05793`);
  **#533** board-demo env — labelled synthetic seed + demo-visible flag + additive env CORS/CSRF + JWT-cookie config
  + runbook + report (`2d6c3f1a`). §2 genuine evidence certified read-only (authenticated pilot pair, 33m01s,
  **owner-29 / account-UNRESOLVED**; nothing exfiltrated). The genuine owner-attributed/account-UNRESOLVED withdrawal
  flows parser→correlation→owner-scoped API→UI and renders under a DEMONSTRATION banner. 672/672 backend; FE build
  green; each PR adversarially reviewed (confirmed defects fixed incl. a HIGH correlation double-count). **Production
  unchanged** (schema 0010; all flags OFF; member API 404; settings.py byte-identical with env unset). Report:
  `docs/GUVFX_WV1_FRIDAY_BOARD_DEMO_REPORT.md`; runbook: `docs/WV1_BOARD_DEMO_RUNBOOK.md`. Human gates (unchanged):
  prod migration NO-GO (off-host DB-recovery), production certification needs a genuine Sponsor-initiated withdrawal
  (GuvFX never initiates/confirms/cancels). NOTE: this supersedes the customer-pilot "blocked on raw RFC822" line —
  the genuine evidence WAS present in the prod evidence store and the parser is certified against it (RULE-11).

- **2026-10-20 - BROKER INTELLIGENCE CUSTOMER PILOT COMPLETION (P0, DARK; main `8125770f`).** Seven coherent DARK
  squash-merges on baseline `6554290`: #522 public INSUFFICIENT_DATA leak fix + anon throttle (§6a, `dc6e43f`); #523
  minority k-anon + participation-consent (§6b, `1883e76`); #524 multi-mailbox OAuth + PG concurrency proof (§3,
  `4365724`); #525 account-level broker-email contact API + EN/JA Withdrawal Monitoring UI (§4, `5b20983`); #526
  contact-scoped attribution (§5, `fa0f15f`); #527 routing-evidence requirement (§2, `8125770f`). All flags default
  OFF (404/no-op/byte-identical); no prod migration applied, no activation, no publication, no financial/trading
  action. Adversarial review on every substantive PR fixed real defects pre-merge (a HIGH cross-user identity
  takeover in #525; a cosmetic-suppression privacy defect in #523). Backend `broker_intelligence` 594 +
  `broker_public` 22 green. **Genuine TradersWay external-withdrawal pilot certification is BLOCKED on the raw genuine
  RFC822 (not in repo; not fabricated)** — see `docs/GUVFX_BROKER_INTELLIGENCE_CUSTOMER_PILOT_REPORT.md`. **Activation
  GO/NO-GO: NO-GO** (gated on genuine certified data + consent/scoring governance + migration-first deploy).

- **2026-10-14 - DB RECOVERY FOUNDATION REPOSITORY CLOSEOUT (PR #498, DARK; merge-gated).** PD accepted
  through `c2ebfa1` (93/93) + authorized a governed squash merge on gate-pass. One final shutdown-status
  correction: `pg_ctl status` returns 0=running, **3=stopped**, **4=inaccessible/unspecified**,
  other=error — the cleanup previously treated ANY non-zero as "stopped", so an exit 4/error could permit
  deleting a possibly-live/unknown cluster. **Fix:** delete ONLY on a positive exit `3`; 0 and any other
  code refuse + preserve (data dir/stamp/state) + non-zero + safe retry. Shared `rec_pg_confirmed_stopped`
  (lib.sh) + `eph_pg_confirmed_stopped` (eph_tracking.sh), applied in `eph_safe_remove_root`, setup
  `--down`, and `cleanup_up`. Tests A(0)→refuse, B/E(3)→permit+retry, C(4)→refuse, D(error)→refuse,
  F main unchanged; provisioner test 19 = `--down` refuses on status 4. **Re-certified 97/97** (64
  recovery + 20 provisioner + 13 cleanup). Adversarial review ran. `certify.sh`/`lib.sh` backup/verify/
  restore/audit UNCHANGED. PR #499 (CI deflake) independent, A–E committed. **MERGE authorized on gate-pass
  (auto-merge OFF).** **Activation GO/NO-GO: NO-GO.** No prod/shared-cluster change.

- **2026-10-14 - DB RECOVERY FOUNDATION FINAL CERTIFICATION (PR #498, DARK, HOLD).** PD accepted through
  `915a872` (89/89); two bounded TEST-HARNESS fixes. **MEDIUM-A (non-vacuous):** the self-test hook did
  `up ... || true`, so a silent startup failure could let `certify_cleanup.sh` pass cleanup for a
  postmaster that never ran → the hook now REQUIRES a confirmed-RUNNING postmaster (pg_ctl status +
  sysid==offline) and records `running=1`+sysid; `certify_cleanup.sh` gates on that evidence and adds a
  negative (forced start-failure → `running=0`). **MEDIUM-B (cert cleanup safety):** `certify_cleanup.sh`'s
  own EXIT trap raw-`rm`'d after an unverified stop → new shared `eph_safe_remove_root` (stop + verify
  `pg_ctl status` before rm; leave + non-zero on unconfirmed shutdown) is used by the trap and tested
  (failed-shutdown preserves the dir; safe retry removes it). **Re-certified 93/93** (64 recovery + 18
  provisioner + 11 cleanup). Focused adversarial review ran. `certify.sh`/`lib.sh`/backup/verify/restore/
  audit/`setup_isolated_cluster.sh` UNCHANGED. **Activation GO/NO-GO: NO-GO.** No prod/shared-cluster change.

- **2026-10-14 - DB RECOVERY FOUNDATION R3 CLOSEOUT (PR #498, DARK, HOLD).** PD accepted the R3
  architecture (head `3bafb6d`, 80/80); two bounded harness-safety MEDIUMs. **MEDIUM-A:** the provisioner
  test harness tracked ephemeral roots in a shell var set inside a `$(mktroot)` **subshell**, so the
  cleanup trap saw nothing on an abnormal exit → fixed with a file-based shared helper
  (`tests/eph_tracking.sh`, established+exported in the PARENT at source time); new
  `tests/certify_cleanup.sh` (7) proves — end-to-end against the real harness — tracking survives the subshell and
  the trap cleans an abnormal exit (main + unrelated dirs untouched). **MEDIUM-B:** `--down` did
  `pg_ctl stop || true` then unconditional `rm -rf` → now **verifies the postmaster stopped before any
  rm**, else refuses + preserves data dir/stamp/state + exits non-zero (same protection in the
  failed-setup cleanup); new provisioner tests 17/18 (stop-failure via a shim → refuse+preserve; real
  retry succeeds). **Re-certified 93/93** (64 recovery + 18 provisioner + 11 cleanup). Focused adversarial
  review ran. `certify.sh`/`lib.sh`/backup/verify/restore/audit UNCHANGED. **Activation GO/NO-GO: NO-GO.**
  No prod/shared-cluster change.

- **2026-10-14 - DB RECOVERY FOUNDATION R3 CORRECTION (PR #498, DARK, HOLD).** PD accepted R2; one
  remaining HIGH on the privileged provisioning/teardown script. **Fix:** `tests/setup_isolated_cluster.sh`
  now `initdb`s its OWN dedicated ephemeral cluster (private data dir/socket, no TCP) instead of doing
  privileged DDL against a shared cluster — disposability is intrinsic (fresh `system_identifier`), the
  only CREATE ROLE/DB run inside that cluster, and `--down` stops + removes ONLY the files it created
  (ownership-stamp + offline `pg_controldata` sysid gated). `GUVFX_RECOVERY_PRODUCTION_CLUSTER_ID` is
  MANDATORY on setup AND teardown; libpq/PGSERVICE neutralised; failed setup cleans up only its own
  paths; a placeholder prod id authorizes nothing. New `tests/certify_provisioner.sh` (16 cases) proves
  the trust boundary; recovery `certify.sh` (64) still passes on the ephemeral cluster. **Re-certified
  80/80** (64 recovery + 16 provisioner). Focused adversarial review ran. Milestones:
  `TOOLING_CERTIFIED_IN_TESTS` + `PRIVILEGED_PROVISIONING_CERTIFIED` + `RECOVERY_DESIGN_CERTIFIED` PASS;
  `PRODUCTION_BACKUP_ACTIVE` / `PRODUCTION_RECOVERY_VERIFIED` / `T1_PRODUCTION_DARK_DEPLOYMENT_READY`
  BLOCKED. Local PG 17 synthetic only. **Activation GO/NO-GO: NO-GO.** No prod/shared-cluster change.

- **2026-10-14 - DB RECOVERY FOUNDATION R2 CORRECTIONS (PR #498, DARK, HOLD).** PD accepted R1; raised
  2 HIGH + 2 MEDIUM + §6, all fixed + re-certified **64/64** (least-privilege role). **HIGH-1** the
  certification harness can no longer manufacture its own isolation: independent attestation
  (`tests/attest_isolated.sh`) runs before any mutation (mandatory prod denylist; operator-attested id ==
  live sysid, never derived; pre-existing marker it did NOT create; non-superuser role; loopback-only),
  provisioned out-of-band by `tests/setup_isolated_cluster.sh`; harness runs as the non-superuser role;
  cleanup drops only owned DBs. **HIGH-2** per-DATABASE restore-target authorization
  (`rec_require_authorized_target_db`: exact allowlist + current_database==PGDATABASE + non-admin/non-prod
  + non-superuser owner), re-asserted before the atomic restore — cluster isolation alone is not
  sufficient. **MEDIUM-1** encrypted verify STREAMS `gpg|pg_restore --list` (archive-format, not just
  decryptability). **MEDIUM-2** `--gate` inventory-only vs `--gate-usable` (mandatory integrity, fail
  closed on corruption); runbook requires `--gate-usable`. **§6** capacity = conservative ESTIMATE +
  enforceable `ulimit -f` ceiling (ENOSPC-safe, no incomplete artifact certified); writer-between-
  preflight-and-execute detected. Renewed adversarial review ran (Workflow). Milestones distinguished:
  `TOOLING_CERTIFIED_IN_TESTS` + `RECOVERY_DESIGN_CERTIFIED` PASS; `PRODUCTION_BACKUP_ACTIVE` /
  `PRODUCTION_RECOVERY_VERIFIED` / `T1_PRODUCTION_DARK_DEPLOYMENT_READY` BLOCKED. Local PG 17 synthetic
  only (PG 15/Linux parity = Sponsor follow-up). **Activation GO/NO-GO: NO-GO.** No prod change.

- **2026-10-14 - DB RECOVERY FOUNDATION R1 CORRECTIONS (PR #498, DARK, HOLD).** PD accepted the
  architecture; raised 4 HIGH + 2 MEDIUM, all fixed + re-certified **41/41**. **HIGH-1/4** authoritative
  target identity = live `system_identifier` vs operator-attested isolated cluster (a class label can no
  longer permit a production mutation; harness requires `GUVFX_RECOVERY_ATTEST_ISOLATED=1`). **HIGH-2**
  clean-target restore: verified-EMPTY only, `--force`/`--clean` removed. **HIGH-3** backup STREAMS
  `pg_dump|gpg` (no plaintext on disk) → temp → integrity → atomic finalize → metadata-last. **MEDIUM-1**
  audit `--verify-integrity --gate` (presence ≠ integrity). **MEDIUM-2** conservative capacity + reserved
  free floor. Renewed adversarial review pending/clean. Milestones distinguished: `TOOLING_CERTIFIED_IN_TESTS`
  + `RECOVERY_DESIGN_CERTIFIED` PASS; `PRODUCTION_BACKUP_ACTIVE` / `PRODUCTION_RECOVERY_VERIFIED` /
  `T1_PRODUCTION_DARK_DEPLOYMENT_READY` BLOCKED. Certified local PG 17 only (PG 15/Linux parity = Sponsor
  follow-up; Docker unavailable here). **Activation GO/NO-GO: NO-GO.** No prod change.

- **2026-10-14 - PRODUCTION DATABASE RECOVERY FOUNDATION — ENGINEERING + DESIGN (DARK; NO prod change).**
  `T1_SOURCE_AWARE_IDENTITY_MERGED` + `T1_TELEGRAM_CATCHUP_MERGED` (PR #497 squash `ac4f6b4`) +
  `T1_ENGINEERING_CERTIFIED_IN_TESTS`; `T1_PRODUCTION_DEPLOYMENT_NOT_AUTHORIZED`.
  **`DATABASE_RECOVERY_FOUNDATION_IN_PROGRESS`.** Addresses the remaining HIGH-2 blocker.
  - **Gate A (read-only, verified 2026-10-14):** PostgreSQL 15.15 single OVH VPS; DB `guvfx` = 2835 MB
    (**core_auditevent 2237 MB / 79%** — bulk is audit/health telemetry; financial/trading tables tiny).
    **No PITR** (`archive_mode=off`), **no automated backup** (only 104 ad-hoc `pg_dump` ~1.7 GB on-host),
    `data_checksums=off`; durability on (fsync/full_page_writes/synchronous_commit). **P0 risk: root FS
    96% full (9.2 GB free)** — DB + all backups share one FS; no off-host storage.
  - **Design (Gates B–D, G, I):** RPO/RTO per scenario (host/storage-loss + full DR declared BLOCKED;
    zero-data-loss NOT asserted). Recommended = encrypted logical backups + **off-host** replication +
    forward-fix/migration-reverse as routine rollback (never a full rewind) + OVH snapshots for host-loss
    DR; PITR only if a sub-hour RPO is required. `docs/DB_RECOVERY_FOUNDATION.md`.
  - **DARK tooling (Gate E):** `ops/recovery/` (backup/verify/restore/audit) — dry-run default, fail-closed,
    never targets production. **Isolated certification (Gate F/H): 41/41 PASS** (backup→verify→restore→
    reconcile incl. encrypted + referential integrity + immutable-audit md5 + fail-closed matrix);
    evidence `ops/recovery/tests/CERTIFICATION_EVIDENCE.txt`.
  - **Milestones:** `ENGINEERING_READY` PASS, `RECOVERY_DESIGN_CERTIFIED` PASS, `PRODUCTION_BACKUP_ACTIVE`
    **BLOCKED**, `PRODUCTION_RESTORE_TESTED` **BLOCKED** (synthetic only), `T1_PRODUCTION_DARK_DEPLOYMENT_READY`
    **BLOCKED**. **GO/NO-GO for activation: NO-GO** (no off-host backup; FS 96%). All DARK; no prod backup/
    restore/PITR/config change performed.

- **2026-10-14 - T1 TELEGRAM CATCH-UP COMPLETENESS — R2 CORRECTIONS (PR #497 — MERGED to main `ac4f6b4`, DARK).**
  PD accepted the R1 architecture and raised 3 findings; all fixed on the same PR, plus 3 confirmed by a renewed
  8-dimension adversarial review (then re-verified, all resolved, no regressions). Still DARK — no deploy/migration/
  Telegram change/watermark reset; flag OFF.
  - **HIGH — checkpoint skipped an earlier unaccounted message.** The R1 genuine-only guard still let a LATER genuine
    id advance the checkpoint PAST an earlier non-genuine/ignored id (→ silent loss once re-armed). Fix: the durable
    checkpoint is now the highest SAFELY-ACCOUNTED boundary — it never advances to/past the pass's EARLIEST
    unaccounted retrieval (`res.unaccounted_floor`); a later genuine id can't mask an earlier unaccounted one. New
    `retrieval_position` / `durably_complete` observability; may still cross legitimate numbering gaps.
  - **MEDIUM — FloodWait rate-limit compliance.** `_floodwait` now honours the FULL server-requested wait and
    REJECTS (fail-closed → INCOMPLETE) any wait exceeding the permitted single-wait or the deadline — never
    shortens-and-retries early.
  - **§6 — production checkpoint-init safety.** Corrected migration 0012's unsupported "uncontaminated watermark"
    assertion; added read-only `reconcile_catchup_checkpoint` (fail-closed `--gate`, `--json`) as the mandatory
    pre-deploy reconciliation gate (DB evidence can't prove historical completeness — Telegram ids non-contiguous).
  - **Renewed adversarial review → 3 confirmed fixed + re-verified:** (1, MEDIUM) `SignalUpdate` crash double-create →
    `_record_update` now idempotent per `(provider, chat, message, edited)`; concurrent-race unique constraint is a
    KNOWN_ISSUES follow-up (DARK consumer). (2, LOW) `--gate` fail-open on empty match → fails closed. (3, LOW)
    genuineness proxy counted chat-refusal rows → uses `non_genuine=False` post-0011. One rejected (unreachable).
  - Tests: catch-up matrix 48→64 (Scenarios A–E, FloodWait R2, reconciliation gate, adversarial-fix regressions).
    Full backend suite **OK**. PR #497 DARK, auto-merge OFF; readiness still **NO-GO** (HIGH-2 DB recovery, Sponsor).

- **2026-10-14 - T1 TELEGRAM CATCH-UP COMPLETENESS — HARDENED + R1 CORRECTIONS (PR #497, DARK, auto-merge OFF).**
  Resolves the readiness **HIGH-1 code** blocker: `WayondListener.catch_up` is now bounded, resumable and
  observable. No deploy, no migration applied to prod, no Telegram change, no watermark reset; flag OFF.
  - **Pagination beyond 200 (no abandonment)** + an explicit per-provider status `COMPLETE` / `INCOMPLETE_CEILING`
    / `INCOMPLETE_ERROR` (never a false COMPLETE); bounded page size/count, wall-clock budget, and deadline-aware
    flood-wait.
  - **Durable resume CHECKPOINT** `catchup_checkpoint_message_id` (migration **0012**, backfilled from the watermark
    → first-deploy behaviour unchanged, DARK), distinct from the contaminable watermark (telethon.sync dispatches
    live events during the synchronous pass, which can advance the watermark). The checkpoint advances ONLY past
    GENUINE acquisitions, monotonically. `onboard_provider --reset-watermark` + the admin chat-lock key off the
    checkpoint; reset clears both.
  - **Renewed adversarial review (8 dimensions → adversarial verify): 4 confirmed defects fixed + re-verified** —
    (A, triple-confirmed) checkpoint must not advance past non-genuine `DROPPED_NOT_ARMED` rows (else a paused→armed
    provider loses an in-window signal); (B) a live-handler acquisition during the pass was mis-counted new; (C)
    flood-wait sleeps were not deadline-aware; (D) shared-chat providers could double-run. Both rejected findings
    were unreachable in production.
  - Tests: 48-case catch-up matrix (persisted-state crash/concurrency, bounded resources, completeness reporting,
    adversarial regressions 45–48) + migration 0012 backfill test. Full backend suite **5850 OK (skipped=1)**.
    Branch merged `main` (#496). Runbook + readiness updated (migration path now `0009→0010→0011→0012`; HIGH-1 code
    blocker resolved; §catch-up operational contract added).
  - **Overall DARK-deployment readiness still NO-GO:** HIGH-2 (production DB recovery — no PITR/auto-backup) remains
    BLOCKED (separate Sponsor dependency). PR #497 DARK, auto-merge OFF, no merge without PD acceptance.

- **2026-10-13 - T1 SOURCE-AWARE IDENTITY — MERGED + DARK-DEPLOYMENT READINESS ASSESSED. `T1_PRODUCTION_DEPLOYMENT_NOT_AUTHORIZED`.**
  Current authoritative T1 state (supersedes the "MERGE HOLD" wording in the historical entries below, which are
  preserved as engineering evidence):
  - `T1_IMPLEMENTATION_COMPLETE` ✓ · `T1_CERTIFIED_IN_TESTS` ✓ (full backend 5801 OK) · `T1_MERGED` ✓
    (PR #495 squash-merged to `main` `48db801`; CI 10/10; PD merge authorization).
  - **NOT deployed to production.** Host `/home/ubuntu/guvfx-app` is still at `a474f79` (pre-T1); prod `signal_intake`
    migrations are at `0009` (0010/0011 pending); `SIGNAL_INTAKE_CHAT_AWARE_DOWNSTREAM_ENABLED` is OFF.
  - **DARK-deployment readiness (read-only inspection + isolated rehearsal; R1 corrections):** **NO-GO / BLOCKED.**
    Mixed-version is UNSAFE (`non_genuine` + approval `chat_id` are NOT NULL, no DB default), so deploy needs a
    controlled maintenance window (stop listener → migrate → recreate backend+listener, flag stays OFF); migration
    rehearsed at prod scale (~0.84 s; 857 backfilled / 6 blank / 121 `DROPPED_NOT_ARMED`→`non_genuine`). **Two HIGH
    blockers (PD R1):** (1) `T1_TELEGRAM_CATCHUP_COMPLETENESS` — `catch_up` abandons a backlog > 200 and drops
    >600 s-aged signals to STALE (bounded runtime code correction required); (2) `T1_DATABASE_RECOVERY` — no
    PITR/auto-backup (only a last-resort full dump; prerequisite dump unauthorized). Reversal is bounded
    (`REVERSIBLE_WITH_EXISTING_DATA` now, 0/0 conflicts; fails once coexistence forms). Listener recreation contract
    + writer isolation (listener is the sole writer) certified. Runbook + full matrix:
    `docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md`, `docs/T1_PRODUCTION_DARK_DEPLOYMENT_READINESS.md`. Index-name
    drift confirmed **harmless** to the deploy.
  - **Separately gated, NOT advanced:** `T1_PRODUCTION_DARK_DEPLOYMENT`, `T1_LIVE_SOURCE_VERIFICATION`,
    `T1_TELEGRAM_SOURCE_CUTOVER`, `T1_PRODUCTION_CERTIFICATION`. Next = PD issues a separate production DARK
    deployment packet.

- **2026-10-13 - T1 R2 CORRECTIONS (PR #495, DARK, MERGE HOLD pending Programme Director re-acceptance).**
  PD accepted R1 and raised R2: two more identity-safety gaps + a migration rollback-test enhancement; all fixed on
  the same PR, plus one MEDIUM from a renewed R2 adversarial certification. Still DARK — no deploy, switch, watermark
  reset, listener restart, or trading-authority change.
  - **HIGH-A non-armed acquisition poisoning** → generalised the partition flag `chat_identity_refused` →
    **`non_genuine`** (True for a chat-refusal OR a `DROPPED_NOT_ARMED`). A disabled-source drop now lives in its own
    partition, so a re-armed genuine same-id message is an independent genuine acquisition; migration `0011`
    backfills historical `DROPPED_NOT_ARMED` rows. Tests 53 (PAUSED→DROP→REARM→FRESH→REPLAY) / 54.
  - **HIGH-B blank-chat command cross-channel** → `provider_commands_engine.resolve_target_plan` is now always
    chat-scoped and **fails closed** on a blank/unresolved `command.chat_id` (`unresolved_chat_identity` → REJECTED,
    no job). `R2CommandChatIsolationTests` (7 cases incl. downstream-flag end-to-end). Engine remains DARK.
  - **MEDIUM historical rollback coverage** → `MigrationExecutor` test now uses populated relationships (association
    + content preserved across forward→rollback→reapply) + a documented cross-channel rollback-limit test.
  - **R2 cert MEDIUM (lifecycle sweep)** → the edit/amendment path bypassed the acquisition staleness window (a STALE
    signal could be resurrected into a fresh approval via an edit). Fixed: the amendment re-applies
    `acquisition_window_seconds` alongside parser-expiry (tests 55 / 56). Hypotheses A–D held (no findings).
  - Commit `c0c9e9c`. Full backend suite **5801 OK (skipped=1)**. CI re-runs on push; auto-merge OFF; awaiting PD re-acceptance.

- **2026-10-13 - T1 R1 CORRECTIONS (PR #495, DARK, MERGE HOLD pending Programme Director re-acceptance).**
  PD engineering review of PR #495 (CI 10/10) returned 3 HIGH + 2 AMBER; all corrected on the same PR, plus 2
  MEDIUM from a renewed 8-dimension adversarial review (both closed). Still DARK — no deploy, no channel switch, no
  watermark reset, no listener restart, no trading-flag/authority change.
  - **HIGH-1 fail-open trust boundary** → `_chat_identity_refusal` refuses an ARMED provider with no configured chat
    (`provider_chat_unconfigured`); non-armed states DROP via the arm gate. Config-drift covered. The edit/amendment
    path is also arm-gated now (renewed-review finding — a paused provider's edit can no longer surface an approval).
  - **HIGH-2 quarantine-id poisoning across cutover** → `AcquiredMessage.chat_identity_refused` (migration 0011)
    partitions the unique key `(provider, chat_id, message_id, chat_identity_refused)`, so a refusal row and a later
    genuine row coexist; a pre-cutover refusal can never suppress a genuine post-cutover message. Immutable evidence,
    never promoted, refusals idempotent.
  - **HIGH-3 downstream plan collisions** → `execution/signal_planning` carries `approval.chat_id` behind
    `SIGNAL_INTAKE_CHAT_AWARE_DOWNSTREAM_ENABLED` (default OFF = byte-identical; ON = distinct channels distinct, no
    new orders/authority).
  - **AMBER-1 historical migration** → 0010 backfill is now EVIDENCE-BASED (linked `AcquiredMessage.chat_id`, never
    mutable provider metadata; unresolved left `''`; ledgers never mutated); certified by a populated
    `MigrationExecutor` test over 0009→0010→0011 incl. rollback.
  - **AMBER-2 cutover contradiction** → resolved: ONE continuous, repurposed provider (ownership/watermark/rollback
    documented in `docs/T1_SOURCE_AWARE_IDENTITY.md`).
  - **Renewed-review MEDIUM** → admin `telegram_chat_id` edit bypassed the watermark guard → locked in
    `SignalProviderAdmin` once a watermark exists (forces the guarded `onboard_provider --reset-watermark` path).
  - Tests: +19 (matrix, downstream flag off/on, historical migration, admin guard). **Full backend suite 5789 OK
    (skipped=1).** Commit `0db228d`. CI re-runs on push; auto-merge OFF; awaiting PD re-acceptance before merge.

- **2026-10-13 - T1 SOURCE-AWARE TELEGRAM MESSAGE IDENTITY & DEDUP (PR #495, DARK, not deployed).**
  Fixed the structural defect where the acquisition ledger keyed on `(provider, message_id)` and the approval on
  `(source, message_id)` — but Telegram `message_id` is **chat-scoped**, so after a future channel switch a new-chat
  message would collide with a historical old-chat message of the same id and be silently lost (dedup) / fail to
  create an approval. Canonical identity is now **`(provider/source, chat_id, message_id)`**.
  - **models**: uniqueness → `(provider, chat_id, message_id)` on `AcquiredMessage` + `ProviderCommand`;
    `(source, chat_id, message_id)` on `PendingSignalApproval` (new `chat_id` field). `chat_id` already existed as a
    stored non-key column on the first three.
  - **migration 0010**: additive field + deterministic, non-destructive backfill (chat from the linked provider;
    `''` where no provider — never fabricated) + the new constraints. The new key is a strict superset of the old,
    so no `AddConstraint` can fail on existing data and no channel switch is needed for validity.
  - **acquisition/services**: chat-scoped dedup/race/reply-link/command-key/amendment/intake dedup; a fail-closed
    chat-identity guard (`chat_identity_mismatch`/`_missing`) inert on live/test paths (never advances the watermark;
    gated on the edit path too).
  - **onboard_provider**: fail-closed guard refusing a chat switch that would strand the chat-blind catch-up
    watermark floor, unless `--reset-watermark` is given (operator cutover control — NOT invoked).
  - **DARK**: execution read-path byte-for-byte unchanged (`chat_id` NOT written into `raw_payload`; no execution code
    reads the new field). Tests: new 46-case matrix; `signal_intake` 206, `execution`+`reliability` 1388, **full
    backend 5770 OK (skipped=1)**. Mandatory 4-reviewer adversarial review: core sound; 1 HIGH (watermark floor) + 1
    LOW (amendment guard) fixed in-PR; 2 LOW migration-governance caveats documented (Amber). Cutover prerequisites
    (watermark reset + repoint `signal_planning` at `approval.chat_id`) in `docs/T1_SOURCE_AWARE_IDENTITY.md` — a
    separate future packet.

- **2026-10-13 - WITHDRAWAL INTELLIGENCE V1 — REMAINING ENGINEERING (4 governed DARK PRs). All sample-independent engineering COMPLETE.**
  Corrected the dependency register against production (read-only): the Gmail mailbox is CONNECTED (OAuth NOT
  outstanding); a MANUAL `BrokerEmailIdentity` binding (TradersWay/acct46/user29 VERIFIED) already exists — what was
  missing was the *reusable* verify/bind capability; no IS6/acct47 identity exists yet; 0 `Withdrawal` rows (parsers
  emit no `EXTERNAL_WITHDRAWAL` yet).
  - **PR1 #487 (`bbec45b`) — identity verification/binding (mig 0009). MERGED + DARK-DEPLOYED + CERTIFIED.** Composed-proof
    verify/bind (connected-mailbox control + GuvFX-account ownership + broker match + same owner + no conflict), never
    auto-verify, TOCTOU-safe under a row lock (certified binding never re-pointed), idempotent CONFIRM, every refusal
    (incl. the API owner-scope short-circuit) writes a durable append-only `BrokerEmailIdentityAudit`. Owner-scoped DARK
    API (`identities/`, `identities/verify/`, flag `BROKER_IDENTITY_VERIFICATION_ENABLED` OFF→404). Adversarial 4-lens
    review: 1 medium (unaudited API refusal) FIXED + re-verified. Prod cert: audit table exists, flag OFF, certified
    TradersWay/46 row intact, containers healthy.
  - **PR2 #488 — Withdrawals UX (no migration). MERGED (DARK).** `withdrawal_history` + `WithdrawalHistoryView`
    (owner-scoped, broker/account selectors, foreign-acct→nothing) + frontend `WithdrawalsHistory` (history list,
    truthful states pending≠failed, UNRESOLVED visible, masked accounts, accurate empty states) + panel unresolved
    count. Flag `BROKER_WITHDRAWAL_UX_ENABLED` OFF→404/self-hide.
  - **PR3 #489 (`224b3e2`) — BrokerProfile↔BrokerServerCatalogue integration + IS6 auth regression (mig 0010). MERGED (DARK).**
    `supported_categories` (declared parser capability; NEITHER pilot declares EXTERNAL_WITHDRAWAL) + `provenance` +
    read-only `reconcile_profile` (catalogue stays authoritative; no competing authority; no servers.dat/MT5) + audited
    `changed_by`. §5 IS6 adversarial auth regression on the REAL verdict path (aligned-DKIM/DMARC, forged authserv-id
    ignored, unaligned reject, phish-domain dropped, cross-user not attributed, ambiguous→UNRESOLVED). Adversarial
    review clean (all 5 points PASS).
  - **PR4 #490 — dual-broker ingestion readiness + §7 classifier architecture (no migration). MERGED (DARK).** Read-only
    `withdrawal_ingest_readiness` command + `docs/WITHDRAWAL_V1_DUAL_BROKER_ACTIVATION.md` (exact activation plan, STOP
    gate); confirmed one-mailbox/one-cursor/one-worker + BOTH parsers register (dual-broker routing already works) +
    fail-closed retention/authenticity + immutable evidence. §7 `external_withdrawal_classifier` ARCHITECTURE (disabled,
    invariants: internal≠external, deposit≠withdrawal, ambiguous→UNKNOWN, uncertified→UNKNOWN; `CERTIFIED_BROKERS` empty;
    NOT wired into any live parser; synthetic fixtures only).
  Tests: full backend suite OK (5683 clean re-run; earlier 3F/15E were flaky concurrency, not these changes); frontend
  suites green. Standing safety intact: LIVE exec/recovery/self-connect OFF, continuous ingestion NOT enabled, no MT5/
  servers.dat change, accounts 25/33/35/36/46/47 preserved, GuvFX never initiates/confirms a transaction.
  **Remaining (NOT engineering):** a Sponsor-initiated GENUINE external withdrawal (IS6/TradersWay) to certify the
  positive classifier (0 withdrawals surface until then); IS6/acct47 identity onboarding (PR-C, separate authz); arming
  continuous ingestion (Sponsor act per the activation runbook). Evidence: `evidence/manifests/GFX-EVD-WV1-PR1-IDENTITY-VERIFICATION.json`.

- **2026-10-12 - BROKER SERVER ENVIRONMENT GOVERNANCE CORRECTION — corrective PR (branch `fix/broker-server-environment-governance`, base `main` @ `3419cc7`). DARK / NOT deployed.**
  Fixes the first-registration environment-poisoning defect: `BrokerServer.environment` was set from the first
  registering account's `account_type` (defaulting demo), so the LIVE server `IS6Technologies-Live`, first touched by a
  demo account, was pinned `demo` for the whole estate and blocked onboarding IS6FX LIVE `51763830`. Correction (all
  additive): new authoritative `BrokerServerCatalogue` + `trading/server_environment.py` resolver (verified-only,
  fail-closed on unknown, **suffixes advisory-only**); `BrokerServer.environment_source` marker; migration `0020` (schema
  + data: normalise env casing, idempotently seed verified pilots IS6/TradersWay — proven up/down/up reversible);
  provisioning rewrite (catalogue-authoritative; a disagreeing existing row fails closed `REQ_SERVER_METADATA_INCONSISTENT`
  and is **never rewritten**; genuinely-new servers fail closed under the DARK `BROKER_SERVER_CATALOGUE_STRICT_ENABLED`
  else legacy auto-create marked `inferred`). Mismatch guard preserved; no shared/verified metadata mutated by onboarding.
  Tests: new `tests_broker_server_governance` (31) OK; full `hosted_workspace`+`trading` regression **1615 OK**. Scope B
  read-only prod reconciliation + Scope C governed correction plan (NOT executed) in `docs/BROKER_SERVER_ENV_GOVERNANCE.md`.
  **Prereq chain:** this PR (DARK) → governed prod correction packet (§C, Sponsor-gated) → onboard `51763830`. Strict
  arming gated on the catalogue first covering the live estate. No prod record modified; no account onboarded.

- **2026-10-09 - WITHDRAWAL V1 / WP3b Gmail ingestion worker + member OAuth connection — MERGED #477 (`bf7f3ed`) + #478 (`b012fbd`) + DARK-DEPLOYED.**
  Current backend image `c9177612f249`; rollback `rollback-preCAPTUREFIX` (`8cfda006dc33`). #478 = fail-closed Gmail
  capture (post-deploy EMAIL_CAPTURE_READY safety sweep caught a silent-drop + cursor-advance → `MessageCaptureError`,
  cursor not advanced; configurable `BROKER_INTELLIGENCE_MAX_RAW_BYTES` default 25 MiB; initial-sync forward-only). Sweep
  CONFIRMED no email-derived financial-action path + no metric pollution. MT5 trade-ingest/node2-order/shadow/validate
  workers NOT recreated (LIVE execution untouched). Prod-verified both deploys: CSRF 200, mailbox routes 401 unauth
  (wired, not 404/500), all DARK flags+creds unset, `run_mailbox_ingest` refuses. Completes the Gmail half of Withdrawal
  Intelligence V1 behind DARK flags; **no model change (no migration); no real consent requested.**
  (a) **Member OAuth connection flow** — new flag `broker_mailbox_connect_enabled` (default OFF → endpoints 404):
  `MailboxConnectView` (Google consent URL; signed, user-bound, 600 s CSRF state; `gmail.readonly` scope only),
  `MailboxCallbackView` (verifies state signature + age + issued-to-THIS-user; exchanges code read-only; stores the
  token ENCRYPTED via `credential_store` — DB holds only an opaque ref; records `ConnectedMailbox`),
  `MailboxRevokeView` (owner-scoped; destroys the credential + marks REVOKED). `gmail_source.fetch_profile` added.
  (b) **Standalone ingestion worker** `mailbox_ingest.ingest_mailbox`/`run_mailbox_ingest` + DARK management command
  `run_mailbox_ingest` (gated by `BROKER_INTELLIGENCE_INGEST_ENABLED`): per-mailbox isolation; cursor advances ONLY
  after a batch is durably ingested (crash-safe, content-hash idempotent); **every `ingest_message` passes
  `owner_user=mailbox.user`** (cross-user attribution firewall vs spoofed To/Delivered-To/X-Original-To).
  **FIX:** the worker now calls `register_default_parsers()` at start-up — the registry is empty at import by design,
  so without it an armed worker would quarantine every message as unparseable (zero events).
  **Adversarial review** (4 lenses, 3 refute-by-default verifiers/finding): 6 confirmed → 4 real defects, ALL FIXED
  (`c2676af`): worker isolation (commit/construction error aborting the pass), callback cursor fast-forward (skipped
  un-ingested mail on re-connect → anchor cursor only on CREATE), cross-user mailbox clash (500 + orphaned credential
  → clean 409 before store), DARK revoke test passing for the wrong reason. No HIGH; firewall/CSRF/readonly/DARK all
  held. **Tests:** `broker_intelligence` 139 (11 in `tests_mailbox`); full backend 5477 pass (1 skipped); no migration.
  Deliverable `docs/GMAIL_INGESTION_CONSENT_READY.md`. **NOT `TRADERSWAY_WITHDRAWAL_PILOT_READY`** — headline gap:
  the TradersWay parser STRUCTURALLY never emits `EXTERNAL_WITHDRAWAL` until a genuine external sample certifies the
  positive classifier, so parsed TradersWay mail classifies UNKNOWN/INTERNAL and yields no `Withdrawal` yet.
- **2026-10-08 - LIVE READ-ONLY MT5 MONITORING (P1, separately governed; Withdrawal V1 stays P0).** Sponsor-approved
  stream to support complete READ-ONLY monitoring of LIVE accounts (balance/equity/positions/floating P&L/deals/
  analytics), independent of LIVE execution. **Phase-1 safety review: SAFE_SEPARATION_PROVEN** (5 audit lenses + 2
  adversarial escalation hunts; `docs/LIVE_READONLY_MONITORING_SAFETY_DESIGN.md`). **IMPLEMENTED on branch
  `feat/live-readonly-monitoring` (`a76ba56`), NOT deployed:** bridge removes the `account_not_demo` refusal from the
  two READ handlers only (`fetch_positions`, `fetch_deals_snapshot`) → flat LIVE returns 200-empty not 400; all three
  read handlers report observed `trade_mode`/identity; **every order/close/modify demo gate byte-for-byte unchanged**.
  Backend firewall `verify_snapshot_identity(require_environment=…)` (additive, default-OFF) verifies invariant-5
  DEMO/LIVE env against observed `trade_mode`, fail-closed on known disagreement, **skipped when trade_mode absent (so
  backend deploys safely BEFORE any bridge redeploy)**; wired into balance/positions/balance-ops + both ingest paths
  (async worker + `SyncNowView` — the latter a review-caught 3rd path). Dashboard: empty-state N/A + "Insufficient
  data"; trading-health account-scoped; "Monitoring only" vs "Status unavailable"; truthful "live positions
  unavailable" relabel + partial-reason tooltip. **Tests green** (86+2615+348+25 backend; frontend build clean; the
  6 frontend vitest failures are a pre-existing local `localStorage` polyfill issue, identical on clean `main`).
  Adversarial diff-review: safety lens PASS, no LIVE-order path; 1 MEDIUM (SyncNowView env gap) FIXED, 2 LOW accepted
  by-design. **GATED: production BRIDGE RESTART is an operational mutation requiring a separate Sponsor safety gate +
  maintenance plan** (prereqs: guarded-attach armed, `MT5_ALLOW_LIVE` unset, per-tenant only; Account 46 flat window).
  Account 46 production cert of live endpoints deferred behind that gate.
- **2026-10-08 - CONSOLIDATED SPONSOR PACKET: TradersWay primary pilot + multi-mailbox email architecture + T1 new channel.**
  - **WP3a (ingestion core) MERGED #467 (`05cb55a`) + DARK-DEPLOYED + CERTIFIED** (image `3c6c677`, mig `0003`):
    parser contract + MailSource + read-only alias→account resolver + `ingest_message` pipeline +
    `BROKER_INTELLIGENCE_INGEST_ENABLED` (OFF). Review 2 LOW fixed pre-PR (parse() sandbox; idempotency DB backstop
    `uniq_brokerevent_evidence` partial-unique index + savepoint recovery). Prod verify: index present, 4 WP2
    immutability triggers intact, flags OFF, CSRF 200. (#466 docs/T1-audit merged too.)
  - **PILOT PIVOT: primary = TradersWay** (reg email `nrfda1111@googlemail.com`, MT5 55442, server TradersWay-Live =
    GuvFX BrokerAccount **id 46**, LIVE, active — NOT 43/44/45). IS6 = secondary (no genuine withdrawal evidence yet).
  - **CRITICAL (packet §7): the genuine TradersWay "confirm your withdrawal request" email (acct 55442, 200 USD, ref
    4112808) was an INTERNAL TRANSFER, not an external withdrawal.** It is now the permanent NEGATIVE regression; its
    confirmation URL/token is sensitive (never clicked/logged/exposed/followed).
  - **WP4 (TradersWay parser #1 + transaction classification + token safety) — BUILT (DARK), in review:** new
    `TransactionCategory` (EXTERNAL_WITHDRAWAL/INTERNAL_TRANSFER/DEPOSIT/UNKNOWN) on `BrokerEvent` (evidential-immutable
    — added to `_IMMUTABLE` AND the DB trigger via mig `0004`); lifecycle vocab += WITHDRAWAL_CONFIRMATION_REQUIRED/
    CONFIRMED; deterministic `TradersWayParser` (no LLM, registered only via `register_default_parsers()` — inert
    until WP3b); `redaction.py` masks URLs/tokens. **CRITICAL DESIGN (after TWO review rounds found the prose
    classifier bypassable — "rather than withdrawn to your bank", "transferred to your wallet", FAQ boilerplate):
    the V1 parser has NO prose→EXTERNAL_WITHDRAWAL path at all** — it emits INTERNAL_TRANSFER (explicit internal
    evidence) or UNKNOWN; the positive external classifier is certified against a GENUINE external-withdrawal sample
    (§9/§11). Structural proof: executable parser code never references EXTERNAL_WITHDRAWAL. Under-claiming safe,
    over-claiming (metric pollution, forbidden §8) impossible. Amount extraction is LABEL-anchored only (no free
    scan → no account-number/fragment mis-grab; currency whitelisted). The internal-transfer email →
    `WITHDRAWAL_CONFIRMATION_REQUIRED` + UNKNOWN + ref `4112808` + NO token in any field. Review rounds: 3 CONFIRMED
    (1 CRIT+1 MED+1 LOW) then 9 CONFIRMED residual (classifier/amount/redaction) — ALL resolved by the structural
    redesign + label-anchored amount + broadened redaction. 68 tests OK (battery of ex-bypass triggers → never
    external); ratchet 2 OK; `check` clean; mig `0004` reversible.
  - **Email architecture design** (multi-mailbox): `docs/WITHDRAWAL_V1_EMAIL_ARCHITECTURE.md` — 3 separate models
    (ConnectedMailbox / BrokerEmailIdentity / BrokerEmailAlias), Gmail OAuth (readonly) plan, six IS6 registration
    emails → only `support@guvfx.com` is a GuvFX user; GuvFX holds ONE IS6 account (id 1) → the six are PENDING/UNBOUND
    identities (attribution UNRESOLVED; `googlemail`≡`gmail` needs provider identity, not string). Pilot mailbox
    `guvfx01@gmail.com`.
  - **WP5 (multi-mailbox foundation) — BUILT (DARK), in review→PR→deploy:** `ConnectedMailbox` (dedup by
    (provider, provider_mailbox_id) → gmail/googlemail can't double-connect; `credential_ref`=pointer, never a token;
    PENDING default), `BrokerEmailIdentity` (nullable account/mailbox/user; PENDING default; unique email+broker),
    identity-aware `resolver` + idempotent dry-run-default backfill (six IS6 emails + TradersWay→acct 46, all PENDING
    user=NULL — never binds a user merely because listed). mig `0005` (no triggers — mutable durable records).
    Review → **1 MEDIUM fixed** (broker-blind resolution: email-alone `.first()` lowest-pk could mis-resolve to a
    wrong/cross-user account OR let a PENDING other-broker row shadow a VERIFIED one → FIX: resolve the account from
    the UNIQUE verified account, fail-closed on 0/>1). 82 tests OK; affected 98 OK; `check` clean.
  - **T1 NEW CHANNEL** = `-1003840218545` (from `t.me/c/3840218545/11`; derivation format-correct). **Live verify
    BLOCKED on safety:** a 2nd Telethon client on the live StringSession risks `AuthKeyDuplicatedError` → kills the
    live listener. Dedup fix (A2) now Sponsor-approved: source-aware `(provider, chat_id, message_id)` + chat-aware
    PendingSignalApproval. Not switched. Immediate target: **TRADERSWAY_WITHDRAWAL_PILOT_READY** (gated on Gmail OAuth
    consent — human).

- **2026-10-07 - PROGRAMME PIVOT: Withdrawal Intelligence V1 (P0) + T1 Telegram source migration.** Sponsor packet:
  finish ONLY the minimum first-LIVE monitoring cert, then STOP LIVE expansion; Withdrawal Intelligence V1 is the
  main product stream (investor demo 5–7 working days / pilot 7–10). No LIVE execution/ceremony/recovery/Cold-Boot-V2
  until V1 is investor-demonstrable. Plan: `docs/WITHDRAWAL_INTELLIGENCE_V1_PLAN.md`.
  - **PART B (T1 Telegram source migration) — read-only audit done → `SIGNAL_SOURCE_SAFETY_AMBIGUITY` → STOPPED
    (per standing instruction).** Current `ti_signals` provider: ARMED, chat `-1004480146594`, watermark 889, 600s
    window, last signal today. Config = `signal_intake.SignalProvider.telegram_chat_id`; listener `guvfx-wayond-
    listener` (`run_wayond_listener --live`); parser `intelligence/ti_signals_source` (ti_signals_v1). Backlog-
    replay SAFE (600s staleness window → STALE, dismissed before any plan; `SignalExecutionPlan` dedup incl.
    chat_id). **BUT `AcquiredMessage` dedup is `(provider, message_id)` WITHOUT chat_id (`uniq_provider_message`),
    checked FIRST** — the current channel recorded message_ids 15–889, so a NEW channel's low ids would collide →
    genuine new-channel signals silently DROPPED as duplicates (a MISS). **Smallest fix (governed, strengthens):**
    add chat_id to the `AcquiredMessage` dedup (constraint + `acquire_message` lookup) + reset watermark on switch.
    NOT switched; awaiting Sponsor: authorize the dedup fix + confirm the NEW immutable channel ID (display name
    "TI Signals" is ambiguous).
  - **PART A (Withdrawal Intelligence V1) — WP1 STARTED (DARK):** new `broker_intelligence` app +
    `BrokerEmailAlias` (opaque `ba<hex>@accounts.guvfx.com`, OneToOne per Model-A instance, NULLABLE for Journey B,
    all-rows-unique local-part → never reused, write-once token+bind, RETIRED terminal) + `BROKER_EMAIL_IDENTITY_
    ENABLED` (+ `_OPEN_NEW_ENABLED`) flags + mint/retire service + lifecycle hooks (create_customer_account mint,
    remove_account retire — flag-gated, savepoint/best-effort, DEMO+existing byte-identical when OFF) + mig 0001.
    Tests 12 OK; ratchet green. **PR #464.** Adversarial review (3 lenses → refute-by-default verify) returned **1
    CONFIRMED HIGH, fixed before merge:** the retire hook ran a bare `QuerySet.update()` INSIDE `remove_account`'s
    tombstone `atomic()`; on a `DatabaseError` (realistic trigger: master flag armed before mig 0001 lands → missing
    relation on every removal; or a transient lock/serialization failure) `mark_for_rollback_on_error` set
    `needs_rollback` on the enclosing txn, the swallowed exception couldn't clear it, and the WHOLE tombstone
    (credential destruction + `disconnected_at` + Stage-2 enqueue) silently rolled back while removal reported
    success — account stays LIVE with intact credentials. **Fix `a39f27e`:** wrap the retire UPDATE in its own
    savepoint (mirrors the create path), + regression `test_retire_db_error_does_not_poison_enclosing_tombstone_txn`
    (verified FAILS on bare-update with `TransactionManagementError`, PASSES with the savepoint). Other 4 candidates
    REFUTED. Focused 11 + affected 45 OK; `check` clean. **WP1 MERGED #464 (squash `f37ca0f`) + DARK-DEPLOYED
    2026-10-07** (backend image `eb1f176f`, recreated `--force-recreate --no-deps`, NO `--remove-orphans`;
    `broker_intelligence.0001_initial` applied). Post-deploy verified DARK: `broker_email_identity_enabled=False`,
    `BrokerEmailAlias rows=0`, CSRF 200, logs clean, all 14 containers Up (5 workers intact).
  - **PART A WP2 (Evidence + event/withdrawal schema) — BUILT (DARK), awaiting review→PR→deploy:** added
    `EvidenceBlob` (content-addressed, write-once, **pointer-not-inline** — hash+storage_key+size only, raw bytes in a
    configurable fs store `evidence.EvidenceStore` outside DB/Git), `BrokerEvent` (append-only EVIDENCE — evidential
    fields write-once via app `save()` guard AND a DB BEFORE-UPDATE trigger that rejects any evidential-column
    change; only `correlation_status` may advance in WP5; money as `Decimal`; amount/currency/occurred_at/ref-id
    NULLABLE = never fabricated; `provenance` defaults SYNTHETIC, never silently REAL), `Withdrawal` (durable;
    idempotent via partial-unique `(trading_account, broker_reference_id)`), mig `0002` (+2 immutability triggers;
    reversible). No forward FK from alias; no writers wired; no execution/strategy/credential authority. Adversarial
    review → **2 CONFIRMED (1 MEDIUM + 1 LOW), both fixed before PR:** the instance-level `delete()` guard + an
    absolute "never deleted" docstring overstated protection — Django's BULK `QuerySet.delete()` (and raw SQL)
    bypasses the instance method, and 0002 had only BEFORE-UPDATE triggers → an unreferenced `EvidenceBlob`/
    `BrokerEvent` row was bulk-deletable (violating "quarantine, never destroy"; enabling a delete+re-put metadata
    rewrite). FIX: added BEFORE-DELETE triggers on both tables (never in a CASCADE chain — all inbound FKs PROTECT —
    so no lifecycle breaks; TRUNCATE teardown unaffected) + corrected docstrings + 2 bulk-delete regression tests.
    Tests 33 OK (20 WP2); affected regression 1605 OK; `check` clean. **WP2 MERGED #465 (squash `f33779e`) +
    DARK-DEPLOYED + CERTIFIED 2026-10-07** (image `2909b298`; `broker_intelligence.0002` applied). Prod cert: all 4
    immutability triggers present (`bi_evidenceblob_no_update/no_delete`, `bi_brokerevent_no_evidence_update/
    no_delete`), tables 0/0/0, flag OFF, CSRF 200, 14 containers Up (5 workers intact). (No prod test-row inserted —
    the DELETE trigger would make it unremovable; `pg_trigger` presence + passing bulk-delete/update tests certify
    enforcement.) **Next: WP3 isolated ingestion service.**

- **2026-10-07 - RECOVERY D5.1 + CAPACITY RESOURCE-LEAK FIX (Account-45 + node-slot leak) — DARK, backend-only.**
  Sponsor-authorized after the replacement LIVE account (Account 45) ALSO came out DEMO + provisioning stalled.
  **Diagnosis (read-only):** (A) acct45 is_demo=True — the D5 frontend gate `live_onboarding_available` was only
  emitted on the single-account `_projection`, so MULTI-account hosted users (support@) got the `multiple_accounts`
  chooser WITHOUT it → wizard demo-locked → `account_type=demo`. (B) provisioning stalled because node 2 (the only
  node non-CZ beta accounts can use) counted 12/12 but only 7 active — 5 tombstoned accounts (37/39/40/43/44, acct40
  also with a leaked READY endpoint) still held node-2 slots: **Stage-2 `CLEANUP_SUCCEEDED` never released
  `execution_node`**. **Fix:** (D5.1) `OnboardingJourneyView.multiple_accounts` now carries
  `live_onboarding_available` (deployed frontend already reads it — no FE rebuild). (Capacity leak, framed as a
  lifecycle/resource-leak defect) `decommission.reclaim_decommissioned_allocation(ws_pk)` releases execution_node +
  workspace_node + retires the endpoint, **gated in the UPDATE WHERE-clause on `cleanup_state==SUCCEEDED`**
  (idempotent, concurrency-safe; a FAILED/RUNNING/PENDING cleanup is NEVER freed — cross-tenant-collision safe),
  called from the Stage-2 success path; `node_occupant_count` defensively EXCLUDES SUCCEEDED workspaces (still
  counts in-progress); new mgmt commands `reclaim_node_allocations` (dry-run default, `--apply`) + read-only
  `hosted_capacity_report` (physical capacity vs entitlement; flags unexpected tombstoned allocations). Adversarial
  review **0 confirmed**. Tests: `tests_d5_live_onboarding` multi-account E2E reproduction (Add→Live→is_demo=False +
  server LIVE) + `tests_capacity_reclaim` (release/gated/idempotent/occupant-exclusion/freed-slot-reusable) + C3 +
  ratchet green; full affected regression (hosted_workspace+execution+trading) **2825 OK**. No migration. No
  monitoring/recovery/execution enabled; no authz; no MT5_ALLOW_LIVE; no order.
  **MERGED + DEPLOYED + DATA-OPS DONE + VERIFIED (2026-10-07):** #461 `2e9a30b`; backend img `f73947ab`
  (rollback `guvfx-prod-guvfx-backend:rollback-preRECOVERY`=`66dfbdc4`); recreated ONLY guvfx-backend (no
  migration, no frontend rebuild, no `--remove-orphans`); API 200 (one transient 502 on gunicorn warmup).
  DATA-OPS: **Account 45 removed** via Model-A (endpoint retired; Stage-2 RUNNING — its node-2 slot frees on
  SUCCEEDED via the new fix); `TradersWay-Live` (capital) corrected demo→LIVE (no active dep — canonical for the
  re-create; lowercase `Tradersway-Live`=LIVE tombstone artifact remains, server-name canonicalization noted as a
  follow-up); `reclaim_node_allocations --apply` freed 5 stale node-2 slots (37/39/40/43/44) + retired acct40's
  leaked READY endpoint. **VERIFIED via `hosted_capacity_report`: node 2 `unexpected_tombstoned_allocations=0`,
  available=4 (→5 after acct45 teardown), "capacity is honest"; node 1 clean; 25/35/36 untouched.** STOPPED —
  Sponsor to create the next fresh LIVE account via the now-truly-fixed UI (NOT server-side).

- **2026-10-07 - STREAM D5 (hosted LIVE-onboarding fix — the Account-44 D2 gap) — DARK.**
  Sponsor-directed after Account 44 (support@, login 55442, TradersWay-Live) was created DEMO despite selecting
  "Live". ROOT CAUSE: the hosted Add-Account path ignored D2's `account_type` and forced demo — frontend
  `BrokerAccountWizard` was demo-locked (always `is_demo:true`); backend `OnboardingAddBrokerAccountView` read
  `is_demo` (default True) and `request_hosted_workspace` `get_or_create`'d the `BrokerServer` with the default
  `environment=demo`. FIX (end-to-end, UI→API→onboarding→classification→provisioning): new DARK flag
  `HOSTED_LIVE_ONBOARDING_ENABLED` (default OFF — a CREATION gate ONLY, NOT monitoring/recovery/execution);
  `OnboardingAddBrokerAccountView` now REQUIRES `account_type` (missing/invalid→400), maps live→`is_demo=False`;
  `request_hosted_workspace` fail-closes a LIVE request when the flag is OFF (never downgrades to demo), classifies
  the broker server LIVE on create, and fails closed (`REQ_ENV_MISMATCH`) on a demo/live server disagreement;
  the journey projection exposes `live_onboarding_available`; the wizard shows the Demo/Live selector (real-funds
  warning) only when available + sends `account_type`. Adversarial-review hardening (drift class the Sponsor flagged
  — "frontend says LIVE but result is DEMO"): the idempotent-return paths now fail closed on an environment
  disagreement instead of silently returning a wrong-environment existing workspace. Guards: DEMO byte-identical;
  no monitoring/recovery/execution enabled; no `LiveExecutionAuthorization`; no `MT5_ALLOW_LIVE`; no order; real-funds
  acknowledgement preserved. Adversarial review: 5 candidates, **0 confirmed** (all the LIVE↔DEMO drift mechanisms
  refuted — no account mis-created; the idempotent-return mechanism was nonetheless hardened above). Tests: new
  `tests_d5_live_onboarding` (Account-44 reproduction Live→is_demo=False; inverse Demo→Demo; flag-off reject;
  missing/invalid→400; env-mismatch fail-closed; drift-guard) + C3 updated to the account_type contract + wizard
  vitest (incl. new LIVE case) + ratchet green; full affected regression (hosted_workspace+execution+trading) green.
  Account 44 is NOT the cert target and will be removed via the corrected Model-A lifecycle; LIVE monitoring stays OFF.
  **D5 MERGED + DEPLOYED + CERTIFIED (2026-10-07):** #459 squash `9b67c07`; backend img `66dfbdc4`
  (rollback `guvfx-prod-guvfx-backend:rollback-preD5`=`5703cecc`) + frontend img `c69a0af4`
  (rollback `guvfx-prod-guvfx-frontend:rollback-preD5`=`570f2324`); recreated guvfx-backend+guvfx-frontend
  (`--force-recreate --no-deps`, NO `--remove-orphans`); **no migration**. Frontend built from canonical
  `guvfx-app/frontend` with `NEXT_PUBLIC_API_BASE_URL=https://api.guvfx.com` + `GIT_COMMIT=9b67c07`, capability
  flags UNSET=DARK (verified `/build-info.json` gitCommit=9b67c07, flags false — UI behaviour unchanged).
  Deployed-instance cert: `_resolve_is_demo(live)→is_demo=False`, `(demo)→True`, `(missing)→400`. **Creation gate
  `HOSTED_LIVE_ONBOARDING_ENABLED=1` ARMED in beta.env** (rollback copy `beta.env.preD5ONBOARD`) while LIVE
  monitoring/recovery/execution all remain **OFF** (a LIVE account created now is inert). **Account 44 REMOVED via
  the corrected Model-A lifecycle:** tombstoned, TradingAccount + AccountProvisioning `password_enc` destroyed,
  provisioning status RETIRED, entitlement freed, host `cleanup_state=RUNNING` (cron Stage-2, watch the P2
  verify-attach respawn edge). Orphaned mislabeled server `Tradersway-Live` corrected demo→LIVE (only tombstoned
  refs). 25/35/36 untouched. **STOPPED — awaiting the Sponsor to create the replacement fresh LIVE account via the
  now-fixed UI (that new instance, NOT 44, is the monitoring-cert target); LIVE monitoring stays OFF until it is
  correctly provisioned.**

- **2026-10-07 - STREAM D4e (dedicated LIVE-recovery flag — DECOUPLE recovery from monitoring) — DARK.**
  Sponsor-directed Amber isolation improvement before the first LIVE-monitoring certification. Introduces a
  dedicated `HOSTED_LIVE_RECOVERY_ENABLED` flag (`hosted_workspace/flags.py`, default OFF) and repoints
  `liveness_recovery._live_recovery_enabled()` to read it INSTEAD OF the D3 `HOSTED_LIVE_MONITORING_ENABLED`.
  LIVE monitoring and LIVE infrastructure recovery are now INDEPENDENTLY gated: monitoring ON no longer implies
  recovery ON; recovery OFF leaves LIVE terminal/session recovery completely inert; DEMO + flag-off byte-identical
  (both candidate queries re-apply `is_demo=True`; `_armed_and_matched` short-circuits). The single helper feeds
  BOTH `liveness_recovery` and `session_reconciler`. Monitoring domain unchanged (`hosted_live_monitoring_enabled`
  still gates only observer/matcher/bind-live/`evaluate_monitoring`). LIVE execution authority
  (`HOSTED_LIVE_EXECUTION_ENABLED` + per-runtime `MT5_ALLOW_LIVE`) untouched + OFF. Adversarial review: 1 candidate,
  **0 confirmed** (the LOW flag-name collision `HOSTED_LIVE_RECOVERY_ENABLED` vs the pre-existing master
  `HOSTED_LIVENESS_RECOVERY_ENABLED` was REFUTED — fail-safe, NO code defect, arming impossible on any single-flag
  typo; mitigated by disambiguating docstrings + runbook callout; Sponsor-specified name kept). New decoupling
  tests (monitoring-only ⇒ LIVE recovery inert; DEMO
  byte-identical). Local: D4e focused + full liveness/reconciler/ceremony + ratchet green; full affected
  regression (hosted_workspace+execution+trading) 2805 OK. CERTIFICATION CONFIG this unlocks: LIVE monitoring ON,
  LIVE recovery OFF, LIVE execution OFF, self-connect OFF.
  **D4e MERGED + DARK-DEPLOYED + CERTIFIED (2026-10-07):** #457 squash `e937f13`; VPS ff; backend image `5703cecc`;
  rollback img `guvfx-prod-guvfx-backend:rollback-preD4e` = `c3845f40`; `--force-recreate --no-deps guvfx-backend`
  (orphan-warning ignored, NO `--remove-orphans`); **no migration**. Certified DARK no-op in prod:
  `hosted_live_recovery_enabled`/`hosted_live_monitoring_enabled`/`hosted_live_execution_enabled` all False;
  `_live_recovery_enabled()` reads the new flag → False; the demo masters `HOSTED_LIVENESS_RECOVERY_ENABLED` +
  `HOSTED_SESSION_RECONCILER_ENABLED` remain ON yet LIVE recovery is OFF — proving the decouple (pre-D4e, LIVE
  recovery rode the monitoring flag while those masters were already on). Container restarts=0; API 200; 0
  migrations. Runbook for the first LIVE-monitoring cert: `docs/FIRST_LIVE_MONITORING_RUNBOOK.md`.

- **2026-10-07 - STREAM D4 (LIVE EXECUTION AUTHORIZATION) — D4a+D4b+D4c SHIPPED, D4d built+reviewed; all DARK, no real order.**
  Sponsor-decomposed into D4a→D4d, each governed (tests → full affected regression → adversarial review → CI →
  merge → DARK deploy), independently rollbackable, with DEMO-equivalence a HARD merge criterion for D4a/D4b.
  **D4a** (#452 `9631129`, deployed+certified): `execution.LiveExecutionAuthorization` model (mig 0034,
  partial-unique active-per-account, immutable/revoke) + `execution.live_authz.is_live_execution_authorized`
  (fail-closed validity: active+non-revoked+identity-match) + readiness condition-11 gate (LIVE passes ONLY
  with the D4 flag + a valid authz; DEMO byte-identical). **D4b** (#453 `9979b7b`, deployed+certified):
  `live_execution_permitted` (flag + authz) wired into `auto_router` (demo-only filter now flag-gated via
  `_routable_base`/`_account_env_admitted`; flag-off byte-identical) + planning/promotion walls + per-runtime
  `MT5_ALLOW_LIVE` (`bridge_config.render_bridge_env(allow_live=)` + `allow_live_for_account`, never global) +
  the standalone bridge rails (`validate_job_safety` admits non-demo only with `MT5_ALLOW_LIVE`;
  `evaluate_hosted_startup_config` permits hosted-live only with the mandatory pin+guard). Two independent
  fail-closed layers (backend admission + bridge refusal). **D4c** (#454 `0c90695`, deployed+certified):
  the explicit HUMAN ceremony — `authorize_live_execution` (server-enforced order: flag→LIVE→confirmed→
  connected/matched→strategy selected→exact acknowledgement hash→WRITE authz) + `revoke_live_execution`
  (disable-live: revoke+disarm) + endpoints `onboarding/authorize-live`+`disable-live` + the arm gate
  (`_arm_preconditions` now mirrors condition-11: LIVE arms only with flag+authz) + material-change
  invalidation (a ceremony authz's strategy/sizing must still match — reassign/deactivate/resize/hard-delete
  invalidates; a minimal no-strategy authz stays identity-only). DARK flag `HOSTED_LIVE_EXECUTION_ENABLED`
  (default OFF). **D4d** (branch `feat/stream-d4d-live-recovery`, built+reviewed): widen the TWO pure-infra
  recovery predicates — `liveness_recovery` (terminal relaunch) + `session_reconciler` (RDS session restore) —
  from demo-only to (demo OR clean-LIVE) via the shared `_armed_and_matched` gate + both candidate queries,
  behind the D3 `HOSTED_LIVE_MONITORING_ENABLED` flag; DEMO + flag-off byte-identical (query re-applies
  `is_demo=True`, predicate short-circuits). Recovery restores INFRASTRUCTURE ONLY — it never creates an authz
  and never sets execution_enabled/execution_authorized_at (re-arm stays on the observe→condition-11→arm chain).
  Defense-in-depth from the adversarial review: a LIVE candidate must ALSO currently hold a VALID §3 authz
  (`_is_live_authorized` re-derives `is_live_execution_authorized` exactly as condition-11/arm-gate/bridge), so a
  revoked / unapproved / mismatched / UNKNOWN / materially-invalidated LIVE account is never recovered.
  `capability_recovery` deliberately LEFT demo-only (it writes AllowLiveTrading=1 — Amber, Sponsor-gated;
  structural test pins it references none of the LIVE helpers). Adversarial reviews: D4a + D4b + D4c + D4d all
  clean (**0 confirmed**; D4d raised 3, all REFUTED — the one LOW defense-in-depth suggestion was adopted as the
  §3-validity re-check above). SPONSOR-GATED (NOT crossed): enabling LIVE monitoring/execution for a real
  account, making the ceremony available for real execution, granting a prod runtime `MT5_ALLOW_LIVE`, the first
  LIVE account, the `capability_recovery` LIVE widening, any real order.
  **Amber notes for a future Sponsor decision (from the D4d review, NOT defects):** (1) D4d reuses the D3
  *monitoring* flag to also gate LIVE *recovery*; a dedicated `HOSTED_LIVE_RECOVERY_ENABLED` would decouple them
  (current reuse is safe + fail-safe in the coverage-drop direction). (2) With a LIVE account authorized + the
  independently-OFF self-connect flag later armed under P4-c, `session_reconciler` self-connect would restore a
  LIVE account's RDS session (environment-agnostic, in-scope, arms nothing) — worth an explicit P4-c re-assessment.
  **D4d MERGED + DARK-DEPLOYED + CERTIFIED (2026-10-07):** #455 squash `496e20a` on main; VPS ff to `496e20a`,
  `docker build guvfx-prod-guvfx-backend` → image `c3845f40`, `docker compose up -d --force-recreate --no-deps
  guvfx-backend` (orphan-warning ignored, NO `--remove-orphans`). Rollback image
  `guvfx-prod-guvfx-backend:rollback-preD4d` = `2c0320ba`. **No migration.** Certified DARK no-op in prod:
  `hosted_live_monitoring_enabled`/`hosted_live_execution_enabled`/`_live_recovery_enabled` all False;
  `_is_live_authorized` present; demo armed+matched→candidate=True, live armed+matched→candidate=False
  (byte-identical demo-only); `LiveExecutionAuthorization` rows=0; container running restarts=0; API csrf 200.
  The D4a→D4d DARK foundation is now COMPLETE; all activation remains Sponsor-gated and NOT authorized.

- **2026-10-05 - STREAM D3: LIVE ACCOUNT MONITORING (environment-aware; execution STILL blocked) — DARK.**
  Builds on D1 (centralized `account_policy`) + D2 (explicit `account_type`, merged `cce9d04`/#450,
  deployed+certified). Per approved design §2/§13.3: a LIVE (real-money) account may reach CONNECTED/MONITORING
  (observe / identity-match / confirm / bind / dashboard) WITHOUT execution authority, behind
  `HOSTED_LIVE_MONITORING_ENABLED` (default OFF). **HARD INVARIANT (tested):** execution for a LIVE account
  stays BLOCKED — `ReadinessDecision.eligible` (PersistentWorkspaceProvider.evaluate) and `broker_gate` are
  UNTOUCHED; a LIVE account still fails closed at condition 11 (`is_demo_environment` →
  `RW_REAL_ACCOUNT_NOT_ENABLED`) even with every execution flag on; no §3 LiveExecutionAuthorization exists
  until D4; the order-time bridge gate remains authoritative. Changes (all DARK / byte-identical for DEMO +
  flag-off): flags.py `hosted_live_monitoring_enabled`; readiness.py ADDITIVE `evaluate_monitoring` +
  `evaluate_monitoring_readiness` (env-AGNOSTIC: connected+matched+confirmed+fresh, omitting exec flag/arm/
  authz/trade_allowed/demo-only); matching.py SYMMETRIC env check (observed env must EQUAL expected — fixes a
  latent asymmetry where a LIVE-expected account matched a DEMO terminal; enables LIVE match only with explicit
  `allow_live`); producer.py `RawWorkspaceSnapshot.expected_is_demo/expected_allow_live` (default None ⇒
  demo-only, every pre-D3 caller unchanged); live_observe.py sets expected env from the policy under the flag;
  provisioning.py `bind_broker_identity` relaxes `BIND_LIVE_FORBIDDEN` for a CLEAN live identity under the flag
  (mismatch fail-closed; identity-only, never execution); trading_state.py new derived
  `CONNECTED_MONITORING_EXEC_UNAUTHORIZED` display state. `agent.py`'s alternate snapshot path left demo-only
  (fail-closed: won't match a LIVE account). Tests: `execution/tests_d3_live_monitoring.py` (17). Local: D3
  17/17; matcher + ratchet guard green; full hosted_workspace+execution regression green. Branch
  `feat/stream-d3-live-monitoring` (`188dde8`); adversarial review in progress; PR/CI/DARK-deploy next.
  ACTIVATION (flipping the flag + selecting the first real LIVE monitoring account) is Sponsor-gated.

- **2026-10-05 - STREAM D2: EXPLICIT REQUIRED ADD-ACCOUNT TYPE (demo/live) — API + UX, backward compatible.**
  Builds on D1 (centralized `account_policy`, merged `4225140`/#449, DARK-deployed+certified). Per the approved
  Stream-D design §4: the Add-Account create contract now REQUIRES an explicit `account_type ∈ {demo, live}` with
  NO silent default; missing/null/invalid ⇒ 400. BACKEND: `TradingAccountSerializer` gains a write-only
  `account_type` ChoiceField that maps to the stored `is_demo` (demo→True, live→False), enforced create-only in
  `validate()` BEFORE the existing T7 `classification_error` cross-check (so the mapped value is checked against
  `broker_server.environment`); `views_account_add.py` no longer silently defaults `is_demo=True`. BACKWARD
  COMPATIBLE: an explicit legacy `is_demo` still satisfies the requirement, so internal/seed/admin (ModelForm +
  direct ORM) and the hosted bind path are unaffected; `is_demo` stays the stored truth (no model/DB migration).
  Hosted add (`onboarding_views.py`) is demo-locked (§2; LIVE hosted is D3) and untouched. FRONTEND: new shared
  `AccountTypeSelector` (no default, LIVE=real-money amber treatment + warning; registered in
  `parity/components.json`) replaces the pre-checked "This is a demo account" checkbox in BOTH the default
  Closed-Beta inline form (`accounts/page.tsx`) and the `BrokerAccountWizard` legacy mode; submit disabled until a
  type is chosen; `createAccount`/add-with-mt5-login now send `account_type`; wizard HOSTED mode drops the checkbox
  (always demo). i18n en+ja (`accounts.accountType*`). SAFETY: creating a LIVE account is inert — D1's centralized
  demo-only walls fail-closed block any LIVE observe/match/execute until D3/D4; no real-money path. Tests: new
  `AccountTypeRequiredTests` (mapping, cross-check, missing/null/invalid/disagree→400, legacy backward-compat,
  update-not-required, both endpoint paths); updated the stale `test_create_on_demo_server_omitting_is_demo_is_rejected`
  (now keyed `account_type`); `tests_beta_account_cap` create fixtures now send `account_type` (cap assertions
  unchanged); wizard vitest updated + a no-default gating test. Local: backend classification+cap+account_service
  green; full backend suite green; frontend eslint 0 errors, build (parity+typecheck) green, wizard/accounts vitest
  18/18. (Pre-existing LOCAL-only vitest failures in login/support `localStorage` are environment drift after the
  host reboot — confirmed identical on a clean tree; CI runs them green.)

- **2026-09-29 - MT5 FIRST-LAUNCH BROKER-DISCOVERY UX SAFEGUARD (member guidance; identity enforcement UNCHANGED).**
  New members opening MT5 for the first time can click MetaTrader's *Next* before their broker finishes appearing in
  the list (discovery takes minutes and MetaQuotes shows first), landing on the wrong server. Fix: a prominent,
  accessible amber ``role="alert"`` warning ABOVE the embedded MT5/RemoteApp window during the pre-connection window,
  in ``HostedMt5RemoteApp``. PRIMARY COPY (preserved verbatim): "Do not click Next until the broker you are searching
  for appears in the list." GENERIC (never broker-specific / no FortressFX hardcode) + a MetaQuotes-first caveat
  ("MetaQuotes may appear first… Do not select MetaQuotes"), a 5-step ordered guide, an honest waiting line (NO fake
  progress/"found" — MT5 broker search is UNOBSERVABLE), and dynamic **expected broker/server** the member must wait
  for. i18n en+ja (``terminal.discovery*``); removed 3 now-orphaned ``terminal.firstLaunch*`` keys + the old
  localStorage first-launch box they fed.
  Show/suppress is DURABLE + server-derived, never browser-local: it reads a new **secret-free** first-launch LATCH
  ``broker_ever_matched`` (set-once True the first time an observation reports ``proj_connected AND
  proj_account_match``; NEVER cleared) plus ``broker_display_name``/``server_name`` from the customer-facing
  ``delivery_state_projection``, via the SAME owner-scoped ``/api/hosted-workspace/delivery-state/`` probe the card
  already makes. It NEVER calls ``/api/trading/accounts/`` (respects the P0 account-explicit cross-account isolation
  guard). A light 20s poll self-suppresses on the first correct connect (real backend state, not a timer). The latch
  (mig 0013 + a 2-line set-once write in ``persistence.persist_workspace_decision``, in the always-refresh block —
  never touches ``material``/``canonical_state``/decision; + a data backfill latching already-connected+matched rows
  so 25/35/36 never flash the warning post-deploy) fixes the review's MED: gating on *current* connection alone would
  re-show the FIRST-LAUNCH wizard on a genuine reconnect/disconnect or a switch-policy match-flip; the latch scopes it
  to a genuine first launch only. INVARIANT: read-model only — ``broker_ever_matched`` never gates/authorises an order
  (that stays ``evaluate_binding``); NO change to the identity-enforcement chain (matching / persistence-decision /
  readiness / managed_start / 409 / broker_gate / write-once identity). Never-correctly-connected shows the warning;
  wrong-account (connected, not matched) KEEPS it (latch stays False); once correctly connected even once it never
  re-appears; fetch failure fails OPEN to guidance (harmless). Adversarial review: no HIGH; the one MED is fixed by
  the latch; LOWs (transient-blip fail-open, poll-transition test) addressed. Tests: tests_delivery +3 (broker
  identity + latch-projected-survives-disconnect + secret-free), tests_persistence +3 (latch set-once / survives
  disconnect / wrong-account never latches); new HostedMt5RemoteApp.test.tsx (8: exact copy, dynamic broker, no
  hardcode, first-launch-latch suppression, empty-projection, a11y+MetaQuotes, ja, no /api/trading/accounts/, poll
  self-suppress). Backend hosted_workspace+trading+execution suites green; frontend vitest 366 OK; eslint 0 errors;
  next build + parity OK.
  **DEPLOYED + CERTIFIED 2026-09-29 = `MT5_BROKER_DISCOVERY_MEMBER_UX_SAFE` (PR#438 merged `47d0aac`; rollback anchor
  `e360cec`).** VPS: git pull -> `docker build guvfx-prod-guvfx-backend` (rollback img `:pre438`=22df3682377e; new
  a30ef2e7) + `guvfx-prod-guvfx-frontend` (rollback `:pre438`=5fa968a903ab; new 146815cda676) -> migrate
  hosted_workspace 0013 (backfill latched 5/9 workspaces) -> recreate ONLY guvfx-backend + guvfx-frontend
  (`--force-recreate --no-deps`, NO --remove-orphans). WORKER SCOPING (as instructed): confirmed the latch writer's
  only caller is `run_hosted_observations`, which runs via `docker compose exec guvfx-backend` (inside the backend
  container) — so NO worker recreated. All 3 order/ingest workers (`mt5_trade_ingest_worker.py`), beta-provisioner,
  notification worker, tp-protection-watcher and the wayond listener only READ `proj_*` (readiness), never call the
  writer or reference broker_ever_matched; 0013 is an additive backward-compatible column; all left running (uptimes
  23h–8w, undisturbed). CERT EVIDENCE: backfill latched 25/35/36 `broker_ever_matched=True` (proj_connected+match were
  True); live delivery-state projection + authenticated HTTP (35=Pepperstone/PepperstoneUK-Demo, 36=Taurex/Taurex-Demo,
  25=IS6Technologies-Demo) return broker_ever_matched=True + secret-free (no username/path/host/operator block) ⇒ NO
  first-launch warning for established members; delivery-state unauth HTTP=401 (route live, new code), frontend / +
  /trading/terminal-access =200, deployed .next bundle contains the exact en + ja primary copy; observations advancing
  under new code (obs_ver 25:20299→20302, 35:2249→2252, 36:1548→1551) with cycle `errors=0 frozen=0`; entitlement
  counter intact (support@ user29 owned_count=3/owned_limit=5, mode=concurrent, switch_enforced=True); 15 containers
  Up. OBSERVED PRE-EXISTING (NOT caused by / NOT in scope of this deploy, flagged separately): `SYNC_POSITIONS`
  execution jobs failing with `URLError` (MT5-agent connectivity) — 111 FAILED BEFORE the deploy and 9 FAILED AFTER,
  identical pattern, no account, zero ORDER jobs; my change has no code path into execution. NOTE (Amber): this needed
  a BACKEND deploy + migration 0013 (additive read-model fields + display-only latch + set-once observation write),
  not frontend-only; no enforcement/decision/identity path touched.

- **2026-09-29 - REMOVE BROKER ACCOUNT: STAGE-2 PHYSICAL DECOMMISSIONING + tombstone visibility + entitlement UX
  (pre-20-account capacity gate).** Closes the residual gap that a removed account's Windows footprint (terminal,
  tenant bridge, tasks, RemoteApp, dirs, identity) kept running after logical removal. Design: logical removal
  (tombstone) stays authoritative + first; ``remove_account`` now flips ``HostedMt5Workspace.cleanup_state`` to
  PENDING inside the tombstone txn (mig 0012 adds cleanup_state/attempts/next_retry_at/last_reason, mirroring the
  recovery field-sets). A new ``hosted_workspace.decommission.run_workspace_cleanup`` pass in the minute cron drives
  the async, retryable Stage-2 via GOVERNED signed-executor primitives - reuse ``REMOVE_REMOTEAPP`` +
  ``REMOVE_APPLOCKER_TENANT``, wire the orphaned ``REMOVE_OBSERVER`` (Set-GuvfxObserver -Mode Remove), and one new
  consolidated ``DECOMMISSION_RUNTIME`` -> ``Decommission-GuvfxRuntime.ps1`` (stop tenant bridge+watchdog+port,
  terminate ONLY a terminal64 owned by guvfx_u_<id> with exe path under RuntimeRoot [never /IM], end the session,
  remove tenants\<id>+accounts\<id> [canonicalized, leaf==id], disable the identity; per-step JSON; idempotent).
  INVARIANT: a Stage-2 failure NEVER un-tombstones/restores credentials/restores entitlement - it retries with
  backoff (FAILED_RETRYABLE); open positions re-checked fail-closed before teardown; Customer Zero refused at every
  layer; the bridge is targeted by its per-tenant PORT (proven: the shared bridge python is not otherwise
  identifiable). Tombstone visibility: the accounts LIST action now excludes disconnected_at (detail/history/
  idempotent-remove still resolve); a shared ``guard_live_op`` blocks Start / Open-MT5 (delivery) / View-MT5 / arm
  on a removed account (authoritative, on disconnected_at). Entitlement UX: Broker Accounts counter now shows
  owned_count/owned_limit (+ trading count separately), not active_count/owned_limit. Tests: tests_decommission (16)
  + host-framework + trading suites; FULL backend 5061 OK; eslint 0 errors; vitest 57 files; build OK; the new .ps1
  ParseFile-validated on the host (RULE 9) + ASCII.
  **DEPLOYED + PHASE-21 CERTIFIED 2026-09-29 (PR#437 merged `b8bb22f`; rollback anchor `a68c733`).** VPS: git pull
  -> build guvfx-prod-guvfx-backend -> migrate 0012 -> recreate guvfx-backend (+ frontend rebuild for the counter).
  Host daemon: staged primitive_runner.py + host_protocol.py + host_agent_dispatch.py + Decommission-GuvfxRuntime.ps1
  -> `Restart-Service GuvFXHostedExecutor` (verify_scripts passed). CERT vs account 37 residual: enqueued + ran the
  SAME governed `run_workspace_cleanup` -> SUCCEEDED first attempt; footprint fully reclaimed (terminal 21204 gone,
  bridge :8806 not listening, TenantBridge_37/Watchdog_37/HostedObserver_37 unregistered, RemoteApp guvfx_mt5_37
  removed, accounts\37 + tenants\37 deleted, guvfx_u_37 disabled). 25/35/36 UNTOUCHED (terminals 16984/5952/24116,
  EXECUTION_READY, observations advancing); entitlement owned_count=3. Account 37 remains tombstoned (NOT restored).
  Adversarial-review HIGH fixes verified live (port-reuse guard; bc_ guards; reparse-safe deletes).
- **2026-09-29 - HOSTED OBSERVER never-launch fix (account-37 WebView popup + stuck WAITING_FOR_LOGIN).** ROOT CAUSE
  (read-only forensic, proven): the hosted observer runs as `guvfx_u_<id>` and calls `mt5.initialize(path=)`, which is
  dual-mode — when the per-account `/portable` terminal is running but not yet attachable (first-run: compiling MQL5 /
  downloading the broker catalogue) the MT5 library LAUNCHES a fresh terminal itself, omitting `/portable`; that bare
  instance (a) hits the intentional containment DENY ACL on `%APPDATA%\MetaQuotes\Terminal` → the "couldn't create
  data directory" WebView2 popup, and (b) creates a duplicate terminal (same exe path/owner/session) → LocalSystem
  `duplicate_terminal` fail-closed → observation never ingested → the account sticks at WAITING_FOR_LOGIN
  (obs_version frozen). The observer's guard was DARK (`MT5_GUARDED_ATTACH` unset in its scheduled task, which is
  create-if-absent so never re-registered). FIX (backend-only, additive): (1) `run_observer.observe()` enforces the
  guard via a new `force=True` arg to `observer_attach.guarded_initialize` — NOT a global env mutation (an earlier
  env-set leaked process-wide and forced the execution bridge into guarded mode; caught in CI) — so every account is
  fixed on deploy of the centrally-staged harness. (2) `guarded_initialize` gains a genuine attachability gate:
  snapshot the BARE (non-`/portable`) terminal PIDs at the target dir before attach, and if a NEW bare PID appears
  during our own `initialize` call, release the attach + terminate ONLY that spawned bare PID + fail closed. Only
  bare, own-user PIDs in the before/after diff are killed — a `/portable` terminal (the real runtime, or 25/35/36) can
  never be touched; cmdline-unreadable ⇒ never classified bare (fail closed for the kill); enumeration uses psutil
  with a **wmic fallback** (psutil is not a declared observer dependency) and fails closed if neither is available;
  `_terminate_pid` verifies the kill. (3) Frozen-observation visibility: a `frozen` counter + `hosted_observation_
  frozen …` WARNING + ops-summary field when an onboarding account is unavailable due to `duplicate_terminal`. DENY
  ACL and `duplicate_terminal` fail-closed preserved; production execution bridge untouched. Adversarial multi-lens
  review + full backend suite (5045 tests) green. RESIDUAL (documented): a NEW account's first-run may briefly flash
  the DENY popup for < the 8s bounded attach until the terminal is attachable (self-healing, vs the previous permanent
  stuck+popup); a terminal MT5 self-forks AFTER our call (LiveUpdate) is out of this call's window and handled by the
  existing LiveUpdate exe-immutability containment + `duplicate_terminal` + the new frozen alert. NEXT: deploy →
  verify 25/35/36 unaffected → terminate ONLY the proven acct-37 stray → verify 37 recovers WAITING_FOR_LOGIN →
  CONNECTED, then Phase-F Remove.
- **2026-09-29 - MEMBER LIFECYCLE Start/Stop — SPONSOR-INTERACTIVELY CERTIFIED on Account 36 (Taurex).** Sponsor
  clicked Stop then Start in the UI; certified read-only around each click. STOP: 36 is_active True→False,
  trading_state TRADING→TRADING_STOPPED, **arm PRESERVED** (execution_enabled=True, auto_arm_suppressed=False — the
  no-disarm design), assignment/magic(1000000019)/sizing unchanged, 0 open/0 pending, **siblings 25 & 35 stayed
  TRADING**. START: 36 back to TRADING (re-armed synchronously), same assignment/magic/sizing, no reprovision;
  full TRADING→STOPPED→TRADING round-trip clean and estate restored to its original state. `MEMBER_ACCOUNT_LIFECYCLE
  _START_STOP_CERTIFIED`. REMAINING: Phase-F destructive Remove on a Sponsor-onboarded disposable 4th account
  (25/35/36 untouched); capacity upgrade + 5→20 entitlement still gated (KNOWN_ISSUES).
- **2026-09-28 - MEMBER ACCOUNT LIFECYCLE (Start/Stop/Remove) — RECONCILED + Stop hardened; capacity/entitlement
  design (pre-capacity-upgrade).** RECONCILE-FIRST packet. **Start: WORKS in prod** — `POST
  /api/trading/accounts/<id>/set-active/ {is_active:true}` runs the certified managed lifecycle
  (`trading/managed_start.py`), and prod flags are ON (`MANAGED_START_TRADING_ENABLED=1`,
  `MANAGED_START_AUTHORIZES_EXECUTION=1`, `HOSTED_PERSISTENT_MT5_ENABLED=1`, `HOSTED_MT5_EXECUTION_ENABLED=1`,
  `HOSTED_OBSERVATION_SCHEDULER_ENABLED=1`, `HOSTED_CAPABILITY_RECOVERY_ENABLED=1`) — so validate→confirm→authorize→
  arm→EXECUTION_READY all function (the repo "DARK by default" is overridden by prod env). **Stop: WORKS** (same
  endpoint `{is_active:false}`) and was HARDENED here: flip `is_active=False` first inside a txn (authoritative
  execution kill — refuses new exposure at ExecutionJob.save + every hosted claim at readiness), then sweep queued
  PLACE_ORDER/OPEN_TRADE to FAILED; trade-management jobs (MODIFY_POSITION/CLOSE/SYNC) deliberately NOT swept
  (broker SL/TP + ladder preserved); NEVER closes positions. **Adversarial review caught + I removed a disarm-on-Stop
  regression** (operator-grade `disarm` sets `auto_arm_suppressed=True`, which the async auto-arm cron a later START
  relies on permanently skips → Stop→Start would stick armed-off). Stop now leaves the arm untouched → Stop→Start
  trivially reversible (same account/assignment/magic/sizing). **Remove: WORKS end-to-end** (PR #425 tombstone) —
  `POST /accounts/<id>/remove/` → `remove_account`: open-position gate (409), IDOR-safe, idempotent, disarm,
  retire_endpoint, beta-slot release, credential destroy, entitlement release (excludes tombstoned), history/analytics
  RETAINED; frontend Remove + confirmation reachable for support@ (broker_accounts_ux capability). **GAP (documented,
  capacity-prerequisite): physical host teardown NOT triggered** — no TERMINATE_TERMINAL/END_SESSION primitive; the
  tenant MT5 process/RemoteApp/bridge keep running after removal (negligible at 3 accounts; must be a host-op before
  20-account scale). **Entitlement baseline 3/5** (support@ `EntitlementOverride`: max_trading_accounts={value:5},
  concurrent_broker_account_limit={value:5}, account_mode=concurrent, concurrent_accounts_enforcement granted). **5→20
  mechanism (design only, NOT applied): update those two `override_value` to {value:20}** (reversible data change; no
  code/migration). **Windows host baseline (read-only):** Win Server 2025, 8 vCPU (1 socket), 32 GB (23.9 free), C:
  479 GB (396 free), 6 MT5 terminals (~97 MB each), 373 procs, ~22% CPU load. Safe=12/ceiling=16 on this box
  (CPU-bound); 20 needs a vCPU upgrade (Sponsor does the Fasthosts upgrade). Tests: trading 317 (Stop +2). Estate
  25/35/36 untouched; nothing manufactured; entitlement NOT changed. Branch `fix/member-lifecycle-stop-hardening`.


- **2026-09-28 - EQUITY LEDGER + BROKER-TIME — MERGED + DEPLOYED + CERTIFIED = `EQUITY_LEDGER_LIVE` /
  `BROKER_TIME_MECHANISM_READY`.** #433 merged squash → main `2a26262`; deployed backend+worker image `0a479b0`
  (rollback `rollback-pre433`=`85e0456e`); migrations **trading.0018 + analytics.0001 applied OK**; flag
  `EQUITY_SNAPSHOT_LEDGER_ENABLED=1` armed (beta.env); `deploy/equity-snapshots/` `*/5` cron installed. Initial
  capture: created=3 (25/35/36), identity_refused=1 (acct 1 CZ server-mismatch — strict require_server fail-closed,
  correct). **Phase-G cert (read-only):** snapshots persist for 25/35/36 with correct-account provenance
  (login+server match), values reconcile to broker (36=50,009.65, 35=50,010.41, 25=42,036.25), account curves
  SINGLE, **portfolio curve OK with an honest PARTIAL(1/3)→complete(3/3)=142,056.31** progression = the #432 equity;
  zero duplicate rows. **#432 unchanged** (Daily 282.06, Net −7944.68, win 50.42%, PF 0.794 — independent recompute
  MATCH); curve endpoint live (401 unauth). **Phase-H regression:** 25/35/36 identity/state/assignments/magic/
  EXECUTION intact, catalogue v2 ACTIVE, latest trade id1730 unchanged (nothing manufactured), MAGIC flags OFF.
  Broker-time (Part B) shipped DARK (mechanism + recommendations; no data change). Follow-ups in KNOWN_ISSUES.
- **2026-09-28 - ANALYTICS INTEGRITY: EQUITY SNAPSHOT LEDGER + BROKER-TIME NORMALISATION (Part A shipped; Part B
  mechanism + recommendations).** Follows the P0 (#432). **Forensic (read-only, real evidence):** MT5 `deal.time`
  is broker SERVER wall-time — every trade's `open_time` is EXACTLY +3.0h ahead of its `created_at` (true-UTC ingest)
  across IS6/Pepperstone/Taurex → all UTC+3 now; `time_msc`/`server_time` not exposed by the bridge; DST-aware IANA
  tz NOT authoritatively knowable from the bridge. Two observation pipelines mapped (on-demand financial read vs a
  host-side capability observer with no financial fields). **Part A (built, backend-only, additive):** new
  `analytics.AccountEquitySnapshot` (Decimal, indexed, unique(account, observed_at); mig `analytics/0001`);
  `analytics/equity_snapshots.py` (identity-verified + throttled + `select_for_update`-serialised capture;
  account + portfolio equity curves with freshness-windowed PARTIAL/STALE, bisect lookup, snapshot-native-currency
  FX, no interpolation, BUILDING/SINGLE/OK/PARTIAL states); `capture_equity_snapshots` command DARK behind
  `EQUITY_SNAPSHOT_LEDGER_ENABLED` (reuses the identity-firewalled read; `deploy/equity-snapshots/` cron); new
  `GET /api/analytics/portfolio/equity-curve/?scope=` (IDOR-safe, bounded `days` window); frontend curve replaces the
  ALL-scope placeholder (snapshot curve when ≥2 pts, else per-account fallback, else "history is building"). **Part B
  (mechanism DARK + recommendations, NO data change):** `BrokerServer.server_timezone` IANA field (mig
  `trading/0018`, blank=unset→no conversion); `analytics/broker_time.py` DST-aware converter (fail-safe when unset,
  fold=0 fall-back documented); `measure_broker_offset` evidence command. **Decisions:** canonical-UTC storage
  DEFERRED (needs authoritative per-broker IANA tz — do not rewrite history); Daily-window KEPT STABLE (recommend
  broker-trading-day frame); drawdown stays realized-trade (recommend adding equity-drawdown once the ledger fills);
  historical FX = USD-only (non-USD curve points PARTIAL). **Adversarial review** (5 dims): HIGH (curve used the
  never-populated account currency → non-USD summed as USD) + 6 MEDIUM + 2 LOW all fixed/documented. Tests: analytics
  equity 29 + full analytics+trading **425** green; frontend build + 358 vitest green. Estate 25/35/36 read-only
  untouched; nothing manufactured. Branch `feat/equity-snapshot-ledger`.
- **2026-09-28 - P0 DASHBOARD FINANCIAL CORRECTNESS — MERGED + DEPLOYED + BROKER-RECONCILED =
  `DASHBOARD_FINANCIAL_ANALYTICS_BROKER_RECONCILED`.** #432 merged squash → main `202acab`; deployed backend +
  ingest worker (rebuilt `guvfx-prod-guvfx-backend`, new image `85e0456e`, rollback `rollback-pre432`=`187e1f83`;
  recreated `guvfx-backend` + `guvfx-mt5-trade-ingest-worker`, both on the new image; frontend untouched;
  `migrate --check` CLEAN — no migrations). **Production reconciliation (read-only, support@):** ALL scope now shows
  per-account net 25=-7964.74 / 35=+10.41 / 36=**+9.65** (was all $0), Daily realized **+282.06** (262.00+10.41+9.65),
  Net PnL -7944.68 (independent recompute MATCH), 480 trades 50.42% win / PF 0.794, equity Σ=142,056.31==aggregate;
  Taurex 36 reconciles EXACTLY to the broker terminal (1.19+3.07+5.39=9.65, balance 50,009.65). Per-account scopes
  distinct (474/3/3), IDOR 404, Open Trades honest empty, POST 405. **Regression:** 25/35/36 identity/state/
  assignments/magic (1000000010/16/19)/EXECUTION_READY intact, catalogue v2 ACTIVE, latest trade id1730 unchanged
  (nothing manufactured), MAGIC flags OFF. Follow-ups (latent) tracked in KNOWN_ISSUES.
- **2026-09-28 - P0 DASHBOARD FINANCIAL CORRECTNESS — stage-filter root cause fixed + adversarial hardening.**
  Sponsor reported the ALL-accounts dashboard showing Daily/Net PnL/WinRate = $0 despite the Taurex terminal showing
  3 closed XAUUSD trades (≈9.65, balance 50,009.65). **Diagnosed (read-only), not cosmetically patched.** ROOT
  CAUSE: the portfolio analytics filtered `Trade.source_stage='LIVE'`, but `source_stage` is a comment-tag
  classifier (default `UNKNOWN`) and EVERY real broker-ingested trade is `UNKNOWN` (only 2 rows estate-wide are
  LIVE) → filtered to 0 → $0. NOT an ingestion gap, NOT timezone: the trades are in GuvFX (acct36 Trade 1722/23/24 =
  1.19+3.07+5.39 = 9.65 exact; acct35 10.41; acct25 -7963.75 lifetime), and broker-truth read directly from each
  identity-firewalled bridge reconciles broker↔GuvFX↔balance for all three; the $50k demo deposits are MT5 BALANCE
  deals (type 2), never Trades, so they contribute 0. **FIX:** default the portfolio analytics stage to `ALL` (no
  source_stage filter), matching the established trade-history endpoint; definitions documented (Daily = today's
  realized broker P/L; Net = lifetime realized; metrics = broker-trade based). **Adversarial financial review** (5
  dimensions, verified) → also fixed: **H-CURRENCY** the realized path now uses the OBSERVED snapshot currency (the
  H1 guard was inert because `account_currency` is never populated → a non-USD account would have summed as USD;
  now degrades to PARTIAL consistent with the balance path); **M-DEDUP** deal-ticket dedup added to BOTH
  `build_positions_from_deals` copies (a paginated/overlapping snapshot can no longer double-count profit);
  **M-DRAWDOWN** deterministic `("close_time","id")` ordering. Documented follow-ups (latent, no impact today):
  broker-time-stored-as-UTC daily window (platform-wide), member-local daily, win-rate breakeven rule cross-screen,
  builder-copy merge, portfolio equity curve = REQUIRES_SNAPSHOT_LEDGER (see KNOWN_ISSUES). Tests: analytics
  portfolio 53 + position/trade ingest + full analytics+trading 396 green. Branch `fix/dashboard-financial-stage-filter`.
  Estate 25/35/36 read-only untouched; nothing manufactured.
- **2026-09-28 - PORTFOLIO DASHBOARD (#431) — MERGED + DEPLOYED + PRODUCTION-CERTIFIED =
  `MULTI_ACCOUNT_PORTFOLIO_DASHBOARD_CERTIFIED`.** After the adversarial fixes (entry below), CI went RED on one
  frontend test (`localization.test.tsx` asserted "Wayond WIM Strategy", which only rendered in the removed "Your
  Strategies" card — classification C, NOT the localStorage class: CI Node ran 357/358). Fixed by re-sourcing that
  proper-noun coverage from the new Open Trades panel (mock returns one position attributed to the strategy) — not
  weakened. Re-verified locally (Node-25 jsdom worked around with `--no-experimental-webstorage`): full frontend
  suite 358/358, lint 0 errors, build OK. **CI GREEN + CLEAN on `87b63a0`** (backend, frontend, governance,
  market-data, research). **Merged squash → main `379f000`** (merge commit). **Deployed** to prod: VPS `guvfx-app`
  pulled `379f000`; rollback images tagged `rollback-pre431` (backend `63189ae8`, frontend `088952`); rebuilt via
  manual `docker build` (these compose services have `image:` only, NO `build:` — `compose up --build` is a no-op)
  then `docker compose up -d --force-recreate --no-deps guvfx-backend guvfx-frontend` (workers/listener/postgres
  untouched). New live images: **backend `187e1f83`, frontend `f9029baa`**; `migrate --check` CLEAN (no migrations
  in #431); `/api/analytics/portfolio/{summary,open-trades}/` return 401 unauth (routes live), frontend 200.
  **Phase-24 cert (read-only APIClient as support@ id29 against live data):** ALL scope = 3 accounts (25 IS6/Hosted
  ••••2587, 35 Pepperstone ••••5672, 36 Taurex ••••7146), USD, equity Σ=142,056.31 == aggregate (balance likewise),
  metrics independently recomputed MATCH, 3 trading/0 not-trading; per-account scopes return only that account with
  its own equity (42,036.25 / 50,010.41 / 50,009.65, scope_echo correct) — selector re-scopes everything, no leak;
  IDOR foreign acct 34 → 404/404; Open Trades count 0 (honest live empty — no positions, none manufactured);
  POST → 405. **Phase-25 regression:** 25/35/36 identity/servers/TRADING state/assignments (magic 1000000010/16/19,
  LIVE, active, allocated 25th–27th) intact; workspaces `exec_enabled=True` EXECUTION_READY (authorized Aug17/Sep27);
  catalogue **v2 ACTIVE** (servers_v2); latest trade id1730 created 05:34/closed 08:48 (before the ~15:00 work);
  MAGIC SEND/READ/ENFORCE all unset (OFF) — unchanged. Observation-only; no execution/mutation/catalogue/magic/sizing
  surface touched. Residual follow-ups in KNOWN_ISSUES (legacy balance/balance-ops global-fallback deprecation;
  per-account read parallelisation; per-account trading-health; real FX feed).
- **2026-09-28 - PORTFOLIO DASHBOARD (PR #431) — ADVERSARIAL HIGH/MEDIUM FIXES APPLIED (pre-merge).** The
  multi-account portfolio dashboard + live Open Trades (observation-only, `f59b4ee`) went through a Phase-22
  adversarial review that returned 3 HIGH + 6 MEDIUM. All fixed on `feat/portfolio-dashboard` before merge:
  **H1** realized-P&L path is now currency-honest — `portfolio.py` partitions non-USD accounts OUT of the sum and
  a mixed trade-currency withholds the money block (`basis="PARTIAL"`, `excluded_accounts`), never a
  mixed-denomination number; `daily_realized_pnl` returns `(value|None, basis)`; `account_net_pnl` returns None
  when not a trustworthy USD figure. **H2** the scope selector now drives the WHOLE dashboard — per-account
  Equity/Daily/Performance are fetched by a `[primaryAcct.id]`-keyed effect and trusted only when the result's
  account id matches the scope, so a non-primary selection can never show the previous account's money. **H3** in
  ALL scope the Performance Snapshot is computed from `aggregate.metrics` (whole portfolio) and every card is
  scope-labelled ("Whole portfolio · N accounts · USD, realized" vs "Selected account · realized"). **M1** the
  top-level floating-P/L aggregate preserves per-account PARTIAL/STALE (`portfolio_open_pl`), surfacing unreadable
  accounts instead of reporting "USD complete". **M2** the new open-positions reader tightens the identity firewall
  on the endpoint-less LEGACY global-agent path (`require_server=True` + refuse a missing observed server) —
  per-tenant reads (the whole certified estate) are byte-identical. **M3** the open-trades payload row list is
  bounded (`_MAX_OPEN_ROWS=300`, honest `truncated`/`count`). **M4** the panel distinguishes loading from
  confirmed-empty. **M5** a 481–768px responsive breakpoint stops the account summary overflowing. **M6** ALL scope
  surfaces the state mix ("N trading · M not trading") and Setup follows the selected account. Dead remnants of the
  replaced "Your Strategies" card removed (stratPerf/health/stageFor/assignments fetch). Tests: **43** portfolio
  (+11 new for H1/M1/M3) and **388** analytics+trading green; frontend build + parity green; **9** OpenTradesPanel
  tests green (352/358 vitest; the 6 fails are the known Node-v25 jsdom `localStorage` GOTCHA, green in CI). Estate
  25/35/36 untouched (read-only endpoints; no execution/mutation/catalogue/magic/sizing surface). Residual
  follow-ups → KNOWN_ISSUES (balance/balance-ops legacy global-fallback deprecation; per-account read
  parallelisation; per-account trading-health).
- **2026-09-28 - BROKER CATALOGUE HARDENING MERGED+DEPLOYED + TAUREX v2 ACTIVE.** #429 merged `9f38cbb`, backend
  redeployed (`63189ae8`), migrations 0002+0003 applied (0003 re-stamped legacy v1 → strong `servers_v2`; v1
  integrity True, Pepperstone/IS6 still resolve — no prod break). Adversarial 2nd-pass fixed (sanitiser verdict
  bound to bytes, artefact locking, host_relpath/ref in manifest, reject-legacy, server-ownership, rollback parity).
  **Taurex rebuilt through the hardened pipeline and activated** = `PR_D_TAUREX_PRESEED_HARDENED_AND_ACTIVE`: fresh
  bound sanitiser verdicts (login 830227146 absent 8 encodings), fresh v2 approvals (staff id2), host `versions/v2/*`
  staged + read-back attested, deterministic build (manifest `839a194a…`), `activate --label v2 --require-certified`.
  **v2 ACTIVE (algo servers_v2, integrity True, rollback_to=v1); v1 RETIRED.** Taurex-Demo preseeds for new
  provisioning; Taurex-Live→native (DEMO-only); Pepperstone/IS6 preserved; unknown→native. Estate 25/35/36
  armed/flat/unchanged (asn/magic/sizing/broker intact); catalogue activation caused no terminal restart. Residual
  follow-ups (Amber): HMAC manifest, DB-trigger immutability, real `--attest-host` transport. 40-broker programme =
  waves (roadmap).
- **2026-09-28 - BROKER CATALOGUE HARDENING (generic, for the Wayond 40-broker scale) + PR D #428 MERGED
  (activation HELD).** PR D #428 merged `201b910` (Taurex DEMO tests+docs+credential-free proof); **production v2
  activation HELD (Sponsor: harden first)** → live catalogue stays v1 ACTIVE (only v1, 0 Taurex artefacts/approvals,
  25/35/36 unchanged) = `PR428_MERGED_ACTIVATION_HELD`. **Hardening (`feat/broker-catalogue-hardening`):** manifest
  now binds bytes+servers+size+kind+sanitisation (strong algo `servers_v2`, per-version `manifest_algo` keeps legacy
  v1 `1df73667` verifying → NO prod break); model-layer immutability (artefact save-guard on non-DRAFT + admin
  readonly + resolution manifest re-verify → native on tamper); reusable content sanitiser (`sanitiser.py`, byte
  identity scan 8+ encodings + entropy, bounded) wired as an activation gate; approval binds exact sha/size/servers;
  single-APPROVED build (no last-write-wins); server-name uniqueness (build+activate); atomic activation transaction
  with `--attest-host` host read-back + `--allow-byte-change` carried-over guard; `rollback_catalogue_version`.
  47 broker_catalogue tests (full activation/mutation/sanitiser/collision/attestation/rollback matrix) + sanitiser
  units; migration `0002` (additive `manifest_algo`). 40-broker roadmap: VERIFIED Taurex/Pepperstone/IS6; rest
  NEEDS_CAPTURE (no ids invented). Then (post-merge) Taurex v2 via the hardened pipeline.
- **2026-09-28 - PR B (#426) MERGED+DEPLOYED + PR C windowless launcher (member launch).** *PR B (#426, merge
  `d30a713`):* provisioning UX + bounded/single-flight polling + genuine false→true terminal-ready notification +
  deterministic `customer_notifications` health test. Frontend-only prod change (backend diff was TEST-only →
  backend NOT redeployed). Frontend rebuilt from the authoritative git checkout `guvfx-app/frontend` (NOT the
  stale `guvfx-prod/frontend` scratch dir) → image `sha256:088952…39adb3`; rollback image tagged
  `guvfx-prod-guvfx-frontend:rollback-pr425-7d8bd7c` (`sha256:15ad4b4e…bb6f65`). Accounts 25/35/36 byte-identical
  pre/post (all TRADING/armed/flat). *PR C (`fix/launcher-windowless-shell`):* the member-visible black
  "LAUNCH-VERDICT …" console. **Root cause PROVEN from the host artefact (RULE 11 controls):** deployed
  `C:\GuvFX\launcher\guvfx_launch.exe` (built 2026-08-24, hash `CE209728…`, matches manifest) is PE subsystem
  **3=CONSOLE**; the source was already the windowless (`/target:winexe` + Event Log) design since commit
  `180538f` but was never rebuilt. Fix: rebuild the SAME source GUI-subsystem (proven on host: `subsystem=2`,
  new file SHA `C9608C6F…`, AppLocker hash `0xC64F784B…`), re-pin manifest + AppLocker; add reproducible
  `deploy/hosted-launcher/Build-GuvfxLauncher.ps1` (fails closed on non-GUI); harden `Verify-GuvfxNativeLauncher.ps1`
  + `slot_preparation` gate with `subsystem_is_gui` (fail-closed → a console launcher can never be re-certified;
  proven: the hardened gate REJECTS the live console binary, `reason=native_launcher_invalid`). Accounts using the
  launcher: 30/31/33/34/35/36; account 25 points at its own terminal64 directly (never showed a shell). No
  security-logic rewrite; all invariants preserved. **DB/Django/GUAC secrets were exposed to the session transcript
  via `docker compose config` — see rotation item.** **PR C CERTIFIED 2026-09-28: host-installed (launcher subsystem
  3→2/GUI, `C1A97266…`; manifest+AppLocker+ACL re-pinned; daemon verify + backend gate `292e33d4` require
  `subsystem_is_gui`), all 6 verify true for 35/36, negative tests pass, and Sponsor human visual acceptance PASS on
  Account 35 (Pepperstone) + Account 36 (Taurex) — MT5 opens, no shell → `PR_C_WINDOWLESS_LAUNCHER_CERTIFIED`.
  Estate 25/35/36 unchanged. Next: PR D Taurex broker preseed.**
- **2026-09-27 - WAYOND MARKETPLACE AVAILABILITY + ASSIGNMENT-SCOPED RISK UX (P1 member launch).** Fixes the
  two product-model issues Nuno found: (Issue 1) marketplace strategies were filtered by OWNERSHIP not
  availability — support@ saw only its own "Wayond WIM" copy #10 because the account picker used owner-scoped
  `listMyStrategies`, and "Wayond WIM" exists as 3 per-user copies (#8 nuno/#10 support@/#15 beta); (Issue 2)
  Configure opened the global strategy definition, not the account-specific assignment config. **Backend:**
  additive `Strategy.is_marketplace` (bool, default False, db_index, migration `0015` add-with-default → #8/#10/#15
  all PRIVATE, #10/#16 untouched; READ-ONLY in serializer so no self-publish); `assert_assignment_ownership` now
  allows a strategy that the user OWNS **or** that is PUBLISHED (`is_marketplace`) — account ownership stays
  strict (foreign account always denied); `StrategyAssignmentViewSet.get_queryset` scoped by `account__user` (an
  assignment belongs to the account owner, so a published-strategy assignment is visible/manageable); new
  read-only `StrategyViewSet.assignable` action (own + published) for the picker; **StrategyViewSet CRUD stays
  owner-scoped → a customer can't edit a published definition (Phase 10, already enforced, verified).** Authoritative
  sizing = `AssignmentLegSizing.lot_per_leg` via the existing `PUT /api/strategies/assignments/<id>/leg-sizing/`
  (0.40 = SignalSourceConfig split; risk_% NON-authoritative → not exposed). **Frontend:** account picker uses
  `assignable` (own + published, `is_marketplace` label); NEW assignment-specific route
  `/accounts/[id]/strategies/[assignmentId]` → `AssignmentConfigContent` (strategy name + broker identity +
  status + real per-assignment lot control, shows Account 35's actual 0.01, not a blank global risk field);
  Configure now points there (not `/strategies/[id]`). Tests: `strategies/tests_marketplace_availability` (13) +
  `tests_assignment_ownership` updated; frontend `account-strategy-mgmt` (+config/availability). 393 backend OK;
  build/parity/eslint green. **GOVERNANCE: mechanism only — I did NOT publish any prod strategy (Phase 2 "do not
  auto-publish"); publishing Wayond WIM is a governed one-liner surfaced for Nuno.** Watcher still armed READ-ONLY.

- **2026-09-26 - WAYOND ACCOUNT-SCOPED STRATEGY MANAGEMENT + MEMBER UX (P1 member launch).** Fixes the
  production issues Nuno found (Manage no-op / Manage reload / implicit strategy assignment / Activate-Deactivate
  ambiguity) + closes an assignment-API IDOR asymmetry. **Backend:** (1) `strategies/assignment_service.py`
  (NEW) — `assert_assignment_ownership` requires BOTH axes (caller owns the TradingAccount AND the Strategy),
  bypass on `is_superuser` to match `get_queryset`'s read scope (adversarial-review fix: was `is_staff`, a
  write-widening asymmetry); `initialize_new_assignment` = the ONE canonical completion (seed 0.01 sizing +
  deterministic magic, both idempotent/immutable). (2) `StrategyAssignmentViewSet` — `perform_create` now
  both-axis + canonical-init; NEW `perform_update` re-validates both axes (closes PATCH repoint IDOR); NEW
  `perform_destroy` asserts ownership; `marketplace_assign` routed through the same initializer for parity.
  (3) `StrategyAssignmentSerializer` +read-only `strategy_name`/`lot_per_leg` (display only). (4)
  `trading/views.set_active` hosted branch: **STOP trading always succeeds** (never blocked by an unhealthy
  runtime — START still requires runtime-ready); zero-active allowed. (5) `entitlement-summary` +`switch_enforced`
  (so the STANDARD switch confirm gates on real backend enforcement, not `account_mode`). **Frontend:**
  `/accounts/[id]` now renders `AccountManageContent` (account-explicit, gated per-user on `broker_accounts_ux`,
  NOT the legacy build flag; member facts + Open MT5 / Manage strategies / Start-Stop trading / Myfxbook; no infra
  terms); NEW `/accounts/[id]/strategies` → `AccountStrategiesContent` (lists this account's assignments, Add a
  strategy the member owns to THIS account only, Remove — multiple strategies per account, no limit);
  Activate/Deactivate → **Start/Stop trading** copy; `SwitchActiveDialog` gated on `switch_enforced`; broker-naming
  helper `brokerLabel`/`accountTitle` in `broker-status.ts` derives the real broker identity from authoritative
  server metadata so the IS6 account shows "IS6 Technologies" not "Hosted Workspace" (presentation-only, NO
  account mutation, no IS6 hardcode). Tests: backend `tests_assignment_ownership` (IDOR matrix) +
  `tests_set_active_stop`; frontend `account-strategy-mgmt.test.tsx` + updated `multi-account`/`redirect`. 2-agent
  adversarial review (1 LOW fixed, 1 CLEAN). NOT-mutated: Account 25/#10 + Account 35/#16 (magic/sizing/active
  untouched); MAGIC READ/ENFORCE OFF; natural-signal watcher still armed READ-ONLY.

- **2026-09-26 - WAYOND SUPPORT@ ACCOUNT B — login CERTIFIED; concurrent routing wired (NO new code);
  Phase-6 adversarial tests added.** support@ (user 29) now runs TWO concurrent DEMO broker accounts.
  (1) **Account B (TradingAccount 35) broker login CERTIFIED** — `62145672` / `PepperstoneUK-Demo` /
  Pepperstone / DEMO, CONNECTED, `margin_mode=2` (RETAIL_HEDGING), `accounts.dat` present, one terminal in
  `C:\GuvFX\accounts\35`. Human entered the demo password directly in MT5 (never in chat). Visual positive
  control PASSED → **HOSTED_REMOTEAPP_MULTI_ACCOUNT_ISOLATION = CERTIFIED** (25→guvfx_u_25/session7/
  accounts\25; 35→guvfx_u_35/session14/accounts\35, concurrent + isolated). (2) **Account B StrategyAssignment
  created + armed** — asn **#16** on strategy "Wayond WIM Strategy", `AUTO_DEMO`/stage `LIVE`/
  `signal_source=ti_signals`/`is_active=True`; deterministic magic **1000000016** (= 1e9+16, via
  `allocate_magic`, distinct from A's 1000000010, reserved band); **EXPLICIT conservative sizing
  `AssignmentLegSizing.lot_per_leg=0.01`** (NOT inherited from A's 0.40 engine-default); Account 35 activated.
  (3) **Concurrent routing needs NO new code** — the ADR-0020 fan-out (`_resolve_targets`,
  `MULTI_ACCOUNT_ROUTING_ENABLED=1`) now returns `[(16,35),(15,33),(10,25)]`; Account 35 has its own
  `HostedExecutionEndpoint :8804 READY`. **Account A (asn #10) fully unchanged** (magic 1000000010, no sizing
  row, still active, Myfxbook untouched). (4) **Phase-6 adversarial routing tests** — new
  `execution/tests_support_two_account_fanout.py` (13 tests): same-user two-account fan-out, per-assignment
  deterministic magic + immutability of A on B-add, per-account job/assignment binding (prod-accurate:
  dual-write ON, magic-send OFF) + per-account payload magic never crossed when armed, per-assignment sizing
  divergence (A source-global vs B explicit 0.01), injection resistance, and **N=5 / N=20 scalability proving
  NO_NEW_ARCHITECTURE_FOR_ACCOUNTS_3_TO_5**. 129 tests OK (new + 6 adjacent suites). MAGIC READ/ENFORCE stay
  OFF. **PENDING:** natural-signal 2-account execution certification (do NOT manufacture a signal) +
  Telegram/Myfxbook-B attribution.

- **2026-09-26 - WAYOND FAST-TRACK POC — C4 + per-user enforcement DEPLOYED DARK; support@ at activation
  boundary.** Sponsor fast-track (support@ ONLY → 2 concurrent DEMO accounts). (1) **C4 (#409) merged +
  C1–C4 DEPLOYED to prod DARK** — prod was behind at #404; pulled main, rebuilt the backend image, applied the
  single additive-nullable migration `trading 0017` (myfxbook), recreated `guvfx-backend` +
  `guvfx-mt5-trade-ingest-worker`. Verified inert: `enforcement_enabled()`→False, account 25 intact (magic
  1000000010), live listener + order workers NOT restarted, API/frontend 200. The one execution-path change in
  the deploy gap (#405 `DEAL_ENTRY_INOUT` quarantine) is dormant on the all-hedging estate (acct 25 & 33
  margin_mode=2). Rollback images `rollback-preC4WAYOND` / `rollback-prePERUSER`. Frontend multi-account UX
  stays behind the OFF global build flag (member-launch gate). (2) **Per-user enforcement scope (#410) merged +
  DEPLOYED DARK/INERT** — `enforcement_enabled(user)` = master kill (`CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED`,
  default ON; explicit off = kill-all) AND a per-user grant (`concurrent_accounts_enforcement` EntitlementOverride,
  empty allowlist ⇒ nobody). All 6 call sites user-scoped; `grant_/revoke_concurrent_enforcement` = the
  reversible activation mutation (no schema change). 17 adversarial tests + 2 clean reviews; full suite 4754 OK;
  deploy inert (0 grants estate-wide). (3) **support@ entitlement → CONCURRENT/5** via 3 reversible
  EntitlementOverride rows (account_mode, concurrent_broker_account_limit=5, max_trading_accounts=5); proven
  inert (`enforcement_enabled(29)` STILL False, zero trading/strategy/magic change). **STOPPED at the support@
  activation boundary** (before granting per-user enforcement / creating Account B). Exact single activation
  mutation: `grant_concurrent_enforcement(user 29)`. Account B then via C3 add → human Pepperstone DEMO login
  (WAITING_FOR_LOGIN). RemoteApp isolation CERTIFIED (structural + host `icacls`); 2-live-terminal coexistence
  INTERACTIVE_PENDING.

- **2026-09-26 - PHASE C — C4 customer-visible multi-account model DARK — branch
  `feat/concurrent-accounts-ux`.** Additive, DARK (`CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` OFF), NO
  migration of any protected account, NO money-path, MAGIC READ/ENFORCE untouched. Backend: `TradingAccount`
  gains 3 Myfxbook METADATA fields (`myfxbook_url`/`myfxbook_system_id`/`myfxbook_enabled`, migration `0017`,
  all nullable/defaulted, NO credentials); `TradingAccountSerializer` adds `masked_account_number` (last-4)
  + `active_strategy_count` (owner-scoped N:M) + exposes `readiness_provider`/myfxbook fields; new read-only
  `entitlement-summary` action (Active N / limit + owned N / limit, `request.user` only); `set_active` beta
  branch applies STANDARD (one-active-per-user) / CONCURRENT (up-to-limit) semantics ONLY when armed —
  flag-OFF path is the byte-identical legacy plain flip and NEVER arms execution. `mt5/views.py` View-MT5 is
  now account-EXPLICIT via `_resolve_launch_account` (owner-scoped `account_id`; cross-user/unknown → 404;
  no-selector fallback preserved) on both `Mt5DesktopLinkView` + `Mt5LaunchApplyView` — the deferred launch
  `.first()` is removed. Telegram attribution: `_safe_payload` derives `broker` SERVER-SIDE from the
  owner-scoped account (never caller-trusted — made structural: caller `broker` is dropped unconditionally,
  re-set only from the account), notifications render Broker + MASKED account + strategy-from-FK. Frontend:
  `AccountCard` (strategy badge, Demo/Live, View MT5, Manage strategies, http(s)-only Myfxbook link,
  Activate/Deactivate), `BrokerAccountsContent` (entitlement header "Active N / limit" vs "only one can
  trade", account-explicit View MT5, STANDARD switch-confirm modal `SwitchActiveDialog`), broker types +
  `broker-api` clients (`getEntitlementSummary`/`setAccountActive`/`openMt5Desktop`). 3-agent adversarial
  review (IDOR + secret/DARK + frontend isolation): all CLEAN, fails-closed, no secret crosses the boundary,
  DARK confirmed; two LOW items actioned (broker structural guard; client scheme guard) — the raw
  `account_number` still in the serializer is pre-existing/out-of-scope (owner-scoped; other pages depend on
  it). Tests: 16 new backend (`trading/tests_c4_multi_account.py`) + 9 new frontend
  (`multi-account.test.tsx`) + 2 masked notification tests; full backend suite 4736 OK (1 skip), frontend
  build green. Enforcement stays OFF; awaiting C5 (support@ migration, hard-rollback gate).

- **2026-09-25 - PHASE C (Concurrent Broker Accounts) — C0 collision audit + C1 entitlement model DARK —
  branch `feat/concurrent-accounts-entitlement`.** Product: 1 GuvFX user → N broker accounts → concurrent MT5
  (initial entitlement 5, config-scalable to 10/20/50). **Sponsor decisions: Direction A (KEEP per-account
  Windows SID `guvfx_u_<account_id>` — the codebase already is "N SIDs per user"; do NOT collapse to 1-SID-
  per-user); isolation cert = SEPARATE packet; build C1 now.**
  - **C0 collision map (read-only, 7-agent audit):** the runtime/isolation/execution/strategy layers are
    already keyed on `TradingAccount.id`, so N accounts/user already yields N isolated identities/runtimes/
    endpoints/magics. Blockers are narrow: (1) cap math `account_service.py:85` `min(10,…)` + counts total-not-
    active + dead `EntitlementOverride`; (2) one-workspace-per-user funnel `hosted_workspace/provisioning.py:
    151-180`; (3) `BETA_MAX_ACTIVE_PER_USER=1` `beta_capacity.py:28`; (4) onboarding `.first()` funnels; (5) the
    DARK per-node single-tenant gate (blocks co-residency until the isolation cert). REUSE as-is: Phase A/B
    magic, per-account pin, per-tenant endpoint, StrategyAssignment N:M, HostedMt5Workspace-per-account,
    observe/liveness/recovery. Full design in `docs/` handoff / scratch `PHASEC_C0_DESIGN.md`.
  - **C1 built (additive, DARK, NO migration):** `billing/entitlements.py` +`account_mode` (STANDARD/CONCURRENT)
    +`concurrent_broker_account_limit` (default 1; pro/advanced/beta=5) on the Entitlements dataclass +
    `AccountMode` +`resolve_effective_entitlements(user)` (layers active EntitlementOverride → FIXES the dead
    override path). New `trading/account_entitlement.py`: owned/active tombstone-aware counts + effective limits
    + `check_can_add_account`/`check_can_activate` + `enforcement_enabled()` flag
    `CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` (default OFF). `account_service.py` add-account cap routed through
    the new helper ONLY when the flag is ON; flag-OFF path is byte-identical to today. Tests: 21 new (entitlement
    model/override + helpers/flag). No money-path change; per-account SID/magic/pin untouched. PR #406 merged.
  - **C2 built (branch `feat/concurrent-accounts-funnel`, additive/DARK/NO migration):** re-scoped the two named
    one-account-per-user gates to consume the C1 entitlement. `hosted_workspace/provisioning.py
    request_hosted_workspace`: flag-OFF keeps one workspace/user (byte-identical); flag-ON allows up to the user's
    OWNED entitlement, idempotent on the canonical `(login, server)` pair, `check_can_add_account` inside the
    user-row lock, new `REQ_LIMIT_REACHED`. `terminal_provisioning/beta_capacity.py reserve_beta_slot`: per-user
    active cap `BETA_MAX_ACTIVE_PER_USER=1` → entitlement `effective_concurrent_limit` (STANDARD=1, CONCURRENT=
    configured/override) only when armed, fail-safe to 1; global pool cap `BETA_MAX_ACTIVE_RUNTIMES` config-driven
    (default 5) at BOTH `reserve_beta_slot` AND the entry gate `billing/beta.runtime_capacity_available`.
    Adversarial review (3-agent) → fixed: entry-gate config wiring, `(login, server)` idempotency key, stronger
    tests (real-threads armed race, different-per-user-limits, entry-gate raise, same-login/different-server).
    Tests: +17. Full suite green. `CONCURRENT_ACCOUNTS_ENFORCEMENT_ENABLED` stays OFF; no production state touched.
  - **C3 built (branch `feat/concurrent-accounts-add`, additive/DARK/NO migration):** Add Broker Account. New
    `POST /api/hosted-workspace/accounts/add/` (`OnboardingAddBrokerAccountView`) delegates to the SAME certified
    `request_hosted_workspace` service (no second provisioning architecture); the existing scheduler drives
    `prepare_hosted_slot` per NEW workspace (never pre-provisions the entitlement max); supports different brokers/
    servers + DEMO/LIVE; returns `{trading_account_id, workspace_uuid}`. Removed ambiguous user-level `.first()`:
    `_own_workspace` now account-explicit (`workspace_uuid`/`account_id`, fail-closed on N>1 ambiguity, malformed
    uuid→404 not 500); confirm/authorize/bind/journey via `_resolve_or_error`; `onboarding/services.py`
    `_resolve_onboarding_account` account-explicit BUT DARK-gated (legacy `.first()` while OFF — a user can already
    hold N TradingAccounts today, so ambiguity-refusal only when armed). `TradingAccount.id` = internal selector;
    login+server = broker identity/pin (unchanged). Per-account independence reused (per-workspace runner
    try/except/continue). 3-agent adversarial review → fixed a HIGH DARK-regression (ambiguity refusal was un-gated)
    + a 500-on-malformed-uuid + strengthened tests (exact-account resolution, authorize IDOR, DARK endpoint).
    +30 adversarial tests (first/2-5/6th/same-login-diff-server/diff-brokers/DEMO+LIVE/idempotency/final-slot race
    (real threads)/cross-user account-id+workspace-uuid IDOR/sibling-failure isolation/tombstone). Full suite green.
    Deferred+noted: `mt5/views.py` launch `.first()`→C4; `check_can_activate` wiring→C7. `CONCURRENT_ACCOUNTS_
    ENFORCEMENT_ENABLED` stays OFF; no production account created/provisioned/migrated.

- **2026-09-25 - PHASE B2: MAGIC_SEND PRODUCTION-CERTIFIED (support@ + beta demo).** DUAL_WRITE stays ON;
  READ/ENFORCE/symbol-conflict OFF. Allocated magic ONLY for assignment #10 (support@ → **1000000010**) + #15
  (beta → **1000000015**) via the per-assignment `allocate_magic` (NOT the bulk command). Enabled MAGIC_SEND by
  recreating the listener (ad-hoc docker-run, zero-drift env-file `wayond-listener-magicsend.env`; rollback =
  stopped `guvfx-wayond-listener-preMAGICSEND`). Certified on a NATURAL T1 signal (16:35 UTC): both accounts'
  broker deals carried the sent magic → `Trade.magic_number` = 1000000010/1000000015 (broker readback proven),
  `Trade.strategy_assignment` = 10/15, comments/sizing unchanged, cross-account 0, no band-magic leak, CZ #7/#8
  magic NULL. Verdict `MAGIC_SEND_PRODUCTION_CERTIFIED_SUPPORT_BETA`. Backend magic_send stays False (listener =
  the only natural-path sender). Rollback = flag-off (magic stays allocated as stable identity).

- **2026-09-25 - WINDOWS MT5 CAPACITY ASSESSMENT (read-only).** ONE box (100.79.101.19) hosts BOTH logical nodes
  (node1 CZ + node2 beta co-resident; shared 4 physical cores → limits NOT additive). 8 vCPU / 32 GB / 480 GB.
  Binding constraint = CPU correlated single-thread XAUUSD-tick bursts (RAM/disk hugely spare). Verdict
  `CURRENT_SERVER_SAFE_FOR_12_NOT_20`: safe ~12 box-wide, ceiling 16, configured 22 = RED; 20 accounts → split
  10+10 on two nodes (arch supports 1 login → N via User→TA 1:N + per-tenant endpoints + TerminalNode.rdp_host).
  RDS grace ~2026-12-07 = hard time-cliff. See `reference_windows_host_capacity` memory + `CAPACITY_RETURN.md`.

- **2026-09-25 - PHASE B1.2: ACCOUNT IDENTITY PINNING + MT5 DEAL LIFECYCLE HARDENING — branch
  `feat/account-pin-deal-lifecycle`, PR #405.** P0 prerequisite for MAGIC_SEND (stays OFF). Additive,
  fail-closed, dormant on the current all-hedging estate.
  - **Objective A (identity pinning) — verified ALREADY SATISFIED; NO code change.** Read-only production
    probe (unsaved `ExecutionJob`s, zero DB writes): every active account (CZ id1, support@ id25, beta id33,
    Brian id30, Patrick id31) is `readiness_provider=persistent_workspace`, `is_hosted_ws=True`, PROVISIONED
    non-admin `AccountProvisioning`; for OPEN/PLACE/PLACE_TEST/CLOSE/MODIFY the server-derived pin is injected
    (`require_identity_pin=True` + `expected_login`/`expected_server` + `windows_username`, all from the
    account, never from ticket/symbol/magic). Transport probe: all three of CZ/support@/beta resolve
    `order_transport_node_ok` (hosted=True) to their OWN READY per-tenant endpoint — never the global bridge,
    never cross-tenant. Bridge fails closed on pin mismatch/absence (`verify_mutation_identity`). **No CZ
    carve-out was added** — CZ is hosted + fully pinned; a carve-out would UN-pin it (the forensic's
    recommendation was refuted and rejected). Adversarial 3-agent review confirmed no unpinned mutation path
    for the current flag-ON state.
  - **Objective B (INOUT) — Phase-7 STOP honoured (schema NOT distorted).** A `DEAL_ENTRY_INOUT` (netting
    reversal) is unrepresentable in the single-row `Trade` schema. Both `build_positions_from_deals` writers
    (`mt5_trade_ingest_worker.py`, `trading/position_ingest.py`) now QUARANTINE (skip + loud greppable marker)
    any position group containing an INOUT deal, replacing the prior SILENT drop / corrupt row. Dormant on
    hedging (MT5 emits no INOUT under RETAIL_HEDGING). Full two-row INOUT schema returned as a gated design
    item. Tests: INOUT quarantine (both writers) + hedging same-symbol multi-strategy ownership through IN→OUT
    (close-deal magic=0 proves opening-deal sourcing) + account-identity-not-from-payload. Full backend suite
    green (4654, skipped=1). Prod regression: 1537 trades / 1516 attributed / 0 cross-account violations.
  - **DEPLOY DEFERRED (documented):** the quarantine is dormant, and the primary ingester
    `guvfx-mt5-trade-ingest-worker` runs a 2026-08-19 image (~5wk behind backend `df33826b`) so an isolated
    safe deploy is impossible without a large version jump. Merged to canonical source; lands on the next
    worker/backend rebuild, which is only needed when a netting account is onboarded. Flagged as follow-ups:
    worker image drift; hosted breakeven MODIFY-enqueue gap.
  - **VERDICT: `MAGIC_SEND_EXECUTION_FOUNDATION_CERTIFIED (scoped)`** for support@ + beta (confirmed HEDGING)
    under `HOSTED_PERSISTENT_MT5_ENABLED=ON`. MAGIC_SEND/READ/ENFORCE/symbol_conflict remain OFF; MAGIC_SEND
    is a separate Sponsor-gated packet. Gated before broadening/arming: confirm the flag-OFF global-bridge
    backstop (or lock the flag as a precondition); capture CZ/Brian/Patrick margin modes before deploying the
    quarantine or promoting CZ from AUTO_SHADOW to real orders.

- **2026-09-25 - PHASE B1: MT5 MARGIN-MODE AUTHORITY + MULTI-STRATEGY CONFLICT POLICY (DARK) — branch
  `feat/mt5-margin-mode-authority` (ADR-0050).** P0 prerequisite for MAGIC_SEND (still OFF). Additive/DARK
  backend + read-only host observer changes. (1) **Authoritative margin mode**: observer now reads
  `account_info().margin_mode` (native int, read-only `getattr`) → carried through the observation pipeline
  to new additive nullable `HostedMt5Workspace.proj_margin_mode` (migration `hosted_workspace 0011`);
  int→label (`RETAIL_NETTING=0`/`EXCHANGE=1`/`RETAIL_HEDGING=2`, else UNKNOWN) in
  `hosted_workspace/margin_mode.py`; strict + freshness-gated (`label_if_fresh`, 24h; stale→UNKNOWN). Health
  signal ONLY — never feeds the identity matcher / EXECUTION_READY gate / lifecycle state. Authority lives on
  the workspace projection, not TradingAccount (single authority). (2) **DARK conflict policy**
  (`execution/risk_controls.evaluate_symbol_conflict`, flag `STRATEGY_SYMBOL_CONFLICT_POLICY_ENABLED` default
  OFF) hooked in `signal_promotion._validate`: HEDGING allows independent same-symbol; NETTING/EXCHANGE/
  UNKNOWN/stale allow only if no *different* assignment owns the symbol, else fail-closed; promoting owner
  excluded (same-assignment multi-leg never trips); NULL-owner (manual/legacy) counts as foreign. Reason
  codes `multi_strategy_netting_symbol_conflict` / `exchange_mode_multi_strategy_uncertified` /
  `margin_mode_unknown_multi_strategy_conflict`. Flag OFF ⇒ `_validate` byte-identical (no query). (3)
  **Capability read-model** (`onboarding_read_model.capability_projection`): additive `margin_mode` /
  `multi_strategy` / `same_symbol_concurrent` / `capability_fresh`. Host observer scripts (`run_observer.py`,
  `Invoke-GuvfxObserver.ps1`) updated read-only + ASCII-only (RULE 9). Tests: `hosted_workspace.tests_margin_mode`
  (12) + `execution.tests_symbol_conflict` (18, incl. 5-account matrix); full backend suite green. **Gated/
  design-only** (see ADR-0050): live Windows-host observer redeploy + real-mode observation cert (Amber/Red);
  `DEAL_ENTRY_INOUT` ingest fix (touches Trade keying = ADR + no real data / RULE 11); mandatory identity-pin
  enforcement for legacy/CZ (money-path STOP). MAGIC_SEND/READ/ENFORCE remain OFF.

- **2026-09-24 (follow-up) - Wayond listener overlay made recreate-valid.** Deploy-time validation of
  the entry below found two pre-existing/authoring defects in the committed listener deploy definition
  (the overlay had never been used in prod): (1) `depends_on: db` named an undefined service — the prod
  base names its Postgres service `guvfx-postgres` — so `docker compose config` was invalid and a
  compose recreate would fail; fixed to `guvfx-postgres` (`config -q` now valid). (2) the RUNBOOK
  pre-recreate gate used `docker compose config | grep KEY:`, which never works because `config` does
  NOT inline `env_file` contents; replaced with a `config -q` validity check + an on-disk env-file
  key-presence check (names only, no values). CI guard added (`tests_wayond_listener_deploy`) against a
  bare `- db`. The backend sweep deploy (below) is unaffected; no runtime container changed.

- **2026-09-24 - PHASE A1 FORWARD-SAFETY: bounded ownership sweep + listener deploy hygiene (branch
  `feat/dual-write-forward-safety`).** DUAL_WRITE is live + healthy and the Sponsor ACCEPTED the historical
  attribution (1483 trades stamped, 0 cross-account, magics still NULL — NOT reverted). Two governance fixes,
  zero behaviour change to accepted data: (1) `sweep_trade_ownership` now bounds on `Trade.created_at`
  (ingestion time) within a rolling window `STRATEGY_OWNERSHIP_SWEEP_WINDOW_HOURS` (default 72h; fail-safe to 72
  on junk/`<=0`) so enabling/re-enabling DUAL_WRITE can never implicitly walk the back-catalogue — full-history
  attribution is now ONLY the explicit `backfill_execution_ownership` command (dry-run default; its docstring/
  help now designate it the `>window` tool). `created_at` (not `open_time`) keeps async-ingested trades in scope.
  (2) The listener overlay `deploy/wayond-listener/docker-compose.wayond-listener.yml` now loads the full env via
  `env_file: [wayond-listener.env, bridge-agent.env]`, and the hand-enumerated `environment:` block — which
  OMITTED `MULTI_ACCOUNT_ROUTING_ENABLED` / `RISK_MAX_DAILY_DRAWDOWN_ABS` / `HOSTED_PERSISTENT_MT5_ENABLED` /
  `GUVFX_AGENT_URL` / `GUVFX_WINDOWS_AGENT_BASE_URL` and (compose precedence) could shadow the file — is
  **REMOVED** (deletion called out), so a compose recreate reproduces the certified env with no dropped keys
  (RULE 5/8). New committed key contract `deploy/wayond-listener/wayond-listener.env.example` (names only) + CI
  test `execution/tests_wayond_listener_deploy.py`; RUNBOOK pins `--project-directory` + a presence-only
  pre-recreate config gate. No migration; MAGIC_SEND/READ/ENFORCE stay OFF. Tests: `SweepWindowTests` +
  window-precedence + config-check (full ownership module + full backend suite green). Next: PR → CI → merge →
  deploy (sweep + hygiene only) → ONE natural-signal forward cert; STOP before MAGIC_SEND.

- **2026-09-22 - PHASE A: DURABLE STRATEGY OWNERSHIP + MT5 MAGIC NUMBERS (DARK, all flags OFF).** Built the
  multi-broker/multi-strategy execution-ownership foundation on branch `feat/strategy-ownership-phase-a`
  behind four DARK flags, ALL default OFF -> byte-identical to today (ADR-0049). A0 forensic (read-only, zero
  mutation): magic is VIABLE — the deployed node1==node2 bridge (SHA `819E62B0`) already sets `request.magic`
  from the payload and exposes magic on deals/orders/positions; `Trade.magic_number` already persisted; live
  path is magic=0 / comment-only `WAY{plan}L{leg}`; NO drift. Schema (additive/nullable, NO NOT-NULL / NO
  DB-default): `StrategyAssignment.magic_number` (+`_allocated_at`, partial-unique registry + CheckConstraint
  `>=1e9`), `SignalExecutionPlan.strategy_assignment` FK, `Trade.strategy_assignment` FK (migs strategies 0014,
  execution 0033, trading 0016). Magic = deterministic `1_000_000_000 + assignment.id` (disjoint from legacy
  99xxxx/small-int; int32-safe) via `allocate_assignment_magics` (DRY-RUN default). Dual-write
  (`STRATEGY_OWNERSHIP_DUAL_WRITE_ENABLED`): plan.strategy_assignment (signal_planning), job.assignment
  (signal_promotion), Trade stamping (monitor-chain `stamp_ownership` step, §9 magic/comment matrix,
  fail-closed on conflict). Magic-send (`STRATEGY_MAGIC_SEND_ENABLED`, MONEY-PATH) adds payload `magic` on the
  DEMO real-order path only; never on shadow. Guarded owner-scoping primitive `execution/ownership.py`
  (`STRATEGY_OWNERSHIP_ENFORCE_ENABLED`, fail-open on legacy NULL) — worker wiring deferred to A6.
  `STRATEGY_OWNERSHIP_READ_ENABLED` reserved for A5. Backfill DRY-RUN `backfill_execution_ownership`. Tests:
  backend `manage.py test` = 4599 OK (skipped=1); new `execution.tests_strategy_ownership` = 27 adversarial;
  fixed a latent migration-test fragility (`tests_tb1_migration` now seeds via the historical model, as it
  already did for TradingAccount). NOT ENABLED: dual-write / magic-send / read / enforce are SEPARATE
  go-aheads (magic-send is money-path, Red-adjacent — needs host bridge verification + Nuno). make check:
  backend + governance + frontend-parity GREEN; 6 PRE-EXISTING frontend i18n/route test failures
  (support/login/dashboard localization) are unrelated (branch has zero frontend edits) and NOT fixed here.
  Rollback: flags OFF (written values inert) + reverse the 3 additive migrations; pre-deploy image tag
  `rollback-preOWNERSHIP`. See ADR-0049.

- **2026-09-18 - BRIAN + PATRICK LiveUpdate exe-immutability -> BRIAN_AND_PATRICK_RETRY_FULLY_CONTAINED.** Closed the
  P1 LiveUpdate-containment gap from 2026-09-17 using the **certified governed primitive** `APPLY_LIVEUPDATE_CONTAINMENT`
  (`host_executor.apply_liveupdate_containment` → `Contain-GuvfxLiveUpdate.ps1`, already deployed on the daemon, SHA
  `D514D8A9`) — the same control current provisioning applies at Stage 5a. Reconciled 30/31 (SIDs `…-1026`/`…-1037`,
  profiles present, **0 terminals, no accounts.dat**, servers.dat `A05DDD55`); captured before-ACL rollback sidecars
  `<exe>.preCONTAIN.sddl` for all 6 executables. Applied per tenant (each `ok:true, contained:true, profile_present_before`,
  no MT5 launch). **Verified** on `terminal64.exe`/`MetaEditor64.exe`/`metatester64.exe`: tenant-SID Deny
  `Write, Delete, ChangePermissions, TakeOwnership` present, **execute_denied=false, read_denied=false** (cannot
  overwrite/delete, retains Read/Execute; AppLocker authorizes MT5 by MetaQuotes **publisher**, not hash) + roaming
  `WebInstall`+`Terminal` staging deny present. servers.dat still `A05DDD55`, RemoteApp `guvfx_launch.exe` Cmd=1
  `/portable`, 0 terminals, accounts.dat absent — all unchanged. Versions left intact (containment, not version
  reconciliation): Brian `terminal64` 5833 / MetaEditor+metatester 6140; Patrick all 6182. GOTCHA: the executor
  `runtime_root` arg must equal the slot **base** `C:\GuvFX\accounts\<id>` (not the `\terminal` subdir) or `_confined`
  returns `confinement_mismatch`; Django reserved default = {1}. Regression clean (CZ/support@/beta unchanged;
  support@ already carried its own tenant-deny → provisioning contains live tenants, 30/31 were the predate gap;
  golden `CD7D15B5`, launcher `CE209728`, staged `AEB16835`, node2=12, catalogue v1 `1df73667`). Rollback per tenant:
  restore `.preCONTAIN.sddl` / remove the tenant Deny ACE. No repo/DB mutation; host mutation = tenant-confined ACLs on
  30/31 + rollback sidecars. Live single-terminal proof is at the customer's interactive launch (no creds); the
  duplicate **vector** is now removed. See [[project_brian_patrick_nuno_multistream]].

- **2026-09-17 - BRIAN + PATRICK IS6 ONBOARDING CLOSURE -> BRIAN_AND_PATRICK_READY_FOR_CUSTOMER_RETRY.** Read-only
  reconcile then bounded per-tenant catalogue reconciliation. Both bound to the same BrokerServer `ed113626` →
  `IS6Technologies-Live`, canonical_state `WAITING_FOR_LOGIN`, not armed, 0 assignments, no fabricated proj/confirm.
  Their runtimes predated Catalogue V1, so servers.dat were never-connected files (Brian `DB013E27`/69032; Patrick had
  drifted to `D6851B71`/69376). **Migrated both to the certified ACTIVE IS6 artefact `a05ddd55` (36528)** via the
  governed `run_catalogue_preseed` (resolves `IS6Technologies-Live` → is6 → `PRESEED_BROKER_ARTEFACT` primitive),
  read-back verified; per-tenant backups `servers.dat.preBPMIG.bak`. accounts.dat absent throughout (no completed
  login). **Patrick's duplicate recurred** — 2 orphaned login-less `terminal64` (LiveUpdate cascade) in disconnected
  session 9; `GuvFX_HostedClose_31` had stale PIDs; cleared by tenant-confined `Stop-Process` (verified `accounts\31`),
  stayed 0 across an observer cycle. **P1 finding — LiveUpdate containment gap:** `terminal64.exe` has **no Deny-Write
  ACE** on Brian/Patrick/**golden**, so LiveUpdate replaced Patrick's binary (now `5.0.0.6182`; Brian `5.0.0.5833`;
  golden `6073`). Not an onboarding blocker — AppLocker authorizes MT5 by the **MetaQuotes publisher** rule, not by
  hash — but a residual duplicate risk on first launch; recommend a bounded follow-up to apply exe-immutability to
  predate-containment tenants (not done here; packet scope was servers.dat + duplicate clear). Neither customer logged
  in → `AWAITING_CUSTOMER_BROKER_LOGIN`. Regression clean: CZ/support@/beta unchanged (support@/beta armed AUTO_DEMO,
  CZ AUTO_SHADOW), catalogue v1 `1df73667` (Pepperstone+IS6 SHAs ok), golden neutral `CD7D15B5`, live launcher
  `CE209728`, staged `AEB16835`, node2=12, #394 preserved. No repo/DB mutation; host mutation = 2 tenants' servers.dat
  + 2 backups + Patrick duplicate clear. Rollback per tenant: restore `.preBPMIG.bak`. **Fast-IS6 = YES, equivalent to
  a fresh customer** (identical certified servers.dat with resolved access points). See
  [[project_brian_patrick_nuno_multistream]].

- **2026-09-16 - WINDOWLESS NATIVE LAUNCHER: interactive-cert packet -> STAGED_INTERACTIVE_CERT_REQUIRED (production launcher UNCHANGED).**
  Pre-work: committed the Broker Catalogue V1 activation STATUS entry (`4186147`) + recorded the daemon
  unsigned-denial -> `unknown_key_id` masking as a **P2 observability** issue in `docs/KNOWN_ISSUES.md` (`ae0eb3e`, no
  fix). Reconcile clean (catalogue ACTIVE, support@/beta armed AUTO_DEMO, CZ AUTO_SHADOW, node2=12, Brian/Patrick
  inactive). Launcher facts (host-verified): live `CE20972842098322…` subsystem **3** (console) / AppLocker Authenticode
  `0xB572C264`; staged `AEB16835061DD860…9456` subsystem **2** (GUI) / AppLocker `0x661B21ED…` (both exact matches to
  the packet); manifest `.guvfx_launcher_manifest` pins `CE209728` (raw SHA); staged Authenticode not yet in effective
  AppLocker. **Provenance re-verified TRUSTWORTHY** (packet demanded not trusting the prior "unchanged" claim): a 4-lens
  adversarial audit + an on-host reflection **IL compare** of the staged binary against a fresh rebuild of the reviewed
  source (== HEAD `180538f`, tree clean; `csc /nologo /optimize /platform:x64 /target:winexe`) found **all 4 methods
  byte-identical IL** (Main 640B, TenantPids 74B, Fail, Emit); the c603d41->180538f source diff is exactly
  windowing(`/target:winexe`) + a swallowed-EventLog diagnostic swap, launcher-only (no shell/net/cred/registry/
  reflection). Corrected a **stale doc ref**: the real staged SHA is `AEB16835`, not `320F4311`. **Interactive
  certification could NOT be established by the agent** — the production Guacamole delivery path needs a login password
  (prohibited credential entry; browser-pane nav denied) and the VPS raw-RDP path (Xvfb/xfreerdp present) needs
  prohibited RDP auth, bypasses Guacamole/RDS, and mutates prod; no credential-request tool. Per the packet's explicit
  fallback: **STOP, no disposable tenant provisioned, no switch.** Live launcher unchanged; RemoteApp targets intact
  (Brian/Patrick/beta -> launcher Cmd=1 /portable; support@/CZ -> direct terminal64; #394 correct). Switch hazards for
  a future operator with an interactive RDP session: add the new Authenticode FileHashRule `0x661B` BEFORE swapping the
  deny-by-default exe; MERGE (not REPLACE) the AppLocker policy; keep manifest=raw-SHA vs FileHashRule=Authenticode;
  repoint manifest to `AEB16835`. Rollback anchors in place (live `CE209728`, manifest `CE209728`, AppLocker
  `0xB572C264`). See [[project_catalogue_v1_is6_launcher]].

- **2026-09-16 - BROKER CATALOGUE V1: ACTIVE + CERTIFIED (Sponsor-approved production activation).** Sponsor
  granted SHA-specific approval: APPROVE id=1 Pepperstone `afd6d65b`, APPROVE id=3 IS6 `a05ddd55`, REJECT id=2 IS6
  `db013e27` (failed cert). Executed Phases 0-9. **Decisions:** id=2 REJECTED, id=1 + id=3 APPROVED by
  nuno.amaral@live.com (exact-SHA, immutable). **Catalogue V1 DRAFT** built ([pepperstone afd6d65b [Demo,Live],
  is6 a05ddd55 [Demo,Live]], id=2 excluded; manifest `1df73667`). **PRESEED primitive fix:** the host daemon's
  `lib\hosted_workspace\{host_protocol,host_agent_dispatch}.py` were STALE (2026-08-25, no `PRESEED_BROKER_ARTEFACT`)
  while only `primitive_runner.py` had been swapped — so preseed calls returned `unknown_key_id` (daemon returned an
  unsigned sanitised denial; backend response-verify has no key_id → surfaces generic). Root-caused + deployed the two
  repo modules byte-identical (host_protocol `C63E21CE`, host_agent_dispatch `16DD22CD`; backups `.preCATALOGUE.bak`),
  restarted daemon; OBSERVE regression clean. **Primitive battery (disposable acct 96, RULE-11):** Pepperstone +
  IS6 positive copies ok:true (exact SHA read-back); wrong_sha→`source_sha_mismatch`, nonexistent→`source_missing`,
  unsupported→`source_missing`; path-traversal REFUSED (dispatch `params_not_allowed`, proven at the dispatch layer
  with positive+negative controls); golden never leaked. **Activation:** armed `APPROVALS_ENABLED=1` (the fail-closed
  gate that makes human approvals effective; only consumer is broker_catalogue; REJECTED/unknown SHAs still fail
  closed - verified) → `activate_catalogue_version --label v1 --require-certified` → V1 **ACTIVE**, atomic pointer
  (active_count=1), rollback_to=null. **DARK test (flag off):** resolution maps Pepperstone/IS6 Demo+Live → correct
  artefact, WIMS/unknown/empty → native; `run_catalogue_preseed` short-circuits `catalogue_disabled` with a raising
  dummy executor NEVER called (byte-identical). **Armed** `HOSTED_BROKER_CATALOGUE_ENABLED=1`; backend recreated;
  execution unchanged (support@/beta armed + fresh, 0 alerts), **no MT5 terminal restart** (acct25/33 pids predate
  recreate by ~46h). **Real-path provisioning acceptance (5 disposable runtimes, exact Stage-5a2 call):**
  Pepperstone Demo+Live → `afd6d65b`, IS6 Demo+Live → `a05ddd55`, unsupported → golden-neutral (native fallback),
  all ≤0.82s, golden untouched, cleaned up. **Brian/Patrick** reverified unchanged (inactive, NOT_PROVISIONED, 0
  assignments, original 69032-byte IS6 servers.dat, accounts.dat absent, 0 terminals). **Regression:** DEMO mode,
  node2=12, CZ AUTO_SHADOW (#8 ti/#7 wayond), RemoteApp #394 (Cmd=1 /portable), LiveUpdate containment (terminal64
  Deny ACE), golden neutral `CD7D15B5`, live launcher UNCHANGED `CE209728` subsystem 3 (windowless switch OUT OF
  SCOPE - staged GUI `AEB16835` still staged). Verdict **BROKER_CATALOGUE_V1_ACTIVE_AND_CERTIFIED**. Rollback:
  set both flags off + recreate (→ native discovery, byte-identical); daemon `.preCATALOGUE.bak` anchors;
  beta.env.preCATALOGUE.bak. See [[project_catalogue_v1_is6_launcher]].

- **2026-09-15 - CATALOGUE + LAUNCHER GATE CLOSURE (continuation; interactive cert). PR #400 MERGED (main
  `ed5e4bf`).** Behavioural cert (disposable runtimes, fake logins only, RULE-11 pos+neg controls): **Pepperstone
  candidate id=1 (`AFD6D65B`): Demo PASS ~1.5s + Live PASS**; **IS6 candidate id=2 (`DB013E27`, from Brian
  never-logged-in): FAIL** (no Demo/Live connection attempt - servers.dat lacks resolved access points). Created a
  **NEW IS6 candidate id=3 (`A05DDD55`, from support@/acct25 CONNECTED runtime servers.dat, provenance-sanitised):
  Demo PASS ~2.0s + Live PASS**. KEY LESSON: catalogue servers.dat must come from a runtime that actually connected.
  **Recommendation: APPROVE id=1 + id=3, REJECT id=2 - ALL remain PENDING (never self-approved); STOP at Sponsor.**
  Windowless launcher: staged `AEB16835` subsystem=2 (no-console) + AppLocker `0x661B21ED`; identity-refuse + EventLog
  PASS; single-instance battery NOT independently re-run (SSH harness can't establish a fresh disposable-tenant
  session: SeBatchLogonRight won't apply via secedit-over-SSH, xfreerdp needs X on headless VPS) - logic is
  byte-identical to certified live launcher CE209728 (PR#391). **Atomic switch NOT performed** (D not complete + E's
  interactive verification needs an RDP session unavailable via SSH); live launcher unchanged (`CE209728` subsystem 3).
  Brian(acct30)+Patrick(acct31) reverified READY_FOR_CUSTOMER_LOGIN (0 terminals, untouched). ZERO sacred mutation;
  node2=12; disposable cert artifacts cleaned. See [[project_catalogue_v1_is6_launcher]].

- **2026-09-15 - BROKER CATALOGUE V1 + IS6 RECOVERY + WINDOWLESS LAUNCHER (implementation packet; DARK).**
  (A1/B) Built the `broker_catalogue` app (PR #400, branch feat/broker-catalogue-v1) — immutable versioned
  store (CatalogueVersion one-ACTIVE partial-unique + CatalogueArtefact SHA-bound), broker resolution from the
  authoritative broker-server name, DARK provisioning preseed (`HOSTED_BROKER_CATALOGUE_ENABLED` off) that only
  copies a SUPPORTED+human-APPROVED+SHA-verified servers.dat into a FRESH runtime (read-back verify) and else
  falls back to native discovery (never fails provisioning, never touches golden), + confined host primitive
  `PRESEED_BROKER_ARTEFACT` (executor+dispatch+HOSTED_OPERATIONS+primitive_runner CONTRACT+stage-manifest+
  Preseed-GuvfxBrokerArtefact.ps1, ParseFile-clean). 14 tests; hosted_workspace+broker_catalogue 1004 green;
  migration 0001 additive. DEPLOYED DARK (img `91ab5911`), flag OFF, verified inert (0 versions/artefacts,
  support@+beta still armed, cron clean). ARMING gated: host-daemon re-registration for the primitive.
  (A2/A3/A4/A6) Pepperstone candidate reverified intact (`AFD6D65B…` == PENDING approval id=1; source acct33
  drifted to 86936 but candidate is an immutable earlier snapshot). IS6 candidate CREATED from Brian's clean
  IS6-Live runtime (accounts.dat ABSENT at source, single-file) -> `catalogue\candidates\is6\…\servers.dat`
  SHA `DB013E27AD0D…`, 69032, build 5.0.0.5833; registered PENDING approval **id=2 is6/v1**. BOTH await human
  approval (A6) + interactive fresh-runtime broker-discovery behavioural cert (A5, needs interactive MT5).
  (C) Brian (acct30) + Patrick (acct31) both **READY_FOR_CUSTOMER_LOGIN, NO MUTATION** — launcher RemoteApp +
  #394 (/portable,Cmd=1), 0 terminals/no duplicate, IS6-Live servers.dat bootstrap present, accounts.dat absent.
  (D1) Windowless launcher REBUILT from current source -> **subsystem=2 (GUI)** SHA `AEB16835…`, AppLocker hash
  `0x661B21ED…`, staged C:\GuvFX\_launcher_stage (rebuilt SHA != remembered 320F4311 -> reverified from source).
  Live launcher still subsystem=3 SHA `CE209728…` (AppLocker `0xB572C264…`). D3 atomic switch + interactive cert
  gated. ZERO sacred mutation; golden broker-neutral (25476, no accounts.dat). See [[project_catalogue_v1_is6_launcher]].

- **2026-09-14 - MYFXBOOK T1 PREP FORENSIC (READ-ONLY, ZERO mutation). Verdict
  MYFXBOOK_T1_READY_INVESTOR_PASSWORD_REQUIRED.** Assessed support@ (user29 / TA25 / MT5 1302587 /
  IS6Technologies-Demo, demo, active) for publishing the T1/Wayond (ti_signals, asn#10 AUTO_DEMO, 0.40/leg) demo
  as a Myfxbook public track record via MT5 Auto Update (investor/read-only password). Broker ledger (181 deals):
  1x $50,000 initial deposit (2026-08-05), 0 withdrawals/adjustments, 91 positions (89 closed + 2 open) = matches
  the GuvFX Trade table exactly. Classification: 89 T1 (XAUUSD 0.40, first 2026-08-18T22:03:53Z, net ~-$578 -
  LOSING demo) + 2 pre-T1 manual EURUSD probes (2026-08-07, -0.69); no other strategy / test / unknown / cross-
  account leak. History past is cleanly isolable -> custom Myfxbook start date **2026-08-18T00:00:00Z**; but
  support@ is the SHARED live execution account and Auto Update syncs forward-continuously, so a start date fences
  only the past (a dedicated reporting account is the hard forward fence, but that is an architecture change this
  packet excluded; support@ is already de-facto mono-strategy T1 -> governance: keep it T1-only). Investor password
  = HUMAN_RESET_REQUIRED (GuvFX stores no credential for this account - persistent_workspace attach model; not read,
  not exposed). Myfxbook zero-authority CONFIRMED (code+host: no EA/DLL, no integration; T1 orders reach the broker
  only via GuvFX's own pin-enforcing bridge order_send). Zero mutations; the only human action is the Sponsor
  creating/supplying the investor password directly to Myfxbook. See [[project_myfxbook_t1_prep]].

- **2026-09-14 - TI EXECUTION RECOVERED + PERSISTENCE FIXED (authorized bounded recovery; mutations executed).**
  Restored both AUTO_DEMO terminals via the certified RELAUNCH_TERMINAL primitive (recover-from-zero):
  acct25 (1302587/IS6Technologies-Demo) and acct33 (62139344/PepperstoneUK-Demo), each authorized on its EXACT
  expected account/server, single-instance (one terminal64 per runtime root). The every-minute governed observer
  re-armed both NATURALLY (last_decision_at fresh; proj_connected/match/trade_allowed True; readiness ok;
  hosted_execution_armed True; route ok with correct server-derived pins). **acct25 CERTIFIED end-to-end on the
  next NATURAL TI signal** (msg 638 XAUUSD SELL entry 4314.06 SL 4316.98 TP 4309.76/4307.95/4305.50; plan 689,
  3 legs @ 0.40; PLACE_ORDER jobs 59598-600 SUCCESS; broker tickets 254845/254846/254847; no duplicate).
  **acct33 second blocker found + fixed:** arm gate now passes but its per-tenant order bridge (:8802) was down
  (`agent_unreachable`) - root cause: `Activate-GuvfxTenantBridge.ps1` staged the node-only
  `node2_bridge_watchdog.ps1` (hardcodes :8789, ignores -Port/-Task) as the per-tenant watchdog, so a dead
  :8802 was never restarted. Re-activated :8802 via the certified ACTIVATE_TENANT_BRIDGE primitive (health OK,
  pin-enforcing) and repointed acct33's watchdog to a new port-targeted `tenant_bridge_watchdog.ps1`. acct33
  CERTIFIED end-to-end on its next NATURAL signal (msg 639 XAUUSD SELL; plan 690, 3 legs @ 0.01; jobs 59610-612
  SUCCESS; broker tickets 89200346/89200347/89200348; no duplicate). Effective sizing CONFIRMED unchanged
  (acct25 0.40/leg source-cap; acct33 0.01/leg via AssignmentLegSizing asn#15) - no divergence, no sizing change.
  **Replay-safe:** HISTORIC_FAILED_TI_ORDERS_REPLAYABLE=FALSE (no PENDING/RUNNING jobs, no live plans; FAILED
  terminal + lease-null; workers claim only PENDING; only human-gated retry; reconciler never re-dispatches).
  **Durable fix (PR #399, deployed+ARMED):** `hosted_workspace/liveness_recovery.py` - DARK
  `HOSTED_LIVENESS_RECOVERY_ENABLED` pass relaunches an ARMED zero-terminal workspace via the certified
  primitive (bounded/loop-safe; CZ+acct18 excluded; never arms/logs-in/orders; observer re-proves before
  re-arm), + operator AlertEvent (MT5_TERMINAL) on disarm/recovery, migration 0010, 17 tests. Regression:
  CZ asn#8 AUTO_SHADOW preserved; CZ/Brian/Patrick untouched; node2 max_accounts=12; no real-money account
  touched. PR #399 merged to main (`2865369`), CI green (backend+frontend+governance). Verdict
  **TI_EXECUTION_RECOVERED_AND_PERSISTENCE_FIXED** (both accounts certified on natural signals).
  Root cause of the ~24d/~11d outage: capability_recovery only relaunches a CONNECTED terminal, so it cannot
  recover from zero, and nothing watched terminal64 liveness (acct25 exited during a LiveUpdate 2026-08-20;
  acct33 terminated mid-reconnect 2026-09-03).

- **2026-09-14 - TI PLACE_ORDER OUTAGE FORENSIC: ROOT-CAUSED (READ-ONLY, no mutation). Verdict
  TI_EXECUTION_P0_BLOCKED_WORKSPACE_OBSERVATION_STALE.** TI signals parse+route fine but every PLACE_ORDER is
  refused `hosted claim entitlement refused: workspace_execution_not_armed` (NOT an HTTP/bridge error - it never
  reaches the bridge). CAUSAL CHAIN: the two AUTO_DEMO tenant MT5 terminals are NOT running (host: `accounts\25` +
  `accounts\33` terminal64 count=0; last logs 2026-08-20 / 2026-09-03) -> the observer gets terminal_not_running ->
  no canonical decision written -> `HostedMt5Workspace.last_decision_at` goes stale (acct25 ~24d, acct33 ~11d; gate
  window `WORKSPACE_OBSERVATION_FRESH_SECONDS`=300s) -> `execution/readiness.PersistentWorkspaceProvider.evaluate`
  returns `workspace_observation_stale` (`_observation_fresh` uses last_decision_at, NOT last_observed_at) ->
  `hosted_execution_armed=False` -> `resolve_hosted_route` -> ER_NOT_ARMED -> PLACE_ORDER refused at the backend
  entitlement gate (execution/views.py:386) BEFORE dispatch. This is a FAIL-CLOSED SAFETY GATE WORKING AS DESIGNED:
  it won't trade a workspace whose live connection can't be freshly confirmed; the stale `proj_connected=True` in the
  DB is exactly what the freshness gate distrusts. acct33 traded Aug31-Sep3 (166 fills) until its terminal stopped
  Sep3, then 100% refused; acct25 terminal down since ~Aug20 (0 fills whole window, last real trade Aug20). Both
  have saved logins (`accounts.dat` present) so a relaunch SHOULD auto-reconnect. Classification: account/workspace-
  specific execution-readiness (both node-2 AUTO_DEMO tenants), NOT strategy/broker/bridge/transport. Identity pins
  intact (payloads carry correct expected_login/server per account; refusal is pre-dispatch; no cross-account leak).
  **REMEDIATION (Phase-8 GATED, NOT executed - restarting live terminals + ensuring a logged-in session are explicit
  STOP conditions):** relaunch acct25+acct33 terminals via the certified HostedRelaunch tooling; with saved creds
  they should auto-reconnect -> fresh observation within 5 min -> auto re-arm -> execution resumes; if a terminal
  comes up login-less/session expired (cf. CZ scanning-not-authorized), a human broker login is required. DURABLE
  fix: the persistent-terminal mechanism (GuvFX_HostedRelaunch_/TenantBridgeWatchdog_ tasks are `Ready` but did NOT
  keep the terminals up) must keep autonomous AUTO_DEMO terminals continuously running+logged-in. NO gate/pin/sizing
  weakening. Zero mutation this packet; git clean.

- **2026-09-11 - MULTI-STREAM IMPLEMENTATION (Nuno AUTO_DEMO / catalogue / Brian+Patrick recovery): A STOP, B
  PARTIAL, C EXECUTED. No code change (host mutations only for C).** **A - Nuno TI AUTO_DEMO: STOP at A3, NOT
  activated (now with LIVE terminal evidence, not just projection).** CZ (acct1/1302561/WIMS-Demo, is_demo=True) MT5
  terminal IS running (pid 7812, single) but its log tail (2026-09-11 00:58, ~5.5h stale) ends with
  `Network '1302561': scanning network for access points / scanning network finished` - a DISCONNECTED/reconnecting
  state, NOT `authorized on WIMS-Demo`; 0 trades/30d corroborates. A3 gates connected/account_match/trade_allowed =
  FALSE. Per A3 STOP. A2 CZ observation adapter NOT built (would derive from live evidence that does not currently
  exist - would be speculative/untestable). Escalation: CZ's MT5 must first re-authorize/connect to WIMS-Demo (a
  human reconnect on CZ's terminal), THEN re-run A. **B - Pepperstone/IS6 catalogue: PARTIAL.** Pepperstone candidate
  intact (servers.dat 86592 SHA `AFD6D65B43B5DF45...072C6B`) = ArtefactApproval#1 PENDING; APPROVALS_ENABLED=False;
  golden base broker-neutral (25476 `CD7D15B5`) unchanged; `catalogue\active.json` ABSENT. Clean IS6 source available
  (Brian/Patrick servers.dat 69032, accounts.dat ABSENT; CZ acct1 23772 has accounts.dat -> EXCLUDE); IS6 candidate
  NOT built. B1/B2 fresh-runtime <=10s latency cert NOT performed - requires an interactive xfreerdp disposable-runtime
  session (session-0 headless does NO network) = gated host resource; B3 IS6 approval not created (no certified
  artefact); B4/B5 approval-gated, unbuilt. Not fabricated. **C - Brian + Patrick recovery: EXECUTED + verified
  (bounded, reversible host mutations).** Both were legacy DIRECT-terminal RemoteApps (`terminal64.exe`), never
  migrated. **Patrick (guvfx_u_31/acct51757602)**: cleared the duplicate (2 login-less terminal64 pids 4068+9832 ->
  0) via a fail-closed `accounts\31`-guarded kill with GuvFX_HostedRelaunch_31 + TenantBridgeWatchdog_31 frozen then
  thawed; then migrated RemoteApp guvfx_mt5_31 -> `C:\GuvFX\launcher\guvfx_launch.exe` (Cmd=1 /portable). **Brian
  (guvfx_u_30/acct10054)**: migrated RemoteApp guvfx_mt5_30 -> launcher (no terminal running). Both
  `Set-GuvfxRemoteApp -Mode Verify` => `exact=true ok=true`; live launcher SHA `CE20972842098322` (certified, PR#391,
  AppLocker-allowed) unchanged; #394 cmdline policy (=1 /portable) preserved; accounts\30 + accounts\31 terminal
  count=0. GOTCHA a nested `& powershell -File` inside `-Command` over ssh mangled + transiently REMOVED both
  RemoteApps; recovered by direct `-File` invocation (published=true exact=true). **Final state Brian + Patrick:
  READY_FOR_CUSTOMER_LOGIN** - one launcher-protected path, no duplicate, WAITING_FOR_LOGIN; remaining action = the
  customer's own broker login (runtime single-instance proof happens at their interactive connect). **Rollback (C):**
  `Set-GuvfxRemoteApp.ps1 -Mode Ensure -Alias guvfx_mt5_<30|31> -TerminalRoot C:\GuvFX\accounts\<30|31>\terminal
  -Target terminal64` (reverts to direct terminal64). Patrick duplicate kill = login-less, no data loss. **Regression:**
  TI healthy (last 2026-09-10 23:05); support@ asn#10 + beta asn#15 AUTO_DEMO UNCHANGED; Nuno asn#8 AUTO_SHADOW
  UNCHANGED (A not activated); Node-2 max_accounts=12; sacred terminals CZ(7812)+golden(3972) untouched; pins intact.
  Verdict: A `NUNO_TI_AUTO_DEMO_BLOCKED_A3_CZ_DISCONNECTED` (reconnect-gated); B PARTIAL (interactive-cert gated); C
  **BRIAN+PATRICK_READY_FOR_CUSTOMER_LOGIN** (migrated + Patrick duplicate cleared).

- **2026-09-11 - MULTI-STREAM (Nuno AUTO_DEMO / catalogue / Brian+Patrick): READ-ONLY forensic, NO MUTATION (git
  clean); streams A blocked, B partial, C root-caused.** **A - Nuno TI AUTO_DEMO: BLOCKED at A1 preflight, NOT
  activated.** Nuno=user2=Customer Zero (staff/super), TA1/acct1302561/WIMS-Demo/is_demo=True; target asn#8
  (ti_signals, AUTO_SHADOW). A1 identity/account gates #2-#5 FAIL: ws1=WAITING_FOR_LOGIN on node1 (CZ live-node
  carve-out, NOT hosted-observed) with conn/match/trade=False; CZ acct1 has **0 trades in 30d** (last 2026-08-07) so
  no live-connection evidence either. The auto-router's routable filter gates on assignment config only (mode/stage/
  demo-account), NOT on workspace match — so flipping asn#8 would arm TI order fan-out to an UNPROVEN connection,
  exactly what A1 forbids. Per A1 "STOP - do not activate". A2 sizing NOT reached. Escalation: to activate safely CZ
  must become hosted-observable + account-matched, OR the Programme must explicitly waive the A1 observed-match gate
  for the CZ carve-out (accepting the wrong-account risk). Verdict A: **NUNO_TI_AUTO_DEMO_BLOCKED_A1_ACCOUNT_MATCH_
  UNPROVABLE**. **B - Broker Catalogue: PARTIAL (reconcile + hashes only).** Pepperstone candidate intact
  (`C:\GuvFX\catalogue\candidates\pepperstone\pepperstone-b5005833-AFD6D65B43B5`, servers.dat 86592 SHA
  `AFD6D65B43B5DF45...072C6B`) = ArtefactApproval#1 PENDING; `APPROVALS_ENABLED=False`; golden base broker-neutral
  (25476 `CD7D15B5`) unchanged; `catalogue\active.json` ABSENT (B4 unbuilt). Clean IS6 source available (Brian/Patrick
  servers.dat 69032, accounts.dat ABSENT); IS6 candidate NOT built. B1/B2 fresh-runtime <=10s latency cert NOT
  performed - requires an interactive xfreerdp disposable-runtime session (session-0 headless does NO network); B3
  IS6 approval not created (no certified artefact to bind); B4/B5 approval-gated, unbuilt. Not fabricated (evidence
  rule). **C - Brian + Patrick MT5 onboarding forensic: root-caused, DIFFERENT causes, NO mutation.** Both never
  advanced past WAITING_FOR_LOGIN (last_observed_at=None, obs_ver=1, single PROVISIONING->WAITING transition), both
  IS6Technologies-Live, both accounts.dat ABSENT (never logged in), both **legacy DIRECT-terminal RemoteApps**
  (`Path=terminal64.exe` =1 /portable, #394 fix present) - NEVER migrated to the native launcher. **Brian**
  (user34/acct10054/guvfx_u_30, SID …-1026): NO terminal running, RDP session Disc idle **17d** -> class **A**
  (customer never completed broker login). **Patrick** (user35/acct51757602/guvfx_u_31, SID …-1037): **TWO** login-less
  terminal64 (pids 4068+9832, 09/02, 11s apart) -> **duplicate-terminal -> observer fails closed -> never observed**;
  caused by the legacy direct-terminal RemoteApp (no single-instance guard -> reconnects spawn duplicates) -> class
  **D+C**; also never logged in. Remediation (RETURNED, not executed - Amber/gated): per-tenant native-launcher
  migration (single-instance guard) with rollback for BOTH, + governed duplicate-cleanup (Relaunch-GuvfxTerminal.ps1
  Variant-A, previously certified) for Patrick; both still require the human broker login to complete. **Cross-stream
  regression:** TI healthy (last signal 2026-09-10 23:05, ARMED); support@ asn#10 + beta asn#15 AUTO_DEMO UNCHANGED;
  Nuno asn#8 AUTO_SHADOW UNCHANGED; Node-2 max_accounts=12; global DEMO/auto_exec/kill unchanged; all pins intact;
  sacred untouched. **Zero mutations, zero deploys, git clean.** Overall: streams blocked/partial - evidence
  returned, awaiting Programme decisions (CZ A1 waiver; catalogue interactive cert + approval; Brian/Patrick launcher
  migration authorization).

- **2026-09-10 - TI SIGNALS INGESTION FORENSIC: TI_SIGNALS_PIPELINE_HEALTHY (READ-ONLY, no mutation, no fix).**
  Sponsor suspected the TI Signals Telegram format changed and broke parsing. **Finding: format DID drift but the
  parser fully absorbs it — pipeline healthy end-to-end.** All TI code: listener = single `guvfx-wayond-listener`
  container (Telethon, healthy, serves all providers via the acquisition dispatcher); parser = pure
  `intelligence/ti_signals_source.py` (`ti_signals_v1`, cert MEDIUM); raw capture = `signal_intake.AcquiredMessage`;
  parsed = `PendingSignalApproval`. **Drift observed:** current messages now carry trailing
  `Direction Confidence / Overall Setup / ML Score / Target…` lines and `Date of expiry:` (was `有効期限`); core
  `🔔 XAUUSD BUY/SELL (M15)` + `Entry: lo-hi (mid X)` + `TP1-3` + `SL:` structure UNCHANGED. The targeted
  line-anchored/labelled regexes ignore the new lines (no false TP/SL match) and `Expir(y)` already matches
  "Date of expiry". **Empirical proof (read-only):** outcomes all-time INTAKEN=581, STALE=6, **QUARANTINED=0**;
  latest signal msg 601 acquired 0.7h before the check; semantic e2e correct (msg601 BUY entry=mid 4426.57, SL 4424.14
  below, TP1-3 above, ascending → approval #605 → plan #615). Local adversarial harness 21/22 correct (current+old
  BUY/SELL, Unicode en/em dash, missing-SL→UNKNOWN, bare-range-no-mid→quarantine fail-closed, informational→UNKNOWN,
  updates→UPDATE not re-ingested); the 1 miss is a synthetic malformed `Entry: 44ab.83`→entry=44 single-value
  fallback, NEVER seen in prod (TI always clean). Dedup intact (587 acquired = 587 distinct message_id, 0 dupes);
  TI sends opening signals only (SignalUpdate/ProviderCommand/MessageAmendment = 0). **MATERIAL STATE FINDING (not a
  defect, not caused here):** TI signals are LIVE **AUTO_DEMO** executing (real `order_send` on DEMO accounts), NOT
  shadow-only as older notes said. Gates all ON pre-packet: `ExecutionControl.signal_execution_mode=DEMO`,
  `auto_execution_enabled=True`, `kill_switch=False`, `SignalSourceConfig(ti_signals).auto_demo_execution_enabled=True`
  (1.20/signal, 0.40/leg), `MULTI_ACCOUNT_ROUTING_ENABLED=1`. Assignments: asn#8 CZ(acct1) AUTO_SHADOW (dormant while
  global=DEMO), **asn#10 support@(acct25) AUTO_DEMO**, **asn#15 beta(acct33) AUTO_DEMO** — last 7d PLACE_ORDER acct25=153,
  acct33=153, acct1=0 (real demo orders, fan-out identical values). Sponsor should confirm the demo copy-trading on
  support@ + the beta is intended. **Observability:** `AcquiredMessage.outcome` ledger distinguishes INTAKEN/UPDATE/
  STALE/QUARANTINED/DROPPED; gap = no app-level listener heartbeat (relies on container health to tell listener-down
  from source-quiet). **No fix required, no code change, nothing armed/disarmed, AUTO_SHADOW/AUTO_DEMO left as
  configured, sacred tenants untouched.** Verdict: **TI_SIGNALS_PIPELINE_HEALTHY** (secondary: format-drift-absorbed;
  AUTO_DEMO-live verify-intended; latent malformed-numeric edge; listener-heartbeat observability gap).

- **2026-08-31 - BETA ACCEPTANCE POLISH: BETA_ACCEPTANCE_POLISH_COMPLETE_CATALOGUE_APPROVAL_PENDING (PR #398
  merged, main `3f429f8`).** Follows a SUCCESSFUL natural beta acceptance run. **D - Natural acceptance evidence
  (preserved, not synthetic):** the Sponsor re-registered the beta after the 2026-08-27 purge (now user 37 / TA 33 /
  MT5 62139344 PepperstoneUK-Demo / ws 20 / guvfx_u_33, node 2, `EXECUTION_READY` + `proj_account_match=True` +
  `workspace_confirmed_at` set) and proved end-to-end: native RemoteApp launcher works; reopen/reconnect produced
  launcher REUSE (natural `LAUNCH-VERDICT reuse 33`), not a second MT5; account detection completed naturally <30s
  after login; navigated away and back with completed state persisted; terminal stayed available; NO manual DB
  advancement. Residual UX defects fixed below. Pepperstone native discovery still took ~5 min (catalogue work).
  **C - "Broker account: Not yet" contradiction FIXED (deployed, verified live).** The summary read
  `active_login_masked` -> `HostedMt5Workspace.currently_attached_login`, a field with NO production writer (always
  ""), so EVERY hosted customer showed "Not yet" even when matched. Now the read model derives the detected account
  from the write-once bound identity (`account_number` + `broker_server.server_name`) gated on `proj_account_match=
  True`; adds `active_server`; `select_related` broker_server. Live proof (beta ws20): `active_login_masked='***344'`
  `active_server='PepperstoneUK-Demo'`, full number NOT leaked -> UI now shows "PepperstoneUK-Demo - ***344", "Not
  yet" only when genuinely unmatched (never a wrong/mismatch account); owner-scoped (no cross-customer leak). Removed
  a fake test. **A - Pepperstone Broker Catalogue V1 (candidate CERTIFIED structurally + provenance; APPROVAL
  PENDING).** Read-only host capture of the beta runtime `accounts\33` config: `servers.dat` 86592 B SHA
  `AFD6D65B43B5DF45...072C6B`, MT5 build 5.0.0.5833. Sanitisation PASS (RULE-11 positive control via `common.ini`;
  account number 62139344 NOT in servers.dat; `accounts.dat`/`common.ini`/`terminal.ini`/`bases\PepperstoneUK-Demo`
  all EXCLUDED, never copied). Sanitised candidate staged host-side `C:\GuvFX\catalogue\candidates\pepperstone\
  pepperstone-b5005833-AFD6D65B43B5\` (servers.dat + manifest.json, `active:false`). A4 cert: portability + integrity
  (SHA read-back matches at two disposable paths), account-free re-confirmed, golden broker-neutral base servers.dat
  (25476 B, `CD7D15B5...`) UNCHANGED. Provenance = captured from a CONFIRMED working PepperstoneUK-Demo connection
  (ws20 EXECUTION_READY matched); size delta +61116 B over golden base. NOTE: MT5 `servers.dat` is opaque (a plaintext
  broker-name needle is NOT a reliable presence test - "MetaQuotes" is UTF-16-findable in golden but full server
  strings are not); the <=10s behavioural timing is the already-proven IS6 preseed mechanism, inferred here from
  provenance - a live interactive (xfreerdp) Pepperstone re-measurement was NOT re-driven (Sponsor-gated). A5 -
  generic human-gated artefact-SHA approval primitive (new `approvals` app, DARK `APPROVALS_ENABLED`): the Pepperstone
  candidate is registered PENDING (ArtefactApproval id=1, bound to SHA `AFD6D65B...`), NO auto-promote; consumer
  `is_artefact_approved` fail-closed while dark (verified False). A6 (catalogue provisioning integration) DEFERRED to
  a post-approval follow-up (design recorded; not built speculatively before the human gate). **B - Invisible native
  launcher (source + verified binary; live switch Nuno-GATED).** `GuvfxLaunch.cs` -> `/target:winexe` (GUI subsystem,
  no customer-visible console) + the three `LAUNCH-VERDICT` sinks moved to the Windows Event Log (source
  `GuvFX-Launcher`, registered on host); single-instance logic byte-identical, exit codes unchanged. Host STAGING
  compile verified (RULE-11: control console build = CONSOLE(3), winexe = GUI(2)); new SHA `320F4311...`. The live
  atomic switch (replace `C:\GuvFX\launcher\guvfx_launch.exe` + re-pin `.guvfx_launcher_manifest` + re-mint the
  AppLocker FileHashRule + re-assert ACL) is Amber->Red and DEFERRED to a Nuno-gated interactive RDP single-instance +
  no-console cert, because the active beta uses this launcher and a botched AppLocker re-pin would block all launches;
  binary staged `C:\GuvFX\_launcher_stage\`. **Deploy:** backend `e0f343868153`->`55c2d34ac04b`, frontend
  `41630ed64863`->`42ac8a40f5fb`; approvals migration applied. **E regression (all intact):** launcher gate/RemoteApp
  #394/bounded observation (armed)/pins/LiveUpdate/0.01 sizing/Telegram #397 + isolation/#378/Node-2=12/sacred
  (CZ 523, support@ 65, Brian/Patrick 0, bindings NunoRAmaral+Dubaibk) - PR touched ONLY approvals + onboarding read
  model + launcher source + frontend. **Tests:** hosted_workspace+approvals+operational_events 1102 pass; 7 approvals;
  read-model 30 (+3); frontend 6; build+eslint clean; adversarial (prior) SHIP. No purge this packet. Verdict:
  **BETA_ACCEPTANCE_POLISH_COMPLETE_CATALOGUE_APPROVAL_PENDING** (+ launcher switch Nuno-gated).

- **2026-08-27 - FRESH BETA RESET + TELEGRAM CLOSURE: BETA_ACCEPTANCE_CLEAN_RERUN_READY (PR #397 merged, main
  `939eeeb`; disposable tenant purged).** Prepared a clean disposable-beta rerun. (A) **PURGE** of the disposable
  beta (user 36 beta.guvfx01@gmail.com / TA 32 / ws 19 / guvfx_u_32, 3rd cycle of this email): pre-purge gz backup
  `guvfx_prePURGE36_20260827T125019Z.sql.gz` (sha `7e3d78afd8f6f945`); DB purge deleted `AccountProvisioning(25)`
  (sole PROTECT blocker) then `User(36).delete()` (87-row cascade incl. TA32, ws19, HostedExecutionEndpoint :8802,
  Strategy/StrategyAssignment, subscription, the unconsumed token, prefs); host purge removed 5 `GuvFX_*_32` tasks,
  terminal pid 15612, RemoteApp `guvfx_mt5_32`, runtime `C:\GuvFX\accounts\32`, profile, and `guvfx_u_32`.
  **Negative-existence proven** (user/email-any-case/TA/acct/workspace/provisioning/endpoint/token/binding/strategy/
  onboarding all absent; 0 orphan endpoints; 0 `_32` tasks/processes). **Sacred preserved byte-for-byte**: CZ 523
  trades, support@ 65, Brian/Patrick 0, both bindings (NunoRAmaral/Dubaibk) unchanged; sacred terminals (golden
  3972, CZ 7812, Patrick 16768) still running; Node-2 `max_accounts=12`, occ 4->3. Email FREE — **Sponsor registers
  the next beta himself**. (B) **Telegram connect failure root cause**: the Sponsor's own Telegram (`NunoRAmaral`)
  is already actively bound to Customer Zero (user 2), so redemption raised `TelegramChatAlreadyBound`; the webhook
  acked HTTP 200 (deadlock fix) with NO browser signal -> stuck NOT CONNECTED (prod log
  `reason=chat_already_connected`; token stayed `consumed=None`). Isolation was correct; the defect was the silent
  failure. Fix: after the connect poll window, the card shows an actionable help message (expired -> reconnect;
  already-linked -> disconnect there first). (C) **New-tab connect UX**: both connect surfaces now open the deep
  link in a NEW tab via a placeholder `window.open("about:blank","_blank")` opened SYNCHRONOUSLY in the click
  gesture (popup-blocker-safe), then redirected — the old `window.location.assign` self-navigation is removed;
  onboarding control polls readiness so it flips to connected with no manual refresh. (D) **Strategy
  discoverability**: the per-strategy control gates on `telegram_connected` — disconnected shows an explanatory
  state + "Connect Telegram" CTA to `/profile#telegram-notifications` instead of an inert toggle. (E) **Operator
  telemetry (DARK, `OPERATIONS_EVENTS_ENABLED` off)**: new `customer_notifications/telemetry.py` reuses
  `operational_events.record_event` for the silent connection lifecycle (token created / binding created+reconnected
  / connect rejected+reason / transient); every emit `customer_visible=False` + secret-free; `redeem` distinguishes
  expired/replayed/malformed via `telemetry_reason` (same exception type/code/HTTP). Webhook `reason=` logs remain
  the immediate diagnosability surface. **Deploy**: backend `ee5f3d629676`->`e0f343868153`, frontend
  `c89528d70b31`->`41630ed64863`; no host-script changes. **Tests**: full backend 4531 pass (1 skip); 7 telemetry +
  updated frontend tests (14/14, incl. popup-blocked regression); adversarial review = SHIP (one over-dedup finding
  fixed). **F regression**: launcher/RemoteApp/bounded-observation (post-purge `polled=4 errors=0`)/pins/LiveUpdate/
  sizing/#378/Node-2=12/sacred all intact; PR touched ONLY customer_notifications + frontend. Rollback anchors
  above; DB backup retained. Verdict: **BETA_ACCEPTANCE_CLEAN_RERUN_READY**.

- **2026-08-27 - BOUNDED ACCOUNT OBSERVATION: DEPLOYED + ARMED + VERIFIED (P0, PRs #395 `2025f0a` + #396 `4041f7d`;
  main `4041f7d`).** Implements the approved fix for the ~5-min detection cadence rooted-caused in the entry below.
  Replaces the SERIAL, uncapped, two-pass observe cycle with a **bounded, tenant-isolated, de-duplicated concurrent**
  cycle behind `HOSTED_BOUNDED_OBSERVATION_ENABLED` (now **ON**). One `observe_workspace_combined` per workspace
  drives BOTH the canonical + delivery single-writers from ONE host round-trip; a small hard-capped pool
  (`HOSTED_OBSERVATION_MAX_WORKERS`, default 8, clamped ≤ Node-2 max 12) runs them in parallel on DB-free threads,
  then the caller thread serially ingests (monotonic-version writer rejects stale). Per-observe deadlines: HTTP
  OBSERVE 120s→**25s** (flag-gated), host `Invoke-GuvfxObserver.ps1` 60s→**18s**, `mt5.initialize` attach uncapped→
  **8s** (`GUVFX_OBSERVER_ATTACH_TIMEOUT_MS`). A **fast onboarding re-poll** re-observes ONLY pre-CONNECTED tenants
  every ~12s for a ~45s budget within each cron minute → login→CONNECTED detection ≤~30s instead of ~2–5 min.
  `capability_recovery` now **skips unconfirmed onboarding tenants** when armed, so an observe failure never
  false-relaunches a healthy detecting terminal (the disruption noted below). Detecting-screen UX: after 30s the
  onboarding journey shows a reassurance ("taking a little longer… keep MetaTrader open, no need to log in again",
  EN+JA). Flag OFF ⇒ legacy path **byte-identical** (locked by test). **Deploy:** backend `341e2c59d69b`→(DARK)
  `ff9b84c6f045`→(telemetry) `ee5f3d629676`; frontend `99ba04964084`→`c89528d70b31`; host observer files
  (`observer_attach.py`, `Invoke-GuvfxObserver.ps1`) ASCII-only + `ParseFile`-OK, `GuvFXHostedExecutor` daemon
  restarted; `HOSTED_BOUNDED_OBSERVATION_ENABLED=1` in `beta.env` (backup saved). **Evidence (read-only, live):**
  concurrent cycle 3.52s wall vs 8.38s serial (workers=8); typed reasons `{reserved_identity, terminal_not_running,
  ok, observation_timeout}` (deadline fires + is captured, not collapsed to None); ops log `recovery: relaunched=0
  skipped_onboarding=0`; `re-poll passes=2/min`; no observer-launched terminals (all `terminal64` StartTimes
  pre-deploy — attach-only); identity-pin code (`matching.py`/`producer.py`) untouched; CZ short-circuits via the
  host `reserved_identity` refusal. **§22 TA32 natural acceptance (READ-ONLY):** TA32 (guvfx_u_32, acct 62139344)
  reached `EXECUTION_READY` naturally (`reason=ok canonical=True delivery=CONNECTED`), `confirmed=False` awaiting only
  the kept manual "I confirm this is my trading account" gate; obs_ver advanced 31→44 by normal observation. NOT
  marked/reset/relaunched/logged-in. Sacred tenants (CZ ws1, support@ ws12, Brian ws17, Patrick ws18) unchanged.
  Tests: `hosted_workspace` 971 pass (9 bounded + 2 telemetry new), `terminal_provisioning` 1328, frontend build
  green. Rollback = flip `HOSTED_BOUNDED_OBSERVATION_ENABLED=0` (host scripts + images stay; deadlines then apply to
  the byte-identical legacy path). Verdict: **BETA_ACCEPTANCE_ACCOUNT_DETECTION_BOUNDED_DEPLOYED**.

- **2026-08-27 - FRESH BETA ACCOUNT DETECTION: BETA_ACCEPTANCE_BLOCKED_ACCOUNT_DETECTION (forensic, READ-ONLY, NO
  fix deployed — Sponsor-gated).** [SUPERSEDED by the entry above — the bounded-observation fix is now deployed +
  armed.] After the RemoteApp fix, fresh beta TA 32 (guvfx_u_32, acct 62139344) opened MT5
  and logged into PepperstoneUK-Demo (live prices, 1651 symbols), but GuvFX stuck at "Detecting your account" >2min.
  **Root cause (Finding B):** the observation scheduler's effective cadence is ~5 min, not ~30s. `run_hosted_observations`
  cron is every-60s but each cycle is SERIAL over all workspaces with NO per-observe deadline and does TWO
  OBSERVE_WORKSPACE round-trips/ws; the tenant `mt5.initialize(path=)` is UNCAPPED (MT5 default 60s) and on a busy
  first-run tenant (broker discovery + MQL5 compile + symbol sync) eats the host observer's 60s wait →
  `observation_timeout`; a ~5-min cycle overruns the cron and the next ticks SKIP on the Postgres advisory singleton
  lock. The backend collapses all failure reasons (observation_timeout/terminal_not_running/duplicate_terminal) to
  ok:false→None→ingest nothing→holds WAITING_FOR_LOGIN. Detection DID complete (login 08:26:39 → CONNECTED 08:31:13,
  ~4.5 min late); it is slow, not permanently stuck. Side effect: `capability_recovery` FALSE-relaunched TA32's
  healthy logged-in terminal at 08:31:20 (disrupting the session). Frontend is fine (polls journey every 5s during the
  Detecting phases → would advance ≤5s after the backend reached CONNECTED); the Detecting screens have NO timeout/
  escape (spin indefinitely), and after detection there is a MANUAL "I confirm this is my trading account" gate.
  **Finding A (P1, expected):** the golden has NO `servers.dat` (broker-neutral, catalogue deferred) → Pepperstone via
  native discovery is the expected unsupported-broker fallback, not a regression; ~30s pre-seeded broker needs the
  catalogue built. Proposed fix (NOT deployed): cap `mt5.initialize` + retry-hold classification; per-observe deadline
  + reuse one OBSERVE for canonical+delivery; non-overlapping/parallel cycle; transient duplicate_terminal=retry;
  don't relaunch a connected+matched terminal on observe-timeout; Detecting-screen timeout UX; (sep) identity-pin
  case/alias tolerance. Read-only; no tenant mutated; sacred tenants + single-terminal invariant preserved.

- **2026-08-27 - FRESH BETA MT5 REMOTEAPP DISCONNECT: BETA_ACCEPTANCE_READY_TO_RESUME (PR #394, main `50d630e`,
  host-script-only deploy, tenant recovered).** First natural fresh-beta onboarding (user 36 beta.guvfx01@gmail.com,
  TA 32, acct 62139344 PepperstoneUK-Demo) failed at the MT5 step: RemoteApp showed "You have been disconnected",
  Reconnect → "Signing out", no recovery. **Root cause (host forensics, classification C — RemoteApp cmdline
  policy mismatch):** the armed native-launcher RemoteApp `guvfx_mt5_32` is published `CommandLineSetting=2` (no
  command line permitted), but `delivery.REMOTEAPP_ARGS='/portable'` is sent on EVERY connection. RDS refuses a
  client that supplies a command line the RemoteApp forbids → the RemoteApp application never launches
  (`guvfx_launch.exe` never appears in AppLocker; `rdpinit` RpcLogoff ~21s after logon; no MT5 log) → RDS logs the
  RDP session off → the stock Guacamole client (external webapp) renders "You have been disconnected"; its internal
  Reconnect can't re-mint the single-use json token → "Signing out". Existing tenants publish the terminal64 target
  (`=1` + `RequiredCommandLine=/portable`) which matches delivery, so ONLY launcher tenants broke. terminal64 is
  AppLocker-allowed via the `(Everyone) MetaQuotes-signed EXE` publisher rule — no 2nd defect. Natural RULE-11
  controls: NEGATIVE launcher `=2`+/portable → disconnect (tenant 32); POSITIVE terminal64 `=1`+/portable → works
  (Brian/Patrick/support via real Guacamole). **Fix:** publish BOTH RemoteApp targets `=1` + `RequiredCommandLine=
  /portable` (RDS forces the fixed arg → no customer injection, same isolation `=2` intended; launcher ignores
  argv); `delivery.py` UNCHANGED → sacred tenants byte-identical, cannot regress. Deployed `Set-GuvfxRemoteApp.ps1`
  to host scripts_dir (daemon restarted, `verify_scripts` clean, listening :8790); recovered tenant 32 (re-published
  → `CommandLineSetting=1`+/portable, matches working policy). Rollback: host `Set-GuvfxRemoteApp.ps1.preRACMDFIX.bak`
  (`F1D66488…`) + daemon restart. Waterfall: actual provisioning ~20s; the >4-min "Preparing your workspace" =
  scheduler cron pickup (request 07:17:43 → node_allocated 07:22:03) — optimisable to event-driven (P1). SECONDARY
  P1: stock-Guacamole Reconnect dead-ends ("Signing out") — the working recovery is GuvFX "Open MT5 Terminal"
  re-mint. Frozen guarantees (launcher single-instance, #378, mutation pins, LiveUpdate containment, Node-2 max=12)
  intact; Brian/Patrick/support/CZ RemoteApps + terminals untouched. **Ultimate confirmation = Sponsor's single
  natural reconnect.**

- **2026-08-26 - NUNO CUSTOMER-ZERO OPERATIONAL RECONCILIATION: NUNO_CZ_OPERATIONAL_PASS_NATURAL_WIN_PENDING
  (PR #393, main `8f8ad93`, backend image `341e2c59d69b`, DEPLOYED + verified).** The operator account
  nuno.amaral@live.com (user 2, superuser; owns ONLY TA1 / MT5 1302561 / WIMS-Demo = Customer Zero) appeared stuck
  in `/onboarding/hosted` while operational elsewhere. Root cause (forensic): CZ workspace id 1 sits at
  `canonical_state=WAITING_FOR_LOGIN`, `last_observed_at=None` — the modern per-tenant hosted observer never binds
  the legacy CZ terminal (:8788), so the customer journey projection correctly-but-misleadingly reported it as
  forever awaiting login. **Fix (code):** `onboarding_read_model.onboarding_journey_projection` now projects a
  reserved Customer-Zero account (`is_customer_zero_account`, = account 1 only) as OPERATOR-READY (`WORKSPACE_READY`
  + additive `operator_account:true`) — a projection/routing correction that writes NO durable state (verified:
  ws1 still WAITING_FOR_LOGIN / confirmed None). Non-CZ customers (fresh beta, support@=`operator_account:false`,
  Brian, Patrick) take the unchanged `_phase_and_next` path; 4 regression tests + 959 hosted_workspace tests pass.
  **Fix (data, Nuno-only, auditable):** enabled Nuno's per-assignment notification opt-in for his OWN Wayond WIM
  (SA8, 1302561) via `set_strategy_notification_preference` (CSNP id 3, enabled=True) — his user-level prefs
  already matched the current default (winning_trades=True, losing_trades=False). **CZ execution mode PRESERVED
  as AUTO_SHADOW** (established; not armed — global execution gate stays DARK). **Notification chain proven:**
  transport by a REAL delivered `CONNECTION_CONFIRMED` (id 54) to Nuno's chat; WIN-gating proven in a ROLLED-BACK
  probe (WIN→PENDING, LOSS→SUPPRESSED per losing_trades=False — nothing delivered). Natural WIN pending only
  because shadow mode produces no real trades. **Isolation:** only DB write = CSNP id 3; support@/Brian/Patrick
  untouched; 0 cross-account execution jobs to 1302587; Telegram worker healthy (0 stuck); #378 / mutation pins /
  launcher / LiveUpdate containment / Node-2 max=12 intact. **Rollback:** backend image tag
  `guvfx-prod-guvfx-backend:rollback-preCZ-3b8401cc9a85` (`3b8401cc9a85`); data rollback = delete CSNP id 3.

- **2026-08-26 - PRE-BETA ACCEPTANCE HARDENING: BETA_ACCEPTANCE_TEST_READY (verification, NO code/deploy — the
  verified image `3b8401cc9a85` is deliberately unchanged for the test).** Independently verified the customer-
  journey areas the Sponsor will deliberately attack, and confirmed the frozen guarantees. **A1 launcher — PASS:**
  the native single-instance launcher is ARMED **and** `slot_preparation` is LIVE (all gate flags +
  `HOSTED_HOST_EXECUTOR_ENABLED=1`), so a NEWLY-provisioned beta account gets `Path=guvfx_launch.exe`
  (`CommandLineSetting=2`) at Stage 8 + fail-closed Stage 9a; invariant 0→launch/1→reuse/>=2→duplicate_terminal
  (never kills); refresh/reconnect/2nd-tab→reuse. Live launcher artefact healthy (exists, SHA `CE209728…` ==
  manifest, ACL non-tenant-writable, AppLocker allow). Hosted delivery uses `build_remoteapp_rdp_payload` (required
  alias → launcher); the guardless DEDICATED/kiosk path is legacy VNC, not the hosted path. **A2 onboarding resume —
  PASS:** `HostedWorkspaceJourney` fetches `GET /api/hosted-workspace/onboarding/journey/` on mount and renders the
  server phase; NO browser-local authority (the historical "savedAck lost on refresh" bug is already fixed);
  durable server fields (`workspace_confirmed_at` write-once, `canonical_state`/`proj_account_match`,
  `account_number`→`identity_declared`) survive refresh/navigate/close-reopen; transient observation gaps HOLD state
  (observer None → ingest nothing), and the state machine forbids CONNECTED→WAITING_FOR_LOGIN. Nuance (by design): a
  GENUINE live session regression (account switched inside MT5 / recovery relaunch) can re-show "Detecting" — not
  triggered by the Sponsor's described actions. Covered by `tests_onboarding_read_model.py`. **A3 clipboard — PASS
  (code+config):** `build_remoteapp_rdp_payload` sets `disable-paste=false` (browser→MT5 paste ON) + `disable-copy=
  true` (copy-out OFF) + `server-layout=en-us-qwerty`; iframe `allow="clipboard-read; clipboard-write"`; per-workspace
  connection + per-launch unique username = tenant-isolated; `GUAC_BASE_URL=https://www.guvfx.com/guacamole`
  (same-site). Residual: live-guacd paste effectiveness is the acceptance test's own first proof (RULE 11). **Broker
  Catalogue V1 (B) / capture-cert (C) / update lifecycle (D): ARCHITECTURE delivered, implementation DEFERRED to the
  immediate follow-up** (deploying new provisioning code/image before the test would replace the certified artefact;
  the test uses Pepperstone = unsupported → existing native-discovery fallback, which already works). Pepperstone is
  NOT claimed supported. Frozen guarantees intact: #378, mutation pins, LiveUpdate immutability (`=1`), native
  launcher (`=1`), Node-2 max=12, fresh Wayond 0.01 sizing, Telegram, no auto account adoption, no stored credentials,
  sacred tenants (CZ/support@/Brian/Patrick) untouched. Design: `docs/operations/hosted-workspace/
  CATALOGUE_AND_UPDATE_GOVERNANCE_2026-08-26.md`. **VERDICT: BETA_ACCEPTANCE_TEST_READY.**

- **2026-08-26 - BROKER-NEUTRAL GOLDEN + BROKER CATALOGUE: BROKER_CATALOGUE_PRESEED_PROVEN (research + proof,
  NO code/host deploy).** Onboarding UX defect = customer waits minutes for MT5 to online-discover a common
  broker. **Root cause (code + host):** `Populate-GuvfxViewerRuntime.ps1` deliberately creates an EMPTY golden
  `config`; the active materialise source `C:\GuvFX\golden\mt5\5.0.0.5833` ships **no `servers.dat`**, so every
  fresh tenant must fully online-discover. **Metadata artefact = `config\servers.dat`** (opaque binary; server
  names not plaintext → presence proven behaviourally). Non-secret source = the broker-shipped
  `C:\Program Files\IS6 Technologies MT5 Terminal` (build 5833), verified **clean** (no `accounts.dat`/history —
  no D/E/F). **Empirical proof (disposable runtimes cloned from the GENERIC golden, interactive RDP session,
  credential-free `Server=`/`Login=999999`/fake-pw config — server resolution logs before the harmless auth
  failure):** preseed (IS6 `servers.dat` injected) → `authorization on IS6Technologies-Demo failed (Invalid
  account)` in **~3 s** (server RESOLVED + REACHED); control (no preseed) → **no IS6 resolution in 75 s+**,
  `servers.dat` never created. Portable across a 2nd path + SID (IS6Technologies-Live resolved in ~2 s). Both IS6
  servers (Demo+Live, the customers' servers) resolve. **Finding:** branded `servers.dat` is broker-LOCKED
  (`MetaQuotes-Demo` unresolvable from IS6's file) → catalogue must be **per-broker** (customer picks broker →
  GuvFX preseeds that file); coexistence not required for one-broker-per-customer. **First-run (Phase 9):** the
  active golden already precompiles MQL5 samples (0-file compile) → first launch ≈5 s; the Sponsor's ~96 s was a
  raw install (Phase 11 concern, not current tenants). **Recommended architecture:** neutral golden + versioned
  per-broker `servers.dat` catalogue on host (`C:\GuvFX\catalogue\vN\<broker>\servers.dat`) reusing
  `trading.BrokerServer` DB rows; independent `Golden vX`+`Catalogue vY`; GuvFX broker-selection onboarding
  (server pre-positioned WITHOUT storing any password; no auto-login); unknown-broker → MT5 discovery stays,
  discovered metadata never auto-trusted. **Bounded implementation DEFERRED** (Amber: touches provisioning +
  onboarding; needs Sponsor initial-broker-set decision + Phase 11 golden reconciliation first). Existing
  customers untouched; fixtures torn down. Full evidence:
  `docs/operations/hosted-workspace/BROKER_CATALOGUE_PRESEED_2026-08-26.md`.

- **2026-08-26 - MT5 LIVEUPDATE CONTAINMENT COMPLETE: MT5_LIVEUPDATE_CONTAINMENT_COMPLETE (PR #392, main
  `54f9448`, host-script-only — no backend image change, DEPLOYED + effective).** Natural evidence disproved the
  2026-08-20 containment: a tenant MT5 6073 downloaded + applied build **6140** to
  `%APPDATA%\MetaQuotes\Terminal\<hash>\liveupdate` **despite** `HOSTED_LIVEUPDATE_CONTAINMENT_ENABLED=1`. Root
  cause — the containment enumerated only the per-instance `Terminal\<hash>` staging dirs that **existed at
  provisioning**, but provisioning runs **before first launch** so none exist yet and `<hash>` (a one-way hash of
  the install path) is not knowable in advance; the update staged to an uncovered per-hash path and swapped the
  binaries on restart. **Fix (additive, two scripts, in the byte-identical certified `Apply-LiveUpdateContainment`
  body shared by `Contain-GuvfxLiveUpdate.ps1` + `Relaunch-GuvfxTerminal.ps1`):** (1) **PRIMARY W^X exe-
  immutability** — deny the tenant `Write,Delete,ChangePermissions,TakeOwnership` on `terminal64.exe`,
  `MetaEditor64.exe`, `metatester64.exe` (**Read/Execute retained**; MT5 never writes its own binaries), the durable
  control that blocks the final binary **swap** regardless of which staging path MetaQuotes uses; (2) **SECONDARY
  parent-`Terminal` deny** (container-inherited) so **any future** per-hash `<hash>\liveupdate` a first launch forks
  inherits the deny. Tenant stays **non-admin**; runtime data stays writable. **Evidence:** interactive stale-build
  cert (non-admin `guvfx_u_990002`, 6073 runtime, containment applied, 11-min live session) — MT5 usable,
  `consent.exe`=0 (no UAC), `WebInstall`=0 + `Terminal`=0 (staging blocked), all three exe hashes **BEFORE==AFTER**,
  build stays **6073** (no swap); **RULE-11 positive control** — deny-protected `terminal64.exe` tenant-write
  **BLOCKED** vs unprotected copy **succeeds** (ACL load-bearing); RULE-9 ASCII-only + `ParseFile` clean on host PS
  5.1.26100; `hosted_workspace`+`terminal_provisioning` **2270 tests pass** (incl. byte-identical body guard).
  **Deploy:** both scripts staged to `C:\GuvFX\hosted\scripts` with SHA verify (Contain `D514D8A9…`, Relaunch
  `8A9D9605…`), `GuvFXHostedExecutor` restarted → `verify_scripts` clean → **listening 100.79.101.19:8790**; flag
  already ARMED so the improved containment is now effective for the **next** provisioned tenant. **Existing tenants
  (CZ/support@/Brian/Patrick) NOT auto-migrated.** **Limitation (stated):** the headless `/shell` cert launch did
  not *trigger* a fresh LiveUpdate network check (no broker "Open an Account"), so the block was observed
  structurally (immutable swap target + denied staging), not as a live 6140 download intercepted mid-flight — the
  original defect's real 6140 download is the natural-evidence proof the update path fires. **Rollback:** host
  `Contain-GuvfxLiveUpdate.ps1.preLUCONTAIN.bak` (`155E7F5D…`) + `Relaunch-GuvfxTerminal.ps1.preLUCONTAIN.bak`
  (`F7493D14…`), then restart the daemon; no backend image to revert. Overall onboarding stays
  **BETA_HOSTED_INTERACTIVE_ONBOARDING_INCOMPLETE** — the broker-neutral golden + managed broker catalogue is the
  next separate P0.

- **2026-08-25 - NATIVE SINGLE-INSTANCE LAUNCHER: BETA_NATIVE_LAUNCHER_ARMED (PR #391, main `d0f5d8f`, backend
  image `3b8401cc9a85`, DEPLOYED + ARMED).** The certified native launcher (`C:\GuvFX\launcher\guvfx_launch.exe` —
  makes a browser refresh/reconnect idempotent instead of forking a duplicate `terminal64 /portable` that stalls
  onboarding at "Detecting your account…") is now authoritative for FUTURE hosted-tenant provisioning behind
  `HOSTED_NATIVE_LAUNCHER_GATE_ENABLED` (ON). **Interactive certification passed on the production host (0 HIGH/0
  MEDIUM)** against the actual launcher + actual per-SID AppLocker + a genuine RemoteInteractive RDP session
  (xfreerdp `/shell` + Interactive scheduled task, throwaway `guvfx_u_990001`): initial/refresh/concurrent/
  reconnect = 1; ≥2 pre-state → `duplicate_terminal` (kills neither); wrong identity → `refusing_identity`;
  cross-tenant isolated; production preserved; clean teardown + negative existence. **Arming:** Stage 8
  `verify_remoteapp` publishes+verifies the launcher (`Path=guvfx_launch.exe`, `CommandLineSetting=2`, no
  `/portable`) via a signed, `params_allow`-validated `target` param (flag read backend-side in
  `host_executor.verify_remoteapp`); new REQUIRED Stage 9a `verify_native_launcher` (exists/SHA256/ACL/AppLocker-
  allow/runtime) fails closed → `PREP_LAUNCHER_FAILED`. Launcher SHA pinned in `C:\GuvFX\launcher\
  .guvfx_launcher_manifest` (`CE2097…94765`, matches installed). **Armed proof end-to-end:** `verify_remoteapp(990001)`
  → `exe=guvfx_launch.exe, exact=True`; fail-closed proven (no-runtime → `runtime_exists:False`). Existing tenants
  (CZ/support@/Brian/Patrick) NOT migrated — all RemoteApps still `terminal64`. Rollback: backend
  `rollback-prelauncherarm:latest` (`76ea3f4e788a`), host `*.preLAUNCHERARM.bak`, remove the beta.env flag. Overall
  onboarding stays **BETA_HOSTED_INTERACTIVE_ONBOARDING_INCOMPLETE** — the MT5 build/update/UAC lifecycle is a
  separate unresolved P0.

- **2026-08-20 - PROACTIVE MT5 LIVEUPDATE CONTAINMENT: BETA_UNATTENDED_ONBOARDING_READY (PR #389, main `c1beb52`,
  backend image `76ea3f4e788a`, DEPLOYED + ARMED).** The final documentation customer exposed a fresh-onboarding
  liveness defect: on a fresh tenant's first MT5 launch, LiveUpdate forked a non-portable sibling terminal that
  carried the broker login while the bridge stayed pinned to the login-less /portable -> account_info hung ->
  onboarding stalled at "Detecting your account..." (failed closed, but needed operator repair). Fix: apply the
  CERTIFIED Variant-A containment PROACTIVELY during provisioning, before first launch. New required, fail-closed
  host step `apply_liveupdate_containment` in `prepare_hosted_slot` (after populate_runtime), behind
  `HOSTED_LIVEUPDATE_CONTAINMENT_ENABLED`: the host ensures the tenant profile exists (userenv `CreateProfile` -
  no interactive session, no MT5 launch) then applies the tenant-scoped Deny-write on the roaming LiveUpdate
  staging (`%APPDATA%\MetaQuotes\WebInstall` + per-hash liveupdate), read-back verified. Unverifiable
  profile/containment -> slot stays NON-READY (preparing/retry UX). Reuses the certified body byte-identically
  (divergence-guarded vs `Relaunch-GuvfxTerminal.ps1`); RemoteApp/first-launch semantics unchanged; CZ refused
  four ways. 18 new tests; CI all green on `96a051d`. New host primitive `Contain-GuvfxLiveUpdate.ps1`
  ParseFile-validated + staged to the executor scripts_dir; host executor modules (protocol/dispatch/runner)
  updated + `GuvFXHostedExecutor` restarted (ports 8788-8791 up, sacred terminals alive). CERTIFIED on the real
  host: (a) throwaway-identity preflight `guvfx_u_999999` proved profile-absent -> CreateProfile -> containment ->
  read-back -> idempotency (Deny count exactly 1) -> cross-SID isolation (control slot ACL byte-identical) ->
  full cleanup + negative existence, no ProfSvc lock; (b) end-to-end signed dry-run through the :8790 daemon for
  the (deleted) throwaway returned the primitive's own `tenant_resolution_failed` JSON, proving the full armed
  chain executes and fails closed. Golden AFTER: CZ acct1 BYTE-IDENTICAL (523 trades); support@ acct25 +3 new
  autonomous trades only (jobs SUCCESS); Node-2 max=12/occ=1/free=11 unchanged; population 4 unchanged; 0 stuck
  jobs; 0 workspaces at PROVISIONING (armed stage acts only on genuinely-new tenants). Rollback anchors: backend
  image `guvfx-prod-guvfx-backend:rollback-preLUCONTAIN` (512544fbee46), host `C:\GuvFX\hosted\_rollback_lu`,
  `beta.env.bak-preLUCONTAIN`. STOP: do not invite/create customers - Programme Director owns the launch decision.

- **2026-08-20 - FINAL DOCUMENTATION-BETA PURGE: DOCUMENTATION_BETA_PURGED_PRELAUNCH_READY (prod ops, no code change).**
  Removed the recreated disposable documentation customer `beta.guvfx01@gmail.com` (rediscovered: User33 /
  TradingAccount29 / MT5 1302575 / HostedMt5Workspace16 / AccountProvisioning22 / HostedExecutionEndpoint5 :8800 /
  guvfx_u_29 / CustomerTelegramBinding2). Phase-0..3 gates: identity unambiguous, MT5 1302575 unique to acct29,
  Strategy13 customer-exclusive (0 other-user assignments), acct29 execution/trade state = 0, only PROTECT =
  AccountProvisioning22. Anchors: pg backup `guvfx_preDOCPURGE33_20260820T135548Z.sql.gz` (sha256 da482b31b77befd9,
  161MB uncompressed); Golden BEFORE CZ `354a06ec` / support@ `0f12487c` / topology `e79f4495`. Purge (guarded txn):
  delete AccountProvisioning22 FIRST then User33.delete() = 174 rows; SET_NULL evidence preserved (AuditEvent 123734
  unchanged/13->NULL, CustomerNotification 26 unchanged/2->NULL). Host: 5 tenant tasks disabled+unregistered, :8800
  bridge + accounts\29 terminal torn down (via stopping the bridge/relaunch tasks - no manual PID kill), RemoteApp +
  accounts\29 + tenants\29 removed, RDU + local user removed. Golden AFTER: CZ + support@ BYTE-IDENTICAL; node2
  max_accounts=12 UNCHANGED, occ 2->1 (support@ only), free=11; ports :8788/:8789/:8790/:8791 intact; sacred terminals
  (CZ 7812 / support@ 11780 / golden 3972) never restarted. Email FREE; 0 DB orphans. Residual benign orphan:
  `C:\Users\guvfx_u_29` profile (ProfSvc hive Loaded; scheduled delete-on-next-reboot; reboot withheld to protect
  sacred terminals - matches prior-cycle orphans). STOP: do NOT invite beta / create test customer / connect support@
  Telegram - Programme Director owns final launch certification.

- **2026-08-20 - TELEGRAM WEBHOOK DEADLOCK: FIX DEPLOYED + QUEUE CLEARED -> HUMAN_TELEGRAM_START_REQUIRED
  (backend PR #388, main `56a49af`, image `512544fbee46`).** The customer-bot webhook returned 400 for
  deterministic rejections (expired/invalid/consumed token, non-private, id mismatch, chat-already-bound);
  Telegram retries non-2xx in order, so a stale /start pinned the queue and blocked every later one (tokens
  expire in ~10min -> self-reinforcing deadlock; pending stuck, repeated 400). Fix: webhook ACKS permanent
  rejects with 200 (bind/notify nothing, drop); TelegramUnavailable->503, unexpected->500 (retryable); auth
  stays 403; logs carry only a sanitized reason code. redeem_connection_token UNCHANGED (single-use, expiry,
  private-chat, unique ownership, cross-user rejection all preserved). 97 tests (400->200 + transient-retryable
  + stale-does-not-block + no-secret-logging); adversarial self-review 0/0. DEPLOY GOTCHA (caught+fixed): the
  first `compose up` recreate DROPPED CUSTOMER_TELEGRAM_* because `customer-telegram.env` was not wired into
  any compose file (only manually injected at the policy deploy) -> webhook 404'd -> restored by adding
  `customer-telegram.env` to guvfx-backend in docker-compose.override.yml (recreates now safe). Phase F:
  re-registered webhook (same url/secret/allowed_updates) with drop_pending_updates -> pending=0, last_error
  cleared. Sacred: support@/CZ unbound, 0 bindings (no fabrication), execution/MT5/bridges/Wayond untouched.
  Rollback anchors: image `rollback-preTGWEBHOOK`, `docker-compose.override.yml.bak-preTGWEBHOOK`. STOP: Sponsor
  must Connect Telegram from beta user33 with a FRESH /start; observation resumes after.

- **2026-08-20 - ONBOARDING "DETECTING YOUR ACCOUNT" RECOVERY: HUMAN_LOGIN_REQUIRED (host-only, no code change).**
  Recreated beta user33/acct29(1302575)/ws16 stuck at "Detecting your account" because an MT5 LiveUpdate forked
  the tenant terminal: the bridge (:8800, MT5_TERMINAL_PATH=portable) observed a login-less portable terminal
  doing a LiveUpdate, while the customer's 1302575 login lived on a second NON-PORTABLE/roaming instance ->
  account_info hung, no observation ever landed. Fix: froze the acct29 bridge/watchdog (prevent race-launch),
  invoked the governed AJ#6.4 relaunch primitive (resolve_host_executor(29).relaunch_terminal) which contained
  LiveUpdate (deny-write staging) + closed BOTH terminals + relaunched exactly ONE /portable, then thawed the
  bridge. Result: contained:true/closed:true/relaunched:true/ok:true; exactly ONE portable terminal (pid 8564),
  0 updaters, :8800 back up, sacred (:8788/:8789/:8790, CZ/support@ terminals) intact, ws16 UNCHANGED (no
  fabrication). The recovered portable terminal has NO saved login (customer's login was on the killed roaming
  instance) -> Sponsor must re-login 1302575 via RemoteApp; run_hosted_observations cron (1/min) then progresses
  it naturally. NOTES: capability_recovery.py only targets CONNECTED+trade_allowed=False (not WAITING_FOR_LOGIN),
  so an onboarding-phase fork needs the relaunch primitive invoked directly; HOSTED_CAPABILITY_RECOVERY_ENABLED
  already True. Empty MT5_EXPECTED_LOGIN in tenant bridge.env is BY DESIGN (per-job pin authoritative; env
  ignored under MT5_REQUIRE_IDENTITY_PIN=1) -> no code change. No mutation to DB/execution/identity guarantees.

- **2026-08-20 - PRE-BETA POPULATION CLEANUP: BETA_USER_POPULATION_CERTIFIED (DB+host, no repo change).**
  Authorised destructive cleanup after the population audit. Verified pg_dump backup
  (`_prebeta_cleanup_backup_20260820.sql.gz`, sha `d7950e99`). PURGED beta.guvfx01 (user 32/acct28/1302575):
  atomic txn deleted SignalExecutionPlan(16)+ProposedOrderLeg(48), AccountProvisioning, then User cascade
  (2854 rows) — while PlanAuditEvent/PromotionAuditEvent/AuditEvent/CustomerNotification were SET_NULL
  PRESERVED+anonymised (retention contract is schema-encoded). Host: killed acct28 terminal64/:8800 bridge,
  removed tasks/RemoteApp/dirs/guvfx_u_28. DEACTIVATED dormant superuser a@a.com (is_active/staff/super=False,
  unusable pw) rather than delete — it is created_by/actor on ~30 governance records (SET_NULL), so deletion
  would strip audit authorship. Archived orphan accounts (285MB->_rollback), removed orphan acct27 tasks.
  KEPT: port 8790 = hosted-executor daemon (operational, SYSTEM, Tailscale-bound); guvfx_b_slot1..4 (non-admin
  warm-capacity pool, task-referenced). Sacred preserved: CZ+support@ series_sha byte-identical, endpoints
  READY/healthy, 0 stuck jobs, terminals running. Final: 4 users (nuno super, system, support@, a@a.com
  deactivated), accounts {1,25}, 0 Telegram bindings, node2 max=12 occ=1 free=11 (unchanged max). Zero DB/host
  orphans. Rollback not required.

- **2026-08-20 - CUSTOMER TELEGRAM PRODUCT POLICY: IMPLEMENTED, NOT DEPLOYED.** Branch
  `feat/customer-telegram-policy-preferences` on main `5d8c534` removes the customer Trade observer/reconciler,
  makes live-entry/raw/unknown events fail closed at enqueue and delivery, and adds winner ON, loser/breakeven
  OFF, TP ON, system ON preferences. StrategyAssignment-scoped intent, readiness one-shot persistence,
  EN/JA Settings/Configure/onboarding UX, localized customer result cards, and 390 px evidence are implemented.
  Verification: 94 focused backend notification tests (26 policy cases), 4,460 full backend (1 skip), and 307
  frontend tests; lint 0 errors / 18 existing warnings; parity, production build, secret scan and `make check`
  green. Adversarial review is 0 HIGH / 0 MEDIUM; exact-head CI remains pending.
  Production was read only and remains on the pre-policy pilot revision with both customer Telegram flags ON;
  broader beta use is prohibited until this focused PR is merged and separately deployed. See
  `docs/product/CUSTOMER_TELEGRAM_PRODUCT_POLICY.md`.

- **2026-08-20 - BETA MARKETPLACE CURATION: BETA_MARKETPLACE_CURATED (main `a269ceb`, PR #386). MERGED, NOT
  DEPLOYED.** Wayond WIM Strategy (the only strategy with a working customer path) appeared last in the
  Marketplace behind non-executing research templates (one, mp-003, with no backend template). Fix
  (frontend/presentation only, fail-closed): explicit `featured` + `betaAvailable` seed fields — only
  strategies explicitly marked available are shown (prototypes/broken/unproven withheld by default), Wayond
  pinned first via a featured-first sort (never PK/date/alpha) with a Featured badge + a truthful "more coming
  soon" note; EN/JA added. No backend/execution/routing/sizing/assignment change; seed defs kept; 0 non-Wayond
  owners so nothing orphaned. 12 marketplace tests; verified desktop + 390px EN/JA. Returned for Programme
  deployment coordination (a frontend deploy would also bundle in-flight i18n on main).

- **2026-08-20 - P0 PROD BUILD-CONTEXT DRIFT REMEDIATION: PROD_BUILD_PROVENANCE_CERTIFIED (runbook PR #385,
  main `35b1f09`).** `/home/ubuntu/guvfx-prod/backend` had drifted from the canonical git source -- missing
  `execution/snapshot_transport.py` (the #378 per-tenant isolation firewall), stale `breakeven.py`, plus junk
  and a stray `.env`. Forensic (read-only): no compose `build:` context, NO running container mounts the tree,
  cron uses `docker compose exec` -> classification B (documented build context only, not runtime-required).
  Fix: the path is now a SYMLINK to `/home/ubuntu/guvfx-app/backend` (canonical git working tree); the stale
  tree was archived to a tarball rollback anchor and removed. Negative proof: `readlink -f` = canonical,
  resolved `snapshot_transport.py` is the same inode as canonical, 0 junk. Zero runtime change (all containers
  RestartCount=0, image unchanged, CZ byte-identical control; support@/beta differ only by +3 newly-closed
  live trades each). Runbook updated to build from the canonical checkout. CI green (one unrelated flaky
  notifications test cleared on re-run; flagged separately).

- **2026-08-19 - P1 CASH-FLOW-AWARE BALANCE BASELINE: PASS (main `ba5ee87`, PR #383). GREEN.** The Trade
  History balance chart derived opening as `current_balance - total_trade_pnl` -- correct for a single
  initial deposit (never counts a deposit as trading P&L) but it back-dated any MID-PERIOD deposit/withdrawal
  into the opening baseline. Fix (backend-only): `_fetch_mt5_balance_ops` reads the account's OWN per-tenant
  deal snapshot (deposits/withdrawals + credit) behind the #378 firewall, ticket-deduped, fail-closed;
  `_compute_balance_series` grounds opening on real funding ONLY when `balance == net_funding + trading_pnl`
  reconciles within a small FIXED tolerance, rendering later cash flows as dated steps (never P&L) -- else
  fails closed to the previous reconstruction (never fabricates funding). Response adds net_funding /
  trading_pnl / credit. Live: beta 1302575 + support@ ground on real $50k (support@ series byte-identical);
  CZ 1302561 fails closed unchanged (funding older than the 90-day window). Isolation 404 intact. Deploy:
  built from clean git guvfx-app/backend, recreated only guvfx-backend (ingest untouched); rollback
  `guvfx-prod-guvfx-backend:rollback-preCASHFLOW`. Adversarial: R1 3 MEDIUM + 1 LOW fixed, R2 0/0. Remaining
  P1: durable funding-operations ledger (so pre-window-funded accounts like CZ reconcile too).

- **2026-08-19 - P0 BETA ANALYTICS RECONCILIATION: PASS (main `80cc327`, PR #382). GREEN.** (A) Trade History
  balance chart showed ~10k for a ~$50k hosted account: the MT5 balance fetch was gated on
  `account.mt5_instance` (None for hosted; identity on AccountProvisioning) -> synthetic 10000 fallback. Fix:
  `_account_windows_username` resolves AccountProvisioning -> real balance grounds the auto-scaling chart
  (live: source=last_used, balance 49994.55, chart ~50k). (B) /analytics/strategy-metrics hard-coded account
  "13" -> HTTP 404, manual internal-ID entry, no Wayond WIM. Fix: backend includes assigned strategies (Wayond
  WIM shown, "No attributed trades yet", no fabricated attribution, account_number returned); frontend
  discovers owned accounts, auto-selects, labels by MT5 number (never DB PK), customer-safe states. Deploy:
  backend `60aa74d7ea07` + frontend `fb1fa5d4b7a0` (rollback-preANALYTICS tags). Adversarial 0/0. Golden
  unchanged; foreign-account 404; no execution/data change. i18n EN/JA = P1 (separate packet).

- **2026-08-19 - P0 TRADE-SYNC FRESHNESS: PASS (main `4e39caa`, PR #380). GREEN.** Closed MT5 trades lagged
  ~1h in GuvFX for hosted accounts. Root cause (C): the periodic READ-ONLY position sync
  (`breakeven._ensure_position_sync`, run every ~30s by the tp-protection-watcher over PROMOTED plans) resolved
  windows_username from `account.mt5_instance` = None for hosted per-tenant accounts (identity is on
  AccountProvisioning) -> every hosted tenant silently skipped -> only the hourly order-triggered sync. Fix:
  hosted-aware `_sync_windows_username` (AccountProvisioning, PROVISIONED + is_admin=False, flag-independent);
  protection path unchanged (no execution-semantics change); + per-account freshness telemetry in
  operations_summary. Deploy: tp-protection-watcher + backend on img `7340f2531b61` (workers unchanged; rollback
  `rollback-preSYNCFIX=5e3beb0dbf40`). Adversarial 0 HIGH/0 MEDIUM. Live: 4 breakeven_sync fired (was 0), 3
  tickets filled (+2.12/+3.93/+6.78), acct28 reconciled to -20.11 == MT5; Golden unchanged; isolation intact.
  Steady-state ~5-35s (was ~1h). TELEGRAM_DATA_FRESHNESS_GATE=OPEN.

- **2026-08-19 - P0 TRADE-DATA RECONCILIATION: PASS (main `ab10f0b`, PR #379, backend-only). GREEN.**
  After the isolation repair, the beta account's Trade History showed "No trade history yet" + Dashboard
  0/0W/0L despite 9 correct durable trades. Root cause = read-model, not isolation/ingest: `_build_round_trips`
  FIFO-paired BUY<->SELL legs and dropped orphans, but each Trade row is a COMPLETE POSITION -> a long-only
  (all-BUY) account had every position dropped -> count 0 (masked before by contaminated mixed-side support@
  trades that paired). Fix: emit each closed position as one round-trip; unify both trade writers on position
  rows via shared `trading/position_ingest.build_positions_from_deals` (live worker untouched). Adversarial 0
  HIGH/0 MEDIUM. Deploy backend img `5e3beb0dbf40` (rollback `rollback-preRTFIX=bac6a5e84828`). Reconciled:
  acct28 Trade History = 9 closed round-trips, net -23.77 == MT5 balance profit -23.77; 0 contamination;
  Golden AFTER==BEFORE (CZ/support@ byte-identical); isolation intact (:8800->1302575 PASS, cross-read REFUSED).

- **2026-08-19 — P0 DATA-ISOLATION BREACH: RESOLVED + DEPLOYED + REPAIRED (BETA_DATA_ISOLATION_PASS). 🟢**
  Beta customer acct28's Trade History showed an exact duplicate of support@'s 20 trades (0.40 vol, +545.60).
  ROOT CAUSE: MT5 deals READ used a single global `AGENT_BASE` (node2-order-worker `=:8789`, support@'s bridge)
  and `mt5_signal_bridge.fetch_deals_snapshot` ignores the username param (attaches to its own MT5_TERMINAL_PATH),
  so acct28's ingest read support@'s (1302587) deals; `upsert_trades` wrote them under acct28 with no identity
  check. FIX (main `53310c5`, PR #378, no migration): `execution/snapshot_transport.py` —
  `resolve_account_snapshot_base` routes every customer MT5 read to the account's OWN endpoint bridge (fail-closed
  via durable `readiness_provider`, never a global/sibling bridge) + `verify_snapshot_identity` (observed
  login==account_number); bridge returns `account_login`/`account_server` + new `/mt5/snapshots/account`;
  `confirm_broker_account` stamps `ingest_cutover_time`. Wired into ingest worker + SyncNowView + analytics
  balance. Adversarial 0 HIGH/0 MEDIUM (1 fail-open HIGH fixed). DEPLOY: backend img `bac6a5e84828`; bridge sha
  `819e62b0` to both host locations; 3 bridge tasks + backend + both ingest workers restarted. LIVE PROOF:
  :8788→1302561/:8789→1302587/:8800→1302575 (firewall PASS), cross-read REFUSED. REPAIR (backups
  `guvfx_preISOFIX`/`guvfx_preREPAIR`, rollback img `rollback-preISOFIX=a958bcf49047`): 20 contaminated acct28
  rows deleted (+20 outcomes +24 notifications cascade), re-ingested acct28's OWN 3 trades (242767/8/70, 0.01,
  net +5.69). support@ 20-trades/0.40 + CZ 523 UNCHANGED; Golden AFTER==BEFORE. **TELEGRAM_RELEASE_GATE=OPEN**
  (data-isolation blocker cleared; actual Telegram activation remains the separate PM-paused packet).

- **2026-08-19 — P0 BETA LAUNCH: SAFE DEFAULT LOT (0.01) + BETA CAPACITY (≥10 free): DEPLOYED, adversarial
  0 HIGH/0 MEDIUM. 🟢** MERGED main `eb14e12` (PR #376, exact-SHA CI green). Backend image `56a71fceeb41`
  built from guvfx-app@`eb14e12`, `guvfx-backend` recreated ONLY (node2-order-worker/tp-watcher/provisioner
  NOT restarted — behaviour unchanged). NO migration. Rollback img `guvfx-prod-guvfx-backend:rollback-preP0LOT`
  =`af44a27677ae`; backup `guvfx_preP0LOT_20260819T132149Z.sql.gz` (155MB/113tbl, sha `030667b556b22948`).
  **CAPACITY:** node-2 `max_accounts` 4→**12** (occ 2 → **free 10**); node-1/CZ unchanged (10). Golden AFTER
  ==BEFORE (CZ `64831f70`, sup@ `c471ad92`); support@ asn10 0 rows/0.40 unchanged; acct28 asn12 0.01 v1
  unchanged; CZ asn7/8 0.02/0.40 unchanged; only 1 leg-sizing row total (no backfill); endpoints
  :8788/:8789/:8800 READY + all 3 bridges HTTP 200 ok; 0 ExecutionJobs created by deploy. Overall ops health
  is CRITICAL from 4 PRE-EXISTING execution-pipeline alerts (TP-protection plan#184/#103, exposure job#20667,
  recovery breaker) — NOT this packet; capacity signal HEALTHY. Live fresh-customer=0.01 proof is Nuno-gated
  (proven by regression suite on deployed SHA, not manufactured). **P0-A root cause:**
  the signal-copy acquisition seams (`signal_copy_get`/`signal_copy_arm`, `strategies/views.py`) created the
  AUTO_DEMO ti_signals assignment but seeded NO `AssignmentLegSizing` row, so a fresh Wayond customer both
  displayed AND (via `signal_planning._customer_leg_size_override`) sized at the ti_signals **source cap
  0.40** — only the classic `marketplace_assign` path seeded 0.01, which signal-copy bypasses. **Fix
  (code-only, additive):** new `strategies.models.seed_default_leg_sizing()` (idempotent get_or_create @
  `DEFAULT_LOT` 0.01), called on `created=True` in both seams (inside the existing atomic block) +
  `marketplace_assign` consolidated onto it. Created-only + idempotent ⇒ support@ (asn10, no row → 0.40) and
  Customer Zero **never** seeded/resized; NO migration, NO backfill. Frontend already renders the persisted
  API value (LotSizeControl) — not a display bug; added a guard test. **P0-B:** node-2 occupants=2 (support@
  acct25 + fresh customer acct28, already 0.01 v1) → will raise `max_accounts` 4→**12** (10 free) at deploy;
  host headroom ample (8 cores/32GB, 25.9GB free, 399GB disk, port pool 99 free); NOT stress-certified for 10
  simultaneous active traders (acceptable — admission ceiling only). New `operations_summary._capacity_block`
  early-warning (per-node free; WARN≤2/CRIT 0) restricted to the allocator's admission pool (status=ACTIVE +
  deliverable) after an adversarial MEDIUM fix. `_node_has_capacity` unchanged; extracted `node_occupant_count`
  as the single occupancy source. Tests: strategies/reliability/hosted_workspace + execution suites green (+8
  P0-A + 8 capacity), Django check clean, eslint 0 errors, `next build` OK. **NEXT:** PR→CI→deploy backend
  only→raise node-2 capacity→Phase-10 cert. (Pre-existing, unrelated: 4 frontend vitest tests fail on clean
  `de99004` — login ×3 / support ×1 — separate task.)

- **2026-08-19 — CUSTOMER TELEGRAM NOTIFICATIONS: RECONCILED RELEASE CANDIDATE, DARK INSTALL APPROVED. 🟡**
  Draft PR #371 is reconciled onto current main `cd05c03f` after the P0 default-lot/capacity stream. Exact
  overlap was `backend/strategies/views.py` and this status file; the 0.01 fresh-acquisition seeding at every
  signal-copy seam survives, and no execution-plane file entered the PR. The isolated GuvFX-owned bot plane
  routes only from authenticated owner/account to a verified private numeric `chat.id`; no WIMs/global fallback
  and no command or execution authority. Durable account-scoped trade outcomes now produce TP/progress updates
  and final aggregate WIN/LOSS/BREAKEVEN messages with the customer's full MT5 account number, realised PnL,
  and timestamp; absent durable evidence is deferred. EN/JA Settings has disconnected/connecting/connected
  states and six event toggles; DARK Settings shows explicit EN/JA unavailability and no Connect action.
  Secret-free health includes binding counts and a durable dedicated-worker heartbeat. Adversarial review:
  **0 HIGH / 0 MEDIUM**. Reconciled verification is green: `make check` backend **4,366** (1 skipped),
  frontend **46 files / 288 tests**, lint **0 errors / 19 existing warnings**, parity and 41-page production
  build; focused 92 backend contract/sizing and 7 Settings tests. Exact-head CI is required before merge.
  `0001_initial` remains additive with no
  app-local drift. DARK/default-OFF; no bot, credential, webhook, worker start, message, pilot, or trade.
  Human activation/rotation procedure:
  [`PRODUCTION_ACTIVATION_RUNBOOK.md`](operations/customer-telegram/PRODUCTION_ACTIVATION_RUNBOOK.md).

- **2026-08-18 — ADR-0048 NODE COMMISSIONING + PROVISIONING GATE: BUILT (code/test only, DARK) — STOP for
  Sponsor. 🟡** Closes the one gap disclosed in the prior return: `node_execution_operational()` existed but
  was not integrated into the automatic hosted provisioning / node-commissioning lifecycle. Branch
  `feat/node2-execpath-readiness` (extends `8a31d89`), NOT pushed / NOT deployed, NO prod mutation, NO
  activation, NO order. New `execution/node_commission.py` + command `commission_execution_node` — a
  **server-derived, deterministic, idempotent, DRY-RUN-by-default** node-commission that registers/reuses a
  *dedicated node-aware* `WorkerIdentity` for **exactly one** node and verifies `node_execution_operational`;
  identical for Node 2/3/4 (no account-specific code); refuses Customer Zero nodes, the legacy identity,
  cross-node identity reuse, and — **hard ordering, enforced in code** — any node with un-reconciled stale
  `PENDING PLACE_ORDER` jobs (`STALE_ORDERS_PRESENT`). Worker secret from `$GUVFX_NODE_WORKER_SECRET` only.
  Provisioning insertion point = `hosted_workspace.provisioning.allocate_workspace_node` behind DARK
  `HOSTED_EXECUTION_PATH_GATE_ENABLED` (default OFF): an automated hosted account (never CZ) may only bind an
  execution-operational node, else fail-closed `ALLOC_NODE_NOT_EXECUTION_OPERATIONAL` (gate OFF = legacy
  behaviour byte-identical). Stable read-model `execution_path_state(account)` → `{execution_path_ready,
  execution_path_reason}` (bounded vocab: ready/no_worker/worker_stale/worker_revoked/bridge_unhealthy/
  node_inactive/route_invalid/not_hosted/expected_dark/indeterminate). A commissioned node **authorizes NO
  customer and places NO order** (ADR-0047 tier B + live bridge tier D unchanged). +19 tests
  (`tests_node_commissioning.py`: future-beta E2E can't reproduce the missing-worker failure, CZ/legacy/
  cross-node/stale isolation, allocation gate OFF/ON, read-model reasons). ADR-0048 + Node-2 runbook amended
  to separate NODE COMMISSIONING from CUSTOMER EXECUTION AUTHORIZATION. Supersedes the "Follow-up eng: wire
  `node_execution_operational` into allocation" line below.

- **2026-08-18 — ADR-0048 EXECUTION-PATH READINESS + STALE PRE-ACTIVATION RECONCILER: BUILT (code/test only,
  DARK) — STOP for Sponsor. 🟡** Fixes the Node-2 root-cause CLASS from the P0 forensic: the platform
  conflated four readiness tiers and treated a node with `status=ACTIVE` as executable even with no worker to
  claim its jobs. Branch `feat/node2-execpath-readiness` (`fad465f`), NOT pushed / NOT deployed, NO production
  mutation, NO activation, NO order. New concept-C read-only surface `execution/node_execution.py`
  (`worker_authorized_nodes` shared rule, `eligible_order_claimant`, `node_execution_operational` commission
  gate, `scan_execution_path_health`) — composes existing route/claim/ComponentHealth pieces, fail-closed,
  DARK-safe, NEVER an order authority (live bridge gate unchanged). `WorkerIdentity.last_seen` (additive
  migration `0031`) stamped throttled in the claim seam; `views.next_job` now derives node-awareness from the
  shared rule so readiness can't drift. Stale reconciler `execution/stale_reconcile.py` +
  `manage.py reconcile_stale_preactivation_orders` cancels never-claimed PENDING PLACE_ORDER jobs → FAILED
  (`select_for_update(skip_locked)`+compare-and-set; can't race a live claim; PENDING-only) then reuses
  `resolve_completed_plans(account_id)` PROMOTED→CLOSED to release the `account_exposure_exceeded` cascade —
  DRY-RUN default, refuses Customer Zero + acct 18, idempotent, audited, places no order. Terminal state =
  FAILED (no new job state invented). Read-model 4th tier (EXECUTION-PATH/DISPATCH) = **doc only** (ADR-0048).
  31 focused tests incl. exposure-cascade regression + node/worker isolation; **`make check` green (backend
  4183 OK, lint 0 errors, build OK)**. ADR-0048 + Node-2 activation runbook + rollback authored. **SCOPE
  NOTE:** `node_execution_operational` predicate + commission command exist and are tested, but are NOT yet
  wired as a hard gate into the automatic `allocate_workspace_node`/`prepare_hosted_slot` path — that
  integration is a documented follow-up. **STOP: Sponsor review; the live activation + first-fill remain
  Nuno-gated (Red).**

- **2026-08-18 — AJ#7.2.1 WAYOND JOURNEY NORMALIZATION: DEPLOYED to production (Sponsor-approved). 🟢**
  FF-merged `feat/aj72-wayond-normalize` → main (`d46e109`→`4ddb211`, pushed; local==origin==GitHub); CI GREEN
  on the exact merged SHA (governance/backend/frontend/market-data/research all success). **No migration.**
  Backend image `8d1177449218` (recreated `guvfx-backend` only; `migrate --check`=0), frontend image
  `374a51d4d5b0` (build-info gitCommit=`4ddb211`, flags DARK: broker-connectivity+operations `false`);
  rollback tags `rollback-preAJ721` (backend `3af8cf847873`, frontend `b1f0c5d4ff2c`); pg backup
  `guvfx_preAJ721_20260818T052636Z.sql.gz` (sha `1952ffc1…`). **Live read-model cert (acct 25 / support@,
  read-only):** the customer's ONE Wayond product renders EXACTLY ONCE — `signal_copy_status.strategy_id=10`
  dedups the generic row, `Strategy.is_signal_copy_backed=True` gives the honest "Automated" badge (never green
  "Active"), chip = **Enabled + Manage**; Configure renders the truthful enabled state (no false "getting
  ready", no `/onboarding/hosted` bounce); Customer Zero's own strategies unflagged/unhidden (staff-view
  cross-tenant flag = documented LOW). **Live Wayond execution UNCHANGED:** assignment 10 `updated_at` identical
  (`22:41:58`), workspace EXECUTION_READY/authorized/enabled/trade_allowed, router still targets acct 25,
  provider `ti_signals` ARMED; **0 new jobs, 0 new trades** since deploy. **CZ + acct 18 structural Golden
  AFTER==BEFORE byte-identical** (`80379700…` / `8c4dd6fb…`; acceptance graph `ea94029e…` also identical).
  **Live verdict = ENABLED AND LISTENING, but ORDER EXECUTION BLOCKED:** since enablement 4 `ti_signals`
  signals arrived → 2 promoted → **6 PLACE_ORDER jobs for acct 25 sit PENDING (node 2, worker_id empty), 0
  fills** — the **pre-existing Node-2 order-bridge activation gap** (`Activate-Node2Bridge.ps1` never run for
  support@), on the SACRED execution path, **out of scope** for this UX/read-model deploy and **not touched**.
  Zero production customer mutation beyond the code deploy; no signal/job/order manufactured.

- **2026-08-18 — AJ#7.2 WAYOND JOURNEY NORMALIZATION: BUILT + reviewed, NOT deployed — STOP for Sponsor. 🟡**
  Objective A (code, no deploy): the customer's ONE Wayond product now renders EXACTLY ONCE. My Strategies
  (`strategies/page.tsx`) lifts the automated status/journey fetch to the parent and DEDUPES the generic
  Strategy list by hiding the backing row whose id == new `signal_copy_status.strategy_id` — so the misleading
  second "Wayond WIM Strategy — Active" entry is gone; the managed section carries a customer-facing lifecycle
  chip (Setup required / Ready to enable / Enabled / Needs attention) instead of `Strategy.is_active` "Active".
  Generic strategies keep their honest user-controlled Active/Inactive toggle. Badge honesty is server-driven:
  a new read-only `Strategy.is_signal_copy_backed` flag makes any still-visible backing row render as a neutral
  "Automated" badge, never `Strategy.is_active`'s green "Active" — and the client preserves that flag across the
  Actions toggle PATCH. Dedup runs CLIENT-side in lockstep with the managed card (both read the same status
  fetch), so if the status fetch fails the product renders ONCE (backing row stays), never zero times. Ambiguous
  ownership (no single `strategy_id`) FAILS OPEN to visibility — nothing is silently hidden. Configure
  (`configure/page.tsx`) now
  self-updates: while genuinely PREPARING it polls readiness and transitions "getting ready" → "Ready to enable"
  in place (no nav away/back), with a fail-safe that never downgrades on a transient miss; a workspace that will
  NOT self-heal (journey failed to load, or terminal `WORKSPACE_UNAVAILABLE`) shows an honest "needs attention"
  + Contact support instead of a false auto-update promise. Enable flow UNCHANGED (modal + ADR-0047 consent, no
  auth on load, no separate authorization pages). NO migration (reuses StrategyAssignment). Branch
  `feat/aj72-wayond-normalize` (`d46e109`→…→`bbd2780`), NOT pushed, NOT deployed. `make check` green
  (backend 4152 OK, lint 0 errors, build OK); full vitest 236. Adversarial review (6 lenses × adversarial
  verify, Workflow) ran to convergence over 9 rounds → **0 HIGH / 0 MEDIUM**; every intermediate finding was
  self-introduced by a prior round's fix and re-closed. The decisive architectural fix: dedup and the managed
  card must stay in LOCKSTEP on the same client status fetch, so the product can never render zero times (an
  earlier server-side dedup made it VANISH on a status failure). Residual LOW items documented + accepted.
  Objective B (READ-ONLY live cert of the Sponsor's now-enabled Wayond): verdict **A — WAYOND LIVE AND
  LISTENING** (assignment routable, auto-router targets acct 25, order-time gate intact). Zero prod mutation
  this packet: no signal, no execution job, no order; the enabled Wayond assignment (id 10), Customer Zero
  (acct 1) and acct 18 untouched. CZ Golden unchanged by construction (no prod writes) — last verified
  `b57182b4…`. **STOP: Sponsor review; NO DEPLOY authorized in this packet.**

- **2026-08-17 — AJ#6.5 FINAL STRATEGY-SELECTION / AUTHORIZATION LOOP: FIXED + DEPLOYED (frontend) + CERTIFIED on
  support@/acct 24 · Customer Zero byte-identical · STOP for Nuno. 🟢** Fixed a P0 reciprocal navigation loop:
  an EXECUTION_READY hosted customer bounced Marketplace(Wayond "Continue")→`/onboarding/hosted`→("Choose
  Strategy")→Marketplace with no forward path. Root cause: `SignalCopyReadiness` linked to `/onboarding/hosted`
  whenever `can_arm && !armUiEnabled` (`brokerConnectivityEnabled` is a build-time flag, OFF in prod) + via
  `NEXT_NAV[preparing/connecting]`. **Option B**: once ONBOARDING-COMPLETE (`hostedComplete=strategy_eligible`,
  the SAME threshold onboarding's "Choose Strategy" uses) the Wayond card OWNS the forward path and NEVER
  bounces — CASE A (EXECUTION_READY, unauthorized → ADR-0047 "Enable automated trading"), CASE B (authorized →
  live "Enable this strategy" arm), WAITING (not yet executable → reassurance, no bounce); actionable owned
  states keep their live fix; generation guard + owned defence-in-depth. Separation preserved (capability ≠
  authorization ≠ arm ≠ order); order-time gate untouched; side B unchanged. **Two Workflow adversarial rounds**
  found + fixed a HIGH (threshold misalignment) and a MEDIUM (WAITING masked actionable states) → re-verified
  **0 HIGH / 0 MEDIUM**. Also fixed a pre-existing red inherited from AJ#6.4 (`tests_host_primitive_runner.py`
  asserted `RESERVED_ACCOUNT_IDS=@(1)` vs deployed `@(1,18)`). FF→main `cc7bde1→dbe42bb`; frontend rebuilt
  (`dee99b7f`, rollback `rollback-preAJ65`), `NEXT_PUBLIC_*` DARK. **Cert:** support@ = `strategy_eligible=True`,
  `execution_authorized=True`, Wayond `can_arm=True` → the card renders the live **"Enable this strategy"**
  control, no `/onboarding/hosted` bounce; Wayond arm=FALSE, 0 ExecutionJobs, 0 orders; **CZ Golden
  byte-identical** `b57182b4…`; account 18 untouched. (Nuno's current authorized+armed state is the accepted
  acceptance baseline — he performed the ADR-0047 authorization himself at 15:10 after the AJ#6.4 stop; he also
  assigned a GENERIC `London Session Box Breakout` in MANUAL/TEST — not Wayond, 0 orders.) Evidence:
  `docs/operations/hosted-workspace/AJ65_STRATEGY_AUTHORIZATION_LOOP.md`. **STOP:** the un-clicked "Enable this
  strategy" (Wayond arm) belongs to Nuno.

- **2026-08-17 — AJ#6.4 LIVEUPDATE-SAFE RELAUNCH: DEPLOYED + SHAPE-3 RE-CERTIFICATION PASS on support@/acct 24 ·
  Customer Zero byte-identical · STOP for Nuno. 🟢** Fixed the AJ#6.3 defect (relaunch hit MetaTrader LiveUpdate).
  `Relaunch-GuvfxTerminal.ps1` now applies the certified Variant-A LiveUpdate containment (kill own updater +
  purge `%APPDATA%\MetaQuotes\WebInstall`+`Terminal\<hash>\liveupdate` + Deny-write for the tenant SID) BEFORE
  relaunch, and accepts success only for the canonical trading terminal (fail-closed otherwise). **Three
  adversarial-review rounds** (Workflow) found + fixed a HIGH confused-deputy (an early tenant-PowerShell cut —
  **the host proved the tenant is under AppLocker deny-by-default, which both blocks tenant PowerShell AND
  prevents a tenant creating a junction**; containment moved to LocalSystem-inline with reparse-rejection) and a
  HIGH SACRED-invariant gap (**account 18 was not reserved** — now `_RESERVED_ACCOUNT_IDS=frozenset({1,18})` +
  `.ps1 @(1,18)`). Merged FF→main `1b08358→24f1d7c→882bb37`; backend rebuilt (rollback `rollback-preAJ64`), host
  `.ps1` staged byte-identical `f7493d14…` (ParseFile PASS). **Certification (Phases 11-18):** the corrected
  relaunch restored acct 24's REAL trading terminal (pid 2560, not the updater) → observer → **EXECUTION_READY /
  trade_allowed=True**, while `execution_authorized_at=NULL` / `execution_enabled=False` / ARMED=False / 0
  assignments / 0 jobs / 0 orders — held through re-armed auto-arm cycles (auto-arm candidates=0 every cycle).
  Loop-safety: recovery did not re-fire (`rec_count=1`), no restart loop (host pids stable). UI read-model
  `can_enable_automated_trading=True` (Enable control shown, **NOT clicked**). **CZ Golden byte-identical**
  `b57182b4…` (AFTER==BEFORE); **account 18 untouched** (rec_count=0). `HOSTED_CAPABILITY_RECOVERY_ENABLED` stays
  **armed** (now LiveUpdate-safe + certified). Full evidence:
  `docs/operations/hosted-workspace/AJ64_LIVEUPDATE_SAFE_RELAUNCH.md`. **STOP:** MT5 technically ready; GuvFX not
  authorised — Nuno alone clicks Enable automated trading.

- **2026-08-17 — AJ#6.3 EXECUTION-AUTHORIZATION + SHAPE-3 RECOVERY: DEPLOYED (DARK) · Shape-3 cert FAIL (real
  LiveUpdate defect found) · recovery DISARMED · Customer Zero byte-identical. 🟠** Merged
  `feat/aj63-execution-authorization` → `main` FF (`53aa774`; ADR-0047 explicit-authorization, `RELAUNCH_TERMINAL`
  primitive, Shape-3 `capability_recovery.py`, Enable-automated-trading UX). Deployed backend (migrations
  `0008`+`0009`, additive) + frontend (`gitCommit=53aa774`, `NEXT_PUBLIC_*` DARK) + host `RELAUNCH_TERMINAL`
  bundle (ParseFile 12/12, `py_compile` 0, executor re-listening `:8790`). **HARD GATE (ADR-0047 live) PASS**:
  `AUTOARM_candidates=0`, nothing authorized/armed, reaching `EXECUTION_READY` cannot auto-arm.
  **Shape-3 certification on support@/acct 24 = FAIL**: armed `HOSTED_CAPABILITY_RECOVERY_ENABLED`; the edge
  fired (`rec_count=1`), `apply_autotrading_config` re-asserted `common.ini Enabled=1` ✓, but
  `Relaunch-GuvfxTerminal.ps1` launched `terminal64.exe /portable` into a **pending MetaTrader LiveUpdate** →
  the *updater* ran instead of the trading terminal, closing a healthy connected terminal and regressing
  acct 24 to `terminal_not_running`. Loop-safety held (freshness gate stopped further attempts; no runaway).
  **Disarmed** the flag (`beta.env` restored byte-identical to `beta.env.preAJ63.bak`; recovery DARK).
  **Safety architecture held**: `execution_authorized_at=NULL`, `execution_enabled=False`, ARMED=False, 0
  jobs/assignments/orders, `any_authorized=0`/`any_armed=0`; **CZ Golden byte-identical**
  `STRUCTURAL_SHA256=b57182b4bc0295350bda810705267be85a3df682d60097ddd818629ba5609e61` (AFTER==BEFORE), acct 18
  untouched. Rollback images `rollback-preAJ63` (backend `63ac3694`, frontend `51df4fd3`). **Enable automated
  trading NOT clicked; no customer authorization occurred.** Full evidence:
  `docs/operations/hosted-workspace/AJ63_SHAPE3_CERTIFICATION_RESULT.md`. **Fix required before re-arm:**
  LiveUpdate-safe relaunch (see KNOWN_ISSUES + result doc §7). Follow-up: support@ RemoteApp reconnect to
  restore acct 24's terminal.

- **2026-08-17 — FINAL BETA DEPLOYMENT + CLEAN ACCEPTANCE RESET: AJ#4/AJ#5/AJ#5.1 onboarding UX deployed to
  prod (frontend-only, DARK), support@ purged #5 (DB + host), Customer Zero byte-identical, platform pristine
  for Acceptance Journey #4. 🟢** Merged `feat/aj5-embedded-mt5-complete` → `main` **fast-forward-only** (no
  squash, no merge commit): `e903354 → e7b6800`, 3 commits (`b90f106` AJ#4-width/keyboard-polish + `e102ce3`
  AJ#5 embedded-MT5 framing/context-copy + `e7b6800` AJ#5.1 live wizard/timing/evidence), pushed, local==origin.
  Pre-merge gate: `make check` GREEN (backend 4080, vitest 202, 0 lint errors, prod build compiled); forbidden-
  content scan (localhost/preview/mock/debug/screenshots) clean. **Frontend-only deploy** (backend NOT rebuilt,
  no migration): staged tracked source via `git archive e7b6800 frontend` → `docker build` (image
  **`51df4fd3ab49`**, `GIT_COMMIT=e7b6800`; **the two `NEXT_PUBLIC_*` flag build-args omitted → flags stay
  false/DARK**) → `docker compose up -d --force-recreate --no-deps guvfx-frontend`. Live build-info
  `gitCommit=e7b6800`, flags both `false`; guvfx.com / /onboarding/hosted / api all `200`. Rollback anchor
  image `rollback-preFINALBETA-e903354` (= b1154651). **Golden STOP-check byte-identical ×3**
  (`STRUCTURAL_SHA256=9968715679037a7c…`): BEFORE == AFTER-deploy == POST-purge — CZ acct#1 identity + routing
  (asn7 wayond + asn8 ti_signals AUTO_SHADOW) + ExecutionControl levers + node topology unchanged; trades 523.
  **support@ purge #5** (resolved dynamically by email → User 26 / account 23 / workspace 10 / host id
  guvfx_u_23): DB **atomic self-verifying** transaction — deleted the PROTECT-ing `AccountProvisioning` first,
  then the User → 19 rows cascaded (TradingAccount, HostedMt5Workspace, WorkspaceTransition, 9
  ProvisioningStageTiming, UserSubscriptionState, UserOnboardingState, EmailVerificationToken, 2
  ComponentHealth); 7 `AuditEvent` **preserved** (user SET_NULL). Host: killed 13 guvfx_u_23 processes, logged
  off session 7, removed `GuvFX_HostedObserver_23` task + `guvfx_mt5_23` RemoteApp + local user + profile.
  **Verified:** support ABSENT (DB + host), no orphan workspace/provisioning/runtime/observer/session/process;
  users 5→4, accounts 3→2 (ids `[1, 18]`); Node 2 bridge `Running`, hosted executor `:8790` listening, shared
  observer `GuvFX_HostedObserver` Ready, beta slots `GuvFXBetaRuntime-1..4` Ready, `run_hosted_observations`
  cron active; `/register` → `200`. Pre-mutation backup `preFINALBETA-support-20260817T064447Z.sql.gz`
  (GZIP_OK). Preserved: CZ acct#1/`guvfx_u_1`, acct#18/`guvfx_u_18`, `guvfx_u_6` orphan (unchanged), Node 2 /
  `:8788` / `:8789` / `:8790`. **Platform pristine — next action = Nuno performs Acceptance Journey #4 from
  REGISTER.**

- **2026-08-16 — BETA EVE FINAL RECONCILIATION: AJ#4 onboarding-embed deployed, support@ purged (DB + host),
  Customer Zero byte-identical, platform pristine for a fresh acceptance run. 🟢** One controlled reconciliation
  before Nuno's fresh end-to-end acceptance journey. **Repo:** verified `feat/aj4-onboarding-embed` = the single
  approved commit **`8fb3a93`** (no later approved commits); `make check` GREEN on the exact tree (backend 4080,
  lint 0, build + ADR-0031 parity OK); FF-merged to `main` (`9540718 → 8fb3a93`) and pushed
  (`local == origin == 8fb3a93` = **code SHA**). Provenance scan clean (no `aj4preview`/preview route, no `* 2.*`,
  no mock/localhost/screenshot in FE source; `api.ts` → `https://api.guvfx.com`); one pre-existing unrelated
  tracked wart `backend/trading/views.py.bak` left in place (backend, not shipping in a frontend-only deploy).
  **Deploy (frontend-only, DARK):** rollback tag `guvfx-prod-guvfx-frontend:rollback-preAJ4-c5695de` (old img
  `4c186f48`); DB backup `backups/preAJ4-20260816.sql.gz` (7.3M, gzip-OK, sha256 `d2ee2962…`); `git archive
  8fb3a93 frontend` synced (tracked source only); `docker build` frontend **`b1154651`** (`GIT_COMMIT=8fb3a93`,
  `NEXT_PUBLIC_API_BASE_URL=https://api.guvfx.com`, capability flags UNSET = DARK); `compose up -d
  --force-recreate --no-deps guvfx-frontend`; **backend NOT recreated, no migration**. Verified build-info
  `gitCommit=8fb3a93`, flags `false/false`, routes 200 (`/`, `/register`, `/onboarding/hosted`,
  `/trading/terminal-access`, `/strategies/marketplace`, `/accounts`, `/build-info.json`); frontend restarts=0.
  **support@ purge #4** (resolved dynamically by email = User 25 / TradingAccount 22 [#1302587] / Workspace 9):
  transactional delete — AccountProvisioning#16 (PROTECT) first → account 22 cascade (135 rows: workspace 9 +
  2 transitions + 9 stage timings + 2 ComponentHealth + 120 health snapshots) → user 25 cascade (subscription +
  email token + onboarding state); RecoveryAttempt(38) + AuditEvent(8) SET_NULL/anonymised (immutable audit
  retained). Post: support user/account/workspace = 0, accounts 1 + 18 present. **Host purge:** surgical removal
  of `guvfx_u_22` — stopped/removed task `GuvFX_HostedObserver_22`, terminated `terminal64.exe pid=7492`
  (guvfx_u_22 only), logged off session 6, removed RemoteApp `guvfx_mt5_22`, runtime `C:\GuvFX\accounts\22`,
  LocalUser and profile. **Zombie scan:** 19/20/21 already clean; one orphan profile `C:\Users\guvfx_u_6`
  (no LocalUser/dir/RemoteApp/task/session; unknown provenance, NOT a documented support@ residual) **left +
  flagged** — do not delete unrelated artefacts. **CZ byte-identical:** `STRUCTURAL_SHA256 163e5075…`
  BEFORE == AFTER (trades 523). Host preserved: `guvfx_u_1` (CZ, terminal64 7812), `guvfx_u_18` (11768), beta
  runtimes 1–4 + `GuvFXBetaAgent`, shared `GuvFX_HostedObserver`, Node 2 bridge + watchdog Running,
  :8788/:8789/:8790 listening. **Platform READY** for a fresh REGISTER-first acceptance journey (Nuno owns the
  next action; support@ NOT recreated, no onboarding started).

- **2026-08-16 — AJ#3 POST-LOGIN PRODUCT CORRECTION: onboarding decoupled from EXECUTION_READY,
  deployed to prod, support@ unblocked, Customer Zero byte-identical, execution gate unchanged. 🟢**
  Product principle enacted — *customer onboarding ≠ execution readiness*. The onboarding read model
  (`hosted_workspace/onboarding_read_model.py`) wrongly required canonical **EXECUTION_READY** before
  declaring **WORKSPACE_READY**; because `EXECUTION_READY` depends on host-observed `trade_allowed`
  (the terminal's AutoTrading state, which the backend cannot write), a CONNECTED + account-matched +
  confirmed customer sat on an **indefinite "Finishing up"** (`PHASE_ACCOUNT_BOUND`) spinner — the AJ#3
  acceptance blocker. Fix (**read-model only**, no state-machine / arming / order-gate change): onboarding
  now completes at the operational workspace (CONNECTED + matched + confirmed → `WORKSPACE_READY`,
  next=`assign_strategy`); `PHASE_ACCOUNT_BOUND` retired; `strategy_eligible` realigned to
  `phase == WORKSPACE_READY`. **Dependency-verified safe:** `eligibility.py` already separates the tiers
  (ASSIGNMENT-ELIGIBLE < ARMED < ORDER-AUTHORISED); `auto_arm_runner` + the ARMED tier read canonical
  `EXECUTION_READY` **directly**, never the onboarding phase. Committed **`a69a832`** (FF to `main`,
  pushed, `local == origin/main`). Deployed via proven pipeline: rollback tag
  `guvfx-prod-guvfx-backend:rollback-preAJ3decouple` (image `61faf20f`); scp 2 files (host==local SHA256);
  `docker build` backend `63ac3694`; `compose up -d --force-recreate --no-deps guvfx-backend`; **no
  migration**; frontend untouched (existing FE already renders `WORKSPACE_READY`). **Live prod proof —
  support@ (acct 22 / ws 9):** projection `ACCOUNT_BOUND → WORKSPACE_READY`, next `wait → assign_strategy`,
  `strategy_eligible false → true`, while `canonical_state` stays **CONNECTED** (NOT EXECUTION_READY) and
  `eligibility_state=ASSIGNMENT_ELIGIBLE`, `is_ARMED=false`, `execution_enabled=false` — **execution still
  refuses to trade** (behaviour unchanged). **CZ byte-identical**: `STRUCTURAL_SHA256 163e5075…`
  BEFORE==AFTER, trades 523. `make check` green (4080 tests). support@ **NOT purged** (out of packet scope).
  Follow-ups (designed, not yet built): embed HostedMt5RemoteApp inside `/onboarding/hosted` (Defect 1,
  Class-A feasible) + keep the confirm gate but surface it inline in onboarding (Defect 3).

- **2026-08-16 — ACCEPTANCE JOURNEY #3 PREP: merged + deployed the AJ#3 waiting experience, purged support@
  again, Customer Zero byte-identical, platform clean & ready. 🟢** Merged `feat/aj3-waiting-experience` into
  `main` (fast-forward, no squash) → **`c5695de`** and pushed (`local main == origin/main`). Deployed DARK via
  the proven pipeline: rollback tags `rollback-preAJ3-20260816T150403Z`; DB backup
  `backups/preAJ3-20260816T150403Z.sql.gz`; rsync source; `docker build` backend `61faf20f` + frontend
  `4c186f48` (`GIT_COMMIT=c5695de`, `NEXT_PUBLIC_*` UNSET = DARK); `compose up -d --force-recreate` backend +
  frontend; **no migration**. Post-deploy green: backend CSRF 200; frontend build-info `gitCommit=c5695de`
  (flags false); `identity_declared` live in `onboarding_read_model`; `HOSTED_DELIVERY_LIFECYCLE_ENABLED=True`;
  scheduler + delivery + observer runners healthy. **support@ purge #3** (transactional, guardrailed): deleted
  User 24 + TradingAccount 21 (+ `AccountProvisioning` 15 [PROTECT], `HostedMt5Workspace` 8 + 7 stage timings,
  2 `ComponentHealth`, billing/onboarding state); `RecoveryAttempt`(33)/`AuditEvent`(7) SET_NULL (immutable
  audit retained). Host: removed LocalUser `guvfx_u_21`, RemoteApp `guvfx_mt5_21`, tombstoned
  `C:\GuvFX\accounts\21`; also cleared a prior-cycle **zombie** (`guvfx_u_19` disconnected session + orphaned
  profile). **CZ byte-identical**: `STRUCTURAL_SHA256 5a9de34e…` BEFORE==AFTER, trades 523, workspace
  WAITING_FOR_LOGIN/AUTHORIZED. Preserved: account 18, Node 2 (bridge task Running, `:8789`), beta slots 1–4,
  shared `GuvFX_HostedObserver`, CZ + account-18 MT5 sessions. Platform ready: support@ absent (accounts
  `[1,18]`), `/register` 200, `CLOSED_BETA_OPEN_ACCESS_ENABLED=1`, scheduler `candidates=0`. **STOP — AJ#3 to be
  driven by Nuno from REGISTER via the public journey.**

- **2026-08-16 — PRE-AJ3 PLATFORM RECONCILIATION (host residual cleanup + git/prod parity certification). 🟢
  All gates green; ready for Acceptance Journey #3.** Repository parity: the Claude UI `+840/-20` was the two
  BB#1 commits (`59f2840` impl + `a5e0157` docs) present on local `main` but not yet on `origin/main` — NOT an
  uncommitted working-tree diff; pushed `afa4067..a5e0157`, so **local main == origin/main == `a5e0157`** (clean
  tree, no untracked source/config). Production parity: frontend `gitCommit=59f2840` (public flags DARK); the 10
  BB#1 load-bearing backend files in the running container are **sha256 byte-identical** to `a5e0157` (10/10);
  `HOSTED_DELIVERY_LIFECYCLE_ENABLED=True` verified inside the every-minute `run_hosted_observations` cron
  execution context. Host residual cleanup (surgical, account-20 ONLY): terminated `guvfx_u_20` terminal64
  (pid 12528) + logged off its session, removed RemoteApp `guvfx_mt5_20`, tombstoned `C:\GuvFX\accounts\20` →
  `C:\GuvFX\_rollback\reset-acct20-20260816T094049Z`, removed the profile + LocalUser `guvfx_u_20`. **Verified
  ABSENT** (user/runtime/profile/RemoteApp/session/terminal64); **preserved**: account 18 (user+runtime+RemoteApp
  `guvfx_mt5_18`), CZ (`guvfx_u_1`, `terminal64`, `accounts\1`), `guvfx_b_slot1..4` + `guvfx_validation`,
  `GuvFX_Node2Bridge` (Running) + watchdog + shared `GuvFX_HostedObserver` (Ready). CZ Golden BEFORE==AFTER
  byte-identical (`STRUCTURAL_SHA256=1b86b8eb…`, trades 523→523); Node 1 `:8788` / Node 2 `:8789` preserved.
  There was NO `GuvFX_HostedObserver_20` (confirms the observer was never prepped for acct 20 — the fixed bug).
  Out-of-scope residual noted, untouched: a zombie `guvfx_u_19` disconnected session from the 2026-08-15 reset
  (its LocalUser already gone). No CZ-host reboot.

- **2026-08-16 — BETA BLOCKER #1: Hosted delivery LIFECYCLE completed behind a new DARK flag
  `HOSTED_DELIVERY_LIFECYCLE_ENABLED` (default OFF). 🟢 make check green; hosted_workspace 824/824; adversarial
  review 0 HIGH / 0 MEDIUM (re-verified CLOSED); Customer Zero + flag-OFF byte-identical (re-affirmed).**
  Root cause of the "Preparing your terminal…" stall (Acceptance Journey #2): `delivery_state` never reached
  `CONNECTED` because (a) `record_remoteapp_connected` had **no production caller**, (b) the frontend launch
  button waited on `CONNECTED` while `CONNECTED` waited on the customer's click (button⇄CONNECTED deadlock), and
  (c) the session-bound observer was never prepared (`no_observer_task` — slot-prep Stage 10 was best-effort
  deferred). Four flag-gated, fail-closed edges close it: **(1)** slot-prep Stage 10 makes `PREPARE_OBSERVER` a
  REQUIRED, idempotent, stage-timed host step for every eligible non-CZ slot (fail-closed: holds at PROVISIONING
  if the observer can't be prepared); **(2)** a new `DELIVERY_DELIVERABLE` read-model state + `workspace_delivery_ready`
  predicate surface "Open MetaTrader" once the workspace is authoritatively openable — BEFORE `CONNECTED` — so the
  customer's own click creates the session (breaks the deadlock; availability kept DISTINCT from connection);
  **(3)** a `delivery_observe_runner` in the scheduler drives the single delivery-state writer
  (`record_remoteapp_connected`/`_disconnected`) from the TRUSTED, tenant-unforgeable LocalSystem session signal
  (`observe_remoteapp_session`) — transition-only, monotonic-seq, CZ-excluded; **(4)** the frontend shows a live
  "Open MetaTrader" on DELIVERABLE, a "Trading account saved ✓" ack, and never an indefinite spinner when
  openable. **Six adversarial-review findings remediated (0 HIGH/0 MEDIUM bar):** HIGH — DELIVERABLE now gated on
  `canonical_state` past PROVISIONING (prep actually finished: Stage 8 RemoteApp verify + Stage 10 observer), so
  "Open MetaTrader" never points at an unpublished/unobservable slot; MED — 60s freshness/anti-replay window on the
  delivery corroboration (`observe_remoteapp_session`); MED — `record_delivery_attempt` never regresses a live
  CONNECTED session (no duplicate `REMOTEAPP_CONNECTED`); MED — distinct `slot_prep_failed`/`observer_prep_failed`
  provisioning counters (bad-rollout visibility); LOW — explicit CZ-refused guard on the DELIVERABLE projection.
  +7 regression tests incl. RULE-11 freshness positive+negative control and "PROVISIONING never deliverable".
  **NEVER redefines CONNECTED, never touches Customer Zero, never arms execution.** Committed `59f2840`
  (`feat/bb1-delivery-lifecycle` → fast-forward-merged to `main`).
  **DEPLOYED + ARMED to prod (2026-08-16).** Staged, per Sponsor decision: (1) DARK deploy of backend
  (image `guvfx-prod-guvfx-backend`, rollback tag `rollback-preBB1`; no migration) + frontend
  (`guvfx-prod-guvfx-frontend`, `gitCommit=59f2840`, public flags DARK, rollback `rollback-b4f2683`); (2) **CZ Golden
  BEFORE == AFTER byte-identical** across the DARK deploy (`STRUCTURAL_SHA256=4a5ac22c…`); (3) **support@ reset
  completely** (Sponsor decision "Reset support@, then fresh REGISTER"): transactional delete of `User(23)` +
  `TradingAccount(20)` + `HostedMt5Workspace` + 8 stage-timings + transition + `AccountProvisioning`(guvfx_u_20) +
  onboarding/billing state (AuditEvent/RecoveryAttempt de-linked via SET_NULL; verified DB backup
  `preBB1reset-support-20260816T090619Z.sql.gz` taken first); (4) armed `HOSTED_DELIVERY_LIFECYCLE_ENABLED=1` in
  `beta.env` (backup `beta.env.bak.preDeliveryLifecycle-20260816T090845Z`) + recreated backend. **Verified:** the
  every-minute host cron `run_hosted_observations` now runs the full lifecycle (prov incl. `slot_prep_failed`/
  `observer_prep_failed` counters + `deliv: enabled=True cz_skipped=1 held=1 errors=0`); Customer-Zero invariant
  fields BYTE-IDENTICAL (CZ trades 523→523); support@ ABSENT (users 5→4, accounts 3→2); one preserved other user
  (acct 18); Node 2 / observer + bridge automation / flags / CZ preserved. **Platform READY FOR ACCEPTANCE JOURNEY
  #3** — a fresh REGISTER now flows provisioning → autonomous Stage-10 observer → DELIVERABLE → customer opens MT5 →
  observation drives CONNECTED, with No SSH / No PowerShell / No operator PREPARE_OBSERVER / No manually written
  CONNECTED. NOTE (out of scope, flagged to Sponsor): prod `docker-compose.yml` carries two backend secrets inline
  (redacted) — recommend moving to an env_file + rotation.

- **2026-08-16 — CLOSED-BETA UX POLISH deployed to prod (FRONTEND-ONLY, DARK). 🟢 make check green; Customer
  Zero byte-identical (Golden BEFORE == AFTER).** Sponsor-approved Packets 4–7 UX bundle — hosted-consistent
  journey copy ("Open MetaTrader" / "Log in to your account"), marketplace always presents one next action,
  context-aware `/accounts` (read-only Hosted Workspace status vs traditional broker form; never mixed),
  actionable Contact-support (mailto), Wayond "When enabled…" wording — committed `b4f2683` and
  fast-forward-merged to `main` over `90f5451`. Deployed via the proven pipeline, **frontend container only**:
  rsync `frontend/` → `docker build -t guvfx-prod-guvfx-frontend ./frontend` (DARK: `GIT_COMMIT=b4f2683`, and
  **no** `NEXT_PUBLIC_BROKER_CONNECTIVITY_ENABLED` / `NEXT_PUBLIC_OPERATIONS_ENABLED`) →
  `docker compose up -d --force-recreate guvfx-frontend`. Rollback image
  `guvfx-prod-guvfx-frontend:rollback-0dc5e8b` retained. **Verified:** `/build-info.json` gitCommit `b4f2683`,
  both public flags `false` (DARK preserved, identical to prior prod `0dc5e8b`); all key routes 200 (internal
  :3000 + Traefik TLS); zero console/frontend-log errors; live login renders. **Golden STOP-check
  byte-identical** (`STRUCTURAL_SHA256=1b86b8eb…c2ae4`; CZ acct#1 trades 523→523; asn#7 wayond / asn#8
  ti_signals both `AUTO_SHADOW`/`LIVE` on acct 1; ExecutionControl kill=false/`DEMO`/auto=true; hosted_ws
  `NOT_PROVISIONED`; ej 36083 SUCCESS / 848 FAILED, 0 open). No backend / provisioning / execution / hosted-
  executor / feature-flag / scheduler change; `support@guvfx.com` absent; `total_users=4`,
  `total_trading_accounts=2` unchanged (no customer state created). **STOP** — next phase: Nuno's Acceptance
  Journey #2 from REGISTER (Beta Operations Director mode).

- **2026-08-14 — ADR-0046 PRODUCTION-PREMISE CORRECTION (Customer Zero is Provider-B). 🟢 focused 21 green.**
  The first DARK deploy of the order-transport seam (`3073642`) was **rolled back** (prod restored
  byte-identical: CZ trades 523, column dropped, migration `[X]0029`, git `2543530`; **zero CZ impact** —
  trades never moved, CZ's ExecutionJob path is dormant, CZ's live trading runs via the separate wayond
  listener). Root cause: the seam's premise "Customer Zero is legacy/non-hosted → global" is **FALSE in
  prod** — CZ (acct 1) is a **Provider-B** hosted workspace on node 1 with `HOSTED_PERSISTENT_MT5_ENABLED=1`,
  so the resolver classified CZ's own orders as hosted → node 1 had a blank `order_bridge_base_url` →
  fail-closed. Sponsor-approved corrective (Option A): the code is correct; the fix is **operational + test/
  doc** — set node 1's `order_bridge_base_url` to the **existing `:8788` CZ bridge** (metadata alignment; no
  new route, no port change, no global pin flip) so CZ resolves to `:8788` byte-identical, while each beta
  node carries its own pinned bridge. Added `ProductionPremiseProviderBRoutingTests` (CZ-as-Provider-B is now
  the PRIMARY safety proof) + reframed the Provider-A/legacy fixtures + corrected ADR-0046. Re-deploy uses a
  **staged sequence**: migrate schema (old code running) → populate node 1 endpoint BEFORE code cutover →
  pre-cutover assertions → recreate → Golden AFTER; rollback covers BOTH image AND node-1 metadata.

- **2026-08-14 — PER-NODE ORDER-TRANSPORT seam (ADR-0046) — Closed-Beta co-residency blocker fixed. 🟢 DARK,
  focused + execution/hosted_workspace regression (1713) green, NOT committed.** The ADR-0044 host
  co-residency amendment isolated identity/runtime/ACL/RemoteApp but not the **order transport**: the worker
  POSTs every order to ONE global bridge (`AGENT_ORDER_BASE`), so `MT5_REQUIRE_IDENTITY_PIN=1` (mandatory for
  a hosted beta) on Customer Zero's shared `:8788` would fail-close CZ's un-pinned legacy orders. Sponsor
  approved **Option A** (an authorised exception to the freeze for this blocker only). The smallest generic
  seam: new additive `TerminalNode.order_bridge_base_url` (migration `0030`) + `execution.order_transport`
  resolver + worker wiring so **order destination follows the job's authoritative node** — a hosted
  (Provider-B) order routes to its node's OWN pin-enforcing bridge and **fails closed** if the node has no
  endpoint (never CZ's global bridge); a legacy / Provider-A / Customer-Zero job keeps the global bridge,
  **byte-identical**. Keyed on the canonical hosted classifier (`is_hosted_workspace_account`), never on node
  binding (CZ's jobs are node-bound too). DARK: while `HOSTED_PERSISTENT_MT5_ENABLED` is off,
  `resolve_order_base` short-circuits to the global bridge with no extra query. Identity pin still forwarded
  on all four dispatch sites; transport selection only picks a URL. Tests: `execution/tests_order_transport.py`
  (10-point bar + field roundtrip + 2 AST wiring guards). No hard-coded beta ids/emails; generic for every
  future beta node. Full `make check` + adversarial review in progress.

- **2026-08-14 — FIRST SUPERVISED BETA USER autonomous journey — repository Beta Blockers fixed. 🟢 DARK,
  make check green (3969 backend), NOT committed.** Sponsor made the FIRST supervised beta user (not Customer
  Zero — CZ is now protected production/regression reference only) the acceptance subject; milestone = a
  brand-new beta user completes the hosted Provider-B journey with NO engineer intervention. A four-trace
  investigation of the fresh-user journey (register→onboard→allocate→observe→confirm→auto-arm→readiness→arm→
  signal→demo order→dashboard) found the front/middle autonomous in code and surfaced **four repository Beta
  Blockers**, all fixed (additive, DARK/flag-OFF, Customer-Zero-excluded, no Provider-A change, architecture
  unchanged):
  1. **Missing scheduler artefact** — `run_hosted_observations` (allocate node + advance observation state
     machine + auto-arm) had no deployable cron, so a self-requested workspace sat at `PROVISIONING` forever.
     Added `deploy/hosted-observation-scheduler/` (crontab + idempotent installer + README), mirroring
     `monitor-scheduler`; DARK (command self-gates on `HOSTED_OBSERVATION_SCHEDULER_ENABLED`).
  2. **Per-user arm allowlist** (ADR-0045) — an admitted beta user was blocked at "Enable Trading" by a
     second, redundant per-user `INTERNAL_PILOT_ARM_APPROVED_EMAILS` gate. `strategies.views._arm_cohort_approved`
     now grants to an admitted ACTIVE `BetaTester` who is NOT Customer Zero when `BETA_ADMISSION_ARM_ENABLED`
     (new, default OFF) is on — additive, byte-identical when off, CZ excluded by the canonical
     `customer_zero_account_ids`. **Amber decision — ships DARK, awaits Sponsor ratification before enable.**
  3. **No end-to-end autonomous-journey proof** — added `hosted_workspace/tests_beta_journey_e2e.py`: one
     ordered test driving the REAL production function at every stage (EXECUTION_READY reached via the real
     `ingest_observation` state machine, real `evaluate_readiness`, real arm API, real signal→PLACE_ORDER→
     `order_send`), faking only the host/broker boundary.
  4. **Identity pin dropped at the dispatch transport** (highest-value find) — the backend injects the
     Provider-B per-job pin (`expected_login`/`expected_server`) onto every hosted ExecutionJob
     (`execution.hosted_pin`), but `mt5_trade_ingest_worker` stripped it building the `/mt5/order` body, so a
     hosted PLACE/MODIFY/CLOSE fails CLOSED with `identity_pin_required` under `MT5_REQUIRE_IDENTITY_PIN=1`
     (mandatory on a hosted bridge) — the first beta trade (and every breakeven/close) would silently fail.
     Added `apply_identity_pin` helper + wired it into PLACE_ORDER/PLACE_TEST_ORDER/MODIFY_POSITION/CLOSE_TRADE
     dispatch; no-op for legacy jobs. Tests: `execution/tests_worker_identity_pin.py` (helper + AST wiring
     guard that fails if a call site is removed). **Repo fix; deploying it re-stages that worker on the node.**
  Adversarial review (5-lens workflow, each finding refuted) → **0 HIGH / 1 MEDIUM** (e2e/unit tests guarded
  the pin HELPER but not the dispatcher WIRING) — fixed with the AST wiring guard + corrected the overclaiming
  comment. `make check` green (3969 backend + frontend lint + build). **Every stage of the fresh-user journey
  advances by real code with zero engineer intervention. Remaining to a LIVE first-beta run = Infrastructure
  (a separate disposable non-CZ host + its ACTIVE TerminalNode, the on-host observation/executor daemon, the
  hosted RemoteApp publish) + Operational (flip the DARK flags incl. `BETA_ADMISSION_ARM_ENABLED` after
  ratification; install the two crons; AUTO_DEMO) + Manual/Nuno (the demo broker login + confirm). NO repo
  blockers remain.** Not committed/deployed; no prod mutation.

- **2026-08-14 — PROD PARITY DEPLOY of `main` (5b99d07). 🟢 DEPLOYED, DARK, verified.** Sponsor-authorised
  full-parity deploy (repository parity, NOT activation). Prod was at `06f3aa2` (#351); this brought #352–#361
  (10 PRs: 9E/10B/10D/10E/co-residency/single-Wayond/isolation-hardening/supervised-beta), all DARK. Executed
  the proven pipeline: verified `pg_dump` (`backups/pre-ssb-deploy-20260814T150459Z.sql.gz`, 7.5 MB — first real
  backup since 2026-02-19) + rollback image tags `rollback-preSSB-20260814T150459Z` (backend/frontend/listener)
  + Golden STOP-check BEFORE → rsync (no-delete, `backend/.env` preserved) → build 3 images (backend + frontend
  DARK + listener FROM the trading image = identical revision) → MIGRATE-FIRST (only `hosted_workspace.0006`,
  additive nullable) → recreate backend/trade-ingest/shadow/frontend (compose) + swap listener (isolated
  `docker run`, both env-files) → Golden STOP-check AFTER. **AFTER == BEFORE byte-identical:** asn#7 wayond /
  asn#8 ti_signals AUTO_SHADOW active, ExecutionControl DEMO/auto-on/kill-off, CZ acct#1 trades 523→523 (0 new),
  jobs 36083/848 unchanged, 1 CZ node. Backend+listener+frontend all report `5b99d07`; frontend flags False;
  `SUPERVISED_SINGLE_TENANT_BETA_ENABLED` + hosted exec/onboarding OFF; 9 containers healthy, 0 unhealthy.
  Rollback = re-run the three `rollback-preSSB` image tags. **STOPPED per Sponsor — no arming, no flag flips.**

- **2026-08-14 — SUPERVISED_SINGLE_TENANT_BETA + autonomous hosted arming (ADR-0044). 🟢 DARK, MERGED main
  5b99d07 (#361), DEPLOYED (parity deploy above).** (was: branch `feat/supervised-single-tenant-beta`). Sponsor-authorised interim posture so the FIRST end-to-end beta
  journey can reach EXECUTION_READY **without** the full `REMOTEAPP_ISOLATION_CERTIFIED` behavioural cert —
  bounded and fail-closed, emitting **no** cert marker. New `hosted_workspace/supervised_beta.py`
  (`supervised_single_tenant_beta_active` — opens ONLY for a single non-CZ **demo** tenant alone on a dedicated
  ACTIVE non-CZ node, single-tenancy checked at the **physical host / rdp_host** level) + flag
  `SUPERVISED_SINGLE_TENANT_BETA_ENABLED` (default OFF). Composed as an **OR** with the cert at the
  `live_observe` trust anchor AND at the Provider-B readiness/`_arm_preconditions` order gate
  (`RW_SUPERVISED_BOUNDARY`), so a second tenant fails execution closed immediately. **Autonomous arming**
  (Decision 2): `confirm_broker_account` activates the intent account (`is_active`); new `auto_arm_runner`
  (wired into the `run_hosted_observations` cron cycle) arms `execution_enabled` via the certified
  precondition-checked path — removing the per-user operator CLI; durable `auto_arm_suppressed` (mig 0006) so a
  disarm is never silently reverted. **E1**: `_account_execution_ready` + the arm credentials gate + readiness
  panel are Provider-B aware (Provider A byte-unchanged). Three genuine beta-blocking defects fixed (legacy-only
  arm readiness; no autonomous arm; intent account never activated). 6-lens adversarial review → 0 HIGH / 4
  MEDIUM, all fixed + re-tested. Tests: `tests_supervised_beta` + `tests_auto_arm` + `strategies/tests_hosted_arm`.
  `make check` green. **Activation is a Sponsor/operational action** (flip `SUPERVISED_SINGLE_TENANT_BETA_ENABLED`
  + hosted execution/observation flags on a provisioned non-CZ beta node); this does NOT replace the full cert,
  which is still required before a 2nd tenant / co-residency with CZ / public launch (ADR-0044).

- **2026-08-14 — WAYOND BETA ENABLEMENT — multi-user path repo-complete + hardened. 🟢 DARK, merged main.**
  Beta Product Enablement (Sponsor). Root cause "hosted not taking Wayond trades" = 2026-08-10 `AUTO_SHADOW`
  quiesce (0 orders) + hosted plane has no order-send transport (host-cert-gated); AutoTrading/golden not the
  cause. **#358 `6b597d9`** single customer-facing Wayond strategy on `ti_signals` (functional superset of
  legacy `wayond`; legacy-feed card retired; no execution migration). **#359 `63211be`** multi-user tenant
  isolation hardening (ADR-0020 amendment): Phase-2 adversarial verification → 6 cross-tenant findings (2 HIGH +
  4 MED) all fixed + adversarially re-reviewed (CLOSED): fan-out configured-source never falls to unbound
  catch-all; fan-out implies terminal-node enforcement (promotion + manual OPEN_TRADE); WIN-card resolution
  account-scoped. All DARK (`MULTI_ACCOUNT_ROUTING_ENABLED` OFF); single-tenant byte-unchanged. Rollback/disable
  + independent per-tenant suspension covered by existing tests. Deferred (infra/design): node-aware ingest;
  per-user WIN delivery. Gates to arm = host cert + separate beta host + arming flags (Sponsor/infra).

- **2026-08-14 — Host-level CO-RESIDENCY GUARD (ADR-0043 Addendum B). 🟢 DARK, branch `feat/hosted-wx-isolation`.**
  Sponsor-authorised fail-closed allocation guard: a **non-Customer-Zero** hosted workspace can never be bound to
  a `TerminalNode` serving Customer Zero. New `hosted_workspace/tenant_isolation.py`
  (`forbidden_execution_node_ids` = CZ-account-bound nodes ∪ `HOSTED_BETA_FORBIDDEN_RDP_HOSTS`;
  `assert_allocation_allowed` raising `CrossTenantCoResidencyError`) + flag `HOSTED_TENANT_NODE_ISOLATION_ENABLED`
  (**default OFF → zero behaviour change**). Enforced at the execution-node single writer
  `assign_workspace_execution_node` (covers the allocator **and** the `provision_hosted_execution` command);
  allocator also skips forbidden nodes with distinct reason `ALLOC_CZ_NODE_FORBIDDEN`. Closes the co-residency
  default (old allocator picked lowest-id ACTIVE node = CZ node 1 first). Tests
  `hosted_workspace/tests_tenant_isolation.py` (12). Complements — does NOT replace — `REMOTEAPP_ISOLATION_CERTIFIED`.
  Separate beta-pool host = Sponsor/infra action (see `BETA_READINESS_CHECKLIST.md` §1a).

- **2026-08-12 — STREAM 9E — Live Hosted Workspace observation bridge + ADR-0041 trust model. 🟢 DARK, branch `feat/hosted-live-observation-bridge`, not merged/deployed.**
  Built the live host observation bridge (backend → signed `OBSERVE_WORKSPACE` → per-account session-bound
  observer → certified producer/manager/single-writer) that closes `WAITING_FOR_LOGIN → WORKSPACE_READY`. Two
  adversarial reviews established a hard boundary: the observer runs AS the tenant (only context that reaches the
  session-bound MT5 IPC), so login/IPC/`trade_allowed` are tenant-attested and forgeable **iff the tenant can
  execute code in-session**; LocalSystem corroborates the OBJECTIVE facts (process/owner/session/runtime + a live
  external connection) but physically **cannot** corroborate MT5 IPC state. **ADR-0041 (Sponsor-accepted)**
  therefore defines observation as a **bounded workspace-readiness signal trusted ONLY after RemoteApp isolation
  is behaviourally certified**, NOT an execution-authority signal (execution's order-time runtime-identity
  validation is independent). Enforced in code by the trust anchor flag `HOSTED_REMOTEAPP_ISOLATION_CERTIFIED`
  (default OFF, NO-FAKE-READY): `live_observe_fn` fail-closes (no observation, no advancement) unless it holds;
  `resolve_observe_fn` requires BOTH the anchor and `HOSTED_MT5_OBSERVATION_ENABLED`. Dependency
  `REMOTEAPP_ISOLATION_CERTIFIED → HOSTED_OBSERVATION → WORKSPACE_READY → AUTONOMOUS_ONBOARDING`. Also: LocalSystem
  corroboration + tenant/LocalSystem agreement (a `terminal_connected` claim needs a live public endpoint — the
  public/private classification runs in the tested backend, the PS primitive only enumerates); freshness anchored
  on the LocalSystem `collected_at` vs the trusted clock; `OBSERVE_WORKSPACE` 120s client timeout; self-contained
  `observer_attach.py` (parity-locked, decoupled from the legacy bridge; fixes the dead-on-arrival staging).
  `make check` green; hosted_workspace suite green; execution DARK; Customer Zero untouched.
  **Remaining gate:** arming observation for the live cert requires `REMOTEAPP_ISOLATION_CERTIFIED` — the
  behavioural RemoteApp/AppLocker escape-attempt certification on the host (Sponsor/host-gated).

- **2026-08-11 — Beta Readiness Stream 7C — Hosted signed-executor DAEMON built (the runnable host end). 🟢 DARK, not deployed.**
  Stream 7B's live-host cert was BLOCKED because the runnable host end of the Stream 5 signed transport had never
  been built (nothing served `/hosted/provision`; no real `run_primitive`; no nonce store / envelope-open /
  installer). This stream builds it as a complete, reviewable repository deliverable under
  `deploy/hosted-executor/` (Django-free bundle mirroring the proven beta agent): `daemon.py` (listener + drain +
  crash→restart), `daemon_config.py` (RULE-3 own-keyring fail-closed + bind pin + forbidden ports),
  `nonce_store.py` (durable single-use SQLite), `primitive_runner.py` (primitive→reviewed-`.ps1` allow-list,
  ParseFile gate, fixed-argv subprocess, password→stdin, AppLocker `username→-HostedUser`, `-AccountId`/`-Mode`
  injection), `envelope_open.py` (host private-key open, AAD byte-identical to the seal side), vendored
  drift-guarded envelope crypto, WinSW Dark/Supervised configs + `install_service.ps1` (hash-pin, `sc config
  obj=` identity, ParseFile-gate, rollback). `host_protocol`/`host_agent_dispatch` stay the single source of
  truth in `backend/hosted_workspace/`; the installer stages them; 72 daemon tests run under `make check`.
  Execution DARK (`HOSTED_HOST_EXECUTOR_ENABLED` unset), Customer Zero untouched, no host mutation. ADR-0039 +
  `docs/operations/hosted-workspace/HOSTED_EXECUTOR_DEPLOY_RUNBOOK.md`. Deploy + disposable-host cert = a
  separate Sponsor-gated packet. Residuals stated: `VERIFY_SLOT` unimplemented (not on the prepare path); client
  30s read-timeout vs a long `MATERIALISE_RUNTIME` needs poll-not-repost before the live cert.

- **2026-08-09 — ADR-0035 Operational Readiness — unified read-only health/preflight/rollback/evidence (additive). 🟢**
  A **purely read-only** operational layer in `core/` that aggregates the existing per-subsystem health
  sources (broker health WP3, operational events WP5, agent monitor, execution readiness, hosted-workspace
  read models, reliability ComponentHealth) into ONE operator view — **no new model, no migration, no write
  path, no host contact, nothing armed**. **`core/operational_health.py`**: 7-state vocabulary
  (HEALTHY/DEGRADED/MAINTENANCE/OFFLINE/MISCONFIGURED/BLOCKED/AWAITING_SPONSOR) with the load-bearing **no
  fake READY** rule — dark-by-design→AWAITING_SPONSOR, enabled-but-unobserved→DEGRADED(observed=false), a
  raising probe fails OPEN to DEGRADED, overall rolls up the worst fault. **`core/preflight.py`**: the
  authoritative read-only Hosted Workspace pre-flight (db/cache/active-node capacity/node-binding
  integrity/delivery config/flags) that **fails closed** and is honest — host cert always BLOCKED, verdict
  `BLOCKED_ON_SPONSOR` while dark. **`core/rollback_planner.py`**: flag-disable rollback PLAN that executes
  nothing. **`core/operational_evidence.py`**: schema-conformant evidence manifest (status PARTIAL while the
  host gate is the only blocker). 4 always-available read-only commands (`operational_health`,
  `hosted_workspace_preflight`, `rollback_plan`, `collect_operational_evidence`) + a staff-only DARK API
  `GET /api/operational-readiness/` (404 unless `OPERATIONAL_READINESS_API_ENABLED`). Docs: ADR-0035 +
  `docs/operations/operational-readiness/` (README, production-readiness-checklist.json, disaster-recovery,
  rollback-runbook). 27 focused tests green. Order authority stays the live bridge gate; nothing here
  enables/arms/deploys.

- **2026-08-09 — ADR-0034 Onboarding — integrated onto merged Workspace Delivery + owner-FK REMOVED (DARK). NOT deployed/armed. 🟢**
  Workspace Delivery **PR #316 merged** to `main` (exact-head CI green after a real crash-telemetry ordering
  fix in `deploy/beta-agent/agent.py` — `_note_crash` now claims→records→publishes so the `_crashed` flag is
  never observable before its telemetry is written; integrity `manifest.json` regenerated). Onboarding **#318
  rebased onto the merged main** and reconciled: (1) **`delivery_readiness` now reads the real
  `HostedMt5Workspace.delivery_state`** — `CONNECTED`→READY, `AUTHORIZED`/`DISCONNECTED`→PREPARING, OFF→
  NOT_AVAILABLE, flagged-but-undelivered→EXTERNAL_GATE (RDS host gate); delivery is read-model only and never
  authorises an order. (2) **Node allocation assigns BOTH authorities** on the customer's single host —
  `execution_node` (order routing) AND `workspace_node` (RemoteApp delivery, via the delivery writer) — two
  explicit facts, never crossed. (3) **`owner` FK REMOVED** (simplification review §18): ownership is the
  single immutable fact `trading_account.user`; entitlement, request-idempotency, the confirm owner-check,
  and both staff projections now resolve ownership through the account — one source of truth, no bulk-update
  path that could bypass the old coupling guard, consistent with the delivery authority. Migration `0006`
  (owner) deleted; `makemigrations --check hosted_workspace` clean (graph `0001–0005`). Password-free product
  invariant preserved (no password field/param/body anywhere). `hosted_workspace` **325 tests green**;
  `execution`+`billing` **963 green**; 10-lens adversarial review at the integrated head. Both flags default
  OFF; no order; no host action. Markers: `WORKSPACE_DELIVERY_REPOSITORY_ACCEPTED`,
  `ONBOARDING_REPOSITORY_ACCEPTED`.

- **2026-08-09 — ADR-0034 Workspace Delivery / RemoteApp — integrated onto capstone main (DARK). NOT deployed/armed. 🟢**
  PR #316 rebased onto current `main` (after Execution Engine capstone #315/#317). **Migration reconciliation:**
  #316's `hosted_workspace 0003/0004` (delivery) collided with main's `0003` (execution_enabled) + `0004`
  (execution_binding); regenerated a single deterministic `0005_workspace_delivery_fields` on main's `0004`,
  repointed `mt5 0009` dependency; additive/reversible; no migration arms execution or opts customers in.
  **Two-node authority (documented + pinned):** `execution_node` (order routing, capstone) and `workspace_node`
  (RemoteApp delivery, #316) are distinct durable facts — delivery reads ONLY `workspace_node`, execution ONLY
  `execution_node`; a RemoteApp connection (`remoteapp_ready`/`delivery_state=CONNECTED`) NEVER authorises an
  order (`tests_delivery_node_authority.py`). **Single-writer:** removed one accidental cross-write — the
  delivery writer no longer stamps the M3c-owned `last_correlation_id` (delivery owns
  `last_delivery_correlation_id`); it never touches `canonical_state`/`proj_*`/`execution_node`. Owner-bound
  mint (no staff bypass), credential only inside the AES token, DARK-first, fail-closed `DA_*`. `execution`+
  `hosted_workspace`+`mt5` **1200 tests green**; 8-lens adversarial review recorded on the PR. Architecture §9;
  host change (RDS/RemoteApp/licensing/AppLocker/NTFS-ACL) is a separate Sponsor gate
  (`WORKSPACE_DELIVERY_HOST_CERTIFICATION.md`). Both flags default OFF; no order; no host action.

- **2026-08-08 — ADR-0034 Execution Engine CAPSTONE — workspace→node binding + routing/claim enforcement (DARK). NOT deployed/armed. 🟢**
  Branch `feat/adr0034-execution-capstone` off main `cc84117` (after #315 merged). Closes the produce→claim→
  execute routing capstone so a hosted workspace resolves to EXACTLY ONE authorised execution node.
  **New:** `HostedMt5Workspace.execution_node` FK + `execution_binding_generation` (versioned durable
  binding; migration `0004`); `hosted_provisioning.assign/clear_workspace_execution_node` (provisioning
  contract — versioned, idempotent, fail-closed, reversible-while-DARK, audited); `_arm_preconditions` +
  `resolve_hosted_route` + `authorize_hosted_claim` now enforce workspace↔account↔job node AGREEMENT
  (`ER_/ARM_NODE_UNBOUND`/`NODE_MISMATCH`; binding re-checked after arm so an armed-then-cleared binding
  still fails closed); `manage.py provision_hosted_execution` (DARK operator setup — bind/grant-worker/arm;
  places NO order). **The node-aware hosted worker = the certified bridge in HOSTED mode (G6) with a
  node-aware `WorkerIdentity`** — no fork; single-path proof (test) STRUCTURALLY sweeps the hosted backend
  tree: no module calls `order_send`/`order_check` and the only broker-API importer is a sanctioned read-only
  observer. +15 capstone tests + existing arm/route fixtures updated to the new invariant. Contract + arming + failure matrix + disposable-
  demo cert runbook: `docs/operations/hosted-workspace/EXECUTION_ENGINE_CAPSTONE.md`. **HARD STOP:** the
  empirical demo trade (PART 16/17) is a human action — **Nuno places+closes the demo order** (Claude never
  trades, even demo); marker `EXECUTION_ENGINE_REPOSITORY_COMPLETE — HOST_CERT_PENDING`. All flags OFF; no
  migration arms; legacy Provider-A unchanged.

- **2026-08-08 — CAPSTONE completeness-audit remediation (5-dimension audit → P1-P5, DARK). NOT deployed. 🟢**
  A final in-boundary completeness audit found the "only the demo order remains" framing was FALSE:
  **P1 (HIGH) — the certified bridge could not present a node-aware identity** (`get_headers()` sent only
  `X-Worker-Token` → shared `legacy-worker`, no `authorized_nodes`), so a hosted node-bound job was
  unclaimable (204 / `ER_WORKER_NOT_ENTITLED`) — the demo order could not even have been claimed. **Fix:**
  the SAME bridge, in HOSTED mode, authenticates via the modern `X-Worker-Id`/`X-Worker-Secret` path
  (`GUVFX_WORKER_ID`/`GUVFX_WORKER_SECRET`) as its own dedicated node-aware `WorkerIdentity`; fail-closed at
  startup if either is missing (RULE 3 — never falls back to the shared token); legacy mode byte-for-byte
  unchanged. **P2** — RULE-11 positive control at `/api/execution/jobs/next/` (provisioned+armed+node-bound
  hosted job IS served 200/RUNNING to a node-aware worker + STARTED provenance row) + companion negative.
  **P3** — single-path proof is now a STRUCTURAL tree sweep (no backend `order_send`/`order_check`; only
  broker-API importer is a sanctioned read-only observer) with its own positive control — replacing the
  hand-listed 15-module allow-list whose "no MetaTrader5 import" claim was already false. **P4** — provision-
  command grant block tested (append node, preserve perms, idempotent, fail-closed). **P5** — the 8 unasserted
  arm reason codes + disarm branch asserted. A fresh 5-lens adversarial review returned **0 surviving HIGH/0
  MEDIUM**; the 5 LOW survivors were closed as hardening: the shared `legacy-worker` identity can never be
  node-aware (`provision_hosted_execution` refuses to grant it a node + `next_job` forces it non-node-aware —
  Amber: touches the shared claim path, additive/behaviour-preserving), a cross-node regression test, an
  import-surface positive control, and the compound arm branch split into two single-disjunct tests. Focused
  56/56 + full `execution` 908/908 green; `make check` green. Still DARK/flags-OFF; no migration; no order
  placed.

- **2026-08-08 — ADR-0034 Execution Engine — G12 completion: provenance + telemetry + reconcile (DARK, demo-only). NOT deployed. 🟢**
  On PR #315 (branch `feat/adr0034-execution-engine`). A repository-truth inventory of the whole subsystem
  vs the Sponsor 18-item scope found the authority spine COMPLETE (routing/arming/active-broker/authority/
  pause-resume/CI/PR) and closed the remaining additive **provenance/observability/failure** gaps:
  **execution persistence** — `ExecutionJob.hosted_workspace_uuid`/`hosted_idempotency_key` + append-only
  `HostedWorkspaceExecution` occupancy record (STARTED/FINISHED/RECONCILED, unique per (job,phase)),
  migration `0028`; **execution telemetry** — `hosted_execution.record_hosted_dispatch/completion` wired into
  `next_job`/`complete` emitting `workspace.execution_started/finished` (DARK, fail-SAFE post-commit,
  idempotent, secret-free); **failure/reconcile** — `hosted_reconcile.reconcile_hosted_execution` runs the
  certified `classify_ambiguous_result` over injected broker evidence, persists a RECONCILED row, alerts +
  quarantines `STILL_AMBIGUOUS`, and NEVER re-sends; **retry stance** — explicit no-auto-resend (may_retry is
  advisory; guard test). **Deliberate boundary:** does NOT drive the M3c canonical `EXECUTING` enum (canonical
  state stays observation-owned — single-writer + readiness gate untouched); an ADR-level change, deferred.
  **Still open by design (Sponsor-gated capstone):** workspace→node binding + a node-aware hosted worker —
  DARK-safe to build, must never be ARMED on merge. +18 focused tests (endpoint claim-seam fail-closed +
  provenance/telemetry/reconcile + retry-stance guard); 1070 execution+hosted_workspace tests green; dead
  symbols `_hosted_execution_mode`/`ER_WORKSPACE_ROUTE_AMBIGUOUS` removed. Design:
  `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8.1.

- **2026-08-08 — ADR-0034 Execution Engine — subsystem repository-complete (G1/G2/G3/G4/G5/G6/G9/G10 + C/D, DARK, demo-only). NOT deployed. 🟢**
  On PR #315 (branch `feat/adr0034-execution-engine`, base fresh main). After G1/G3 + Decisions C/D, delivered
  the remaining workstreams: **G4** claim-seam entitlement (owner-bound route + non-NULL node + node-aware
  non-legacy worker at `next_job` under the row lock); **G6** bridge startup safety assertions
  (`MT5_HOSTED_EXECUTION` ⇒ guarded-attach + mandatory pin + demo-only + no-credential-login, no silent
  downgrade); **G5** provision-vs-arm (`hosted_provisioning.py`: provision never arms; explicit
  fully-preconditioned audited arm/disarm; no auto-arm); **G9** readiness-driven switch pause/safe-resume +
  drop-not-queue (`hosted_switch_policy.py`); **G2** observation→persist driver (`observation_runner.py`,
  advances `last_decision_at`); **G10** deterministic hosted idempotency key + fail-closed ambiguous-result
  classifier (`hosted_idempotency.py`, mutation-tested). The live order-time bridge gate remains the sole
  order authority; persisted state is context only; no order placed/closed/modified. ~90 focused tests total;
  `make check` green (backend 3246). Subsystem-wide adversarial review recorded in the PR. All flags default
  OFF; `execution_enabled` default False; no auto-arm; nothing deployed. Demo-only host cert prepared/not run.
  See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8.

- **2026-08-08 — ADR-0034 Execution Engine — Provider-B enablement (readiness on canonical state + per-job pin, DARK, demo-only). NOT deployed. 🟢**
  Branch `feat/adr0034-execution-engine` (base = fresh main `059b448` after #314 merged). A full 7-mapper
  inventory established that the **order-safety spine already exists + is certified** (bridge order-time
  identity authority + per-job pin + idempotency = 114 tests; central `broker_gate` + `evaluate_dispatch_gate`;
  Provider-B readiness skeleton) — so Provider B is *wiring*, not a new engine. Closed the two backend gaps:
  **G1** repointed `PersistentWorkspaceProvider` from the legacy `observed_*`/`state`/`last_observed_at` cache
  (which the M3c writer does NOT maintain → would fail-close forever) to the M3c **canonical** projection
  (`proj_*` + `canonical_execution_ready` + `last_decision_at`); **G3** added `execution/hosted_pin.py`
  deriving the per-job identity pin (`expected_login`/`expected_server`/`is_demo`) SERVER-SIDE from durable
  bindings, injected centrally in `ExecutionJob.save()` for every mutation type (PLACE/OPEN/CLOSE/MODIFY),
  fail-closed. DARK + regression-safe (no-op for Provider A / Customer Zero / while flag OFF — flag checked
  before any account access). Order authority stays the live bridge gate; persisted readiness is read-model
  only; no order placed/closed/modified. 27 focused tests + pin mutation adequacy; `make check` green
  (backend 3186). **GATED on Sponsor/RED decisions B (real accounts), C (isolation topology), D (per-workspace
  arming)** before completion/arming — see `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §8 +
  `docs/operations/hosted-workspace/EXECUTION_ENGINE_HOST_CERTIFICATION.md` (prepared, not run).

- **2026-08-08 — ADR-0034 M3c Workspace Core — authoritative persistence + read model (DARK). NOT deployed. 🟢**
  Branch `feat/adr0034-m3c-workspace-core` (base = the M3b-2 host-cert docs commit). Closes the observation
  chain with the one seam that *persists* the M3a manager decision, records provenance, and emits telemetry —
  all DARK. **New:** `HostedMt5Workspace` canonical M3c fields (`canonical_state`/`canonical_reason`,
  `observation_version`/`decision_version`, latest-observation projection cache, `last_decision_at`/
  `last_transition_at`, `last_correlation_id`); append-only `WorkspaceTransition` (unique `dedupe_key`
  reused as the `OperationalEvent.dedup_key`); additive/reversible migration `0002` (apply→reverse→re-apply
  proven). **Writer** `persistence.persist_workspace_decision` — the SINGLE canonical-state writer:
  `select_for_update` row lock, stale-observation + stale-decision (illegal-transition vs the LOCKED state)
  rejection, version monotonicity, idempotent replay, atomic state+event, telemetry emitted ONLY from this
  seam ONLY on a real state change. **Consumer** `consumer.ingest_observation` (DARK no-op when flag OFF;
  wired by no production caller; never attaches/launches/logs in/orders). **Read model + DARK API**
  `GET /api/hosted-workspace/workspace-state/` (404 while `HOSTED_PERSISTENT_MT5_ENABLED` OFF, IDOR-safe).
  Persisted `execution_ready` is read-model ONLY — the order authority remains `evaluate_binding` in the
  bridge. 29 focused tests + writer mutation-adequacy; `make check` green (backend 3167). Multi-lens
  adversarial review recorded in the PR. Legacy `WorkspaceState` fields untouched; Provider-A accounts
  (no workspace row) unaffected. See `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md` §7.

- **2026-08-08 — ADR-0034 M3b-2 HOST CERTIFIED — observation chain PROVEN on the live host (Amber). NOT deployed. 🟢**
  `M3B2_HOST_CERTIFIED — OBSERVATION_CHAIN_PROVEN`. Empirical disposable-host certification executed on
  WIN-RD8VDS93DK7 under an isolated, Sponsor-authorised `C:\GuvFX\cert\` footprint (repo staged byte-identical
  to `main` `c81ac06`; isolated venv Django 5.1.2 + MetaTrader5 5.0.6090 + requests + psutil; `cert_settings`;
  #305–#312 all merged to main). GATES 0–14 all PASS: **never-launch** (absent/missing target → guarded attach
  refuses, `initialize` never invoked, no terminal spawned; `MT5_GUARDED_ATTACH` code-enforced), **never-login
  / no-credential-replay** (attach is path-only; disposable `accounts.dat` from Nuno's manual login *predates*
  every GuvFX attach), **cross-session guarded attach** (SSH session-0 harness → session-3 build-**5.0.0.6073**
  demo terminal, per Experiment H) → `account_match=true` on `****2587 / IS6Technologies-Demo / DEMO` →
  canonical `CONNECTED`, `execution_ready=false` **correctly gated** by `trade_allowed=false` (AutoTrading
  off); **wrong-binding** → `SUSPENDED / ACCOUNT_MISMATCH`; **wrong/missing target** → fail-closed, no launch,
  live terminal untouched; **broker liveness** = BTCUSD two nonzero strictly-increasing ticks; IPC
  `terminal_info().path` pin proves the disposable install (not the IS6 sibling). Adversarial review (12-lens)
  → FIX_REQUIRED (2 MEDIUM = the GATE-7 liveness *evidence* overstated a stale weekend XAUUSD first-tick;
  certified **code sound**) → sound BTCUSD re-run + `fresh` reframed as observation-record recency → re-verify
  **CERTIFY, 0 surviving HIGH/MEDIUM**. **Production blast radius ZERO** (IS6 4336/8748 + beta 316 never
  restarted; `:8788`/`:8791` owners intact). Cleanup: disposable terminal + workspace + `accounts.dat` +
  helpers removed; `cert/repo` + `cert/venv` PRESERVED (credential-free) as retained cert infra. Build-6073
  attach-fidelity gap CLOSED. **The Hosted-Workspace observation model is no longer hypothetical.** NEXT =
  M3c (Workspace Decision Persistence / authoritative consumer, DARK) — awaiting Sponsor packet; do NOT
  auto-start; M4 telemetry follows M3c.

- **2026-08-08 — ADR-0034 M-series MERGED to main + M3b-2 integration-cert entrypoint (Amber, DARK). Repo eng; NOT deployed. 🟡**
  Sponsor-authorised merge sequencing: PRs **#305→#306→#307→#308→#309→#310** merged to `main` in dependency
  order (M1 Guarded Attach, M2a state machine, M2b telemetry, M3a Manager, M3b-1 producer, M3b-2 agent) — each
  genuinely CI-green + CLEAN; **zero file overlap** between M1 (bridge) and the `hosted_workspace/*` stack.
  `main` now carries the whole certified observation chain (`make check` green; no hosted_workspace migration).
  New integration-cert branch `feat/adr0034-m3b2-integration-cert` (off merged `main`) adds the **operator-only
  disposable-host certification entrypoint**: `certification.py` (`classify_target_path` +
  `run_certification` — composes M1→M3b-2→M3b-1→M3a in a **single guarded attach**, emits a SECRET-FREE
  allow-list dict) + `management/commands/certify_workspace_observation.py` (refuses any non-disposable path
  BEFORE touching the host; accepts NO password; not a daemon/loop/service). Tests `tests_certification.py`:
  composition + single-attach + allow-list-only/secret-free + path classification + repo-level negative
  controls E (wrong binding→not ready) / F (wrong path→refused) / G (missing→fail-closed, no launch) / H
  (ambiguous→fail-closed). 166 hosted_workspace tests OK. **Empirical disposable-HOST certification (TESTs
  A–H on the live host, never-launch/never-login/blast-radius) is PREPARED, NOT RUN** — needs Nuno's manual
  broker login (HARD STOP) + a disposable broker-connected MT5 + host execution
  (`docs/operations/hosted-workspace/M3B2_HOST_CERTIFICATION.md`). Nothing deployed; production untouched.

- **2026-08-08 — ADR-0034 M3b-2: Hosted Workspace Agent — read-only observation pipeline (Amber, DARK). Repo eng; NOT deployed. 🟡**
  Branch `feat/adr0034-m3b2-workspace-agent` (stacked on M3b-1). First increment that touches the live
  Workspace Agent — **execution-adjacent + host-touching → Amber**. New pure orchestration
  `backend/hosted_workspace/agent.py` (`build_agent_snapshot` / `observe_workspace`): locate the EXPECTED
  terminal → **M1 Guarded Attach** → READ-ONLY `terminal_info`/`account_info`/`positions`/`orders`/`tick` →
  `RawWorkspaceSnapshot` → M3b-1 producer → `WorkspaceObservation`. **Observe only:** NEVER launches,
  NEVER `mt5.login()`, NEVER authenticates, NEVER places/modifies/closes an order; NO persistence, NO
  telemetry, NO recovery, NO state derivation. Fail-closed at every step (every host failure → an
  observation, never an exception, never a default positive); `clock` injected (deterministic). Reference
  adapter `agent_host.py` (`Mt5WorkspaceHost`) binds the pipeline to M1 + a live `mt5` by **injection** (no
  `MetaTrader5` import; passes ONLY `{path}` to the guarded attach — no credential replay). Tests
  `tests_agent.py` (mock host: oracle + AST mutation adequacy on the control flow + missing/duplicate/wrong
  process + attach failure/raise + account-unavailable + wrong login/server + trade-mode variants +
  empty/open positions + pending orders + tick present/absent + clock failure + never-launch/no-read-on-fail
  + AST no-login/no-launch/no-mt5-import proof + secret-free + exception safety) and `tests_agent_host.py`
  (spy mt5 + fake M1: M1-only, no login/order calls, read-only, release-once). **145 hosted_workspace tests
  OK.** No consumer wiring, no model, no migration, no flag (inherits M1's `MT5_GUARDED_ATTACH` at the attach
  boundary), grep-proven DARK. **Disposable-host certification is PREPARED, NOT RUN** — needs a
  broker-connected disposable MT5 (Nuno; credentialed login is prohibited for the agent) + live-host
  execution; runbook `docs/operations/hosted-workspace/M3B2_HOST_CERTIFICATION.md`. **Merge-sequencing of
  M1 #305 + the M3b-1 stack onto one base is a Sponsor Amber decision** (they are disjoint unmerged
  branches). M4 (telemetry emission) NOT started.

- **2026-08-08 — ADR-0034 M3b-1: Workspace Observation Producer (pure, DARK). Repo eng; NOT deployed. 🟢**
  Branch `feat/adr0034-m3b1-observation-producer` (stacked on M3a — real code dependency on
  `manager.WorkspaceObservation`). New pure/side-effect-free `backend/hosted_workspace/producer.py`: the
  trusted boundary that converts an untrusted `RawWorkspaceSnapshot` (raw host/MT5/attach facts) into the
  canonical M3a `WorkspaceObservation` and NOTHING else. `now` is **supplied** (no wall-clock);
  `previous_state` is **carried through**, never derived. **Reuses the certified
  `matching.evaluate_active_account_match`** (unchanged) via a readiness-neutral observation so only identity
  decides. Fail-closed throughout: `_is_true` (only literal `True`); `_is_number` (int/float, non-bool, and
  **finite** — NaN/inf rejected at the type gate); `_clean_identity` (blank/whitespace → None so the matcher
  denies); `_clean_trade_mode` (rejects bool so `False == DEMO(0)` cannot classify); `_compute_freshness`
  (deterministic; non-finite `tolerance` defaults to zero tolerance, never disabling the future guard); a
  top-level try/except collapses all six facts to False on any exception. Secret-free output (no
  login/server/password/token). **Derives NO lifecycle state, performs NO actions** (grep-proven DARK; no
  consumer, migration, wiring, flag, host, or execution). **REQUIRED 8-lens adversarial review** (execution-
  adjacent): first pass FIX_REQUIRED (3 HIGH NaN/inf freshness fail-open + 3 MEDIUM bool/whitespace identity);
  fixed producer-locally; **re-verification verdict CERTIFY** (all 8 lenses `broken=false`, 0 HIGH/MEDIUM
  surviving or introduced). Tests `tests_producer.py`: oracle A–S + account-match matrix + freshness
  boundary/stale/future/malformed + NaN/inf + bool/whitespace regressions + secret-free + no-state-derivation
  grep proof + exception safety + **AST mutation adequacy** on `_compute_freshness` and `_is_number` (every
  mutant killed). 99 hosted_workspace tests OK. M3b-2 (Workspace Agent host process — execution-adjacent,
  requires its own packet + adversarial + host certification) DEFERRED, not started.

- **2026-08-08 — ADR-0034 M3a: Workspace Manager decision engine (pure, DARK). Repo eng; NOT deployed. 🟢**
  Branch `feat/adr0034-m3a-manager` (stacked on M2b). New pure/side-effect-free
  `backend/hosted_workspace/manager.py`: `WorkspaceObservation` + `WorkspaceDecision` dataclasses +
  `derive_workspace_decision(obs)` — the ONE authoritative deriver of canonical workspace state (no Windows/
  MT5/persistence/telemetry-emit/execution). Answers only "given the observation, what should the state
  become?". **EXECUTION_READY derived ONLY when all of {attached, connected, account_match, fresh,
  trade_allowed}** (`_all_execution_conditions`); every transition validated by the M2 graph, illegal/unknown
  → fail-closed (hold previous, ERROR). Returns which telemetry event *should* occur (no emit). Tests
  `tests_manager.py`: oracle + illegal-transition + stale + execution-ready negatives + unknown-observation +
  **dual AST mutation adequacy** (gate + engine, every mutant killed) + a **576-case exhaustive graph-fidelity
  sweep** proving `execution_ready ⟹ all conditions`. 60 hosted_workspace tests OK. **No consumer, no
  migration, no wiring** (grep-proven DARK). M3b (Workspace Agent skeleton, execution-adjacent → adversarial
  review) next.

- **2026-08-08 — ADR-0034 M2b: Workspace telemetry taxonomy (DARK foundation). Repo eng; NOT deployed. 🟢**
  Branch `feat/adr0034-m2b-telemetry` (stacked on M2a — real code dependency on the state machine). New
  pure/inert `backend/hosted_workspace/telemetry.py`: `WorkspaceEvent` taxonomy (18 `workspace.*` events,
  ADR-0034 §6) + `EVENT_META` (each event → category/severity/canonical M2a state) + secret-free
  `build_workspace_event` builder (fail-closed to SYSTEM/ERROR `workspace.unknown_event`; redacts
  credentials, masks login) producing ADR-0032 `OperationalEvent` kwargs. **No emit sites, no model change,
  no migration, no consumer** (grep-proven DARK). Tests `tests_telemetry.py`: taxonomy completeness + meta
  validity + builder correctness + fail-closed + `_redact` **AST mutation adequacy** (secret-free = security
  property; every mutant killed). 46 hosted_workspace tests OK. M3 (Workspace Manager/Agent) next.

- **2026-08-08 — ADR-0034 M2a: canonical Workspace state machine (DARK foundation). Repo eng; NOT deployed. 🟢**
  Implementation-led development (Sponsor-authorised). Branch `feat/adr0034-m2a-state-machine` (base `main`
  `309db68`). New pure/inert `backend/hosted_workspace/state_machine.py`: canonical 9-state
  `WorkspaceLifecycleState` + `WorkspaceReason` codes + fail-closed `evaluate_workspace_transition` (ADR-0034
  §3 graph verbatim) + `to_canonical` legacy→canonical mapping (fail-closed to SUSPENDED/ERROR; never an
  execution state). **No model change, no migration, no consumer wired** (`makemigrations --check` clean;
  grep-proven DARK). Tests `tests_state_machine.py`: oracle + AST mutation adequacy (incl. in/not-in; every
  mutant killed) + graph fidelity + mapping completeness. 35 hosted_workspace tests OK. Adversarial review
  not required (no execution-path wiring). M1 (Guarded Attach, PR #305) precedes; M2b (telemetry) next.

- **2026-08-07 — ADR-0033 Increment 3: complete trade-operation identity safety (CLOSE/MODIFY). Repo eng; NOT deployed. 🟢**
  Branch `feat/adr0033-inc3-pilot-plumbing` (base `main` `c83e041` = merged PR #302). Extends the Inc2
  opening-order identity invariant to EVERY account-mutating op. New bridge gate
  `evaluate_mutation_identity`/`verify_mutation_identity` (connected + active login/server match; pin
  mandatory on the persistent-workspace path / `MT5_REQUIRE_IDENTITY_PIN`, env-optional legacy; NOT
  trade_allowed per E2 "where appropriate") wired as a pre-send check immediately before `order_send` in
  `close_position` + `modify_position`, with identity threaded from the `/mt5/close-position` +
  `/mt5/modify-position` bodies. E4 inventory: all 4 `order_send` sites now identity-gated (PLACE×2 Inc2,
  CLOSE+MODIFY Inc3); no other MT5 mutation primitive exists. Legacy account-#1 demo close/modify unchanged
  (no pin → connected check only). Tests: `tests_bridge_mutation_identity.py` (oracle + AST mutation
  adequacy + enforcement guard). **SCOPE:** this increment = complete trade-operation identity safety only.
  DEFERRED to a follow-up (NOT pilot-ready yet): durable routing wiring + server-side producer
  pin-derivation (B/C/D), observer pause/resume (G), host attach probe (I), read-only API (J), observability (K).

- **2026-08-07 — ADR-0033 Increment 2: execution-readiness abstraction + hardened order-time gate (DARK). Repo eng; NOT deployed. 🟢**
  Branch `feat/adr0033-inc2-readiness-abstraction` (base `main` `ac5a26b` = merged PR #301). Two-provider
  readiness abstraction (`execution/readiness.py`): Provider A (`temporary_validation`, default)
  reproduces the pre-ADR checks IDENTICALLY (regression proven: existing gate/dispatch/binding suites
  unchanged); Provider B (`persistent_workspace`) replaces ONLY `password_enc`+`VALIDATED` with
  attach-verified readiness, ANDed with is_active/disconnected + (at dispatch) health/pause; a wrong active
  account reports the specific `active_account_mismatch`. Order-time gate HARDENED
  (`scripts/mt5_signal_bridge.py`, additive, legacy-identical): mandatory identity pin (payload-sourced;
  enforceable as a terminal property via `MT5_REQUIRE_IDENTITY_PIN`; demo+live; fail-closed) + TOCTOU
  narrowing (authoritative re-verify immediately before `order_send` in both opening paths). Migration
  `trading 0015` (readiness_provider default temporary_validation for ALL existing rows +
  workspace_confirmed_at). Triple-dark; no new flag. Adversarial review (6 lenses) = 0 HIGH; 1 MEDIUM + 3
  LOW folded in. Docs: `docs/architecture/EXECUTION_READINESS.md`; ADR-0033 → Accepted-with-conditions.
  DEFERRED (additive, non-safety): observer pause/resume wiring, read-only workspace API, observability
  projection, routing implementation + producer pin-plumbing, host attach probe.

- **2026-08-07 — Hosted Persistent MT5 Workspace: Phase-1 foundation increment (DARK, additive). Repo eng; NOT deployed. 🟢**
  Branch `feat/hosted-mt5-workspace-foundation` (base `main` `1989b5f`). New app `backend/hosted_workspace/`
  (ADR-0033): `HostedMt5Workspace` sibling model (OneToOne TradingAccount, immutable-binding guard,
  secret-free `contract()`, `is_execution_ready` = display-only), a **pure fail-closed**
  `evaluate_active_account_match` (+ `WorkspaceObservation`/`normalize_observation`) mirroring the certified
  `evaluate_binding`, and three DARK Idiom-B flags (`HOSTED_PERSISTENT_MT5_ENABLED`,
  `HOSTED_MT5_REMOTEAPP_ENABLED`, `HOSTED_MT5_ACTIVE_ACCOUNT_POLLING_ENABLED`) + `feature-flags.json`
  inventory. **Inert:** nothing in execution/onboarding/delivery reads any of it; NO gate wiring, NO host
  script, NO API, NO frontend. 22 app tests pass incl. an AST operator-mutation adequacy proof on the matcher.
  This is a deliberate decomposition of the packet's full Phase 1 — the execution-facing wiring, Windows
  host tooling (ACL/RemoteApp/supervision), API, onboarding and observability are DEFERRED pending ADR-0033
  acceptance (4 design tensions) + a Sponsor-gated disposable-host pilot. Stores NO broker credential. Design
  + repo-truth note: `docs/architecture/HOSTED_PERSISTENT_MT5_WORKSPACE.md`; ADR `docs/ADRs/0033-...`.

- **2026-08-06 — Validation-Agent Monitoring Runner + Scheduler + Telegram Alert Delivery (IMPLEMENTATION + docs + tests). Repo eng; NOT deployed. 🟢**
  Branch `feat/agent-monitoring-runner` (base `main` `49cef11`, the merged PR #294). Completes the missing backend operations
  layer the two prior deploy attempts STOPPED on (merged monitoring was inert). **Durable state:**
  `AgentMonitorState` (migration `0011`, singleton pk=1) so hysteresis + per-alert cooldown survive a backend
  restart. **Runner:** `agent_monitor_runner.run_once` — probe → durable hysteresis → alert policy (cooldown,
  one-shot recovery, flap-counter decay) → delivery; only side effects are the signed-NEGOTIATE probe, the
  singleton row write, and an alert message. **Commands:** `run_agent_readiness_probe` (single-flight
  `select_for_update(nowait)` lock, exit codes 0/10/20/30/40/50, `--dry-run`, `--synthetic-state`),
  `test_agent_alert_delivery` (pre-arm synthetic-alert gate; no state/broker/customer), `agent_monitor_status`
  (read-only, secret-free ops evidence). **External delivery:** `TelegramAlertSink` (DEDICATED ops chat + its
  OWN token; factory refuses if ops chat == customer channel or token missing; failed send surfaced, never
  raised/suppressed) + `EmailAlertSink` fallback. **Scheduler:** `deploy/validation-agent-monitor/` cron
  installer (idempotent, dark, disableable). **Config:** 8 `settings.py` vars, all OFF/NULL by default
  (`VALIDATION_AGENT_MONITORING_ENABLED=false`, `AGENT_ALERT_SINK=null`, no Telegram/email destination); no
  secret committed. Contract `monitoring-runner-contract.json`; deploy package `monitoring-runner-deployment.md`;
  ADR-0013 addendum 2026-08-06c. Tests `tests_agent_monitor_runner.py` + `tests_agent_alert_sink_delivery.py`.
  `#12`/`#1`/`:8788`/host untouched. **STOP: deployment, flag-arming, and selecting a live destination remain
  separately Sponsor-gated.**

- **2026-08-06 — Validation Agent MINIMUM Production Hardening (IMPLEMENTATION + docs + tests). Repo eng; NOT deployed. 🟢**
  Branch `feat/validation-agent-min-hardening` (base `main` `f5d8389`, the merged PR #291). Turns the #291
  DESIGN into repository ENGINEERING for the minimum-for-beta set (RR-1/2/3/4/11). **Agent side:**
  `deploy/beta-agent/agent_lifecycle.py` (secret-safe lifecycle events, single-instance guard, launch
  classification) wired into `agent.py` (durable `agent_lifecycle.jsonl`; guard; optional hard refuse-to-bind
  `BETA_AGENT_REFUSE_UNSUPERVISED_LAUNCH`, default OFF; supervised launch markers); NEGOTIATE now advertises
  `agent_supervised` (bundle + byte-identical backend copy; manifest re-pinned `2026-08-06.1`, covers
  `agent_lifecycle.py`). **Backend (inert until scheduled):** `agent_health_probe.py` (signed-NEGOTIATE
  readiness probe, OWN connect/read split, 8 states, cadence + consecutive-success recovery),
  `agent_monitoring.py` (metric/alert computation), `agent_alert_sink.py` (Null/Logging sinks, named-owner
  required, no live external send — RR-11), `agent_status_presenter.py` (customer-safe vs operator-safe).
  **WinSW:** `winsw/GuvFXBetaAgent.supervised.xml` = TARGET supervised profile (Automatic+delayed, bounded-
  backoff restart FLOOR, launch markers) — NOT applied; DARK install-only XML preserved. **Frontend:**
  read-only `AgentStatusPanel` + `agent-status.ts` (unrouted). **Docs:** ADR-0013 addendum (supersede not
  rewrite), unsupervised-listener runbook (12th), WS-J repo audit, WS-L deployment/rollback package. No DB
  migration. `#12`/`#1`/`:8788` untouched. **STOP: all host/backend/service/firewall/live-validation actions
  remain separately Sponsor-gated.**

- **2026-08-05 — Validation Agent Production Hardening (design + docs + tests). Repo eng; NOT deployed. 🟢**
  Branch `docs/validation-agent-hardening` (base `main` `ba22df8`). Transition from forensics to operational
  engineering — DESIGN ONLY, no host/config/deploy/validation. New authoritative doc
  `docs/VALIDATION_AGENT_PRODUCTION_HARDENING.md` (lifecycle state diagram; startup-mechanism comparison →
  **WinSW service + armed supervision** recommended; health model; monitoring; five-plane logging; readiness
  review). Machine-readable + test-guarded artefacts under `docs/operations/validation-agent/`
  (health-model / monitoring-catalogue / readiness-review / runbook-index + `runbooks.md`) and an executable
  design spec `backend/terminal_provisioning/validation_agent_spec.py` (imported only by tests). Health states:
  STARTING/HEALTHY/DEGRADED/UNAVAILABLE/STOPPING/RECOVERY — a downstream (MT5/broker/IPC) failure is DEGRADED,
  never agent-UNAVAILABLE. Readiness = a signed NEGOTIATE (no unauthenticated /health). **Readiness gaps** RR-1
  no supervision, RR-2 no agent-down alert, RR-3 no lifecycle logging, RR-4 unenforced launch path, RR-5 no
  health state = the minimum-for-beta set; SPOF/host-auditing/upgrade-lifecycle/keyring-rotation = later.
  **WS-I** corrected outdated manual-start assumptions (RUNBOOK "never executed on a host" → commissioned;
  agent.py docstring: production=WinSW not ad-hoc `python agent.py`, manifest `2026-08-05.3`;
  OPERATIONS_DASHBOARD gained the `:8791` SPOF row) and flagged ADR-0013's auto-restart-RED classification as
  needing a superseding addendum (governance, NOT edited). 10-agent grounding + adversarial-review workflows.
  make check green. NOT deployed; no host/config/service/flag change; no live validation; #12/#1 untouched.

- **2026-08-05 — Validation transport-timeout taxonomy (connect vs read; kill the `login_timeout` mislabel). Repo eng; NOT deployed. 🟢**
  Branch `fix/transport-timeout-taxonomy` (base `main` `ba22df8`). **Forensic root cause (primary evidence, read-only):**
  account #13's latest `login_timeout` (correlation `validate-acct-13-d4079267879e`) failed at the **backend→agent
  TCP connect** — decrypt audit 21:09:58.577 → attempt 21:10:08.602 = **10.02s** = the `CONNECT_TIMEOUT=10`;
  reproduced live (backend socket connect to the configured agent `100.79.101.19:8791` fails with TimeoutError in
  10.02s; `:8788` open, `:8791`/`:8787` closed). MT5 was never invoked, the broker never contacted. **Defect:**
  `beta_worker.make_http_transport` collapsed `requests.ConnectTimeout` + `requests.ReadTimeout` into one
  `ManagementChannelTimeout` → `broker_login_validation` mapped it to `login_timeout`. **Fix (repo, DARK):** split —
  connect → new `ManagementChannelUnreachable` (a `ManagementChannelTimeout` subclass so provisioning/reclaim are
  unchanged) → `validation_agent_unreachable`; read → `ManagementChannelTimeout` → `validation_agent_timeout`;
  `login_timeout` reserved for a genuine agent/MT5 login-phase timeout (timeline now places it at `mt5_launched`,
  fail at `broker_login`). New taxonomy in `_TAXONOMY` + `_NON_AUTHORITATIVE_REASONS` + timeline `_REASON_FURTHEST_OK`
  (unreachable → fail at agent_received, never implies MT5 launched; timeout → agent reached, MT5 unknown) +
  customer wording (names neither broker/login/server) + operator hint ("Transport failed BEFORE the validation
  agent"). Docs: **Transport timeout taxonomy** (layer diagram) in `VALIDATION_OBSERVABILITY.md`; evidence rows 12–13
  in `VALIDATION_RELIABILITY_EVIDENCE_MATRIX.md`. Tests: connect→unreachable / read→timeout / neither→login_timeout;
  timeline stops before MT5; customer wording never says broker. Adversarial review (WS-I) could not overturn the
  taxonomy. make check green. NOT deployed; no Windows-host change; no env change (the `:8791` port fix is an
  operator action, flagged as evidence only); #12/#1 untouched.

- **2026-08-05 — Validation Reliability PHASE 4 (repository completion + terminology + honesty hardening). Repo eng; NOT deployed. 🟢**
  Same branch/PR #289. Sponsor-approved audit + adversarial review (9-agent workflow). **OPTION C UPHELD** — an
  adversarial lens mandated to overturn it on evidence alone could not: Option A is disconfirmed (2× `-10004` on
  the shared host), Option B unsupported (#12 proves Session 0 *can* succeed), and the deciding **rate is still
  unmeasured**; §7 threshold refined to also require the shared-load/concurrency sub-test before Option A.
  **Terminology (WS-C):** `login_timeout` copy no longer says "the broker didn't respond" (it is transport-
  ambiguous — neutral wording now); `validation_busy` given distinct customer wording + short outcome + explicit
  timeline mapping (agent reached, broker not); `mt5_/bridge_/runtime_unavailable` given a proper short outcome.
  **Classification (WS-C/agent):** `-10005` (RES_E_INTERNAL_FAIL_TIMEOUT — the internal-IPC-timeout sibling of
  `-10004`) now classifies as `validation_ipc_unavailable`, not `login_timeout` (a broker over-attribution);
  agent `manifest.json` regenerated (`2026-08-05.2`). **Consistency (WS-G):** `attempt_public()` no longer
  leaks `correlation_id` to the customer (matches the Phase-3 serializer decision). All other `server_unavailable`
  occurrences audited **Correct** (broker-reached). **Fidelity (WS-B):** per-stage state is DERIVED from
  `reason_code` — documented, incl. the known limitation that pre-WS-A historical rows persisted as
  `server_unavailable` will mis-render (immutable data; not rewritten). **Honesty (WS-B):** `browser_response`
  label now "Returned the result to you" (the backend cannot evidence render). **UI (WS-A):** timeline page
  surfaces the real error to staff (not the customer-sanitised wording), a11y contrast fixes, a ✓/✕/○ legend, a
  correlation-id copy button, shared `Card`. **New docs:** `VALIDATION_RELIABILITY_EVIDENCE_MATRIX.md` (WS-E,
  single source of truth), `operations/broker-connectivity/validation-failure-triage.md` (WS-D, locus diagnosis
  without SSH). make check green. NOT deployed; no Windows-host change; no signing change; no live validations;
  #12/#1 untouched.

- **2026-08-05 — Validation Reliability PHASE 3 (support timeline UI + history + consistency + plan). Repo eng; NOT deployed. 🟢**
  Same branch/PR #289. **Authoritative reliability recommendation = OPTION C (evidence insufficient)** — this
  supersedes any earlier log phrasing (e.g. the 2026-08-02 entry's "next = run in an interactive session / VM"):
  Session 0 both succeeded (#12) and failed (#13), the success/failure **rate is unmeasured**, so no
  architecture change (no dedicated VM) is recommended until the controlled reliability test fails the §7
  threshold. **WS-A** staff **Operations → Validation Timeline** page (`admin/operations/validation-timeline`,
  `useAdminRole`-gated) + `ValidationTimelinePanel`, searchable by correlation / account / attempt id (backend
  `resolve_correlation_id` + extended `GET /api/trading/validation-timeline/`). **WS-B** timeline enriched with
  the committed OperationalEvent projection (read-only, no host access). **WS-C** dual-state (Current /
  Latest-attempt / Last-successful) now also on `AccountCard`. **WS-D** `ValidationHistoryTable` redesigned
  (status icon / time / outcome / summary; correlation-id column staff-only). **WS-E** `VALIDATION_IPC_RELIABILITY_INVESTIGATION.md`
  restructured into Facts / Evidence / Hypotheses / Unknowns / Recommendations, each citing evidence, with an
  executable test plan (pass/fail/evidence/sample/abort/recovery/threshold). make check green. NOT deployed;
  no Windows-host change; no new live validations; #12/#1 untouched.

- **2026-08-05 — Validation IPC misclassification + status-integrity split remediation (WS-A/B/C). Repo eng; NOT deployed. 🟢**
  Branch `fix/validation-ipc-classification` (base `main`). **Root cause (primary host evidence):** the beta
  validation for #13 failed with MT5 **`-10004 "No IPC connection"`** — the MetaTrader5 Python↔terminal *local*
  IPC never came up (Session-0 GUI/window-station readiness), **before any broker contact**; the IS6 broker is
  demonstrably up (operator traded on it manually). The agent then **mis-mapped** that local IPC failure to
  `server_unavailable` (a broker outage). **WS-A (code):** agent `validate_login.classify_init_error` now routes
  `-10004`/IPC-text to a dedicated `validation_ipc_unavailable`, narrows `server_unavailable` to genuine
  broker-server-reached evidence, and sends ambiguous connection text to `could_not_verify`; backend `_TAXONOMY`
  registers the new reason (UNAVAILABLE/retryable); frontend shows a customer-safe *"couldn't start the secure
  broker-validation session … details weren't rejected … try again later / contact support"* with **no
  immediate-retry** button (retry-storm prevention); agent integrity `manifest.json` regenerated (version
  `2026-08-05.1`). **WS-C (code):** `run_broker_validation` no longer downgrades a durable **VALIDATED** status
  on a NON-authoritative outcome (busy/host-IPC/transient) — this fixes the #12 flip (a `validation_busy` retry
  had flipped Customer Zero VALIDATED→TECHNICAL_ERROR); the failed attempt is still recorded/shown as the latest.
  **WS-B (diagnosis only, NO host change):** `docs/VALIDATION_IPC_RELIABILITY_INVESTIGATION.md` — #12-vs-#13
  artefact comparison, ranked IPC hypotheses (Session-0 intermittency strongest), a credential-free controlled
  test plan + reliability threshold. **Recommendation = OPTION C (evidence insufficient): a dedicated validation
  VM is NOT recommended yet** — Session 0 both succeeded (#12) and failed (#13), so the reliability rate is
  unquantified; recommend a VM only if the controlled test fails the threshold.
  `make check` green (backend 2652 / frontend 126 / lint 0-err). **NOT deployed; no Windows-host change; #12/#1
  untouched.**

- **2026-08-05 — Validation-UX packet (Sponsor-directed). Repository engineering; NOT deployed. 🟢**
  Branch `fix/validation-ux-timeout` (base `main`), PR #288 — extends the earlier "Failed to fetch" fix into a
  complete validation interaction. **(1) Root cause** of the customer-visible `Failed to fetch` = gunicorn
  `--timeout 120` < the synchronous `VALIDATE_LOGIN` budget (backend read 175s > agent floor 165s > MT5
  120+45): the worker was killed mid-request, the connection reset, and the browser surfaced the raw
  `TypeError`. **(2) Backend** — `Dockerfile` gunicorn `--timeout 190` (> 175) + import-time contract assert +
  `tests_gunicorn_timeout_contract.py`. **(3) Frontend** — validation now runs in a **modal** (spinner + "up
  to two minutes", background disabled by the overlay, page never hangs); the result shows a customer-safe
  message with a **contextual next action** (Try again / Replace credentials) or guidance — never a dead-end
  dismiss, never a raw transport/DRF/model string (`api.ts` tags fetch-rejections `kind:"network"`;
  `toCustomerError` maps + deny-lists). **(4) Duplicate-click guard** (in-flight ref → one attempt per click).
  **(5) Graceful reconnect** — on a dropped connection, `recoverAttemptAfterTransportFailure` re-fetches
  history and shows the REAL committed result instead of a transport error. **(6) Timeout-chain audit** —
  `docs/VALIDATION_TIMEOUT_CHAIN.md`: browser→Traefik→gunicorn→Django→agent→MT5 verified consistent; **Traefik
  needs no change** (writeTimeout/responseHeaderTimeout unlimited; the request empirically survived past any
  shorter proxy bound to gunicorn's 120s kill). `make check` green. **NOT deployed** — deploy = a separately
  gated backend image rebuild (gunicorn 190) + frontend rebuild; Customer Zero #12 and live account #1
  untouched.

- **2026-08-05 (later) — Browser-product feedback incorporated (Sponsor-directed), still DARK. 🟢** On the same
  branch: `/broker-accounts` removed as a journey (redirect only); navigation now tells ONE ordered story via a
  default-open "Get started" group (**Broker Accounts → Marketplace → Live Trading**), each destination
  de-duplicated; the account label/page-H1 unified to "Broker Accounts"; every marketplace blocked state
  explains what's missing + the next action (generic cards: "add a trading account" + link; entitlement denial
  plain), and the dead affordances (Preview no-op, "Preview metrics unavailable" strip, empty "Structure"
  filter) removed. `docs/product/beta-journey-consolidation.md` reframed so **the browser is the product
  specification** (§4 authoritative). New `marketplace/blocked-states.test.tsx` (2). Re-validated green + a
  second adversarial review; still NOT merged/deployed, no flag armed.

- **2026-08-05 — Customer Journey Consolidation & Telegram Readiness. Repository engineering; DARK; flags OFF. 🟢**
  Branch `feat/ipr-journey-consolidation` (base main `dcea807`, 6 commits; NOT merged). **(A)** `/accounts` is
  now the SINGLE canonical broker-account page (WP4 broker journey when the build flag is ON, legacy content
  when OFF); `/broker-accounts` + `/broker-accounts/[id]` **permanently redirect** to `/accounts` + the new
  `/accounts/[id]`; one nav entry; loop-safe (reverses the ADR-0031 AREA-C redirect). **(D/E)** new read-only,
  ownership-scoped `GET /api/strategies/strategies/signal-copy/readiness/` (`_signal_copy_readiness`, reuses the
  EXACT arm gates incl. cohort + single-tenant, so the panel can never over-promise) + `SignalCopyReadiness`
  panel replacing the opaque "Not armed" with a ✓/✕ checklist + one customer-safe next action; the 7-state
  customer account status model + full backend→state map + acceptance journey documented in
  `docs/product/beta-journey-consolidation.md`. **(G)** five arm/toggle refusals that collapsed to a generic
  "try again" now map to their own customer-safe copy. **(I)** removed operator/backend terminology + raw slugs
  from the marketplace + accounts copy. `make check` green (backend **2633**, frontend **96** vitest, parity 42
  routes/49 components, build OK). Independent adversarial review found ONE readiness/arm divergence
  (single-tenant) which was fixed + test-pinned; no HIGH remaining. **Nothing deployed, no flag armed, no order
  path; legacy/Nuno behaviour byte-identical with flags OFF.**

- **2026-08-04 — WP6A Shared-Environment Operational Certification. Non-destructive; DARK; flags OFF. 🟢**
  Certified the engineered broker-connectivity capability BEHAVES CORRECTLY in the shared environment by
  EXECUTING the merged test suite (no destructive testing / no failure injection / no concurrency / no live
  accounts / no flag enablement, per the WP6A boundary): **387 backend tests across 19 modules + 46 frontend
  Operations-UI tests = 433, all OK**; full `make check` green. New `docs/operations/broker-connectivity/`:
  `wp6a-certification.md` (WS A–I record, per-module counts), `wp6a-certification.json` (machine-readable;
  module counts sum-checked), `wp6a-pilot-recommendation.md`. Validation test
  `backend/operational_events/tests_wp6a_certification.py` (10 checks). **Verdict = GO WITH CONDITIONS** for a
  tightly-controlled Internal Pilot (≤5–10 users, demo-only, manual, execution gate MAY stay OFF) — primary
  condition = broker-login HOST certification (first live demo VALIDATE_LOGIN failed at an ACL gap; ADR-0027
  Phase 2 not host-certified) + verified DB backup + operator confirmation of HOST-VERIFIED items. **WP6B
  (multi-tenant isolation / concurrency / load / capacity / failure injection / recovery) remains
  OUTSTANDING — NOT claimed complete.** Does NOT authorise Trusted Beta / arming / invitations.


- **2026-08-04 — WP6 Multi-Tenant Certification PLAN. Planning + governance + tests only. Flags OFF, DARK. 🟢**
  Certification programme **design** (no execution — that needs the disposable environment + Sponsor-gated
  runs; no arming/deploy/CZ/production/live accounts). New `docs/operations/broker-connectivity/wp6-*`: README
  + 12 area docs (environment/isolation/concurrency/execution-safety/health/operational-events/operator-workflow/
  failure-injection/recovery/rollback-rehearsal/capacity/release-recommendation) + machine-readable
  `wp6-test-matrix.json` (every case PLANNED), `wp6-evidence.json`, `wp6-release-gate.json` (GO/GO-WITH-CONDITIONS/
  NO-GO decision matrix, `recommendation=null`). Execution-safety (area D) covers **every exposure-opening
  route** in `execution_entrypoints.json` (15 routes, cross-checked); operator-workflow (area G) covers all
  **17** support-playbook workflows; capacity (area K) is entirely `TO BE MEASURED` (no invented thresholds).
  Validation test `backend/operational_events/tests_wp6_certification.py` (16 checks) enforces area/route/
  workflow/gate completeness, no premature PASS/recommendation, schema validity, no-secrets, DARK invariant.
  ADR-0029/0030/0032 gained a WP6-gate note. `make check` green. **WP6 execution NOT run; nothing armed.**

- **2026-08-04 — WP5.4 Trusted-Beta Operations Readiness & Arming Runbook. Docs + governance only. Flags OFF. 🟢**
  Repository documentation + operational controls + validation tests only — **nothing armed, nothing
  deployed, Customer Zero + production untouched.** New package `docs/operations/broker-connectivity/`:
  README, feature-flags(.md/.json), arming-runbook, rollback-matrix, incident-response, support-playbook,
  monitoring-spec, trusted-beta-readiness, evidence-pack, readiness-checklist.json. Defines the definitive
  6-flag inventory (all default OFF), the only permitted arming order (observe → onboard → converge → enforce
  → invite, execution gate gated on WP6 PASS), rollback for every partial-arming state, SEV-1/2/3 incident
  model, 17 support workflows, monitoring signal specs (all thresholds `TO BE BASELINED DURING WP6`), and the
  WP6 / Trusted-Beta entry-exit + capacity framework. Validation test
  `backend/operational_events/tests_wp54_readiness.py` (17 checks) enforces flag coverage/defaults, checklist
  fields, arming-step rollbacks, partial-state coverage, doc existence, no-secrets, and that WP6 stays
  not-authorised. ADR-0029/0030/0032 amended with the operational arming contract. `make check` green.

- **2026-08-04 — WP1B/WP2 Workstream E — Execution-Safety Closure. Flags OFF, DARK, additive. 🟢**
  The final WP1B/WP2 increment: definitive authoritative-route inventory + refusal-handling parity +
  runtime-lifecycle classification, unblocking release certification. All new enforcement behind
  `BROKER_CONNECTIVITY_EXECUTION_GATE` (+ `_HEALTH_ENABLED`), default OFF, transparent when OFF.
  **Inventory:** `backend/execution/execution_entrypoints.json` classifies every create/dispatch/retry/
  start/resume/recover/activate route (no UNKNOWN, no FIX_REQUIRED) + a **drift CI guard**
  (`tests_execution_entrypoints.py`) that fails on a new un-inventoried `ExecutionJob` creation site or a
  job-type mismatch. **Central fix — `next_job` claim-boundary dispatch gate:** the final-dispatch gate
  lived only in the ingest worker, so a direct host-bridge poller bypassed it; WSE enforces
  `evaluate_dispatch_gate` at the authoritative `next_job` claim boundary (an ineligible exposure-opening
  job is FAILED under the row lock, audited in autocommit, 204) → **no claimer/transport** (ingest worker,
  `mt5_signal_bridge`, `mt5_demo_bridge`, or any future executor) can dispatch an ineligible order.
  **Parity:** h4 scheduler brought to h1/m5 refusal handling (durable `EXECUTION_GATE_REFUSED` re-emit +
  projection, `bar_close_iso`-deduped; h1/m5 now dedup too); demo test-order (`PLACE_TEST_ORDER`, opens
  REAL exposure) now uses the enforcing `require_execution_gate` + `require_not_broker_paused` (durable
  audit + clean 503); promotion `_validate` gained an `is_broker_paused` pre-check (voids the plan → no
  PLANNED-slot leak). **Runtime-start = broker-INDEPENDENT / opens no exposure → DOCUMENTED exempt** (a
  runtime-start gate is deliberately NOT added — would break the CZ RUNNING journey; the authoritative gate
  is `ExecutionJob.save` + dispatch). **Resume-proof hardened** (allowlist + positive control + behavioural
  pause-never-clears + split-string scan; still no automatic caller). **Reason codes** consolidated on the
  `SR_*` canonical set (credential verb → `credential_replaced`; no new codes). **Concurrency** verified
  (deadlock-free in shipped autocommit config; zero reads when OFF; stale resume can't clear a newer
  pause). 21 new WSE tests. ADR-0029 amended. CZ / production UNTOUCHED.

- **2026-08-04 — WP5.2 Operational Event Source Wiring — repository engineering, DARK, additive. 🟢**
  Connected the existing authoritative broker-connectivity emit points to the WP5.1 operational-event
  projection through ONE central `operational_events/broker_projection.py` (owns category/severity/
  customer-visibility/summary/metadata-allow-list/dedup/source). **Projection only** — no new business
  event, no logic moved, no runtime/validation/execution/pause/resume/credential behaviour change; nothing
  reads OperationalEvent. **Safety core:** every projection is `transaction.on_commit(record_event)` at the
  DURABLE emission point — NEVER inline in an authoritative `atomic()` (verified Postgres hazard: a caught
  INSERT error still aborts the surrounding tx). on_commit is discarded on rollback (no phantom) and runs
  immediately in autocommit (durable); each `project_*` early-returns when `OPERATIONS_EVENTS_ENABLED` is
  OFF (zero extra work), wraps registration fail-open, and binds pre-computed scalars. Audit stays
  authoritative — the recorder never writes `core.audit`. **Wired (each at its durable point):** validation
  (`run_broker_validation`), health net-transition + credential-invalidation (`broker_health`), credential
  replacement + disconnect (`broker_connectivity`), pause/resume (`runtime_pause._audit`/`_resume_audit`
  choke points), execution creation refusal (`broker_gate._audit_refusal` + h1/m5 scheduler re-emit —
  mutually exclusive → one event per logical refusal), dispatch refusal (`_audit_dispatch_refusal`),
  broker-gate promotion rejection (`signal_promotion`). DISCONNECTED→ERROR (not inflated to CRITICAL);
  EXECUTION/operator-only; VALIDATION/HEALTH/CREDENTIAL-replaced/CONNECTIVITY/paused/resumed customer-visible.
  **Documented out-of-scope** (no existing durable audit to mirror): h4 scheduler (= WP1B/WP2-E h4 parity),
  PLACE_TEST_ORDER, view-pause-block. 30 new projection tests (per-source + dedup + DARK + rollback-no-
  phantom + autocommit fail-open via TransactionTestCase); source-coupling resume guard kept strict (renamed
  event-type literals, not weakened). ADR-0032 amended. CZ / production UNTOUCHED.

- **2026-08-04 — WP5.1 Operational Event Model — repository engineering, DARK, additive. 🟢**
  Sprint-4 pivot to operational readiness (WP5). Built the authoritative operational-event foundation the
  future dashboards / support tooling / monitoring will consume — **no UI, no scheduler, no notifications,
  no background jobs, no deployment, no source wiring, no runtime/validation/execution change**. New
  `operational_events` Django app (ADR-0032; named to avoid colliding with reliability's admin
  `operations-summary`) behind `OPERATIONS_EVENTS_ENABLED` (default OFF, read-live tolerant parser). As-built:
  `OperationalEvent` model = a query-optimised, NON-SECRET, owner-scoped, **derived/rebuildable projection**
  (a cache per data.md — explicitly NOT a second immutable audit; `core.audit` stays authoritative) with 7
  categories (VALIDATION/HEALTH/EXECUTION/RUNTIME/CREDENTIAL/CONNECTIVITY/SYSTEM), 4 severities
  (INFO/WARNING/ERROR/CRITICAL; `normalize_severity` reconciles upstream WARN/DEBUG), composite indexes, and a
  **partial-unique `dedup_key`** for idempotency. Single **recorder** `record_event` (DARK no-op, fail-open,
  idempotent via get_or_create, secret-safe metadata sanitiser) + `mark_resolved`; **query service**
  (timeline/recent/latest/open/customer_visible/operator_visible/summary — DTOs only, never ORM rows);
  **deterministic hybrid summary** (live authoritative state read READ-ONLY from WP1A/WP3/WP2 + timeline
  aggregates; fail-open); immutable **frozen-dataclass DTOs**; one read-only **owner-scoped API**
  `GET /api/operations/account-events/?account_id=` (IsAuthenticated, IDOR-safe 404, staff bypass, **404 while
  DARK**, returns `{summary, timeline}`; non-staff see customer-visible only). The existing broker emitters are
  NOT wired to record in this packet (documented as the next increment in ADR-0032). 38 focused tests
  (ordering/pagination/summary/severity/visibility/reason-codes/empty/multi-account/ownership/DTO-immutability/
  API/dedup-constraint/DARK-no-op). Footprint = new app + 2 registration lines (INSTALLED_APPS, root urls).
  Customer Zero / production / prod frontend UNTOUCHED.

- **2026-08-03 — Validation-runner task-trigger PERMISSION FIX → TASK_TRIGGER_PASS (credential-free). 🟢**
  BOUNDED engineering + host remediation. Prior packet's DACL run-grant (#259, `0x1200a9` on GvfxValidationRunner) was applied+verified yet the agent STILL could not trigger the runner (`validation_runner_unavailable`, ~0.2s, `LastResult=0x00041303 SCHED_S_TASK_HAS_NOT_RUN`). **Diagnosed on host (read-only first):** ruled out stale COM handle (agent restart — no change) and `RunLevel=Highest` elevation guard (flip Highest↔Limited — no change; both trigger once staging works). **TRUE ROOT CAUSE = handoff-dir ACL.** `TaskLaunchLoginValidator.validate()` stages the sealed request via `handoff.write_request()` BEFORE `task.Run()` (validate_login.py:338→343); the handoff dir `C:\GuvFX\beta\agent-state\validation-handoff` granted **SYSTEM + Administrators only**, and the least-priv `NT SERVICE\GuvFXBetaAgent` is neither → write failed closed → `validation_runner_unavailable` at line 341, trigger never reached (dir was empty, no `_handoff_hmac.key` — agent had NEVER written there). The #259 task-DACL grant was necessary but not sufficient. **FIX (PR #260, branch fix/validation-runner-handoff-acl, commit 030d0b2):** `install_validation_runner.ps1` computes the agent service SID once and grants it `(OI)(CI)(M)` on the handoff dir alongside SYSTEM/Administrators FC, with a read-back assertion; task principal UNCHANGED (SYSTEM/Highest/ServiceAccount — GUI-proven & trigger-proven); 2 comment em-dashes → ASCII (RULE 9). Sealed ciphertext only (agent already holds it in the op payload) → no new plaintext; all other users denied. **HOST-CERT (credential-free, installer re-run from repo, parse-gate OK, NO ad-hoc ACL, NO agent restart):** synthetic garbage-envelope VALIDATE_LOGIN → `TRIGGER_WORKED=True`, runner returned `credential_unsealable` (expected — fails before terminal launch), task ACTUALLY RAN (`LastRunTime=08/03 06:35:48`, `LastResult=0x00000000`); `handoff_residual=0`, `stray_validation_terminal=0`, no `accounts.dat`. Full chain proven: Agent→write_request→win.run_task→GvfxValidationRunner→runner→result→cleanup. **NO real creds, no broker login, no trade.** CZ pid316 alive, agent Running as NT SERVICE\GuvFXBetaAgent, all 9 prod containers Up/healthy — CZ/slots/prod UNTOUCHED. `make check` GREEN. **VERDICT: TASK_TRIGGER_PASS.** NEXT (separately authorised) = the one credentialed VALIDATE_LOGIN (acct#12) through the now-triggerable task-launched runner.


- **2026-08-03 — Final live VALIDATE_LOGIN via task-launched runner → UNAVAILABLE / validation_runner_unavailable (task-trigger PERMISSION gap; NOT credential/GUI). 🟠**
  One credentialed VALIDATE_LOGIN (acct#12) through the deployed task-launch path. Pre-flight clean (CZ RUNNING/13ev/blv=False; acct 1302575/IS6Technologies-Demo/is_demo=True; backup pre-finalvalidate-20260803T055546Z sha 98411df2). **Task-launch VERIFIED credential-free:** agent WinSW env has BETA_AGENT_VALIDATION_TASK_NAME=GvfxValidationRunner → agent builds TaskLaunchLoginValidator (not legacy); runner SYSTEM-task config resolves login_timeout_ms=120000 + terminal_dir + matching handoff dir; baseline 37DA8444; handoff empty. Timeouts aligned (runner 120s / agent read 120s / transport 130s). **RESULT: UNAVAILABLE / validation_runner_unavailable, 0.37s, is_demo=null.** Credential accessed+audited but **the agent could NOT trigger the runner task** (`win.run_task`→False): GvfxValidationRunner LastTaskResult=0x00041303 SCHED_S_TASK_HAS_NOT_RUN, no custom SDDL → default task security grants run-rights to Administrators+SYSTEM but NOT the least-priv NT SERVICE\GuvFXBetaAgent. So the runner NEVER launched → no MT5, no broker contact, no accounts.dat, handoff empty. **This is a DEPLOYMENT task-permission gap, not a code/GUI/credential fault; the GUI fix is unexercised because the task never started.** blv stays False. CLEANUP: baseline 37DA8444 (untouched), monitor/instrumentation removed, THIS packet's 120s WinSW+machine env reverted (task-name+handoff env kept), GvfxValidationRunner task kept, agent healthy. CZ+prod IDENTICAL (Trade 440/378, ExecJob 20991/20973, no drift; no trade/order). VERDICT BROKER_LOGIN_VALIDATION_UNAVAILABLE. **Smallest remediation = grant NT SERVICE\GuvFXBetaAgent Read+Execute (run) on the GvfxValidationRunner task security descriptor — mirror the slot-runtime tasks (GuvFXBetaRuntime-1..4) which the agent already triggers — in install_validation_runner.ps1; then re-run the single credentialed validation.**


- **2026-08-03 — Task-launched validation runner IMPLEMENTED + REVIEWED + CI + MERGED + DEPLOYED + GUI HOST-CERTIFIED (credential-free). 🟢**
  Engineering remediation of the login-validation GUI failure (root cause: MT5 GUI/MDI creation fails when launched IN-PROCESS by the WinSW service; succeeds via a scheduled task). **Impl (PR #258 merged, main bc086d7):** validation_handoff.py (ACL-restricted, HMAC-authenticated, single-use, expiry, auto-delete local handoff — SEALED ciphertext only, no secret via task cmd/args/env/registry/logs); validation_runner.py (task entrypoint: claim→in-process probe (GUI-capable)→envelope-open at point-of-use→secret-safe {ok,reason_code,is_demo}→scrub accounts.dat+logs); validate_login.TaskLaunchLoginValidator (delegates, one-at-a-time) + build_inprocess_handler; agent._build_login_validator delegates when task configured, triggers ONLY via win.run_task (no subprocess in agent.py); config +2 keys; manifest +2 pinned modules; taxonomy validation_runner_unavailable/_timeout→UNAVAILABLE; install_validation_runner.ps1 (single-instance, allow-listed, no-args task + ACL'd handoff). **30 new tests; make check GREEN; CI GREEN; 12-lens adversarial review (fixed cleanup-§6 credential-artefact-removal gap).** **DEPLOY:** agent bundle re-staged (integrity_ok 19 modules, RULE-9 parse-gate PASS, manifest 2026-08-02.2); GvfxValidationRunner task registered (Ready, IgnoreNew, fixed no-args cmd, SYSTEM); handoff dir ACL SYSTEM+Administrators; agent config via WinSW env (task_name+handoff_dir); agent restarted; NEGOTIATE confirms new bundle live (VALIDATE_LOGIN advertised, manifest 2026-08-02.2). **HOST-CERT (credential-free): SYSTEM task (GvfxValidationRunner identity, Session 0) launched the validation terminal → mdi_create_failed=0 + main window created → THE TASK-LAUNCH CONTEXT BUILDS THE MT5 GUI (fix proven on-host).** CLEANUP: validation terminal restored 37DA8444 (no accounts.dat); artefacts removed; handoff empty. CZ UNCHANGED (acct#12 RUNNING, blv=False, 13ev/1VR); Trade/ExecJob +1/+5 = normal live acct#1 production (NOT this deploy — credential-free, no order, no CZ touch). WinSW .bak-preTaskLaunch kept for rollback. NEXT = separately-authorised single credentialed VALIDATE_LOGIN via the deployed task-launched runner.


- **2026-08-02 — GUI-init investigation: ROOT_CAUSE_CONFIRMED = the agent's in-process WinSW-SERVICE execution context (non-interactive service window station), NOT Session 0. 🟢**
  Read-only + credential-free (NO VALIDATE_LOGIN/creds) on disposable copies. Backup pre-guiinvest-20260802T223117Z.sql.gz (sha 596dda77). **Exp A (config/file audit) REFUTES missing-files:** the failing precompiled terminal HAS all CHART01-04.CHR (Profiles\Charts\Default present) — identical to CZ's WORKING slot-2 terminal; golden lacks them (first-run generated). resource-131/MDI = terminal64.exe INTERNAL window templates, not files. **Exp E (discriminating control) is decisive:** the SAME disposable copy, credential-free — **(S0) SYSTEM scheduled task in Session 0 → GUI BUILDS FINE (mdi_create_failed=0, main window `MetaTrader 5 - Netting - EURUSD,H1` present); (INT) Administrator interactive task → GUI fine** — whereas the last packet's **agent WinSW-service in-process launch → MDI create failed.** ⇒ **SESSION 0 REFUTED as the cause** (a Session-0 SYSTEM task creates the GUI). The GUI/MDI failure is specific to MT5 launched **in-process by the WinSW SERVICE (NT SERVICE\GuvFXBetaAgent)** — a non-interactive service window station where MT5 window creation fails. Corroboration: the beta SLOT runtimes are launched via scheduled tasks and have WORKING GUIs (incl. CZ pid316). Agent-identity-via-task test inconclusive (0x1, service-window-station/ACL), doesn't change the finding. **VERDICT ROOT_CAUSE_CONFIRMED** (positive control = same copy builds GUI via SYSTEM/interactive task; correcting the launch context eliminates the MDI errors). **SMALLEST REMEDIATION (no VM, no new session arch): change ADR-0027 to LAUNCH the isolated validation MT5 via the existing task-based runtime-launch mechanism (as slot runtimes are — scheduled task → usable window station), NOT in-process from the WinSW service; then re-run the credentialed validation.** CLEANUP: _expE + tasks + temp removed; original validation terminal UNTOUCHED (fp 37DA8444, no accounts.dat, ACL intact); no stray. CZ+prod IDENTICAL (Trade 430/368, ExecJob 20666/20648, all pids, 8788/8791). No order/trade/credential/secret-print.


- **2026-08-02 — Broker login timeout LOCALISED = FAILED_TERMINAL_UI (Session-0 MT5 GUI/MDI creation failure, directly journalled). Verdict UNAVAILABLE. 🟠→🟢(localised).**
  One instrumented credentialed VALIDATE_LOGIN (acct#12 IS6Technologies-Demo/***575) via the ADR-0027 path, precompiled baseline (fp 37DA8444) + agent 120s (WinSW env, reverted after) + live SYSTEM Session-0 monitor + shared-read journal capture. Backup pre-locattempt-20260802T221407Z.sql.gz (sha bff5d4bf). **RESULT: UNAVAILABLE / login_timeout, 130.24s, is_demo=null** (same outcome, now EXPLAINED). **EVIDENCE (secret-safe): the login got FAR** — monitor t=4.1s: validation terminal launched (pid5696 Session-0), **IPC pipe MT5.Terminal.B609FC22 CREATED**, **accounts.dat written** (4635B), **broker TCP ESTABLISHED 194.164.179.28:443**. **Journal (25 lines, all within ~1s of start) is decisive:** `MetaTrader 5 build 6073 started` → `Window MDI unhook/create failed` → `Document create frame from resource 131 failed` → `create new frame CHART01-04.CHR failed` → **STOPS** (no connect/authoriz/login line ever). ⇒ **the MT5 terminal cannot create its GUI (MDI chart windows) in the agent's Session 0 (no interactive desktop); it never reaches a functional logged-in state, so initialize() times out.** STAGE-LOCALISATION VERDICT = **FAILED_TERMINAL_UI**. Last proven stages: launch✓ IPC-pipe✓ accounts.dat/server✓ broker-TCP-established✓; first failing = **UI/MDI initialization** (Session-0); login authorization + account_info never reached. **This DIRECTLY EVIDENCES the Session-0 GUI limitation (upgrades prior 'indicated' to journalled fact); credential validity remains INDETERMINATE (never authorised).** blv stays durably False (probe doesn't persist). accounts.dat credential artefact written → cleanup REMOVED it. CLEANUP: stray pid5696 killed; terminal restored to 37DA8444 (accounts.dat gone); agent env reverted+restarted to found 30s; _loc/monitor/task/temp removed. CZ+prod IDENTICAL (Trade 430/368, ExecJob 20666/20648, all pids, 8788/8791, NEGOTIATE VALIDATE_LOGIN advertised). No order/trade/secret-print. Next (smallest remediation) = run the validation MT5 in an INTERACTIVE session (Option F dedicated VM or interactive host session) where GUI/MDI initialises, then re-run the same validation.


- **2026-08-02 — First live credentialed VALIDATE_LOGIN reattempt (precompiled baseline + 120s): BROKER_LOGIN_VALIDATION_UNAVAILABLE / login_timeout. 🟠**
  Authorised RED single live VALIDATE_LOGIN via the deployed ADR-0027 path against Customer Zero's stored encrypted demo credential (acct#12 IS6Technologies-Demo/***575). Never saw/decrypted/printed the password/ciphertext/keys. Pre-flight clean (CZ acct#12 RUNNING/13ev/1VR blv=False/no active jobs; account non-secret verified: number 1302575, is_demo=True, password_enc present, plaintext empty, resolver→IS6Technologies-Demo; backend pubkey-only/no privkey; keyring lives in guvfx-beta-provisioner). **Fresh verified PG backup** pre-firstlogin-reattempt-20260802T214758Z.sql.gz (5245626B, sha 5e11ae10…, gzip OK). **Precompiled validation baseline** built in place (dismiss wizard→finish 129s recompile→stop→strip logs), fp 37DA8444, 131 .ex5, NO accounts.dat, agent Modify ACL intact, restore copy at _precompiled. **Agent 120s** via WinSW `<env>` BETA_AGENT_LOGIN_TIMEOUT_MS=120000 + Restart-Service (clean; CZ pid316 unchanged); NEGOTIATE confirmed VALIDATE_LOGIN advertised. **Invocation** = BrokerLoginValidator().validate(acct12) inside guvfx-backend (has code+pubkey+Fernet) with keyring/base_url injected from provisioner via never-echoed shell vars + BETA_AGENT_OP_TIMEOUTS={"VALIDATE_LOGIN":130}. **RESULT: UNAVAILABLE / login_timeout, retryable, is_demo=null, server=IS6Technologies-Demo, login_masked=***575, DURATION 130.22s** (ran the full 120s → 120s config took effect). Credential accessed+audited (CREDENTIAL_ACCESSED acct12) + sealed + sent, but the MT5 login DID NOT COMPLETE in 120s → **credentials NEVER validated (no broker accept/reject)**. Confounds eliminated: recompile (precompiled) + 30s→120s timeout; login still times out ⇒ remaining candidate = the agent's Session-0 in-process MT5 execution context (INDICATED, not proven — per evidence boundary I do NOT claim MT5 IPC requires a login). **PERSISTENCE:** blv stays durably False (probe does not persist; correct); the attempt WROTE a credential artefact config\accounts.dat which cleanup REMOVED. **CLEANUP:** stray Session-0 validation terminal (pid14992) path-verified-killed; terminal restored to precompiled baseline fp 37DA8444 (accounts.dat gone); agent WinSW env reverted + restarted to found 30s (CZ unchanged); _rib/_orig585/temp/tasks removed (_precompiled kept). **CZ + prod IDENTICAL** (RUNNING, 13ev/1VR blv=False, Trade 430/368, ExecJob 20666/20648, all pids alive, 8788/8791 up); no order/trade. VERDICT **BROKER_LOGIN_VALIDATION_UNAVAILABLE**. Next = smallest platform remediation: localise where the 120s login is spent (IPC-establish vs server-connect vs authorize vs wizard) via a journal-instrumented single credentialed attempt.


- **2026-08-02 — Run-in validation baseline: RUN_IN_BASELINE_FAIL. Recompile IS eliminable; the first-run wizard is NOT (intrinsic to an account-free MT5). 🟡**
  Authorised bounded credential-free experiment on COPIES of the validation terminal (original `terminal` never touched; NO login/creds/server; NO CZ/prod/bridge/golden change). Pre-flight clean (orig fp D29C2E7E; CZ acct#12 RUNNING/13ev/1VR blv=False/no active jobs; Trade≤430; ExecJob 20666). **Phases:** copy→run-in(dismiss "Open an Account" via WM_CLOSE, no account)→let ~90–130s recompile finish→graceful close→classify delta→strip logs→fingerprint→fresh-copy launch→restore. **RESULTS: (1) RECOMPILE ELIMINATED** — a fresh copy of the run-in baseline launches with **+1 file only** (just the log), **no MQL5 re-extraction, no recompilation**, main window at **~5–7s** (vs ~90–130s clean first-run). **(2) WIZARD NOT ELIMINABLE** — the "Open an Account" modal REAPPEARS on every fresh launch even after a GRACEFUL state-saving exit; `terminal.ini` carries no suppression key. It is intrinsic to an account-free terminal (dismissable at runtime via WM_CLOSE, not pre-bakeable). **(3) NON-DETERMINISTIC bake-to-bake** — two independent run-ins gave different fingerprints (91E45689 vs C455C93B); copy-deterministic but not reproducible-from-scratch (embedded timestamps/caches vary). Delta classification (636 added): 131 .ex5 (compiled), 396 .mq5/.mqh + 85 other = standard MetaQuotes MQL5 library, 8 .hcc market-data, 9 Bases caches, 7 Config (agents/dnsperf/servers + 4 .ini), **0 logs, 0 credential artefacts (NO accounts.dat)**. NOTE (corrects prior claim): `dnsperf.dat` WAS created credential-free this run → it is a DNS/server-list cache, NOT proof of login (Sponsor was right to flag this). Broker-login requirement remains UNPROVEN and is NOT claimed. **VERDICT: RUN_IN_BASELINE_FAIL** (wizard not absent + non-reproducible). Original terminal restored/untouched (585, fp D29C2E7E, ACL unchanged); _rib + all tasks/scripts removed; CZ + prod IDENTICAL (Trade/ExecJob unchanged); no trade/credential/login.


- **2026-08-02 — Wizard dismissal + credential-free IPC: POSITIVE_CONTROL_NOT_OBTAINED. Wizard is necessary-not-sufficient; MT5 IPC needs a broker connection. 🟢**
  Authorised bounded credential-free experiment on the ISOLATED validation terminal (no login/creds/server; NO CZ/prod/bridge/golden change). Pre-flight clean (CZ acct#12 RUNNING/13ev/1VR blv=False/no active jobs, Trade≤430, ExecJob≤20663, val fp D29C2E7E). **Dismissed the first-run "Open an Account" modal via `WM_CLOSE`** (pure Close — NO account/creds/server; `accounts.dat` never created). Result: modal gone, main window present, **new pipe `MT5.Terminal.B609FC22…` created** (wizard WAS blocking pipe creation). BUT credential-free `initialize(path,portable)` STILL `-10005`: (v1) attach during recompile → fail; **(v2) past-wizard + fully recompiled (1210 files) + pipe present, 3 attach attempts t=160/187/214s → all -10005**; (v3) package-launch + background dismisser + 110s timeout → -10005. **Filesystem delta (run-in vs 585 baseline): +625 files (131 .ex5, Bases/, run-in Config/, logs), 1 changed (servers.dat), NO accounts.dat, and crucially NO `dnsperf.dat`** — CZ HAS dnsperf.dat (created only on broker-server CONNECT); my offline terminal never made it. ⟹ **MT5 Python-IPC readiness requires a broker-server connection (login), not merely clearing the wizard; a purely credential-free positive control is unobtainable.** **VERDICT: POSITIVE_CONTROL_NOT_OBTAINED.** **Architecture consequence:** ADR-0027 (credentialed `initialize(login,password,server)`) is the CORRECT mechanism (matches the working bridge→logged-in-IS6 pattern). NEW actionable insight: the earlier live `login_timeout` was likely the **~90s first-run recompile** vs the probe's 30s login timeout — fix = re-bake golden as "RUN-IN" (past-wizard + 131 .ex5 precompiled, NO accounts.dat/dnsperf) so fresh copies start fast, and/or raise login timeout. Session architecture stays PAUSED. CLEANUP: validation terminal restored EXACT (585, fp D29C2E7E matches, ACL unchanged); tasks/_probe/temp removed; CZ+prod IDENTICAL to pre-flight (Trade/ExecJob unchanged); no trade/credential/login.


- **2026-08-02 — MT5 Python-IPC positive-control investigation: ROOT CAUSE = first-run "Open an Account" modal on the pristine golden terminal. 🟢 (session/co-tenancy conclusions WITHDRAWN).**
  Bounded credential-free investigation (read-only + isolated validation terminal only; NO login/creds/server/VALIDATE_LOGIN/CZ/bridge/order). Pre-flight clean (CZ acct#12 RUNNING, 13 ev/1 VR blv=False/no active jobs, Trade≤430, ExecJob≤20663; validation terminal 585 files fp D29C2E7E). **Experiment (pre-launch terminal `/portable`, observe, then 6 bounded attach attempts 15→120s):** ALL `-10005`. **Window enumeration caught the blocker: a VISIBLE persistent modal `#32770 "Open an Account"`** over the main window the whole 120s — the fresh credential-free golden terminal launches into MT5's first-run account wizard and never reaches IPC-ready. Journal confirms: build 6073 started, 91s recompile, then NO network/connect/login/IPC line ever. **Named-pipe enum decisive:** Python IPC = per-instance pipe `MT5.Terminal.<64hex>` created only after ready-state → pristine terminal (stuck on wizard) never creates it → `initialize()` times out. **H-results:** H1 sequencing REJECTED (pre-launch+wait+repeat didn't help — wizard persists); **H2 first-run modal SUPPORTED (direct evidence)**; H3 build-mismatch REJECTED (6073 starts fine); H4 co-tenancy REJECTED (pipes per-instance, IS6+CZ coexist); **H5 22346 MCP INCIDENTAL/REJECTED** (bridge does Python IPC vs IS6 build-5833 which has NO 22346; IS6/bridge hold 0 loopback conns; 22346=AI-assistant HTTP held only by CZ); H6 session — the SESSION-0/4/1 conclusions are WITHDRAWN (wizard blocks in every session). CZ (credential-free, no accounts.dat) IS ready because it was RUN-IN past the wizard (has dnsperf.dat + rich terminal.ini). **VERDICT: POSITIVE_CONTROL_NOT_OBTAINED** (pristine terminal wizard-blocked) — but blocker + mechanism now known. **Smallest next step (needs separate authorisation per the prompt rule): dismiss the "Open an Account" wizard ONCE on the isolated validation terminal (no account/creds/server) to reach run-in state (like CZ), then re-run credential-free `initialize()` → expect True + non-null terminal_info = the RULE-11 positive control; then re-bake golden as run-in.** CLEANUP: validation terminal restored to EXACT baseline (585, fp D29C2E7E MATCHES, ACL unchanged); tasks/_probe/temp scripts removed. CZ + prod IDENTICAL to pre-flight (all pids alive, 8788/8791 up, Trade/ExecJob unchanged). No trade/credential/login.


- **2026-08-02 — Session-4 (guvfx-rdp) validation-host experiment: FAIL, but host-wide (not Session-4-specific). 🟡 RULE-11.**
  Single bounded empirical experiment (read-only + credential-free MT5 IPC only; NO broker login/VALIDATE_LOGIN/CZ/bridge touch). Ran the identical credential-free probe
  (agent-venv `MetaTrader5 5.0.6090` + isolated validation terminal build 6073, `initialize(path,portable=True,timeout)` — no creds) **in Session 4** (session_id=4 proven) →
  `initialize=False, (-10005 IPC timeout)`. **RULE-11 positive control:** SAME probe in **active Session 1** (where the prod bridge does MT5 IPC right now) → **also** `-10005`.
  ⇒ failure is NOT Session-4-specific. Terminal journal: its local MCP listener could not bind `127.0.0.1:22346` (10048 in-use); owner = **Customer Zero PID 316** (golden-derived, Session 0).
  Prod bridge works via older IS6 build-5833 mechanism (no loopback port). **No positive control obtainable** without stopping CZ (out of scope) ⇒ per RULE-11 no per-session verdict is authoritative;
  Session-4 standalone suitability UNPROVEN (confounded by CZ co-tenancy). Strongly indicates the earlier "SESSION0_IPC_LIMITATION_CONFIRMED" was the same co-tenancy confound (inference, not re-proven).
  **Cleanup:** all launched validation terminals path-verified-killed; validation terminal restored to exact 585-file golden baseline (ACL unchanged); tasks + `_probe` scaffolding removed.
  **All 6 prod processes ALIVE & unchanged** (bridge 14604, IS6 4336/8748, CZ 316, agents 10768/6656); 8788/8791 listening. No trade, no credential, no order. Smallest next step: obtain ONE probe positive
  (golden terminal with no other golden terminal co-resident) before trusting any session verdict.


- **2026-08-02 — Option F selected; drafted the governed provisioning packet (credential-free). 🟢**
  Sponsor selected **Option F (dedicated Windows validation VM)**; do NOT repurpose guvfx-rdp or use either
  Administrator session. Authored `docs/PACKET_VALIDATION_ENV_PROVISIONING.md` — the DRAFT governed packet for
  *Customer Zero – Dedicated Validation Environment Provisioning and Interactive IPC Proof*: min VM spec
  (2 vCPU/4 GB/60 GB, Win11 Pro or Server, **no RDS/CALs — single console session**), Tailscale node + ACL'd
  worker port (:8792), low-priv `guvfx_validation` + auto-logon interactive session + startup task, clean
  Golden-copy isolated terminal, `validation_worker.py` (reuses envelope/probe/isolation/HMAC), **worker owns
  the envelope private key on the VM** (backend seal-only; Session-0 agent removed from the credential path),
  separate backend↔worker HMAC scope, no-trade surface, cleanup-to-baseline, monitoring, reboot recovery,
  rollback + Session-0 decommission, **cost ~US$20–45/mo**. Execution = P0 provision → P1 credential-free MT5
  IPC proof → P2 worker + synthetic sealed-payload + exact baseline restore → P3 reboot recovery → **STOP**
  (first live broker validation separately authorised). Credential-free; no host mutation this turn; CZ/prod
  unchanged; repo/CI clean (#219/#58 open).


- **2026-08-02 — Interactive-session architecture reassessment (read-only): dedicated-session path BLOCKED by concurrent-session limit; recommend a dedicated validation environment. 🟠**
  Sponsor created `guvfx_validation` (enabled, Remote Desktop Users) but Windows refused a 3rd interactive
  session — **"too many users signed in."** Evidence: **Windows Server 2025 Datacenter, RDS role NOT
  installed → 2 concurrent admin sessions**; Session 1 (console Admin) + Session 3 (RDP Admin) + Session 4
  (guvfx-rdp RDP disc) already at the cap, so a dedicated `guvfx_validation` RDP session cannot be added
  without disconnecting a session (forbidden) or RDS licensing (forbidden). **Options re-scored:** A
  (dedicated session) BLOCKED; B/E (worker in Session 1/3, which run production MT5) UNSAFE — the MetaTrader5
  package's "connect to a running terminal" behaviour risks the validation init grabbing/breaking the LIVE
  bridge's IS6 connection (pid 14604/8748, Session 1), and it **cannot be tested without risking production**;
  C (agent session-broker) BLOCKED — the agent runs as `NT SERVICE\GuvFXBetaAgent` (virtual account, no
  SeTcbPrivilege for WTSQueryUserToken/CreateProcessAsUser); G rejected. **Key facts:** Session 4 (guvfx-rdp,
  disconnected) is the ONLY existing interactive session that is **MT5-free**; the bridge starts via the
  `GuvFX_SignalBridge` scheduled task in the Admin console session. **Recommendation = Option F: a dedicated
  low-cost Windows validation host/VM** (own interactive session, own isolated terminal + worker + envelope
  key, connects to the same demo broker) — the only option that removes the session limit, the MT5
  coexistence risk AND all production blast radius, and doubles as the SAFE env to prove interactive IPC +
  coexistence without touching the live bridge. No-procurement fallback = repurpose Session 4 (governance +
  guvfx-rdp identity + disconnected-session IPC caveats). **Genuine Sponsor decision = procurement.**
  Read-only only; no host mutation, no credential, CZ/prod/validation-terminal unchanged; guvfx_validation
  left as-is (not deleted). Next = dedicated validation environment provisioning + credential-free interactive-IPC proof.


- **2026-08-02 — Session-architecture investigation: `SESSION0_IPC_LIMITATION_CONFIRMED` (read-only, no credential). 🟢**
  Root cause of the login_timeout is proven, without any broker login. **Session-0 synthetic** MT5
  `initialize(portable=True)` (as `NT SERVICE\GuvFXBetaAgent`, no login) = `false, (-10005 IPC timeout)`
  (4th confirmation). **Interactive-session natural experiment:** the PRODUCTION bridge
  `mt5_signal_bridge.py` (pid 14604) runs in **interactive Session 1** as Administrator and drives MT5 (IS6
  terminal pid 8748, Session 1) live/daily — same machine, same MetaTrader5 package, differing ONLY in
  session. → MetaTrader5 Python IPC requires an interactive desktop/window-station; the Session-0 service
  cannot establish it. Sessions: 1=console/Admin autologon, 3=RDP/Admin, 4=guvfx-rdp(disconnected,no MT5),
  0=services. I did **not** launch a synthetic MT5 in the live bridge's Session 1 (concurrent-connection
  risk to live production returned to Sponsor, not tested). **Recommended design = Option A: dedicated
  low-priv validation identity + auto-logon interactive session + isolated validation terminal + a
  validation worker that holds the envelope private key and runs the probe; the Session-0 agent relays the
  SEALED envelope over a local authenticated channel (never decrypts).** Rejected: B/E (reuse Nuno's
  session/bridge — production risk), D (separate host — disproportionate for Trusted Beta now). Validation
  terminal restored to exact clean baseline (585==golden, no accounts.dat); CZ pid316 + live bridge
  unaffected; provisioner DARK; credentials still untested. Next = Interactive Broker Validation Worker
  Implementation (Phase 1A interactive-IPC proof first).


- **2026-08-02 — Writable validation terminal granted; VALIDATE_LOGIN retry → FAIL again `login_timeout`; ROOT CAUSE now isolated = MT5 Python IPC does not work in Session 0. 🟠**
  Backup `pre-writableacl-20260802T165940Z.sql.gz` (sha256 `a0d404c1…`). Granted **`NT SERVICE\GuvFXBetaAgent:
  (OI)(CI)(M)` on the validation-terminal subtree ONLY** (read-back M+RX; no Full/ChangePermissions/
  TakeOwnership; original ACL saved). **Service-identity probe (as `GuvFXBetaAgent`): `write_inside=OK`,
  `write_golden=DENIED`, isolation code rejects golden/slot2/`..`** — but **MT5 smoke-start FAILED
  `mt5_smoke_init=false, last_error=(-10005, 'IPC timeout')`** even with write. (`write_slot2=ALLOWED` is the
  agent's PRE-EXISTING slot-manager permission — it owns slot2's terminal — NOT granted here; the primitive's
  code independently rejects slot paths.) Restored terminal to clean baseline (585 files == golden). **Final
  single VALIDATE_LOGIN retry (30s, clean, writable): `UNAVAILABLE / login_timeout` again (34.97s,
  is_demo=None).** **ROOT CAUSE ISOLATED: MetaTrader5 Python IPC (`initialize`) does not establish when the
  agent service launches the terminal in Session 0 (services session) — IPC timeout at both the 15s smoke and
  the 30s probe.** The write-ACL was NECESSARY (prior RX-only failed at MT5's data writes) but NOT sufficient;
  the deeper blocker is Session-0 IPC (matches known Session-0 MT5 GUI/desktop limitations). Credentials STILL
  untested (no authentication attempted — IPC never came up). Stray probe terminals (pids 13668/7244) killed;
  **terminal restored to exact clean baseline (585, no accounts.dat, no logs)**; M ACL retained for the
  investigation. **Customer Zero UNCHANGED** (RUNNING, updated 06:18:55, blv False, events 13/VR 1/jobs 2, pid
  316 sess0 started 06:18:54, slot 2 gen 5); watermarks unchanged (trade_max 430, 0 exec); provisioner DARK;
  prod IS6 4336/8748 alive. **VERDICT: BROKER_LOGIN_VALIDATION_FAIL (platform: Session-0 MT5 IPC).**
  **Finding for Failure Investigation:** run the isolated MT5 login probe in an INTERACTIVE session (e.g.
  Session 1 Admin autologon) or connect to a pre-launched interactive validation terminal (as the production
  bridge does) — the agent launching MT5 in Session 0 cannot establish the Python IPC. Next = Broker Login
  Failure Investigation.

- **2026-08-02 — Validation-terminal ACL remediated + service-identity certified; VALIDATE_LOGIN retry → FAIL `login_timeout` (RX-only denies MT5 portable writes). 🟠**
  Backup `pre-aclremediation-20260802T164759Z.sql.gz` (sha256 `af75b024…`). Granted **minimum
  `NT SERVICE\GuvFXBetaAgent:(OI)(CI)(RX)`** on `C:\GuvFX\beta\validation` (original ACL saved to
  `validation_acl_backup.txt`, restorable via `icacls /restore`; read-back confirms RX only, no
  write/modify/delete/full). **Service-identity effective probe (ran AS `GuvFXBetaAgent` via a temp
  scheduled task):** `isfile_exe=true`, `read_exe=OK`, **`write=DENIED`**, `iso_accept=OK`, negative
  controls reject golden/slot2/`..`/missing → `SERVICE_IDENTITY_VALIDATION_TERMINAL_ACCESS_PASS` (closes the
  earlier RULE-11 admin-only gap). Terminal re-certified clean (no accounts.dat, 0 EAs). **Single
  VALIDATE_LOGIN retry: now PASSES the isolation gate and REACHES the MT5 probe (35.19s) → `UNAVAILABLE /
  login_timeout`, retryable, is_demo=None.** **Root cause (read-only confirmed): MT5 in portable mode
  (`portable=True`) must write its data dir; the RX-only ACL denies write, so MT5 launched (stray pid 6684)
  but wrote NOTHING (no accounts.dat, no logs\, 0 files) → login hung → 30s timeout.** Platform failure, NOT
  a credential result; credentials still untested. Stray pid 6684 (path-verified validation terminal)
  terminated; RX ACL left in place (correct/minimal-read); **Customer Zero UNCHANGED** (RUNNING, updated
  06:18:55, blv False, events 13/VR 1/jobs 2, pid 316, slot 2 gen 5); watermarks unchanged (trade_max 430,
  0 exec); provisioner DARK; no order/trade/lifecycle. **VERDICT: BROKER_LOGIN_VALIDATION_FAIL (platform).**
  **Finding for Failure Investigation:** a FUNCTIONING probe needs the agent service account to have WRITE
  to the MT5 data area (config/logs/bases) — the packet's RX-only minimum is insufficient for portable MT5.
  Options: grant Modify on the isolated validation terminal (still disjoint from golden/slot/prod), or a
  per-run writable copy, or redirect MT5 data. Next = Broker Login Failure Investigation.

- **2026-08-02 — First live VALIDATE_LOGIN → FAIL (fail-closed at the isolation gate; RULE-11 service-account ACL gap). 🟠**
  Executed exactly ONE live VALIDATE_LOGIN against Customer Zero's stored demo credentials via the production
  code path (`BrokerLoginValidator.validate`; agent HMAC keyring moved container-to-container, never through
  logs; injected 90s transport). Backup `pre-firstlogin-20260802T162842Z.sql.gz` (sha256 `3d014595…`).
  **Outcome: `UNAVAILABLE / isolation_check_failed`, retryable, is_demo=None, 0.19s** — the agent failed
  CLOSED at `assert_isolated_validation_terminal` **before any MT5 login**. **Root cause (read-only
  confirmed):** the validation terminal `C:\GuvFX\beta\validation` was created by robocopy (as
  administrator) with default ACLs granting only `NT AUTHORITY\SYSTEM` + `BUILTIN\Administrators`; the agent
  runs as **`NT SERVICE\GuvFXBetaAgent`**, which is **absent** from that ACL (whereas `C:\GuvFX\beta\slots`
  *includes* it), so `os.path.isfile(terminal64.exe)` returns False under the service identity →
  `validation_terminal_missing` → `isolation_check_failed`. As administrator the check passes — a **RULE-11
  gap: host certification proved isolation under `administrator`, never under the service identity that
  actually runs the probe.** This is a PLATFORM/ACL failure, NOT a credential result; credentials were never
  tested. **Customer Zero UNCHANGED** (state RUNNING, updated `06:18:55`, blv False, events 13, VR 1, jobs 2,
  0 queued/running); **provisioner DARK**; no MT5 login, no order, no trade, no lifecycle op; validation
  terminal still clean (no accounts.dat — login never happened); temp keyring files removed (return to DARK).
  **VERDICT: BROKER_LOGIN_VALIDATION_FAIL.** Not fixed / not retried (out of scope). Fix belongs to the
  Failure Investigation packet: grant `NT SERVICE\GuvFXBetaAgent` read+execute on the validation terminal
  (the ADR-0016 intrinsic-ACL / B3P-2 slot-grant pattern), then re-run the single validation.

- **2026-08-02 — Broker Login Validation Primitive: HOST CERTIFICATION COMPLETE — fully deployed & production-ready (DARK). 🟢**
  Completes the deploy started in the entry below. **Agent host (`WIN-RD8VDS93DK7`):** deployed the `8fa3748`
  bundle to `C:\GuvFX\beta\agent` (backup `agent.bak-preLoginPrimitive`), **on-host integrity_ok=True**,
  `manifest_version 2026-08-02.1`; installed deps in the agent venv (**cryptography 50.0.0, MetaTrader5
  5.0.6090**); **RULE-9 parse gate 0 failures**. **Isolated validation terminal** `C:\GuvFX\beta\validation\
  terminal` created from the CLEAN golden (no `accounts.dat`); **ISOLATION_OK** via the deployed ADR-0027
  code with negative controls (rejects golden + slot 2 → `validation_terminal_not_isolated`). **Envelope
  keys** (`key_id beta-cred-v1`): X25519 pair generated **on-host**, private key written to the host secret
  store (machine env via `winreg`) — **never printed / never left the host**; public key installed on the
  backend (`beta.env`, `BROKER_CRED_ENC_PUBKEYS`+`KEY_ID`). Agent restarted (WinSW service mechanism), clean
  start, `:8791` pid 6656; **AGENT_CAN_DECRYPT=True** (synthetic non-credential round-trip); **BACKEND_CANNOT_
  DECRYPT=True** (`backend_has_private_keys=False`, seals but cannot open). **NEGOTIATE ok** → advertises
  `VALIDATE_LOGIN`; **replay → `nonce_replayed`**; HMAC channel unchanged; old-image provisioner ↔ new agent
  backward-compatible. **Customer Zero pid 316 unchanged** (Session 0); prod IS6 terminals 4336/8748 healthy;
  **provisioner DARK** (`BETA_RUNTIMES_ENABLED=0`); `PROVISIONING_REQUIRE_BROKER_LOGIN` unset; prod API 200.
  **No broker login performed, VALIDATE_LOGIN never invoked, no order, no strategy, CZ untouched.** Backup
  `pre-hostcert-20260802T154902Z.sql.gz` (sha256 `d164b0a6…`). Governance reconciled: workstream branches
  deleted, PRs #254/#255/#257 merged + #256 closed, ADR-0026/0027 on main, CI green. **Least-privilege
  note:** the envelope private key + the HMAC keyring are machine-scoped env vars — recommend future move to
  a service-scoped secret store. Next = First Live Broker Login Validation (separately gated).

- **2026-08-02 — Broker Login Validation Primitive: BACKEND deployed to production DARK; host certification STOPPED at the envelope-keypair + clean-MT5 boundary. 🟠 (SUPERSEDED by the entry above — host certification now complete.)**
  Controlled deploy of the ADR-0027 primitive (source `8fa3748`). **Backend half DONE + verified, fully
  reversible.** Verified backup `pre-loginprimitive-deploy-20260802T153047Z.sql.gz` (sha256 `8ae1b131…`,
  gzip-OK); rollback tag `guvfx-prod-guvfx-backend:rollback-preLoginPrimitive` → prior `160e3bc6`.
  `BUILD_TREE_PARITY_PASS_8FA3748` (649 `*.py` byte-identical, 0 deltas); new image **`cf8e3b1801fd`**
  (throwaway-verified: `VALIDATE_LOGIN` in `SUPPORTED_OPERATIONS`, seal-only guard present, no
  `unseal_as_sender`, no `BROKER_CRED_ENC_*` baked). Recreated **only** `guvfx-backend` (`--no-deps`,
  migration-free); post-verify: running `cf8e3b18`, `VALIDATE_LOGIN` advertised, **backend cannot decrypt**
  (`backend_has_private_keys=False`, `backend_enc_configured=False`, no envelope key in env), `migrate
  --check` 0, system-check clean, public API 200. **Provisioner UNTOUCHED** (`160e3bc6`, DARK
  `BETA_RUNTIMES_ENABLED=0`) — it is a standalone (non-compose) container whose config lives only
  in-container, so its recreate needs its secret-config source (deferred). **Customer Zero pid 316 ALIVE
  unchanged** (Session 0); prod IS6 terminals 4336/8748 healthy; `GuvFXBetaAgent` :8791 (pid 13228)
  Running; all containers healthy. **STOPPED before** the Windows-host + agent-key steps: (1) the envelope
  **private key** (#13) is a customer-credential decryption secret — Sponsor-inserted, never handled by me;
  (2) the isolated **validation terminal** (#14) needs a CLEAN MT5 source (RULE-10, never a used/production
  terminal) that I do not hold; (3) the agent-bundle + provisioner restart is a live management-plane
  mutation awaiting explicit go. `PRODUCTION_UNAFFECTED`. Security finding (pre-existing, redacted): prod
  `docker-compose.yml` inlines secrets in `environment:` — recommend migration to a secret store + rotation.

- **2026-08-02 — Repository hygiene & governance closure. 🟢**
  Read-only inspection + governance reconciliation, no implementation. **main clean** (@ `c2da273`,
  0 ahead/0 behind origin); no stale background jobs (no `manage.py test` / `make check` / `gh` watchers /
  orphaned loops running); all recent CI `completed/success`. The reported **"main +77 -0"** was the two
  untracked backlog docs (42+35 = 77 added lines, 0 tracked-file changes) — recorded in a prior packet,
  now committed here. **PR reconciliation:** **#255 MERGED** (ADR-0026 broker-connectivity capability —
  the accepted governance baseline for the capability; clean, additive, adds only
  `docs/ADRs/0026-…md`); **#256 CLOSED** (ADR-0027 design — superseded by merged #257, which carries
  ADR-0027 with a §9 As-built on main); **#219 kept OPEN** (Hosted-MVP Phases 0-1 baseline — stale +
  CONFLICTING, has unique docs but would regress live handoff docs → flagged for a PM rebase-or-close
  decision); **#58 kept OPEN** (Blueprint-06 PROPOSED live↔packet reconciliation — a genuine pending
  governance proposal for the deferred E3 live-execution gate). **REPOSITORY_HEALTH_PASS.** No production /
  Customer Zero / provisioner / broker / Windows-agent / runtime / slot / strategy change.

- **2026-08-02 — Broker-login validation primitive MERGED to main (ADR-0027 Phase 1, engineering-only). 🟢**
  PR **#257** merged (`main` `bffba3b`→`3f58e56`, merge `8fa3748`). The single non-destructive,
  runtime-independent broker-login validation mechanism: backend **envelope-encrypts** the customer's MT5
  password to the agent's public key (backend can encrypt, **cannot** decrypt — ephemeral-static ECIES,
  X25519+HKDF-SHA256+AES-256-GCM, AAD binds op/runtime/correlation/nonce, keys a distinct scope from the
  HMAC keyring); the agent opens it at point of use and probes login against a **dedicated ISOLATED
  validation terminal** (contained-under-dedicated-root AND disjoint from every slot/golden/accounts/
  beta_root; rejects `..` traversal + bare-drive root; single-flight lock; **always shutdown()**; NO
  order/symbol API). New signed protocol op `VALIDATE_LOGIN` (credential bound to the signature via a signed
  `payload_digest`; lifecycle ops sign a byte-identical body — backward compatible); `mgmt_protocol.py` +
  `mgmt_agent_core.py` mirrored byte-identical; `manifest.json` regenerated (17 modules). Single backend
  entry `BrokerLoginValidator.validate(account)` → secret-safe `ValidationOutcome`
  (HEALTHY/NEEDS_ATTENTION/UNAVAILABLE); **backend seal-only invariant code-enforced**. Tests: envelope (9)
  + validator (12) + agent handler/isolation/taxonomy/no-leak/parity/wiring (40); full `make check` green;
  3-agent adversarial review (protocol clean; all crypto/isolation MED-and-lower findings fixed). **Opt-in
  & fail-closed** (absent a configured isolated terminal + envelope key → `validation_unconfigured`).
  **NOT deployed; no live login; no host/key/Customer-Zero change; `PROVISIONING_REQUIRE_BROKER_LOGIN`
  OFF.** Host staging, `mt5.last_error()`→reason calibration (RULE-11), and the `cryptography`+`MetaTrader5`
  host deps (RULE-9 parse-gated install) are deferred to host certification. Next = Broker Login Validation
  Primitive Production Deployment (separately gated).

- **2026-08-02 — PR #254 broker-server resolver DEPLOYED to production (DARK, no broker login). 🟢**
  Controlled deploy of the ADR-0025 fix while Customer Zero stayed broker-independent RUNNING. Backup
  `pre-pr254-deploy-20260802T085724Z.sql.gz` (sha256 `7a304ed8…`); rollback tag `rollback-prePR254-…` →
  prior `4c975abf`. Source synced from a pristine `3fa48bd` worktree; **BUILD_TREE_PARITY_PASS_3FA48BD**
  (636 `*.py`, aggregate `368e1eaf…`, byte-identical, 0 deletions). New image **`160e3bc6190c`**
  (system-check clean, `migrate --check` 0, resolver behaves — free-text→`IS6Technologies-Demo`,
  FK-wins→`Demo-Srv`, both-absent→`broker_server_missing` — PR#252 lease-guard + PR#253 commands intact, no
  keyring/`PROVISIONING_REQUIRE_BROKER_LOGIN` baked). Recreated `guvfx-backend` + `guvfx-beta-provisioner`
  (`--no-deps`, DARK); no `--remove-orphans`, no migrate. **Read-only resolver validation against real
  `TradingAccount pk 12`:** `resolve_broker_server` → `("IS6Technologies-Demo", None)`,
  `_expected_login_server` → `("1302575", "IS6Technologies-Demo")` — password never decrypted, login path
  never invoked. `PR254_BACKEND_RESOLVER_READY` · `PR254_PROVISIONER_DARK_READY` (armed 0, `require_login`
  False both containers) · `CUSTOMER_ZERO_SERVER_RESOLUTION_PASS` · `CUSTOMER_ZERO_RUNNING_UNCHANGED` (RUNNING,
  Job#2 DONE, VR `broker_login_verified=False`, events 13, slot 2 gen 5, **MT5 pid 316 same start 06:18:54 —
  not restarted**) · `PRODUCTION_UNAFFECTED` (terminals 4336/8748, bridge 401, watermarks 430/20647, Nuno
  acct #1 368, only backend+provisioner recreated). Next = Broker Connectivity Execution Design (separate gate).

- **2026-08-02 — Automated broker-server resolution fix: engineering-complete (ADR-0025). 🟠**
  The provisioning login path read only the normalised `broker_server` FK and ignored the customer-entered
  free-text `broker_name` (where the frontend "Broker server name" lands), so a beta account like Customer
  Zero (`broker_name="IS6Technologies-Demo"`, FK null) could not broker-login without manual normalisation.
  New `resolve_broker_server()` with deterministic precedence: **normalised FK wins → else trimmed
  `broker_name` → else fail closed (`broker_server_missing`)**. Wired into `_expected_login_server` +
  `_start_and_verify`. **FK wins unconditionally** (no fail-closed on FK↔broker_name disagreement) because
  `broker_name` is dual-use free text (often a broker *display* name on a normalised account) — so the change
  is strictly additive, no normalised account's resolution changes. Tests: new
  `tests_broker_server_resolution.py` (10 directive scenarios: FK-present, free-text-only, both-absent,
  whitespace, both-equal, both-differ→FK-wins, Customer-Zero shape resolves `IS6Technologies-Demo`, no
  credential logged, no plaintext password, production account unchanged) + updated `tests_broker_login.py`.
  Full `terminal_provisioning`+`trading` (1016) green. **NOT deployed; no production mutation; no broker login
  performed; provisioner DARK; PROVISIONING_REQUIRE_BROKER_LOGIN still OFF.** Next = deploy under governance,
  then the (separately-gated) broker-login execution.

- **2026-08-02 — Customer Zero runtime stability VERIFIED (read-only, ~16.5 min). 🟢**
  Read-only observation gate: 16 polls (~1/min) + t0 baseline. **Every poll identical and healthy** — state
  RUNNING, Job #2 DONE, VR 1 (no new), events 13 (no new), read-only VERIFY `running=true / slot 2 / gen 5 /
  pid 316 / session 0`, provisioner DARK + **0 restarts**, slot 2 gen 5 quarantine/alloc clear, **MT5 pid 316
  unchanged across the whole window** (started 06:18:54 → ~32 min continuous uptime by window end), prod
  terminals 4336/8748, bridge 401, watermarks 430/20647, CZ trades 0, Nuno acct #1 368. `STABILITY_DEMONSTRATED`;
  zero failure conditions. **Conclusively refutes the historical "Session-0 beta MT5 exits after 10–30 s"
  concern.** Next = Customer Zero – Broker Connectivity (separate gate).

- **2026-08-02 — Customer Zero CONTROLLED PROVISIONING SUCCEEDED → broker-independent RUNNING. 🟢**
  The culmination: the original MATERIALISE timeout failure is fully resolved. Sponsor-approved. Fresh backup
  `pre-cz-provision-attempt-20260802T061701Z.sql.gz` (sha256 `ee0efca9…`); Golden STOP-check BEFORE
  (585 files / 396,694,220 B / aggregate `0af1fd48…`). Armed **only** the provisioner-scoped
  `BETA_RUNTIMES_ENABLED` `0→1` (in-place, keyring never read) → recreate provisioner → worker claimed **Job #2**
  → **MATERIALISE (300 s timeout, no false-timeout, attempt 1, ~25 s) → START → VERIFY → RUNNING** →
  **disarmed** back to DARK (armed window ~90 s). Result: `AccountRuntime pk1 = RUNNING`; Job #2 PROVISION/DONE;
  Job #1 preserved; **ProvisioningVerificationReport broker_login_verified=False** (broker-independent).
  Host: slot 2 gen 5 occupied; **MT5 pid 316, Session 0, `C:\GuvFX\beta\slots\2\terminal\terminal64.exe`**
  (task `GuvFXBetaRuntime-2` lastResult=0). `GOLDEN_BYTE_IDENTICAL_PASS` (AFTER `0af1fd48…` == BEFORE).
  `PRODUCTION_UNAFFECTED` (prod terminals 4336/8748 on separate IS6 path; bridge 401; watermarks 430/20647;
  CZ trades 0; **Nuno acct #1 trades 368 unchanged**; API/frontend 200). No broker login/order/trade.
  Next = Customer Zero – Broker Connectivity (separate gate).

- **2026-08-02 — Customer Zero backend recovery APPLIED (REMOVED → NOT_PROVISIONED + inert job). 🟢**
  Sponsor-gated `recover_beta_runtime --apply` (in the DARK provisioner container — its `assert_dark_or_allow`
  guard reads that container's arm flag, and only the provisioner is authoritatively `BETA_RUNTIMES_ENABLED=0`;
  the backend API container inherits the base `=1`). Fresh backup `pre-recovery-apply-20260802T060814Z.sql.gz`
  (sha256 `24c855c7…`). Result: `AccountRuntime pk1` **REMOVED → NOT_PROVISIONED**; one new `RECOVER/recover_reset`
  RuntimeEvent (id 8); **Job #1 preserved** (FAILED/attempt 3); **new Job #2 PROVISION/QUEUED/lease None (inert)**;
  exactly one active PROVISION job; 0 VR. `BACKEND_RECOVERY_APPLY_PASS` · `CUSTOMER_ZERO_NOT_PROVISIONED` ·
  `NEW_PROVISION_JOB_CREATED` · `FAILED_JOB_PRESERVED` · `PROVISIONER_REMAINS_DARK` · `NO_AGENT_OPERATION` ·
  `SLOT2_GEN5_UNCHANGED` · `PRODUCTION_UNAFFECTED`. Job #2 stays inert until a **separate Phase-3 arming**.
  Next = Controlled Provisioning Attempt.

- **2026-08-02 — Customer Zero orphaned-slot cleanup APPLIED (first signed mutating agent op). 🟢**
  Sponsor-gated `reclaim_beta_runtime --expect-slot 2 --expect-generation 4 --apply` (in the DARK provisioner,
  stable `job_id=1`). Fresh backup `pre-cleanup-apply-20260802T054646Z.sql.gz` (sha256 `c0908c8b…`). Drove
  signed **STOP → TOMBSTONE → RELEASE** (~29s, rc=0). **Agent:** slot 2 → `[2, NULL, 5, NULL]` = **Available at
  generation 5**; `slot_generations (2,5,release)`; `slot_audit (10,slot_released,4)`; gen-4 teardown evidence
  complete (`confirm_terminated`/`tombstone`/`verify_cleanup` COMPLETED); tombstone `379ff98c4149a4b5` created
  (gen-4 tree preserved). **Backend (exact reviewed marker):** `AccountRuntime pk1` FAILED→**REMOVED** + one
  `RECLAIM/slot_reclaimed` RuntimeEvent (id 7); **Job #1 unchanged** (FAILED/attempt 3); 0 new/active jobs, 0
  VR. `STOP_ABSENT_PASS` · `TOMBSTONE_GEN4_PASS` · `RELEASE_SLOT2_GEN5_PASS` · `CUSTOMER_ZERO_NOT_RETRIED` ·
  `PROVISIONER_REMAINS_DARK` · `PRODUCTION_UNAFFECTED` (slot 1 gen 7 + slots 3/4 unchanged; terminals
  4336/8748; bridge 401; API/frontend 200). **`CLEANUP_APPLY_PASS`.** Backend recovery (`recover_beta_runtime`)
  NOT run — separate authorised phase. Next = Backend Recovery dry-run.

- **2026-08-01 — PR #253 reclaim/recovery tooling DEPLOYED to production (DARK). 🟢**
  Controlled deployment of the ADR-0024 tooling into the running backend image while Customer Zero stayed
  `FAILED`, slot 2 unchanged, provisioner DARK. Backup `pre-pr253-deploy-20260801T182104Z.sql.gz` (sha256
  `0eb2ebf6…`, 103 tables, gzip OK); rollback tag `rollback-prePR253-20260801T182127Z` → prior image
  `d06b13e81078`. Source synced from a pristine `677da61` worktree; **BUILD_TREE_PARITY_PASS_677DA61** (635
  `*.py`, aggregate sha256 `9123daa8…`, byte-identical, zero deletions). New image **`4c975abf97ad`**
  (system-check clean, `migrate --check` 0 unapplied, both commands registered + dry-run default, imports have
  no side effect, PR#252 lease-guard passes, keyring NOT baked). Recreated `guvfx-backend` (default files) +
  `guvfx-beta-provisioner` (its 2 files, `--no-deps`); no `--remove-orphans`, no migrate. Post-deploy:
  backend restarts 0 / API 200 / keyring-clean; provisioner armed=0 / keyring present / worker DARK, 0 agent
  ops; **CUSTOMER_ZERO_FAILED_UNCHANGED** (Job#1 FAILED attempt 3, 6 events, 0 reports/active); **SLOT2_GEN4
  _UNCHANGED** (stage_copy COMPLETED only, quarantine clear); **PRODUCTION_UNAFFECTED** (terminals 4336/8748,
  bridge 401, watermarks 430/20647, all other containers untouched). **Commands available, none executed.**
  Next = separately-authorised Orphaned Slot Cleanup dry-run.

- **2026-08-01 — CZ orphan-reclaim + failed-runtime recovery tooling: engineering-complete (ADR-0024). 🟠**
  Governed, backend-only tooling to reclaim Customer Zero's orphaned agent slot (slot 2/gen 4) and prepare a
  retry — the RELEASE-driver + reclaim-command gap flagged after the MATERIALISE incident. Branch
  `feat/cz-orphan-reclaim-recovery`: `mgmt_client.release()` (→ agent `op_release`) + read-only
  `probe_occupancy()`; `recovery.py` (guards, STABLE-job_id, `_step`-driven STOP→TOMBSTONE→RELEASE reusing
  PR#252 reconcile, `recover_to_provisionable` exactly-one-job); two SEPARATE operator-gated commands
  `reclaim_beta_runtime` (Phase 1) + `recover_beta_runtime` (Phase 2), **dry-run by default**. Fail-closed
  (BETA-only, DARK-preserved, quarantine-not-REMOVED on failure); no migration; no `deploy/beta-agent` change.
  ADR-0024 + `docs/CZ_RECLAIM_RECOVERY_RUNBOOK.md` (operator runbook + non-executed cleanup/recovery dry-run
  plans + evidence matrix). 12-lens adversarial review run; **all 6 confirmed findings resolved** (`ff33b65`):
  probe now uses a fresh single-use job_id (never a memoised VERIFY); a failed reclaim writes an immutable
  FAILURE RuntimeEvent (never REMOVED); `--force-from-failed` refuses a live/HELD runtime; recover has a DARK
  guard; a lock-free RELEASE resend (`runtime_not_assigned`) is idempotent success; fake/real RELEASE
  generation aligned. `make check` green (889 backend + frontend).
  **NOT deployed, NOT executed; provisioner DARK; slot 2 untouched.** Phase 3 (arm + retry) = separate gate.

- **2026-08-01 — Customer Zero controlled provisioning → FAILED at MATERIALISE; remediation engineering-complete. 🟠**
  First genuine CZ provisioning drove Job #1 / AccountRuntime pk1 to `FAILED` at MATERIALISE though the golden
  copy **completed on the host** (control-plane false-negative). Root cause (verified): a single 20s transport
  timeout on the ~380 MB / ~41s MATERIALISE copy → `op_ambiguous_timeout`, then blind re-POSTs mis-classified
  the agent's `runtime_busy` (lock held during copy) as `materialise_failed`, burning `MAX_ATTEMPTS=3` in ~0.3s.
  **Remediation (branch `fix/cz-materialise-timeout-idempotency`, client-side only, NO migration, NO agent
  change, deployable via backend recreate):** per-op `(connect,read)` timeout map (MATERIALISE 300s, clamp 600);
  in-attempt reconcile (poll-not-repost) that treats `runtime_busy`/timeout as "still running" and quarantines
  only on a bounded budget exhaustion; fail-closed quarantine on a proven-partial; `LEASE_TTL` 300→1500 with an
  honest startup+CI coupling guard; heartbeat TTL default 120→900. Passed an 8-lens adversarial review (no
  blocking; all confirmed multi-user-latent findings resolved). ADR-0023; incident +
  orphaned-slot + recovery/retry plans in `docs/POST_INCIDENT_CZ_MATERIALISE_TIMEOUT.md`. `make check` green
  (858 backend + frontend). **Not deployed; provisioner DARK; slot 2 orphan left untouched (Sponsor-gated
  cleanup).** Deferred: agent `put`-inside-lock hardening (benign window, needs re-stage) + a backend RELEASE
  driver/reclaim command (recovery tooling).

- **2026-07-31 — LiveUpdate containment (Variant A, ADR-0022): SHIPPED + host-validated. 🟢**
  MT5 LiveUpdate relocated `terminal64.exe` into the slot's roaming profile and relaunched outside the slot,
  breaking `is_beneath` VERIFY and the exact-path STOP task (both host-proven). The launch wrapper
  (`slot_launch.ps1`, runs as the slot identity) now denies that identity WRITE on its **own**
  `%APPDATA%\MetaQuotes` update-staging **before** launching, so MT5 cannot relocate and always runs from the
  canonical slot exe. Preserves VERIFY/STOP unchanged; no new privilege; idempotent; SID read-back; fail-closed.
  A reversible host probe proved MT5 fails-closed (continues on the in-slot build) when staging is denied; the
  deployed wrapper (sha256 `d870dcf8`) then made the lifecycle reach ABSENT for a would-relocate build.
  **Merged PR #249 (main `21b4e08`); 30 focused tests + `make check` green; RULE 9 parse-gate passed; staged to
  host; production untouched.** This removes the execution-plane prerequisite that gated Phase B.

- **2026-07-25 — B3P-2 on-demand task model (ADR 0017): the task-enablement blocker is RESOLVED. 🟢 decided + implemented + reviewed, 🟠 host apply + final lifecycle next.**
  **Decision (Nuno):** the eight beta tasks are **ENABLED but TRIGGERLESS** at rest — on-demand execution
  capabilities, not scheduled jobs. No per-invocation enable/disable; no task-modification right for the service.
  **Implemented:** installer registers the tasks enabled (removed the two `Disable-ScheduledTask` calls); VERIFY
  now asserts Enabled + zero triggers; a credential-free `install_pool.ps1 -EnableTasksOnly` migrates an
  already-provisioned pool (Enable-ScheduledTask, no password, refuses non-beta/wrong-principal/triggered tasks,
  read-back). Runtime: `query_task` reads the trigger count, `inspect_task` carries it (unread ⇒ incomplete/fail
  closed), `assert_task_matches_approved` rejects any trigger. **Security hardening beyond the ask (RULE 11):**
  both the VERIFY and enable paths now assert **no non-service principal can Run a task** (full-DACL scan for the
  FILE_EXECUTE bit, with a positive-control self-test). Host-measured on all 8 tasks: the slot identity holds
  read-only `0x120089` (no run bit), beta service `0x1200a9`, no `Authenticated Users` ACE — so the boundary
  ("slot identity gets no run right") already holds and is now self-checked. Adversarial review (5 lenses →
  6 confirmed doc/test regressions fixed, 2 DACL findings refuted by host measurement). ADR 0017 written.
  `make check` green. **Supersedes the 2026-07-25 "second blocker" entry below** — that blocker is resolved.

- **2026-07-25 — B3P-2 TSV: DISCOVERY fix merged + APPLIED + PROVEN on host; native STOP uncovers a SECOND, separate blocker. 🟢 TSV complete, 🟠 lifecycle blocked by task-enablement gap.**
  **TSV discovery = DONE.** `#212` (exact-name `GetTask` + HRESULT classification incl. `excepinfo[5]`;
  `Grant-GuvfxServiceTaskAccess` least-privilege `0x1200a9`) merged; `#213`/`#214` added a credential-free
  `-GrantTaskAccessOnly` install mode (admin-only SD change, no slot password, decoupled from golden validation).
  **Applied on host** (`install_pool.ps1 -GrantTaskAccessOnly`, no passwords): 8 beta tasks now carry the service
  ACE `mask=0x1200a9`; root task folder still holds **no** service ACE (least-privilege, exact-name lookup only).
  **Proven under `NT SERVICE\GuvFXBetaAgent`** (temp service-context task driving the real `win_slot_ops`): beta
  tasks `FOUND`, production `GuvFX_SignalBridge` `DENIED`, nonexistent `ABSENT`; RULE-11 raw controls show the real
  `com_error` arrives **wrapped** (`DISP_E_EXCEPTION 0x80020009`) with the true SCODE only at `excepinfo[5]`
  (`0x80070002`/`0x80070005`) — the shipped `excepinfo[5]` scan is load-bearing, host-confirmed.
  **BUT the native lifecycle still cannot complete.** Signed `STOP` no longer returns `task_absent`; it now returns
  `task_definition_drift`. Root cause (a **second, pre-existing blocker outside TSV scope**): the per-slot launch/stop
  tasks are registered then `Disable-ScheduledTask`d ("install-only", asserted Disabled), `approved_tasks.json`
  records `enabled:true`, and **no agent code path ever enables a task** — so installed `enabled:false` is the sole
  differing identity field and `assert_task_matches_approved` (and `run_task`) reject a disabled task before any
  trigger. This blocks the whole task-trigger path (START-via-task and STOP), and enabling an armed `Stop-Process
  -Force` terminate task is security-sensitive → needs a scoped decision, not an in-passing edit. STOP was denied at
  **precheck before any mutation**: slot 1 unchanged (gen 1, `running:false`, occ `19738ae6d1cfc9c4`); MT5 4336 +
  bridge 13292 + 5 estate tasks untouched. **Recommendation: ACCEPT WITH RECORDED CONSTRAINTS** — TSV done; do not
  declare B3P COMPLETE until the task-enablement gap is decided.

- **2026-07-25 — B3P-2 TSV: Task Scheduler visibility remediation (the final lifecycle blocker). 🟢 code + review complete, 🟠 host proof + merge pending.**
  **What.** Native STOP returned `task_absent` because the least-privilege service `NT SERVICE\GuvFXBetaAgent`
  could not discover its per-slot scheduled tasks. **Root cause (host-measured, service-context authoritative):**
  the root Task Scheduler folder grants Authenticated Users (the service among them) only `FW` write, not
  read/list — so the agent's `GetTasks(0)` enumeration returned nothing; and the individual tasks carry no
  service ACE. `GetTask(exact)` returns `0x80070005` (access-denied), distinguishable from `0x80070002`
  (not-found). **Fix (two parts, both least-privilege):** (1) `win_slot_ops._registered_task` — exact-name
  `GetTask` + HRESULT classification (`0x80070002`→absent, `0x80070005`→`PermissionError`/UNAVAILABLE never
  absent, else→re-raise), scanning every COM surface (winerror/hresult/args[0]/excepinfo[5]) via a shared
  `_com_error_codes`; (2) `install_pool.ps1` `Grant-GuvfxServiceTaskAccess` grants the service exactly
  `0x1200a9` (read+execute) on the 8 beta tasks only, idempotently (RawSecurityDescriptor), scoped-refusal
  guards, per-grant + VERIFY-section read-backs (both `-Apply` and `-VerifyOnly`), plus a root-folder-DACL
  VERIFY asserting the service has NO folder-level ACE. `uninstall` deletes the tasks (ACE goes with them).
  **Phase A** temporarily granted the service read on one task and proved `GetTask`+read succeed with no
  modify/delete, then reverted cleanly. **Adversarial review (4 lenses, each finding independently verified)
  — 5 confirmed, all fixed:** MEDIUM (the test fake set winerror/hresult but a real `com_error` carries the
  HRESULT only in args[0], so the tests never exercised the production path — fixed by modelling all four COM
  surfaces) + 4 LOW (excepinfo scanning, idempotency order test, SID-scope test slice, folder-grant verb-scope
  + runtime folder-DACL VERIFY). **Mutation-tested:** all fail-opens killed (incl. the args[0]/excepinfo drop
  the old fake missed). 720 `terminal_provisioning` tests + full `make check` green (1703 backend, 0 lint).
  Stale contract/research docs corrected to the host-measured HRESULTs. **Not yet done:** merge, re-stage,
  service-context task-discovery proof, then native NEGOTIATE→VERIFY→START→PRESENT→STOP→ABSENT→TOMBSTONE→
  RELEASE→Available. ADR-0016 process-ACL mechanism untouched. Production MT5 4336 + bridge 13292 untouched.

- **2026-07-25 — B3P-2 ADR-0016 Option A: launch-time process-ACL grant + observe revert. 🟢 code + review complete, 🟠 host proof pending.**
  **What.** Completes unprivileged PRESENT attribution (the 4th and final least-privilege blocker: the service
  cannot open a cross-account slot process). A thin, admin-only, hash-pinned launch **wrapper**
  (`deploy/beta-agent/slot_launch.ps1`), run AS `guvfx_b_slot<n>` by the launch task, creates the slot's
  `terminal64.exe` **suspended** (`/portable`), adds ONE DACL ACE granting the service
  `PROCESS_QUERY_LIMITED_INFORMATION | READ_CONTROL` (0x21000, **read-modify-write**, EQUALITY-verified),
  resumes it, and on any failure `TerminateProcess`-es the child by handle and exits non-zero — nothing ever
  runs un-observably. The ACE is intrinsic to the process object: it dies with the process, no revocation
  (ADR-0016 refinement). Observe (`win_slot_ops.py`) now opens at `PQLI | READ_CONTROL` and reads the process
  **object owner** SID via ctypes `advapi32.GetSecurityInfo(SE_KERNEL_OBJECT)`; token-based `_user_sid` removed.
  The F3 launch gate (`win_primitives.py`) moved to the terminate-style arg validation (powershell + fixed
  wrapper via `-File` + this slot's terminal64 + service-SID shape + `/portable` + no inline command).
  `install_pool.ps1` stages the wrapper into `C:\GuvFX\beta\launcher` (inheritance broken, slots RX-only),
  rewires the launch task, and — after review — reads the launcher ACL back and re-hashes the wrapper in the
  VERIFY block (both `-Apply` and `-VerifyOnly`).
  **Design workflow (5 lenses)** locked the Windows-security invariants before implementation.
  **Adversarial review (5 lenses, each finding independently verified) — 8 confirmed, all fixed:** the HIGH
  (VerifyOnly never inspected the launcher ACL/hash) + MEDIUM (0x21000 not pinned as *exactly* that — now a
  single `GRANT_MASK` const with equality read-back) + 6 LOW (exception-safety child leak; `exit 2` dead code;
  unvalidated `$WorkingDirectory`; inline-switch abbreviations; ADR/text accuracy; install-vs-runtime list
  divergence). **Mutation-tested:** every fail-open (owner-match inverted, dropped fail-closed raise, wrong-slot
  terminal, non-powershell exe, lost `/portable`, inline command, dropped `READ_CONTROL`, weakened mask
  equality) is killed by a test; one source-invariant test was strengthened after a mutation survived on a
  docstring match.
  **Verified.** 707 `terminal_provisioning` tests + full `make check` green (1690 backend, frontend build,
  0 lint errors). ADR-0016 finalised to **Accepted**. **Merged** main `23f38d8` (#209). **Re-staged to the
  host** byte-identical (manifest INTEGRITY_OK); **RULE 9** `[Parser]::ParseFile` under Windows PowerShell
  5.1.26100 caught a parse defect CI can't see — `$LauncherDir:` read as a scope qualifier — **fixed +
  re-merged** main `fd716b8` (#210) + a CI lint added; all 5 install/wrapper scripts now parse **0 errors**
  (negative control 4). Host baseline untouched throughout (prod MT5 pid 4336 only terminal64 + bridge pid
  13292 running, beta service Running, all 8 tasks Disabled, launcher dir correctly absent).
  **Only remaining step — GATED on Nuno's credentialed `install_pool.ps1 -Apply`** (re-registers the 4 launch
  tasks with the wrapper action + 4 `TASK_LOGON_PASSWORD`s; creates + ACLs `C:\GuvFX\beta\launcher`; stages
  `slot_launch.ps1`). After that, autonomously: CLM check as `guvfx_b_slot1`, object-owner==slot-SID positive
  control, additive-ACE STOP-still-works, PRESENT proof, then slot-1 VERIFY→STOP→TOMBSTONE→RELEASE→Available.

- **2026-07-24 — B3P-2 RELEASE operation shipped to PR #200 (ADR 0014 Accepted). 🟢 code complete, 🟠 host slot-1 proof pending.**
  **What.** `op_release` — the RELEASE protocol operation that transitions a beta slot Released → Available.
  It advances the durable per-slot generation by exactly one and frees the slot after TOMBSTONE, sourcing its
  two live proofs from a fresh `observe_process → ABSENT` (never a fabricated "stopped"; a live process **or**
  an unreadable host blocks it). This is what lets a runtime launched out-of-band (no `confirm_launch`) — the
  preserved slot 1 — complete its lifecycle. Runs OUTSIDE the per-runtime mutation lock; touches no filesystem.
  Added to `PROVISIONING_OPERATIONS` + `manifest.supported_operations` (NEGOTIATE advertises it; per-op
  integrity manifest gains `op_release`); a drift-guard test pins the two lists equal.
  **Adversarial review (5 lenses, each finding independently verified) — 12 confirmed, 5 behavioural fixes:**
  quarantine + generation-monotonicity gate enforced at the single mutation point (`release_after_tombstone`,
  fail-closed, both release paths); audit written only AFTER the commit as `slot_released` (was a false
  pre-gate `tombstone_completed`) + mandated `before_release` checkpoint; reports the released occupancy's own
  generation; `path_containment_verified=False` for the tombstoned-away dir. **Deferred + recorded:** the
  backend does not yet SEND RELEASE (CVM-Inc-5; no live impact, `BETA_RUNTIMES_ENABLED` off); crash-window
  idempotency is safe/fail-closed; `assert_compatible` makes RELEASE a fail-closed co-deployed capability.
  **Verified.** 639 `terminal_provisioning` tests + full `make check` green (1622 backend, frontend build,
  EVIDENCE-LINT PASS); real `build_agent` E2E (`enforce_integrity=True`, signed protocol):
  NEGOTIATE→MATERIALISE(gen 1)→TOMBSTONE(release_pending)→RELEASE(released, available, **gen 1→2**)→slot freed,
  audit `[slot_released]`, no manual step. **Not yet done:** host re-stage + slot-1 native-lifecycle proof.
  Production MT5 pid 4336 + bridge pid 13292 untouched (no host mutation in this change).

- **2026-07-23 — B3P-2 Phase 2: golden image approved, PLAN run, baseline finding retracted. 🟠 waiting at the APPLY gate.**
  **Golden image.** The previously staged `C:\GuvFX\golden\mt5\5.0.0.5833\` tree was **rejected**: a
  content-level provenance scan found 66 absolute paths rooted at `C:\GuvFX\terminals\account_001\instance\`
  inside `MQL5\experts.dat`, proving it was copied out of a live per-account runtime (RULE 10 violation).
  Every filename-based check had passed it. A dedicated clean install at `C:\GuvFX\golden\newMT5\` was
  commissioned by Nuno, validated read-only, and **promoted**: build `5.0.0.6036`, 584 files, tree digest
  `3a7fa6638e9eb9a0989edcaaff5b0c9ec93b15a6c62b9ee9b5f5f420d6313f10`. Promotion wrote exactly two marker
  files. The validator itself was corrected three times — it had rejected genuine MetaQuotes installer
  output (`MQL5\` is absent in a non-portable install; `bases\` ships populated with 537 files; sample EAs
  and `Profiles` ship). **`install_pool.ps1` PLAN ran clean** (4 identities, 4 rights, 8 disabled tasks,
  approval file) with the **LSA interop self-test passing against the live policy**; post-PLAN state
  unchanged — 0 identities, 0 tasks, no service, production MT5 pid 4336 and bridge pid 13292 untouched.
  **Retraction.** The 2026-07-22 baseline's `SeBatchLogonRight = <ABSENT FROM POLICY>` was a **capture
  defect**, not host state: the export path came from `GetTempFileName()`, which creates the file, and
  `secedit /export` writing into an existing path emits UTF-16 **with no BOM**, so `Get-Content` read it as
  ANSI and *no* line matched. Reproduced both ways on the host. The right holds the three Windows defaults
  and always did (`secedit.sdb` last written 2026-03-19; `scesrv.log` absent ⇒ no `/configure` has ever
  run). **No STOP condition met**; the LSA-over-`secedit` decision is unaffected and better supported.
  PR #181, `make check` RC=0, 1514 backend tests. **Nothing installed, granted or started.**

- **2026-07-21 — GFX-BETA-HEADLESS Increment 4: broker-INDEPENDENT provisioning slice + provider-driven broker-validation abstraction. 🟢**
  Architecture note (supersedes the 07-20 RDS/RemoteApp plan): the beta target is now **non-interactive
  headless co-hosting on the EXISTING box** (per-account portable MT5 runtime in the Administrator autologon
  Session 1, per-runtime process/NTFS/bridge/credential isolation; **no RDS/RemoteApp/customer terminal**),
  Nuno-approved, executed as a **vertical slice** (prove one full customer journey before scaling to five).
  Increments 1–3 (shipped previously) built the durable `terminal_provisioning` machinery: `AccountRuntime`
  state machine + cohort exclusion, atomic 5-global/1-per-user `BetaCapacityLock`, the enqueue-only
  provisioning driver, and the immutable **Provisioning Verification Report** (with a real single-runtime box
  proof, pid 13020 in Session 1, Nuno's terminal 4336 + bridge :8788 untouched). **Increment 4 (this):**
  (a) **decoupled provisioning from broker login** — new `PROVISIONING_REQUIRE_BROKER_LOGIN` flag (**default
  OFF** = broker-independent): a runtime reaches RUNNING on *process* verification alone and its report records
  `broker_login_verified=False`; the strict control-8 identity/login fail-closed checks return only when the
  flag is ON (the later broker-login stage). Report fields now record the runtime's OWN assigned binding, never
  the box's self-report. (b) **broker-validation abstraction** (`trading/brokers/`) — provider-driven registry
  + fail-closed fallback, **MT5 as the first provider** consuming it (format-only, no connectivity); the beta
  reservation path consumes it fail-closed inside the capacity lock. So the **broker-independent journey is
  complete through**: register → login → broker record → ProvisioningJob → runtime alloc → verified RUNNING +
  durable Verification Report — with **no broker connectivity**. **PR #163, `main` 091585f, image 7967c786,
  rollback `rollback-preBetaBrokerIndep` (→16b6b609), no migration.** 996 tests; two adversarial-review rounds
  (all MUST_FIX/SHOULD_FIX resolved). Deployed backend-only with **all gates OFF**; verified beta dormant
  (0 runtimes/reports/jobs), Django check clean, bridge :8788 alive, live execution flowed through the deploy
  (single restart-blip on the ingest worker, recovered). **Onboarding stays CLOSED.** Next: broker-login
  verification stage (needs a **separate disposable demo broker account** from Nuno — not prod/existing demo)
  + the remaining slice wiring (strategy assignment → 0.01 per-assignment sizing → AUTO_DEMO-ready → dashboard).

- **2026-07-20 — GFX-PKT-BETA-ONBOARDING-V1: readiness = NOT READY; Option A approved; Phase 0 security shipped. 🟡**
  Read-only investigation (workflow wf_e3b038d9-1e7, 8 agents) + prod census: the platform is **single-tenant**
  and cannot onboard external beta users — **21 Critical + 14 High** blockers. **⚠️ Onboarding must stay CLOSED
  until the Phase-4 isolation gates pass** (it is safe today only because email-verification never sends a code —
  do NOT unblock it before per-user isolation exists). App-DATA isolation is solid (querysets scope to
  request.user; creds Fernet-encrypted; no DB IDOR); the gap is the MT5-terminal / execution / routing / sizing
  layer. **Architecture decision (Nuno):** Option A = **Windows-native RDS/RemoteApp host pool** (17-point design
  + BoM in `docs/BETA_ONBOARDING_V1_ARCHITECTURE_OPTION_A.md`; no procurement until Nuno approves the cost model).
  **Phase 0 (additive, onboarding stays closed) — first increment SHIPPED (PR #148, `main` f169418, image
  5ec61598, rollback `rollback-preBetaPhase0`, no migration):** fail-close `_get_user_mt5_instance` (C2/C17/C19 —
  a no-lease user can never bind to Nuno's box; verified live) + tenant-scoped alerts/recommendations/trading-health
  and admin-only global ops endpoints incl. the circuit-reset **mutation** (C15/C14 + IDOR). 875 tests; review 0
  MUST_FIX. Nuno's account/strategies/AUTO_DEMO untouched (verified: ti/wayond configs, drawdown $2000, watcher,
  silent_loss=0). Evidence: Notion GFX-EVD-BETA-ONBOARDING-V1. Remaining Phase 0: per-account lot override, beta
  entitlement behind a closed gate, marketplace foundations, Account Status panel, provisioning-state records,
  user-scoped admin, raw-error correction, max-10 accounts.

- **2026-07-16 — GFX-PKT-TI-SIGNAL-EXECUTION-GAP-AND-TP-PROTECTION-FINAL-HARDENING: investigated, no defect; ops rollup added. 🟢**
  **Forensics (evidence): 11 TI signals today — 6 EXECUTED, 5 REJECTED (`daily_drawdown_hit`), 0 silent
  loss.** The "1 of 5" was an early snapshot: plan 27 closed 00:07 UTC realizing −502.80 → tripped the
  OLD $100 drawdown → plans 28–32 (01:03–06:02) durably `PROMOTION_REJECTED`; after the **$2,000** raise
  (confirmed in the **listener** runtime, authoritative for promotion) signals resumed (33–37 executed).
  Replay: $100/$500 reject, $1000/$2000 execute. **TP protection revalidated live:** plan 36 = a 2nd
  TP2_LOCKED broker proof (#494 SL 4038.7→4042.61, leg 3 closed at the TP2 price +156.40, band cleared
  ~8s); breakeven on plan 34; plans 35/37 (losses) INITIAL/no-protection-due (correct). Watcher healthy,
  ti_signals-only. Priority MODIFY>PLACE>CLOSE>SYNC verified. **No blocker to remove.** Added a
  `/operations.signal_execution` per-source rollup (today executed/rejected+reasons/pending, execution%,
  all_accounted). 845+ tests green; no migration.

- **2026-07-16 — GFX-PKT-MT5-BRIDGE-STALL-ROOT-CAUSE-AND-RESILIENCE: root cause found + fixed, review/deploy in progress. 🟡**
  The intermittent "5–6 min MT5 bridge/worker stall" is **NOT** MT5, a hung bridge, or worker death.
  **Root cause (evidence):** the ingest worker made **5 `jobs/next/` calls per loop (~150/min)** vs the
  backend `GuvFXUserRateThrottle` **100/min** → chronic **HTTP 429**; `claim_next_job` raised on 429 →
  the blanket `except: print; sleep(2)` left the **claimed job RUNNING** (reclaimed a lease later as a
  false *"orphaned: worker gone"*) and tight-retried → a self-sustaining storm that intermittently
  blocked *all* claims incl. protection MODIFYs. Proof: **410 `loop_error`=429 in ~1h**, 89 orphaned
  SYNCs/7d, worker RestartCount=0, no OOM, **interleaved successes** (worker alive), bridge reachable.
  **Fix (minimum safe):** `next_job` takes a priority-ordered `job_types` CSV → **one prioritized claim
  per loop (~30/min ≪ 100)**; worker maps 429→`RateLimited`→**exponential backoff**; on a per-job
  processing error, `complete_job(FAILED)` for **idempotent** SYNC/MODIFY/CLOSE (PLACE_ORDER left for
  the reconciler). Deduped `worker_throttle_storm` alert. 845 backend tests green; no migration.

- **2026-07-16 — GFX-PKT-TP-PROTECTION-OPTIMISATION-AND-RELIABILITY-FINALISATION: implemented, review+deploy in progress. 🟡**
  Finalisation of the (already-correct, already-fast) TI protection subsystem — instrumentation, not
  redesign. Reverified prod first: ladder correct, **TP2_LOCKED broker-proven (job #405)**, armed state
  intact, Wayond unchanged, provider disabled.
  - **A — durable latency instrumentation:** `Trade.close_ingested_at` (the worker stamps the
    authoritative UTC ingestion instant on the None→closed transition, idempotent) +
    `execution/protection_latency.py` computing per-plan/leg transition timestamps + segments A–H from
    durable data. Missing datapoint = **UNKNOWN**, never a fabricated zero. Broker→UTC conversion is
    explicit + tested (`BROKER_UTC_OFFSET_HOURS` default 3, flagged **unverified**); the system also
    reports the offset-independent ingestion→verified latency.
  - **E — broker floor quantified** (`protection_floor_stats`): soft-deferral windows by stage+direction
    (empirical: TP2_LOCKED 243 s / BREAKEVEN 42 s) — the **irreducible** floor; `sl_within_stops_level`
    stays a soft retryable deferral.
  - **F/G — `/operations` `tp_protection` block** (per-leg latency + segments, broker floor, SLA status,
    source-aware, honest UNKNOWN); SLA breach → overall WARNING. Existing deduped auto-resolving alerts
    cover the rest (no redundant paging added).
  - **D — benchmark (prod dry-run, no writes):** disabled 8 q/25 ms; **armed idle 12 q/42 ms per 30 s
    tick (~0.4 qps — negligible)**; active 1 s only inside a live window; no bridge calls from the watcher.
  - **H — soak: SOAK-IN-PROGRESS** — durable instrumentation installed; before/after latency accrues on
    natural trades (no trade forced). Migrations `trading` 0010 (index) + 0011 (close_ingested_at).

- **2026-07-16 — GFX-PKT-TP-PROTECTION-LATENCY-AND-FAST-WATCHER: implemented, review+deploy in progress. 🟡**
  Authoritative reconstruction of plan 33 (ti_signals SELL) proved the incremental ladder is **CORRECT**,
  not defective: **job #405 verified the first live TP2_LOCKED** (leg 3 SL 4028.92→4025.30 at 07:26:06),
  and leg 3 then closed at 4025.30 (the TP2 level, +$144.80). The screenshot Nuno saw (SL=entry) was a
  **mid-deferral snapshot**. Latency was the real issue (~10 min close→verified): **~5 min hung-SYNC
  ingestion stall** (the ingest worker recycled mid-call, stranding SYNC #392 RUNNING for its full 300s
  lease while `_ensure_position_sync` refused a new sync → ingestion blind) + ~1 min monitor cadence +
  **~4 min broker stops/freeze band** (irreducible). Fix (Nuno approved): a dedicated **adaptive
  ti_signals TP-protection watcher** (`run_tp_protection_watcher`, idle 30s / pre-TP 3s / active 1s,
  single-flight advisory lock, self-healing reclaim, enqueue-only, minute-chain fallback, Wayond
  untouched) + **protection-sync short lease** (`EXECUTION_SYNC_LEASE_TTL_SECONDS=60`) so a stranded
  sync frees ingestion in ~1 min not ~6. Ops: `/operations` protection_watcher block + deduped alerts;
  soak watcher line. Deploy artefacts under `deploy/tp-protection-watcher/` (managed compose service,
  dark by default). 827 backend tests green.

- **2026-07-16 — GFX-PKT-POST-DEPLOY-STABILISATION-AND-EXECUTION-CORRECTIONS: implemented, review+deploy in progress. 🟡**
  New incidents investigated independently from production evidence (no assumptions):
  - **A (TP2 protection):** plan 24's leg 3 closed at breakeven (4038.01) not TP2 (4034.50). Root cause:
    plan 24 ran at 17:16 UTC 07-15, **before** the incremental ladder (PR #131) merged at 18:27 UTC —
    its MODIFY jobs 179/180 carry `stage=None` (old breakeven-only code). The new ladder had therefore
    **never produced a TP2_LOCKED job in prod**. Fix: proved the ladder with deterministic tests +
    added `_supersede_pending_breakeven` (TP2-always-wins) so a stale PENDING breakeven can't land an
    entry SL after TP2 closes. Bridge refuse-widen backstop confirmed present (guarantees steady state).
  - **B/C (non-executing signals):** plans 28–31 were each `PROMOTION_REJECTED: daily_drawdown_hit`.
    Root cause: `RISK_MAX_DAILY_DRAWDOWN_ABS` unset → **$100 default**, but one 1.20-lot ti_signals
    stop-out ≈ $500 (plan 27 realised −$502.80 today), so the breaker halts after the FIRST losing
    signal each day (the $100 was sized for the old 0.06-lot scale). **Nuno approved re-scaling to
    $2,000**; set durably in `telegram.env` (backend/worker) + `wayond-listener.env` (promotion). The
    breaker is unchanged — only the threshold. 28–31 are NOT replayed (stale).
  - **D (branding):** already correct — acct#1 `public_display_name='IS6FX'`, `public_label()='IS6FX'`,
    and a fresh render in prod shows `account_label='IS6FX'`. The stakeholder saw a pre-fix card. Locked
    with a regression test.
  - **E (notifications):** reconciles clean (WIN 14 = candidates 14 = SENT 14 = transmitted 14,
    exactly-once). Added a persistent per-source reconciliation block + WARNING on mismatch.
  - **F/G:** operations_summary gained notification-reconciliation + risk_state (drawdown) blocks;
    soak gained pipeline-latency (promotion/execution/notification) + protection-by-stage metrics.

- **2026-07-16 — GFX-PKT-POST-INCIDENT-EXECUTION-AND-NOTIFICATION-STABILISATION: DONE + DEPLOYED (PR #136). 🟢**
  Fresh evidence-led investigation of TI non-executions AFTER the listener-parity fix (packet warned
  not to assume that incident explained any later failure). **Findings (both pre-migration, unrelated
  to protection_stage):** plan 19 (msg 29) = a **legitimate** `account_exposure_exceeded` promotion
  rejection, durably recorded (exposure calc verified correct — excludes closed trades, a new signal
  is allowed); plan 22 leg 3 (msg 32) = PLACE_ORDER job #118 stuck `RUNNING` ~8h while **all three
  orders had actually landed** (tickets 224366/367/368) — a bookkeeping orphan that `execution_health`
  neither reclaimed nor alerted (it handled only SYNC/MODIFY, and alerted only PENDING). **Fix:**
  `reconcile_orphaned_place_orders` — a place-order is NOT idempotent (re-run = duplicate), so it is
  **never re-enqueued**; a lease-expired RUNNING place-order is reconciled against the broker (leg
  Trade exists → mark SUCCESS with the ticket; else deduped WARN, operator-only), with an independent
  resolve pass keyed on the **broker trade** (a FAILED/missing order keeps the alert open).
  operations_summary gains an `execution_jobs.place_order` block + folds `PROMOTION_REJECTED` reasons
  into per-source rejection_reasons. **Verified in prod:** job #118 auto-reconciled to SUCCESS/ticket
  224368 (`po_reconciled=1`); `silent_loss_total=0`; armed state intact (AUTO/DEMO/kill=False, ti
  0.40×3 cap0 incremental=True, **Wayond unchanged**, BREAKEVEN=1, provider engine disabled);
  notifications exactly-once (14 WIN=14 SENT=14 transmitted, real transport); IS6FX label correct;
  all containers restart=unless-stopped; **no signal replay**. Also fixed the hourly **soak cron**
  (its log dir was root-owned so the ubuntu cron's redirect failed → no snapshots); 24h soak: TI 12
  signals/1 exposure-rejected/10 promoted/W-L-BE 14-15-1/PnL +313.48/14 cards.


- **2026-07-15 — GFX-PKT-TI-SIGNALS-NON-EXECUTION-INCIDENT: root-caused, fixed, DEPLOYED. 🟢**
  Two valid XAUUSD BUY TI signals (approval #45 msg 35 @19:03, #46 msg 36 @20:03 UTC) were acquired,
  parsed, and APPROVED but created **no plan/job/order** — lost silently. **Root cause = deployment/
  runtime parity:** the incremental-TP deploy applied migration 0022 at 18:29 UTC (protection_stage
  NOT NULL; Django drops the DB default after back-fill), but the **guvfx-wayond-listener** — which
  does synchronous auto-routing/planning/leg-creation — was NOT rebuilt, so its pre-0022 model
  omitted the column → leg INSERT NOT-NULL IntegrityError → the plan+legs transaction rolled back →
  the `except IntegrityError` handler mislabelled it **`duplicate_plan`** (it assumed a unique(approval)
  race) → auto_router only logged it. **Fixes (PR #133 `0b9d79e` + #134 `9abf7ca`, deployed):**
  migration **0024** restores DB-level defaults on protection_stage/incremental_protection_enabled
  (schema tolerant of migrate-before-rebuild); `signal_planning` raises a distinct **`plan_integrity_error`**
  (never masquerades as duplicate); `auto_router` records a durable **AUTO_ROUTE_DEFERRED** on every
  rejection; `execution_health` adds a deduped auto-resolving **unplanned-tradeable-signal** alert;
  `operations_summary` gains a **signal_dispositions** block (planned/deferred/in_flight/
  unplanned_no_reason/silent_loss_total). **Deploy:** backend+worker recreated; mig 0024 applied
  (protection_stage default now `'INITIAL'` — proven); **listener rebuilt** (deploy/wayond-listener/
  Dockerfile → telethon + new code) + recreated. Both expired signals **NOT replayed** (watermark past
  msg 36); durable dispositions backfilled for #45/#46 + 3 pre-incident historical losses (#23/#28/#29)
  → **silent_loss_total = 0**. Armed state restored: AUTO=True/DEMO/kill=False, ti 0.40×3 cap0
  incremental=True, **Wayond unchanged**, BREAKEVEN_ENABLED=1; all gates green (symbol accepted,
  concurrent 1/10, daily unlimited) → future signals execute.


- **2026-07-15 — GFX-PKT-INCREMENTAL-TP-PROTECTION-AND-BREAKEVEN-REPAIR: DEPLOYED + ARMED (PR #131). 🟢**
  **Deploy (WS-I):** backend image rebuilt (rollback tag `rollback-preIncrementalTP`), migs 0022/0023
  applied, backend + trade-ingest-worker recreated, Windows bridge swapped + restarted (backup
  `mt5_signal_bridge.preIncrementalTP.py`; new PID; dry-validated bogus-ticket
  `/mt5/modify-position` → `position_not_found`). `incremental_protection_enabled=True` for
  ti_signals, **Wayond unchanged (False)**. Post-deploy armed: AUTO=True, KILL=False,
  BREAKEVEN_ENABLED=1; every-minute `run_monitor_chain` cron intact; steady-state `failures=none`.
  **Incident confirmed from prod (WS-A):** plan #24 (ti_signals) jobs 179 (FAILED `position_not_found`
  — the wasted MODIFY on the already-closed TP2 leg) + 180 (SUCCESS `verified_sl=4038.01` — TP3 SL at
  entry/breakeven, with NO state-2 job) — exactly the missing TP2-lock the ladder now adds.
  **WS-J evidence:** DEPLOYED AND ARMED — natural two-stage broker evidence PENDING (no forced trade).
  Root cause of the XAUUSD SELL "late breakeven" incident: NOT a detection delay — TP1 and TP2 closed
  14s apart inside one 60s monitor cycle, so the old sweep only ever applied state-1 (breakeven→entry);
  the real defects were (1) no state-2, so TP3 was left at breakeven instead of the TP2 price, and (2)
  a fill→ingest lag wasted a MODIFY on an already-closed leg. Repaired by generalising auto-breakeven
  into a **monotonic per-source incremental TP-protection ladder** (`INITIAL → BREAKEVEN →
  TP2_LOCKED`): TP1 profit-close → each open leg's SL → its OWN filled entry; TP2 profit-close → TP3's
  SL → the planned TP2 price; TP1+TP2 in one cycle → TP3 goes DIRECTLY to TP2 (skips breakeven). State
  persisted per leg (`protection_stage`, migs 0022/0023), profit-gated, risk-reducing only, preserves
  a more-protective manual stop (bridge `would_increase_risk`). **Per-source: ON for `ti_signals`,
  OFF for Wayond (unchanged).** Adversarial multi-lens review (7 lenses → verify pass, 0 MUST-FIX)
  drove 7 hardening fixes: broker stops/freeze-band deferral (retryable, no false CRITICAL),
  position_not_found no-op no longer marks an open leg protected, orphaned-MODIFY reclaim in
  execution_health (worker-recycle self-heal), overdue-WARN gating, stage-aware provider baseline,
  close-during-modify downgrade, result self-consistency. Ops: `/operations` protection block +
  monitor-chain counters (`tp2_locked/deferred/noop_closed/overdue/reclaimed_modify`).

- **2026-07-15 — GFX-PKT-PRODUCTION-HARDENING-PHASE-2-AND-FULL-SIGNAL-COPY: 8 workstreams shipped (7 deployed, 1 deploy-dark). 🟢**
  Investigation ran as a 4-agent parallel workflow; the provider-command engine passed 2 rounds of
  6-lens adversarial review (3+1 MUST-FIX all fixed + re-verified). PRs #124–#129 (+#128).
  **H — card branding/privacy (#124, deployed):** WIN-only fail-closed renderer + `_safe_account_label`
  (redact account number) + no-raw-slug subtitle; regression suite locks branding/precision/no-leak.
  **C — hidden-limit audit + durable rejections (#125, deployed):** full 60+ gate table (evidence);
  fixed 4 silent paths — auto-router MANUAL reason now persisted (`AUTO_ROUTE_DEFERRED`, mig 0008);
  NEW always-on `execution_health` monitor step (reclaims orphaned SYNC + alerts on order-opening jobs
  stuck PENDING = the R1 "promoted but never placed" defect); shared-budget attribution. TI cap=0
  (explicit unlimited) confirmed.
  **B4/B2 — notification health + msg-id (#126, deployed):** always-on `notify_health` rollup alert
  (auto-resolving) + undelivered-WIN auto-resolve + Telegram `provider_message_id` capture (mig 0020).
  **D — /operations completion (#127, deployed):** per-source D1 rows (provider vs assignment split,
  caps, promoted/closed/delivered, rejection reasons), D2 infra block (honest UNKNOWN + core flag),
  D3 incident ids, D4 staff actions (admin-only ack + narrow source-bound assignment pause/enable).
  **G — soak instrumentation (#129, deployed):** `soak_report` command + durable `SoakSnapshot`
  (mig 0003) + hourly VPS cron. Baseline captured (TI 24h: 13 signals / 14 fills / 27 closes /
  12W·15L / +94.68 PnL / 12 cards). Meaningful full-soak = ≥24–72h continuous armed operation.
  **E — TI provider trade-management commands (#128, DEPLOYED-DARK, arm=Nuno/Red):** classify TI
  follow-ups (move-SL / close / cancel) → gated, enqueue-only, source-isolated engine (reply-only
  correlation, 4-layer TI↔Wayond isolation, defer-on-unresolved-fill, freshness bound). Recording is
  always-on; acting is OFF (`PROVIDER_COMMANDS_ENABLED` + per-source `command_engine_enabled`, both
  false). Bridge `/mt5/close-position` reused (no Windows change). See [[project_ti_provider_commands]].
  **F — restart/autonomy:** F1 controlled backend restart verified (control unchanged, no replay/dup,
  armed, chain resumed); worker/listener/frontend/bridge restart evidence from this session's deploys;
  all containers `restart=unless-stopped`, cron VPS-side → no Claude/laptop dependency.
  **Breakeven broker proof (A1):** still awaiting a natural TP1 close (0 breakeven fires; instrumentation
  armed). **Both strategies armed throughout** (auto=True DEMO kill=False, breakeven=True, asn#7 wayond +
  asn#8 ti_signals LIVE). Safety: pg_dump `~/backups/pre*-*`, image `:rollback-*` tags, batched deploys.

- **2026-07-15 — GFX-PKT-PRODUCTION-STABILISATION-AND-RELIABILITY: exposure fix + auto-breakeven + notification exactly-once DEPLOYED. 🟢**
  **A — trade-execution reliability (PR #120, `main` 7840ee4; DEPLOYED + verified).** Root-caused why the latest TI
  signal never executed: the exposure gate **double-counted** a PROMOTED-and-filled plan (its legs counted as BOTH open
  positions AND in-flight signal lots → 2.40 vs the 2.40 cap → `account_exposure_exceeded`). `_active_signal_lots` now
  dedups legs already reflected as an open Trade (via the `WAY{plan}L{leg}` comment). The **TI daily cap was proven NOT
  the blocker** (count_today 6/24) but removed per directive: per-SOURCE `SignalSourceConfig.daily_group_cap` (mig 0018),
  `ti_signals=0` (unlimited); Wayond keeps 24. All other gates (duplicate/expiry/concurrency/exposure/broker/margin) intact.
  Verified on prod: the stuck plan#19 exposure eval now returns `None` (margin-guard 10320% ≥ 300%). 
  **B — automatic breakeven (PR #121, `main` e955755; DEPLOYED + ARMED).** When a plan's TP1 leg closes, each remaining
  OPEN leg's SL is moved to its entry (breakeven). Enqueue-only `sweep_breakeven` monitor-chain step (backend holds no
  bridge creds) → worker claims `MODIFY_POSITION` → bridge `POST /mt5/modify-position` (`TRADE_ACTION_SLTP`, re-reads to
  VERIFY, refuses any risk-increasing move). Idempotent (`ProposedOrderLeg.breakeven_applied_at`, mig 0019), retry to
  3 then one deduped CRITICAL alert, fail-safe (only when risk-reducing vs the plan SL). Also enqueues a periodic
  SYNC so closes ingest promptly (no periodic SYNC existed before). Bridge deployed to Windows (`GuvFX_SignalBridge`
  task recycled). Armed via `BREAKEVEN_ENABLED=1`; monitor log `breakeven[enabled=True …]`. Broker evidence auto-captured
  on the first natural TP1 close (`result.verified_sl`). See [[project_auto_breakeven]].
  **C — notification exactly-once (PR #122, `main` 87b5dfc; DEPLOYED + verified).** Investigation confirmed the pipeline
  is already exactly-once in prod (7 WINs → 7 transmitted, 0 gaps). Added the missing reconciler `reconcile_notifications`
  (monitor-chain step): mark-delivered (revives the dead `TradeOutcomeRecord.delivered` flag), backfill a missing
  candidate, revive a dry-run-"SENT"-trapped candidate (real transport only, dup-safe by construction), and a deduped
  WARN for any WIN undelivered > 20 min. Verified: all 7 WINs stamped `delivered=True`.
  **D — IS6FX branding:** verified live (acct#1 `public_label`="IS6FX", source labels "TI Signals"/"Wayond").
  **E — operations dashboard:** backend `GET /api/reliability/operations-summary/` live; `/operations` frontend page
  DEPLOYED to the (diverged) prod frontend (build-gated, HTTP 200; no nav link yet — reachable by URL, staff-only).
  **F — autonomous:** all containers `restart=unless-stopped`, monitor-chain cron VPS-side → zero laptop dependency;
  both strategies armed throughout (auto=True DEMO kill=False, asn#7 wayond + asn#8 ti_signals LIVE).
  **G — safety:** pg_dump `~/backups/preBreakeven-*` , image `:rollback-preBreakeven`/`:rollback-preReconcile`/`:rollback-preOps`,
  bridge `.bak-*`, kill-switch windowed deploys, armed-state capture/restore. Cleared 6 orphaned RUNNING SYNC jobs →
  EXECUTION_PIPELINE now OK. Real live orders (E3) still RED (timezone + Blueprint-06 + Nuno sign-off).

- **2026-07-15 — Stakeholder card branding (IS6FX) DEPLOYED + operational observability (health API + /operations page). 🟢**
  **Workstream A — DONE + deployed + verified (PR #117, main `8d0516c`).** Presentation-only (no trading/routing/auth
  change). `TradingAccount.public_display_name` + `public_show_account_number` (migration 0009); account #1 → **IS6FX**
  (number hidden; falls back to internal name). Reusable `intelligence.display_labels.source_display_label`
  (`ti_signals`→"TI Signals") — card header now "TI Signals Trade Result" (was "TI_SIGNALS TRADE RESULT"). `_price()`
  is now genuinely instrument-aware (was a no-op → raw 5dp): XAUUSD 2dp, JPY 3dp, crypto 2dp, FX 5dp. Restrained polish
  (taller banner, spacing, contrast). Card verified visually (IS6FX + 2dp + human labels); one clearly-labelled DEMO
  preview sent (Telegram msg 61, real candidate, no fabrication, single send). Internal slugs/identity unchanged.
  **Workstream B — health VISIBILITY delivered (PR #118, main `1273075`).** Read-only, extends the existing
  `reliability` app (no parallel subsystem). New `operations_summary.build_operations_summary()` + `GET
  /api/reliability/operations-summary/` (staff-only) aggregates: control (auto/mode/kill), component health + heartbeat
  freshness, **source-aware** strategy metrics (signals/accepted/rejected/wins/losses/breakevens/realised-PnL/cards per
  source, never combined), open positions/plans/candidates, dispatch, best-effort broker metrics (balance/equity/free-
  margin/margin-level via a fail-safe order_check — **no order placed**), and open alerts. Verified on prod: ti_signals
  per_leg=0.40 / wayond 0.02, account "IS6FX", broker reachable, all heartbeats HEALTHY, no secrets. Frontend
  `/operations` page built + CI-validated (deploy gated by the prod-frontend divergence — see [[project_frontend_divergence]]).
  **Partial/follow-up:** B3 alerting reuses the existing `reliability_tick` reconcile+Telegram+dedup+recovery (verified
  producing 2 open alerts: a WARN for the 4 stuck SYNC jobs + a stale 07-07 circuit-breaker CRITICAL) — additional
  conditions (listener/monitor/margin-guard) + the ops-route `RELIABILITY_TELEGRAM_*` config are a scoped next step; B7
  reporting deferred. +20 tests (663→669 backend). Both strategies remain continuously armed; no execution change. E3 live still RED.
- **2026-07-15 — TI missing-WIN-cards REPAIRED + RECOVERED, and ti_signals now sizes 0.40/leg (1.20/signal) LIVE. 🟢**
  **Workstream A (missing cards).** Genuine TI XAUUSD winners closed in MT5 but produced no cards in the WIMs
  Stakeholder Review channel. Root cause: (1) the live ingest worker ran a **stale host-mounted copy**
  (`/srv/guvfx/worker_scripts/…`, never updated by PR #112) → `close_price=None` → skipped; fixed by pointing the
  worker command at the durable image copy `/app/mt5_trade_ingest_worker.py`. (2) `resolve_leg_evidence` picked a
  stale price-less deal row over the authoritative position row → **"+$0.00"** cards (PR #114, +2 tests). **Recovered**
  the 3 real winners (plan 15: 224287 +$4.10 / 224288 +$8.36 / 224289 +$13.74) → cards **msg 57/58/59**, progressive,
  correct name, zero duplicates.
  **Workstream B (0.40/leg, TI-only; ADR-0012, PR #115).** Every lot/exposure cap was global source-blind; now
  source-scoped at every gate via `SignalSourceConfig.max_lot_per_leg`/`max_total_lot` (migration 0017, ti → 0.40/1.20;
  wayond stays 0.02/0.06). Order payload carries `signal_source`+`max_lot`; worker + all 4 bridge sites admit up to the
  payload cap, fail-closed to 0.02, bounded by an **independent per-source ceiling** (env `TI_SOURCE_MAX_LOT`). Exposure
  0.50 → **2.40**. **NEW free-margin guard** (projected margin level via bridge `order_check`, floor 300%, **fail-CLOSED**,
  logs) — the listener was given bridge access (`100.79.101.19:8788`) so it verifies (else it would block all TI orders).
  Adversarial review NO-GO → 4 must-fixes fixed → re-verify GO, 0 regressions. **Deployed** in a kill-switch window;
  **preflight** order_check XAUUSD 0.40 = retcode 0 (no order_send), projected 1.20-signal margin_level ~10,336% (floor
  300%). Deployed split: TI [0.40,0.40,0.40], wayond [0.01,0.01,0.01]. Both strategies armed; monitor heartbeat fresh;
  **prod == git** (main `04bb4e1`). Full backend suite green (649). Notion: GFX-EVD-TI-WINNER-RECOVERY-AND-0.40-SIZING.
  Rollback: `:rollback-preTiSizing` images + `~/backups/preTiSizing-*.sql.gz` + bridge `.bak-preTiSizing`; ti caps
  revertible in the DB; exposure/guard env-overridable. E3 live (real-money) still RED.
- **2026-07-15 — CI reconciled truthful-green + DAILY GROUP CAP now PER-SOURCE (24/day). 🟢**
  **CI finding (evidence-first):** the packet's premise of "58 red backend CI failures" did **not** reproduce — CI
  runs the full suite (`python manage.py test`) and it is **green** on PR #112's HEAD (`Ran 626 tests … OK`,
  run 29399551558). The 58 failures I had measured were an **environment artifact** of running the suite inside the
  **prod backend container**: prod sets `SECURE_SSL_REDIRECT=True` (301s every Django test-client request → all
  view/API tests fail assertions — the exact reason `ci.yml` sets `DJANGO_SSL_REDIRECT=False`) and carries live
  bridge/agent env vars (symbol/order tests reach real services → ERROR). **Classification: 0 genuinely broken,
  0 obsolete** — every one is env-induced and passes clean in CI. **No CI restructuring performed** (adding
  integration markers / moving tests would be an unrequested refactor of an already-green suite). **PR #112 merged**
  → main `d570d40`; prod==git verified (5 runtime files + running container sha256-match PR HEAD; Windows bridge
  functionally identical — only comment-encoding cosmetic drift).
  **Daily-cap change (this PR):** `PLAN_MAX_GROUPS_PER_DAY` was `10` and account+symbol-wide **and** counted only
  currently-`PLANNED` plans (which promote/close within seconds → the cap was effectively a no-op and both providers
  shared one budget). Now **env-tunable default 24, per-account+symbol+SOURCE**, counting **acted-on** groups
  (PLANNED/PROMOTED/CLOSED; VOIDED/HELD/SUPERSEDED excluded) across the calendar day. Each provider (`wayond`,
  `ti_signals`) gets an independent 24/day budget — one source can never consume another's. **Unchanged:**
  concurrency cap 10 groups (per account+symbol, across sources), 20 open positions, 20 positions/symbol, 0.50 lot
  exposure, lot sizing, mandatory SL/TP, expiry/duplicate/broker-symbol gates. **+7 tests** (per-source isolation,
  acceptance up to cap, fail-closed past cap counting acted-on groups, concurrency enforced independently, other
  risk caps unchanged, calendar-rollover reset, both sources live + no open position altered). No migration (pure
  constant + classmethod). Branch `fix/daily-cap-per-source`. E3 live (real-money) still RED.
- **2026-07-15 — CLOSE-PRICE → OUTCOME → TELEGRAM CARD pipeline REPAIRED + overlap fixes productionised (PR #112). 🟢**
  The ingest worker built one Trade per raw MT5 *deal*, reading `open_price`/`close_price` (fields a deal lacks) →
  every Trade had `open_price=0, close_price=None` → `TradeResultProducer` skipped them → zero outcomes / candidates
  / Telegram cards. **Fixed:** `mt5_trade_ingest_worker.build_positions_from_deals()` groups deals by `position_id`
  (open = entry `DEAL_ENTRY_IN` deal, close = exit `OUT`/`OUT_BY` deals — authoritative, never inferred; fail-closed
  on partials), one Trade per position, idempotent; the bridge deals snapshot now returns the deal `entry` type.
  Also landed the overlap fixes (`resolve_completed_plans` PROMOTED→`CLOSED` frees the concurrency slot; caps raised
  to 20 open / 0.50 lot / 10 groups) and repaired the **monitor-chain cron** (had never run — log `Permission
  denied`; now provisioned + reliability heartbeat + logrotate). **Deployed + PROVEN:** WAY8 3-leg SELL re-synced to
  real open/close/profit → 3 LOSS outcomes (internal-only); a controlled WIN (rolled back, no order/send) flowed
  trade → WIN outcome (`+$16.10`) → NotificationCandidate → **rendered card** "🏆 Wayond WIM Strategy +$16.10 WIN".
  10 new ingestion tests + 6 re-pinned risk/concurrency tests pass; 7-lens adversarial review = 0 defects; the 58
  pre-existing env-dependent suite failures are unchanged (delta 0). Both strategies stay continuously armed
  AUTO_DEMO. Branch `fix/continuous-plan-resolution-and-trade-outcomes`; rollback `:rollback-preCloseFix` images +
  pg_dump `~/backups/postCloseFix-*.sql.gz`. **PR #112 open for Nuno to merge** (PM owns lifecycle). E3 live still RED.
- **2026-07-14 — WAYOND-WIM-STRATEGY: MERGED + DEPLOYED + CONTINUOUS AUTO_DEMO ARMED (Nuno-authorised). 🟢**
  PRs #109 (feature) + #110 (source-aware card name) merged → main `d5ae9b9`; deployed backend `78c9fe8ab61f`
  + listener `f417fd68` + frontend rebuilt (mp-010 card live). Migration strategies/0012 applied in a kill-switch
  window (released after verify). **"Wayond WIM Strategy"** now runs continuously in DEMO alongside Wayond Auto
  Demo (both live). TI Signals chat `-1004480146594` (listener account NunoRAmaral already a member; parser 6/6);
  Wayond asn#7 bound `wayond`, WIM Strategy#8/asn#8 bound `ti_signals` on demo acct#1 (SignalSourceConfig 0.06,
  cert MEDIUM); watermark=14 → catch-up processed=0 (no replay); 有効期限 expiry enforced fail-closed; source
  routing verified independent (`effective_mode → AUTO_DEMO armed`: wayond→#7, ti→#8); order_check dry-run retcode
  0 / no order_send; 3 legs shared-SL/unique-TP proven. Global auto=True mode=DEMO kill=False; VPS-side, no
  Claude/laptop dependency. Rollback: `:rollback-preWIM` images + `~/backups/preWIM-*.sql.gz`; TI-only disarm =
  pause asn#8. Notion evidence: GFX-EVD-WAYOND-WIM-STRATEGY-DEPLOY-ARM. E3 live (real-money) still RED.
  _(Prior Phase-A code-only entry superseded by this deployment.)_
- **2026-07-14 — WAYOND-WIM-STRATEGY (Phase A): a second Telegram signal-copy strategy — CODE ONLY, repo branch, NOT deployed/armed. 🧩**
  New "Wayond WIM Strategy" sourced from the **TI Signals** Telegram channel (provider slug `ti_signals`),
  mirroring the Wayond auto-demo, with a marketplace card + a manual enable/disable. Additive backend +
  frontend on branch `feat/wayond-wim-strategy`. **(1)** New `ti_signals_v1` parser
  (`intelligence/ti_signals_source.py`, registered in `signal_intake/parsers.py`) for the
  `🔔 XAUUSD BUY (M15) / Entry: a-b (mid m) / SL: / TP1..3` format — line-anchored, real-timeframe-gated,
  quarantines ambiguous entries, update-markers-first. **(2)** Source-scoped auto-routing
  (**ADR-0011**, Amber): new `StrategyAssignment.signal_source` (migration `0012`, additive) + a fail-closed,
  back-compatible `_resolve_target(mode, source)` so Wayond→Wayond and TI→WIM route independently; the live
  single-Wayond path is unchanged while `signal_source` is unset. Claim-detection is unscoped (disabling by
  is_active/stage/mode/account never re-routes), and routing now also requires `account__is_active`.
  **(3)** Marketplace card `mp-010` (frontend `MARKETPLACE_SEED` + backend `MARKETPLACE_STRATEGIES`) with a
  dedicated `signal-copy/status` + `signal-copy/toggle` that PAUSE/RESUME an already-armed AUTO_DEMO
  assignment (never arm; disable is a reliable kill; owner+account authz; generic Assign rejects signal-copy
  templates). **Adversarially reviewed** (20-agent sweep → 11 confirmed defects, all fixed + regression
  tested; focused re-verify → 2 residual unbound-fallback holes, closed by a multi-source fail-closed
  guard + a Phase-B "bind Wayond first" requirement). Tests: `501` green (execution+strategies+signal_intake);
  frontend lint 0 errors + build OK. **Phase B (RED, Nuno's gate, NOT done):** bind Wayond assignment to
  signal_source="wayond" FIRST; TI channel numeric chat-id + listener join;
  create prod provider/source-config/AUTO_DEMO-assignment rows; deploy the router change in a kill-switch
  window; arm + verify. E3 real-order posture unchanged (still RED).
- **2026-07-06 — E3-DEPLOY-AND-PREFLIGHT: production brought up to current main (`e69c144`) WITHOUT enabling E3. 🚀**
  Deployed the full undeployed stack (prod backend was 36 commits behind at `cb2108c`/#56 → now `e69c144`/#93:
  auto-shadow, close-monitor, outcome-router, notification dispatcher, dry-run transport, E3 demo-promotion,
  AUTO_DEMO router, monitor-chain). **Kill-switch window** protected live strategy trading: tagged rollback
  image `:rollback-preE3`, took a verified pre-migration `pg_dump` (1.28 MB), engaged kill switch + paused
  scheduler crons + waited for in-flight to settle, applied **9 additive migrations** (trading 0008; execution
  0009–0014; signal_intake 0007; strategies 0011 — `migrate --plan` confirmed additive-only, no destructive
  op), rebuilt + force-recreated `guvfx-backend` + `guvfx-mt5-trade-ingest-worker` + `guvfx-mt5-shadow-worker`
  on the new shared image (`8a55b0cacf45`), restored crons, released kill switch. Installed the monitor-chain
  cron. **All 14 VERIFY points PASS; every default stayed safe:** provider `wayond` ONBOARDING/un-armed,
  `auto_execution_enabled=False`, `signal_execution_mode=SHADOW`, 0 active AUTO_DEMO assignments, dispatch
  OFF, 0 Wayond ExecutionJobs, 0 `order_send`; existing shadow dry-run still PASS (job #68, no order); listener
  (separate image) + frontend + validate-worker untouched; API 200. **Nothing armed/enabled — E3 remains RED.**
  Rollback = retag `:rollback-preE3`→`:latest` + recreate (+ restore `pg_dump` if a migration must be undone).
  Evidence `GFX-EVD-E3-DEPLOY-AND-PREFLIGHT.json` (PASS 14/14).
- **2026-07-06 — E3-MONITOR-SCHEDULING: post-trade monitor chain scheduling prepared (repo-only, dry-run). ⏱️**
  New `execution.run_monitor_chain` management command runs the three shipped monitors in dependency
  order in one idempotent pass (`process_closed_trades` → `route_outcomes` → `dispatch_pending`) — it
  adds no execution logic, only wiring. Host-crontab overlay `deploy/monitor-scheduler/`
  (`crontab.monitor`, idempotent `install_monitor_cron.sh`, `verify_monitor_chain.sh`, runbook) matches
  the existing h1/m5/h4 scheduler pattern. **Safe at defaults:** internal records only; no order, no
  Telegram send (dispatch behind `NOTIFICATION_DISPATCH_ENABLED`, default OFF; transport dry-run —
  nothing transmitted), no WIMS. **Not deployed by merging** (install is a one-liner on the prod host).
  10 chain tests (empty-safe, in-order pipeline, idempotent, resilient, no-order/WIMS/transmit boundary,
  static AST); full backend suite 466 green; no migration. Follows E3-DEMO-PROMOTION (PR #92, `0fd36b1`).
  E3 remains RED.
- **2026-07-06 — E3-DEMO-EXECUTION-PROGRAMME: E3 roadmap (planning only); ~62% complete. 🗺️**
  Planning/architecture review only (no code, no deploy, no arming). New
  [docs/E3_ROADMAP.md](E3_ROADMAP.md) from a 6-agent read-only sweep of the current code + prod state.
  **Key finding: E3 needs no new execution engine** — the real order_send path already runs in prod
  for the strategy schedulers (`ExecutionJob PLACE_ORDER → trade-ingest worker → bridge /mt5/order →
  order_send → real demo ticket`), SYNC_POSITIONS auto-enqueue is DONE (views.py:390), and the whole
  close→outcome→candidate chain + monitors exist. **~62% complete.** Remaining engineering (~5 small/
  medium, repo-only, fail-closed): `SignalExecutionMode.DEMO` enum, `promote_plan_to_demo_jobs`, DEMO
  real-order payload, **populate `Trade.correlation_id` in upsert_trades (CRITICAL linkage)**, auto_router
  AUTO_DEMO wiring. Hard blockers are Nuno-only governance: Blueprint-06 ratification + recorded E3
  sign-off + risk-cap/node decisions. Ops: 3 monitor crons + deploy-to-shared-image (kill-switch window)
  + worker/node/bridge preflight; DB-backup + bridge-SPOF risk-accept for a supervised pilot. Real
  Telegram transport NOT on the critical path (dry-run suffices). 7-packet sequence to the first demo
  trade. **E3 RED.**

- **2026-07-06 — GFX-MIGRATION-READINESS: assessment + checklist; migration BLOCKED on GFX aging. 📋**
  Readiness/prep only (no migration, no Telegram login, no secret handling). New
  [docs/GFX_MIGRATION_READINESS.md](GFX_MIGRATION_READINESS.md): go/no-go assessment + gate
  checklist + consolidated procedure (references WAYOND_LISTENER_MIGRATION.md + DEPLOY_ISOLATED.md).
  **Verdict: NOT READY.** GFX (id 8661920471, @guvfx, DC5, real SIM, 2FA on, Wayond member) is only
  **~1 day** into its clean-aging window (last API login 2026-07-05; every login resets the clock +
  raises ban risk). Needs 7–14 clean days with NO API logins → earliest hardened attempt ~2026-07-12,
  ideally ~2026-07-19. Gates met: 2FA, Wayond membership/visibility. Gates pending: aging, session
  mint + persistence (reuse/15min/1h). Migration = secret swap + container recreate (no code change);
  rollback = revert the 3 TELEGRAM_* lines to personal + recreate. Personal-account exception stays
  live until GFX proven ≥1h post-cutover. Listener still read-only, provider un-armed. E3 RED.

- **2026-07-06 — AUTO-SHADOW-FOUNDATION: config-armed auto-router shipped, DISABLED BY DEFAULT (repo-only). ✅**
  Implements steps 1-3 of the ratified auto-execution architecture (PR #82). Merged main `f2ed0fc`
  (PR #83). Additive schema, safe defaults: `ExecutionControl.auto_execution_enabled`=False,
  `StrategyAssignment.execution_mode`=MANUAL, `ParserProfile.certification_level`=LOW. Fork =
  `signal_intake.signals.signal_acquired` (send_robust, new messages only) at the end of
  `acquire_message`; `signal_intake` never imports `execution` (one-way preserved); `execution.apps`
  connects the receiver. `execution/auto_router.py`: `effective_mode()` = AND of config gates (auto
  flag + SHADOW mode + kill-off + provider ARMED + source armed + certification≥MEDIUM + unique
  AUTO_SHADOW assignment); **edited signals hard-excluded**; fail-closed on any exception. Armed path
  reuses `approve → plan_demo_execution → promote_plan_to_shadow_jobs` → **PLACE_ORDER_SHADOW only**
  (no `order_send`, no executable job type). 21 tests; **full backend 382 green**; secret-scan +
  governance pass. Adversarial 4-lens boundary review = **GO** (no must-fix); hardened per its nits.
  Not deployed, not armed, no production behaviour change. **E3 RED.** NEXT auto milestones =
  close-monitor + profit-only Telegram, then auto-demo (real order_send — RED, own gated packet).

- **2026-07-05 — OPERATIONS-MODE: programme shifted to Operations Mode; Operations Dashboard created. 📋**
  Priority order is now stability → monitoring → observability → reliability → recovery → security →
  features. Created [docs/OPERATIONS_DASHBOARD.md](OPERATIONS_DASHBOARD.md) as the operational source
  of truth (all 11 prod containers + Windows MT5 box, deploy model, secrets map, monitoring state,
  backup/recovery, risk register, maturity). Read-only estate review (host snapshot + 7-agent repo
  analysis). Verdict: **"functional but pre-operational."** Top RED findings, each evidence-based:
  **(1) NO automated DB backup** (verified: no cron ubuntu/root, nothing in /var/backups, newest dump
  2026-02-19 ~4.5mo stale, no off-host) — total data-loss SPOF; (2) whole estate on one VPS (single
  Postgres/Traefik/Tailscale/Windows-bridge, no redundancy); (3) 9/11 containers have no healthcheck +
  trivial /health; (4) no confirmed alert delivery (RX-2 `reliability_tick` runs every min but sink
  unconfirmed); (5) exposed secrets un-rotated + password reuse (Nuno-held); (6) MT5 bridge SPOF
  (manual/autologon). Recommended next packet: **BACKUP-RECOVERY-BASELINE**. No production change; E3 RED.

- **2026-07-05 — WAYOND-LISTENER-GO-LIVE-TEMP-PERSONAL: listener DEPLOYED to production (isolated, acquisition-only). ✅**
  The read-only Wayond listener is **LIVE in prod** under the authorised temporary exception
  (personal-account session; target stays GFX). Nuno executed on the VPS with Claude guiding
  each step. **Fully isolated deploy** — the shared trading image `guvfx-prod-guvfx-backend`
  (used by `guvfx-backend` + trade-ingest + shadow workers) was **never rebuilt/restarted**:
  the listener image (`guvfx-wayond-listener:latest`) was built from a separate source dir
  (`/home/ubuntu/guvfx-listener-src`) + separate tag. Additive `signal_intake` migrations
  **0003–0006** applied to the prod DB (adversarially verified GO via a 3-lens Workflow: only
  those 4, no cross-app pull-in, running old-image backend unaffected; live `--plan` confirmed).
  Preconditions met: personal account **2FA on** (session mint prompted for password), fresh
  session **persisted** (`authorised=True` on reuse), stored only in the prod secret store
  (`/home/ubuntu/guvfx-prod/wayond-listener.env`, 600), never printed/committed. Container
  **`Up (healthy)`**; logs `connected (read-only)` → `catch-up processed=117` → `state=listening`.
  **Execution boundary proven:** provider `wayond` = **ONBOARDING (un-armed)**; all **117**
  messages `DROPPED_NOT_ARMED` (seen, zero intaken); **0 PendingSignalApproval**; ExecutionJob
  = 48 pre-existing (listener has no `execution` path → **0 created**). Env gotcha found+fixed:
  `docker run --env-file` mangles the quoted prod `.env` (and appuser can't read the 600 file) →
  captured the **resolved** creds from the running backend instead (documented in
  `DEPLOY_ISOLATED.md`). Rollback = single `docker rm -f guvfx-wayond-listener` (isolated).
  No order_send, no E3, no arming, no auto-approval, no trading-service change. **E3 RED.**
  NEXT: migrate to an aged **GFX** session (session swap + container recreate, no code change).

- **2026-07-05 — TEMPORARY-PRODUCTION-ACCOUNT-DEPLOYMENT: listener deploy artefacts finalised (repo-only; deploy is operational).**
  Prepared the read-only listener for a PRODUCTION deploy under the authorised temporary
  operational exception (personal-account session while GFX ages; target stays GFX). Repo work
  (Claude): `deploy/wayond-listener/Dockerfile` (backend image + Telethon); finalised
  `docker-compose.wayond-listener.yml` (build, `--live --health-file`, healthcheck via new
  `check_wayond_listener` command, json-file log rotation, `restart: unless-stopped`, no ports);
  listener liveness heartbeat (`write_health` + periodic loop on the client loop, `--health-file`);
  production `RUNBOOK.md` (2FA prereq → fresh session → secret store → deploy → health/observability
  → un-armed provider → rollback); `docs/WAYOND_LISTENER_MIGRATION.md` (Personal→GFX = new session
  + secret swap + restart, NO code changes). +4 tests (write_health atomic/no-raise, healthcheck
  fresh/stale/missing). **The actual deploy is operational — requires Nuno (prod access + a fresh
  2FA session mint); Claude cannot deploy or log into Telegram.** Listener stays acquisition-only,
  provider UN-ARMED, no execution, no order, no auto-approval. 360 backend tests green. E3 RED.

- **2026-07-05 — LIVE-VALIDATION-CLEANUP-AND-READINESS: acquisition track LIVE-VALIDATED + cleaned.**
  Consolidation. Live validation succeeded on REAL Wayond via Nuno's aged personal account as a
  TEMPORARY engineering account: listener connected read-only, caught up **117 live messages**,
  classified each (ENTRY_SIGNAL/UPDATE/UNKNOWN/QUARANTINED), heartbeat=listening, dry-run wrote
  NOTHING, no provider armed. Cleanup VERIFIED (all read-only checks): `~/.guvfx/` empty (all
  session files deleted); no `.session` credential tracked in git; no StringSession VALUE
  committed (only env-var refs); dev DB fully clean (0 providers, 0 ARMED, pers-val gone, 0 rows
  in AcquiredMessage/PendingApproval/SignalUpdate/MessageAmendment); `main` clean at 9743e43.
  Personal validation session revoked by Nuno. **Acquisition track is feature-complete, hardened,
  fixture- AND live-validated.** The ONE remaining gate to a production listener: an AGED GFX
  session that survives reuse (age 7–14 days clean, then one hardened attempt — Phase 2 proved
  the code holds a session on a trusted account). No repo behaviour change, no deploy, no arming,
  no order. E3 unaffected (RED).

- **2026-07-05 — TELEGRAM-SESSION-VALIDATION-STRATEGY: Phase 2 first (engineering validation account).**
  GFX has aged only ~2 days since the 2026-07-03 kills (below the 3–4 day floor) and the packet
  allows ONE login attempt — so Nuno chose to NOT spend the GFX shot now: validate the LIVE
  pipeline via a TEMPORARY engineering validation account now, and retry GFX properly-aged later.
  New governance doc `docs/ENGINEERING_VALIDATION_ACCOUNT.md` (temporary/non-production/no-secrets/
  no-arming/read-only/revoke-after). Phase-2 validation is operational (Nuno runs the live login —
  RED credential, interactive): provision the engineering account (separate 0600 session file,
  frozen device fingerprint matching the listener), verify persistence (get_me + reload + survives
  reuse via the scratch diag/verify scripts, now SESSION_PATH-configurable), then
  `run_wayond_listener --live --dry-run` (preview only, no writes, no arming). GFX Phase-1 attempt
  DEFERRED (ages for a proper single shot in ~1–2 weeks). No repo behaviour change, no deploy, no
  arming, no order. E3 unaffected (RED).

- **2026-07-04 — SIGNAL-ACQUISITION-LISTENER-DRYRUN-VALIDATE: end-to-end fixture validation (repo-only, no Telegram).**
  Proves the repo-built listener end-to-end against the CERTIFIED corpus as fixtures (no
  Telegram, no connect). New `listener/fixtures.py` `corpus_to_fixtures` (derives listener
  message dicts from the 21 certified real messages — real text + demo transport metadata,
  nothing fabricated) + `dump_wayond_fixture` command (writes a fixture JSON for
  `run_wayond_listener --fixture`). New `tests_listener_validate.py` (5 tests): dry-run
  writes NOTHING (21 previews: 8 ENTRY_SIGNAL / 10 UPDATE / 3 UNKNOWN); replay → 21
  AcquiredMessages (8 INTAKEN, 10 UPDATE, 3 QUARANTINED), watermark advances to the last id,
  edited entry surfaced flagged + PENDING (never auto-traded); second replay idempotent
  (deduped); certification stays CERTIFIED; replay creates **no ExecutionJob**. 361 backend
  tests green. Fixture-mode only — no login/session/API call, no deploy, no arming, no order.
  E3 unaffected (RED).

- **2026-07-04 — SIGNAL-ACQUISITION-LISTENER-BUILD: read-only Telegram listener (repo-only, NOT connected).**
  Builds the listener adapter in-repo so deployment is fast once the aged GFX session is
  ready — NO real Telegram login/session/API call, fake-Telethon tests only. New
  `signal_intake/listener/` package (Telethon-FREE, pure): `normalize.py` maps a Telethon
  message OR a fixture dict to the dispatcher dict `{message_id, chat_id, text, date,
  reply_to_message_id, edit_date, media}` (media = a small REFERENCE, never bytes);
  `adapter.py` `WayondListener` — provider lookup by chat_id, `acquire_raw` (feeds ONLY
  `acquire_message`; dry-run previews via `classify` without writing), watermark
  `catch_up` (iter_messages min_id), flood-wait handling (sleeps requested seconds,
  detected by class name — no Telethon import), heartbeat logging, and `run(client,
  events)` wiring read-only NewMessage + MessageEdited handlers (client/events injected;
  the single lazy Telethon import lives in the command). New `run_wayond_listener` command
  (default fixture/dry-run; `--live` guarded, needs env session + creds, never exercised by
  tests). Deploy skeleton `deploy/wayond-listener/` (compose service + runbook) — NOT
  deployed; gated on an aged authorised session. 18 fake-Telethon tests incl. a boundary
  proof (no execution import, no send/download call, sink = acquire_message only). 348
  backend tests green. No listener run, no deploy, no arming, no order. E3 unaffected (RED).

- **2026-07-03 — WAYOND-EDIT-DIFF: immutable edit-diff handling (repo-only, no order).**
  Closes the last edit blind spot before the listener. New `MessageAmendment` model
  (migration 0006) — an **immutable linked ledger** of an edit to an already-acquired
  message: `original` FK (never overwritten), `edited_text`, `edit_date`, `reparsed_kind`,
  `changed_fields` diff, `approval_reflagged`, unique `(original, edit_hash)` (idempotent).
  Dispatcher (`acquisition.py`): when an edit (`edit_date`) or changed body arrives for an
  existing `(provider, message_id)`, `_record_amendment` re-parses the edited text, diffs
  entry/SL/TP vs the original approval, and — if changed — **flags that approval
  `source_edited=True` for human RE-REVIEW (never auto-applies the edited values, never
  reverts/actions)**; an edited update records an **amended `SignalUpdate`** (record-only).
  True unchanged duplicates still dedup (no amendment). Admin: read-only amendment ledger.
  +6 tests (same-values→amendment-no-reflag, SL-change→reflag+original-value-preserved,
  idempotent, amended-update-record-only, true-dup→no-amendment) + ADR-009 allowlist updated.
  336 backend tests green; corpus still CERTIFIED (parser/corpus untouched); ADR-009 boundary
  intact. Repo-only. E3 unaffected (RED).

- **2026-07-03 — WAYOND-EDIT-MEDIA-DISPATCHER: implement ratified edit/media/reply policy (repo-only, no order).**
  Implements the policy ratified in PR #72. Dispatcher (`acquisition.py`): **media is now
  EVIDENCE, not a hard blocker** — a text-bearing media message is parsed (media reference
  retained in `raw_payload.media_evidence`; bytes never stored); a **screenshot-only** message
  (media, no parseable text) → QUARANTINED `media_only`. **Edited** messages are never
  auto-intaken: an edited tradeable signal → the existing human-approval gate (INTAKEN,
  `reason=edited_review`) FLAGGED via new `PendingSignalApproval.source_edited` (migration
  0005, admin list/filter/readonly) — still human-gated, never auto-traded; an edited update
  → recorded `SignalUpdate` (`raw_payload.edited=true`), never acted. **Reply-quoted updates**
  link to the originating `AcquiredMessage` via `reply_to_message_id`
  (`raw_payload.origin_acquired_id`, soft link). Originals immutable (an edit is a new record).
  Certification `classify()` updated to mirror the new policy (edit/media no longer force
  quarantine; only no-text does) + drift guard extended (screenshot-only case). Corpus V1
  relabelled: edited EURGBP entry QUARANTINED→ENTRY_SIGNAL, edited AUDCAD update
  QUARANTINED→UPDATE, 4 position-screenshot updates now `media:true` (still certify UPDATE).
  Corpus CERTIFIED (21, 0 unsafe/fail), confidence MEDIUM (QUARANTINED+UNKNOWN coverage now
  absent — edited msgs no longer quarantine; no screenshot-only/malformed real message).
  +5 dispatcher tests (edited-entry-flagged / media-only-quar / media+text-parsed /
  edited-update-recorded / reply-link). 285 signal_intake+intelligence+execution tests green.
  ADR-009 boundary intact (no execution import, no order_send). Repo-only. E3 unaffected (RED).

- **2026-07-03 — WAYOND-EDIT-AND-MEDIA-POLICY: dispatcher policy DESIGN (PROPOSED, no code).**
  Design-only governance doc `docs/WAYOND_EDIT_MEDIA_POLICY.md` resolving how the pipeline
  should treat edited / media-bearing / reply-quoted Wayond messages (exposed by corpus V1).
  Grounded in `acquisition.py`: no entry is ever auto-traded (PENDING approval + RBAC),
  updates are never acted on, and dedup-by-message_id silently swallows edits to
  already-ingested messages. Recommended MVP: **media → evidence not a hard block** (parse
  text-bearing media; quarantine screenshot-only), **edited entries → human review /
  edited updates → recorded** (never overwrite the immutable original), **reply-quoted
  updates → linked via reply_to_message_id**; edit-diff detection deferred. Challenges the
  PM default where the approval gate makes "quarantine media entries" over-conservative,
  and flags that scope-item-10 (edit changes entry/SL/TP) is only partly achievable under
  current dedup. Amber change → **Nuno ratification required before any dispatcher code**.
  GOVERNANCE PR held open. No code, no dispatcher change, no order. E3 unaffected (RED).

- **2026-07-03 — WAYOND-CORPUS-SEED-FROM-SCREENSHOTS: corpus V1 from real messages + parser fixes (repo-only, no order).**
  Extracted **21 real Wayond messages** from Nuno's screenshots (24 Jun–02 Jul) into the
  certified corpus (`wayond_corpus.json`) — 7 entries (6 BUY + 1 SELL), 9 updates (TP-hit /
  move-SL / SL-hit), 2 edited (quarantined), 2 chatter, 1 NFP warning. Certification surfaced
  **2 real parser gaps**: (1) SELL messages use `STOP LOSS:` / `TP1:` with COLONS (BUY do
  not) → the `Stop Loss\s+<num>` regex MISSED the real SELL entry (UNSAFE/FAIL); (2) `SL hit`
  updates were UNKNOWN (DEGRADED). Fixed with minimal, targeted parser changes
  (`intelligence/telegram_source.py`): optional colon in `_SL_RE`/`_TP_RE`, new `_SL_HIT_RE`
  → SL_HIT update. **Confidence LOW→MEDIUM** (0 unsafe, 0 fail, 0 degraded; only UNKNOWN
  coverage missing — no malformed message was in the screenshots). Finding flagged: Wayond
  EDITS some signals (EURGBP entry, AUDCAD update) → edit guard drops them; and many TP-hit
  updates carry MT5 position screenshots (classified by text; media handling is a dispatcher
  concern). Every extracted message is now a permanent regression case; +explicit parser tests
  for the SELL colon format + SL-hit. 115 signal_intake+intelligence tests green, no
  regressions. Repo-only. E3 unaffected (RED).

- **2026-07-03 — WAYOND-CORPUS-SEED-READY: real-message intake workflow (repo-only, no order).**
  Removes friction from seeding the certification corpus. New `signal_intake/staging.py`
  — `parse_paste` (split on `---`, optional leading `@type/@edit/@media/@reply/@stale/@id`
  directives), `stage_entries` (classify + PROPOSE type from the parser's observed result
  + flag needs-review: unconfirmed / a proposed trade / a signal-shaped message NOT read
  as tradeable), `promote` (append ONLY confirmed entries; skip unconfirmed/duplicate/
  bad-type). New `stage_wayond` (paste→draft, never the permanent corpus) and
  `promote_wayond` (reviewed draft→corpus) commands. `certification.py` gains
  `certification_confidence()` (LOW until ENTRY_SIGNAL+UPDATE have real PASSING examples;
  MEDIUM partial; HIGH full coverage) surfaced by `certify_wayond`. NO fabricated messages
  — proposals are review aids, ground-truth `expected_type` is Nuno's; only confirmed real
  messages promote. 14 new tests (paste parsing, staging/review flags, promote confirmed-
  only + dedup, confidence levels). Real corpus confidence = **LOW** (only the 1 WARNING).
  `docs/WAYOND_CERTIFICATION.md` documents paste format + commands. 79 signal_intake tests
  green. Repo-only. E3 unaffected (RED).

- **2026-07-03 — WAYOND-PARSER-CERTIFICATION: replay + certification framework (repo-only, no order).**
  Permanent regression suite that certifies the `wayond_v1` parser against **real**
  Wayond messages (no Telegram, no session, no listener, no order). New
  `signal_intake/certification.py` — a pure `classify()` mirroring the dispatcher's
  content precedence + a `_verdict()` whose only UNSAFE outcomes are a *missed*
  ENTRY_SIGNAL or a non-signal *read as* tradeable; `build_report()` over a corpus.
  New `wayond_corpus.json` (**real observed messages only**, seeded with the one
  genuinely-seen message — the "NFP today at 14:30 CET" WARNING — which certifies as
  safely quarantined). New `certify_wayond` command (prints report; exits non-zero on
  any UNSAFE/FAIL → CI-gate ready). Taxonomy: ENTRY_SIGNAL / UPDATE / WARNING /
  CHATTER / STALE / QUARANTINED / UNKNOWN. 11 tests incl. a **drift guard** proving the
  pure classifier agrees with the *real* dispatcher (`acquire_message`) on the safety
  group. Parser UNCHANGED (no real message required a change yet). 65 signal_intake
  tests green. Corpus grows as Nuno supplies messages; `docs/WAYOND_CERTIFICATION.md`
  is the operator guide. Repo-only. E3 unaffected (RED).

- **2026-07-03 — TELEGRAM-SESSION-RUN outcome + device-fingerprint hardening (repo-only, no order).**
  Ran the provisioning helper against the real dedicated **GFX** account (Nuno's hands).
  Login succeeded and a valid 0600 `StringSession` was minted, but Telegram **de-authorised
  it server-side within minutes** and logged the account out everywhere — reproducible with
  2FA OFF *and* ON. Root cause = brand-new account anti-abuse, **not** a code bug (session
  string verified complete: `has_auth_key=True`, `authorised=False` on reuse). Account is a
  real eSIM and recovers via official-app SMS re-login (not banned). `verification_result =
  FAIL/BLOCKED`; full trace in memory `project-telegram-session-deauth`. Remediation = age
  the account 7–14 days + stable device fingerprint, then retry. Hardening shipped here: the
  provisioning command now passes an **env-driven, stable device fingerprint**
  (`TELEGRAM_DEVICE_MODEL/SYSTEM_VERSION/APP_VERSION`, defaults applied) to `TelegramClient`
  instead of Telethon's defaults (which flag fresh accounts) — additive, +2 tests (15 total).
  Runbook updated with the aging + fingerprint + IP-consistency guidance. **No listener, no
  ingestion, no provider arming, no deploy, no order.** E3 unaffected (RED).

- **2026-07-03 — TELEGRAM-ACCOUNT-PROVISIONING-HELPER: interactive session generator (repo-only, no login run).**
  Safest/fastest path for Nuno to mint + verify the dedicated **GFX** Telegram account's
  Telethon StringSession. New `provision_telegram_session` management command
  (`signal_intake/management/commands/`): reads `TELEGRAM_API_ID/HASH` from env
  (never CLI/never logged), **lazy-imports** Telethon (backend/image stay lean —
  Telethon lives only in new `backend/requirements-telegram.txt`), logs in
  interactively (Nuno types the code Telegram sends — no 2FA yet, deferred),
  verifies identity via `get_me()` + optional read-only Wayond check
  (`get_entity` + one `get_messages(limit=1)` → latest id only, no content),
  prints **only safe metadata** (telegram user id, display name, username, chat
  title, chat id, latest message id — **never phone, never session**), and writes
  the session to a **600-mode** file (default `~/.guvfx/telegram_gfx.session`).
  The session is **NOT printed** unless an explicit `--print-secret` flag is given,
  which fences it in two loud SECURITY-WARNING banners. Cleanup/revoke note printed
  (terminate session on the GFX account → re-run; enable 2FA after verification).
  Operator runbook `docs/TELEGRAM_PROVISIONING.md`. 7 new tests (chmod-600,
  print-secret gating both branches, metadata excludes phone/session, missing-creds
  + missing-Telethon guards) — all run **without** Telethon or any real login.
  **Repo-only — no listener, no ingestion, no provider arming, no deploy, no order.**
  E3 unaffected (RED).

- **2026-07-01 — SIGNAL-ACQUISITION-MVP-CORE: provider platform Phase 1 (repo-only, no order).**
  The acquisition core (no Telegram/listener/session). New `signal_intake` models
  `SignalProvider` (status lifecycle ONBOARDING/ARMED/PAUSED/INACTIVE/RETIRED,
  chat-id trust boundary, per-provider window), `ParserProfile`, `AcquiredMessage`
  (append-only ledger + `(provider,message_id)` dedup key), `SignalUpdate`
  (recorded-not-acted); nullable `PendingSignalApproval.provider`; additive migration
  `0004`. New `signal_intake/parsers.py` registry (`wayond_v1` wraps the deployed
  Wayond parser) and `acquisition.py` **pure fail-closed dispatcher** `acquire_message`
  (dedup → armed → 5–10 min staleness → edit/media/empty guard → parser dispatch →
  route: tradeable→intake / update→recorded / else→quarantine → watermark +
  last_signal_at). `onboard_provider` command; admin (providers editable, ledgers
  read-only). The dispatcher imports **only** signal_intake (+ the shared parser) —
  never `execution` (AST-guarded), never `order_send`. Existing manual ladder
  unchanged; `intake_parsed` additively accepts a provider. 14 new tests (intake,
  dedup, stale, edit/media/empty/unknown quarantine, update, non-armed drop, unknown
  parser fail-closed, watermark, onboard, boundary). 203 signal_intake+execution
  tests green on local Postgres. Repo-only — **NO deployment, no listener, no order.**

- **2026-07-01 — SEC-CREDENTIAL-ROTATION: credential-lifecycle audit + rotation framework (repo-only, no order).**
  Last pre-E3 must-fix. **Repo-only + docs** — no prod secret rotated, no secret/`.env`
  printed (only credential *surfaces* reviewed). New `core.audit.log_credential_event`
  (`CREDENTIAL_CREATED/ROTATED/REVOKED`, secret-sanitising, fail-open) wired into
  `provision_shadow_worker` (create/rotate/revoke now audited — item 8, closes the
  WorkerIdentity-lifecycle gap). `docs/CREDENTIAL_ROTATION.md` covers all 10 items:
  redacted secret inventory (S1–S7, exposed ones flagged for Nuno rotation),
  zero-downtime worker-token dual-identity rotation, agent-token 2-sided rotation,
  Fernet `MultiFernet` re-encrypt approach, **legacy `X-Worker-Token` disablement plan**
  (`ENABLE_LEGACY_WORKER_TOKEN` defaults `true` — documented, NOT silently flipped),
  emergency revoke, leak-incident playbook, downtime summary, and the Nuno-held prod
  actions. 4 new tests (create/rotate/revoke audited, no secret in metadata, fail-open).
  190 execution+signal_intake+core tests green on local Postgres. No migration, no
  order_send, no deployment, no credential change.

- **2026-07-01 — E3-APPROVAL-RBAC: dedicated signal-reviewer permission (fail-closed, no order).**
  Pre-E3 must-fix (gap Area 6/7). Approving/rejecting a signal now requires the
  dedicated `signal_intake.review_signals` permission — plain Django-admin/staff
  access is no longer sufficient. Service layer enforces fail-closed
  (`services.can_review`: None/inactive/unauthorised/error → deny) with a persisted
  `APPROVAL_DENIED` audit written BEFORE the atomic block (survives the raise);
  admin approve/reject actions are hidden from unauthorised staff (Django action
  `permissions=["review"]`) with the service check as defence-in-depth. Who
  approved/rejected is recorded (reviewer FK + SIGNAL_APPROVED/REJECTED audit actor).
  New `manage.py grant_signal_reviewer <user> [--revoke]` (idempotent). Migration
  `signal_intake.0003` (Meta permission + audit event choice). **Behaviour change
  (intended):** unauthorised approvals now fail — operators must be granted the
  permission (E3 checklist item). 10 new tests; 182 execution+signal_intake tests
  green on local Postgres. No order_send, no deployment.

- **2026-07-01 — E3-NODE-ASSIGNMENT-ENFORCEMENT: terminal-node gate + audit (flag-gated, no order).**
  Pre-E3 must-fix (gap Area 5/8). Promotion now optionally requires the account to
  have an operator-declared **ACTIVE** `TerminalNode`: new
  `risk_controls.node_assignment_block_reason` (control 0) inside the fail-closed
  `evaluate_promotion_risk` — blocks `account_node_unassigned` / `node_not_active`
  with the persisted `PROMOTION_REJECTED` audit. **Flag-gated `RISK_REQUIRE_TERMINAL_NODE`,
  default OFF** (prod accounts currently ride the legacy null-node route — behaviour
  preserved; enable at E3 after the audit passes). New read-only
  `manage.py audit_node_assignments [--strict]` reports PASS/FAIL per account (the
  pre-E3 checklist item). 6 new tests (flag-off unchanged, unassigned/draining
  blocked + audited, active promotes with node snapshot, audit report + strict exit);
  172 execution+signal_intake tests green on local Postgres. No migration, no
  order_send, no deployment.

- **2026-07-01 — E3-RUNTIME-RISK-CONTROLS: pre-E3 runtime risk gates (shadow-only, no order).**
  Additive, fail-closed risk controls required before any demo-live path. New
  `execution/risk_controls.py` (`evaluate_promotion_risk`, pure/fail-closed) wired
  into `signal_promotion._validate`: per-account + per-symbol exposure, max
  open-positions/active-jobs, daily drawdown, and concurrent-position enforcement —
  each blocks via `PromotionRejected` (persisted `PROMOTION_REJECTED` audit). Exposure
  counts BOTH paths on the shared account (open `Trade`s + `PROMOTED`-plan leg lots,
  per Blueprint 06). Runtime staleness re-check added to the worker's
  `handle_shadow_job` (refuses a stale shadow job before `order_check`); `signal_timestamp`
  propagated into the shadow payload. No `order_send`, no E3 LIVE mode, no kill-switch
  change; within-limit fresh promotions and timestamp-less dry-run jobs are unaffected.
  10 new tests (each control blocks + clean promotes + fail-closed + worker staleness);
  166 execution+signal_intake tests green on local Postgres. No migration. Caps are
  env-overridable — see `backend/execution/RISK_CONTROLS.md`. Repo-only — **NO deployment**.

- **2026-07-01 — 006D-TZ-PROBE: broker-server timezone verified UTC+3 (summer), read-only, no order.**
  Nuno-authorised read-only probe (Option A): compared a fresh EURUSD M1 server-time
  bar (existing `/mt5/snapshots/rates`) against NTP-synced UTC on TradersWay-Demo
  (acct 1121106). Result: server = **UTC+3** (EEST) — raw diff 10776 s ≈ 3h, fresh
  bar (24 s residual, market open), NTP-synced host, VALID. No order/order_check/
  account change/restart/code change. Evidence: `docs/evidence/broker_timezone_evidence_v1.md`.
  **DST caveat:** summer offset only; re-probe after the late-Oct-2026 DST transition
  for the winter (likely UTC+2) entry. This clears one of the three E3 hard blockers
  (Blueprint doc 06 + Nuno E3 sign-off remain).

- **2026-07-01 — OPS-OBSERVABILITY-FOUNDATION: execution lifecycle logging + metrics (additive, no order).**
  End-to-end structured visibility for every shadow execution attempt, ahead of E3.
  A single `correlation_id` is minted at signal receipt and propagated
  approval → plan → shadow-job payload → worker (new nullable columns
  `signal_intake.0002`, `execution.0008`; fresh-id fallback for old rows). New
  `core/observability.py` emits single-line JSON to `guvfx.execution.lifecycle`
  and `guvfx.execution.metrics` (root console → stdout → Loki-ready), fail-open.
  9 lifecycle stages instrumented (signal_received → cleanup_complete) across
  `signal_intake.services`, `signal_planning`, `signal_promotion`, `views.next_job`,
  and the worker's `handle_shadow_job`. Metrics: worker_claim_latency, shadow_queue_depth,
  mt5_response_latency, validation_success/failure (→ success rate downstream),
  execution_duration. NO change to execution/risk/trading logic; no `order_send`;
  the worker AST guard (no order_send / no MetaTrader5) still holds. 9 new
  observability tests (correlation propagation + stage/metric emission); 157
  execution+signal_intake+core tests green on local Postgres. See
  `docs/OBSERVABILITY.md` (schema + deployment + rollback). Repo-only in this
  packet — **deployment is a separate step**.

- **2026-07-01 — EXEC-E2b-PERSIST: managed shadow worker service (repo/infra-only, no order).**
  Converts the ad-hoc `E2b-DEPLOY-D2R` dry-run into a managed, restart-safe form.
  Adds `deploy/shadow-worker/`: a compose service `guvfx-mt5-shadow-worker` that
  `extends` the normal worker (inherits image/volumes/network/shared env), overrides
  ONLY the identity/token/flag (`MT5_SHADOW_WORKER=1`, distinct `MT5_WORKER_ID`,
  token via `${MT5_SHADOW_WORKER_TOKEN}` — no secret committed, fail-fast if unset),
  and adds `restart: unless-stopped`; a `verify_shadow_dryrun.sh` post-deploy check
  (one dry-run job → `order_check` only → asserts no order/ticket/deal, cleans up);
  and a README runbook with deploy + **rollback** notes. Adds
  `manage.py provision_shadow_worker` — idempotent create/revoke of the distinct
  shadow `WorkerIdentity` + `shadow_worker` grant, secret read from env (never a CLI
  arg) and never printed, refuses to reuse the normal worker id. 6 provision tests +
  the shadow-only/order_check guarantees (existing `ShadowPollGateTests` /
  `ShadowWorkerTests`). No change to the normal worker service; no bridge change; no
  migration; **NO production change** (deploy is a separate, gated operational action).

- **2026-07-01 — EXEC-E2b-R2: shadow-only worker claim mode (repo-only, no order).**
  Closes the blocker found at E2b-DEPLOY-D2 preflight: with the R1 code a
  dedicated shadow worker (`MT5_SHADOW_WORKER=1`) still claimed the executable
  `PLACE_TEST_ORDER`/`PLACE_ORDER` types (unconditional in `claim_worker_job`),
  so run persistently it could win a real order and route it to the live
  `order_send` path (→ real demo ticket), failing the D2 no-order gates. R2 makes
  shadow mode **shadow-only**: `claim_worker_job()` now branches — flag ON returns
  `claim_next_job("PLACE_ORDER_SHADOW")` and nothing else (no executable claims,
  no default SYNC); flag OFF keeps the exact pre-E2b 3-claim sequence. A dedicated
  shadow worker therefore **structurally cannot** place an order, and its poll
  rate drops to 1 claim/loop (~30/min at the default 2s sleep — well under the
  100/min throttle, no special sleep config needed). Tests rewritten: shadow mode
  claims only `PLACE_ORDER_SHADOW` / never the executable types / never default
  sync / single claim per loop; normal mode unchanged + short-circuit. 140
  execution+signal_intake tests green on local Postgres. No bridge change, no new
  migration. Worker + tests + docs only — **NO deployment**. Unblocks a re-run of
  E2b-DEPLOY-D2 (persistent shadow worker).

- **2026-07-01 — EXEC-E2b-R1: env-gate shadow-worker polling (repo-only, no order).**
  Fixes the E2b polling regression found during the E2b-DEPLOY-D1 dry-run: the
  worker's unconditional 4th `claim_next_job("PLACE_ORDER_SHADOW")` pushed its
  poll rate (~120/min) over the 100/min request throttle and the live worker
  looped on HTTP 429. The shadow claim is now **opt-in** behind `MT5_SHADOW_WORKER`
  (default OFF): `mt5_trade_ingest_worker` extracts the claim sequence into
  `claim_worker_job()`, which makes the `PLACE_ORDER_SHADOW` claim ONLY when the
  flag is set. The normal worker keeps its exact pre-E2b 3-claim sequence
  (`PLACE_TEST_ORDER` → `PLACE_ORDER` → default SYNC), so its request rate is
  unchanged and below the throttle. The next_job endpoint still independently
  gates shadow jobs on `worker_permissions.shadow_worker`. 9 new poll-gate tests
  (flag default-off / on, sequence unchanged in both modes, shadow claim position,
  short-circuit, env-flag truthy/falsey parsing); the E2b order_check-only /
  order_send-0× guarantees are untouched. 126 execution tests green on local
  Postgres. No new migration. Worker + tests + docs only — **NO deployment**; the
  dedicated shadow worker (flag ON) is deployed only by a separate, gated action.

- **2026-07-01 — EXEC-E2b: shadow worker + bridge mt5.order_check() dry-run (no order).**
  First MT5 execution rung — proves the full pipeline shadow job → worker → bridge
  → MT5 validation while guaranteeing `mt5.order_send()` is NEVER called. Worker
  (`backend/mt5_trade_ingest_worker.py`) gains `handle_shadow_job` + `agent_order_check`
  and a `PLACE_ORDER_SHADOW` claim; for `execution_mode=SHADOW` it POSTs
  `/mt5/order_check` (never the live `/mt5/order`), completes SUCCESS storing the
  validation (retcode/margin/latency — no ticket/deal/order id) or FAILED; LIVE and
  unknown modes fail closed. Bridge (`scripts/mt5_signal_bridge.py`) gains
  `shadow_order_check` + `/mt5/order_check` route: same demo validation
  (is_demo/trade_mode/symbol/lots) and the EXACT SAME MT5 request as
  `execute_demo_order`, then `mt5.order_check(request)` — never `order_send`.
  `execute_demo_order` is byte-for-byte unchanged (additive only). 15 tests
  (mocked MT5): order_check called once / order_send **0×**, shadow request ==
  live request, live path still calls order_send, demo enforcement preserved,
  invalid symbol / market-closed / non-demo / tick fail safely, worker routes
  SHADOW→order_check never live, LIVE/unknown fail closed, SUCCESS stores
  validation no ticket. 132 execution+signal_intake+strategies + governance green
  on local Postgres. No new migration. Backend/scripts only — **NO deployment**;
  no shadow worker runs until a WorkerIdentity is granted `shadow_worker` on the
  production box (a separate, gated operational action). E3 (real demo placement)
  remains gated.

- **2026-06-30 — EXEC-E2a: plan → suppressed, un-claimable shadow jobs (no order).**
  First rung creating real `ExecutionJob` records (under the recorded D17 sign-off),
  but suppressed and un-claimable. `execution.signal_promotion.promote_plan_to_shadow_jobs`
  promotes a PLANNED `SignalExecutionPlan` into one `PLACE_ORDER_SHADOW` job per leg
  (`execution_mode=SHADOW`), linking `ProposedOrderLeg.execution_job`. No order, no
  MT5/`order_send`/`order_check`/agent/network call, no executable PLACE_ORDER job
  (AST guard). Three suppression layers: the SHADOW flag, no deployed consumer
  requests the type, and a new **`next_job` endpoint guard** that serves shadow
  jobs only to a `worker_permissions.shadow_worker` caller (none exists). Added
  `ExecutionControl.signal_execution_mode` (SHADOW gate), `PROMOTED` statuses,
  `PromotionAuditEvent`, idempotency, re-validated gates, operator command
  `promote_plan_to_shadow`. 20 new tests; 142 execution+signal_intake+admin_ops+
  strategies + governance green on local Postgres. Backend only; no worker/bridge
  change, no deployment, no production access/migration. E2b (shadow worker +
  bridge dry-run on the production MT5 box) remains separately deployment-gated.
  Detail: `backend/execution/SHADOW_PROMOTION.md`.

- **2026-06-30 — EXEC-E1b-R2: fail-closed robustness cleanup (no order).**
  From the PR #48 review: `_signal_timestamp` now makes naive parsed timestamps
  timezone-aware (falls back to the aware `created_at`), so a naive Telegram
  date no longer raises `TypeError` during the staleness check; `_hold`/`_void`
  gained the same `IntegrityError`→existing-plan idempotency fallback as the
  PLANNED path; and invalid/NaN/Inf total-lot values now become a clean `HELD`
  (`volume_split_invalid`) instead of crashing. 11 new tests; 95
  execution+signal_intake + governance green on local Postgres. No schema change.
  Backend only; no production access/deploy/migration. E1b's no-order guarantee
  preserved (asserted).

- **2026-06-30 — EXEC-E1b: non-executable multi-leg demo execution plan (no order).**
  Added `execution.SignalExecutionPlan` + `ProposedOrderLeg` (non-executable —
  NOT ExecutionJobs, invisible to the worker claim path), `SignalSourceConfig`
  (per-source `auto_demo_execution_enabled`, default OFF), and `PlanAuditEvent`
  (append-only). Planner `execution.signal_planning.plan_demo_execution` reads an
  APPROVED `PendingSignalApproval`, carries `take_profits` through, splits into up
  to 3 legs (shared SL, one TP/leg) with a deterministic capped volume split,
  holds on missing SL/TP, voids on stale signal, and rejects on
  kill-switch/source-disabled/non-demo/symbol/per-group-cap — creating **no
  ExecutionJob, no order, no listener** (per-group caps, source+message
  idempotency, full signal→plan→leg audit). 27 new tests (incl. static no-order
  AST guard, `ExecutionJob.objects.count()` unchanged, worker-invisible); 84
  execution+signal_intake + governance all green on local Postgres. Operator
  entry: `manage.py plan_demo_execution`. Detail:
  `backend/execution/DEMO_EXECUTION_PLAN.md`. Backend only; no production
  access/deploy/migration. The EXECUTING rungs (E2 suppressed → E3 real demo)
  remain behind Nuno's recorded sign-off per the D17 governance gate.

- **2026-06-30 — EXEC-HARDEN-JOBS-R2: worker-action gating + clean kill-switch handling.**
  Gated the worker-protocol actions `next`(claim)/`complete` on
  `ExecutionJobViewSet` to validated worker credentials (or staff) via a new
  `IsWorkerToken` permission — ordinary authenticated users can no longer claim or
  complete jobs (closes the pre-existing claim-hijack). Translated
  `ExecutionKillSwitchEngaged` to a clean 503 on the `run_signal` and admin-retry
  endpoints and to a labelled clean skip in the H1/M5 schedulers, replacing
  unhandled 500s (no order is ever placed — the model guard fails closed first).
  Fixed the misleading `views.py` comment. 9 new tests + execution/signal_intake/
  admin_ops/strategies (84) + governance all green on local Postgres. No schema
  change. Backend only; no production access/deploy/migration.

- **2026-06-30 — EXEC-HARDEN-JOBS: lock down generic ExecutionJob creation.**
  Disabled the generic DRF write surface on `ExecutionJobViewSet`
  (`POST/PUT/PATCH/DELETE` → 405) so an ordinary authenticated user can no longer
  create or mutate an order-bearing job directly (pre-existing gap surfaced in the
  E1a review). `ExecutionJob`s now come only from sanctioned gated paths
  (strategy automation, `OpenTradeJobView`, `CreateDemoTradeJobView`, admin_ops
  retry). Order-defining serializer fields made read-only. Functional kill switch
  enforced at the **model layer** (`ExecutionJob.save()` blocks order-opening job
  types when `ExecutionControl.kill_switch_engaged` / `GUVFX_EXECUTION_DISABLED`),
  covering every creation path; `OpenTradeJobView`/demo endpoints fail closed with
  503; `CLOSE_TRADE` exempt (flattening). Single source of truth
  `order_creation_kill_reason`. 13 new tests + E1a/exec/strategies/governance all
  green on local Postgres. Removed 184 untracked iCloud ` 2.` duplicate strays that
  were breaking the migration graph (none git-tracked; `.gitignore` already lists
  the pattern). Backend only; no production access/deploy/migration.

- **2026-06-29 — EXEC-E1a: approval → ProposedSignalOrder bridge (no order).**
  Added `execution.ProposedSignalOrder` (non-executable candidate — NOT an
  `ExecutionJob`, structurally invisible to the worker claim path),
  `execution.ExecutionControl` (functional DB kill switch + signal-specific
  disable, replacing the MVP 501 stub), and `execution.ProposalAuditEvent`
  (append-only). Bridge `execution.signal_proposals.propose_order_from_approval`
  creates proposals only — places no order, queues no job, contacts no broker.
  Gates: approved-only, kill switch / env kill switch, demo-only, symbol
  allowlist, lot/daily/concurrent caps, one-per-approval. `/api/execution/kill-all/`
  is now functional (engages the DB switch; release is admin-only). Operator
  entry: `manage.py propose_signal_order`. 35 tests green on local Postgres
  (incl. `ExecutionJob.objects.count()` unchanged + static no-order AST guard);
  E0 ADR-009 boundary guard still green. Branch
  `feat/wayond-exec-e1a-proposed-orders` off `origin/main` (`49d5026`). Backend
  only; no production access, no deployment, no migration against production.
  Detail: `backend/execution/SIGNAL_PROPOSALS.md`,
  `docs/SECURITY_EXECUTION_MODEL.md` §1.4/§1.4a.

## Snapshot

- Date: 2026-06-28 (UTC)
- Canonical branch: `main` @ `148437ae8bc651f6eb818e15bd9a16cf9d3a993f`
- **Authority:** Notion is the source of truth for the full programme lifecycle
  (latest *GuvFX — Current State v0.52*). This file is the Git-side mirror and
  must be kept consistent with it. For the live data-acquisition frontier see
  [`docs/PROGRAMME_STATE.md`](PROGRAMME_STATE.md).
- Current governance merge: `c17b7b8` — PR #31 *Add governance convergence
  foundation* merged into `main`. This introduced the scoped Claude rules,
  authority/packet boundaries, the secret scanner + governance Make/CI gate, the
  Notion map, the evidence convention, and the active-packet pointer.
- Documented production routes: `https://guvfx.com` (frontend),
  `https://api.guvfx.com` (backend API), `https://guac.guvfx.com/guacamole/`
  (Guacamole MT5 desktop). These are the routes recorded in `docs/RUNBOOK.md`;
  route availability and live production health were **not probed** by
  GFX-PKT-004A or its R1 remediation.
- Research/data foundation: PR #32 and PR #33 are merged to `main`
  (`80ef2f8`), establishing the DuckDB research foundation and the versioned
  market-data contracts (GFX-PKT-005B / R1 / R2).
- **Synthetic market-data foundation (GFX-PKT-006C arc) — COMPLETE & MERGED.**
  006C + R1 + R2 + R3 + R4 + R4-R1 + **R4-R2** are all merged to `main`; the final
  R4-R2 (UTC-instant constructor/evidence reconciliation) merged via **PR #36**, so
  `main` is at `148437ae`. This delivered strict contracts, immutable raw landing
  with SHA-256/idempotency/quarantine, the `VERIFIED` timezone gate, synthetic M1
  bid-OHLC publication, one arbitrary-length-safe/immutable/unhashable UTC-instant
  primitive, and ordinary-quarantine provenance. It is **synthetic-only** — no real
  data, NAS, broker, agent acquisition or deployment lives in this repository.
- **LIVE PROGRAMME FRONTIER — real market-data acquisition (006D).** The active
  frontier is **NOT in this repository**. It runs in the dedicated private repo
  `nunoamaral-hue/guvfx-windows-history-agent` (`main` `46c81057…`; A0/A1/A2/A2-P1
  merged) plus a ladder of governed read-only probes executed over SSH/Tailscale
  against the Windows VPS MT5 terminal. All probes to date have PASSED: package
  import (P0/P1), terminal lifecycle (P2), session-dependent runtime accepted
  (H0/H1/ADR-DATA-017), source identity (P3), and history retrieval (P4: 6 EURUSD
  M1 rows). **First durable raw object (P5) — DONE (2026-06-28):** S1 provisioned the
  approved `GuvFXData` store and the first real GuvFX market-data object + provenance
  manifest are now published and SHA-256-verified there (immutable, content-addressed,
  idempotent). The next real gate is **broker-server timezone verification** before any
  normalisation or broad backfill. Full map: [`docs/PROGRAMME_STATE.md`](PROGRAMME_STATE.md).
- **Capability (Notion Capability Registry, v0.52):** 1 of 10 domains GREEN
  (*Trading* — production, live order path exists today); the other 9 AMBER. The
  *Market Data & Research Platform* domain is the weakest and gates strategy quality.

## Verified current state

Facts supported by code, Git history, or CI in this repository:

- Monorepo with a Django + DRF backend (`backend/`) and a Next.js frontend
  (`frontend/`); see `docs/ARCHITECTURE.md`.
- Backend local apps registered in `backend/guvfx_backend/settings.py`
  (`INSTALLED_APPS`): `users`, `core`, `trading`, `strategies`, `backtests`,
  `analytics`, `ai_helper`, `execution`, `hosting`, `mt5`, `wims`,
  `intelligence`.
- GuvFX/WIMS producer–consumer boundary is implemented: `intelligence` packages
  inputs into transient envelopes and delivers them; `wims` consumes via
  `ConsumptionContract`. WIMS never imports `intelligence` (ADR-009 boundary,
  documented in `backend/intelligence/README.md` and `backend/wims/README.md`).
- Auth is cookie-based JWT (`users.auth_cookie.CookieJWTAuthentication`) with
  DRF default permission `IsAuthenticated`; `USE_TZ = True`, `TIME_ZONE = 'UTC'`.
- Governance/evidence layer is present on `main` as of `c17b7b8` (PR #31):
  `.claude/rules/`, `scripts/check_no_secrets.py`, `tests/test_no_secrets.py`,
  `evidence/`, `packets/`, `make governance-check`.

## Active feature work

- **Flow A (`flow-a-shadow` branch)** — a shadow, execution-suppressed signal
  pipeline (`backend/flow_a/`: `signal_intake`, `candidate`, `evaluation`,
  `quality_gate`, `suppression`, `pipeline`, `replay/`, and the
  `run_flow_a_shadow` management command). It runs in shadow mode only and is
  **not** merged into `main` and **not** promoted to paper or live trading.
  Treat it as research/validation work bounded by its own branch and governance
  path.

## Known gaps and blockers

Current, evidenced items only:

- **Storage provisioned; first real object stored (S1 + P5 done 2026-06-28).** The
  approved `GuvFXData` root is live (validated by `scripts/check_data_root.py`) and
  the first immutable raw object + manifest are published & SHA-verified there.
  Backups: Phase-1 NAS-local (RAID) per sponsor decision; offsite deferred.
- **Broker-server timezone is UNVERIFIED** for the demo source (TradersWay-Demo) —
  **this is now the active gate.** MT5 bar times are broker-server time, not
  guaranteed UTC; no offset may be hardcoded and no normalised dataset may be
  published, and no broad backfill started, until this is evidenced (a Red probe).
- **MT5 runtime is desktop-session dependent** (autologon/kiosk console) per
  ADR-DATA-017; a true headless/service-managed model is unproven and deferred.
- **Live Trading path governance gap:** the GREEN *Trading* domain runs a real
  order path today (Windows bridge), governed by the legacy programme; Blueprint
  doc 06 requires reconciling it with the target execution architecture before any
  execution-layer packet — not yet done. Safety reference (how to stop it now,
  single points of failure, recovery): [`docs/LIVE_TRADING_RISK_WATCH.md`](LIVE_TRADING_RISK_WATCH.md).
- Local `make check` cannot complete on a machine without a `backend/.venv` and a
  reachable PostgreSQL (`127.0.0.1:5432`); backend Django tests need a running
  PostgreSQL. GitHub Actions is the approved full-integration gate.
- MT5 mouse input via Guacamole has been observed to be unreliable (clicks
  intermittently drop while keyboard navigation works); see
  `docs/KNOWN_ISSUES.md`.

## Last known green checks

Kept distinct: historical local evidence vs. current governance CI evidence.

- **Historical (2025-12-15):** Backend GitHub Actions CI (Django tests) and
  Frontend GitHub Actions CI (lint + build) reported green, with `make check`
  green locally at that time.
- **Current governance CI (2026-06-23):** GitHub Actions push run for merge
  `c17b7b8` (PR #31) — jobs `governance`, `backend`, and `frontend` all
  succeeded.

## Production operations

Production runs behind Traefik with Let's Encrypt TLS on a VPS; the
GuvFX backend/frontend/Postgres stack and the Guacamole + MT5 desktop stack are
operated separately. Do **not** duplicate the full procedure here — see
`docs/RUNBOOK.md` (sections "VPS Production (GuvFX)" and "RUNBOOK — MT5 Free
Desktop") for the authoritative restart, verification, and handoff-mount steps.
This document does not assert live-trading readiness; promotion to paper or live
follows the governance decision path, not status notes.

## Owners

- PM: Nuno Amaral
- Active coder: Nuno (current) → Clive (next)

# STATUS — MT5 Free Desktop (XRDP + VNC)

**Overall status:** ✅ STABLE / OPERATIONAL  
**Last verified:** 2025-12-18 (UTC)

### What is running
- XRDP listening on `:3389`
- xrdp-sesman listening on `:3350`
- Xvfb + Openbox running on `DISPLAY=:99` (VNC fallback)
- XRDP Xorg session allocated dynamically (e.g. `DISPLAY=:10`)
- MetaTrader 5 (Wine) auto-starts inside XRDP session

### Verified checks
- `terminal64.exe` running under user `mt5free`
- `wmctrl` lists:
  - `MetaTrader 5 - Netting`
  - `Login` window
- Guacamole RDP connection shows MT5 UI

### Persistence
- Wine prefix persisted via Docker volume: `/home/mt5free/.wine`
- Autostart script persisted via bind mount: `/home/mt5free/bin/autostart-rdp.sh`

### Notable guarantees
- No manual MT5 launch required
- No XRDP password re-entry after container restart
- Safe to rebuild container without losing MT5 state

## Incident Log

### 2026-03-17 — Traefik Stale Backend Routing (API Auth Failure)

**Classification:** Operational issue (routing layer) — NOT an architectural failure.

**Issue:** Intermittent API authentication failure due to inconsistent backend routing.

**Symptoms:**
- Browser login failure ("Failed to fetch")
- Intermittent 502 Bad Gateway responses
- CORS preflight failures
- Inconsistent API responses across requests

**Root Cause:** Traefik routing table contained multiple backend targets — one valid container IP and one stale (dead) container IP from a previous deployment. Requests routed to the stale IP returned 502 errors, causing an auth failure cascade.

**Affected Component:** `api.guvfx.com` → `guvfx-backend` service (Traefik routing layer only).

**Resolution:**
```bash
docker compose down --remove-orphans
docker compose up -d
```
This removed stale containers, rebuilt the Docker network, refreshed Traefik service discovery, and eliminated invalid backend targets.

**Validation:**
- CSRF endpoint: 10/10 success
- OPTIONS login preflight: 10/10 success
- Browser login: confirmed working
- API responses: stable

**Architecture Impact:** NONE
**Infrastructure Impact:** NONE
**Status:** RESOLVED

## Documentation Governance Mapping

This repository uses the following canonical mapping:

| Governance Reference | Canonical File |
|---|---|
| `GUVFX_IMPLEMENTATION_LOG.md` | `docs/STATUS.md` |
| `GUVFX_PLATFORM_STATE.md` | `docs/STATUS.md` (shared responsibility) |
| `GUVFX_TERMINAL_FARM_RUNBOOK.md` | `docs/RUNBOOK.md` |
| Incident / edge-case tracking | `docs/KNOWN_ISSUES.md` |

All references to `GUVFX_*` documents map to these files. The `docs/` directory is the single source of truth. Do not create duplicate documents with alternate naming or introduce parallel canonical structures.

# 2026-10-24 — Winter broker-timezone pre-transition control

Sponsor approved the Red, strictly read-only timezone probe. Tailnet access and
SSH were healthy; the `:8788` bridge rejected an unauthenticated request with 401
and the production backend's existing credential path returned three EURUSD M1
bars at exact 60-second cadence. Bridge health was green and the Windows clock
was NTP-synchronised. No secret value was printed.

**Verdict: PARTIAL / TIME-GATED.** The probe ran on Saturday before the
2026-10-25 DST transition, so the newest bar was stale and cannot determine the
winter offset. The bridge response also did not independently expose current
TradersWay-Demo broker identity. No order, login, account/config change, restart,
deployment, workflow execution, normalisation, backfill, or data write occurred.
The bounded next action is a fresh, broker-identity-pinned M1 comparison after
the post-transition market opens. Evidence:
`docs/evidence/broker_timezone_evidence_v2_pretransition.md`.

# 2026-10-30 — Governed LIVE copy execution for one exact pair (ADR-0057, DARK)

Built the narrowest fail-closed LIVE-copy capability so a copied LIVE order is possible **only** for an
explicitly authorized exact pair, bounded to one future test order — preserving the DEMO path and every
execution-OFF default. Previously the copier was DEMO-followers-only (`admit_open → follower_not_demo`), so
no flag could cross the wall (see the 2026-10-30 P0 diagnosis).

New: `COPIER_LIVE_EXECUTE_ENABLED` arm flag (default OFF); `CopierLiveAuthorization` + `CopierLiveKillSwitch`
models (migration `trade_copier/0008`); `trade_copier/live_execution.py` (`admit_open_live` complete
per-pair admission + truthful-LIVE job creation consuming a bounded order allowance under the row lock);
`admit_open` delegates a non-demo follower to it for **OPEN only** (`follower_not_demo` replaced for OPEN,
not weakened — close/modify/partial-close stay demo-only); `execution.live_authz.copier_live_execution_authorized`
(DARK-gated by `HOSTED_LIVE_EXECUTION_ENABLED`) wired additively into `bridge_config.allow_live_for_account`
so the per-runtime `MT5_ALLOW_LIVE` boundary admits the pair (strategy path unchanged); `execution_status`/
`execution_banner` now report a truthful `LIVE COPIER ARMED` posture when armed. Human-gated commands:
`grant_copier_live_authorization` (staff `--approved-by`, never automatic/LLM) and `copier_live_disarm`
(durable one-action kill switch, audit preserved).

Future-event-only (watermark: strictly later event sequence AND observed time) + supersede/freshness guards
prevent historical/open-position replay. Truthful LIVE payload (`is_demo=false`, `execution_mode=LIVE`) with
the order-time identity pin; idempotent (`copier-live:<pk>`, allowance consumed under lock). Adversarial tests
`trade_copier/tests_live_copier.py` (one killing case per gate + bridge identity-pin via real
`evaluate_binding`). DARK: all flags OFF, no authorization rows, no host change, no deploy. Acceptance +
rollback runbook: `docs/MT5_COPIER_LIVE_EXACT_PAIR_RUNBOOK.md` (prepared, NOT executed).

# 2026-10-30 — ADR-0049 LIVE bridge provisioning integrator (DARK)

Built the missing signed, account-scoped backend->host operation that was blocking the one-order LIVE
acceptance: `render_bridge_env(allow_live=…)` previously had no production caller, so no supported command
could put `MT5_ALLOW_LIVE=1` on a tenant bridge (the runbook's step 6 was unbacked). Added two account-scoped
signed primitives — `ACTIVATE_TENANT_BRIDGE_LIVE_AUTHORIZED` + `RESTORE_TENANT_BRIDGE_EXECUTION_OFF`
(`Activate-GuvfxTenantBridgeLive.ps1` / `Restore-GuvfxTenantBridgeExecutionOff.ps1`) — wired through
`host_protocol`/`host_agent_dispatch`/`primitive_runner`/`stage-manifest.json`/`host_executor`, plus backend
orchestration `trade_copier.live_bridge_provision` (full gate re-eval, render, TOCTOU re-check, dispatch,
signed-attestation verify, fail-closed OFF restore) and commands `provision_authorized_live_copier_bridge`
(dry-run default) + `restore_copier_bridge_execution_off`. The authoritative env is backend-rendered and carried
in the signed payload; PowerShell decides no policy and accepts no bare boolean. DARK:
`COPIER_LIVE_EXECUTE_ENABLED` + `HOSTED_LIVE_EXECUTION_ENABLED` default OFF, signed executor DARK-gated, no
authorization rows, no host change, no deploy. Demo activation + #599 catalogue primitives + strategy LIVE path
unchanged. Adversarial tests: `hosted_workspace/tests_live_bridge_dispatch.py` (17) +
`trade_copier/tests_live_bridge_provision.py` (21). LIVE close/modify/partial-close remain fail-closed. See
`docs/architecture/ADR-0049-PER-TENANT-EXECUTION-TRANSPORT.md` (Implementation status).

**ADR-0049.1 host-side time-bound (adopted on top of `c351a6b4`).** The LIVE env now ALWAYS carries
`MT5_LIVE_EXPIRY` (UTC epoch seconds) alongside `MT5_ALLOW_LIVE=1`; the backend caps the host window to
`min(authz.expires_at, now+1h)`; the runtime bridge admits a LIVE order ONLY while `now < MT5_LIVE_EXPIRY`
(read fresh per order — self-expires on the host, a restart cannot reset/extend it); dispatch + both PS1 +
`render_bridge_env` enforce/attest/refuse it; OFF clears both keys. New tests
`execution/tests_bridge_live_expiry.py` + expiry cases added to the two ADR-0049 suites; existing D4b/startup
tests updated to carry a valid bound. Still DARK/OFF; no authorization, no host change, no deploy by this packet.

**ADR-0094 hybrid REAL-TIME replication (GFX-COPIER-REALTIME-HYBRID-REPLICATION-067, repository-only / DARK).**
Closes the ADR-0074 wiring gap: the signed ingestion endpoint accepted an event and triggered nothing, so copy
only happened on the ~2-min observer (the 2026-11-12 demo detected the master OPEN ~84s late — reconciliation,
not real-time). New DARK flag `COPIER_IMMEDIATE_DISPATCH_ENABLED` makes ingestion the PRIMARY trigger:
`trade_copier/immediate_dispatch.py` synchronously runs project→replicate→execute→lifecycle→mutation-dispatch→
bounded-reconcile for that master (target ≤1s, ceiling ≤2s source→submission; broker fill measured separately),
reusing every governed gate + per-pair admission unchanged. Push/poll dedup through the one shared `MasterEvent`
ledger + baseline; the slow observer is reconciliation-only. New `CopierRealtimeDispatch` latency-evidence model
(+ migration `0013`). The governed-close prerequisite is solved **route-scoped**: `readonly_positions_for_account`
renders `MT5_LIVE_READONLY_POSITIONS_ENABLED` for a LIVE account only when the new default-OFF
`COPIER_FOLLOWER_READONLY_POSITIONS_ENABLED` is armed AND the account is the follower of a live, non-revoked,
unexpired authorization (never global); `follower_positions_read_readiness` reports it on the preflight. Tests:
`trade_copier/tests_immediate_dispatch.py` (19) + full `trade_copier` suite (850) + execution bridge/readonly
(97). With the flag OFF (default) ingestion is byte-identical to ADR-0074. **DARK:** no deploy, no flag
enablement, no authorization, no host contact, no broker order by this packet; production unchanged. See
`docs/architecture/ADR-0094-copier-realtime-hybrid-replication.md`.
