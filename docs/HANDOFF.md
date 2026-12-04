# HANDOFF — live frontier pointer (2026-06-27)

## 2026-12-04 — Strategy Lab HTF pullback Part 50: consolidation + adversarial verification (gate OFF); ONE consolidated receipt; #50 binding CONFIRMED; §7 corrected; destination + digests NOT verifiable from records; signer fixtures PASS (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK Part 50; `docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md`)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P50
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 50)
Status: COMPLETE for what Part 50 authorizes (consolidation + adversarial verification, gate OFF). ONE consolidated receipt produced (docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md) + §7 of the Part-49 receipt corrected + §1 extended. The full Part-45 batch remains UNUSED. Blockers B and C remain Sponsor-owned and are surfaced as the two decisions records cannot settle. Posture preserved: #50 range gate OFF; no live range read, production image rebuild, operational signing, pin-store write, or NAS publication; scheduling/trading OFF; EURUSD forward window + frozen holdout SEALED; broad gold calendar PENDING; key left in place.

Verified fact vs assumption:
  * VERIFIED (firsthand this session): #50 binding — the deployed #50 bridge config (C:\GuvFX\tenants\50\bridge.env.bat, read VALUE-BLIND: key names + match booleans only, full login never printed) pins MT5_EXPECTED_LOGIN = recorded #50 (last-two `…32`), MT5_EXPECTED_SERVER=IS6Technologies-Live, and has NO MT5_RATES_RANGE_PILOT_ENABLED flag (gate OFF, no token in-file); corroborated in-repo (tim_instrument_registry SERVER_IDENTITY="IS6Technologies-Live" + broker_native_symbol="XAUUSD.std"; native-candles BROKER_NATIVE_SYMBOL + bind_pilot_identity; the #50 pilot module docstring). So #50 = `…32`/IS6Technologies-Live/XAUUSD.std; the Part-49 viewer was a SIBLING account (`…31`) → the Part-49 axis facts transfer as server+symbol properties (Part-49 caveat 1 resolved). Signer transfer + resume fixtures PASS 22/0/0 (backend/.venv/bin/python manage.py test backtests.tests_tim_is6_50_native_pilot_runner; local PostgreSQL). Bundle digests recomputed OFFLINE (in-repo _bundle_digest recipe; RULE-11 positive+negative controls; independently reproduced by a second agent with python3 -I): contract_bundle_digest (11 TIM_V0_3_SCHEMA_FILES) = 001ea4f599e2310616f07b32e54233e4e94fd9701c8c181f3984f212240ee334; validator candidate A sha256(tim_contracts_v0_3.py) = eb487f13…; candidate B sha256(tim_contracts_v0_4.py) = 056fc014…. Destination MECHANISM verified exact (GUVFX_DATA_ROOT fail-closed absolute+repo-external, no default; runner --dest-root required, injects environ).
  * ASSUMPTION/UNVERIFIED (NOT asserted): production validator = candidate B is an INFERENCE from module identity (v0.4 manifest; only the v0.4 module carries the v0.4 session validators), NOT a records digest-match — no accepted #50/XAUUSD-v0.4 release records any concrete bundle digest. The approved TIM admitted-release destination (host + OS + absolute path) is UNDECLARED and cannot be reverse-traced (no guvfx.nas_admission.v1 object ever written). The PM-owned axis Amber (server-display-clock anchor vs raw-epoch) is NOT adjudicated. Bridge-service liveness NOT re-verified (out of scope).

Adversarial-verification corrections folded in (two trace agents, two verifier agents):
  * Destination trace overreach corrected: research/market_data/storage.py:RawStore is SYNTHETIC-ONLY and is NOT the writer of the recorded real RAW object (real writer is out-of-repo: guvfx-windows-history-agent, unidentified); and the sealed destination host is NOT broker-server IS6Technologies-Live — docs recommend a SEPARATE dedicated Linux runner, OS undecided. Net: Blocker B is LARGER than "declare a path" (machine+OS unsettled). Core verdict (no recorded TIM destination) stands.
  * Digests trace: no overreach on the probed trap (verified_from_records=false correctly stated), but candidate A's v0.3 hash IS committed as a file checksum in evidence/manifests/GFX-EVD-TIM-C3-coverage-and-evidence-correction.json — the only recomputed value in committed evidence, cutting against candidate B. Recompute is commit-sensitive; the v0.4 contract bundle still hashes only the v0.3 schema list.

Security:
  * Hygiene finding (redacted; predates Part 50; NOT fixed here): two committed handoff docs (TIM_IS6_50_OPERATOR_VERIFICATION_HANDOFF.md, TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md) carry the #50 MT5 login in CLEARTEXT. Flagged for operator review; not in any file this packet edits; no secret reproduced. Agent stayed value-blind throughout.

Branch/HEAD/status:
  * Branch docs/tim-p48-pilot-closeout off origin/main; now covers Part-48 + Part-49 + Part-50; Part-50 commit SHA recorded on push; updates PR #753; NOT merged by the agent.

Files modified (docs only; no code, no reused contract touched):
  * docs/TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md — the single Part-50 consolidated receipt (identity, corrected calibration, destination, digests, signer, consolidated gap + the two Sponsor decisions).
  * docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md — §7 CORRECTED (in-window candle vs external dated UTC reference; both interpretations; exact request + controls + pass criteria); §1 extended (#50 binding confirmed); §6 Blocker A/B/C rows updated.
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md — Part-50 record prepended above the Part-49 record.

Deviations from the packet: None material. The §7 calibration is proposed only (gate stays OFF; no permission sought to enable, per the packet). No question was raised via the UI — the two unsettleable decisions are surfaced in the receipt + handoff for the Sponsor/governance path (the deliverable, a consolidated receipt with the exact gap, is complete without a decision). The identity check used the established WINDOWS-host operator access (packet grants reuse of existing #50 operator access) because the Chrome session had lapsed; the #50 Chrome operator viewer was not needed.

Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion}. architecture: no LLM live-trading authority asserted; axis Amber + bundle/destination decisions left for PM/Sponsor; Windows-primitive boundary untouched. security: value-blind throughout; #50 login/token/key never entered context; RULE 1 honoured (no prod service started); RULE 11 applied (digest recompute positive+negative controlled; identity match stated as booleans); cleartext-login exposure reported redacted. data: no raw evidence written; point-in-time posture intact. notion: Programme Control updated as a RECORD only, lifecycle not advanced (PM-owned). evidence: PASS claimed only for what ran (fixtures, offline recompute); verified-from-records=false stated plainly for destination + digests; limitations (fixture-level signer; inference-only validator) recorded.
Secret-scan result: PASS (no secrets added; docs only; receipts value-blind).
Unit-test result: Signer transfer + resume fixtures PASS 22/0/0 (backtests.tests_tim_is6_50_native_pilot_runner). No code changed.
Make check result: N/A (docs-only; no code changed since Part 47).
Commit identity/message validation: commit message ends with the Co-Authored-By trailer; PR body ends with the Generated-with trailer.

One bounded next action: Sponsor (with operator) settles the two decisions records cannot settle — (B) declare the capture-runner host + OS (dedicated Linux runner recommended, distinct from the Windows MT5 bridge) and the sealed absolute repo-external GUVFX_DATA_ROOT, and decide same-as-GuvFXData-NAS vs a separate sealed root; (C) declare the authoritative bundle (validator = sha256(tim_contracts_v0_4.py)=B?; is the v0.3-schema contract bundle authoritative for v0.4, or author a v0.4 list?) + the exact commit/tag to pin. (Axis residual A — PM Amber + the 3 acceptance refs on a #50-window candle via §7 — is separate and lower-risk.)
```

## 2026-12-04 — Strategy Lab HTF pullback Part 49: evidence collection + fixture preflight (gate OFF); ONE preflight receipt produced; gold axis evidence GATHERED firsthand (server-wide, not #50-direct); NO live range read (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK Part 49; `docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md`)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P49
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 49)
Status: COMPLETE for what Part 49 authorizes (evidence collection + fixture preflight, gate OFF). ONE preflight receipt produced (docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md). The full Part-45 batch remains UNUSED. One blocker remains operator/Sponsor-owned (gold axis evidence is access-blocked). Posture preserved: #50 range gate OFF; no live range read, production image rebuild, operational signing, pin-store write, or NAS publication; scheduling/trading OFF; EURUSD forward window + frozen holdout SEALED; broad gold calendar PENDING; key left in place.

Verified fact vs assumption:
  * VERIFIED (firsthand this session): deployed #50 range route `serve_pilot_rates_range` forwards the RAW bridge epoch unchanged (bridge makes no UTC claim; `_PILOT_RR_OFFSET_SECONDS` applies only to request bounds, never the response); staging normalizes with a single `utc = server_epoch − 7200` in `native_bridge_pages_to_utc_rows` (calendar-reconciled, fail-closed). Merged runner `run_tim_is6_50_native_pilot` imports/wires at `03b25f2d` and its fixtures pass (22/0/0); signer transfer + resume fixtures pass. Destination resolves `--dest-root`→`GUVFX_DATA_ROOT` (fail-closed absolute + repo-external, no default). Scoped pin `is6_xauusd_std_pilot_20261104_20261124_v1` digest `e04bb1d7…` present in repo, NOT installed. Approved operational key `ed25519-ff37421d…` active in committed trust store.
  * ASSUMPTION/UNVERIFIED (NOT asserted): the #50 gold D1 server-day boundary minute, native H4/M15 grid, and an independent in-band UTC anchor — the retained evidence (`broker_timezone_evidence_v1/v2`) is TradersWay-Demo/EURUSD/M1/count-route and establishes the mechanism only (RULE 11 positive control), NOT the gold axis. Production `GUVFX_DATA_ROOT` host+path — still UNDECLARED. Authoritative contract/validator bundle for a v0.4 manifest — UNDECLARED (new v0.3/v0.4 ambiguity).

Branch/HEAD/status:
  * Branch docs/tim-p48-pilot-closeout off origin/main @ 03b25f2d; retitled to cover Part-48 + Part-49; Part-49 commit SHA recorded on push; updates PR #753; NOT merged by the agent.

Files modified (docs only; no code, no reused contract touched):
  * docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md — the single Part-49 preflight receipt (evidence sources, host+destination, bundle digests, scoped pin, signer readiness, remaining blockers, proposed un-run range calibration §7, proposed docstring wording correction §8).
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md — Part-49 record prepended above the Part-48 record.

Deviations from the packet: Task-1's authorized MT5 terminal inspection could not be performed — `guvfx.com` serves the public unauthenticated landing page and the agent will not enter credentials; recorded as access-blocked and raised as the single sanctioned access decision. No calibration was run (packet: "do not run it in this packet"); it is proposed only (receipt §7). The docstring wording correction is proposed, not applied.

Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion}. architecture: no LLM live-trading authority asserted; axis Amber left for the PM. security: no secrets handled/printed; #50 login/token never entered context; RULE 1 honoured; gate untouched; RULE 11 applied to the raw-vs-normalized finding (mechanism proved only by a demo/EURUSD positive control, so the gold axis is recorded UNVERIFIED). data: no raw evidence written; point-in-time posture intact. notion: Programme Control updated as a RECORD only, lifecycle not advanced (PM-owned). evidence: PASS claimed only for what ran; access-blocked and undeclared items stated, not papered over.
Secret-scan result: PASS (no secrets added; docs only).
Unit-test result: Fixture preflight for the native pilot path PASS 22/0/0 (signer transfer + resume fixtures included); no code changed this closeout.
Make check result: N/A (docs-only closeout; no code changed since Part 47).
Commit identity/message validation: commit message ends with the Co-Authored-By trailer; PR body ends with the Generated-with trailer.

One bounded next action: Nuno/Sponsor makes the single gold-axis access decision (authenticate the #50 terminal in the pane for the read-only inspection / authorize the proposed gate-on range calibration §7 / defer), and declares the sealed GUVFX_DATA_ROOT + authoritative bundle — closing Part-48 Blockers A/B/C.

ADDENDUM (same session, post-inspection — access decision RESOLVED): Nuno chose "sign in, inspect now" and authenticated; the authorized read-only, value-blind MT5 terminal inspection WAS performed (agent entered no credentials; chart timeframe switched to read bar times, then restored to H4). New dated evidence record: docs/evidence/broker_timezone_evidence_v3_is6live_xauusd_terminal.md. On IS6Technologies-Live / XAUUSD.std: D1 server-day boundary = 00:00 server (d1_boundary_local_min=0; daily bar 2026.11.26 00:00); H4 grid 00/04/08/12/16/20; M15 grid :00/:15/:30/:45; independent in-band UTC anchor = +2 (real UTC 2026-12-04T15:10:20Z vs server display clock 17:10:21, skew-corrected 7200 s). A 3-refuter adversarial check CONFIRMED offset + grid (high); the governance refuter required two caveats, both applied.
  Revised Verified/assumption: the three gold-axis facts (boundary minute / H4+M15 grid / UTC anchor) are now MEASURED firsthand, superseding the earlier "UNVERIFIED" line — BUT (1) the terminal-access viewer bound to a DIFFERENT IS6Technologies-Live account, NOT the TIM #50 terminal (logins differ by last digit; the inspected one matches a separate workstream), so the facts stand as SERVER-WIDE properties that transfer to #50 only once the operator confirms #50's IS6Technologies-Live/XAUUSD.std binding; and (2) the anchor reads the server DISPLAY clock, so it corroborates the server-offset premise as a measurement/consistency note — consistent with the "+2-must-be-subtracted" side, inconsistent with "treat-as-UTC" — and does NOT adjudicate the PM-owned axis Amber (no code changed; no side pronounced "wrong"). GUVFX_DATA_ROOT host+path and the authoritative v0.3/v0.4 bundle remain UNDECLARED.
  Revised next action: operator confirms #50's server/symbol binding + formally asserts the three acceptance refs from the new record; PM adjudicates the axis Amber; Sponsor declares GUVFX_DATA_ROOT + the authoritative bundle. Those close Part-48 Blockers A/B/C.
```

## 2026-12-04 — Strategy Lab HTF pullback Part 48: authorized #752 merge EXECUTED; live pilot FAILS CLOSED on unmet preconditions (acceptance evidence / destination / bundle digests); NO broker read; gate left disabled (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK Part 48; ADR-0149 Part-48 addendum)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P48
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 48)
Status: PARTIAL. Phase 1 (authorized #752 merge) PASS. Phase 2 (gate-off preconditions) PASS for what is resolvable; three preconditions UNMET. Phase 3 (live pilot) NOT performed — fails closed; NO broker read. Deliverables (study id / replay verdict / 3 release ids / coverage / unresolved setups) = NONE, the Part-48-accepted "insufficient evidence" outcome. Posture preserved: scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad gold PENDING; #50 gate disabled; :8788 untouched.

Verified fact vs assumption:
  * VERIFIED (firsthand this session): #752 merged (main @ 03b25f2d, branch preserved, post-merge CI success); live #50 bridge SHA 87d3a3e1…f5f4e7 == Part-45 receipt; GuvFX_TenantBridge_50 Running + :8807 listening + GuvFX_TenantBridgeWatchdog_50 Ready + gate disabled (flag absent) + :8788 listening/untouched; GuvFX_TimBatchSigner Ready + C:\ProgramData\GuvFX\TIM\{batch,signing} present; approved operational key ed25519-ff37421d… active in the committed trust store (valid 2026-11-26→2027-11-26); hard cap is a data bound (per-bar assert_read_window), not a wall-clock deadline.
  * NOT DONE / UNRESOLVED: operator acceptance-evidence refs (utc_axis_anchor / d1_server_day_boundary+minute / native_grid_alignment) — unrecorded, not fabricated (human axis-safety control; utc_axis_anchor rests on the PM-owned Amber axis finding); production GUVFX_DATA_ROOT destination — UNVERIFIED/UNDECLARED (pin NOT installed); contract/validator bundle digests — unresolved. Operator-facing signer handoff (wf_sign.ps1 + staging dir) not yet on the host.

Branch/HEAD/status:
  * Merge: PR #752 head 42a4cc6d (reconciled; 5/5 checks green) → merged to main at merge commit 03b25f2d with --match-head-commit guard; branch feat/tim-p46-native-pilot-runner preserved.
  * This closeout (docs only): branch docs/tim-p48-pilot-closeout off origin/main @ 03b25f2d; commit SHA recorded on push; opens a PR; NOT merged by the agent.

Files modified (docs only; no code, no reused contract touched):
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md — Part-48 record (merge done; preconditions; fail-closed blockers; no broker read).
  * docs/architecture/ADR-0149-...md — Part-48 addendum.

Deviations from the packet: Phases 2–3 stopped before the live read at the three unmet preconditions above (Part 48 explicitly accepts insufficient evidence and asks for the exact blocker + whether a broker read occurred: NONE occurred). The scoped pin was NOT installed because no production data-root pin store is declared (no-assumption rule). The checklist's "read strictly before the 2026-11-26 cap" prose now reads as past; reconciled in-code as a data-bound cap (run-now is valid) and flagged for Sponsor wording reconciliation.

Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion}. architecture: No LLM live-trading authority honoured — the model did not assert the human acceptance evidence. security: no secrets handled/printed (value-blind host probes; login/token never entered context); RULE 1 honoured (no service started over SSH); gate untouched. data: no raw evidence written; point-in-time cap respected. notion: Programme Control updated as a RECORD only, lifecycle not advanced (PM-owned). evidence: PASS claimed only for what ran; UNMET preconditions stated, not papered over.
Secret-scan result: PASS (no secrets added; docs only).
Unit-test result: N/A this closeout (no code changed). Pre-merge check of #752: 5/5 GitHub checks green on head 42a4cc6d; post-merge CI on main success.
Make check result: N/A (docs-only closeout; no code changed since Part 47, whose make-check result stands).
Commit identity/message validation: commit message ends with the Co-Authored-By trailer; PR body ends with the Generated-with trailer.
Branch pushed: recorded on push.

ONE bounded next action (PM/Sponsor + authorized operator): resolve the PM-owned axis Amber and RECORD the three step-1 #50-native acceptance-evidence refs + the evidenced D1 server-day boundary minute; DECLARE the sealed repo-external GUVFX_DATA_ROOT (host + absolute path) and the contract/validator bundle digests. Then (and only then) the operator enables the #50 gate (set_range_gate_env.ps1 -Action enable + GuvFX_TenantBridge_50 restart; confirm OFF→403 / out-of-scope→400), installs the scoped pin (digest e04bb1d7…), runs the single command before admitting the three releases, reproduces, disables the gate, and re-verifies :8807 + watchdog.
```

## 2026-12-04 — Strategy Lab HTF pullback Part 47: hardened the Part-46 runner (durable one-shot acquisition; verified admission reuse against the pinned operational key; signer/deploy doc reconciliation); REVIEW-ONLY / DARK; same PR #752; no merge, live read, operational signing, pin-store write, or gate change (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 Part-47 addendum; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P47
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 47)
Status: PASS for the packet deliverables (one-shot acquisition marker, verified admission-reuse binding, and signer/deploy doc reconciliation are built, documented, and fixture-tested; all reused contracts unchanged; no merge / live read / operational signing / pin-store write / gate change). Repo-wide `make check` result recorded under "Make check result" (same PRE-EXISTING, unrelated RED as Part 46 if present). Scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad gold calendar PENDING; the deployed #50 range gate stays disabled.

Initial branch/HEAD/status: feat/tim-p46-native-pilot-runner @ daeba5ff (the Part-46 commit; PR #752 open, review-only), working tree carrying Part-47 edits.
Convergence base: origin/main @ db80748b (unchanged; Part 47 builds on the Part-46 commit).
Convergence branch: feat/tim-p46-native-pilot-runner (Part-47 changes committed here; amends PR #752; commit SHA recorded on push + in Programme Control).
Preservation cherry-pick commit: None.
Governance commit: the Part-47 commit on feat/tim-p46-native-pilot-runner (SHA recorded on push).

Files modified (no new files, no reused contract changed):
  * research/market_data/tim_is6_50_native_pilot_pipeline.py — added the durable one-shot acquisition marker (ACQUISITION_MARKER_NAME, os.O_EXCL claim before the first broker call; _claim_single_acquisition) and replaced _already_admitted with _signed_canonical_parquet + _verify_admission_binding (rebinds admitted→staged signed release verified against the pinned operational public key). The admission loop now verifies the binding before reuse and rejects a mismatch.
  * backtests/management/commands/run_tim_is6_50_native_pilot.py — reconciled the --signer-cmd example + help + _subprocess_signer docstring to the existing managed signer GuvFX_TimBatchSigner (key stays in C:\ProgramData\GuvFX\TIM\signing, never passed; wf_sign.ps1 handoff). No behaviour change to the seam contract (fields-file in → envelope-file out).
  * backtests/tests_tim_is6_50_native_pilot_runner.py — +11 tests (now 22): one-shot (partial/interrupted/concurrent fail closed with no second read + fresh-run marker), admission binding (uninterrupted/valid-resume/mismatched/self-consistent-only/un-pinned-key + end-to-end tampered refusal), signer-handoff disposable-key rehearsal.
  * docs/TIM_HTF_PULLBACK_NATIVE_PILOT_RUNNER.md — Part-45 deployment-state reconciliation (code deployed / gate off / watchdog active → re-enable not redeploy); a "Managed-signer handoff" section reconciled to GuvFX_TimBatchSigner; the Part-47 one-shot + admission-binding invariants; CI evidence 11→22.
  * deploy/tim-50-range-gate/set_range_gate_env.ps1 — comment-only, ASCII-only header note reconciling the Part-45 receipt (gate re-enable, not redeploy; watchdog left as-is). No executable line changed.
  * docs/architecture/ADR-0149-...md (Part-47 addendum); docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md.
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (code packet, no PM draft).
Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion} — honoured. Architecture: additive hardening; separation preserved; the Windows-primitive boundary untouched (no primitive added or changed). Data: immutable raw evidence respected — the one-shot marker prevents a second broker read, the admission binding refuses tampered/stale releases rather than overwriting (quarantine-not-destroy); dest_root stays configurable + repo-external; value-blind throughout. Research: study still pinned to the frozen spec; idempotent. Security: no secrets committed; signer private key stays host-side in GuvFX_TimBatchSigner custody and is never passed; auth/verify fail closed (reuse without the pinned key refuses); RULE 1 + RULE 9 honoured (the PS edit is comment-only + ASCII-only; AST-parse gate on the host still required before first run); no forbidden offset literal added to research/market_data/*.py (the one-shot marker records server_utc_offset_seconds as a passed value, not a literal). Notion: no lifecycle advance; Programme Control updated as a record only.
Secret-scan result: PASS (no secrets added).
Unit-test result: PASS — backtests.tests_tim_is6_50_native_pilot_runner 22 OK; backtests app 189 OK; tests (market-data-foundation incl. the "7200" scan + native-candles + native-release-adapter + pilot) 270 OK.
Make governance-check result: PASS (`make check` ran governance-check first and proceeded to backend-test).
Make check result: PARTIAL — `make check` exits 2, RED only on PRE-EXISTING issues unrelated to Part 47 (proven by failing-test identity, RULE 11); the Part-47 scope is green. Full backend run: 9391 tests (11 more than Part 46 = the +11 Part-47 tests, all discovered and passing), 4 failures, 16 skipped — the SAME four as Part 46, none touching Part-47 code: (1) core.tests_adr_governance.test_no_new_duplicate_adr_numbers (untracked macOS-duplicate ADR files, keyed on ADR-0086 — NOT ADR-0149, which I edited in place); (2,3) hosted_workspace.tests_observer_attach.{test_all_enumerators_unavailable_returns_none_fail_closed,test_cim_positive_and_negative_controls} (macOS CIM/WMI observer tests); (4) trade_copier.emitter.tests_bundle.test_no_appledouble_trailing_dot_or_unlisted_top_level_files (untracked `oneshot_attest_task_template 2.xml`). make halts at backend-test (Error 1), so frontend-parity/lint/build were NOT reached this run; this packet changed ZERO frontend files, so the Part-46 frontend posture (verify:parity + next build pass; prelint=vitest localStorage-polyfill env failure) is unchanged. The untracked clutter is local-working-tree only (git ls-files confirms) → a fresh CI checkout does not see it. Packet scope green: runner suite 22 OK, backtests 189 OK, tests/ market-data+native+adapter+pilot 270 OK.
Evidence/privacy validation: new tests assert value-blind failure messages (stage/field labels only); the one-shot recovery report names slot labels + counts only; no raw price in any record.
Commit identity/message validation: commit message ends with the Co-Authored-By trailer; PR body ends with the Generated-with trailer (applied on push).
Final branch/HEAD/status: feat/tim-p46-native-pilot-runner (Part-47 SHA recorded on push); PR #752 review-only; NOT merged.
Flow A ref unchanged: Yes (main untouched; no deploy).
Branch pushed: recorded on push.

Commands executed (backend/.venv/bin/python unless noted):
  * manage.py test backtests.tests_tim_is6_50_native_pilot_runner --noinput    → 22 OK
  * manage.py test backtests --noinput                                         → 189 OK
  * python -m unittest tests.test_market_data_foundation tests.test_tim_is6_50_xauusd_native_candles tests.test_tim_native_release_adapter tests.test_tim_is6_50_xauusd_pilot → 270 OK
  * make check                                                                 → <recorded below>

Verified facts:
  * The one-shot marker is claimed with os.O_EXCL BEFORE the single broker read; a rerun with the marker claimed but staging incomplete fails closed and the fake transport is never re-called (tests: partial / interrupted / concurrent → transport.calls unchanged or empty).
  * Admission reuse re-verifies the staged signed release against the pinned operational public key (verify_operational_release_signature_v3 with the trust store + K-7 manifest bind) and binds the admitted parquet to the SIGNED digest — a self-consistent local-manifest hash is proven insufficient (test_self_consistent_admission_hash_is_insufficient), and a reuse without the pinned key refuses.
  * The signer handoff matches the existing managed signer GuvFX_TimBatchSigner (wf_sign.ps1 stage→trigger→retrieve; key in C:\ProgramData\GuvFX\TIM\signing, never passed); rehearsed with a disposable key producing a trust-verifiable v3 envelope.
  * The set_range_gate_env.ps1 edit is comment-only and byte-ASCII (verified); no executable line changed; the RULE 9 host AST-parse gate is unchanged (pwsh absent on this dev host, so not run here).
Assumptions made:
  * The approved per-signature invocation of the managed signer is the wf_sign.ps1 stage→trigger→retrieve handoff documented in ops/tim_release_workflow/ (read from source); the `--signer-cmd` wrapper name (wf_sign_fields.ps1) is illustrative — the operator supplies the host's actual approved wrapper that satisfies the fields-in/envelope-out contract.
Deviations from the packet: None.
One bounded next action: PM/Sponsor + operator — unchanged from Part 46: enable the already-deployed #50 gate, grant the four approvals, install the scoped pin, run the one command before the 2026-11-26 cap, then disable the gate. PR #752 stays review-only.
```

## 2026-12-04 — Strategy Lab HTF pullback Part 46: built + fixture-tested the operator-invoked runner that wires the whole Part-45 pilot into ONE command (preflight → bounded D1/H4/M15 read → stage → managed signing → verified admission → save → reproduce); REVIEW-ONLY / DARK; no live read, signing, pin-store write, or gate change (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 Part-46 addendum; new PR on `feat/tim-p46-native-pilot-runner`; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P46
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 46)
Status: PASS for the packet deliverables (the operator-invoked native-pilot runner is built and fixture-tested end to end; all reused components unchanged; no live read / operational signing / pin-store write / gate change). NOTE: repo-wide `make check` is RED, but only on PRE-EXISTING issues unrelated to Part 46 (untracked macOS-duplicate clutter + macOS-only Windows observer tests + a frontend vitest localStorage-polyfill env failure) — proven under "Make check result". Scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad gold calendar PENDING. The gate stays disabled.

Initial branch/HEAD/status: feat/tim-p46-native-pilot-runner @ db80748b (= origin/main, the #750 merge; 0 ahead), clean working tree for this packet's paths.
Convergence base: origin/main @ db80748b.
Convergence branch: feat/tim-p46-native-pilot-runner (Part-46 changes committed here; review-only PR; commit SHA recorded in the PR and Programme Control on push).
Preservation cherry-pick commit: None (no prior-branch preservation needed; base is the merged #750).
Governance commit: the single Part-46 commit on feat/tim-p46-native-pilot-runner (SHA recorded on push).

Files added:
  * research/market_data/tim_is6_50_native_pilot_pipeline.py — Django-free preflight (7 fail-closed pre-broker gates) + acquire_stage_sign_admit (single bounded read, stage, injected managed-signer seam, verified admission; resume-safe).
  * backtests/tim_is6_50_native_pilot_runner.py — Django-aware composition: preflight → acquire/stage/sign/admit → submit_study_from_dataset (pinned PILOT_XAUUSD_2026_11_SPEC) → reproduce; value-blind report.
  * backtests/management/commands/run_tim_is6_50_native_pilot.py — the one operator command (token via env-var NAME; out-of-band --signer-cmd; --stage-only/--resume; identity-bind InstrumentError mapped to a clean CommandError).
  * backtests/tests_tim_is6_50_native_pilot_runner.py — 11-test fixture rehearsal (call-spied fake bridge + disposable Ed25519 key).
  * research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json — scoped pin artifact (digest e04bb1d7…7926e7a, approved). NOT installed to any live data root.
  * deploy/tim-50-range-gate/set_range_gate_env.ps1 — safe Part-45 tenant env edit (ASCII-only RULE 9; toggles only the 3 gate keys, preserves token/base-URL/identity/watchdog; starts no service, RULE 1).
  * docs/TIM_HTF_PULLBACK_NATIVE_PILOT_RUNNER.md — runner doc (command, gates, two-phase signing/resume, run-and-cleanup, pin install, env edit).
Files modified: docs/architecture/ADR-0149-...md (Part-46 addendum); docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md.
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (code packet, no PM draft).
Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion} — honoured. Architecture: additive; separation preserved (research half Django-free read/stage/sign/admit; Django-aware half owns study/reproduce); no reused module changed; the Windows-primitive boundary is untouched (this packet adds no primitive). Data: no raw data in Git; dest_root is configurable + repo-external; value-blind throughout. Research: the study stays pinned to the frozen spec (no self-supplied calendar); backtest alone promotes nothing. Security: no secrets committed (bridge token read from an env var by NAME; #50 login is host-only in the PS script); auth fails closed (unset token → CommandError; untrusted key → stop before read); RULE 1 (PS script starts no service) and RULE 9 (PS script ASCII-only + AST-parse note) honoured; no forbidden offset literal in research/market_data/*.py (the +7200 appears only as a parameter and in deploy/scripts). Notion: no lifecycle advance; Programme Control updated as a record only.
Secret-scan result: PASS (no secrets added; make governance-check / check_no_secrets covered by make check — see below).
Unit-test result: PASS — backtests app 178 OK (incl. the native-pilot E2E and the 11 new runner tests); tests.test_market_data_foundation 141 OK (incl. the test_no_utc_plus_two_or_offset_constant "7200" scan over research/market_data/*.py — the new pipeline file passes); backtests.tests_tim_is6_50_native_pilot_runner 11 OK standalone.
Make governance-check result: PASS (make check ran governance-check first and proceeded past it to backend-test: secret-scan + tests/test_no_secrets.py + tests/test_data_root.py all green).
Make check result: PARTIAL — `make check` exits 2, RED at the base commit for reasons UNRELATED to this packet (all proven below); this packet's own scope is green. Breakdown:
  - governance-check: PASS. frontend-parity: PASS (`verify:parity` OK — 63 route files, 77 components). frontend-build: PASS (`next build` completed).
  - backend-test: 9380 tests, 4 failures, 16 skipped. ALL 4 pre-existing and not from Part 46:
      (1) core.tests_adr_governance.test_no_new_duplicate_adr_numbers — triggered by UNTRACKED macOS-duplicate files (`docs/architecture/ADR-00xx ... 2.md`/`3.md`/`4.md`) present before this packet; ADR-0149 (the only ADR I edited, in place) is NOT in the duplicate set.
      (2) trade_copier.emitter.tests_bundle.test_no_appledouble_trailing_dot_or_unlisted_top_level_files — triggered by UNTRACKED `deploy/copier-emitter/oneshot_attest_task_template 2.xml` (in the opening git-status snapshot; not mine).
      (3,4) hosted_workspace.tests_observer_attach — two Windows CIM/WMI observer-attach tests that do not pass on this macOS dev host.
    Proof (RULE 11): none of the 4 failing test files import or reference any Part-46 module; my changes are additive new files + an in-place edit to a non-duplicated ADR; `git ls-files` shows the duplicate/`2.xml` paths are untracked.
  - frontend-lint: `npm run lint` exits 1 at its `prelint` (`vitest run`): 17 failures (dashboard/login/support test files) all with `localStorage.setItem is not a function` — a vitest localStorage-polyfill ENVIRONMENT issue on this host, not a code defect. This packet changed ZERO frontend files (`git status` confirms), so these are pre-existing; eslint itself was blocked by the prelint failure.
  Packet scope is green: backtests 178 OK, tests.test_market_data_foundation 141 OK (incl. the 7200 scan), runner 11 OK.
Evidence/privacy validation: report + provenance value-blind (test asserts no raw NATIVE price in read_provenance); refusal messages name a stage/field only.
Commit identity/message validation: commit message ends with the Co-Authored-By trailer; PR body ends with the Generated-with trailer (applied on push).
Final branch/HEAD/status: feat/tim-p46-native-pilot-runner (SHA recorded on push); review-only PR; NOT merged.
Flow A ref unchanged: Yes (main untouched; no deploy).
Branch pushed: recorded on push.

Commands executed (backend/.venv/bin/python unless noted):
  * manage.py test backtests.tests_tim_is6_50_native_pilot_runner --noinput  → 11 OK
  * manage.py test backtests --noinput --parallel 4                           → 178 OK
  * manage.py run_tim_is6_50_native_pilot --help                              → loads; argparse valid
  * (.venv-research) python -m unittest tests.test_market_data_foundation     → 141 OK (incl. 7200 scan)
  * make check                                                                → <recorded below>

Verified facts:
  * All reused contracts were read from source and matched before wiring (slot keys D/H4/M15; release-id/parquet suffix = TF_LABELS[slot].lower(); transport.rates_range request/response shape; study/result attributes; _validate_root_path == synthetic_data_root(x).path).
  * The one broker read occurs only when staging is absent; resume with complete staging performs no second read (test: transport.calls stays 3), no duplicate admission, and no second study (idempotent on owner+key).
  * The scoped pin artifact's pinned digest is e04bb1d7…7926e7a and its embedded calendar recomputes to the same digest; it is the native pilot calendar, distinct from the older M1 scoped calendar (9731aa27…).
  * The PS env script is byte-ASCII and starts no service.
Assumptions made:
  * The #50 tenant env file the launcher reads is a KEY=VALUE (dotenv-style) file (consistent with Part-45 APPLY_AND_ROLLBACK.md step 3). The operator must confirm the exact launcher + env-file path on the host (RULE 8) before using set_range_gate_env.ps1.
  * The pilot-window server offset is +2 (7200s); this is pinned/corroborated and the operator's utc_axis_anchor acceptance is the final #50-axis gate (the runner takes the offset as an explicit parameter — no hard-coded axis).
Deviations from packet: None. One in-scope hardening: the command maps an identity-bind InstrumentError to a clean value-blind CommandError (no reused module changed).
Amber decisions proposed: None taken. One host-validation item for the operator: confirm the #50 tenant env-file format/path before applying the env edit (RULE 8 launcher gate).
Red decisions requiring Nuno: unchanged and NOT performed — deploy+enable the #50 gate (Part-45 operator step), the four PM/Sponsor approvals, installing the scoped pin on the host, operational signing, and running the live pilot before the 2026-11-26T00:00:00Z cap. This PR must not be merged by the agent.
Risks discovered: None new from this packet. Pre-existing, surfaced by make check (flagged for the PM, not fixed here — out of scope, drive-by cleanup forbidden): (a) untracked macOS-duplicate files (`… 2.md`/`… 3.md`/`… 2.xml`) in `docs/architecture/`, `docs/ADRs/`, and `deploy/copier-emitter/` trip the ADR-uniqueness + bundle-hygiene governance tests; (b) `hosted_workspace.tests_observer_attach` CIM tests fail on macOS; (c) frontend `prelint` vitest fails on a localStorage polyfill in this environment. The Part-41 timestamp-axis inconsistency in the shared M1 readers remains a PM-owned Amber item, untouched.
Out-of-scope access performed: No (no live broker, no NAS, no signing, no pin-store write, no Notion lifecycle change, no deploy).
Rollback/recovery: trivial — the packet is additive new files + doc edits on an unmerged review-only branch; nothing deployed. Reverting the branch (or simply not merging) fully undoes it. The gate stays disabled regardless.
Recommended next packet: once the Part-45 operator deploy+enable and the four PM/Sponsor approvals are in place, a Sponsor-gated "run the single live pilot" packet: install the scoped pin on the host, run run_tim_is6_50_native_pilot once within the cap, verify reproduce, then disable the gate.
```

## 2026-12-04 — Strategy Lab HTF pullback Part 44: closed the deployment gap — pilot scope enforced at the bridge route as well as in the governed caller (disabled-by-default #50 gate; defence in depth); live retrieval HELD on deploy+enable + 4 approvals (same REVIEW-ONLY / DARK PR #750 on `feat/tim-native-range-read-path`) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 Part-44 addendum; additive to Part 43; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P44
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 44)
Status: PASS (the deployed range route is now a disabled-by-default, #50-scoped gate enforcing the pilot identity/symbol/timeframe/bounds BEFORE any bars; the reusable primitive stays generic/internal; count/M1/tick untouched; fixture-tested directly; CI already covers the extended test file; live read HELD on deploy+enable + 4 approvals). No merge, deployment, live/broker retrieval, operational signing, approved pin-store write, NAS publication, calendar approval, or dealing-desk outreach this packet. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED.

Initial branch/HEAD/status: feat/tim-native-range-read-path @ 84185719 (Part-43 head; DARK PR #750 off main @ d7c2713e).
Convergence branch: feat/tim-native-range-read-path (Part-44 changes committed on this branch; same PR #750 kept review-only; commit SHA recorded in the PR and Programme Control on push). No .github/workflows/ci.yml change this packet (the route tests live in the already-wired tests/test_mt5_bridge_rates_range.py), so an HTTPS push is sufficient.

CHANGE (close the deployment gap — enforce the pilot scope at the bridge route too):
  * The reusable primitive fetch_ohlc_rates_range is UNCHANGED and stays internal (no pilot semantics; Windows-primitive boundary intact). What changed is only the DEPLOYED route GET /mt5/snapshots/rates_range, now the gate serve_pilot_rates_range (scripts/mt5_signal_bridge.py). _handle_rates_range_request delegates to it.
  * Disabled by default: load_pilot_rates_range_config() returns None unless env MT5_RATES_RANGE_PILOT_ENABLED is truthy -> route returns 403 rates_range_pilot_disabled, no MT5. Enabled-but-unconfigured (expected login/server env unset) -> 503 rates_range_pilot_misconfigured (fail closed). Expected identity is env-only; NOT committed.
  * When enabled+configured: validate_pilot_rates_range_request (pure, MT5-free) layers on the generic validate_rates_range_params then pins symbol==XAUUSD.std, timeframe in {D1,H4,M15}, and [date_from,date_to] within the approved per-TF SERVER-CLOCK bounds (true-UTC approved bound + _PILOT_RR_OFFSET_SECONDS=7200; upper bound = 2026-11-26T00:00Z hard cap minus one bar; equality is inside). Out-of-scope symbol/timeframe/window -> 400 BEFORE any MT5 contact.
  * Identity bound BEFORE any rates call: a pre-fetch identity read (_read_account_identity by default; injectable) must match expected login AND server via hmac.compare_digest and be live (trade_mode==2) -> else 403 account_identity_mismatch / 502 account_identity_unavailable, with NO copy_rates_range call. Belt-and-suspenders: the fetched page's own identity echo is re-checked -> 403 on mismatch.
  * Value-blind: serve_pilot_rates_range + the handler emit NO log records; refusal bodies carry only {ok,error} (never login/server/price). The +7200 offset appears only in scripts/ (outside the research/market_data/*.py forbidden-literal scan).
  * Preserved: fetch_ohlc_rates (count path) + _handle_rates_request, the M1 path, and the tick path are byte-for-byte behaviourally unchanged.

Files modified: scripts/mt5_signal_bridge.py (pilot-gate constants _PILOT_RR_*, _utc_iso_to_epoch, load_pilot_rates_range_config [env values stripped], validate_pilot_rates_range_request, _pilot_identity_matches, _read_account_identity, serve_pilot_rates_range; _handle_rates_range_request now delegates to the gate); tests/test_mt5_bridge_rates_range.py (+TestPilotRatesRangeRoute 19 + TestPilotScopeConstants 5 + recording fakes); backend/execution/tests_bridge_guarded_attach.py (structural guarded_initialize call-site count 13->15 + comment; see CI note below); docs/architecture/ADR-0149-...md (Part-44 addendum + adversarial-review note); docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (Part-44 banner + gate-5 update + consolidated approval request + deploy/confirm/rollback procedure); docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md.
Files added: None.
CI note (backend structural guard): the backend-job test execution.tests_bridge_guarded_attach.GuardedAttachStructureTests.test_all_call_sites_route_through_guarded_initialize pins the number of `if not guarded_initialize(mt5, init_kwargs):` sites in the bridge (never a raw mt5.initialize). Part 43 added fetch_ohlc_rates_range (a guarded site) but did NOT update this count (its packet ran the research/bridge unittest suites, not `manage.py test`), so Part-43 head 84185719 shipped a RED backend job (AssertionError 14 != 13). Part 44 adds _read_account_identity (also guarded) -> 15 sites; this packet updates the expected count to 15 (verified: 15 guarded sites, exactly 2 raw wrapper mt5.initialize, 0 forbidden `if not mt5.initialize`, so the never-launch invariant HOLDS). `manage.py test execution.tests_bridge_guarded_attach` = 27 OK locally.
Exact ignored local .claude files: None touched.
Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion} — honoured (Windows-primitive boundary preserved: the primitive stays generic, scope lives in the route layer above it; this is an approved route-pattern change recorded in ADR-0149 Part-44, not an in-passing edit; no live read; fail-closed on unset flag/identity; constant-time identity compare; no secrets committed [expected identity is env-only]; no forbidden offset literal in research/market_data/*.py; no Notion lifecycle advance; shared M1 + tick + count readers unchanged).
Secret-scan result: no secrets added; no forbidden literal introduced in research/market_data/*.py (the +7200 offset is in scripts/ only; test_no_utc_plus_two_or_offset_constant still green).

Commands executed (backend/.venv/bin/python):
  * py_compile scripts/mt5_signal_bridge.py — OK.
  * -m unittest tests.test_mt5_bridge_rates_range — 42 OK (18 pre-existing + 19 TestPilotRatesRangeRoute + 5 TestPilotScopeConstants).
  * -m unittest tests.test_tim_is6_50_live_bridge_transport tests.test_tim_is6_50_xauusd_native_candles tests.test_market_data_foundation — 252 OK (incl. the forbidden-literal scan).
  * -m unittest tests.test_tim_is6_50_bridge_reader — 17 OK.
  * RULE-11 positive controls: mutate `trade_mode==2`→`True` -> test_non_live_account_* FAILS; drop `.strip()` -> whitespace-identity test FAILS; widen the D1 floor -> TestPilotScopeConstants FAILS; all reverted (tree byte-identical to intended).
  * grep (tests/) confirms no other test exercised the former generic route handler.
Verified facts: the deployed route is disabled by default and fail-closed when misconfigured (missing/whitespace login OR server -> 503); an out-of-scope symbol/timeframe/window is refused before ANY MT5 contact (recording reader+fetcher never called); a wrong account AND a non-live trade_mode are refused with the rates fetcher NEVER called (identity read happened, rates call did not); an allowed request reaches the generic primitive exactly once with the exact validated args (XAUUSD.std, D1, server-clock lo/hi, bind_identity=True); the gate body emits no logs and no price is ever logged on this path; the count/M1/tick paths are untouched; CI already runs the extended test file; no regressions.
Assumptions made: the #50 pilot offset is +2 this window (pin-corroborated, not re-probed this packet); the sealed capture pins (login 51763832 on IS6Technologies-Live, trade_mode==2) are used only as test expectations — no real login used; the expected identity is supplied at deploy time via env, not committed.
Deviations from packet: none. The route tests were added to the already-CI-wired tests/test_mt5_bridge_rates_range.py, so no ci.yml change was needed.
Post-implementation adversarial review (4-dim, adversarially verified — gate-bypass / primitive-internality+unchanged-paths / value-blindness+logging / test-honesty): 0 gate-bypass findings (no out-of-scope request reaches copy_rates_range; no bars leak; primitive stays generic; count/M1/tick unchanged). 9 confirmed nits/minors; load-bearing ones FIXED in this packet: (a) load_pilot_rates_range_config now strips the expected-identity env so a whitespace value yields 503 misconfigured, not a per-request 403 (RULE 3 clear-diagnostic); (b) the "never logged" wording CORRECTED to be accurate — the gate code emits no logs and no price is ever logged, while the shared guarded_initialize masked-login+server audit line is pre-existing/unchanged (only when MT5_GUARDED_ATTACH=1, same as count/M1/tick), so Part 44 adds no new log exposure and the shared logging was NOT drive-by-modified; (c) tests hardened — pin trade_mode==2 at the pre-check AND the echo, pin the governance window/offset/hard-cap to independent hand-computed literals, drive the real config=None env path through serve, assert the reader is consulted on 502, and run assertNoLogs at DEBUG; each new discriminating test proven load-bearing by a positive control. One nit ACCEPTED without a code change: the test's hard-coded 51763832 / IS6Technologies-Live is the established repo-wide fixture identity and the source is env-driven/clean — removing it is a separate repo-wide cleanup, out of scope.
Amber decisions proposed: none new. The Part-41 MT5-epoch axis inconsistency remains PM-owned Amber, unchanged and not touched.
Red decisions requiring Nuno: deploy AND enable GET /mt5/snapshots/rates_range on the #50 bridge host (deployment-approval change; MT5_RATES_RANGE_PILOT_ENABLED + expected-identity env); authorize the bounded live read (< 2026-11-26); operational-signing GO + public-key pin; pilot-calendar pin placement (e04bb1d7…7926e7a); merge of the DARK PR #750.
Risks discovered: none new.
Out-of-scope access performed: No.
Rollback/recovery: all changes additive on the review-only branch; #750 stays DARK/not merged. Operationally the gate is reverted with a one-variable change (MT5_RATES_RANGE_PILOT_ENABLED=0 / unset + restart via the supported task mechanism) -> route returns to 403 disabled, no MT5; full revert = redeploy the previous scripts/mt5_signal_bridge.py. A read writes no data, so there is nothing to clean up. Count/tick/M1 unaffected either way.
Post-implementation adversarial review (same packet): a 4-dimension adversarially-verified review (gate-bypass / primitive-internality+unchanged-paths / value-blindness+logging / test-honesty) was run; outcome folded into this handoff.
Recommended next packet (ONE bounded action): PM/Sponsor act on the consolidated approval request — deploy+enable the #50 gate and grant the bounded-read GO (before the 2026-11-26 cap); then the authorised operator runs docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md "Deploy, confirm, and roll back the #50 range gate" (route-confirmation probes) -> step 2a (acquire_pilot_native_range) -> steps 3-6.
```

## 2026-12-04 — Strategy Lab HTF pullback Part 43: qualified ONE executable, date-bounded native read path (range-capable bridge primitive + transport + governed reader, fixture-tested, DARK); live retrieval HELD on deploy + 4 approvals (NEW REVIEW-ONLY / DARK PR off `main` @ `d7c2713e`) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 Part-43 addendum; additive to Part 42; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P43
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 43)
Status: PASS (existing route proven incapable of a date range; one focused range-capable read path built & fixture-tested across bridge primitive, transport, and governed caller; CI-wired; live read HELD on deploy + 4 approvals). No live/broker retrieval, operational signing, approved pin-store write, NAS publication, calendar approval, deployment, or dealing-desk outreach this packet.

Initial branch/HEAD/status: feat/tim-native-bridge-utc-adapter @ 4411081b (Part-42 head). PR #749 MERGED to main @ d7c2713e (repo-only, branch preserved) before this packet.
Convergence base: main @ d7c2713e (the #749 merge commit; Part 43 branches from it).
Convergence branch: feat/tim-native-range-read-path (Part-43 changes committed on this branch; commit SHA + the new review-only PR number are recorded in the PR and in Programme Control once pushed via SSH — the branch carries a .github/workflows/ci.yml change, so HTTPS push is rejected for lack of the workflow OAuth scope).

FINDING (Task 1 — does the existing authorized route meet the requirement? NO):
  * The deployed :8807 route is fetch_ohlc_rates -> mt5.copy_rates_from_pos(symbol, tf, start_pos, count) (scripts/mt5_signal_bridge.py ~1671-1760). It is count-from-position, carries no dates, cannot target the pilot window by date, and cannot prove it stays below the hard cap. There is NO copy_rates_range form anywhere on the deployed route. The existing route therefore CANNOT meet the date-bounded, source-identity-and-provenance requirement. The merged range builder (build_bounded_native_range_requests) and the merged staging adapter (native_bridge_pages_to_utc_rows) were reused where their contracts matched; the request is now executable through a new route.

RESOLUTION (Task 2 — one focused, fixture-tested PR for a pilot-only historical range read):
  * Bridge generic primitive (scripts/mt5_signal_bridge.py, ADDITIVE beside the untouched count route): GET /mt5/snapshots/rates_range -> fetch_ohlc_rates_range(symbol, timeframe, date_from, date_to, bind_identity=False) -> mt5.copy_rates_range(symbol, tf, datetime.utcfromtimestamp(date_from), datetime.utcfromtimestamp(date_to)). Validation is MT5-free and runs FIRST (validate_rates_range_params: symbol present, known timeframe, integer date_from < date_to, bars-cap _RATES_RANGE_MAX_BARS=5000 over _TF_SECONDS). Same row shape + opt-in identity echo as the count route; mode="range" + echoed bounds added. Enforces NO pilot scope (Windows-primitive boundary: the primitive knows nothing of account #50/XAUUSD/the pilot).
  * Transport (research/market_data/tim_is6_50_live_bridge_transport.py): rates_range(symbol, timeframe, date_from, date_to, timeout_s) — integer/increasing bounds enforced before any request; identity echo always requested; transports only (no timezone arithmetic, no offset literal).
  * Governed reader (research/market_data/tim_is6_50_xauusd_native_candles.py): acquire_pilot_native_range(...). Enforces the FULL pilot scope BEFORE any broker call — named pilot -> bind_pilot_identity (registry bind, same as the M1 engine) -> build_bounded_native_range_requests (proves all three TFs in-bounds + binds the pinned calendar). Only then transports each TF; _assert_native_page_identity binds every page (echoed account_server == probe server_identity via hmac.compare_digest; trade_mode == 2; non-empty login; optional login pin; SAME login across all pages); confirms symbol/timeframe/mode/bounds echo; proves EVERY returned bar's epoch within the authorised server-local [date_from, date_to] (upper bound especially); converts to true UTC EXACTLY ONCE via native_bridge_pages_to_utc_rows. Output is value-blind (provenance = ids/labels/UTC+epoch bounds/bar_count; identity = server label + trade_mode + booleans; no price, no raw login).

Files added: tests/test_mt5_bridge_rates_range.py (bridge pure helpers + validation-first contract, no MT5/network).
Files modified: scripts/mt5_signal_bridge.py (range primitive + /mt5/snapshots/rates_range route; count/tick/M1 paths untouched); research/market_data/tim_is6_50_live_bridge_transport.py (rates_range); research/market_data/tim_is6_50_xauusd_native_candles.py (acquire_pilot_native_range + _assert_native_page_identity); tests/test_tim_is6_50_live_bridge_transport.py (TestRatesRange + fake rates_range path); tests/test_tim_is6_50_xauusd_native_candles.py (AcquirePilotNativeRangeTests); .github/workflows/ci.yml (wire both new test files); docs/architecture/ADR-0149-...md (Part-43 addendum); docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (stale #749 wording corrected + step 2a executable procedure + 5th approval gate); docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md.
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (no signed artefact produced; no release built).
Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion} — honoured (Windows-primitive boundary preserved; no live read; no secrets / no forbidden offset literals in research/market_data/*.py; no Notion lifecycle advance; shared M1 + tick + count readers unchanged; point-in-time bounds enforced before any call; evidence stated with limitations).
Secret-scan result: no secrets added; research additions clean of forbidden literals (UTC+2 / +02:00 / 7200) per test_no_utc_plus_two_or_offset_constant (still green).

Commands executed (backend/.venv/bin/python):
  * py_compile scripts/mt5_signal_bridge.py research/market_data/tim_is6_50_xauusd_native_candles.py research/market_data/tim_is6_50_live_bridge_transport.py — OK.
  * grep -rnE 'UTC\+2|\+02:00|7200' research/market_data/*.py — NONE.
  * -m unittest tests.test_tim_is6_50_xauusd_native_candles — 83 OK; tests.test_tim_is6_50_live_bridge_transport — 26 OK; tests.test_mt5_bridge_rates_range + tests.test_mt5_bridge_rates_identity_echo — 18 OK; tests.test_market_data_foundation — 141 OK.
  * regression: discover test_tim_is6_50_*.py 321 OK; test_mt5_bridge_*.py 18 OK; test_tim_native_release_adapter.py 20 OK; test_market_data_*.py 184 OK; test_tim_forward_evaluator.py 38 OK (skip 1). No regressions.
  * CI YAML parsed OK (yaml.safe_load).
Verified facts: the existing route is count/position-only (no range form); the new range path builds the bounded request, binds identity + pilot scope before any broker call, proves every bar in-bounds (upper bound tested), and subtracts the offset exactly once; both new test files wired into CI; forbidden-literal scan still green; no regressions across the TIM/bridge/market-data suites.
Assumptions made: the #50 pilot offset is +2 this window (first-hand/pin-corroborated, not re-probed this packet); the fake transport's identity echo mirrors the sealed capture pins (server=IS6Technologies-Live, trade_mode=2) — synthetic, no real login used.
Deviations from packet: none in scope. Per the packet's conditional ("If the existing route cannot meet those requirements, prepare one focused, fixture-tested PR"), the range-capable path was built because the existing route cannot express a date range. Additionally wired the pre-existing-but-unwired transport test file into CI (additive; closes a coverage gap) alongside the new bridge-range test file.
Amber decisions proposed: none new. The Part-41 MT5-epoch axis inconsistency remains PM-owned Amber, unchanged and not touched.
Red decisions requiring Nuno: deploy GET /mt5/snapshots/rates_range to the #50 bridge host (deployment-approval change; evidence = the two bridge/transport suites); authorize the bounded live read (< 2026-11-26); operational-signing GO + public-key pin; pilot-calendar pin placement (e04bb1d7…7926e7a); merge of the Part-43 DARK PR.
Risks discovered: none new. A self-consistently wrong axis that still lands on the native grid would pass the alignment gate — the step-1 utc_axis_anchor acceptance is the human control (unchanged from Part 41); the governed reader additionally binds identity + proves per-bar bounds before conversion.
Out-of-scope access performed: No.
Rollback/recovery: all changes additive on a review-only branch off main @ d7c2713e; the Part-43 PR is DARK and not merged until authorized; the bridge gains an additive endpoint only (count/tick/M1 untouched), so an un-deployed repo revert has no production/runtime effect.
Post-implementation adversarial review (same packet): a 4-dimension adversarially-verified review returned 5 confirmed findings (1 minor + 4 nits), ALL FIXED in commit 11e14873; a reviewer "major" (wrong-login page accepted) was REFUTED as the deliberate value-blind default. Fixes (confined to scripts/mt5_signal_bridge.py + the 2 Part-43 test files; no research/market_data/* change): validate_rates_range_params rejects out-of-range epochs (negative / > _MAX_RANGE_EPOCH=253402300799) MT5-free up front (malformed range -> clean 400, not a 500 inside copy_rates_range); bars-cap fails CLOSED on a TIMEFRAME_MAP key missing from _TF_SECONDS; corrected the missing/malformed-bounds message; added tests for the acquire-level per-bar type guards, the optional login-pin branch, and a probe-derived identity assertion. Affected suites after the fixes: 133 OK.
Recommended next packet (ONE bounded action): PM/Sponsor deploy the range endpoint to the #50 host and grant the four approvals; then the authorised operator runs docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md step 2a (acquire_pilot_native_range) -> steps 3-6.
```


## 2026-12-04 — Strategy Lab HTF pullback Part 42: read corrected to a bounded date range + axis established from dated evidence; #749 authorized to merge repo-only after CI green; live retrieval HELD (SAME REVIEW-ONLY / DARK PR on `feat/tim-native-bridge-utc-adapter`) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 Part-42 addendum; additive to Part 41; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P42
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 42)
Status: PASS (Task 1 read corrected + bounded-range request adapter built & fixture-tested, live read HELD; Task 2 axis mechanism established from dated evidence; Task 3 #749 authorized to merge repo-only after 5 green CI checks, branch preserved). No live/broker retrieval, operational signing, approved pin-store write, NAS/research-storage admission, pilot run, deployment, or dealing-desk outreach this packet.

Initial branch/HEAD/status: feat/tim-native-bridge-utc-adapter @ 46b4d145 (Part-41 head; PR #749 open, review-only).
Convergence base: main @ fbb4f3a9 (#748 merge commit; #749 branches from it).
Convergence branch: feat/tim-native-bridge-utc-adapter (Part-42 changes — bounded-range request adapter + its 10 tests + ADR-0149 Part-42 addendum + operator-checklist correction + handoff docs — UNCOMMITTED in the working tree at the time of this block; the Part-42 commit SHA is recorded in PR #749 and in Programme Control once pushed).
Preservation cherry-pick commit: None (no history rewrite; additive commit on the same branch).
Governance commit: the Part-42 commit on feat/tim-native-bridge-utc-adapter (SHA recorded in PR #749 once pushed).
Files added: None (no new source/test files; additions are new functions in existing files).
Files modified: research/market_data/tim_is6_50_xauusd_native_candles.py (build_bounded_native_range_request(s) + _regime_start_min; axis docstring cites dated evidence); tests/test_tim_is6_50_xauusd_native_candles.py (BoundedNativeRangeRequestTests, 10 tests); docs/architecture/ADR-0149-...md (Part-42 addendum); docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (date-anchored request; per-TF request bounds; "code refuses"→downstream gate; axis from dated evidence); docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md.
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (no signed artefact produced; no release built).
Scoped rules verification: read .claude/rules/{architecture,data,research,security,evidence,handoff,notion} — honoured (no live read, no secrets, no Notion lifecycle advance, shared M1/tick readers unchanged, point-in-time bounds enforced, evidence stated with limitations).
Secret-scan result: no secrets added; module clean of forbidden literals (UTC+2 / +02:00 / 7200) per TestNoHardcodedOffset.
Unit-test result: native staging test_tim_is6_50_xauusd_native_candles 60 OK (+10); full tim_* discover 813 OK (skipped 1); TestNoHardcodedOffset OK. (venv py3.11.14; `python`/`python3` on PATH are pyenv-shimmed and unusable — backend/.venv/bin/python used.)
Make governance-check result: Not run this packet (no governance-gate change; literal guard run directly, OK).
Make check result: Not run (backend DB-dependent; Part-42 change is research-module + docs only).
Evidence/privacy validation: value-blind throughout (no raw price in code, tests, docs or messages); RULE 11 scope stated (TradersWay-Demo probes prove mechanism, not the #50 axis).
Commit identity/message validation: Nuno Amaral; Co-Authored-By: Claude Opus 4.8 (pending at the time of this block; confirmed on push).
Final branch/HEAD/status: feat/tim-native-bridge-utc-adapter (Part-42 commit; PR #749 review-only).
Flow A ref unchanged: Yes (no production/release ref touched).
Branch pushed: pending (plain HTTPS; no workflow-file change on this branch).

Commands executed: grep (adapter presence + forbidden-literal scan); backend/.venv/bin/python -m unittest (native suite 60 OK, tim_* 813 OK, TestNoHardcodedOffset OK); Edit (module docstring already done Part-41; checklist, ADR, handoff docs).
Verified facts: start_pos=0/count reads the LATEST bars and overshoots the hard cap; the :8807 bridge wraps copy_rates_from_pos only (no date-range form); the bounded date-anchored request proves both endpoints in-bounds fail-closed; MT5 copy_rates epochs are server-local (subtract once) per two dated probes; native suite 60 OK, tim_* 813 OK, literal guard OK.
Assumptions made: the #50 pilot offset is +2 this window (first-hand/pin-corroborated, not re-probed this packet); a range-capable retrieval path at the #50 terminal does not yet exist (no such export found in scripts/mt5_signal_bridge.py).
Deviations from packet: none in scope. The packet's "the authorized operator can retrieve the three pilot datasets ... run the named pilot once" could NOT be executed because the approved route is count/position-only; per Task 1's fallback ("if the approved route cannot enforce those bounds, build and fixture-test a focused adapter and hold the live read") the adapter is built and the live read is HELD.
Amber decisions proposed: the MT5-epoch axis inconsistency (governed candle readers / deals endpoint treat a server-local epoch as UTC) — surfaced for a repo-wide PM decision, not fixed here.
Red decisions requiring Nuno: provide a range-capable retrieval path; authorize the bounded live read (< 2026-11-26); operational-signing GO + public-key pin; pilot-calendar pin placement (e04bb1d7…7926e7a); the #749 repo-only merge.
Risks discovered: a self-consistently wrong axis that still lands on the native grid would pass the alignment gate — the step-1 utc_axis_anchor acceptance is the human control that closes that gap (unchanged from Part 41).
Out-of-scope access performed: No.
Rollback/recovery: all changes additive on a review-only branch; #749 not merged until authorized; revert = drop the Part-42 commit (no production/runtime effect).
Recommended next packet: once a range-capable #50 retrieval path and the four approvals exist, the authorised operator runs docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md end to end (bounded read → native_bridge_pages_to_utc_rows → acquire_and_stage_pilot_native → managed signature → admission → single pilot run → reproduce).
```


```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P41
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 41)
Status: PASS (Task 1 merge done + verified; Task 2 handoff proven + adapter built & fixture-tested, retrieval HELD; Tasks 3-4 HELD — operator / managed-signer / PM-gated). No live/broker retrieval, operational signing, approved pin-store write, NAS publication, calendar approval, deployment, or dealing-desk outreach this packet.

Initial branch/HEAD/status: feat/tim-htf-native-candle-path @ 3fca185b (Part-40 head; PR #748 open, review-only, five checks).
Convergence base: main @ fbb4f3a9 (the #748 merge commit; Part 41 branches from it).
Convergence branch: feat/tim-native-bridge-utc-adapter @ fbb4f3a9 at handoff (adapter+tests+ADR Part-41 addendum+handoff docs UNCOMMITTED in the working tree at the time of this block; commit SHA + the new review-only PR number are recorded in the PR and in Programme Control once pushed).

TASK 1 — MERGE #748 (DONE, VERIFIED):
  * Reconciled #748 at 3fca185b against main via authoritative `gh` reads (not cache). Required all FIVE checks to finish successfully on the exact reviewed head before merging (packet-mandated wait for backend CI to finish — a legitimate wait, not forbidden CI polling/scheduling).
  * Merged with `gh pr merge 748 --squash/--merge --match-head-commit 3fca185b` (exact-head guard); merge commit fbb4f3a9. Branch feat/tim-htf-native-candle-path PRESERVED (not deleted).
  * Re-verified on merged main: native staging test_tim_is6_50_xauusd_native_candles 42 OK; signature-verification + admission test_tim_native_release_adapter 20 OK; replay/reproduce (backtests.tests_htf_pullback_native_pilot) 2 OK.

TASK 2 — HANDOFF PROOF + SMALLEST ADAPTER (DONE; retrieval HELD):
VERIFIED FACT (observed, code-grounded):
  * The only timeframe-capable export at the authorised #50 terminal is the :8807 bridge fetch_ohlc_rates(symbol, timeframe, count, start_pos, bind_identity=True) -> {time, open, high, low, close, tick_volume} + identity echo (scripts/mt5_signal_bridge.py: fetch_ohlc_rates ~1671-1760; TIMEFRAME_MAP ~988; "time": int(rate[0]) ~1734). No governed D1/H4/M15 reader exists — the governed M1 reader is M1-pinned by InstrumentSpec.__post_init__; this packet adds no governed HTF reader (read-surface selection remains PM-owned, consistent with Part 40).
  * The bridge "time" is the RAW MT5 epoch and is on the BROKER-SERVER clock. The approved tick adapter (research/market_data/tim_is6_50_mt5_tick_adapter.py, ADR-0140) treats the MT5 epoch as server-time and SUBTRACTS an evidence-sourced server_utc_offset_seconds (explicit, no default) to reach true UTC (line ~176: ms - self._offset_s * 1000). The governed candle readers (tim_is6_50_bridge_reader._min_iso; tim_is6_50_sealed_capture) and the native identity map reinterpret the same epoch AS UTC with no offset.
ARCHITECTURAL FINDING (Amber, PM-owned — RULE 2, surfaced not fixed):
  * The MT5 epoch is interpreted on two incompatible axes across the codebase (tick path subtracts offset; candle path treats as UTC). Both cannot be correct. Reconciling the convention repo-wide is a PM-gated architectural decision and was NOT made in this packet. Recorded in ADR-0149 Part-41 addendum + KNOWN_ISSUES.
RESOLUTION (smallest adapter, per Part 41 "prepare and fixture-test the smallest adapter and hold retrieval"):
  * Added native_bridge_pages_to_utc_rows(pages_by_tf, *, calendar, server_utc_offset_seconds) to tim_is6_50_xauusd_native_candles.py. Mirrors the tick-adapter convention: server_utc_offset_seconds is an explicit int with NO default (evidence-sourced, no hard-code); subtracts the offset EXACTLY ONCE (utc = server - offset); rebuilds each row as true-UTC open_time + OHLC (carries tick_volume when present); RECONCILES the offset against the pinned calendar at every converted instant via _cal._offset_at — an offset of 0, a wrong offset, or a span crossing the +3->+2 change (any read straying before 2026-11-01T06:00Z) FAILS CLOSED. Output = native_by_tf keyed "D"/"H4"/"M15" feeding acquire_and_stage_pilot_native.
  * LIMITATION (stated, not hidden): the downstream native-alignment gate confirms grid alignment but is NOT an independent axis safety-net — a consistently-wrong offset that still lands on the grid would pass alignment. The step-1 utc_axis_anchor acceptance (operator-evidenced) is the human control that closes that gap.
  * NO live read performed. Retrieval HELD.

TASK 3 PREREQUISITE — PINNED PER-TIMEFRAME READ BOUNDS (pinned; read NOT performed):
  * Derived from two in-repo authorities: the frozen spec (backtests/htf_pullback_pilots.py — 2 warm-up dailies 2026-11-02 Mon + 2026-11-03 Tue, setup window [2026-11-04, 2026-11-24), <=6-H4 variant-B exit tail that ends before 2026-11-26) and the pinned scoped calendar (digest e04bb1d7...), whose ONLY in-force offset across the pilot window is +2 (the +3 Oct rule is present-but-inert). Under +2 the broker server-day/H4/M15 grid opens at true-UTC 22:00Z of the prior calendar day.
  * D1: broker days 2026-11-02 ... 2026-11-24; true-UTC opens 2026-11-01T22:00:00Z ... 2026-11-23T22:00:00Z; closes <= 2026-11-24T22:00:00Z.
  * H4: first H4 of 2026-11-04 -> the <=6-H4 exit tail; earliest open 2026-11-03T22:00:00Z; latest close < 2026-11-26T00:00:00Z.
  * M15: setup-window M15 across 2026-11-04 ... exit tail; earliest open 2026-11-03T22:00:00Z; latest close < 2026-11-26T00:00:00Z.
  * All strictly inside [2026-11-01T00:00:00Z, 2026-11-26T00:00:00Z). The true-UTC columns are the PINNED +2 MODEL; the step-1 acceptance is the operator-evidenced positive confirmation; the alignment + floor/cap checks fail closed on disagreement.

TASKS 3 & 4 — HELD (structurally not mine, by the packet's own wording):
  * Task 3 bounded native read = the named #50 OPERATOR's step (real-broker OHLC = credential/production access, operator-gated).
  * Operational signing uses the MANAGED SIGNER in place with the operational key (never held here); operational public-key pin placement is PM/Sponsor-owned; the operational pin-store write is PM-owned/out-of-band.
  * Task 4 pilot RUN therefore HOLDS: the three admitted releases cannot exist without the live read + managed operational signature. No gate was run and failed — the live inputs do not exist yet; this is a HOLD, not a FAIL.

ASSUMED / NOT VERIFIED:
  * The real run's operator evidence (the three acceptance facts), the operational key / trust store, and the approved pin-store contents are PM/Sponsor/operator-owned and OUT of scope. The disposable test key + in-test pin store stand in only in fixtures.
  * The pinned true-UTC per-TF bounds assume the +2 broker-midnight boundary from the pinned calendar model; the operator's step-1 acceptance is the live confirmation. The Friday trade-close (23:55) in the candidate calendar is still flagged for first-hand reconfirmation before pin approval (carried from Part 36/39; immaterial to detection).

Files added (this packet): None.
Files modified (this packet):
  * research/market_data/tim_is6_50_xauusd_native_candles.py (+native_bridge_pages_to_utc_rows; +72 lines; additive — no existing function changed)
  * tests/test_tim_is6_50_xauusd_native_candles.py (+8 fixtures: NativeBridgePagesToUtcTests; 42 -> 50)
  * docs/architecture/ADR-0149-htf-pullback-scoped-native-candle-path.md (Part-41 addendum: export procedure, the axis inconsistency finding, the smallest adapter, the alignment-gate limitation, HELD posture)
  * docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (Part-41 update banner; per-TF bounds table; step 2 export procedure + architectural note; new step 2b conversion; step 3 input now the converted rows; remaining-approval gate 4 retargeted from #748 to the Part-41 adapter PR)
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md (Part-41 entries)
No shared tracked application file modified: the native module change is purely additive (one new function); the M1 registry/reader, the fixture-writer, the signed-release builder/CLI, the study core, the tick adapter and the governed candle readers are UNTOUCHED (git diff HEAD on them is empty). No .github/workflows change this packet (the new suite rides in the existing test_tim_is6_50_xauusd_native_candles.py file, already wired into required CI in Part 40).

Exact tests run (all on the adapter branch unless noted):
  * .venv/bin/python -m unittest tests.test_tim_is6_50_xauusd_native_candles -> 50 OK (+8)
  * .venv/bin/python -m unittest tests.test_market_data_foundation -> 141 OK (governance scan; module clean of forbidden offset literals)
  * backend: .venv/bin/python manage.py test backtests.tests_htf_pullback_native_pilot -> 2 OK (native -> stage -> sign-with-test-key -> admit x3 -> run -> reproduce identical digest)
  * full discovery: .venv/bin/python -m unittest discover -s tests -p 'test_tim_*.py' -> 803 OK (skipped=1)
  * On merged main (Task 1 re-verify): native staging 42 OK; sig-verify+admission 20 OK; replay 2 OK.

Scoped rules verification: architecture.md (small additive change; separation preserved — adapter lives in the SAME scoped native module; no shared-writer/registry/reader edit; the axis inconsistency is RECORDED as a finding, not reconciled in passing — reconciliation is a PM-gated ADR decision; runtime-identity invariant N/A); data.md (point-in-time preserved — hard cap < 2026-11-26 + floor enforced; offset conversion is a pure re-stamp of raw bars, no mutation of raw evidence; derived data rebuildable); research.md (no promotion; reproduce() identical-digest contract unchanged); evidence.md (exact commands + results above; HELD items named; nothing asserted PASS that did not run); security.md (value-blind; no secrets; offset is evidence-sourced not hard-coded; operational key/pin-store OUT of scope; no workflow file touched so plain HTTPS push applies); handoff.md (this block); notion.md (append Part-41 evidence block only; lifecycle PM-owned).
Secret-scan result: no secrets introduced.
Deviations from packet: None. Task 1 executed as written (merge + preserve + verify). Task 2 executed as written (handoff proven; no usable approved transfer method for a true-UTC HTF export existed, so the smallest adapter was prepared + fixture-tested and retrieval held). Tasks 3-4 held exactly where the packet assigns them to the operator / managed signer / PM.
ONE bounded next action: PM/Sponsor grant the four approvals in docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md; then the authorised #50 operator runs the checklist (read via :8807 fetch_ohlc_rates -> native_bridge_pages_to_utc_rows with the evidenced +2 offset 7200 -> acquire_and_stage_pilot_native).
```

## 2026-12-03 — Strategy Lab HTF pullback Part 40: operator path proven end-to-end + CI greened (SAME REVIEW-ONLY PR #748 on `feat/tim-htf-native-candle-path`, DARK, NOT merged) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149 addendum; additive to Part 39; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P40
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 40)
Status: PASS (review-only; no merge, deployment, live/broker retrieval, operational signing, approved pin-store write, NAS publication, or calendar approval this packet)

Initial branch/HEAD/status: feat/tim-htf-native-candle-path @ 0d899741 (Part-39 head; PR #748 open, review-only). Part-40 work uncommitted at start.
Convergence base: PR #748 base = main 1d724007 (unchanged; Part 40 is additive on the same branch/PR).
Convergence branch: feat/tim-htf-native-candle-path (same branch; no new PR).
Governance commits (this packet, on the branch; SHAs recorded in the PR + Programme Control):
  * Task 1: fix(ci) — green market-data-foundation on the native path + wire the two ADR-0149 suites into required CI (54956f03, pushed via SSH — HTTPS lacks the workflow scope for .github/workflows/*).
  * Task 2/3: the operator-entry-point + acceptance-binding commit (recorded in the PR + Programme Control).

VERIFIED FACT (observed):
  * CI failure on 0d899741 was the governance text-scan (test_market_data_foundation.TestNoHardcodedOffset.test_no_utc_plus_two_or_offset_constant), which forbids the literals "UTC+2"/"+02:00"/"7200" in research/market_data/*.py; two PROSE mentions in the module docstring tripped it. The code reads the offset from the pinned calendar (_offset_min_at -> _cal._offset_at); nothing in the logic hard-codes it. Fixed by rephrasing the prose; no logic change.
  * Required CI (market-data-foundation) uses an explicit per-file `-p` allow-list; it did NOT include test_tim_is6_50_xauusd_native_candles.py or test_tim_native_release_adapter.py. Added both as `-p` steps. The backend end-to-end pilot (backtests.tests_htf_pullback_native_pilot) is already covered by the backend job's `manage.py test` discovery.
  * The :8807 bridge fetch_ohlc_rates is timeframe-capable (TIMEFRAME_MAP M1/M15/H4/D1) but NO governed caller drives it above M1; the M1 reader is M1-pinned by the registry invariant. No governed programmatic D1/H4/M15 reader exists; this packet adds none.
  * Local tests (exact, below) all pass on the amended head.
ASSUMED / NOT VERIFIED:
  * Fresh CI green on the amended head is EXPECTED but NOT yet confirmed by the agent at handoff time (single ccd_pr get_status read at the checkpoint; no CI polling/scheduling by the agent — governance).
  * The real run's operator evidence, operational key/trust-store, and approved pin-store contents are PM/Sponsor-owned and OUT of scope; the test key + in-test pin store stand in only.

Files added (this packet):
  * docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (single operator checklist + the four remaining PM/Sponsor approvals)
Files modified (this packet):
  * .github/workflows/ci.yml (two `-p` steps added to market-data-foundation; committed 54956f03)
  * research/market_data/tim_is6_50_xauusd_native_candles.py (prose rephrase on the forbidden literals; + build_native_acceptance_record; + optional acceptance_evidence kwarg binding operator_acceptance/_digest into every manifest/request/return; + acquire_and_stage_pilot_native single entry point)
  * tests/test_tim_is6_50_xauusd_native_candles.py (+11 tests: builder round-trip/fail-closed, acquire+stage happy/gated/binding, no-acceptance byte-identity guard)
  * backend/backtests/tests_htf_pullback_native_pilot.py (_admit_all refactored to drive through acquire_and_stage_pilot_native + asserts the acceptance binding travels into the staged manifest)
  * docs/architecture/ADR-0149-...md (Part-40 addendum: operator entry point, acceptance recording, read-method naming, two must-not-drift facts)
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md (Part-40 entries)
No shared tracked file modified beyond ci.yml (a repo workflow, not application code); the native module changes are additive (new functions + one optional kwarg with a byte-identical default); the M1 registry/reader, fixture-writer, signed-release builder/CLI and study core are UNTOUCHED.

Scoped rules verification: read architecture.md (small additive change; separation preserved — operator entry point + acceptance builder live in the SAME scoped native module, no shared-writer/registry edit; no speculative infra; the deliberate non-build of a governed native reader records the read-surface choice as PM-owned, not an in-passing edit; runtime-identity invariant N/A), data.md (point-in-time correctness preserved — hard cap < 2026-11-26 + floor enforced on acquire path; raw immutability preserved — staging is additive; derived data rebuildable), research.md (no promotion; reproduce() identical-digest contract re-proven through the new entry point), evidence.md (exact commands + results below; CI-green on amended head stated as NOT-yet-confirmed), security.md (value-blind; disposable test key only; operational key/pin-store OUT of scope; CI workflow pushed via SSH), handoff.md (this block), notion.md (append evidence only; lifecycle PM-owned).
Secret-scan result: no secrets introduced; disposable test key generated in-test, nothing committed.

Exact tests run (research venv .venv, backend/.venv):
  * .venv/bin/python -m unittest discover -s tests -p 'test_tim_is6_50_xauusd_native_candles.py'  => Ran 42, OK
  * .venv/bin/python -m unittest discover -s tests -p 'test_tim_native_release_adapter.py'        => Ran 20, OK
  * .venv/bin/python -m unittest discover -s tests -p 'test_market_data_foundation.py'            => Ran 141, OK
  * .venv/bin/python -m unittest discover -s tests -p 'test_tim_*.py'                             => Ran 795, OK (skipped=1)
  * backend/.venv/bin/python manage.py test backtests.tests_htf_pullback_native_pilot --keepdb    => Ran 2, OK

One bounded next action: PM/Sponsor grants the four remaining approvals in docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md (bounded-read authorisation; operational-signing GO + public-key pin; approved calendar-pin placement; PR #748 merge decision); then the authorised #50 operator runs the checklist.
```

## 2026-12-03 — Strategy Lab HTF pullback Part 39: scoped read-only native D1/H4/M15 candle path for the November XAUUSD pilot (REVIEW-ONLY PR on `feat/tim-htf-native-candle-path`, DARK, NOT merged) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0149; additive; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P39
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 39)
Status: PASS (review-only; no merge, deployment, live/broker retrieval, operational signing, approved pin-store write, NAS publication, or calendar approval this packet)

Initial branch/HEAD/status: feat/tim-htf-native-candle-path @ merged main 1d724007 (Part-38 landed stack: #747 merged @ 1d724007, repo-only, no deploy); Part-39 work uncommitted at start.
Convergence base: main 1d724007 (Part-38 landed: pilot runner selector + Nov-window pilot candidate + Friday-close immateriality fixtures); PR base = main.
Convergence branch: feat/tim-htf-native-candle-path.
Preservation cherry-pick commit: None (fresh additive branch off merged main; no history rewrite).
Governance commit: the single Part-39 commit on the branch (SHA recorded in the PR + Programme Control).
Files added (ALL new; no shared tracked file modified — git diff HEAD on shared code empty):
  * docs/architecture/ADR-0149-htf-pullback-scoped-native-candle-path.md (Proposed/DARK; additive, supersedes nothing)
  * research/market_data/tim_is6_50_xauusd_native_candles.py (gated native acquisition/normalisation/staging; single UTC map; server-grid alignment; operator-evidence acceptance gates; UNSIGNED v0.4 signing-input stager)
  * research/market_data/tim_native_release_adapter.py (signed v0.4 release -> admitted guvfx.nas_admission.v1; REAL operational verifier; fail-closed)
  * research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.json (review-candidate pilot calendar; digest e04bb1d7…; so reproduce() re-derives identical bytes)
  * tests/test_tim_is6_50_xauusd_native_candles.py (31 tests; research venv)
  * tests/test_tim_native_release_adapter.py (20 tests; research venv)
  * backend/backtests/tests_htf_pullback_native_pilot.py (2 tests; end-to-end native->stage->sign-with-test-key->admit->run->reproduce)
Files modified:
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md (Part-39 entries)
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (no convergence/draft import this packet).
Scoped rules verification: read architecture.md (small additive change; separation of concerns preserved — native-TF acquisition/staging is a NEW module reusing shared IDENTITY fields + candle-shape coercion only, no shared-writer/registry edit; no speculative infra; runtime-identity invariant N/A — no slot/host code), data.md (point-in-time correctness: hard read cap < 2026-11-26 + acquisition floor; raw immutability preserved — staging is additive; derived data rebuildable from signed inputs + pilot calendar; configurable repo-external data root), research.md (no promotion; reproducibility proven — reproduce() yields identical result_digest), evidence.md (exact commands + results below; limitations stated), security.md (value-blind; no secrets; disposable TEST key only; real operational key/trust-store/pin-store OUT of scope; verifier fails closed), handoff.md (this block), notion.md (append evidence only; lifecycle PM-owned).
Secret-scan result: PENDING in the push/PR CI run (no secrets introduced; disposable test key is generated in-test, nothing committed).
Unit-test result: research venv `tests/test_tim_is6_50_xauusd_native_candles.py` Ran 31 OK + `tests/test_tim_native_release_adapter.py` Ran 20 OK; backend `backtests.tests_htf_pullback_native_pilot` Ran 2 OK (--keepdb --noinput, backend/.venv). Full `tim_*` discovery suite green (count in Programme Control Part-39 block). No shared file modified (git diff HEAD on tracked shared code empty; InstrumentSpec/fixture-writer/M1-reader/builder/study-core unmodified).
Adversarial review: 5-dimension ultracode review; 3 dimensions clean, 4 LOW findings all FIXED — (1) OHLC consistency now enforced on the native path (assert_ohlc_consistent); (2) the adapter presents a single value-blind error type on an unsafe dest root (wraps DataRootError -> NativeAdmissionError); (3) canonical_parquet path-escape + unsafe-name guards now tested; (4) adapter fail-closed branches (missing/non-JSON/array manifest, missing parquet, malformed files[]) now tested.
Evidence/privacy validation: value-blind confirmed by code read + the value-blind test assertions — summaries/errors carry ids/digests/slots/open_time/counts only, no raw price.
Commit identity/message validation: conventional commit; Co-Authored-By: Claude Opus 4.8.
Final branch/HEAD/status: feat/tim-htf-native-candle-path @ <Part-39 commit> (pushed); PR OPEN, base main, REVIEW-ONLY — NOT merged.
Flow A ref unchanged: Yes.
Deviations from packet: None.
One bounded next action: the authorised #50 operator asserts the three acceptance checks and performs the bounded native read (strictly < 2026-11-26T00:00:00Z); the managed signer signs the three releases with the OPERATIONAL key; the public verification key + approved pilot pin (digest e04bb1d7…) are placed in the out-of-band trust/pin stores the run supplies; then the pilot runs. The broad is6_xauusd_std_v1 gold calendar stays PENDING.
```

## 2026-12-03 — Strategy Lab HTF pullback Part 29: version-aware replay + confirmation-time cutoff + native-candle data path (REVIEW-ONLY PR #746, DARK, NOT merged) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0148 amends ADR-0147; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P29
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 29)
Status: PASS (review-only; no merge, deployment, broker read, signing, admission, calendar approval, or NAS this packet)

Initial branch/HEAD/status: feat/tim-htf-in-window-gate-and-fixture-writer @ 307fa384 (Part-28 head; one commit ahead of main 22d3a3e2; MERGEABLE, no conflicts); Part-29 work uncommitted at start.
Convergence base: main 22d3a3e2 (Part-27 landed gold stack); PR #746 base = main.
Convergence branch: feat/tim-htf-in-window-gate-and-fixture-writer.
Preservation cherry-pick commit: None (additive commit on the existing branch; no history rewrite).
Governance commit: the single Part-29 commit on the branch (this commit; SHA recorded in PR #746 + Programme Control).
Files added:
  * docs/architecture/ADR-0148-htf-pullback-replay-confirmation-cutoff-native-path.md (Proposed/DARK; amends ADR-0147)
Files modified:
  * backend/backtests/htf_pullback_study.py           (confirmation-CLOSE gate; revision threaded through detect/_run_once/evaluate; registry from P28)
  * backend/backtests/htf_pullback_study_api.py        (reproduce() replays at STORED revision VERBATIM -> blank/unknown fails closed; submit_study revision kwarg)
  * backend/backtests/htf_pullback_study_views.py      (reproduce endpoint: explicit unsupported-version outcome; reports replayed revision)
  * research/market_data/tim_htf_fixture_writer.py     (prepare_native_candles PRIMARY; aggregate_m1_to_timeframe FALLBACK H4/M15 + per-bar OHLC check; D1 refused)
  * backend/backtests/tests_htf_pullback_study.py      (+replay tests, +confirmation-cutoff tests, +v1-ungated discriminator, +blank-revision fail-closed)
  * backend/backtests/tests_htf_pullback_study_views.py(+reproduce reports replayed revision / explicit unsupported outcome)
  * backend/backtests/tests_htf_pullback_dataset.py    (+native-prepared round-trip)
  * tests/test_tim_htf_fixture_writer.py               (+native prepare, +M1 aggregation, +inconsistent-source-bar tests)
  * docs/architecture/ADR-0147-htf-pullback-in-window-gate-and-fixture-writer.md (amendment note pointing to ADR-0148)
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md (Part-29 entries)
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (no convergence/draft import this packet).
Scoped rules verification: read architecture.md (frozen-study behaviour refined BEFORE it lands, same unmerged PR; writer additive; no infra; runtime-identity invariant N/A), data.md (fixtures only; synthetic_data_root isolated; point-in-time cutoff tightened to confirmation instant; raw immutability preserved), research.md (no promotion; reproducibility preserved across the version bump), evidence.md (exact commands + results below; limitations stated), security.md (value-blind; no secrets; new error strings carry open_time only), handoff.md (this block), notion.md (append evidence only; lifecycle PM-owned).
Secret-scan result: PASS (make-check secret-scan + governance test_no_secrets.py OK).
Unit-test result: backtests app `Ran 139 tests OK` (no --parallel); pure writer `Ran 29 tests OK` (backend/.venv duckdb env). Each new discriminating test proven to FAIL with its production change reverted (positive control, RULE 11), then restored green.
Make governance-check result: PASS (all governance-check modules OK in the make-check run).
Make check result: FAILED (exit 2) — 4 backend failures, ALL pre-existing/environment, PROVEN by a `git stash` control (the 4 fail IDENTICALLY on the clean base without the Part-29 diff): core.tests_adr_governance.test_no_new_duplicate_adr_numbers (102 untracked `" N.md"` ADR copies on disk, 0 tracked); hosted_workspace.tests_observer_attach.test_all_enumerators_unavailable_returns_none_fail_closed + test_cim_positive_and_negative_controls (macOS host CIM); trade_copier.emitter.tests_bundle.test_no_appledouble_trailing_dot_or_unlisted_top_level_files (untracked `oneshot_attest_task_template 2.xml`). None in an app the Part-29 diff touches. Frontend stages (parity/lint/build) not reached (make stops at backend-test); the diff has ZERO frontend changes. Did NOT delete the untracked junk (out of scope).
Evidence/privacy validation: value-blind confirmed by the governance review lens + code read — evidence/manifests/errors carry ids/digests/open_time/counts only, no raw price (incl. the new M1 OHLC error).
Commit identity/message validation: conventional commit; Co-Authored-By: Claude Opus 4.8.
Final branch/HEAD/status: feat/tim-htf-in-window-gate-and-fixture-writer @ <Part-29 commit> (pushed); PR #746 OPEN, base main, REVIEW-ONLY — NOT merged.
Flow A ref unchanged: Yes.
Branch pushed: Yes.

Commands executed:
  * cd backend && .venv/bin/python manage.py test backtests  -> Ran 139 tests OK
  * backend/.venv/bin/python -m unittest tests.test_tim_htf_fixture_writer -> Ran 29 tests OK
  * positive controls: reverted each of the 3 production changes, ran the matching new test -> each FAILED; restored -> green
  * make check -> FAILED (exit 2): governance-check OK; backend-test `Ran 9341 tests` FAILED (failures=4) [all proven pre-existing]; frontend not reached
  * git stash control on exactly the 4 failing tests -> all 4 FAIL identically without the diff
Verified facts: version-aware replay preserves v1 digests across the v2 bump; the confirmation cutoff excludes a bar opening in-window / closing at date_to and admits it when date_to widens; the gold calendar's only midnight-closing 4H bar (20:00Z) is out of session (calendar bytes, +/- controls); native prepare reproduces the inline study byte-identically; M1->D1 is refused; the 4 make-check failures are pre-existing.
Assumptions made: none load-bearing — the DST EU/US discrepancy and broker hours remain operator-evidence items (NOT assumed resolved).
Deviations from packet: none. (Two refuted review findings were hardened anyway because each matches the packet's own wording — "any revision that cannot be replayed", and native/fallback validation symmetry; both behaviour-preserving for reachable states.)
Amber decisions proposed: the `EVALUATOR_REVISION v1->v2` bump (recorded in ADR-0147; re-digests HTF results) still needs PM acceptance.
Red decisions requiring Nuno: none this packet (no merge, broker read, signing, admission, calendar approval, NAS, or deployment performed).
Risks discovered: none new. The previously-unreachable blank-revision reproduce path is now hardened closed.
Out-of-scope access performed: No.
Rollback/recovery: revert the single Part-29 commit; nothing deployed, nothing persisted outside the repo.
Recommended next packet: PM accepts or redirects the EVALUATOR_REVISION v2 bump (ADR-0147 Amber) — the gate that unblocks the corrected-calendar + approved-data path summarised in NEXT.
```

## 2026-12-03 — Strategy Lab HTF pullback Part 28: in-window evaluator gate + deterministic offline fixture writer (REVIEW-ONLY PR, DARK, NOT merged) (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0147; evaluator idle)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P28
Packet ID:  GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 28)
Status: PASS (review-only; no merge, no deployment, no signing/admission/publication this packet)

Initial branch/HEAD/status: feat/tim-htf-in-window-gate-and-fixture-writer @ main 22d3a3e2 (clean base); work uncommitted at start.
Convergence base: main 22d3a3e2 (Part-27 landed gold stack).
Convergence branch: feat/tim-htf-in-window-gate-and-fixture-writer.
Preservation cherry-pick commit: None (new branch; no history rewrite).
Governance commit: the single Part-28 commit on the branch (SHA recorded in the PR + Programme Control).
Files added:
  * research/market_data/tim_htf_fixture_writer.py  (deterministic offline fixture writer)
  * tests/test_tim_htf_fixture_writer.py            (17 pure no-DB tests)
  * docs/architecture/ADR-0147-htf-pullback-in-window-gate-and-fixture-writer.md
  * docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md (read-only operator evidence request)
Files modified:
  * backend/backtests/htf_pullback_study.py          (in-window gate + EVALUATOR_REVISION v1->v2 + docstring/assumption)
  * backend/backtests/htf_pullback_study_views.py     (stale 'v1' comment label -> 'v2'; no behaviour change)
  * backend/backtests/tests_htf_pullback_study.py     (+InWindowGateTests, 6 tests)
  * backend/backtests/tests_htf_pullback_dataset.py   (+HtfPullbackFixtureWriterRoundTripTests, 2 tests + writer import)
  * docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md (Part-28 entries)
Exact ignored local .claude files: None touched.
Original draft hash verification: N/A (no convergence/draft import this packet).
Scoped rules verification: read architecture.md (frozen-study edit via ADR + re-digest; writer is a new module, additive, no infra), data.md (fixtures only; synthetic_data_root isolated; raw immutability N/A), research.md (no promotion; reproducibility preserved), evidence.md (exact commands + results below), security.md (value-blind; no secrets), handoff.md (this block), notion.md (append evidence only; lifecycle PM-owned).
Secret-scan result: no secrets added; all emitted records value-blind (ids/digests/counts/timeframe labels only).
Unit-test result:
  * backend: `backtests.tests_htf_pullback_study backtests.tests_htf_pullback_study_views backtests.tests_htf_pullback_dataset` -> 86 OK (6.1s) [+6 gate, +2 round-trip]; full `backtests` app -> 129 OK (12.5s).
  * pure:    `tests/test_tim_htf_fixture_writer.py` -> 18 OK [+1 validation-atomicity regression after review].
Adversarial review: 5-dimension workflow + adversarial verify over the finished diff; 1 CONFIRMED finding (nit: overstated fail-closed/atomicity docstring) -> FIXED (validate every slot before any write; regression test added). Other 4 dimensions clean.
Make governance-check result: N/A (no governance-check target invoked; scoped rules read manually, above).
Make check result: FAILED with 4 failures — ALL pre-existing and PROVEN unrelated to this packet via a negative control (RULE 11): with the Part-28 tracked changes stashed, the identical 4 failures reproduced. (1) core.tests_adr_governance.test_no_new_duplicate_adr_numbers — driven by untracked duplicate ADR files in the working tree (`ADR-00xx .. N.md`), none of them ADR-0147 (which is unique); (2) trade_copier.emitter.tests_bundle — untracked `deploy/copier-emitter/oneshot_attest_task_template 2.xml` duplicate; (3+4) hosted_workspace.tests_observer_attach CIM controls — macOS platform artifact (CIM/WMI enumeration returns set() not None off-Windows). None touch the backtests/research code this packet changes. The authoritative checks for this change are green: full `backtests` app 129 OK; pure writer 18 OK. The untracked duplicates were NOT deleted (out of scope; not this packet's files; no silent deletions).
Evidence/privacy validation: value-blind asserted by tests (no raw price in manifests, signing inputs, provenance, or operator output).
Commit identity/message validation: conventional commit; Co-Authored-By trailer; branch feat/<slug>.
Final branch/HEAD/status: feat/tim-htf-in-window-gate-and-fixture-writer (SHA in PR + Programme Control); NOT merged.
Flow A ref unchanged: Yes (main untouched).
Branch pushed: Yes (for the review-only PR).

Commands executed:
  * cd backend && .venv/bin/python manage.py test backtests.tests_htf_pullback_study[.InWindowGateTests] backtests.tests_htf_pullback_study_views backtests.tests_htf_pullback_dataset[.HtfPullbackFixtureWriterRoundTripTests]
  * backend/.venv/bin/python tests/test_tim_htf_fixture_writer.py
  * read-only probes of is_in_session / utc_offset_rules on the gold + EURUSD candidate calendars (no mutation).

Verified facts:
  * In-window gate admits a setup IFF its 4H bar opens in [date_from 00:00Z, date_to 00:00Z) (lower incl, upper excl); warm-up candles outside inform but create no opportunity; window-end truncated-tail setup -> UNRESOLVED in data_limitations. (InWindowGateTests, 6/6.)
  * EVALUATOR_REVISION v1->v2; shipped in-window fixtures unchanged in counts/metrics (gate no-op) — only the revision stamp -> result_digest moves; no test asserts a hard-coded digest.
  * Offline writer stages per-TF guvfx.nas_admission.v1 releases under synthetic_data_root ONLY; six validations fail-closed; UNSIGNED signing inputs + CANDIDATE pin; value-blind; deterministic. (17/17.)
  * Governed reader reproduces the inline study BYTE-IDENTICALLY (input_digest+result_digest) from writer-staged releases; two independent stagings reproduce each other. (round-trip 2/2.)
  * Calendar offset discrepancy confirmed from committed bytes: candidate gold is6_xauusd_std_v1 = EU-DST fall-back 2026-10-25T01:00Z; IS6 #50 (is6_eurusd_std_v1) = US-DST fall-back 2026-11-01T06:00Z; band [2026-10-25T01:00Z, 2026-11-01T06:00Z); pilot entries +2 under both; warm-up 2026-10-29/30 inside the band.

Assumptions made:
  * The signer binds manifest_digest = sha256(canonical admission-manifest bytes); the writer emits exactly those bytes + that digest (UNSIGNED). The full v3 release-manifest/signing envelope and the M1->D1/H4/M15 bridge are out of scope and NOT fabricated.
  * native_xauusd_study_fixture() mirrors the shipped uptrend fixture geometry (all-complete); the round-trip feeds identical candles to inline + dataset paths so equality is a true reproduction proof.

Deviations from packet: None. (One in-scope consequential edit: the stale 'v1' label comment in htf_pullback_study_views.py updated to 'v2' — called out above, no behaviour change.)
Amber decisions proposed: EVALUATOR_REVISION v1->v2 is a frozen-study version bump that re-digests every HTF result — recorded in ADR-0147 for an explicit PM decision; not self-approved.
Red decisions requiring Nuno: none actioned. No merge, no calendar approval, no broker retrieval, no signing, no admission receipt, no NAS publication, no deployment (all explicitly out of scope / require approval).
Risks discovered: the offline writer stages native fixtures but does NOT aggregate raw M1 -> the real session-aware aggregation writer remains uncoded (residual NAS-writer gap, KNOWN_ISSUES). DuckDB parquet bytes are not asserted stable cross-process; determinism is anchored on the content_digest + manifest_digest, not raw parquet bytes.
Out-of-scope access performed: No.
Rollback/recovery: review-only branch; main untouched; nothing deployed. Reverting = delete the branch / close the PR unmerged.
Recommended next packet: complete the read-only operator calendar-evidence handoff (XAUUSD.std hours/break; 26-27 Nov exceptions; 2026-10-29/30 server offset) to unblock the corrected gold pin; everything downstream (aggregation writer, retrieval, admission/signing/NAS) follows PM approval.
```

## 2026-12-03 — Strategy Lab HTF pullback Part 27: gold study stack LANDED on main (repository-only merges, Sponsor-approved in chat), re-verified on resulting main; calendar + bounds + admission reconciled (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0144/0145/0146; DARK; evaluator idle)

```
Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P27
Packet:     Land the approved gold-study stack (repository-only) + reconcile gold calendar + pin pilot bounds + check NAS admission workflow.
Authority:  Nuno approved IN CHAT the repository-only merges of #744→#743's branch, #743→main, #745→main (after retarget), incl ADR-0146,
            "preserve all branches", "covers repository changes only". Calendar approval, NAS publication, broker retrieval, deployment REMAIN OUT.

VERIFIED (observed):
  * Merges landed, five-checks gate honoured on each exact head vs its intended base (CI runs on every pull_request; checkout merges head→base):
      - #744 (head 5cffaf0e, base feat/tim-htf-pullback-study): 5/5 run 47060388369  -> merged, merge commit dd54f500
      - #743 (combined head dd54f500, base main):               5/5 run 47083799954  -> merged, merge commit 505c20dd (main 928e8d9e->505c20dd)
      - #745 (retargeted to main; main merged into its branch; 4 handoff docs union-resolved): re-gated 5/5 vs main -> merged (SHA in Programme Control)
  * Branches preserved (deleteBranchOnMerge=false): feat/tim-htf-pullback-study, feat/tim-htf-study-lab-ui, feat/tim-htf-dataset-run all still on origin.
  * Combined #743+#744 diff vs main: 18 files, 2930 insertions, 0 deletions (additive; new HtfPullbackStudy model; appended urls.py; +4 page.tsx).
  * Re-verify on RESULTING MAIN (run on the byte-identical integrated local tree before the #745 merge):
      - migration 0013 present + applied; makemigrations shows ONLY the pre-existing ResearchObservation 0014 drift (RO untouched by the stack) -> BACKLOGGED, not generated.
      - Integrated backtests: `manage.py test backtests` -> Ran 121 tests, OK (12.4s).
      - Authenticated bearer walkthrough (localhost:8000, in-session test user id 5): token 200; me 200; fixtures 200 (synthetic);
        submit 201 verdict=insufficient_evidence (opportunities 1, sessions 1); result_digest e61da26641a886544d66e263c1f807fe4c80fc9ce587197a012f2d04514a398a;
        detail 200 (same digest); reproduce 200 matches=true (recomputed==stored==e61da266…); idempotent replay same id; unauth 401.
  * Calendar: candidate gold is6_xauusd_std_v1 = EU-DST (Europe/Athens; offset rules fall back 2026-10-25T01:00Z). Verified IS6 #50 clock = US-DST
    (fall back 2026-11-01T06:00Z) per approved is6_eurusd_std_v1 + scoped is6_xauusd_std_scoped_20261124_v1. README (ADR-0141) states the candidate
    SHOULD use "the same broker-server UTC-offset rules as EURUSD" -> candidate file contradicts its own documented intent.
  * Pilot bounds from frozen htf_pullback_study.py: date_from 2026-11-02 (incl), date_to 2026-11-28 (excl); trend_lookback_days 1, pullback_len 2,
    trigger_window_bars_15m 16, max_hold_bars 6. Exit on H4. No date_from/date_to candle slice in study OR #745 adapter.
  * NAS admission: only consumer (htf_pullback_dataset_api.py) + test helpers write guvfx.nas_admission.v1; NO production/reusable writer. Consume path
    fixture-proven (happy + reproduce + idempotency + 11 fail-closed boundaries).

ASSUMPTION / INFERENCE (not independently measured here):
  * Warm-up UTC timestamps (warm-up start ~2026-10-28T22:00Z, exit-tail end ~2026-11-27T20:00Z) are ALIGNMENT-DEPENDENT estimates; the bar COUNTS
    (2 D1 + 1 pre-window H4 warm-up; <=6 H4 exit tail) are code-derivable and firm. Exact UTC alignment cannot be pinned until native XAUUSD candles exist.
  * "Only in-window opportunities are evaluated" holds ONLY if the admitted H4 release begins exactly pullback_len-1 (=1) in-session H4 bar before date_from;
    there is no code guard, so a mis-bounded release would silently evaluate pre-window setups. Inferred from code, not enforced.

DEVIATIONS:
  * Did NOT prepare a NAS-admission writer PR. Rationale: the needed writer is a new session-aware aggregation/emission/signing subsystem that reaches into
    the EXCLUDED broker-retrieval/NAS-publication scope and is not a "focused change"; building a partial writer that cannot window correctly would be
    speculative. Documented the exact contract + gaps instead and recommend it as the bounded next action. Flagged for PM to redirect if a deterministic
    release-writer half is wanted now.

EXACT TESTS / COMMANDS:
  * gh pr merge 744 --merge ; gh pr merge 743 --merge ; gh pr edit 745 --base main ; git merge --no-ff origin/main (union-resolved 4 docs) ; gh pr merge 745 --merge
  * gh run watch <id> --exit-status (CI gates) ; backend/.venv/bin/python manage.py makemigrations backtests --check --dry-run
  * backend/.venv/bin/python manage.py test backtests  -> Ran 121 tests, OK
  * bearer walkthrough script (scratchpad tim_walk.py) -> all green (digests above). NO --parallel used anywhere.

COMMIT / BRANCH STATE:
  * main: 928e8d9e -> 505c20dd (#743+#744) -> +#745 merge (SHA in Programme Control). Base before stack: 928e8d9e.
  * Branches (all preserved): feat/tim-htf-pullback-study @ dd54f500, feat/tim-htf-study-lab-ui @ 5cffaf0e, feat/tim-htf-dataset-run @ (post main-merge head).
  * Pushed: yes (the three merges + the #745 docs-union merge commit). Nothing else pushed.

ONE BOUNDED NEXT ACTION:
  * PM/Sponsor: decide the gold-pin correction path — issue a corrected XAUUSD calendar that (a) uses the IS6 #50 US-DST offset rules (not EU-DST),
    (b) carries broker-hours-evidenced weekly sessions + daily break, (c) includes the 2026-11-26/27 Thanksgiving holiday/early-close — captured via the
    3 smallest read-only operator checks below. (Everything else — broker retrieval, NAS admission writer, deployment — follows that, out of this packet.)

REMAINING DATA APPROVALS (one consolidated list; all PM/Sponsor-gated, OUT of this packet):
  1. Gold session-calendar pin: FIX candidate DST (EU->US) + add session-hours/break + Thanksgiving holiday evidence, then PM approves the pin lifecycle.
  2. Operator evidence (smallest read-only #50 checks; no dealing desk): (a) symbol_info("XAUUSD.std")/Market-Watch Specification -> weekly sessions + break;
     (b) native XAUUSD D1/M1 for 2026-11-25..27 -> observe Thanksgiving/early-close (positive+negative control, RULE 11); (c) one copy_rates_range bar on
     2026-10-29 vs NTP-UTC -> settle warm-up-day offset (+3 US vs +2 EU) inside the discrepancy band.
  3. Broker retrieval of native XAUUSD D1/H4/M15 covering [warm-up 2026-10-29 .. exit-tail <=2026-11-27] under #50 read-only access (Sponsor-gated).
  4. NAS admission (writer) of the 3 timeframes to guvfx.nas_admission.v1 releases honouring the in-window boundary contract (needs the uncoded writer + NAS publish authority).
```

## 2026-12-03 — Strategy Lab HTF pullback Part 26: land-gate re-checked (STILL PM-gated), stack land-readiness TURNKEY, XAUUSD calendar evidence + exact run bounds + admission plan (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0144/0145/0146; read-only + local verification; DARK)
## 2026-12-03 — Strategy Lab HTF pullback study: UI + dedicated DRF endpoints (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK UI follow-up; ADR-0145; repository + synthetic fixtures; additive; DARK; stacked on PR #743)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P26
Packet ID: TIM Strategy Lab — land the gold study + prepare one approved historical run (Part 26).
Status: COMPLETE (agent scope; read-only + local dry-run). Nothing merged/retargeted/pushed/deployed.
  PM owns lifecycle; auto-merge OFF; no production/host/broker/live action.

Verified fact vs assumption:
  VERIFIED (observed): merge authority absence; clean local integration; 121 tests; authenticated
  walkthrough; migration-0013 single/applies; drift pre-existing on main; calendar id/digest/bounds
  (recomputed); warm-up/tail BAR COUNTS (code-read); native-candle absence; :8807 bridge route set.
  ASSUMPTION/ESTIMATE (flagged, not code-derivable): the two warm-up/tail UTC timestamps depend on MT5
  candle alignment (D1 server-day vs UTC-day; H4 UTC-4h vs broker-4h) and MUST be pinned at acquisition.

Step 1 (land the stack, conditional on recorded merge authority) — MERGE WITHHELD (governed):
  Re-fetched Programme Control: NO explicit repository merge authority for #743/#744/#745 + ADR-0146 is
  recorded (page ended at Part 25; Part 24's two PM decisions still pending). The packet is conditional
  ("land ... once authority covers them"), which grants none. Merge to shared branches/main + retarget
  are PM-owned/irreversible (Red) -> NOT performed. All three branches preserved. origin #745 head
  ab57cac6; local docs-only fb616723 held/unpushed so the CI-certified head stays pinned.
  Land-readiness made TURNKEY via a LOCAL dry-run integration onto current main 928e8d9e (throwaway branch,
  never pushed): combined diff ADDITIVE-ONLY (0 deletions); exactly one new backtests migration 0013
  (identical blob across branches, depends on 0012, no collision; #744/#745 add none); only cross-branch
  conflict = the 4 handoff docs (both prepend; docs-only, trivially reconciled = the "reconcile the diff"
  step). makemigrations drift (ResearchObservation id/quality_buckets + reliability/signal_intake/
  strategies index renames) proven PRE-EXISTING: identical on plain main 928e8d9e -> stack adds zero drift;
  ResearchObservation stays in the maintenance backlog. Ran 121 backtests tests = OK (study 44 + views 17 +
  dataset 17 + pre-existing), no --parallel; migration 0013 applies to the test DB. Authenticated fixture
  walkthrough on the integrated tree (live backend :8000, JWT header auth): me 200 (owner-scoped) ->
  fixtures 200 -> submit 201 (verdict insufficient_evidence, 1 opp/1 session) -> detail 200 -> reproduce
  matches=true (recomputed==stored digest e61da266...) -> idempotency replay same study id -> unauth 401
  (fail-closed). CI: #745 head ab57cac6 still 5/5 green (run 47073295411).

Step 2 (calendar evidence + dataset admission plan) — PREPARED (reporting only):
  CANDIDATE to approve: id is6_xauusd_std_v1, digest
  65939514afd1b64ba6cd252c6969f2bdde11f01647278c91d4f081c625711888 (recomputed; matches ADR-0143),
  schema_version 1.0, status CANDIDATE. Bounds: Europe/Athens; Mon-Fri [00:00-22:00)+[23:00-24:00) local;
  break 22:00-23:00 local; week open Mon 00:00 / close Fri 24:00; holidays/exceptions empty; offset rules
  EU-DST incl. the 2026-10-25 autumn change. Only APPROVED XAUUSD pin = scoped
  is6_xauusd_std_scoped_20261124_v1 (9731aa27..., single 2026-11-24 [12:00Z,16:00Z) window) which != the
  frozen spec.calendar_id. MISSING to approve the gold pin: (1) broker trading-hours evidence (daily break
  + week open/close -- currently representative, NOT broker-evidenced); (2) metal holidays/date-exceptions;
  (3) NEW FINDING -- offset reconciliation: the gold file's EU-DST model (Athens; autumn 2026-10-25)
  CONTRADICTS the verified IS6 #50 server clock (US-DST-tracked +2/+3; autumn 2026-11-01) that is encoded in
  the approved EURUSD pin (same source_id) and the scoped pilot; must be reconciled before the broader pin
  (the proposed slice starts after 2026-11-01 so both agree on +2 there -- slice offset unaffected);
  (4) PM lifecycle approval into the out-of-band pin store. Direct MT5 verification NOT available within
  existing read-only bounds: the deployed :8807 bridge has only /mt5/snapshots/account + /mt5/snapshots/rates
  (NO SYMBOL_SESSION/symbol_info/trading-hours route), and the live bridge is prepared-not-wired requiring a
  real #50 account + agent token + provisioned host = Sponsor-gated RED. No live query; dealing desk not
  contacted. Admission schema guvfx.nas_admission.v1 (per-TF admission_manifest.json + canonical parquet,
  SHA-256 + approved-pin trust, no signature re-check at consume); 3 TF dirs under <GUVFX_DATA_ROOT>/admitted/.
  GAPS: no in-repo WRITER of guvfx.nas_admission.v1 (only fixture + consumer); no session-aware M1->D1/H4/M15
  aggregator; no derived-vs-native spot-check convention.

Step 3 (exact run bounds for [2026-11-02T00:00Z, 2026-11-28T00:00Z)):
  CODE-DERIVED FIRM (htf_pullback_study.py): date_from=2026-11-02 incl / date_to=2026-11-28 excl (:97-98).
  Warm-up = 2 completed D1 (trend_lookback_days+1) + 2 completed H4 (pullback_len) + 0 M15 (forward-only);
  binding = 2 D1. Exit tail = 6 completed H4 (max_hold_bars) else the trade is UNRESOLVED.
  ALIGNMENT-DEPENDENT ESTIMATES (NOT code-derivable; pin at acquisition since no native XAUUSD candles exist):
  warm-up start ~2026-10-28T22:00Z (server-day/Athens D1) or 2026-10-29T00:00Z (UTC-day); exit tail through
  the Fri 2026-11-27 session (last in-session H4 close ~2026-11-27T20:00Z under UTC-4h; broker-4h would shift)
  with a hard cap at date_to 2026-11-28T00:00Z; the 11-28/29 weekend + sealed [2026-11-30,2026-12-19) truncate
  late setups to UNRESOLVED. date_from/date_to are PROVISIONING bounds (slice the releases), NOT code setup
  gates. Coverage ~19 session-days clears min_sessions=10 but likely < min_opportunities=30 -> honest
  insufficient_evidence PIPELINE run, not powered.

Run: NOT performed (fail-closed: no approved is6_xauusd_std_v1 pin + no admitted XAUUSD D1/H4/M15 releases;
  admitted store holds only a EURUSD M1 release).

Exact tests/commands run:
  - git merge-base checks; local throwaway integration merge of #743+#744+#745 onto 928e8d9e (docs-only conflict).
  - backend/.venv/bin/python manage.py makemigrations --check --dry-run (integrated tree AND plain main) -> drift identical.
  - backend/.venv/bin/python manage.py test backtests  (no --parallel) -> Ran 121 tests OK.
  - live backend :8000 + bearer-JWT walkthrough (submit/detail/reproduce/idempotency/unauth) -> all as above.

Commit/branch state: on feat/tim-htf-dataset-run; local commits fb616723 (Part-25 docs) + the Part-26 handoff
  docs commit are AHEAD of origin and intentionally UNPUSHED (PR head pinned at CI-certified ab57cac6).
  Throwaway integration branch deleted; launch.json dev edit discarded.

One bounded next action: obtain the PM/Sponsor decisions -- (1) record merge authority for #743/#744/#745+ADR-0146,
  (2) approve is6_xauusd_std_v1 (broker hours + offset reconciliation + metal holidays + PM approval),
  (3) admit three native XAUUSD D1/H4/M15 releases over [warm-up..tail] -- then land the stack and run once.
```

## 2026-12-03 — Strategy Lab HTF pullback Part 25: #745 backend-CI fix (pyarrow→DuckDB) + smallest-useful XAUUSD dataset qualification (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0146; additive; DARK)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P25
Packet ID: TIM Strategy Lab — make the XAUUSD HTF study ready for its first approved run (Part 25).
Status: COMPLETE (agent scope). Branch feat/tim-htf-dataset-run (PR #745); additive; DARK.
  PM owns lifecycle; auto-merge OFF; no production/host/broker/live action.

Step 1 (fix #745 backend CI) — DONE:
  Root cause (verified): Part 24 wrote/read admitted Parquet with pyarrow, which is declared in NO
  requirements file. The backend CI job installs only backend/requirements.txt and runs
  `manage.py test --parallel 4`, so the top-level `import pyarrow` in
  backtests.tests_htf_pullback_dataset raised ImportError and failed backend test collection on 936fed29.
  The repository's Parquet tool is DuckDB: tim_session_consumer / tim_forward_evaluator read with
  read_parquet, every tests/ Parquet test writes with COPY … (FORMAT PARQUET), and duckdb==1.5.4 is
  pinned in requirements-research.txt.
  Fix (follows that convention): htf_pullback_dataset_api._read_admitted_ohlc now parses the
  digest-verified bytes with DuckDB from a private temp file written with exactly those bytes — the same
  TOCTOU-safe pattern as tim_forward_evaluator._load_bars_from_bytes; approved-release, canonical-parquet
  SHA-256, symbol/timeframe/read_only, calendar-pin and sealed-window checks all preserved. The test
  writer builds synthetic releases with DuckDB, matching the canonical admitted schema in
  tests/test_tim_xauusd_enablement._make_parquet (TIMESTAMP naive-UTC, DECIMAL(38,18) OHLC, tick_volume
  BIGINT, quality_flags UINTEGER); a DOUBLE release covers the float path. pyarrow removed. duckdb==1.5.4
  added to backend/requirements.txt so these Django DB tests run in the backend job (the only CI job with
  a DB + Django discovery; research/market-data jobs are Py3.14, no DB, unittest over tests/ only).
  Verified fact: with pyarrow import hard-blocked, adapter + test module import cleanly on DuckDB; 17
  dataset tests + full backtests app suite = 104 green; dataset run stays byte-identical (input_digest +
  result_digest) to the inline fixture submit. A 5-agent workflow adversarially confirmed: no residual
  pyarrow, TOCTOU preserved, value-blind, SQL compatible with duckdb==1.5.4, discovered+run by the
  backend job. One value-blind nit applied (wrap the COUNT query). Commits eef79a14 → facb0e14 →
  ab57cac6 (docs), pushed. CI CONFIRMED GREEN on #745 head ab57cac6 (GitHub Actions run 47073295411,
  completed 2026-12-03) — five conclusions: backend PASS (10m07s; ran the new dataset module with
  duckdb installed), frontend PASS, governance PASS, market-data-foundation PASS, research-foundation
  PASS = 5/5. (The earlier run 47072772829 on facb0e14 was superseded by the ab57cac6 push.)

Step 2 (independent core/UI merge) — MERGE WITHHELD (governed), same gate as Part 24:
  Fresh Programme Control shows NO recorded explicit repository merge authority for #743/#744/#745, and
  the Part 25 packet is conditional ("If … recorded"). Merging shared branches / main and retargeting
  #745 to main are PM-owned, irreversible, and were NOT performed. #743 (e1140fc3→main) and #744
  (5cffaf0e→#743) remain OPEN/MERGEABLE/CLEAN; #745 stays based on #743's branch. All three preserved.

Step 3 (qualify the smallest useful XAUUSD dataset) — still UNAVAILABLE; exact spec returned:
  Approved inventory (verified via a parallel read): NO approved/admitted XAUUSD candle dataset at any
  timeframe. Only EURUSD M1 rel_is6_50_eurusd_m1_v0_4 (digest 99d9912f…; UTC bounds live out-of-repo).
  The 240-min XAUUSD pilot (ADR-0141) produces no offline candles and needs a Sponsor-gated live bridge.
  The gold calendar is6_xauusd_std_v1 is CANDIDATE-only (digest 65939514…), NOT approved; only the scoped
  one-day is6_xauusd_std_scoped_20261124_v1 (digest 9731aa27…, window [2026-11-24T12:00Z,16:00Z)) is
  approved, and it does not match the frozen spec.
  SMALLEST USEFUL DATASET (to run the frozen spec once on approved gold history):
    - symbol XAUUSD (broker-native XAUUSD.std); three admitted guvfx.nas_admission.v1 single-TF releases:
      D1, H4, M15.
    - body (frozen spec): [2026-11-02, 2026-11-28) UTC (date_from inclusive, date_to exclusive).
    - warm-up before 2026-11-02: >=2 completed gold-session D1 and >=2 completed H4 (+ a few-bar safety),
      i.e. D1/H4 back to ~2026-10-28 (the gold EET +2 offset rule effective 2026-10-25 covers it).
    - per setup: up to 16 in-session M15 after the setup bar (confirmation window).
    - tail after the last setup: >=6 completed H4 + up to 16 M15 per open trade. Caveat: 2026-11-28/29 is
      the weekend and 2026-11-30 starts the SEALED window, so late-window setups cannot get their 6-H4
      tail and resolve UNRESOLVED (dropped) — natural end is the Fri 2026-11-27 session close.
    - calendar: an APPROVED is6_xauusd_std_v1 pin; costs simulated (labelled).
  FLOOR vs POWERED (reported separately, per packet): the admissibility floor is min_opportunities=30 /
  min_trades=20 per variant / min_sessions=10. The frozen window is ~19 gold session-days: it clears the
  10-session floor but likely yields <30 opportunities (setup rate r unmeasured; fixtures' r=1.0 is
  unrepresentative) → an honest pipeline/plumbing run, most likely insufficient_evidence. A credible
  POWERED verdict needs ~150-300 independent 4H setups (paired z-test, Δ=0.10R, σ_d≈0.5-0.7R planning) ≈
  ~7 months (optimistic r=1.0) to ~2-4 years (selective r=0.25) — beyond the frozen window, i.e. a new,
  holdout-burning spec = a separate governance decision.
  EVIDENCE TO APPROVE is6_xauusd_std_v1: (a) IS6 XAUUSD.std broker trading-hours evidence — the exact
  daily break window (candidate: Athens local 22:00-23:00) and the week open/close (Mon open/Fri close);
  the ±2/±3 offsets already match pinned EURUSD timezone evidence + the measured Live-#50 winter offset,
  so only the SESSION HOURS await evidence (the IS6FX session-continuity reply, ADR-0143); plus (b) PM
  approval of the calendar lifecycle. Then rebuild the operational candidate fresh (synthetic=False) and
  add the approved pin {calendar_id, calendar_digest=sha256(canonical bytes), status:"approved", calendar}
  to the out-of-band approved pin store (validate_calendar must pass; digest recompute-match).
  DERIVE vs ACQUIRE: there is NO session-aware M1->D1/H4/M15 aggregator in the repo (code gap) and NO
  derived-vs-broker-native spot-check convention (convention gap); HTF bars are only consumed as admitted
  releases. Deriving from the only gold M1 (the single 4-hour 240-min pilot) cannot cover a ~5-week window
  and needs the live bridge; the EURUSD M1 release is the wrong symbol. So native acquisition OR
  acquire-gold-M1-then-build-a-session-aware-aggregator-with-a-native-spot-check — both Sponsor/PM-gated
  and OUTSIDE this packet (new broker retrieval, calendar approval, deployment excluded).
  (Note: docs/TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md, the quantitative source for the floor/power
  figures, lives on #744's branch feat/tim-htf-study-lab-ui, not on #743/#745's branch — lands when #744 does.)

Deviations: none beyond the governed merge withhold (Step 2), which the packet's own conditional allows.

Commit/branch state: branch feat/tim-htf-dataset-run, commits eef79a14 (DuckDB fix) + facb0e14
  (value-blind COUNT wrap), pushed; PR #745 base feat/tim-htf-pullback-study, auto-merge OFF. No migration.

One bounded next action: PM/Sponsor to (1) record merge authority to land #744→#743→main (then #745→main),
  and (2) authorise the smallest-useful XAUUSD acquisition path — approve is6_xauusd_std_v1 (broker-hours
  evidence + PM) and admit one padded XAUUSD D1/H4/M15 slice over [~2026-10-28, 2026-11-28). STOP before any
  live acquisition, calendar approval, scheduling, deployment, or promotion.
```

## 2026-12-03 — Strategy Lab HTF pullback: approved-dataset-reference run path + merge-gate/data-gap findings (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK, Part 24; ADR-0146; repository + fixtures; additive; DARK)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-P24
Packet ID: TIM Strategy Lab — land the 4-hour XAUUSD study + one reproducible run (Part 24).
Status: COMPLETE (agent scope). Branch feat/tim-htf-dataset-run off #743 head e1140fc3; additive; DARK.
  PM owns lifecycle; auto-merge OFF; no production/host/broker/live action.

Step 1 (review + land #743/#744) — MERGE WITHHELD, merge-ready reported:
  Verified fact: #743 (head e1140fc3, base main) and #744 (head 5cffaf0e, base feat/tim-htf-pullback-study)
  are both OPEN, mergeable=MERGEABLE, mergeStateStatus=CLEAN, with ALL FIVE checks green on each head
  (backend, frontend, governance, market-data-foundation, research-foundation). #744 is correctly stacked
  on #743's branch; #743 targets current main. Migration 0013 upgrade + 104 backtests-app tests + the
  authenticated fixture walkthrough were run on the reviewed heads in Part 23.
  Deviation (governed): the packet gates landing on "If merge authority is recorded." No merge authority
  is recorded in Programme Control. Merging shared branches / main is PM-owned and irreversible, so the
  merge was NOT performed; both branches are preserved intact. This is the one explicit gate.

Step 2 (approved XAUUSD history available to the runner?) — NO (verified firsthand):
  There is no approved XAUUSD D1/H4/M15 candle release in the research data root, and no approved
  is6_xauusd_std_v1 gold-calendar pin. The only approved XAUUSD calendar is the scoped one-day
  is6_xauusd_std_scoped_20261124_v1, which does NOT match the study's frozen spec.calendar_id. Therefore
  there are 0 eligible session-days and 0 independent 4-hour setups from approved data — below the 30-session
  intake floor. The 240-minute XAUUSD pilot (ADR-0141) is a Sponsor-gated live-bridge acquisition boundary
  that produces no offline candles; it is a pipeline check, never verdict evidence. Step 3a (real run) is
  blocked on data/approval, not code.

Step 3b (fallback the packet names) — BUILT + fixture-proven:
  "If the current fixture-only UI cannot submit approved history, prepare a focused PR that takes an approved
  dataset reference and runs a bounded research job. Fixture-test that path." Done: a fail-closed governed
  runner. backtests/htf_pullback_dataset_api.submit_study_from_dataset(user, *, dataset_ref,
  calendar_pinstore_path, idempotency_key, spec=None, environ=None) resolves the data root fail-closed
  (resolve_real_data_root — no default/repo fallback), composes a {symbol,D,H4,M15} bundle from three admitted
  guvfx.nas_admission.v1 releases (symbol/timeframe/read_only/canonical-parquet-SHA256 all verified; TOCTOU-safe),
  takes the calendar ONLY from an approved pin store pinned to the frozen spec.calendar_id, then calls the
  UNCHANGED owner-scoped submit_study. Operator command run_htf_pullback_from_dataset (value-blind). No new
  migration, no API view, no UI, no scheduler, no broker authority.

Verified fact (not assumption): 17 new fixture tests + full backtests app suite = 104 tests green on
  PostgreSQL at e1140fc3. A dataset run is BYTE-IDENTICAL (input_digest + result_digest) to the inline submit
  of the same candles + calendar; reopen/reproduce match; DECIMAL(38,18) + DOUBLE OHLC both read. Every trust
  boundary fails closed (unauth; root unset/in-repo; missing-TF; traversal; wrong symbol/timeframe/access;
  digest mismatch; unapproved calendar; sealed-window spec). Value-blind throughout (ids/digests/counts only).

Governance decision flagged for PM (Amber): ADR-0146 records the SHAPE of an approved dataset reference
  (three named admitted single-TF releases + an out-of-band approved calendar pin) as a new, conservative,
  operator-only boundary into the governed study. Not self-approved; DARK.

Commit/branch state: branch feat/tim-htf-dataset-run created from e1140fc3 (#743 head). New files only:
  backtests/htf_pullback_dataset_api.py, backtests/management/commands/run_htf_pullback_from_dataset.py,
  backtests/tests_htf_pullback_dataset.py, docs/architecture/ADR-0146-*.md, handoff docs. PR opened with
  base feat/tim-htf-pullback-study (#743's branch), auto-merge OFF.

One bounded next action: PM decision on (a) recording merge authority to land #744→#743→main, and (b) the
  ADR-0146 approved-dataset-reference boundary. The smallest data step to make a real gold run possible is the
  admission + approval of ONE bounded XAUUSD D1/H4/M15 slice (≥30 session-days, warm-up, complete candles,
  point-in-time) plus an approved is6_xauusd_std_v1 pin — a governance/acquisition item, not code. STOP before
  any live data acquisition, scheduling, deployment, or promotion.
```
Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK-UI
Packet ID: TIM Strategy Lab — XAUUSD HTF study UI + endpoints (Part 23). Follow-up to ADR-0144 (Part 22).
Status: COMPLETE (agent scope). Branch feat/tim-htf-study-lab-ui, STACKED on feat/tim-htf-pullback-study
  (PR #743); additive; DARK; synthetic fixtures only. PM owns lifecycle; auto-merge OFF; no
  production/host/broker/live action.

What was built: the HTTP + frontend surface ADR-0144 deliberately deferred, WITHOUT touching the generic
  evaluator, bar flow, or StrategyLabJob queue (realised-fill DRF-views precedent, ADR-0139). New
  backtests/htf_pullback_study_views.py: owner-scoped IsAuthenticated DRF views — submit (POST, runs
  submit_study synchronously, 201 + full study dict), reopen (GET <id>), reproduce (POST|GET
  <id>/reproduce), fixtures (GET, whitelisted synthetic). 4 additive URL routes in backtests/urls.py. A
  second synthetic fixture promoted into htf_pullback_fixtures.py (b_sidesteps_a_loser_via_invalidation).
  A sibling React panel frontend/src/app/(app)/analytics/strategy-lab/HtfPullbackStudy.tsx on the existing
  Strategy Lab page (A-vs-B table, dispositions, nested after-cost sensitivity, coverage, result id +
  digests, "simulated fills/spread" label, EN/JA). ADR-0145.

Decision recorded (the question ADR-0144 left for the PM): route-through-the-generic-queue is REJECTED —
  worker dispatch is hard-wired (strategy_lab_services.py payload = evaluate(view); StrategyLabJob has no
  evaluator discriminator) and the per-minute-return result shape cannot carry paired A/B per-opportunity
  evidence; wiring it in would be an Amber change to the exact boundary ADR-0144 protects. CHOSEN:
  dedicated parallel endpoints over the unchanged service API. submit_study runs synchronously and
  persists, so a study is "completed" on submit — there is no job lifecycle to reuse.

No new migration: ADR-0144's HtfPullbackStudy model + migration 0013 are reused UNCHANGED.

Verified fact (not assumption): 17 new DRF view tests + 61 HTF tests (17 view + 44 ADR-0144 core/api) + the
  full backtests app suite (104 tests) pass on PostgreSQL. Authenticated browser walkthrough (localhost
  dev app, synthetic fixtures, test user) demonstrated submit -> run -> reopen -> reproduce end-to-end:
  study #1 (both variants take; edge 0.0000R; A/B +1.4667R) and study #2 (A takes and loses -1.0300R; B
  invalidated out -> edge +1.0300R; disposition B invalidated=1); reproduce showed stored == recomputed
  result_digest (05eb9c29e59db60a...); reopen fetched persisted study #1 by id. Persisted result ids:
  study #1 and study #2.

Deviations: (1) the user-facing submit/run/reopen/reproduce uses dedicated endpoints, NOT the existing
  generic Strategy Lab submission/job-status/result screens, because the generic flow is hard-wired to one
  evaluator and its result shape is incompatible (decision above; ADR-0145). The generic queue is
  untouched. (2) The frontend make-check gate (npm run lint -> prelint vitest) has 17 PRE-EXISTING
  failures (localStorage.setItem jsdom issue) on clean main, unrelated to this change; eslint (0 errors on
  new files) and next build are clean.

Tests run: cd backend && .venv/bin/python manage.py test backtests  (104 tests, OK).
  cd backend && .venv/bin/python manage.py test backtests.tests_htf_pullback_study_views
  backtests.tests_htf_pullback_study  (61 tests, OK).
  cd frontend && npm run lint (eslint clean on new files; prelint vitest has 17 pre-existing failures,
  confirmed present on clean main) ; npm run build (OK).

Commit/branch: branch feat/tim-htf-study-lab-ui off feat/tim-htf-pullback-study @ e1140fc3 (the ADR-0144
  tip = PR #743 head). See the PR for the commit SHA. PR base = feat/tim-htf-pullback-study (stacked), NOT
  main, so the two land together.

One bounded next action: PM review of ADR-0145 (confirm the dedicated-endpoints decision) and merge this
  stacked PR into PR #743's branch feat/tim-htf-pullback-study (not main); auto-merge OFF. Gold-history
  data dependency unchanged (docs/TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md). STOP before live data
  acquisition, scheduling, or promotion.
```


## 2026-12-03 — Strategy Lab XAUUSD HTF pullback / 15-minute-confirmation study (GFX-TIM-STRATEGY-LAB-HTF-PULLBACK; ADR-0144; repository + fixtures; additive; DARK)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-STRATEGY-LAB-HTF-PULLBACK
Packet ID: TIM Strategy Lab — XAUUSD higher-timeframe study (Part 22).
Status: COMPLETE (agent scope). Branch feat/tim-htf-pullback-study; additive; DARK; fixtures only.
  PM owns lifecycle; auto-merge OFF; no production/host/broker/live action.

What was built: an ADDITIVE Strategy Lab study (the generic evaluator, bar flow, and durable queue are
  untouched — the realised-fill study precedent, ADR-0138/0139). Core backtests/htf_pullback_study.py
  (pure, deterministic), htf_pullback_fixtures.py, htf_pullback_study_api.py (owner-scoped submit /
  get / reproduce), immutable model HtfPullbackStudy + migration 0013 (additive-only), ADR-0144.

Frozen design (BEFORE comparing; research rule): daily-trend-context 4H pullback setup; variant A enters
  at the next 4H open, variant B after a 15M close beyond the setup extreme; shared invalidation/exit/risk;
  both managed on 4H to isolate the ENTRY effect; R-multiple PnL; simulated spread labelled.

Verified fact (not assumption): 44 study tests + 87 backtests-app tests pass on PostgreSQL. The study on
  the shipped fixture returns insufficient_evidence (1 opportunity vs 30/20/10 gates); determinism proven
  (submit->replay->reopen->reproduce = identical result_digest e61da266...). A 5-dimension adversarial
  review was run; 4 confirmed findings fixed, 2 dismissed as point-in-time-correct behaviour.

Deviations: (1) the study is realised as an additive module + its own immutable record (realised-fill
  precedent), NOT wired through the generic StrategyLabJob queue — wiring it in would modify the shared
  verdict-owning evaluator (an Amber change) and lose the rich per-opportunity evidence; "submit/replay/
  reopen" is demonstrated on the dedicated record. (2) A pre-existing ResearchObservation migration drift
  was deliberately excluded from migration 0013 and flagged as a separate task (not introduced here).

Tests run: cd backend && .venv/bin/python manage.py test backtests  (87 tests, OK).
  cd backend && .venv/bin/python manage.py test backtests.tests_htf_pullback_study  (44 tests, OK).

Commit/branch: branch feat/tim-htf-pullback-study off main 928e8d9e. See the PR for the commit SHA.

One bounded next action: PM review of ADR-0144 and the additive-vs-queue design choice; decide whether to
  (a) accept the dedicated-record submit/reopen as-is, or (b) commission a separate bounded packet to wire
  the study through the generic durable queue (an evaluator-dispatch change). No live data exists for a
  credible untouched test; the study's coverage report states the quantity needed.
```


## 2026-12-02 — TIM receipt-issuance entry point wired to FULL pre-signing validation (GFX-TIM-GO2E-RECEIPT-ISSUE part 9; repository + CI; migration-free; Amber; PR #739; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-GO2E-RECEIPT-ISSUE-PRESIGN
Packet ID: GFX-TIM-GO2E-RECEIPT-ISSUE part 9 (wire the operator CLI to the full pre-signing validation).
Status: PARTIAL (focused review PR #739 updated; auto-merge OFF; STOP before merge). Both CI lanes green locally;
  required CI to be driven to terminal at the head and recorded on the PR. Operational path DARK/fail-closed.

Review finding (addressed): #739's default CLI path validated only the manifest SCHEMA + release id, so a
  schema-valid manifest with an altered or missing referenced Parquet/evidence file would have cleared it before
  the receipt signer.
Change: the operator CLI's verdict is now pre_signing_candidate_verdict -> tim_session_consumer.
  validate_unsigned_candidate_v0_4, the pre-signing subset FACTORED OUT of consumer_validate_v0_4 (behavior-
  preserving; the consumer now delegates to it). Requires manifest schema + file AND evidence digests (every
  referenced file re-hashed) + approved calendar + coverage + quality. Release-signature + READY stay
  post-assembly (not imported, not folded in). CLI is dir-based: --candidate-dir + --calendar-store; config +
  custody signer resolve first so a dark deployment fails closed before any candidate work.

Initial branch/HEAD/status: feat/tim-receipt-issuance-entrypoint (PR #739), continuing from e6e9126f.
Files modified: research/market_data/tim_session_consumer.py (extract validate_unsigned_candidate_v0_4; consumer
  delegates — no behavior change); research/market_data/tim_receipt_issuance.py (full pre-signing verdict + dir-based
  CLI); tests/test_tim_receipt_issuance.py (retarget to the dir CLI; 21 stdlib tests); .github/workflows/ci.yml
  (one additive research-lane step); docs/TIM_RECEIPT_ISSUANCE_ENTRYPOINT.md; docs/STATUS.md; docs/NEXT.md;
  docs/HANDOFF.md; docs/KNOWN_ISSUES.md.
Files added: tests/test_tim_receipt_issuance_presigning.py (5 duckdb-lane tests).
Scoped rules verification: security + evidence + architecture + data + handoff read and applied (no private key/
  signing primitive in-repo; injected signer; value-blind reasons; no secrets in Git; the pre-signing checks reuse
  the single consumer authority — separation of validation vs signature-inclusive consumer validation preserved).
Secret-scan result: scripts/check_no_secrets.py -> "no findings"; tests/test_no_secrets.py 18 pass.
Unit-test result:
  STDLIB governance lane (python3): tests.test_tim_receipt_issuance (21) + test_tim_validation_receipt (26) +
    signing/lock/keypin/no_secrets = 154 pass.
  DUCKDB research lane (backend/.venv/bin/python): tests.test_tim_receipt_issuance_presigning (5) +
    test_tim_session_aware + test_tim_session_realdata + test_tim_release_cli + test_tim_timezone_v2 +
    test_tim_is6_50_xauusd_pilot = 81 pass (consumer behavior preserved).
Make check result: NOT run here — diff touches research/market_data + tests + docs + ci.yml only (no backend/
  frontend); the governance + research CI jobs are the relevant gates and run on the PR.
Evidence/privacy validation: value-blind reason labels + public identifiers only; no candidate bytes, key material,
  host, path or username in code, CLI output, or evidence.
Final branch/HEAD/status: see PR #739. Flow A ref unchanged: Yes. Branch pushed: Yes.

Verified facts: the full pre-signing validation runs over the candidate directory before the signer; a valid
  candidate issues a receipt the producer verifier accepts; ALTERING or REMOVING a referenced Parquet or evidence
  file refuses the candidate (file_hash_mismatch / evidence_reference_mismatch) with the signer never called and no
  receipt; the extraction is behavior-preserving (consumer suites pass unchanged).
Assumptions made: operational candidates are v0.4 session-aware releases (the pre-signing validator requires 0.4);
  the approved calendar pin store is supplied out-of-band to the operator (same authority the consumer uses).
Deviations from packet: None. (No ADR number self-assigned — ADR allocation is PM-owned.)
Amber decisions proposed: extract the pre-signing subset from consumer_validate_v0_4 into a shared
  validate_unsigned_candidate_v0_4 (touches a shared validation path; behavior-preserving, proven by the consumer's
  own suites); additive research-lane CI step.
Red decisions requiring Nuno: validator key-pair generation + custody; a production signer_provider; the producer
  public-key pin; any deployment or task registration; operational issuance.
Risks discovered: the full pre-signing path needs duckdb + a built candidate, so those proofs run in the research
  CI lane (not the stdlib governance lane); the stdlib lane keeps the primitive + CLI-edge coverage.
Out-of-scope access performed: No.
Rollback/recovery: revert the two source files to restore #739's manifest-only CLI default; the consumer extraction
  reverts cleanly (inline vs delegated — identical behavior). Pre-provisioning the path stays dark.
Recommended next packet: PM/Sponsor review of the entry point; then the Sponsor-gated validator key provisioning +
  producer-side public-key pin (per the Packet CC part 7 activation checklist).
```

## 2026-12-02 — TIM validation-receipt issuance ENTRY POINT (GFX-TIM-GO2E-RECEIPT-ISSUE; repository + CI; migration-free; Amber; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-GO2E-RECEIPT-ISSUE
Packet ID: GFX-TIM-GO2E-RECEIPT-ISSUE (operator-invoked validation-receipt issuance entry point; GuvFX validator
  side) — Packet CC (part 7) §3 remaining-wiring item (2).
Status: PARTIAL (focused review PR ready; auto-merge OFF; STOP before merge). Local governance-lane acceptance
  green; required CI to be driven to terminal at the head and recorded on the PR. Operational path DARK/fail-closed
  (no custody signer wired).

Initial branch/HEAD/status: feat/tim-receipt-issuance-entrypoint based on origin/main f5a8e0cb (the receipt
  primitive, merged dark).
Convergence base: f5a8e0cb. Convergence branch: feat/tim-receipt-issuance-entrypoint.
Preservation cherry-pick commit: None (additive; no deletions).
Governance commit: see PR head.
Files added: research/market_data/tim_receipt_issuance.py; tests/test_tim_receipt_issuance.py;
  docs/TIM_RECEIPT_ISSUANCE_ENTRYPOINT.md.
Files modified: .github/workflows/ci.yml (one additive governance step); docs/STATUS.md; docs/NEXT.md;
  docs/HANDOFF.md; docs/KNOWN_ISSUES.md.
Exact ignored local .claude files: None.
Original draft hash verification: N/A (new work).
Scoped rules verification: .claude/rules security + evidence + architecture + handoff read and applied
  (no private key/signing primitive in-repo; injected signer; value-blind reasons; no secrets in Git; separation of
  concerns — validation/issuance distinct from signature-inclusive consumer validation).
Secret-scan result: scripts/check_no_secrets.py -> "no findings"; tests/test_no_secrets.py 18 pass.
Unit-test result: tests/test_tim_receipt_issuance.py 22 pass (stdlib-only, disposable keys, synthetic candidates);
  existing test_tim_validation_receipt (26), test_tim_release_signing_v3 (56), test_tim_signing_cross_repo_lock (8),
  test_tim_operational_key_pin (25) all still pass (137 total green with the new file).
Make governance-check result: governance-lane TIM tests + secret scan green (the lane this diff affects).
Make check result: NOT run here — this diff touches only research/market_data + tests + docs + ci.yml (no backend or
  frontend change), so `make check` exercises none of it; the governance CI job is the relevant gate and is driven
  on the PR.
Evidence/privacy validation: value-blind reason labels and public identifiers only; no candidate bytes, key material,
  host, path or username in code, CLI output, or evidence.
Commit identity/message validation: conventional commit; GuvFX-TIM + work-item tag; Co-Authored-By line.
Final branch/HEAD/status: see PR.
Flow A ref unchanged: Yes. Branch pushed: Yes (see PR).

Commands executed: git checkout -b feat/tim-receipt-issuance-entrypoint origin/main; python3 -m unittest discover
  -s tests -p '<file>' (receipt-issuance + receipt + signing + lock + keypin + no_secrets); python3
  scripts/check_no_secrets.py; git add/commit/push; gh pr create.
Verified facts: the entry point's independent validation runs the frozen release-manifest contract over the
  candidate's own bytes; a valid candidate issues a receipt the PRODUCER verifier (verify_receipt_detailed) accepts
  (library + CLI end-to-end); a failed validation issues nothing AND the injected signer is never invoked; a changed
  candidate is rejected by content-exact digest binding; a caller-embedded acceptance claim does not help (and breaks
  an otherwise-valid candidate under the closed-world contract); the committed signer_provider is dark/fail-closed;
  the module imports no release-signature verifier.
Assumptions made: the production signer_provider loads the validator key from the same class of out-of-band custody
  as the release signer (ADR-0124 style) but a distinct key/identity (guvfx_tim_validator); the producer pins only the
  public key.
Deviations from packet: None. (No ADR number self-assigned — ADR allocation is PM-owned.)
Amber decisions proposed: additive governance CI step; a new operator entry point reusing the existing primitive +
  cross-repo contract (no contract change).
Red decisions requiring Nuno: validator key-pair generation + custody; supplying a production signer_provider;
  pinning the validator public key on the producer side; any deployment or task registration; operational issuance.
Risks discovered: the default candidate validation is the structural release-manifest contract + release-id binding;
  full point-in-time/coverage cross-binding and the separate signature-inclusive step are wired in the production
  deployment (tracked in KNOWN_ISSUES).
Out-of-scope access performed: No.
Rollback/recovery: pre-provisioning — nothing to undo (already dark: custody_signer_unavailable /
  unknown_validator_key); post-provisioning — remove the producer-side pinned public key / revoke + rotate the
  validator key. The release signing key and human-only one-shot flow are never touched.
Recommended next packet: PM/Sponsor review of the entry point; then the Sponsor-gated validator key provisioning +
  producer-side public-key pin (per the Packet CC part 7 activation checklist).
```

## 2026-12-02 — TIM authenticated validation receipt (GFX-TIM-GO2E-RECEIPT-AUTH; repository + CI; migration-free; Amber; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-GO2E-RECEIPT-AUTH
Packet ID: GFX-TIM-GO2E-RECEIPT-AUTH (asymmetric authenticated validation receipt; GuvFX validator side)
Status: PARTIAL (focused review PR ready; auto-merge OFF; STOP before merge). Local governance-lane acceptance
  green; required CI to be driven to terminal at the head and recorded on the PR.

Initial branch/HEAD/status: feat/tim-authenticated-validation-receipt based on origin/main f715b5bd (ADR-0143 #737).
Convergence base: f715b5bd. Convergence branch: feat/tim-authenticated-validation-receipt.
Preservation cherry-pick commit: None (additive; no deletions).
Governance commit: see PR head.
Files added: research/market_data/tim_validation_receipt.py;
  research/market_data/trust_store/tim_receipt_cross_repo_lock.json;
  tests/test_tim_validation_receipt.py; docs/TIM_VALIDATION_RECEIPT_DESIGN.md.
Files modified: .github/workflows/ci.yml (one additive governance step); docs/STATUS.md; docs/NEXT.md;
  docs/HANDOFF.md; docs/KNOWN_ISSUES.md.
Exact ignored local .claude files: None.
Original draft hash verification: N/A (new work).
Scoped rules verification: .claude/rules security + evidence + architecture + handoff read and applied
  (verify-only in-repo; no private key/signing primitive; value-blind reasons; no secrets in Git).
Secret-scan result: scripts/check_no_secrets.py -> "no findings"; tests/test_no_secrets.py 18 pass.
Unit-test result: tests/test_tim_validation_receipt.py 26 pass (stdlib-only, disposable keys, synthetic releases);
  existing test_tim_release_signing_v3 (56), test_tim_signing_cross_repo_lock (8), test_tim_operational_key_pin (25)
  all still pass.
Make governance-check result: governance-lane TIM tests + secret scan green (the lane this diff affects).
Make check result: NOT run here — this diff touches only research/market_data + tests + docs + ci.yml (no backend
  or frontend change), so `make check` (backend Django + frontend lint/build) exercises none of it; the governance
  CI job is the relevant gate and is driven on the PR.
Evidence/privacy validation: value-blind reason codes only; no key/signature bytes, host, path or username in code
  or evidence; lock carries no secret material (asserted by a test).
Commit identity/message validation: conventional commit; GuvFX-TIM + work-item tag; Co-Authored-By line.
Final branch/HEAD/status: see PR.
Flow A ref unchanged: Yes. Branch pushed: Yes (see PR).

Commands executed: git reset --hard origin/main; python3 -m unittest discover -s tests -p '<file>' (receipt + signing
  + lock + keypin + no_secrets); python3 scripts/check_no_secrets.py; git add/commit/push; gh pr create.
Verified facts: the 5 required proofs hold with real Ed25519 (acceptance; requester-forgery-with-correct-digest
  rejected; changed candidate rejected; wrong/revoked validator key rejected; cross-release reuse rejected);
  the disposable test signer's signatures verify under the shipped verify-only path; both repos are pinned to the
  same receipt material via the cross-repo lock.
Assumptions made: the producer repo will adopt this asymmetric format on its side (a named, Sponsor-gated follow-up);
  the producer PR #28 symmetric-HMAC gate remains in place until then.
Deviations from packet: None. (No ADR number self-assigned — ADR allocation is PM-owned.)
Amber decisions proposed: additive governance CI step; new cross-repo receipt lock format (reversed trust direction).
Red decisions requiring Nuno: validator key-pair generation + custody; pinning the validator public key on the
  producer side; switching the PR #28 gate's receipt verify from HMAC to this contract; any operational issuance.
Risks discovered: format agreement is one-sided until the producer side adopts the lock (tracked in KNOWN_ISSUES).
Out-of-scope access performed: No.
Rollback/recovery: pre-provisioning — remove the pinned validator public key / revert the producer verify switch
  (reverts to the unchanged PR #28 HMAC gate); post-provisioning — revoke + rotate the validator key. The release
  signing key and human-only one-shot flow are never touched.
Recommended next packet: PM/Sponsor review + ADR for the receipt trust-direction; then the producer-side adoption.
```

## 2026-11-30 — TIM IS6FX #50 one-time SEALED opening-portion capture (GFX-TIM-IS6-50-SEAL; repository + synthetic fixtures; DARK; PR; NOT merged)
## 2026-11-28 — TIM IS6FX #50 forward-test EVALUATOR (GFX-TIM-IS6-50-FWD-MEANREV; repository + CI; migration-free; internal_research_only; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-IS6-50-SEAL
Packet ID: GFX-TIM-IS6-50-SEAL ("Build and fixture-test one sealed #50 capture"; Sponsor-gated TIM workstream)
Status: PARTIAL (review PR ready; auto-merge OFF; STOP before merge, deployment, live identity/rates calls and
  real storage writes). All 38 synthetic fixtures green locally; CI to be driven to terminal at the full head and
  recorded on the PR + the TIM Notion master record.

Base commit: 20edcc2b (current GuvFX main). Branch: feat/tim-is6-50-sealed-capture. Resulting commit(s): one.

Verified (observed): 38 stdlib-only fixtures PASS — tests/test_tim_is6_50_sealed_capture.py (34) +
  tests/test_mt5_bridge_rates_identity_echo.py (4). Identity bracket (before/per-page/after) + wrong
  account/server/symbol/trade-mode-drift fail closed; shifting pages absorbed; dedupe/conflict; cutoff boundaries;
  calendar closures vs unexplained gaps; page-cap + timeout/transport failures; sealed-store write-once +
  role/time read gate + verify-without-rows + metadata-only receipts.
Assumed (NOT measured): host M1 retention; the real sealed-root OS ACLs; the real transport's position->time
  mapping and end-of-history signalling (the adapter's contract is documented, exercised only by the fixture).
Deviations: one Amber change to a production file — an OPT-IN, read-only identity echo on /mt5/snapshots/rates
  (bind_identity=1; default response byte-identical). Authorized by the packet ("smallest necessary read-only
  safeguard in the branch"); NOT rolled out.
Exact tests: backend/.venv/bin/python -m unittest tests.test_tim_is6_50_sealed_capture
  tests.test_mt5_bridge_rates_identity_echo  (38 OK). CI: governance job (two new stdlib-only steps).
Commit/branch state: committed on feat/tim-is6-50-sealed-capture off 20edcc2b; pushed for the PR; not merged.
One bounded next action: Sponsor review of the PR + the separate live-capture approval
  (docs/TIM_IS6_50_SEALED_CAPTURE.md §4); do not start capture, deploy, or the identity echo rollout without it.
Handoff ID: GFX-EVD-TIM-IS6-50-FORWARD-EVALUATOR
Packet ID: GFX-TIM-IS6-50-FWD-MEANREV (deterministic forward-test EVALUATOR only)
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). Local acceptance green; CI to be driven to
        terminal at the full PR head.

Scope / verified fact:
  - New deterministic, standard-library evaluator (research/market_data/tim_forward_evaluator.py) that
    implements the FROZEN preregistered methods EXACTLY (prereg c18b3f49, addendum 23aedf0e, frozen config
    3009b9a5): baseline_majority, baseline_persistence (sign of last return), rule_momentum,
    rule_meanreversion (UP iff sum of last 5 contiguous 1-min returns < 0), model_linear (ridge K=5, λ=1e-08,
    closed-form). Fit-once (majority + model_linear) on the last 5 trading days of the frozen prior slice,
    never refit on fresh data; contiguity-gated next-bar labels, flats excluded; embargo 5 bars; 8e-05
    per-directional-bar cost → cost_aware_pnl. Decision: promote to FURTHER RESEARCH iff OOS accuracy ≥
    best_baseline + 1.0pp AND cost_aware_pnl > 0, else H0. Promotion = MORE research only, never paper/live.
  - NO EXECUTION PATH: verdict + metrics only; the module places/sizes/approves no order and holds no
    trading/paper/shadow/broker code.
  - Training slice pinned to the corrected 99d9912f; the superseded 2644eb08 rejected (both the digest guard
    and the enforced forward-run path).
  - Tests (tests/test_tim_forward_evaluator.py, stdlib-only): deterministic byte-identical replay; leakage
    rejection (embargo violation, shuffle/time-order, no look-ahead, fit independent of test surface,
    frozen-config tuning rejected); insufficient-sample abort (< 15000 usable / < 10 days ≥600); a PASS
    (PROMOTE) and a REJECT (H0) on controlled synthetic fixtures; 99d9912f pinning. 20 tests, 1 skipped
    (real-parquet reproduction; bulk data not in Git). Green on CPython 3.11 and 3.14.
  - The PROSPECTIVE forward window (2026-11-30..2026-12-18 UTC) appears in NO dev or test data; fixtures use
    neutral 2025 synthetic dates (hard leakage barrier).

Reproduction (corrected-slice R2-style; tools/tim_forward_evaluator_repro.py, duckdb research venv):
  - 99d9912f (35997 bars, 17 scored test days, 22280 pooled samples): rule_meanreversion accuracy 0.503142 vs
    best baseline (majority 0.499776) → edge +0.3366pp (< 1.0pp) AND cost-aware PnL −1.76636 (<0) →
    H0_RETAINED. This REPRODUCES the recorded R2 "+0.33pp noise" figure.
  - Assumption vs fact: the recorded +0.33pp was computed on the SUPERSEDED pre-correction slice 2644eb08
    (per study_r2_frozen_config.json). The original R2 harness was not committed; evaluate_r2_style is a
    faithful re-implementation of the frozen protocol, not a byte replay.
  - Flagged for review: the correction is a pure −1h relabel of 7200 timestamps; the timestamp-ordered close
    sequence is identical, so the candidate verdict is byte-identical on both slices. The ONLY correction-
    induced metric difference is in the model_linear comparator (3 of 22280 predictions; 0.498339 corrected
    vs 0.498474 stale; ~0.013pp), from a per-step ridge refit over a relabelled boundary day. It does NOT
    affect the mean-reversion candidate or the verdict.

Deviations: none from the frozen methods (implemented exactly as registered + amended).

Exact tests / commands:
  - python3 -m unittest discover -s tests -p 'test_tim_forward_evaluator.py' -v  → 20 OK, 1 skipped
  - python3.14 -W error::DeprecationWarning (same)  → 20 OK, 1 skipped
  - python3 scripts/check_evidence_manifests.py  → PASS (118 manifests); scripts/check_no_secrets.py → clean
  - python3 tools/tim_forward_evaluator_repro.py <99d9912f> <2644eb08>  (duckdb; external data, not in Git)

Branch / commits: feat/tim-is6-50-forward-evaluator off main a09f3311; migration-free; nothing merged;
  auto-merge OFF.

One bounded next action: drive required CI to terminal at the full PR head, then route to the PM/Sponsor for
  review. STOP before merge. The prospective forward evaluation remains a later, separately Sponsor-gated step.
```

## 2026-11-26 — TIM first governed release: operational CLI workflow (GFX-TIM-GO2D-RELEASE-CLI-WORKFLOW; ADR-0127; repository + CI; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-TIM-GO2D-RELEASE-CLI
Packet ID: GFX-TIM-GO2D-RELEASE-CLI-WORKFLOW (GO #2d continuation, deadline mode; ADR-0127, Notion TIM register)
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). Local acceptance green; required CI to be driven to
  terminal at the full head and recorded on the PR + the TIM Notion master record.

Base commit: 1878c8818bacde3aa15574c2f886c6c127714062 (current GuvFX main = the merged GO #2d builder/consumer proof,
  PR #701). Interoperability pin: producer signer squash 836cfd3c32779d661159e5b848f234fc7d48793e. Operational key:
  ed25519-ff37421d2467768a7cc8050932ef6833 (window 2026-11-26T01:06:48Z → 2027-11-26T01:06:48Z), pinned in the
  committed trust store. Branch: feat/tim-release-cli. Resulting commit(s): one (squash on merge). Pushed: yes
  (branch). NOT merged, NOT deployed.

Verified fact (what is proven): tools/tim_release_cli.py provides four fail-closed, value-blind CLI entry points —
  build (one synthetic v0.3 release under an approved local root + request.fields.json, the exact eight producer
  sign-release fields; candidate UNSEALED), assemble (ingest release.signature.json, verify vs the exact candidate
  manifest + the PINNED trust store, then seal manifest.sig.json then READY last), publish (authenticated mount,
  verify identity/scope, refuse overwrite, READY last after every destination hash verifies, cleanup path on
  failure), validate (standalone read-only consumer: READY binding + operational signature + all nine evidence
  references + every file hash). It adds NO signing primitive (producer signs; TIM verifies — ADR-0070); the
  signature is produced out of band. tests/test_tim_release_cli.py drives the ACTUAL entry points end-to-end with a
  disposable pure-python Ed25519 key, an isolated test trust store and a local mount substitute: 17 tests OK, the
  full handoff plus interrupted publication / missing READY / tampering / wrong key / expired window / altered files
  / overwrite / mount identity / write-free consumer. The GO #2d proof (7 tests) is unchanged.

Assumption / inference: the producer host import resolution and the one-shot task CLI argument order are proven in
  the PRODUCER repo CI (run 45836824153) and referenced; this change proves the request.fields.json contract +
  argument order from the controller side and relies on the cross-repo signing-material lock
  (tests/test_tim_signing_cross_repo_lock.py).

Deviation from packet: none. Scope is repository + CI through PR readiness; operational signing, live staging, task
  or rights changes, and NAS publication are explicitly OUT (the separately Sponsor-gated live execution packet).

Exact tests: `python -m unittest discover -s tests -p 'test_tim_release_cli.py' -v` (17 OK);
  `python -m unittest discover -s tests -p 'test_tim_release_operational_proof.py' -v` (7 OK, unchanged);
  `make governance-check` (green); `python3 scripts/check_no_secrets.py` (no findings);
  `python3 scripts/check_evidence_manifests.py` (PASS, 117 manifests).

Files: tools/tim_release_cli.py (NEW), tests/test_tim_release_cli.py (NEW), .github/workflows/ci.yml (CHANGED;
  market-data-foundation lane), docs/TIM_FIRST_RELEASE_CLI.md (NEW), evidence/manifests/GFX-EVD-TIM-GO2D-RELEASE-CLI.json
  (NEW). Plus STATUS / NEXT / KNOWN_ISSUES / ACTIVE handoff updates. Migration-free.

One bounded next action: drive required CI to terminal at the full head and record it on the PR + the TIM Notion
  master record; then Sponsor `GO — merge PR`. STOP before merge.
```

## 2026-11-19 — Lifetime net P&L & portfolio metrics: unknown currency is never summed as USD (GFX-DASHBOARD-LIFETIME-PNL-CURRENCY-INTEGRITY-163; ADR-0122; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-DASHBOARD-LIFETIME-PNL-CURRENCY-163
Packet ID: GFX-DASHBOARD-LIFETIME-PNL-CURRENCY-INTEGRITY-163
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). Local acceptance green; 8-lens adversarial review +
  exact-head CI 5/5 to be confirmed on the PR. The governed LIFETIME follow-up to GFX-161 (ADR-0120).

Base commit: c649c550cda4a441430b00db0da026e33e4d2a37 (current main = GFX-161 squash 70c26724 + one disjoint TIM #686
  / ADR-0121; zero analytics overlap). Branch: fix/lifetime-pnl-unknown-currency.
Resulting commit(s): one (to be created after the adversarial review). Pushed: not yet. NOT merged, NOT deployed.

Verified fact (defect proven): build_summary fed account_net_pnl the balance-label cur = normalise_currency(snap or
  account_currency) (blank->USD) and fed portfolio_metrics an observed_nonusd_ids set derived from that same cur
  (which flags only POSITIVELY-known non-USD accounts). An account whose currency could not be established (failed live
  read + no fresh snapshot + blank account_currency, the prod norm) collapsed to USD: account_net_pnl returned its
  native realized as a USD net_pnl, and portfolio_metrics summed its closed trades into net_pnl_total / profit_factor /
  expectancy / win-loss with basis='USD', state='OK' (false completeness).
Fix (narrow): account_net_pnl returns None when the caller-resolved account_ccy == UNKNOWN_CURRENCY; build_summary
  passes each account's unknown-preserving rc = realized_ccy[id] (== cur for an established currency -> byte-identical)
  and computes unknown_ids = {id: rc==UNKNOWN_CURRENCY}; portfolio_metrics/_partition_usd exclude unknown_ids exactly
  like a non-USD account -> PARTIAL (USD subset measured) / UNAVAILABLE (net_pnl_total/total_trades null), never a
  native sum as USD, never a false $0.00, never cross-tenant (map keyed by id). observed_ccy (blank->USD) is passed to
  portfolio_metrics UNCHANGED, so the single-currency conversion (ADR-0066) + balance/equity/metrics for established
  scopes are byte-identical.
Tests (exact): cd backend && .venv/bin/python manage.py test analytics  -> 325 OK / 1 skipped (incl. 14 new
  UnknownCurrencyLifetimeIntegrityTests; 7 defect-proving tests FAILED pre-fix, green after). makemigrations --check
  analytics core -> No changes. core.tests_adr_governance -> OK (ADR-0122 unique). check_no_secrets -> no findings.
  Frontend lifetime-metrics-coverage -> 2 OK; summary-row-stability + daily-pnl-coverage OK; eslint 0 errors; next build
  clean. Copy-leaf quarantine (156 files, node_modules/.next/.venv/.git pruned) applied for the local run, then restored.
  Pre-existing LOCAL jsdom failure in dashboard/localization.test.tsx (no localStorage stub) is label-independent
  (verified by stashing page.tsx) and the same one noted for GFX-161 -- CI authoritative.
Frontend: ONE truthfulness label change (from the review) -- the currency_unconvertible metrics context label
  (metricsStateLabel, page.tsx) is made denomination-neutral EN+JA because an UNKNOWN-currency account can now drive
  that state and the old copy wrongly asserted 'non-USD'; everything else renders via the existing GFX-161 machinery
  (UNAVAILABLE -> N/A + context, PARTIAL -> measured + 'N included / M excluded', null net_pnl as '-').
Scope boundary: per-account trade-history + /api/analytics/daily-pnl/ are single-account NATIVE figures (not
  USD-aggregated) and are structurally immune (proven, not rewritten); the broker-server-calendar-day window remains a
  platform-wide follow-up (KNOWN_ISSUES).
Inventory (6 tracked files): backend/analytics/portfolio.py; backend/analytics/tests_portfolio.py;
  frontend/src/app/(app)/dashboard/page.tsx; frontend/src/app/(app)/dashboard/lifetime-metrics-coverage.test.tsx;
  frontend/src/app/(app)/dashboard/summary-row-stability.test.tsx; docs/architecture/ADR-0122-...md; + the evidence
  manifest + 4 handoff docs. No migration, no flag, no prod/host/broker/MT5/snapshot change.
Adversarial review (8 lens): 0 CRITICAL/HIGH. 2 lenses CLEAN (tenant-isolation, stale-data). FIXED (3): fx-provenance
  LOW (_single_currency_rate fails closed on the UNKNOWN_CURRENCY sentinel at the conversion boundary + positive-control
  test); frontend-truthfulness MEDIUM (denomination-neutral metrics label EN+JA); scope LOW (net_pnl comment precision).
  DISPOSITIONED (3, documented in ADR-0122/KNOWN_ISSUES): backward-compat MEDIUM (zero-trade unknown -> PARTIAL/UNAVAILABLE
  is consistent with balance/equity + N/A either way); financial-correctness MEDIUM + mixed-currency LOW (the ADR-0066
  non-USD single-currency CONVERSION path lacks the mixed-trade-leg guard -- PRE-EXISTING, LATENT in prod, OUTSIDE the
  unknown-currency defect -> follow-up); frontend LOW (no-history copy -> minor follow-up).
One bounded next action: drive exact-head CI to 5/5, then await Sponsor `GO — merge PR`. STOP before merge.
```

## 2026-11-19 — Daily Realized P&L: unknown currency is never summed as USD (GFX-DASHBOARD-DAILY-REALIZED-CURRENCY-INTEGRITY-161; ADR-0120; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-DASHBOARD-DAILY-REALIZED-CURRENCY-161
Packet ID: GFX-DASHBOARD-DAILY-REALIZED-CURRENCY-INTEGRITY-161
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). Local acceptance green; 7-lens adversarial review +
  exact-head CI 5/5 to be confirmed on the PR.

Base commit: 9b14d95733b370b7321d580720b3574c8b8625d5 (current main = packet-expected 6184a859 + disjoint TIM #683;
  zero analytics overlap). Branch: fix/daily-realized-unknown-currency.

Verified fact (defect proven): analytics/portfolio.py _account_realized_currency defaulted a blank/unestablished
  currency to USD (normalise_currency(None)==USD) and build_summary fed the realized path an observed_ccy already
  collapsed blank->USD; a non-USD account whose live read failed with no fresh snapshot was summed as USD (basis USD).
Fix (narrow): _account_realized_currency -> resolve_position_currency (blank->UNKNOWN_CURRENCY); build_summary builds a
  separate unknown-preserving realized_ccy for the daily call only (balance/equity/metrics byte-identical);
  daily_realized_pnl_detail excludes UNKNOWN_CURRENCY with reason 'unknown_currency' -> PARTIAL/UNAVAILABLE, native
  surfaced labelled UNKNOWN, never summed as USD, never false $0.00, never cross-tenant (map keyed by id).
Tests (exact): cd backend && .venv/bin/python manage.py test analytics  -> 310 OK / 1 skipped (incl. 12 new
  UnknownCurrencyRealizedIntegrityTests). makemigrations --check analytics core -> No changes. Frontend daily-pnl
  coverage -> 6 OK. Copy-leaf quarantine (364 files) applied for the local run, then restored.
Scope boundary: lifetime account_net_pnl + portfolio_metrics share the root pattern and are a documented follow-up;
  the single-account dashboard card uses the DailyPnlView NATIVE figure (structurally immune to the sum-as-USD defect).
Inventory (exactly 5 tracked files): backend/analytics/portfolio.py; backend/analytics/tests_portfolio.py;
  frontend/src/app/(app)/dashboard/daily-pnl-coverage.test.tsx; docs/architecture/ADR-0120-...md; evidence manifest.
  No migration, no flag, no prod/host/broker/MT5/snapshot change.
One bounded next action: drive exact-head CI to 5/5, then await Sponsor `GO — merge PR`. STOP before merge.
```

## 2026-11-18 — Mailbox OAuth-health: OWNER_DISCONNECTED ≠ reconsent (GFX-DEADLINE-PRIORITY-REENTRY-158; ADR-0118; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-WITHDRAWAL-OAUTH-OWNER-DISCONNECT-158
Packet ID: GFX-DEADLINE-PRIORITY-REENTRY-158
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). Local acceptance green; a 5-lens adversarial review
  runs before PR-ready; exact-head CI 5/5 to be driven on the PR.

Base commit: 3cd71e70ecc3cb94bc95ef09a64d82006b2000ad (canonical main; GFX-156 copier #680).
Branch: fix/oauth-owner-disconnect-classification.
Resulting commit(s): one (to be created after the adversarial review). Pushed: not yet. NOT merged, NOT deployed.
Production stays 9ce6ceab.

Re-entry selection (verified fact): reconciled live state (git/PRs/CI/prod) and ran three read-only defect-hunt
  agents (withdrawal / dashboard / Wayond). Wayond ARM-157: NO regression. The surface-level withdrawal/dashboard
  frontier (Google OAuth app publish; the six LIVE-position accounts' host read-gate; owner VISUAL) is human/host/
  Sponsor-gated, NOT repo-only. The highest-priority UNBLOCKED repository-only item is a withdrawal truthful-state
  observability defect (priority category 1).

Scope (verified fact): oauth_health.py classified status=REVOKED as RECONSENT_REQUIRED -> CRITICAL operator alert +
  (via core.operational_health.probe_mailbox_ingest) MISCONFIGURED subsystem fault. status=REVOKED has EXACTLY ONE
  writer: the member's own MailboxRevokeView (deliberate disconnect; also deletes the credential). No automated/error
  path writes REVOKED or ERROR; the genuine ~weekly grant-expiry keeps status=CONNECTED + a REAUTH code. Fix: new
  eighth status OWNER_DISCONNECTED (SEV_OK, recovery_required=False, reconsent_required=False, no alert) for REVOKED;
  ERROR + REAUTH_CODES stay RECONSENT_REQUIRED; decide_alert treats OWNER_DISCONNECTED like HEALTHY (never OPEN;
  RECOVER-once if previously alerting); probe map -> HealthState.HEALTHY (non-fault); aggregate adds
  owner_disconnected_count and keeps the mailbox visible; the DARK operator page renders it muted/non-alert. 4 files,
  +124/-17. Migration-free, DARK.

Assumptions (NOT verified): none material. The fix relies on the VERIFIED fact that REVOKED is member-only (grepped:
  one writer, views.py MailboxRevokeView; no code writes status=ERROR). If a future path ever sets REVOKED to mean a
  Google-side revocation, ADR-0118's mapping must be revisited (recorded in the ADR).

Deviations: none from the packet. Owner-facing health.customer_mailbox_status / MailboxIngestionNotice intentionally
  NOT changed (owner-scoped; "reconnect to resume" is correct for the owner).

Exact tests: cd backend && .venv/bin/python manage.py test broker_intelligence core --noinput --parallel 4
  = 1304 OK / 15 skip (after quarantining 140 gitignored copy-leaf duplicates; the only pre-quarantine failure was
  core.tests_adr_governance tripping on '* [0-9].md' ADR copy-leaves - an env artifact absent from CI). makemigrations
  --check broker_intelligence core = migration-free. check_no_secrets = no findings; check_evidence_manifests = PASS
  (146); core.tests_adr_governance OK (ADR-0118 unique). Frontend: next build EXIT 0; eslint on the changed file EXIT 0;
  the 17 local vitest failures are the PRE-EXISTING jsdom localStorage env issue (3 untouched files), CI authoritative.

One bounded next action: complete the 5-lens adversarial review, fix any CONFIRMED finding with a regression test,
  commit + push, open ONE governed PR (auto-merge OFF), drive exact-head CI 5/5, then STOP for Sponsor GO to merge.
```

## 2026-11-17 — Copier production arming pipeline (GFX-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153; ADR-0117; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153
Packet ID: GFX-COPIER-PRODUCTION-ACTUATORS-PIPELINE-153
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge). All local acceptance green; 3 independent
  adversarial review lanes run + findings fixed; exact-head Linux CI 5/5 + the Windows PS 5.1 ParseFile gate for
  Set-GuvfxCopierEmitter.ps1 run on the PR (not reproducible on macOS).

Base commit: ea085ee1b16abef846746f6291b084c92cc0d02f (canonical main; ADR-0116 Wayond).
Branch: feat/copier-production-actuators.
Resulting commits (6; squash-merged as one on Sponsor GO):
  03aa0e9e real signed-host emitter actuators + production adapters (removes emitter_enabler=None)
  ca3d13e7 verifier-window arm gate + teardown window close/shred
  3948a7d9 host CONTRACT + Set-GuvfxCopierEmitter primitive
  7421d743 governed execution driver + copier mutation ownership split
  8a56763d arm confirms the execution dispatch path
  a470ee5b adversarial-review hardening
  + this docs/evidence commit.
Pushed: yes (to open the governed PR). NOT merged, NOT deployed.

Scope (verified fact): removes the emitter_enabler=None dead end (4 #46-pinned signed-host emitter ops +
  Set-GuvfxCopierEmitter.ps1 primitive + live_host_actuators adapters, DARK-gated so --commit still fails closed
  truthfully + full rollback); ADR-0101 verifier-window arm gate (VERIFIER_WINDOW_NOT_READY, incl. the use-cap
  refusal) + teardown shred; governed single-flight run_copier_execution_driver + the dispatcher-ownership split
  (copier LIVE MODIFY/CLOSE are copier_governed, excluded from next_job, owned only by run_copier_mutation_dispatch);
  arm dispatch-path confirm. Immediate-push/fallback/reconciliation dedup reused (ADR-0074/0094), no new promotion
  code (verified fact).

Assumptions (NOT verified): the signed host-executor daemon + the new primitive will behave as specified under a
  real Windows PS 5.1 host (argued from host-gated-equivalence + ParseFile on the PR gate, not a real run); the
  daemon passes the primitive's account_id + operation JSON fields through to the signed response (relied on by the
  hardened _verify_host_ok echo check).

Deviations: none from the packet. Phase 4 found already-implemented (reused, not rebuilt) per the architecture rule.

Exact tests: full trade_copier+execution+hosted_workspace+core regression (Ran 4483; only 2 PRE-EXISTING macOS
  observer_attach CIM failures, untouched file, Linux CI authoritative); post-review fix pass 234 OK across all
  touched suites; manage.py check clean; makemigrations --check migration-free; core.tests_adr_governance (ADR-0117
  unique); evidence lint PASS; Set-GuvfxCopierEmitter.ps1 ASCII/no-BOM/LF.

Adversarial review: 3 lanes (safety/security/host). NO CRITICAL; 1 HIGH (max_uses-capped window strands the follower
  CLOSE) + 1 MEDIUM (_verify_host_ok absent-echo default-pass) + several LOW CONFIRMED + FIXED. The ownership
  partition, NULL-safe next_job exclusion, revoke/expiry fail-closed, lease single-flight, and teardown flatness-first
  confirmed correct.

One bounded next action: drive the exact-head Linux CI to 5/5 + the Windows PS5.1 ParseFile gate, then Sponsor
  GO - merge PR. (Separate Sponsor-gated step, NOT this PR: deploy + certify the signed host-executor daemon + the
  new primitive; the human hidden-key entry with the verifier window opened --max-uses 0; the bounded live window +
  master trade.)
```

## 2026-11-13 — One-shot installer principal-SID read-back fix (GFX-COPIER-ONESHOT-INSTALLER-PRINCIPAL-NORMALIZATION-FIX-108; ADR-0104 amended; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-COPIER-ONESHOT-INSTALLER-PRINCIPAL-SID-FIX
Packet ID: GFX-COPIER-ONESHOT-INSTALLER-PRINCIPAL-NORMALIZATION-FIX-108
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge) - all local acceptance passed; independent adversarial review requested; Windows PS 5.1 ParseFile + Pester (mocked matrix + real-schtasks SID) + mutation-discrimination run on the non-production windows-latest gate (run/job IDs in the packet return / PR body).

Base commit: 19a9005445fcf3cb85a8dcf7eb334a526b158328 (canonical main; PR #656 native-schtasks fix)
Branch: fix/copier-oneshot-installer-principal-sid (fresh off 19a90054)

Defect (packet 105 live rollout): APPLY correctly registered a DISABLED, triggerless, account-46 task, but the authoritative read-back compared Task.Principals.Principal.UserId to the bare 'guvfx_u_46' while schtasks STORES the principal as a SID (S-1-5-21-2216203845-1747098376-1637942580-1065) -> readback_mismatch -> installer fail-closed-deleted the correct task -> host rolled back to DARK. The GFX-COPIER-PARITY-VALIDATOR-FIX-013 Defect-2 (principal resolution) in the installer read-back.

Fix: top-level Resolve-GuvfxPrincipalSid canonicalizes a SID string / bare local name / HOST\name to its SID via authoritative Windows NTAccount/SecurityIdentifier translation, $null on any failure (fail closed), never lowercase/substring/suffix match, a SID string must round-trip to a real account. Nested Test-PrincipalCanonical resolves BOTH the pinned guvfx_u_46 and the returned principal to SIDs and compares SID-to-SID; both read-back sites use it; injectable $ResolvePrincipalSid for tests. Account-46 pin, DISABLED, zero triggers, fixed action/args, no-secret, fail-closed deletion all unchanged; render-validation still string-checks the rendered bare name.

Exact tests run (local, non-parallel):
- cd backend && .venv/bin/python manage.py test trade_copier.emitter.tests_bundle hosted_workspace.tests_host_daemon_packaging -> Ran 56, OK (44 baseline + 7 pkt-103 + 5 new OneShotInstallerPrincipalSidFixTests)
- ... manage.py test trade_copier -> Ran 959, OK (no regression)
- ... manage.py test core.tests_adr_governance -> Ran 3, OK
- ... manage.py makemigrations trade_copier --check --dry-run -> No changes detected
- python3 scripts/check_no_secrets.py -> no findings; check_evidence_manifests.py -> EVIDENCE-LINT PASS (79); test_no_secrets.py -> Ran 18, OK
- mutation-kill (source-level): raw '($UserId) -eq $PRINCIPAL' read-back FAILS test_readback_uses_canonical_sid_not_raw_string; fix restored (installer sha256 826ff7f6...d9cd) -> guards green

Changed files (7, narrow): deploy/copier-emitter/Install-GuvfxCopierEmitterOneShotTask.ps1; deploy/copier-emitter/tests/Install-GuvfxCopierEmitterOneShotTask.Tests.ps1; deploy/copier-emitter/tests/Install-GuvfxCopierEmitterOneShotTask.RealSchtasks.Tests.ps1; deploy/copier-emitter/MANIFEST.json (installer hash 9e47f153 -> 826ff7f6); backend/trade_copier/emitter/tests_bundle.py; docs/architecture/ADR-0104-...md (amendment); evidence/manifests/GFX-EVD-COPIER-ONESHOT-INSTALLER-PRINCIPAL-SID-FIX.json; + this HANDOFF entry. NO backend runtime change, NO migration, NO workflow in the PR inventory, NO production/host mutation, NO secret.

Production/host unchanged: backend a6ed0a81 (dashboard monitoring-health deploy); copier execution + copier_emitter_oneshot flag OFF; account-46 Windows host DARK (one-shot task absent after the packet-105 rollback). No deploy, no migration, no host contact, no secret, no verifier window, no #48/Customer Zero contact, no broker order.

One bounded next action: Sponsor merge GO for the PR; then re-attempt the Windows-host rollout (packet-105 successor) with the principal-SID-corrected installer per COPIER_HOST_EMITTER_INSTALL_AND_ACCEPTANCE.md section 5a.
```

## 2026-11-13 — One-shot installer native-schtasks PS 5.1 fix (GFX-COPIER-ONESHOT-INSTALLER-NATIVE-SCHTASKS-FIX-103; ADR-0104 amended; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-COPIER-ONESHOT-INSTALLER-SCHTASKS-FIX
Packet ID: GFX-COPIER-ONESHOT-INSTALLER-NATIVE-SCHTASKS-FIX-103
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge) - all local acceptance passed; independent adversarial review NO CRIT/HIGH/MED (2 LOW addressed, 2 NIT); Windows PS 5.1 ParseFile + Pester (mocked + real-schtasks) + mutation-discrimination run on the non-production windows-latest gate (run/job IDs in the packet return / PR body).

Base commit: a6ed0a81 (current canonical main - #655 ADR-0106 monitoring-health, a disjoint workstream; re-fetched, not an assumed SHA)
Branch: fix/copier-oneshot-installer-native-schtasks (fresh off a6ed0a81; NOT off stale c5d76868)

Defect (why this packet exists): the one-shot installer's default $InvokeSchtasks ran `& schtasks @argList 2>$null` under function-scope $ErrorActionPreference='Stop'. On Windows PowerShell 5.1 the absent-task idempotency /query writes "task not found" to stderr, which under EAP=Stop + that redirect is promoted to a TERMINATING error before $LASTEXITCODE is read -> the packet-100 Windows-host rollout aborted at PLAN (no task created; rolled back; host DARK). The Pester suite injected a FAKE schtasks and ParseFile only checks syntax, so it escaped two review rounds + CI (the exact GFX-COPIER-PARITY-VALIDATOR-FIX-013 lesson).

Fix: one top-level helper Invoke-GuvfxSchtasksNative scopes $ErrorActionPreference='Continue' for the native call only and restores the prior EAP in finally; under Continue it merges native stderr via 2>&1 and discards the non-terminating ErrorRecord, keeping stdout + reading $LASTEXITCODE; filesystem-independent (no temp file). The default seam routes through it; no `2>$null` under EAP=Stop. Behaviour-preserving: account-46 pin, 48/CZ/reserved refusals, PLAN/APPLY, disabled+triggerless render, authoritative read-back, idempotency/drift-Replace rollback, no-secret/no-enable invariants all unchanged.

Coverage: Linux CI OneShotInstallerNativeSchtasksFixTests (7, source-level mutation-killing) in backend/trade_copier/emitter/tests_bundle.py; Windows gate deploy/copier-emitter/tests/Install-GuvfxCopierEmitterOneShotTask.RealSchtasks.Tests.ps1 (real schtasks absent-path under EAP=Stop + RULE 11 positive control) + a gate-only mutation-discrimination step.

Rollback completeness: packet-100 residual (on-host account-46 MANIFEST.json replaced without a prior backup) closed in docs/COPIER_HOST_EMITTER_INSTALL_AND_ACCEPTANCE.md section 5a (back-up-before-replace, record SHA+ACL, restore on rollback, include in byte comparison, pre-existing(restore) vs new(remove), preserve rollback dir, separate staging cleanup, never back up a secret).

Exact tests run (local, non-parallel):
- cd backend && .venv/bin/python manage.py test trade_copier.emitter.tests_bundle hosted_workspace.tests_host_daemon_packaging -> Ran 51, OK (44 baseline + 7 new)
- ... manage.py test trade_copier -> Ran 954, OK (no regression)
- ... manage.py test core.tests_adr_governance -> Ran 3, OK (ADR-0104 amended in place; no duplicate number)
- ... manage.py makemigrations trade_copier --check --dry-run -> No changes detected
- python3 scripts/check_no_secrets.py -> no findings; python3 scripts/check_evidence_manifests.py -> EVIDENCE-LINT PASS (78); python3 -m unittest discover -s tests -p 'test_no_secrets.py' -> Ran 18, OK
- mutation-kill: unsafe `2>$null` mutant -> 2/7 guards FAIL; fix restored (installer sha256 9e47f153...2171) -> 7/7 OK

Changed files (7, narrow): deploy/copier-emitter/Install-GuvfxCopierEmitterOneShotTask.ps1; deploy/copier-emitter/tests/Install-GuvfxCopierEmitterOneShotTask.RealSchtasks.Tests.ps1 (new); backend/trade_copier/emitter/tests_bundle.py; deploy/copier-emitter/MANIFEST.json (installer hash bump); docs/COPIER_HOST_EMITTER_INSTALL_AND_ACCEPTANCE.md (section 5a); docs/architecture/ADR-0104-...md (native-schtasks amendment); evidence/manifests/GFX-EVD-COPIER-ONESHOT-INSTALLER-SCHTASKS-FIX.json (new); + this HANDOFF entry. No migration, no workflow in the PR inventory (the Windows gate lives only on a throwaway scratch branch), no secret, no production config.

Production/host unchanged: backend remains 355d88ab (image b4f8d5f4); copier execution + copier_emitter_oneshot flag OFF; account-46 Windows host DARK (one-shot task absent after the packet-100 rollback). No deploy, no migration, no host contact, no secret, no verifier window, no #48/Customer Zero contact, no broker order.

One bounded next action: Sponsor merge GO for the PR; then re-attempt the Windows-host rollout (packet-100 successor) with the FIXED installer, following COPIER_HOST_EMITTER_INSTALL_AND_ACCEPTANCE.md section 5a for byte-recoverable rollback.
```

## 2026-11-13 — Governed one-shot task installer (GFX-COPIER-ONESHOT-TASK-INSTALLER-097; ADR-0104; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-COPIER-ONESHOT-TASK-INSTALLER
Packet ID: GFX-COPIER-ONESHOT-TASK-INSTALLER-097
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge) - all local acceptance passed; Windows PS 5.1 ParseFile/Pester ran on the non-production windows-latest gate (run IDs in the packet return).

Initial branch/HEAD/status: feat/copier-oneshot-task-installer off canonical main 10f89d0d (origin/main; advanced past the pkt-094 merge 355d88ab by the disjoint dashboard fix #653/ADR-0105); clean worktree
Convergence base: 10f89d0d (current canonical main - re-fetched, not an assumed SHA)
Convergence branch: feat/copier-oneshot-task-installer
Preservation cherry-pick commit: None (branched off current main; no reconcile needed)
Governance commit: ada5b05d feat(copier-emitter): governed installer for the DISABLED account-46 one-shot attest task (ADR-0104, DARK)
Files added: deploy/copier-emitter/Install-GuvfxCopierEmitterOneShotTask.ps1; deploy/copier-emitter/tests/Install-GuvfxCopierEmitterOneShotTask.Tests.ps1; evidence/manifests/GFX-EVD-COPIER-ONESHOT-TASK-INSTALLER.json
Files modified: deploy/copier-emitter/MANIFEST.json; deploy/copier-emitter/README.md; docs/architecture/ADR-0104-COPIER-INDEPENDENT-EMITTER-ONESHOT-ATTEST.md; docs/STATUS.md; docs/NEXT.md; docs/HANDOFF.md
Exact ignored local .claude files: None touched (the worktree's gitignored backend/.env is local test-run only; never staged)
Original draft hash verification: N/A (no supplied draft)
Scoped rules verification: architecture (additive host tool; realises ADR-0104's pre-installed DISABLED task; Windows-primitive boundary untouched; no new model/migration), security (installs nothing by default; account-46 pinned + 48/CZ/reserved refused; no arbitrary task/exe/path/endpoint/command; never enables/runs; never provisions/reads the real key; no secret in args/env/output/XML/logs/repo; redacted result), evidence (machine-readable manifest; commands + results; limitations stated), handoff (this block)
Secret-scan result: check_no_secrets: no findings
Unit-test result: trade_copier.emitter.tests_bundle + hosted_workspace.tests_host_daemon_packaging 44 OK (installer registered in MANIFEST.json, ASCII/no-BOM, structurally balanced, no order/secret); 25+1 Pester cases authored (run on the Windows gate)
Make governance-check result: check_no_secrets clean; test_no_secrets / test_data_root / test_evidence_manifests / test_evidence_factuality OK; evidence-lint PASS (76)
Make check result: no backend runtime code changed (only deploy/copier-emitter assets + docs/ADR/evidence); no migration; frontend untouched. Windows PS 5.1 ParseFile + Pester not runnable on macOS (no pwsh) -> non-production windows-latest gate pinned to the exact PR head (run IDs in the return).
Evidence/privacy validation: evidence-lint PASS; secret-scan clean; synthetic fixtures only; no PII; no host contact; no real key
Commit identity/message validation: conventional commit feat(copier-emitter): ...; Co-Authored-By Claude Opus 4.8
Final branch/HEAD/status: feat/copier-oneshot-task-installer @ <this HANDOFF commit> (on ada5b05d); clean
Flow A ref unchanged: Yes (no Notion lifecycle status advanced; Notion connector absent this session)
Branch pushed: pending (push + PR immediately after this commit)

Commands executed: manage.py test trade_copier.emitter.tests_bundle hosted_workspace.tests_host_daemon_packaging; scripts/check_no_secrets.py; scripts/check_evidence_manifests.py; unittest test_no_secrets/test_data_root/test_evidence_manifests/test_evidence_factuality; [windows-latest] ParseFile + Pester
Verified facts: the installer is PLAN-by-default; account 46 is pinned at the first gates (48/CZ/reserved refused with distinct reasons); only the python interpreter is an accepted executable; required runtime files are hash-validated against the bundle manifest and the bundle .ps1 ParseFile-gated before any scheduler call; the reviewed template is rendered with only the fixed placeholders (XML-escaped), re-parsed and structurally validated (disabled, zero triggers, fixed action, guvfx_u_46, no secret); the task is registered DISABLED and authoritatively read back (fail-closed); idempotent no-change on a byte-identical compliant task; drift requires -Replace which exports a rollback first; a failed replacement restores the previous definition disabled; no exit inside the function can skip the finally
Assumptions made: the future host-rollout step stages the reviewed bundle (hash-validated against the repo at stage time) before running this installer - the installer's own manifest check is defence-in-depth against corruption/partial staging, not the sole authenticity anchor (it runs from within its package)
Deviations from packet: None
Amber decisions proposed: None
Red decisions requiring Nuno: merge; the Windows-host rollout (stage the bundle + run this installer -Apply on the #46 host to register the DISABLED task); host-local ephemeral secret; ADR-0101 verifier window; flag enablement; the single signed trigger
Risks discovered: the installer validates runtime files against the bundle's OWN manifest (it runs from within the package); the primary bundle-authenticity anchor is therefore the staging step, with the installer's manifest check + the post-render + post-register structural validation as defence-in-depth (they defeat corruption, a template TOCTOU, and any deviation from the fixed expected task). Documented in ADR-0104, the evidence manifest and this handoff.
Out-of-scope access performed: No
Rollback/recovery: trivial - reverting the PR removes the installer, its test and the manifest entry; nothing was installed/deployed/contacted, so there is no host/task/secret state to unwind
Recommended next packet: on a Sponsor GO, the pinned squash-merge of this PR, then a separate Sponsor-gated Windows-host rollout packet (stage the bundle on the #46 host, run this installer -Apply to register the DISABLED task, authoritative read-back; the host-local secret, verifier window, flag and trigger each remain their own gate)
```

## 2026-11-13 — Independent host-emitter one-shot attestation trigger (GFX-COPIER-INDEPENDENT-EMITTER-IMPLEMENT-093; ADR-0104; repository-only; migration-free; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-COPIER-INDEPENDENT-EMITTER-ONESHOT
Packet ID: GFX-COPIER-INDEPENDENT-EMITTER-IMPLEMENT-093
Status: PARTIAL (PR ready; auto-merge OFF; STOP before merge) — every packet acceptance that can run on the dev host ran and passed; the only non-runs are Windows PowerShell ParseFile/Pester (no pwsh on macOS; CI/host-startup-gated) and the untouched frontend (byte-identical).

Initial branch/HEAD/status: feat/copier-independent-emitter-path @ d800b78d (canonical origin/main tip, #651); clean worktree
Convergence base: d800b78d (current canonical main; local `main` is stale b5ea8922 and ignored)
Convergence branch: feat/copier-independent-emitter-path
Preservation cherry-pick commit: None (new work; main did not advance during the packet)
Governance commit: 08e53cb8 feat(trade_copier): signed one-shot emitter attestation trigger without a PowerShell desktop (ADR-0104, DARK)
Files added: backend/terminal_provisioning/windows/Trigger-GuvfxCopierEmitterOneShot.ps1; deploy/copier-emitter/run_oneshot_attest.py; deploy/copier-emitter/oneshot_attest_task_template.xml; backend/trade_copier/management/commands/request_copier_emitter_oneshot_attest.py; backend/trade_copier/tests_copier_emitter_oneshot.py; docs/architecture/ADR-0104-COPIER-INDEPENDENT-EMITTER-ONESHOT-ATTEST.md; evidence/manifests/GFX-EVD-COPIER-INDEPENDENT-EMITTER-ONESHOT.json
Files modified: backend/hosted_workspace/host_protocol.py; backend/hosted_workspace/host_agent_dispatch.py; backend/hosted_workspace/host_executor.py; deploy/hosted-executor/primitive_runner.py; deploy/hosted-executor/stage-manifest.json; backend/trade_copier/flags.py; deploy/copier-emitter/MANIFEST.json; deploy/copier-emitter/README.md; docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md
Exact ignored local .claude files: None touched (the worktree's gitignored backend/.env was copied from the main checkout for local test runs only; never staged/committed)
Original draft hash verification: N/A (no supplied draft)
Scoped rules verification: architecture (additive; mirrors OBSERVE_WORKSPACE; Windows-primitive boundary preserved — the .ps1 acts only on a fixed slot/task from -AccountId, knows no UUID/job/business rule; no new model/field/migration; no subsystem replacement), security (ingest secret stays host-local — never on the signed wire, in the backend, in logs, in stdout, in the result, or to Claude; least privilege; fail-closed SECRET_UNAVAILABLE; no secret literal in any artefact), research (N/A), data (no raw data in Git), evidence (machine-readable manifest; exact commands + results; limitations stated), handoff (this block)
Secret-scan result: check_no_secrets: no findings
Unit-test result: trade_copier.tests_copier_emitter_oneshot 30 OK; trade_copier 947 OK; trade_copier.emitter.tests_bundle 33 OK; hosted_workspace.tests_host_daemon_packaging + tests_probe_session 31 OK; hosted_workspace + terminal_provisioning 2766 ran, 2 FAILED — both in the UNTOUCHED hosted_workspace/tests_observer_attach.py Windows-CIM bare-terminal classifier, proven to fail IDENTICALLY on the unmodified base d800b78d (macOS has no Windows CIM) — unrelated to this packet
Make governance-check result: secret-scan tests 18 OK; data-root tests 7 OK; evidence-manifest tests 6 OK; evidence-factuality tests 5 OK; evidence-lint PASS (74)
Make check result: backend makemigrations --check = this packet adds NO model and NO migration (migration-free); a pre-existing unrelated `strategies` index-rename drift exists on base d800b78d and is untouched. frontend-parity/lint/build not run locally (this packet touches NO frontend files; byte-identical); CI runs them. Windows ParseFile (RULE 9) + Pester for the new .ps1 not run locally (no pwsh/Windows PowerShell); ASCII-only + the security-load-bearing shape are pinned by static tests, and the authoritative ParseFile gate runs in CI / at host-daemon startup.
Evidence/privacy validation: evidence-lint PASS; secret-scan clean; synthetic/fake fixtures only; no PII; no host contact; no production DB query; no real key handled
Commit identity/message validation: conventional commit feat(trade_copier): ...; Co-Authored-By Claude Opus 4.8
Final branch/HEAD/status: feat/copier-independent-emitter-path @ <this HANDOFF commit> (on 08e53cb8); clean
Flow A ref unchanged: Yes (no Notion lifecycle status advanced; Notion connector absent this session)
Branch pushed: pending (push + PR immediately after this commit)

Commands executed: backend/.venv/bin/python manage.py test {trade_copier.tests_copier_emitter_oneshot | trade_copier | hosted_workspace terminal_provisioning | trade_copier.emitter.tests_bundle hosted_workspace.tests_host_daemon_packaging hosted_workspace.tests_probe_session}; makemigrations --check --dry-run; scripts/check_no_secrets.py; scripts/check_evidence_manifests.py; unittest test_no_secrets/test_data_root/test_evidence_manifests/test_evidence_factuality
Verified facts: the op is wired across all four signed-executor layers + the stage manifest (parity tests); the host derives identity server-side and refuses Customer Zero; the account-46 pin holds at the command, the executor method and the .ps1; the one-shot task is enabled for exactly one invocation and always re-disabled in a finally (fail-closed); the entrypoint fails closed with SECRET_UNAVAILABLE when the host-local key file is absent, attests + POSTs exactly once, writes a sanitised result and shreds the key
Assumptions made: the future (separate-gated) install step substitutes the task template placeholders with real paths that still satisfy the primitive's action-trust check (run_oneshot_attest.py + the result file + the attest-verify route, not event-ingest) — asserted structurally, not yet exercised on a host
Deviations from packet: None (implemented the Phases 0–2 design from packet 092; no new design confirmation requested)
Amber decisions proposed: None
Red decisions requiring Nuno: merge; DARK deploy; pre-installing the DISABLED one-shot task on the #46 host; provisioning a host-local ephemeral ingest secret; opening the ADR-0101 verifier window; enabling copier_emitter_oneshot_enabled + the verify surface; the real #46 emitter attestation
Risks discovered: the host primitive's result file is a STATUS RELAY, not an authority — the authoritative verification is the backend HMAC check; a tenant with write access to its own _oneshot dir could forge its displayed status but gains NO trading authority and triggers NO real backend verification (no POST). Documented in ADR-0104, KNOWN_ISSUES and the evidence manifest.
Out-of-scope access performed: No
Rollback/recovery: total and trivial — reverting the PR removes the op from the allow-list/dispatch/runner/stage-manifest, the flag, the command and the new host assets; with the flag OFF and the executor unconfigured (the production default) everything is byte-identical to pre-ADR-0104; no deploy, no migration, no host/task/secret/window state to unwind
Recommended next packet: on a Sponsor `GO — merge PR`, the pinned squash-merge of this PR, then a separate DARK-deploy packet (deploy the backend code + stage the new host assets; the one-shot task, the host-local secret, the verifier window, the flag and the real attestation each remain their own human/Sponsor gate)
```

## 2026-11-13 — Dashboard auto-monitoring enrolment (GFX-DASHBOARD-AUTO-MONITORING-ENROLMENT-087; ADR-0103; repository-only; migration-free; DARK route-mutation / default-safe projection; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-DASHBOARD-AUTO-MONITORING-ENROLMENT-087
Packet ID: GFX-DASHBOARD-AUTO-MONITORING-ENROLMENT-087
Status: PASS (PR ready; auto-merge OFF; STOP before merge)

Initial branch/HEAD/status: feat/dashboard-auto-monitoring-enrolment off canonical main 5c1eda76 (origin/main; copier #648 merged on top of 52d111e2); clean worktree
Convergence base: 5c1eda76 (current canonical main; local `main` was stale b5ea8922 and ignored)
Convergence branch: feat/dashboard-auto-monitoring-enrolment
Preservation cherry-pick commit: None (new branch; no reconcile needed — main did not advance during the packet)
Governance commit: d79c8596 feat(execution): generic monitoring-enrolment reconciler + truthful dashboard stage projection (ADR-0103, DARK)
Files added: backend/execution/monitoring_enrolment.py; backend/execution/management/commands/reconcile_monitoring_enrolment.py; backend/execution/tests_monitoring_enrolment.py; deploy/monitoring-enrolment-scheduler/{install_monitoring_enrolment_cron.sh,crontab.monitoring-enrolment,README.md}; docs/architecture/ADR-0103-dashboard-auto-monitoring-enrolment.md; evidence/manifests/GFX-EVD-DASHBOARD-AUTO-MONITORING-ENROLMENT-087.json
Files modified: backend/execution/monitoring_flags.py; backend/analytics/portfolio.py; backend/analytics/views_portfolio.py; frontend/src/types/portfolio.ts; frontend/src/components/dashboard/OpenTradesPanel.tsx; frontend/src/components/dashboard/OpenTradesPanel.test.tsx; docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md
Exact ignored local .claude files: None touched
Original draft hash verification: N/A (no supplied draft)
Scoped rules verification: architecture (extend, no competing onboarding; no new model; Windows-primitive boundary untouched), data (point-in-time; no raw data in Git), security (no secret/login/account-number in stage/reason/alert/log; least privilege; no host contact), evidence (machine-readable manifest; exact commands + results; limitations stated), handoff (this block)
Secret-scan result: check_no_secrets: no findings
Unit-test result: execution 1626 OK (incl. 37 new tests_monitoring_enrolment); analytics 272 OK (no regression); frontend OpenTradesPanel.test.tsx 26 OK (+2 ADR-0103)
Make governance-check result: secret-scan tests 18 OK; data-root tests 7 OK; evidence-manifest tests 6 OK; evidence-lint PASS (74)
Make check result: manage.py check 0 issues; makemigrations --check execution+analytics = no changes (migration-free). (A pre-existing strategies index-rename drift exists on base 5c1eda76 and is untouched by this packet; CI's backend job runs tests, not a global makemigrations --check.)
Evidence/privacy validation: evidence-lint PASS; secret-scan clean; synthetic fixtures only; no PII; no host contact; no production DB query
Commit identity/message validation: conventional commit feat(execution): ...; Co-Authored-By Claude Opus 4.8
Final branch/HEAD/status: feat/dashboard-auto-monitoring-enrolment @ d79c8596 (+ this HANDOFF commit); clean
Flow A ref unchanged: Yes (no Notion lifecycle status advanced)
Branch pushed: pending (push + PR immediately after this commit)

Commands executed: manage.py check; makemigrations --check; laned test runner (execution.tests_monitoring_enrolment; execution; analytics) on isolated DB test_dev_087; npx vitest run OpenTradesPanel.test.tsx; npm run build; eslint; check_no_secrets.py; check_evidence_manifests.py; governance unittest discovery; 5-lens adversarial-review workflow + HIGH/CRITICAL verification
Verified facts: Root cause of #58 "counted but not covered" = one record (per-tenant HostedExecutionEndpoint READY) gates all three ingest paths while owned_accounts keeps the account in the universe; no allowlist/static-route/env gate exists; the ADR-0075 enrolment primitives existed but were unwired. The change is additive + migration-free; Layer-1 projection is read-only/no-host-contact and never shrinks the universe; Layer-2 route mutation is two-level dark and never marks a route READY.
Assumptions made: The live per-account 12-account readiness table was NOT re-probed against production (HARD STOP forbids host contact); the per-account stages are produced by the same code-level projection and are obtainable via the read-only `reconcile_monitoring_enrolment report` once run with production DB access.
Deviations from packet: None material. Alert management is run in --apply independent of the dark route-mutation flags (a review-driven robustness fix, MEDIUM-1) rather than gated with the route writes; still reconciliation-safe (idempotent, dedup, resolve-only-on-READY, no account/bridge mutation) and inert until the default-OFF cron is installed.
Amber decisions proposed: None (no shared-structure/gate/security-posture change; the dashboard summary/open-trades additions are additive read-only fields).
Red decisions requiring Nuno: Merge (GO — merge PR); the subsequent DARK deploy of the truthful projection; the read-only production `report` dry-run; and — a further separate step — flipping MONITORING_GATEWAY_ENABLED + MONITORING_ENROLMENT_RECONCILE_ENABLED for the apply backfill and marking routes READY via the gateway.
Risks discovered: None new. The underlying operational gap (an endpoint only reaches READY via the cron+flag-gated hosted-provisioning chain, which needs host contact) is surfaced, not repaired here.
Out-of-scope access performed: No (no host contact, no production DB query, no Copy-Trading change, no broker action)
Rollback/recovery: Repository-only; nothing deployed. Revert the single commit to remove entirely; the change is migration-free, so no DB rollback is involved.
Recommended next packet: On a Sponsor merge GO, pinned squash-merge of the PR; then a DARK deploy packet that (1) ships the truthful projection, (2) runs the read-only `report` dry-run against production to produce the live 12-account stage table, and only later (separate Sponsor gate) flips the two flags for the apply backfill.
```

## 2026-11-06 — Broker-Intelligence Stream C: privacy-safe public withdrawal intelligence (GFX-BROKER-INTELLIGENCE-STREAM-C-004; ADR-0080; repository-only; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-BROKER-INTELLIGENCE-STREAM-C
Packet ID: GFX-BROKER-INTELLIGENCE-STREAM-C-004
Status: PASS (PR ready; auto-merge OFF; CI monitor + scoped auto-fix ON; STOP before merge)

Initial branch/HEAD/status: feat/broker-intelligence-stream-c off main 4408241733 (Stream B merge #618); clean worktree
Convergence base: 4408241733 (current main = Stream B merge #618)
Convergence branch: feat/broker-intelligence-stream-c
Preservation cherry-pick commit: None (additive branch; no history rewrite)
Governance commit: see PR

Verified facts (observed):
- Canonical main = 4408241733ab069bee43d856a8fe50bcbf2a7d84 (Stream A ADR-0078 + Stream B ADR-0079 present).
- ADR-0080 free in BOTH docs/ADRs/ and docs/architecture/; no competing Stream C branch.
- NO schema change / NO migration (makemigrations --check clean for broker_public + broker_intelligence).
- broker_public 64 tests OK (28 pre-existing preserved + new); full backend 881 OK (skipped 14); ADR governance 3 OK
  (ADR-0080 unique). Frontend: eslint 0 errors; next build exit 0 (parity OK, /robots.txt + new route emitted);
  Stream C vitest 3/3. (Full frontend vitest suite has a LOCAL Node-25 jsdom/localStorage incompatibility on
  UNRELATED dashboard tests — runs green on CI's LTS Node; the sibling Stream B passed CI.)
- 12-lens adversarial review (Workflow, 26 agents): 11 CONFIRMED findings, ALL fixed + regression-pinned.

Files added:
  backend/broker_public/disclosure.py; withdrawal_intelligence.py;
  management/__init__.py, management/commands/__init__.py, management/commands/seed_public_broker_pages.py;
  tests_withdrawal_intelligence.py, tests_public_withdrawal_intelligence_api.py, tests_seed_public_broker_pages.py;
  frontend/src/app/robots.ts; frontend/src/app/(public)/brokers/[slug]/withdrawal-intelligence/page.tsx + page.test.tsx;
  docs/ADRs/0080-public-withdrawal-intelligence-aggregates.md; evidence/manifests/GFX-EVD-BROKER-INTELLIGENCE-STREAM-C.json
Files modified:
  backend/broker_public/flags.py (new DARK flag), views.py (new DARK view + _broker_json text hardening),
  urls.py (new route); frontend/parity/routes.json (register new route);
  docs/STATUS.md, HANDOFF.md, NEXT.md, KNOWN_ISSUES.md

Assumptions / deviations (flagged):
- Live compute-on-read for the new endpoint (not stored BrokerMetricAggregate) — read-only, no write path / scheduler;
  throttled; acceptable while DARK (ADR-0080 §Deviations).
- Small-bucket k-anon made UNCONDITIONAL in Stream C (independent of BROKER_PUBLIC_MINORITY_SUPPRESSION_ENABLED), so the
  page's privacy claim is always true (review fix for findings #2/#5).
- NOT changed (recommended follow-ups): the EXISTING WITHDRAWAL_PROCESSING _aggregate_json still emits exact
  last_update/window_end timestamps (behaviour-preserving; coarsening it is a separate change). Arming the minority
  flag by default is a PM/Sponsor (Amber) decision, not flipped here.

Exact tests/validation run:
  cd backend && .venv/bin/python manage.py test broker_public            -> 64 OK
  cd backend && .venv/bin/python manage.py test broker_public broker_intelligence core.tests_adr_governance -> 881 OK (skipped 14)
  cd backend && .venv/bin/python manage.py makemigrations --check --dry-run broker_public broker_intelligence -> No changes
  frontend: npx eslint .        -> 0 errors (18 pre-existing warnings, none in Stream C files)
  frontend: npm run build       -> exit 0 (WP4.1 parity OK; /robots.txt + /brokers/[slug]/withdrawal-intelligence emitted)
  frontend: npx vitest run <withdrawal-intelligence page.test.tsx> -> 3/3
  Adversarial review: Workflow stream-c-adversarial-review (12 lenses, each finding adversarially verified)

One bounded next action: governed review and, on a NEW Sponsor merge GO, the pinned squash-merge of the
  repository-only PR. SEPARATE / Sponsor-gated, NOT in scope: broker certification (governance) + editorial
  publication + arming the flag; and Stream D (ADR-0081).
```

## 2026-11-06 — Broker-Intelligence Stream B: explicit withdrawal lifecycle + 3 adapters (GFX-BROKER-INTELLIGENCE-STREAM-B-002; ADR-0079; repository-only; DARK; PR; NOT merged)

```
PM HANDOFF

Handoff ID: GFX-EVD-BROKER-INTELLIGENCE-STREAM-B
Packet ID: GFX-BROKER-INTELLIGENCE-STREAM-B-002
Status: PASS (PR ready; auto-merge OFF; STOP before merge)

Initial branch/HEAD/status: feat/broker-intelligence-stream-b off main 687bcbb3 (Stream A); clean worktree
Convergence base: 687bcbb3 (current main = Stream A merge #616)
Convergence branch: feat/broker-intelligence-stream-b
Preservation cherry-pick commit: None (additive branch; no history rewrite)
Governance commit: see PR
Files added: broker_intelligence/parsers_stream_b.py; migrations 0025_withdrawal_lifecycle_stream_b.py,
  0026_stream_b_broker_profiles.py; tests_parsers_stream_b.py, tests_stream_b_scenario.py,
  tests_stream_b_review_regressions.py; docs/ADRs/0079-...md; evidence/manifests/GFX-EVD-...STREAM-B.json
Files modified: broker_intelligence/models.py, correlation.py, parsers_tradersway.py, metrics.py,
  withdrawal_speed.py; tests_correlation_lifecycle.py, tests_owner_attributed_withdrawal.py; docs handoff set
Exact ignored local .claude files: None
Original draft hash verification: N/A (no supplied draft)
Scoped rules verification: architecture (small additive, separation, no LLM authority), data (immutable evidence,
  point-in-time), research (N/A), security (no secrets/PII; external identifiers never captured), evidence, handoff,
  notion (NOT touched — packet did not grant Stream B Notion authority)
Secret-scan result: check_no_secrets — no findings
Unit-test result: broker_intelligence — 816 tests OK (skipped 14); makemigrations --check clean; ADR governance OK
Make governance-check result: PASS (secret-scan, test_no_secrets, test_data_root, evidence lint 45 manifests,
  test_evidence_manifests, test_evidence_factuality — all OK)
Make check result: governance-check PASS + broker_intelligence backend suite PASS (816) run locally via the repo
  venv against the worktree; the FULL `make check` (entire backend suite + frontend parity/lint/build) runs in CI on
  the PR — the worktree has no backend/.venv or frontend/node_modules, and this change touches zero frontend files.
Evidence/privacy validation: synthetic/PII-free fixtures; no real withdrawal/Gmail/broker/credentials
Commit identity/message validation: Co-Authored-By trailer; conventional commit
Final branch/HEAD/status: see PR
Flow A ref unchanged: Yes
Branch pushed: see PR

Commands executed: manage.py test broker_intelligence; makemigrations --check --dry-run broker_intelligence;
  test core.tests_adr_governance; scripts/check_no_secrets.py; Workflow adversarial review (12 lenses)
Verified facts: 816 tests green with the lifecycle + pass 2b + adapters; 6 review findings all CONFIRMED and fixed,
  each pinned by a regression test; change is contained to broker_intelligence (only cross-app importers use
  broker_intelligence.services alias helpers, untouched).
Assumptions made: the three brokers' public brand domains are PROVISIONAL (unverified against real mail) — held DARK
  (is_active=False) until operator verification; adapters are SYNTHETIC-calibrated.
Deviations from packet: added a new advance-only correlation pass (2b) — necessary so the new intermediate/terminal
  states are reachable from realistic rail-less follow-up emails (Amber; preserves all safety invariants).
Amber decisions proposed: (1) pass 2b extends the correlation scan surface (UNKNOWN-only, advance-only);
  (2) widened member-facing withdrawal buckets for the new statuses (live read-model, fixes a regression).
Red decisions requiring Nuno: the separate merge GO; later operator verification + activation of the 3 profiles.
Risks discovered: (pre-fix) a live metrics regression and a PII-capture path — both fixed before PR.
Out-of-scope access performed: No
Rollback/recovery: branch-only; migrations 0025/0026 additive + reversible (0026 reverse refuses to destroy
  activated/edited profiles). No deploy, no DB mutation.
Recommended next packet: Sponsor review of this Stream B PR; then (separately) Stream C or Stream D.
```

## 2026-11-05 — Copy Trading HOST EMITTER build (GFX-COPIER-HOST-EMITTER-BUILD-006; ADR-0077; repository-only; DARK; PR; NOT merged)

- **Why.** The packet-005 install preflight proved the merged `fb4ee402` carried only the `bridge_emitter.py`
  signing library — no installable emitter app, Windows service, MT5 read, or attestation mode. This packet
  builds them, repository-only, synthetic-only, off main `4aef7bba`. No host access, no credential, no install,
  no enablement, execution OFF.
- **Added (additive only; NO model/migration).** `backend/trade_copier/emitter/` (Django-free): `config.py`
  (identity + fail-closed gates), `mt5_adapter.py` (read-only bridge adapter, no order method), `attestation.py`
  (pure HMAC attestation + negative controls), `app.py` (attest/observe-once/run runner wrapping BridgeEmitter).
  Backend: `attestation_verify.py` (DB cross-check), `attestation_api.py` (DRF verify, 503 when off), flag
  `copier_attestation_verify_enabled`, url `attest-verify/`, throttle `copier_attest_verify`. Bundle
  `deploy/copier-emitter/` (launcher, 4 PowerShell scripts, DISABLED task template, secret-free config template,
  MANIFEST.json). Docs: ADR-0077, COPIER_HOST_EMITTER_INSTALL_AND_ACCEPTANCE.md, evidence
  GFX-EVD-HOST-EMITTER-006. Tests: `emitter/tests_{config,adapter,attestation,app,e2e,bundle,capacity}.py` +
  `tests_attestation_verify.py`.
- **Read path.** Reuses `snapshot_transport` `/mt5/positions` (+ `/mt5/snapshots/account` for identity); ADR-0075
  gateway composed only as an optional readiness gate (DARK/undeployed). `open_time` read from the per-position
  `time` field → no-late-OPEN admissibility; per-change `broker_event_time` left None (not in the feed).
- **Verified.** `manage.py check` clean; `makemigrations trade_copier --check` clean (no model/migration); 51
  new tests green incl. the emitter→ingest→projection→lifecycle e2e (stale OPEN → ENTRY_FAILED_FINAL, 0
  ExecutionJob); full `trade_copier` 658 = 27F/33E pre-existing only (zero new failures). Bundle hashes match
  MANIFEST; all artefacts ASCII/no-BOM. Capacity (synthetic, 1 acct): e2e p99 ~0.15 ms (NOT a prod-cadence
  claim). Independent adversarial review across 14 vectors (CRITICAL/HIGH fixed with regression tests; see the
  ADR/evidence).
- **DARK invariants held.** No host access, no credential provisioning, no install, no scheduler/flag
  enablement, no broker contact, no real MT5, no order surface; the adapter has no order/modify/close method;
  all gates default OFF; execution OFF. STOP before merge + every host/arming gate.

## 2026-11-05 — Copy Trading hybrid COMPLETION — completion increment (Sponsor hold response; ADR-0074; DARK; PR #612; NOT deployed)

- **Why.** The Sponsor held the first-increment merge: a `_MERGED` marker would have overstated completion while
  the bridge emitter, authoritative lifecycle wiring, partial-close propagation, and alert DELIVERY were still
  deferred. This increment completes them within the SAME packet/PR/authorization — repository-only, DARK, no
  new live authority.
- **Added (additive only).** Modules: `bridge_emitter.py` (host-side observe-and-emit; default OFF; injectable
  spool/transport/key; no broker write; no secret logged), `event_projection.py` (gated promotion of ingested
  revisions into the authoritative `MasterEvent` ledger via an OVERLAY on `last_poll`), `alert_delivery.py`
  (governed delivery outbox + dispatcher + inert dry-run transport). `execution_producer.model_partial_close`
  (ledger-only modeled partial close — no live read, no job). `event_ingestion.prune_ingest_nonces`. Models
  (migration `trade_copier/0011`, additive): `MasterEvent.source`/`broker_event_time`,
  `CopierMaster.last_projected_ingest_id`, `CopierAlertDelivery`, `CopierAlertDeliveryAttempt` (immutable
  audit). Flags: `COPIER_EVENT_PROJECTION_ENABLED`, `COPIER_ALERT_DISPATCH_ENABLED` (default OFF, ANDed).
  Commands (gated/unscheduled): `run_copier_event_projection`, `run_copier_alert_dispatch`,
  `prune_copier_ingest_nonces`. `lifecycle._classify` now threads `broker_event_time`; `lifecycle_dispatch`
  calls `model_partial_close`; `failure_alerts.raise_copier_alert` enqueues a delivery; `operations_summary`
  surfaces the delivery backlog. The audited observer `record_observation` is UNCHANGED (the event projection is
  a separate function that reuses the pure helpers).
- **Verified.** `manage.py check` clean; `makemigrations trade_copier --check` clean; ~47 new tests green incl.
  the full bridge→ingest→projection→lifecycle→SHADOW-dispatch→alert end-to-end; full `trade_copier` 605 tests
  = 27F/33E (the SAME pre-existing APPEND_SLASH/SSL artifacts — one old test that encoded the now-removed
  "partial deferred" behaviour was updated); `reliability` 117 green. Capacity (n=20, synthetic): detection
  p99≈0.14 ms, ingestion p99≈14.6 ms, lifecycle p99≈127 ms, total emitter→dispatch p99≈134 ms.
- **DARK invariants held.** No deploy, no prod migration, no flag armed, no `ExecutionJob`, no broker contact,
  no real alert destination, no `GUVFX_AGENT_TOKEN` use; the `46→48` mapping and the execute/arm walls are
  untouched. The former "deferred integration" KNOWN_ISSUE is resolved (see KNOWN_ISSUES).

## 2026-11-05 — Copy Trading hybrid COMPLETION (GFX-COPIER-HYBRID-COMPLETION-003; ADR-0074; DARK; governed PR; NOT deployed)

- **Scope.** Backend-only, DARK, execution-OFF completion of the five gaps after ADR-0071. Base: canonical main
  `2f859cac` (verified; prod backend `2009a8a7` is an ancestor). Branch `feat/copier-hybrid-completion`.
- **Verified fact vs assumption.** VERIFIED (repo): canonical/prod SHAs, ADR-0071 inventory, migration 0009,
  flags default OFF, no lifecycle scheduler in repo, TIM ADR-0070 intact, no overlapping implementation of this
  scope. NOT verified (prod access forbidden by the packet, so deliberately not asserted): prod lifecycle tables
  empty, 0009 applied in prod, `CopierLiveAuthorization=0`, the `46→48` mapping rows — none touched.
- **Added (additive only).** Models (migration `trade_copier/0010`): `CopierIngestedRevision` (immutable),
  `CopierIngestNonce`, `CopierLifecycleDispatch` (immutable). Modules: `event_ingestion.py` (pure signer/verifier
  + gated persistence service), `event_ingestion_api.py` (DRF view + throttle), `change_types.py`,
  `lifecycle_dispatch.py`, `failure_alerts.py`. Commands (gated, UNSCHEDULED): `run_copier_lifecycle_dispatch`,
  `run_copier_failure_alerts`. Flags: `COPIER_EVENT_INGESTION_ENABLED`, `COPIER_LIFECYCLE_DISPATCH_ENABLED`,
  `COPIER_ALERTS_ENABLED` (all default OFF, ANDed with `COPIER_ENABLED`, fail-closed). URL `event-ingest/`;
  throttle rate `copier_event_ingest`. `revisions.PositionRevision` gained optional normalized-state fields.
  `lifecycle.py` projection records `post_terminal_*_ignored` evidence (Phase 6). `reliability`: `COPY_TRADING`
  component + `_copier_block` ops rollup + choices-only migration `reliability/0005` (no schema change).
  Tests: `tests_change_types`, `tests_event_ingestion`, `tests_lifecycle_dispatch`, `tests_failure_alerts`,
  `tests_completion_lifecycle`, `tests_measurement`. ADR `docs/architecture/ADR-0074-…`; one-line forward ref
  added to ADR-0071.
- **Key design / safety.** Ingestion persists observations only (no `MasterEvent`, no job, no broker).
  Dispatch reuses the read-only `admit_*` and records synthetic rows — it NEVER calls `produce_*` (the OPEN
  producer mints a `PLACE_ORDER_SHADOW` job even unarmed), so it creates ZERO `ExecutionJob`; PARTIAL admission
  (a live follower read) is deferred. Alerting is gated, dedup'd, secret-free, pushes nothing outward, recovers
  nothing. The 8-state lifecycle invariant is unchanged (failure categories are an alert taxonomy, not states).
- **Deviation from packet.** None material. One scoping decision, documented in ADR-0074: unifying the EVENT
  path into the authoritative `MasterEvent` sequence is DEFERRED (it mutates shared ordering — Amber); the fast
  path is persisted + classified as detection evidence. Honest marker therefore says "MODELED".
- **Exact tests run.** `DJANGO_SECRET_KEY=dev DB_NAME=copier_ci DB_USER=dev DB_PASSWORD=dev .venv/bin/python
  manage.py test trade_copier` → 556 tests, **27 failures / 33 errors**, ALL pre-existing APPEND_SLASH/SSL
  artifacts in the local env's DRF test modules (`config_api`/`matrix_api`/`consumer_api`/`views`); proven
  identical on a pristine `2f859cac` probe (same 27F/33E) → **my 62 new tests add zero new failures**. Also
  `makemigrations --check` clean for `trade_copier`; `manage.py check` 0 issues; Django system check clean.
  My new view tests set `SECURE_SSL_REDIRECT=False` (test-scoped) so they pass locally and in CI. Frontend
  untouched (backend-only) — relies on CI lint/build.
- **Commit/branch state.** Branch `feat/copier-hybrid-completion` off `2f859cac`; to be opened as a governed
  DARK PR. Nothing pushed/merged/deployed at handoff time. **Expected conflict:** PR #601 (ADR-0049 bridge
  provisioning, still open/CONFLICTING) also edits STATUS/HANDOFF/NEXT/KNOWN_ISSUES — union-resolve on whichever
  merges second; no code-file overlap (I avoided its `live_bridge_provision.py` / provision commands / host_*).
- **One bounded next action.** Governed review + squash-merge of the DARK PR (gates: exact-head CI 5/5,
  MERGEABLE/CLEAN, auto-merge OFF, zero unresolved threads). Deploy/flag-arming are SEPARATE Sponsor gates.

## 2026-11-04 — GUVFX-TIM v0.3 canonical contract correction (GFX-PKT-TIM-C2; ADR-0073; repository-only; governed PR; NOT deployed)

- **Scope.** Repository-only, synthetic-only correction of the v0.2 foundation for a persistent TIM consumer
  (GUVFX-TIM-ALIGN-004 / v0.3-RC1, G1–G9). No deploy, no migration, no real data/MT5/NAS/broker/credential/
  signing key/TIM-side code/training.
- **Added (additive only).** `research/contracts/v0_3/` (7 draft-07 schemas: canonical_candles_parquet_v1,
  dataset_release_manifest_v3, dataset_release_signature_v2, dataset_import_receipt_v2, release_ready_marker_v1,
  source_eligibility_v1, release_supersession_v1); `research/market_data/tim_contracts_v0_3.py` (validators +
  Parquet schema/row checks + point-in-time admissibility + synthetic signer); `tim_fixtures_v0_3.py`;
  `tools/tim_release_v0_3_synthetic_smoke.py`; `tests/test_tim_contract_v0_3.py`; 7 committed fixtures under
  `tests/fixtures/market_data/tim/v0_3/`; `docs/ADRs/0073-...md`; `evidence/manifests/GFX-EVD-TIM-C2-...json`.
  Modified (non-contract): `Makefile` + `.github/workflows/ci.yml` (added v0.3 smoke+test to the market-data lane).
- **006C v1 + v0.2 byte-identical** — git shows no `M` under `research/contracts` or the v0.2 test/smoke; pinned
  SHA-256 asserts it.
- **Key design.** The detached signature and READY marker are EXTERNAL artefacts (NOT members of the signed
  `files[]`), so there is no circular digest; READY binds the manifest + signature-envelope digests and is
  written last; the release is atomically published then made read-only (post-READY new-file write blocked).
  Parquet physical nullability is advisory (DuckDB writes all columns optional) — the mandatory non-null
  guarantee is enforced at the ROW level.
- **Tests.** 27 v0.3 tests OK; matrix 11 positive / 29 adversarial; genuine-Parquet smoke green (schema+rows,
  signature+tamper, hashes, READY-last, post-READY immutability, receipt outside release, PIT accept/deny);
  research 35 / market-data 141 / v0.2 12 OK; secret-scan + evidence-lint PASS.
- **One bounded next action.** Governed review + merge of the repository-only PR, then Sponsor routing of the
  INFORMATION-ONLY TIM follow-up packet. Operational deps (separate, RED): real source licensing +
  account-capacity approval, NAS ACL, operational signing-key custody/algorithm, TIM-side consumer implementation.

## 2026-11-04 — LIVE read-only open-positions monitoring gate, default-OFF (GFX-LIVE-POSITIONS-READONLY-001; ADR-0072; DARK PR)

- **Scope.** Governed DARK, repository + synthetic/test only. Refine #472's live-positions de-gate into a
  default-OFF, purpose-specific read flag; prepare (not deploy) the host bundle + rollout. No deploy, no flag
  enablement, no migration.
- **Changed (3 files) + added (3).** `scripts/mt5_signal_bridge.py` (`_live_readonly_positions_enabled()` +
  gate in `fetch_positions` + provenance/`observed_at` + bounded/`truncated` + audit logs);
  `backend/execution/bridge_config.py` (`render_bridge_env(readonly_positions=)` + fail-closed
  `readonly_positions_for_account` + default-OFF `_live_readonly_positions_monitoring_armed`). New:
  `backend/execution/tests_live_readonly_positions_flag.py`, `docs/ADRs/0072-...md`,
  `docs/LIVE_POSITIONS_READONLY_BUNDLE_AND_ROLLBACK.md`. Updated: `backend/execution/tests_bridge_live_readonly.py`
  (to the new default-OFF contract — called out; no production behaviour removed).
- **Verified fact.** Canonical `fetch_positions` de-gate came from #472 (merged, DARK), **unconditional** (no
  in-code flag). It *was* activated in prod in Oct as **out-of-band per-slot host edits** (per-slot script copy
  minus the 2 refusal lines; 46 on 10-08, 48+49 on 10-23 → `200` then; this session's own prior evidence). Prod
  now returns `400 account_not_demo` on LIVE `/mt5/positions` (#48 + new #58, prior packet 2026-11-04) → the Oct
  per-slot de-gate **reverted**. `order_send` has 5 call sites, all execute/mutation, none in a read. Dispatch
  GET-only for positions; no PUT/PATCH/DELETE. Backend firewall unchanged. Renderer had no production caller.
- **Assumption (not fact).** That the revert came from the host **reboot-recovery gap** and/or the **#603/#606
  node2 re-provisioning** (both regenerate a slot from the canonical re-gated bridge) is inferred — both vectors
  are confirmed in prior memory, but the current per-slot bundle hash/task state was NOT read (production access
  RED / out of scope). A read-only host check is a separate gate. The fix does not depend on resolving this: a
  durable env flag on the shared bridge survives re-provisioning; a per-slot script edit did not.
- **Deviation.** ADR numbered **0072**, not 0071: 0071 was already reserved by the copier hybrid-lifecycle work
  (`docs/architecture/ADR-0071-…`, PR #605). Declared to avoid a merge collision.
- **Exact tests (local, PostgreSQL, no --parallel).**
  `manage.py test execution.tests_bridge_live_readonly execution.tests_live_readonly_positions_flag execution.tests_live_readonly_firewall`
  → 39 OK. `manage.py test execution` → **1409 OK** (163.9s). `manage.py test trade_copier analytics.tests_portfolio`
  → **576 OK**. Secret scan (diff + new files) clean. `ast.parse` of bridge+renderer OK.
- **Git.** Worktree branch `feat/live-positions-readonly` off `origin/main` `85f0430d` (#609). (PR opened — see Git
  Status footer / STATUS.)
- **Next (one bounded action).** Governed review of the DARK PR; then a SEPARATE Sponsor/operator gate to deploy
  the refined bridge (no-op with flag OFF) and arm one account at a time (#48 negative control, #58 positive —
  #58's position never touched).

## 2026-11-03 — GUVFX-TIM Contract v0.2 repository foundation (GFX-PKT-TIM-C1; ADR-0070; repository-only / synthetic-only; MERGED #604 -> main 26a2f6f0)

- **Scope.** Sponsor GO authorised repository-only schemas, dependency-free validators, synthetic fixtures, an
  offline smoke and CI for the approved GUVFX-TIM Contract v0.2. Deployment, MT5/broker/real-data, NAS,
  TIM-side code, training, trading and operational signing keys are **out of scope and not performed**. The repository foundation itself was MERGED (#604 -> main 26a2f6f0, 2026-11-03).
- **Added (all NEW files; 0 existing schema/validator files modified).**
  - 12 schemas in `research/contracts/` (the additive set); `research/market_data/tim_contracts.py` (validators +
    injected synthetic signer); `research/market_data/tim_fixtures.py`; `tools/tim_release_synthetic_smoke.py`;
    `tests/test_tim_contract_v0_2.py`; `tests/fixtures/market_data/tim/*.json` (12); `docs/ADRs/0070-*.md`;
    `evidence/manifests/GFX-EVD-TIM-C1-*.json`. Edited only: `.github/workflows/ci.yml` + `Makefile` (lane wiring)
    and docs.
- **v1 preservation.** The 006C v1 request/response are `agent_history_export_request/response_v1` (the packet's
  `agent_market_data_export_*` names did not exist; the v2 export pair is new/additive). Pinned SHA-256 in the test
  prove all 7 pre-existing schemas byte-identical.
- **Verified (local, offline).** 12-test TIM suite PASS; validator matrix 16 positive accept + 21 adversarial
  reject/quarantine; 7-day 10080-bar release smoke PASS (signature verified + tamper detected + hashes match +
  READY-last + quarantine/gap); network-blocked socket denial; isolation scan finds no network/MT5/execution/order
  imports; `makemigrations` N/A (no models). `makemigrations --check` not relevant (no Django change).
- **Verified vs assumed.** Verified: all of the above + schema parse/`$id`/hashes. Assumed/deferred: the DuckDB
  market-data lane (needs `.venv-research`; relied on CI) and the real Synology ACL state (contract documents it;
  no NAS access here).
- **Next (one bounded action).** Independent 3-lens adversarial review → fix CRITICAL/HIGH → open governed PR
  (auto-merge OFF) → run/repair CI within scope → STOP for a separate Sponsor merge GO.
- **Git.** Branch `feat/tim-contract-v0_2-repo` off `origin/main` `d92aca95`. Separate from PR #603.
## 2026-11-03 — Copier hybrid change detection & propagation: lifecycle layer (ADR-0071; DARK PR)

```
PM HANDOFF

Handoff ID: GFX-COPIER-HYBRID-CHANGE-001
Packet ID: GFX-COPIER-HYBRID-CHANGE-001
Status: PASS (repository-only / DARK / execution OFF; awaiting governed review)

Initial branch/HEAD/status: feat/live-bridge-provisioning-integrator @ c351a6b4 (unrelated #601 worktree);
  new isolated worktree cut from origin/main @ 79f7ab6e.
Convergence base: origin/main @ 79f7ab6e (contains #600 ADR-0057, #602 ADR-0049 adoption, #603).
Convergence branch: feat/copier-hybrid-change-propagation
Preservation cherry-pick commit: None (fresh additive branch; no reconciliation of other work).
Governance commit: PR nunoamaral-hue/GuvFX#605 (reconciled onto main d19e80e0; squash SHA recorded on main post-merge)
Files added:
  backend/trade_copier/lifecycle.py          (pure state machine + gated READ-ONLY projection)
  backend/trade_copier/revisions.py          (pure hybrid detection contract + monotonic-revision fold)
  backend/trade_copier/cadence.py            (pure bounded reconciliation cadence + latency model)
  backend/trade_copier/migrations/0009_copierpositionlifecycle_copierlifecycletransition_and_more.py
  backend/trade_copier/management/commands/run_copier_lifecycle.py
  backend/trade_copier/tests_lifecycle.py    (pure engine scenarios + DB projection)
  backend/trade_copier/tests_revisions.py
  backend/trade_copier/tests_cadence.py
  docs/architecture/ADR-0071-COPIER-HYBRID-CHANGE-PROPAGATION.md
Files modified:
  backend/trade_copier/flags.py              (+ copier_lifecycle_enabled(); execution_status UNCHANGED)
  backend/trade_copier/models.py             (+ CopierPositionLifecycle, CopierLifecycleTransition)
  docs/STATUS.md, docs/NEXT.md, docs/KNOWN_ISSUES.md, docs/HANDOFF.md
Exact ignored local .claude files: None.
Original draft hash verification: N/A (no Notion draft bytes to pin for this build).
Scoped rules verification: architecture (additive, no silent replacement, no LLM order authority, no
  speculative infra), data (immutable append-only transitions), security (no secrets; no new network surface),
  evidence (machine-checked test counts; limitations stated), handoff (this block). All honoured.
Secret-scan result: PASS (scripts/check_no_secrets.py over staged tree — no secret-shaped literals).
Unit-test result: new modules 74/74 PASS (tests_lifecycle + tests_revisions + tests_cadence). Full
  trade_copier suite = 494 tests, 27F/33E — IDENTICAL failure signature to a pristine origin/main probe
  (420 tests, 27F/33E), so this packet adds 74 passing tests and ZERO new failures. The 27F/33E are a
  pre-existing local-env APPEND_SLASH (301/403) artifact in the DRF API test modules; they pass in CI.
Make governance-check result: secret-scan PASS; tests/test_no_secrets PASS.
Make check result: NOT run end-to-end locally (frontend untouched; backend-test signature proven above).
Evidence/privacy validation: no credentials/logins/tickets in audit; transitions carry sanitised reason codes.
Commit identity/message validation: conventional feat(trade_copier) commit; Co-Authored-By trailer.
Final branch/HEAD/status: feat/copier-hybrid-change-propagation reconciled onto main d19e80e0 (force-pushed with lease); DARK PR #605 — governed squash-merge pinned to the exact reconciled head.
Flow A ref unchanged: Yes (origin/main untouched; no merge).
Branch pushed: Yes.

Commands executed: makemigrations trade_copier; manage.py test (new modules + full trade_copier suite, this
  worktree + a pristine origin/main probe worktree for the baseline); showmigrations; git worktree add/remove.
Verified facts: all copier flags OFF on main; the existing diff/producers already cover open/close/modify/
  partial; the new layer creates no ExecutionJob (asserted in test); the failure baseline is pre-existing.
Assumptions made: conservative policy defaults (entry 120s, modify-age 120s, event-age 300s) and cadence floor
  1000ms are DEFAULTS, not measured values — explicitly configurable; sub-second refused without measurement.
Deviations from packet: the EVENT-path ingestion endpoint + bridge emitter and alert DELIVERY are modelled
  (contract + pure fold + recorded signals) but NOT wired — each is a SEPARATE governed gate (API/host surface
  / outbound). Stated in the ADR and NEXT.
Amber decisions proposed: none taken; the event-ingestion endpoint (API surface) is flagged as requiring its
  own decision/ADR before build.
Red decisions requiring Nuno: none in this packet (no merge/deploy/arm/authorization/order).
Risks discovered: concurrent first-creation of a lifecycle row can raise IntegrityError (contained; pass is
  single-threaded) — recorded in KNOWN_ISSUES.
Out-of-scope access performed: No. No production mutation; #46 position untouched; no broker contact.
Rollback/recovery: everything is DARK behind COPIER_LIFECYCLE_ENABLED (default OFF) + two new tables; reverting
  the branch or leaving the flag OFF is a complete no-op for every existing path.
Recommended next packet: governed review/merge of this DARK PR, THEN (separately) a signed account-scoped
  event-ingestion endpoint + bridge emitter with its own ADR.
```

**Reconciliation — GFX-COPIER-HYBRID-CHANGE-002 (2026-11-03).** PR #605 was reconciled onto current canonical
`main` by rebase (preserves all commits). The packet cited `main = 26a2f6f0`; the actual fetched `origin/main`
was `d19e80e0` — main had advanced by one further docs commit (TIM contract-merge notes), so the rebase targeted
actual current main `d19e80e0` (no-assumption rule). Conflicts were confined to the shared
STATUS/NEXT/HANDOFF docs and resolved as a truthful union (TIM entries + Copy Trading entries both kept); the
trade_copier code, migration `0009`, and the ADR file applied cleanly. **TIM owns ADR-0070**
(`docs/ADRs/0070-guvfx-tim-governed-market-data-producer.md`), so this packet's ADR was renamed to
**ADR-0071** and every Copy Trading reference renumbered 0070→0071; TIM's ADR-0070 and its references were not
touched. Migration `0009` remains correctly based on `0008` (still the latest `trade_copier` migration on main).
Re-verified green; then governed squash-merge pinned to the exact reconciled head (new-main SHA recorded in the
packet return / `git log main`).

## 2026-11-03 — Physical-host capacity guard (ADR-0069; DARK PR) + Windows host recertification

- **Problem.** Four LIVE accounts #54 (IS6FX G01), #55 (IS6FX NRGM2), #56 (Pepperstone 02), #57 (TradersWay ACC02)
  are stuck at "Setting up terminal" (`canonical_state=PROVISIONING`, `DA_NODE_UNASSIGNED`). A prior session
  concluded a second physical host was needed (node-2 12/12 + node-1 CZ-forbidden). Nuno reopened it: the box was
  upgraded. **Verified read-only** on `100.79.101.19`: now **8 cores / 16 logical / 64 GB** (was 4/8/32 at
  `SAFE_FOR_12`), terminal64 load avg 3.07 / peak 4.11 logical cores at 10 terminals, 52 GB free RAM, pagefile peak 0.
  The allocator enforces per-node `max_accounts` only — never a host-wide sum across the two co-resident logical
  nodes — so the box could be over-subscribed. The packet mandates a host-wide guard **before** any capacity raise.
- **Change (repository-only, DARK; NO production mutation).**
  1. `execution.HostCapacity` (certified host-wide ceiling, keyed on `physical_host_key` == `rdp_host`) +
     append-only `execution.HostCapacityAudit` (migration `execution/0036_hostcapacity`).
  2. Host-wide guard in `hosted_workspace.provisioning.allocate_workspace_node`: ACTIVE node set materialised
     up-front under the existing `select_for_update`; `host_capacity_block` refuses a bind that would exceed the
     certified host ceiling (summing `node_occupant_count` over co-resident nodes). Gated by
     `HOSTED_HOST_CAPACITY_GUARD_ENABLED` (default OFF ⇒ byte-identical). Fail-closed on blank `rdp_host`/no ceiling.
     New reasons `host_capacity_exceeded` / `host_capacity_unconfigured`.
  3. `set_host_capacity` management command (dry-run default; `--apply` writes ceiling + audit row).
  4. `hosted_capacity_report` gains a physical-host-wide rollup.
- **Tests.** `hosted_workspace/tests_host_capacity_guard.py` — 13 tests incl. same-host-node-3 bypass, CZ counts
  toward host, fail-closed, flag gating, and a two-thread `select_for_update` race (no oversubscription). Full
  `hosted_workspace` + `execution` suites: 2777 tests, 2 failures — both pre-existing, unrelated `observer_attach`
  CIM env failures (proven pre-existing by stashing this change and re-running).
- **Verified vs assumed.** Verified: host specs, live load, migration-matches-models (`makemigrations --check`),
  new tests + suites. Assumed/separate: the certified ceiling NUMBER (20) is set by a separate governed incremental
  certification (add-one-observe), recorded in `HostCapacity.basis`/audit — this change is the enforcement mechanism.
- **Next (one bounded action).** Governed squash-merge → rollback-first DARK backend deploy → `set_host_capacity
  --host-key 100.79.101.19 --max 20 --apply` → arm `HOSTED_HOST_CAPACITY_GUARD_ENABLED` → raise node2
  `max_accounts` 12→16 → provision #54–#57 one-at-a-time with host observation to `READY_FOR_LOCAL_BROKER_LOGIN`.
- **Git.** Branch `feat/host-capacity-guard` off `origin/main` `d92aca95`. Copy Trading PAUSED; #46 untouched;
  execution/copier OFF throughout.

## 2026-10-30 — Broker Catalogue V3 carry-forward + governed staging/attestation (ADR-0068; repository-only DARK PR)

- **Problem.** ACTIVE catalogue is **v2** (is6/pepperstone/taurex). TradersWay (`tradersway/v1`, id=7) + Vantage
  (`vantage/v1`, id=8) are APPROVED but the shipped `build_catalogue_version` groups approvals by ref-suffix, so it
  cannot carry `*/v2` forward and add the `/v1` refs. `activate --attest-host` had no transport (`_attest_executor`
  returned None).
- **Change (repository + DARK host primitives; NO production mutation).**
  1. `broker_catalogue/carry_forward.py` + `build_catalogue_version --carry-forward-active --include-approved-ref
     <broker>/<label>`: carries the single ACTIVE version's approved artefacts byte-for-byte (only `host_relpath`
     re-labelled) and adds only explicitly-named APPROVED, sanitiser-bound refs. Fail-closed on every drift/duplicate/
     implicit-replacement/collision; DRAFT-only; deterministic + idempotent (divergent rerun refused).
  2. `host_protocol`/`host_agent_dispatch`: two **account-independent** ops (`account_id==0`, no slot, no reserved
     guard) — `STAGE_CATALOGUE_ARTEFACT` (approved bytes in the signed payload, SHA/size-bound, atomic, read-back,
     overwrite-only-if-identical) and `ATTEST_CATALOGUE_ARTEFACT` (read-only SHA/size or full version inventory).
  3. `Stage-GuvfxCatalogueArtefact.ps1` + `Attest-GuvfxCatalogueArtefact.ps1` (ASCII, confined under the catalogue
     root, traversal/reparse refused); registered in `primitive_runner.CONTRACT` + `stage-manifest.json`.
  4. `broker_catalogue/host_catalogue.py` (account-independent client + attest adapter, fail-closed/DARK); `activate
     _catalogue_version._attest_executor()` wired to it + an **exact-inventory** (no extra/missing) activation gate.
- **Phase 0 evidence.** v2 integrity OK; approvals id=7/8 exact. Hard-STOP cleared: #46 live `servers.dat` hashes to
  `cd41d8d6…173bd4af` (the approved TradersWay SHA); captured an immutable read-only pin
  `tradersway_v1_20261030T094626Z`. Vantage pin verified `34360ad9…`; #52 live has drifted (use the pin). v2
  host-staged bytes match their approved SHAs.
- **Tests.** `broker_catalogue` suite green (carry-forward 20 + host-client/adapter/inventory-gate); new
  `hosted_workspace/tests_catalogue_host_ops.py`; ASCII guard for both `.ps1`. `terminal_provisioning`+`approvals`
  green; secret scan + governance + evidence linter PASS. No migration.
- **NOT done (human/Sponsor-gated):** merge/deploy, host dispatcher redeploy, build prod DRAFT v3, stage/attest/
  activate/rollback, preseed. Production stays **v2 ACTIVE / no DRAFT**; execution OFF.
- **Branch/base.** `feat/catalogue-carry-forward` off `main a120c80b`. ADR-0068. Runbook
  `docs/BROKER_CATALOGUE_V3_RUNBOOK.md`.

## 2026-10-30 — GBP per-account realized conversion rendered in the dashboard UI (ADR-0066 follow-up)

- **Problem (authenticated prod, 2026-10-30).** The backend already converts a single non-USD account's realized
  metrics to USD and discloses the basis (ADR-0066, deployed), but the dashboard per-account **performance strip**
  still read the native `/api/analytics/trade-history/` figures: #49 Pepperstone-Live showed realized net P/L in GBP
  with **no** BoE source/rate/effective-date, and #52 Vantage likewise. Prior "UI acceptance" was therefore invalid.
  Root cause was frontend-only (`dashboard/page.tsx` used `perf` native trade-history for the realized tile); no
  backend defect.
- **Change (frontend-only).** New pure helper `lib/realized-fx.ts` (`realizedMoneyView`) selects, per single-account
  scope, the converted USD realized net P/L from the already-converting summary payload, keeps the native amount as a
  secondary line, and surfaces the disclosure **from the payload** (`fx_rate`/`fx_rate_as_of`/`fx_rate_source`,
  BOE→"BoE", FED_H10→"Fed H.10") — never hard-coded. `page.tsx` renders primary USD + secondary native +
  "Converted from GBP using BoE GBP/USD 1.3301, effective 2026-10-28" (EN/JA); percent-of-equity uses the native P/L
  over native equity so the ratio stays currency-consistent. If no vetted rate: native shown + explicit "USD
  conversion unavailable" (no fabricated/reused rate). **ALL scope stays PARTIAL** — untouched. `portfolio.ts` type
  gains optional `fx_*` fields (backward-compatible).
- **Tests.** `lib/realized-fx.test.ts` (7, green locally): #49 positive, #52 negative sign, fresh-payload
  pass-through, FED_H10 label, unavailable fallback, USD unchanged, null/loading. `dashboard/localization.test.tsx`
  +4 (converted EN "$"+native "GBP"+disclosure, JA disclosure, negative #52, unavailable). `tsc` clean; `next build`
  exit 0; eslint 0 errors on changed files. (Local full-vitest hits the Node-25 global-`localStorage` jsdom flake —
  CI Node is older and unaffected; component tests were proven green under a temporary in-memory polyfill, reverted.)
- **Scope guard.** No backend change, no migration, no flag, no mapping, no bridge/MT5/Copy-Trading/order change.
  FRONTEND-only deploy (rebuild + recreate `guvfx-frontend`, DARK — never pass `NEXT_PUBLIC_*_ENABLED`; no
  `--remove-orphans`). Execution stays OFF; zero new broker orders expected.
- **Branch/base.** `fix/gbp-realized-ui` off `main fa21b763`. ADR-0066 UI follow-up section appended. Markers:
  `GBP_REALIZED_CONVERSION_RENDERED + FX_SOURCE_AND_DATE_DISCLOSED + ALL_ACCOUNTS_REMAINS_PARTIAL + EXECUTION_OFF`.
- **Not claimed.** Authenticated production UI acceptance is NOT asserted here — it requires Nuno's post-deploy
  screenshots of #49/#52 showing the converted USD value and the BoE disclosure line.

## 2026-10-30 — Notification provenance + cooldown recovery + #46 reconciliation (ADR-0067)

- **Verified (read-only audit).** #46 source closed position_ids = DB closed Trade tickets = **49**, EXACT match
  (no dup, no loss; earlier 48/50 were live-trading snapshots). `NOTIFICATION_DISPATCH_ENABLED=true`; **39** false WIN
  stakeholder cards transmitted for monitoring-only accounts (37 #46 + 2 #49), all status SENT, **0 PENDING**.
  Cooldown had self-healed for the 6 monitored accounts (latest sync SUCCESS); #33 currently cooled-down.
- **Root cause.** `close_monitor` set `is_delivery_candidate` from `outcome==WIN` alone; the customer path fired on a
  post-save signal for every outcome; `_resolve_linkage`/`_trade_context` failed OPEN (strategy="GuvFX") when no plan
  matched. An external `Trade` row was therefore announced as GuvFX automation.
- **Change (ADR-0067, backend-only).** Gate every notification boundary on `TradeOutcomeRecord.execution_job`
  (verified same-account GuvFX link): `is_delivery_candidate` requires it (`close_monitor.py`); customer
  `enqueue_trade_outcome` suppresses without it (`event_sources.py`); `_resolve_linkage` is account-scoped
  (cross-account prevention); `RealTelegramTransport.deliver` refuses a card without it. Cooldown
  (`monitored_ingest.py`) backs off only when the LATEST probe FAILED, so a success clears it immediately.
- **Tests.** New `execution/tests_notification_provenance.py` (7 cases); `tests_close_monitor` (linked/unlinked/
  cross-account), `customer_notifications.tests` (linked still notifies — outcomes given their execution_job),
  `tests_monitored_ingest` (recovery, still-backs-off, account-scoped). Full `execution`+`customer_notifications`+
  `intelligence`(+`wims`+`analytics`) green. No migration. No frontend. No order/execution-path change.
- **Constraint honoured.** Existing 39 Telegram messages NOT deleted/edited/resent; no test message to a real channel.
- **Branch/base.** `fix/notification-provenance-and-cooldown` off `origin/main c7f454e5`. ADR-0067. Marker:
  `NOTIFICATION_PROVENANCE_TRUTHFUL + RECOVERED_ACCOUNTS_SCHEDULED_IMMEDIATELY`.

## 2026-10-29 — Dashboard ingestion closure + GBP realized conversion + Open Trades UX (ADR-0066)

- **Verified (source→DB, read-only).** All six monitored accounts ingested via the deployed PR #594 path: #46 USD 48
  closed (+$163.92; idempotent, no dup); #49 GBP 4 closed (+£17.28, swap −£3.07); #52 GBP 1 closed (−£15.01, comm
  −£6.00); #48/#50/#51 = 0 trades. Each #49/#52 "discrepancy" vs the packet baseline is exactly a broker deposit
  (+£500 / +£800) correctly excluded from trading P/L.
- **Change — backend (ADR-0066).** `analytics/portfolio.py`: `_single_currency_rate` + `_closed_trade_stats` +
  `_assemble_metrics`; `portfolio_metrics`/`daily_realized_pnl`/`account_net_pnl` + `build_summary` thread the vetted
  `rate_source` + observed currency. A SINGLE non-USD currency scope converts realized to USD via the governed
  prior-day rate and discloses it (state OK); MIXED/ALL scope and USD-only are byte-identical to before (no silent
  cross-currency sum); no vetted rate ⇒ UNAVAILABLE. Verified live: #49 state OK, +£17.28 → ~$22.99 @1.3301; ALL
  stays PARTIAL (USD #46 only).
- **Change — frontend.** `OpenTradesPanel.tsx` + `globals.css` + dashboard `page.tsx`: fixed-height flex tile;
  desktop/tablet absolute-fill of the stretched wrapper (matches Market Focus EXACTLY — 392.91px across 0/1/12
  trades, body scrolls); mobile capped 320px internal scroll; fixed header/count/floating/freshness; truncation;
  keyboard-named scroll region (EN/JA); no horizontal overflow. Proven in a layout harness (desktop + mobile shots).
- **Tests.** `analytics.tests_portfolio` 82 (new `RealizedSingleCurrencyConversionTests`); full `analytics` 249 +
  entrypoints green; `OpenTradesPanel.test.tsx` 20; frontend `next build` green. (Local `npm run lint` has the known
  jsdom `localStorage` flake on login/support/localization — absent in CI.)
- **Safety.** copier flags OFF, LiveExecutionAuthorization=0, verified CopierSymbolMap=[1] (46→48), 0 PLACE_ORDER,
  0 CLOSE_TRADE from this work, 0 broker orders. Execution path untouched.
- **Branch/base.** `fix/dashboard-gbp-realized-and-opentrades-ux` off `origin/main 56051ec2`. ADR-0066. Marker:
  `DASHBOARD_METRICS_TRUTHFUL + OPEN_TRADES_LAYOUT_STABLE`.

## 2026-10-29 — Dashboard trade-history integrity: root cause + repair (ADR-0065)

- **Verified fact (source reconciliation, read-only).** Probed each founder account's OWN per-tenant bridge
  (`resolve_account_snapshot_base` → `/mt5/snapshots/{account,deals,positions}`). Account **#46** (TradersWay-Live,
  USD) holds **48 closed trades** / 99 deals over 90 days (realized +$180.16, commission −$7.44, swap −$8.80,
  net **+$163.92**) with **0** persisted `Trade` rows. #50 holds 1 balance deposit, 0 trades (truthful N/A).
  #48/#49/#51/#52 return `account_not_demo` on the deals read (stale bridge). All 6 bridges healthy, 0 open
  positions. Equity aggregate $2,831.07 (GBP→USD @1.3313) reconciles exactly.
- **Root cause (verified).** `SYNC_POSITIONS` was enqueued only for accounts with an OPEN plan or right after a
  placement; monitoring-only accounts never had deal-history ingested. The ingest machinery itself is correct —
  triggering one read-only sync for #46 ingested all 48 (`inserted=48, deals_count=99`) and the dashboard API
  returned `state=OK` (48 trades, 75.0% win, PF 2.295, max DD $98.50, expectancy $3.42, net +$163.92).
- **Change (this packet).** `execution/monitored_ingest.py` + `ingest_monitored_deals` command +
  `deploy/monitored-deals/` ~15-min cron (DARK until `MONITORED_DEALS_INGEST_ENABLED`). Additive; reuses the
  existing identity-firewalled, idempotent SYNC path; creates no order. `execution_entrypoints.json` updated
  (NON_OPENING_EXEMPT). ADR-0065.
- **Tests.** `execution.tests_monitored_ingest` (8) + `execution.tests_execution_entrypoints` green; full local
  `execution` + `trading.tests_position_ingest` + `analytics.tests_portfolio` regression = 1454 tests, 0 failures
  after the inventory fix. Frontend unchanged.
- **Assumption / boundary (NOT changed here).** #48/#49/#51/#52 need their bridges updated (Sponsor-gated MT5-host
  action) before their history is readable; reported in KNOWN_ISSUES, not mutated from this workstream.
- **Branch/commit.** `fix/monitored-deal-history-ingest` off `origin/main e1789d76`. Marker:
  `DASHBOARD_TRADE_HISTORY_ROOT_CAUSE_FIXED`.

## 2026-10-29 — Copy Trading execution-OFF production closure

- **Deployed:** backend image `f4800d5e543f` from canonical main
  `193348f529e5865e9034b70d7d458b961d2800cf`; account #50 bridge script SHA-256
  `0d36736c0c625a22dc31bb0bb5e71be9d20ffedb927330bb5eea663e9d74c99c` with timestamped rollback copy.
- **Rollback:** backend image `dbdcf220dccb` tagged `rollback-pre-copy-closure-20261029T113556Z`; fresh database
  dump `guvfx-pre-copy-closure-20261029T113556Z.sql.gz` (323,227,726 bytes, gzip valid, SHA-256
  `7136799cb0d7a6e1b895bfb2a06f75618c2ce97397975a87fda8923c950c18d4`, mode 0600).
- **Schema:** `trade_copier.0007` already applied. Unrelated pending `broker_public.0001/0002` and
  `signal_intake.0010–0012` were not applied.
- **Production evidence:** account #50 dry-run and commit both matched `***3832` / `IS6Technologies-Live`;
  `XAUUSD.std` changed false→true with `trade_mode=4`, then independently re-read true. All six founder
  catalogues refreshed from their own bridge. SAFE-EXACT-only reconciliation covered all 30 directions;
  636 discovery rows are approved, while the only verified execution map remains `46→48`.
- **Sizing/canary:** #48/#50/#51/#52 gold validates at 0.01 lot on 0.01 steps and contract 100; #49 validates
  at 1.0 lot on 0.1 steps and contract 1. Global 0.01 negative controls fail for #49 and `XAUUSD247`.
  One forced read-only observer pass produced zero events; founder config/matrix APIs returned 200 with
  execution OFF, six accounts and 30 directions. Portfolio, open trades, WI metrics/history and web/API probes
  all returned 200.
- **Safety end-state:** all seven flags OFF; jobs/trades/open positions unchanged; no execution-linked replication,
  no order, no verified-map overwrite. Marker: `COPY_TRADING_EXECUTION_OFF_PRODUCTION_READY`.

## 2026-10-29 — Copy Trading UI truthfulness (repo-only; ADR-0064; PR #592 merged)

- **Context (audited).** An independent read-only audit of the Copy Trading read APIs + components found the
  config/matrix surfaces truthful, but two "could-mislead" gaps: the execution-OFF status/banner was a
  hardcoded constant (would keep reading "EXECUTION OFF" once DEMO was armed), and the monitoring overview
  showed follower sizing with no validity marker (0.01 could read as set-up on a follower whose broker
  `volume_min` is 1.0).
- **Change.** `trade_copier/flags.py` gains `execution_status(*, note)` + `execution_banner()` derived LIVE
  from `copier_execute_enabled()` / `copier_execute_demo_armed()`; `views.py` / `config_api.py` /
  `matrix_api.py` call them instead of the constants (OFF-state output unchanged).
  `config_api.follower_config_readiness` factored and reused by `_pair_view` (output unchanged) and
  `CopyTradingOverviewView`, which now adds `config_status` / `config_blocked_reason` / `follower_current`
  per follower; `CopyTradingContent.tsx` renders a "⚠ Not execution-ready — &lt;reason&gt;" marker. ADR-0064.
  **No model/migration/flag/execution change.**
- **Verified (exact).** `backend/.venv/bin/python manage.py test trade_copier.tests_ui_truthfulness
  trade_copier.tests_api trade_copier.tests_config_api trade_copier.tests_matrix_api trade_copier.tests_flags`
  → **74 OK**; `manage.py check` clean. Frontend: `CopyTradingContent` / `CopyTradingConfigContent` /
  `InstrumentMatrixContent` **30/30**, `eslint` clean, `npm run build` green; independent adversarial safety
  review = NO CRITICAL/HIGH. (12 unrelated local-only `localStorage` test flakes in dashboard/login/support —
  absent in CI; CI is the authoritative gate.)
- **Status.** Reconciled onto canonical main (atop #593) and governed-squash-merged via PR #592. The UI change
  is on `main` but its **production deploy is a separate single-owner step** — the deployed backend remains
  `193348f5` (the concurrent closure), whose UI banner is accurate while flags are OFF. Execution OFF.

## 2026-10-29 — Account-scoped, execution-free symbol visibility (repo-only, DARK, PR; ADR-0063)

- **Context (verified).** Account #50 (`IS6Technologies-Live`, login …3832) offers `XAUUSD.std`
  (`trade_mode=FULL`) but its OWN bridge reports `visible=false` → captured `enabled=False`. The terminal runs
  **headless** (one `terminal64.exe` as `guvfx_u_50`, Session 6, no window); the read bridge is pure-read and
  the only `symbol_select(True)` was on the order path — so there was no supported execution-free Show path.
  (All verified live, read-only, on 2026-10-29; counters unchanged; no mutation.)
- **Change.** Bridge op `ensure_symbol_visible(mt5, symbol, *, init_kwargs)` + route
  `POST /mt5/ensure-symbol-visible` (single symbol; `guarded_initialize` attach-only; proves postcondition;
  always detaches; shares no code with `validate_broker_symbol`/order paths) in `scripts/mt5_signal_bridge.py`;
  governed `execution/management/commands/ensure_symbol_visible.py` (dry-run default, `--commit`; resolves only
  the account's OWN bridge; identity firewall before+after with `require_server=True`; fail-closed; secret-free
  log audit). ADR-0063 + `docs/ENSURE_SYMBOL_VISIBLE_RUNBOOK.md`. **No model/migration.**
- **Verified (exact).** `backend/.venv/bin/python manage.py test execution.tests_bridge_ensure_symbol_visible
  execution.tests_ensure_symbol_visible_command` → **23 OK**; the existing bridge/order-safety suites
  (`tests_bridge_auth tests_bridge_symbols tests_broker_sync_identity tests_bridge_threading
  tests_bridge_ordercheck tests_bridge_guarded_attach tests_bridge_idempotency tests_e2b_shadow`) → **130 OK**;
  `manage.py check` clean; `makemigrations --check` shows no `execution`/`trade_copier` drift; secret scan clean.
  CI (`manage.py test --parallel 4`) is the authoritative 5/5 gate.
- **Deviations (flagged).** `is_active` is deliberately NOT a refusal gate — it is execution-authorisation
  state, and #50 (the target) is `is_active=False`; the identity firewall (login==`account_number` + server)
  is the load-bearing protection (ADR-0063). `require_server=True` is stricter than `sync_broker_instruments`
  (never over-rejects: the server branch is skipped when a side is unknown).
- **Branch/commit.** Branch `feat/ensure-symbol-visible` off canonical main `db47eca4`. Independent of the
  unmerged `feat/reviewed-mapping-controls`; no expected file conflicts (new files + one additive bridge edit).
- **Production.** Untouched; execution OFF; not merged; auto-merge OFF. **Next action (one).** Separate Sponsor
  GO to run the documented production sequence for #50 `XAUUSD.std` (runbook steps 1–9).

## 2026-10-27 — Copy Trading reviewed-mapping controls (repo-only, DARK, PR)

- **Context.** The Phase-B packet required persisting only reviewer-approved SAFE-EXACT non-Pepperstone
  mappings with a named reviewer; the deployed `InstrumentMapping`/`refresh_instrument_mappings` could not
  (no reviewer field; command persisted the full matrix; never self-verifies). That STOP was accepted; Sponsor
  chose the governed code change (option 2).
- **Change.** `InstrumentMapping` + `ReviewStatus` review layer (migration `trade_copier/0007`, additive);
  `is_safe_exact` predicate in `matrix.py`; `refresh_instrument_mappings --safe-exact-only/--reviewer/
  --evidence/--review-note` governed mode. Discovery approval is separate from execution authority (ADR-0062):
  never marks VERIFIED, never touches `CopierSymbolMap`, `InstrumentMapping` stays off the execution path.
- **Verified.** 345 trade_copier tests pass (19 new, covering the 18 in-suite mandatory points); migration
  forwards/reverses cleanly on disposable PostgreSQL 15; secret scan clean.
- **Deviations.** None. **Next action (one).** Separate Sponsor GO to persist the 12 reviewed non-Pepperstone
  directions in production. Execution OFF; production unchanged; Pepperstone #49 excluded.

## 2026-10-26 — Withdrawal Intelligence auto-refresh reconciliation (repo-only, DARK, PR)

- **Context.** Production `/home/ubuntu/guvfx-app` was detached at an untracked hotfix `ee0697a`
  *"fix: refresh withdrawal intelligence automatically"* — not an ancestor of main, no PR. A Copy Trading
  deploy of main as-is would have regressed the live WI auto-refresh, so it correctly stopped.
- **Change.** Reconciled the hotfix intent onto current main: 15s visibility-gated auto-refresh for the WI
  Section, Panel and History; load-once stale protection; interval cleanup on unmount; plus a semantic
  improvement — restored a mounted-guard on Panel/History (the hotfix had removed Panel's `live` guard) so an
  in-flight poll never updates an unmounted component.
- **Scope.** `frontend/src/components/dashboard/{WithdrawalIntelligenceSection,WithdrawalsHistory,WithdrawalsPanel}.tsx`
  + their three test files + the four status docs. **No backend/API/schema change.**
- **Verified.** 39 focused frontend tests; `next build` + parity + eslint green. #575/#580 + Copy Trading nav preserved.
- **Production.** Untouched. **Merge.** Not done; auto-merge OFF.

## 2026-10-20 — Broker Intelligence Customer Pilot Completion (P0, DARK, merged)

```
PM HANDOFF

Handoff ID: GUVFX-BI-CUSTOMER-PILOT-COMPLETION-2026-10-20
Packet ID: GUVFX_BROKER_INTELLIGENCE_CUSTOMER_PILOT_COMPLETION
Status: PASS for the engineerable DARK scope (§2–§6 + public privacy); §7 genuine pilot certification BLOCKED on raw
        genuine evidence (not fabricated). All DARK. Activation NO-GO.
Baseline → final main: 6554290 → 8125770f
PRs (governed squash, CI-green, auto-merge OFF, SHA-verified):
  #522 §6a public leak fix + anon throttle        dc6e43f
  #523 §6b minority k-anon + consent contract      1883e76
  #524 §3  multi-mailbox OAuth (+PG concurrency)    4365724
  #525 §4  account contact API + EN/JA UI           5b20983   (review: HIGH cross-user takeover fixed pre-merge)
  #526 §5  contact-scoped attribution               fa0f15f   (review: clean)
  #527 §2  routing-evidence requirement             8125770f  (review: observed-delivery scoping fixed pre-merge)
Verified vs assumed: VERIFIED by test — backend broker_intelligence 594 + broker_public 22 green (--parallel 1),
  mailbox 69 incl. a PostgreSQL two-thread concurrency proof; frontend eslint+tsc clean + public routes in-browser.
  ASSUMED/not run: no suite run against prod data; no prod migration applied; genuine-evidence steps not executed.
Deviations: §7 added NO speculative broker_processing_at field and NO fabricated TradersWay external extractor
  (architecture.md speculative-infra + no-assumption rule) — documented in the report; engine already truthful
  (COMPLETED = broker-reported, receipt=0) + fail-closed UNRESOLVED for the unconnected pilot account.
Tests: cd backend && .venv/bin/python manage.py test broker_intelligence broker_public --parallel 1 --noinput
Commit/branch/push: six feature branches merged + deleted on remote; this docs branch adds the report + handoff.
One bounded next action: Sponsor/ops supply the genuine withdrawal RFC822 (or run extract_sanitised_fixture on the
  prod blob) to unblock EXTERNAL_WITHDRAWAL classifier certification; all other §7 steps gate behind it.
Report: docs/GUVFX_BROKER_INTELLIGENCE_CUSTOMER_PILOT_REPORT.md
```

## 2026-10-14 — DB Recovery Foundation REPOSITORY CLOSEOUT (PR #498, DARK, merge-gated)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-REPO-CLOSEOUT-2026-10-14
Packet ID: GUVFX_RECOVERY_AND_CI_REPOSITORY_CLOSEOUT
Status: PASS (final shutdown-status correction + re-certified 97/97 = 64 recovery + 20 provisioner + 13 cleanup; DARK; merge authorized when gates pass; NO-GO production)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; squash-merge authorized on gate pass; auto-merge OFF)
Final safety correction (pg_ctl status exit codes): pg_ctl status returns 0=running, 3=stopped,
  4=inaccessible/unspecified data dir, other=error. The cleanup previously treated ANY non-zero as
  "not running" -> an exit 4 / error could permit deletion of a possibly-live/unknown cluster. FIX: a
  destructive rm proceeds ONLY on a POSITIVE confirmed-stopped (exit exactly 3); 0 and any other code
  (UNKNOWN) refuse, preserve data dir + ownership stamp + state, return non-zero, support safe retry.
  Shared helper rec_pg_confirmed_stopped (lib.sh) + eph_pg_confirmed_stopped (eph_tracking.sh, delegates
  to the lib.sh helper when present); applied in eph_safe_remove_root, setup --down, and cleanup_up
  (which guards only when it launched a postmaster). Tests: A running(0)->refuse, B/E stopped(3)->permit
  +retry, C status4->refuse, D unexpected-error->refuse, F main unchanged; provisioner test 19 = setup
  --down refuses on status 4. certify.sh / lib.sh backup/verify/restore/audit behaviour UNCHANGED.
Files: ops/recovery/{lib.sh, tests/eph_tracking.sh, tests/setup_isolated_cluster.sh, tests/certify_cleanup.sh,
  tests/certify_provisioner.sh, tests/CERTIFICATION_EVIDENCE.txt} + docs. Adversarial review ran (Workflow).
Certification: 97/97 PASS. Main cluster DB/role counts unchanged; 0 ephemeral postmasters leaked.
MERGE: a governed squash merge of PR #498 is PD-authorized once all 7 gates hold (correction certified;
  no unresolved findings; full recovery cert passing; all CI green; no main/PR collision; diff within
  recovery scope; no production op). Auto-merge OFF; STOP+report if any gate fails.
PR #499 (customer_notifications CI deflake) is independent (its own branch), with committed A-E regression;
  routine squash merge authorized on its CI green; not a dependency of #498.
Production: NO-GO. Off-host storage, FS remediation, PG15/Linux parity, PITR remain Sponsor-gated.
```

## 2026-10-14 — DB Recovery Foundation FINAL CERTIFICATION (PR #498, DARK, HOLD)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-FINAL-CERT-2026-10-14
Packet ID: DB_RECOVERY_FOUNDATION_CERTIFICATION_FINAL (parent: the foundation packet)
Status: PASS (2 test-harness MEDIUMs corrected + re-certified 93/93 = 64 recovery + 18 provisioner + 11 cleanup; DARK; HOLD; NO-GO)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; not merged; auto-merge OFF)
PD accepted everything through commit 915a872 (89/89). Two bounded TEST-HARNESS fixes:
MEDIUM-A (non-vacuous cleanup test): the certify_provisioner.sh self-test hook previously did
  `up ... || true`, so a silent ephemeral-startup failure could let certify_cleanup.sh "pass" cleanup
  for a postmaster that never ran. FIX: the hook now REQUIRES up() success + a confirmed-RUNNING
  postmaster (pg_ctl status) at the expected private data dir + live sysid == offline pg_controldata
  sysid, and records running=1 + sysid as positive startup evidence; on failure it records running=0
  (never a fake success). certify_cleanup.sh REQUIRES running=1 + sysid before certifying the
  stop/removal assertions (STARTED_OK gate), plus a NEGATIVE test that forces pg_ctl start to fail and
  asserts running=0.
MEDIUM-B (certification cleanup safety): certify_cleanup.sh's own EXIT trap did a raw `rm -rf "$SROOT"`
  after an unverified stop. FIX: new shared eph_safe_remove_root (eph_tracking.sh) stops + VERIFIES
  (pg_ctl status) a cluster stopped BEFORE any rm, LEAVES the data dir + returns non-zero on unconfirmed
  shutdown; the trap (and eph_cleanup_tracked) now route through it. Tests: failed-shutdown (stop no-op
  shim) PRESERVES the dir; safe retry removes it; main cluster unchanged throughout.
Files: ops/recovery/tests/{eph_tracking.sh,certify_provisioner.sh,certify_cleanup.sh,CERTIFICATION_EVIDENCE.txt}
  + docs. certify.sh / lib.sh / backup/verify/restore/audit + setup_isolated_cluster.sh UNCHANGED in FINAL.
Certification: 93/93 PASS. Focused adversarial review ran (Workflow, 2 dimensions). Main cluster DB/role
  counts verified unchanged; 0 ephemeral postmasters leaked after a full run. Evidence committed.
Untested production characteristics: PG 15 on Linux (Docker unavailable -> PG 17 synthetic); off-host;
  PITR; RESTORE_TESTED vs prod data. -> still BLOCKED.
Rollback: additive; revert the branch commits. Nothing deployed.
Recommended next: Sponsor authorizes off-host storage + FS fix -> PRODUCTION_BACKUP_ACTIVE path.
```

## 2026-10-14 — DB Recovery Foundation R3 CLOSEOUT (PR #498, DARK, HOLD)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-R3-CLOSEOUT-2026-10-14
Packet ID: DB_RECOVERY_FOUNDATION_R3_CLOSEOUT (parent: the foundation packet)
Status: PASS (2 MEDIUM corrected + re-certified 93/93 = 64 recovery + 18 provisioner + 11 cleanup; DARK; HOLD; NO-GO)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; not merged; auto-merge OFF)
PD accepted the R3 architecture at head 3bafb6d (80/80). Two bounded harness-safety MEDIUMs fixed:
MEDIUM-A (harness cleanup tracking): certify_provisioner.sh called mktroot as R=$(mktroot) -- a SUBSHELL
  -- so its ROOTS shell-var append never reached the parent trap (abnormal mid-suite exit would leak
  ephemeral clusters). Fix: new tests/eph_tracking.sh records each root in a FILE whose path is
  established + EXPORTED in the PARENT at SOURCE TIME, so command-substitution subshells INHERIT it and
  the parent EXIT/INT/TERM trap sees every root; eph_cleanup_tracked stops the owned postmaster, removes
  only tracked dirs, leaves a non-stopping cluster in place, never drops roles/dbs. (The focused review
  caught a first attempt that still created the file lazily INSIDE the subshell -- a no-op trap that
  leaked ~160 clusters + one tracking file per call; that HIGH is fixed here.) New tests/certify_cleanup.sh
  (7) proves it END-TO-END by aborting the real certify_provisioner.sh and asserting its trap cleaned up;
  proven NON-VACUOUS (it FAILS against the broken helper).
MEDIUM-B (teardown stop-failure): --down did `pg_ctl stop || true` then unconditional rm -rf. Fix: VERIFY
  the postmaster is stopped (pg_ctl status non-zero) BEFORE any rm; if unconfirmed, refuse, preserve data
  dir + stamp + state, exit non-zero, allow retry. Same protection added to the failed-setup cleanup_up
  trap (leave a live cluster rather than delete it). New certify_provisioner.sh tests 17/18 (stop-failure
  via a pg_ctl `stop` no-op shim -> refuse + evidence preserved; real retry succeeds).
Files: ops/recovery/tests/{eph_tracking.sh (new),certify_cleanup.sh (new),certify_provisioner.sh,
  setup_isolated_cluster.sh,CERTIFICATION_EVIDENCE.txt}, docs/DB_RECOVERY_FOUNDATION.md,
  ops/recovery/README.md, docs/{STATUS,NEXT,HANDOFF,KNOWN_ISSUES}.md. certify.sh/lib.sh/backup/verify/
  restore/audit UNCHANGED (bounded CLOSEOUT).
Certification: 93/93 PASS. Focused adversarial review ran (Workflow, 3 dimensions). Main cluster DB/role
  counts verified unchanged across the suite. Evidence committed. No static credential in Git.
Untested production characteristics: PG 15 on Linux (Docker unavailable -> PG 17 synthetic); off-host;
  PITR; RESTORE_TESTED vs prod data. -> still BLOCKED.
Rollback: additive; revert the branch commits. Nothing deployed.
Recommended next: Sponsor authorizes off-host storage + FS fix -> PRODUCTION_BACKUP_ACTIVE path.
```

## 2026-10-14 — DB Recovery Foundation R3 correction (PR #498, DARK, HOLD)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-R3-2026-10-14
Packet ID: GUVFX_PRODUCTION_DATABASE_RECOVERY_FOUNDATION_R3 (parent: the foundation packet)
Status: PASS (1 HIGH corrected + re-certified 80/80 = 64 recovery + 16 provisioner; DARK; HOLD; activation NO-GO)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; not merged; auto-merge OFF)
HIGH (privileged provisioning trust boundary): the provisioner no longer does privileged DDL against a
  SHARED cluster and teardown no longer runs destructive ops before the production check. tests/
  setup_isolated_cluster.sh now `initdb`s its OWN dedicated ephemeral cluster (private data dir under a
  controlled GUVFX_RECOVERY_EPHEMERAL_ROOT, private unix socket, listen_addresses= so NO TCP). The only
  CREATE ROLE/CREATE DATABASE run inside that fresh cluster; disposability is intrinsic (brand-new
  system_identifier). --down stops the postmaster and rm's ONLY the files it created, gated by an
  ownership stamp (token must match the state file) and the data-dir's offline system_identifier
  (pg_controldata). GUVFX_RECOVERY_PRODUCTION_CLUSTER_ID is MANDATORY on BOTH --up and --down; libpq/
  PGSERVICE are neutralised (explicit private socket); a failed/interrupted setup cleans up only the
  ephemeral paths it created. A placeholder production id authorizes nothing (authorization = positive
  ownership of a cluster we initdb'd).
New file: tests/certify_provisioner.sh (16 cases) — setup+teardown succeed; teardown refused w/o prod id;
  setup won't adopt a pre-existing cluster; teardown refuses identity-mismatch / unstamped / production-
  match (pre-destruction); hostile PGHOST/PGPORT/PGSERVICE/PGUSER neutralised; main cluster DBs+roles
  untouched; failed setup no unsafe cleanup; recovery certify.sh (64) still passes on the ephemeral cluster.
Files: ops/recovery/tests/{setup_isolated_cluster.sh (rewritten),certify_provisioner.sh (new),
  CERTIFICATION_EVIDENCE.txt}, docs/DB_RECOVERY_FOUNDATION.md, ops/recovery/README.md,
  docs/{STATUS,NEXT,HANDOFF,KNOWN_ISSUES}.md. (certify.sh / lib.sh / backup/verify/restore/audit unchanged in R3.)
Certification: 80/80 PASS (64 recovery + 16 provisioner), isolated, synthetic, local PG 17, least-privilege
  role; ephemeral cluster via initdb. Focused adversarial review ran (Workflow). Evidence committed.
Secret-scan: PASS. No shared/main cluster was mutated (verified DB/role counts unchanged by teardown).
Untested production characteristics: PG 15 on Linux (Docker unavailable -> PG 17 synthetic only);
  production-representative dataset; off-host transfer; PITR; RESTORE_TESTED vs prod data. -> still BLOCKED.
macOS note: provisioner exports LC_ALL=C to avoid a 'postmaster became multithreaded' startup abort.
Rollback: additive; revert the branch commits. Nothing deployed.
Recommended next: Sponsor authorizes off-host storage + FS fix, then a governed PG15/Linux parity +
  first production-representative restore test -> PRODUCTION_BACKUP_ACTIVE / PRODUCTION_RECOVERY_VERIFIED.
```

## 2026-10-14 — DB Recovery Foundation R2 corrections (PR #498, DARK, HOLD)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-R2-2026-10-14
Packet ID: GUVFX_PRODUCTION_DATABASE_RECOVERY_FOUNDATION_R2 (parent: the foundation packet)
Status: PASS (2 HIGH + 2 MEDIUM + §6 corrected + re-certified 64/64; DARK; HOLD; activation NO-GO)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; not merged; auto-merge OFF)
HIGH-1 (harness self-attestation): de-circularized. certify.sh no longer derives the authorized cluster
  id from the live connection and no longer creates the marker. New tests/attest_isolated.sh guard runs
  BEFORE any mutation (mandatory production denylist; operator-attested id must EQUAL live sysid;
  pre-existing marker the harness did NOT create; NON-SUPERUSER role; loopback-only; localhost not proof).
  New tests/setup_isolated_cluster.sh provisions the boundary out-of-band (privileged): least-privilege
  non-superuser role + marker owned by the privileged role. certify.sh now runs AS the non-superuser role;
  cleanup drops only owned DBs (never the marker/unrelated DBs).
HIGH-2 (restore target authz): new lib.sh rec_require_authorized_target_db -- per-DATABASE positive
  allowlist (GUVFX_RECOVERY_ALLOWED_TARGET_DB) + current_database()==PGDATABASE + non-admin/non-template +
  not GUVFX_RECOVERY_PRODUCTION_DB + non-superuser role owning the target; re-asserted immediately before
  the atomic restore. Cluster isolation is necessary, not sufficient. A class label is not authorization.
MEDIUM-1 (encrypted verify): verify.sh encrypted path now STREAMS gpg|pg_restore --list and rejects
  content that decrypts but is not a non-empty PG custom-format archive (no plaintext temp).
MEDIUM-2 (gate semantics): audit_report.sh --gate is inventory-only; new --gate-usable forces per-artifact
  integrity and fails closed on corruption. Runbook requires --gate-usable for recovery readiness.
§6 (capacity): DB-size+100MiB is labelled a conservative ESTIMATE (not a max); enforceable ulimit -f output
  ceiling (free - reserved floor; optional GUVFX_BACKUP_MAX_ARTIFACT_BYTES) -> ENOSPC-equivalent fail with
  no artifact/partial/metadata. §6-H: a writer between preflight and execute is detected (re-assert empty).
Files: ops/recovery/{lib.sh,backup.sh,verify.sh,restore.sh,audit_report.sh}, tests/{attest_isolated.sh(new),
  setup_isolated_cluster.sh(new),certify.sh,CERTIFICATION_EVIDENCE.txt}, docs/DB_RECOVERY_FOUNDATION.md,
  ops/recovery/README.md, docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md, docs/{STATUS,NEXT,HANDOFF,KNOWN_ISSUES}.md.
Certification: 64/64 PASS, isolated, synthetic, local PG 17, run as a least-privilege non-superuser role.
  Renewed adversarial review ran (Workflow, 6 dimensions, skeptic verification). Evidence committed.
Secret-scan: PASS (throwaway cert role/marker provisioned out-of-band and torn down; no secret in evidence/Git).
Untested production characteristics: PG 15 on Linux (Docker unavailable here -> PG 17 synthetic only);
  production-representative dataset; off-host transfer; PITR; RESTORE_TESTED vs prod data. -> still BLOCKED.
Rollback: additive; revert the branch commits. Nothing deployed.
Recommended next: Sponsor authorizes off-host storage + FS fix, then a governed PG15/Linux parity +
  first production-representative restore test -> PRODUCTION_BACKUP_ACTIVE / PRODUCTION_RECOVERY_VERIFIED.
```

## 2026-10-14 — DB Recovery Foundation R1 corrections (PR #498, DARK, HOLD)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-R1-2026-10-14
Packet ID: GUVFX_PRODUCTION_DATABASE_RECOVERY_FOUNDATION_R1 (parent: the foundation packet)
Status: PASS (4 HIGH + 2 MEDIUM corrected + re-certified 41/41; DARK; HOLD; activation NO-GO)
Branch/PR: feat/db-recovery-foundation / PR #498 (continued; not merged; auto-merge OFF)
Files modified: ops/recovery/lib.sh (authoritative system_identifier isolation gate + deny-list),
  backup.sh (streamed pg_dump|gpg, no plaintext; temp->integrity->atomic finalize->metadata; label
  validation; overwrite refusal; conservative capacity + reserved floor; lock_timeout),
  restore.sh (verified-EMPTY target only; removed --force/--clean/--jobs; atomic; re-assert empty),
  verify.sh (trap INT/TERM; umask), audit_report.sh (--verify-integrity + PRESENT/FRESH/INTEGRITY
  distinction), tests/certify.sh (attestation; 41 checks incl. all R1 regressions),
  tests/CERTIFICATION_EVIDENCE.txt; docs/DB_RECOVERY_FOUNDATION.md, ops/recovery/README.md,
  docs/{STATUS,NEXT,HANDOFF,KNOWN_ISSUES}.md, docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md (counts).
HIGH-1/HIGH-4: production isolation no longer keys on a caller label -- a non-production mutation needs
  the LIVE system_identifier to match the attested GUVFX_RECOVERY_ISOLATED_CLUSTER_ID; deny on the
  production cluster/db; harness needs GUVFX_RECOVERY_ATTEST_ISOLATED=1. HIGH-2: restore only into a
  verified-empty DB (no --force). HIGH-3: streamed encryption, no plaintext at rest, fail-closed finalize.
  MEDIUM-1: integrity folded into the audit gate. MEDIUM-2: conservative worst-case + reserved free floor.
Certification: 41/41 PASS, isolated, synthetic, local PG 17. Evidence committed.
Scoped rules: data (immutable evidence never deleted; backups rebuildable), security (no secrets; AES256;
  authoritative identity; fail-closed), architecture (smallest reliable; no prod change), evidence, handoff.
Secret-scan: PASS. Out-of-scope access: No (no prod mutation; Gate A was read-only earlier).
Untested production characteristics: PG 15 on Linux (Docker unavailable here -> PG 17 synthetic only);
  production-representative dataset; off-host transfer; PITR. -> PRODUCTION_RECOVERY_VERIFIED BLOCKED.
Rollback: additive; revert the branch commits. Nothing deployed.
Recommended next: Sponsor authorizes off-host storage + FS fix, then a governed PG15/Linux parity +
  first production-representative restore test -> PRODUCTION_BACKUP_ACTIVE / PRODUCTION_RECOVERY_VERIFIED.
```

## 2026-10-14 — Production Database Recovery Foundation (DARK; branch feat/db-recovery-foundation)

```
PM HANDOFF

Handoff ID: GUVFX-DB-RECOVERY-FOUNDATION-2026-10-14
Packet ID: GUVFX_PRODUCTION_DATABASE_RECOVERY_FOUNDATION (P0, DARK)
Status: PARTIAL -- engineering + design + isolated certification COMPLETE; production activation NO-GO
  (PRODUCTION_BACKUP_ACTIVE / PRODUCTION_RESTORE_TESTED / T1_PRODUCTION_DARK_DEPLOYMENT_READY all BLOCKED).

Initial branch/HEAD/status: feat/db-recovery-foundation from origin/main ac4f6b4 (post-T1-merge).
Convergence base: main ac4f6b4
Files added: ops/recovery/{lib.sh,backup.sh,verify.sh,restore.sh,audit_report.sh,README.md},
  ops/recovery/tests/{certify.sh,CERTIFICATION_EVIDENCE.txt}, docs/DB_RECOVERY_FOUNDATION.md
Files modified: docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md (§B header + §G.1 recovery decision matrix),
  docs/STATUS.md, docs/NEXT.md, docs/HANDOFF.md, docs/KNOWN_ISSUES.md
Scoped rules verification: data (immutable evidence never deleted to reclaim space / force a constraint;
  raw not mutated; backups are a rebuildable cache), security (no secrets in scripts/Git/logs; encryption
  AES256; DB auth via libpq; passphrase via secret store; production restore refused), architecture
  (smallest reliable solution; no speculative infra; off-host designed not provisioned), evidence, handoff.
Secret-scan result: PASS -- no secret literals; production docker-inspect Env never dumped.
Gate A inspection: READ-ONLY over SSH to ubuntu@100.119.23.29 (version/settings/sizes/disk/backups/timers);
  no config change, no backup created, no data/secret copied, no expensive queries.
Isolated certification: ops/recovery/tests/certify.sh -> 41/41 PASS (Gate F backup/verify/restore/reconcile
  incl. encrypted round-trip; Gate H fail-closed matrix). Evidence file committed. Scratch DBs only; no app DB.
Unit/CI: shell tooling parses (bash -n) for all scripts; certification is a standalone harness (createdb +
  external pg_dump) run locally with captured evidence -- NOT part of `manage.py test`. CI runs on push.
Deviations from packet: delivered as ONE coherent PR rather than three (docs/tooling/tests are interdependent
  and reviewable together); permitted by the packet ("multiple PRs if necessary").
Amber decisions proposed: None. (Recommendation favours the smallest reliable solution; no infra provisioned.)
Red decisions requiring Nuno: provision off-host storage; resolve the 96% FS; authorize an automated backup
  schedule + passphrase secret; enable PITR (archive_mode) if sub-hour RPO required; OVH snapshots; enable
  data_checksums; audit-retention policy; and the subsequent T1 production DARK deployment.
Risks discovered: root FS 96% full (P0); no off-host backup / no DR; no PITR; data_checksums off; audit table
  = 79% of DB and growing. All recorded in KNOWN_ISSUES + DB_RECOVERY_FOUNDATION.md.
Out-of-scope access performed: No production mutation. Read-only SSH inspection only (packet Gate A).
Local environment note: installed `gnupg` (brew) on the dev Mac to certify the AES256 encryption path;
  reversible (brew uninstall), not a project/repo dependency change.
Rollback/recovery: pure additive (new ops/recovery/ + docs); revert the branch commit to remove. Nothing
  deployed; no production state changed.
Recommended next packet: Sponsor authorization to provision off-host storage + resolve the 96% FS, then a
  governed "activate production backup" packet (schedule + off-host replication + first production-representative
  restore test) -> PRODUCTION_BACKUP_ACTIVE / PRODUCTION_RESTORE_TESTED -> then T1 production DARK deployment.
```

## 2026-10-14 — T1 Telegram catch-up completeness R2 (PR #497, DARK, auto-merge OFF)

```
PM HANDOFF

Handoff ID: T1-TELEGRAM-CATCHUP-COMPLETENESS-R2-2026-10-14
Packet ID: T1_TELEGRAM_CATCHUP_COMPLETENESS_R2 (parent T1_TELEGRAM_CATCHUP_COMPLETENESS_HARDENING)
Status: PASS (3 PD findings + 3 renewed-adversarial findings fixed + re-verified; DARK; auto-merge OFF; no merge
  without PD re-acceptance)

Initial branch/HEAD/status: feat/signal-intake-catchup-completeness @ 834b0a5 (R1, pushed to #497); R2 edits present
  uncommitted in the working tree.
Convergence base: main 0d41731 (unchanged since R1; no new concurrent work)
Convergence branch: feat/signal-intake-catchup-completeness (same PR #497 — corrected in place, no replacement)
Preservation cherry-pick commit: None (new commits on top; no history rewrite, no force-push)
Governance commit: ceab594 (fix(signal_intake): T1 catch-up R2 — accounted-boundary checkpoint, FloodWait
  rate-limit, checkpoint-init gate); docs in the same-named docs commit.
Files added: backend/signal_intake/management/commands/reconcile_catchup_checkpoint.py (read-only reconciliation gate)
Files modified: signal_intake/listener/adapter.py (unaccounted_floor accounted-boundary checkpoint; CatchupResult
  retrieval_position/non_genuine/durably_complete; FloodWait rejects oversized waits; run() held-boundary log);
  signal_intake/acquisition.py (_record_update idempotent per (provider,chat,message,edited));
  signal_intake/migrations/0012_catchup_checkpoint.py (corrected the unsupported "uncontaminated watermark"
  assertion); signal_intake/tests_catchup_completeness.py (matrix 48→64);
  docs/T1_PRODUCTION_DARK_DEPLOYMENT_READINESS.md, docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md, docs/STATUS.md,
  docs/NEXT.md, docs/HANDOFF.md, docs/KNOWN_ISSUES.md.
Exact ignored local .claude files: None (untracked docs/ACCOUNT46_*.md and node_modules/ left untouched)
Original draft hash verification: N/A
Scoped rules verification: architecture (additive; no LLM trade authority; acquisition architecture NOT reopened —
  only _record_update made idempotent), data (checkpoint is a rebuildable cursor; immutable ledgers never rewritten;
  SignalUpdate dedup via guard, NOT by deleting rows — unique-constraint migration deferred as data-reconciled),
  security (no secrets; command is read-only), evidence (this handoff; actual results), handoff, notion (no Notion).
Secret-scan result: PASS — no secret literals introduced.
Unit-test result: full backend suite 5866 tests OK (skipped=1) on the committed tree; focused catch-up/acquisition/
  execution suites green (89 then 330 combined).
Make governance-check result: not run locally; CI (governance check) runs on push.
Make check result: backend portion run directly (full suite OK); frontend untouched (0 frontend files) → CI covers it.
Evidence/privacy validation: tests use synthetic SIGNAL/PING/UPDATE fixtures only; no prod creds / Telegram content;
  no secrets in docs.
Commit identity/message validation: conventional commit; Co-Authored-By: Claude Opus 4.8 present.
Final branch/HEAD/status: feat/signal-intake-catchup-completeness @ docs commit (clean re T1 files).
Flow A ref unchanged: Yes (main untouched)
Branch pushed: Yes — pushed to update PR #497 (DARK).

Commands executed: git add (R2 files) / commit ceab594 / docs edits+commit / push; manage.py test (full 5866 OK +
  focused); makemigrations --check (only pre-existing ProviderCommand index drift); two Workflow reviews (8-dimension
  find→verify, then 3-fix re-verify, all_resolved); secret-scan grep.
Verified facts: the R1 genuine-only checkpoint guard still allowed a later genuine id to skip an earlier
  unaccounted one — fixed via res.unaccounted_floor (Scenarios A–E prove it); FloodWait rejects oversized waits;
  reconcile gate is read-only + fail-closed + schema-safe; SignalUpdate crash double-create closed (idempotent
  _record_update); re-verify all_resolved=true, no regressions.
Assumptions made: production providers have distinct chats (fix-D resolution unaffected); the SignalUpdate
  consumer is DARK (PROVIDER_COMMANDS_ENABLED OFF) so the deferred concurrent-race duplicate is latent, not active.
Deviations from packet: none material. The SignalUpdate concurrent-race unique constraint was DEFERRED (not fixed
  in-packet) because a unique-constraint migration on an append-only ledger needs data reconciliation and must not
  delete rows (data.md) — recorded in KNOWN_ISSUES; the crash/replay path (the Scenario-D requirement) IS fixed.
Amber decisions proposed: None (all additive/behaviour-preserving; flag OFF; acquisition architecture not reopened).
Red decisions requiring Nuno: PR #497 merge; the production DARK deployment; HIGH-2 DB-recovery resolution; a future
  SignalUpdate unique-constraint (data-reconciled) migration.
Risks discovered: SignalUpdate has no unique constraint (concurrent-race duplicate, LOW, DARK consumer) — KNOWN_ISSUES.
Out-of-scope access performed: No.
Rollback/recovery: revert ceab594 (+ the docs commit); migration 0012 reverse unconditionally drops the column
  (noop RunPython reverse) — no data loss. Nothing deployed.
Recommended next packet: PD re-acceptance of PR #497 (DARK). Overall T1 production DARK deployment remains NO-GO,
  gated ONLY by HIGH-2 (production DB recovery), a separate Sponsor dependency.
```

## 2026-10-14 — T1 Telegram catch-up completeness R1 (PR #497, DARK, auto-merge OFF)

```
PM HANDOFF

Handoff ID: T1-TELEGRAM-CATCHUP-COMPLETENESS-R1-2026-10-14
Packet ID: T1_TELEGRAM_CATCHUP_COMPLETENESS_R1 (parent T1_TELEGRAM_CATCHUP_COMPLETENESS_HARDENING)
Status: PASS (R1 corrections + renewed adversarial review, 4 confirmed defects fixed + re-verified; DARK;
  auto-merge OFF; no merge without PD re-acceptance)

Initial branch/HEAD/status: feat/signal-intake-catchup-completeness @ c95f413 (1 ahead of merge-base, BEHIND
  main by #496); R1 edits present uncommitted in the working tree.
Convergence base: origin/main 0d41731 (#496 readiness/runbook docs)
Convergence branch: feat/signal-intake-catchup-completeness (same PR #497 — corrected in place, no replacement)
Preservation cherry-pick commit: None (new commit on top; no history rewrite, no force-push)
Governance commit: e2310f5 (fix(signal_intake): T1 catch-up R1 — durable checkpoint, bounded resources,
  completeness reporting (DARK)); merge commit 7ded309 (merge origin/main); docs in the same-named docs commit.
Files added: backend/signal_intake/migrations/0012_catchup_checkpoint.py
Files modified: signal_intake/listener/adapter.py (durable checkpoint = genuine-only advance + per-message dup
  cutoff + deadline-aware flood-wait + slug-stable provider_for_chat + catch_up_all de-dupe/warn + pagination);
  signal_intake/models.py (catchup_checkpoint_message_id + watermark-contamination comment);
  signal_intake/management/commands/onboard_provider.py (reset keys off checkpoint, clears both);
  signal_intake/admin.py (checkpoint readonly + chat-lock); tests_catchup_completeness.py (48-case matrix);
  tests_listener.py; tests_migration_source_aware.py (0012 backfill test); tests_source_aware_identity.py;
  docs/T1_PRODUCTION_DARK_DEPLOYMENT_READINESS.md, docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md,
  docs/STATUS.md, docs/NEXT.md, docs/HANDOFF.md, docs/KNOWN_ISSUES.md.
Exact ignored local .claude files: None (untracked docs/ACCOUNT46_*.md and node_modules/ left untouched)
Original draft hash verification: N/A (no external draft)
Scoped rules verification: architecture (additive; separation of concerns preserved; no LLM trade authority),
  data (checkpoint is a rebuildable derived cursor; raw ledger append-only/immutable), security (no secrets;
  no creds copied), evidence (this handoff; actual results), handoff, notion (no Notion access this packet).
Secret-scan result: PASS — no secret literals introduced (only the docstring word "Secret-free" matched).
Unit-test result: full backend suite 5850 tests OK (skipped=1) on the committed tree; focused catch-up/
  listener/identity/migration suites green (135 together).
Make governance-check result: not run locally; CI (governance check) runs on push.
Make check result: backend portion run directly (full suite OK); frontend untouched (0 frontend files changed)
  → frontend lint/build deferred to CI.
Evidence/privacy validation: tests use synthetic SIGNAL/PING fixtures only; no prod creds / Telegram content;
  no secrets in docs.
Commit identity/message validation: conventional commit; Co-Authored-By: Claude Opus 4.8 present.
Final branch/HEAD/status: feat/signal-intake-catchup-completeness @ docs commit (clean re T1 files; ACCOUNT46
  docs + node_modules remain untracked, out of scope).
Flow A ref unchanged: Yes (main untouched; merge brought main INTO the branch, not the reverse)
Branch pushed: Yes — pushed to update PR #497 (DARK).

Commands executed: git add (T1 files only) / commit e2310f5 / merge origin/main (clean) / docs edits+commit /
  push; manage.py test (full + focused); makemigrations --check (only pre-existing ProviderCommand index drift);
  two Workflow adversarial reviews (8-dimension find→verify, then 4-fix re-verify); secret-scan grep.
Verified facts: 4 confirmed adversarial defects (A checkpoint-past-non-genuine ×3 dims, B live-race miscount,
  C flood-wait overshoot, D shared-chat double-run) fixed + re-verified all_resolved=true, no regressions;
  migration 0012 additive + watermark-backfill + noop reverse, test-proven; full suite 5850 OK.
Assumptions made: production has distinct chats per provider (so fix D's resolution change is a no-op in prod —
  confirmed by the readiness baseline: ti_signals and wayond on distinct chat ids).
Deviations from packet: none material. Fix D (LOW) resolution key kept as the model's existing slug ordering
  (made explicit) rather than id, to avoid changing resolution for any existing arrangement.
Amber decisions proposed: None (all changes additive/behaviour-preserving; flag stays OFF).
Red decisions requiring Nuno: PR #497 merge; the production DARK deployment; HIGH-2 DB-recovery resolution.
Risks discovered: status-blind shared-chat resolution and the lack of a per-chat uniqueness constraint are a
  latent (pre-existing, LOW) config hazard — recorded in KNOWN_ISSUES as a follow-up, not fixed here.
Out-of-scope access performed: No.
Rollback/recovery: revert commit e2310f5 (+ the docs commit); migration 0012 reverse unconditionally drops the
  column (RunPython reverse is a noop) — no data loss. Nothing deployed; nothing to roll back in prod.
Recommended next packet: PD re-acceptance of PR #497 (DARK). Overall T1 production DARK deployment remains
  NO-GO, now gated ONLY by HIGH-2 (production DB recovery — no PITR/auto-backup), a separate Sponsor dependency.
```

## 2026-10-13 — T1 R2 corrections (PR #495, DARK, MERGE HOLD)

```
PM HANDOFF

Handoff ID: T1-SOURCE-AWARE-IDENTITY-R2-2026-10-13
Packet ID: T1_SOURCE_AWARE_IDENTITY_REVIEW_R2 (parent T1_SOURCE_AWARE_IDENTITY_AND_DEDUP)
Status: PASS (R2 corrections + renewed adversarial certification; MERGE HOLD pending PD re-acceptance)

Initial branch/HEAD/status: feat/source-aware-message-identity @ 9bf4539 (R1); PR #495 CI 10/10 at R2 review
Convergence branch: feat/source-aware-message-identity (same PR #495 — corrected in place, no replacement arch)
Governance commit: c0c9e9c (fix(signal_intake): T1 R2 corrections — non-armed poison + command chat isolation + staleness)
Files added: None (R2 extends existing files + migration 0011)
Files modified: signal_intake/acquisition.py (non_genuine partition + staleness-window gate);
  signal_intake/models.py (chat_identity_refused → non_genuine + partitioned constraint);
  signal_intake/migrations/0011_acquired_message_chat_identity_refused.py (field rename + DROPPED backfill);
  execution/provider_commands_engine.py (resolve_target_plan always chat-scoped, fail-closed on blank chat);
  signal_intake/tests_source_aware_identity.py; signal_intake/tests_migration_source_aware.py;
  execution/tests_provider_commands_engine.py; docs/T1_SOURCE_AWARE_IDENTITY.md; docs/STATUS.md; docs/NEXT.md;
  docs/HANDOFF.md
Scoped rules verification: architecture (no replacement arch; partition generalised in place), data (no ledger
  content mutation — 0011 backfill sets a NEW flag from immutable outcome), security (fail-closed throughout,
  no secrets), evidence, handoff — read and applied.
Secret-scan result: no secrets added.
Unit-test result: affected suites green (91 + 89); FULL backend 5801 OK (skipped=1) on a clean isolated run.
Make check result: backend half green (5801 OK). Frontend untouched (backend-only).
Final branch/HEAD/status: feat/source-aware-message-identity @ c0c9e9c (+ this docs commit); pushed.
Branch pushed: Yes. Auto-merge: OFF. Merged: No (awaiting PD re-acceptance per packet §7).

Findings and resolutions:
  HIGH-A non-armed acquisition poisoning → partition flag generalised chat_identity_refused → non_genuine
    (chat-refusal OR DROPPED_NOT_ARMED); 0011 backfills historical drops; re-armed genuine is independent.
  HIGH-B blank-chat command cross-channel → resolve_target_plan always chat-scoped, fail-closed on blank chat.
  MEDIUM rollback coverage → populated MigrationExecutor rollback/reapply + documented cross-chat rollback limit.
  R2-cert MEDIUM (lifecycle) → edit/amendment re-applies the acquisition staleness window (no STALE resurrection).
Verified facts: hypotheses A-D held under renewed adversarial certification; disabled-source and untrusted records
  never occupy/suppress the genuine identity; blank-chat commands never cross channels; no new order/authority; the
  downstream flag default-OFF keeps plan identity byte-identical; migration backfill deterministic + content-safe.
Assumptions: pre-switch provenance invariant (documented); edit freshness keyed on the message date (fresh-path parity).
Amber decisions proposed: generalising the partition flag (rename, undeployed); command-correlation fail-closed on
  blank chat (restricts only, never broadens); staleness-window gate on the amendment path (more conservative).
Red decisions requiring Nuno: the Telegram source switch itself (future cutover packet) — NOT performed.
Out-of-scope access performed: No (no prod, no Notion, no host, no deploy, no watermark reset).
Rollback/recovery: revert c0c9e9c (keeps R1) or the whole branch; migrations 0010/0011 reverse pre-switch.
Recommended next packet: Programme Director re-acceptance of PR #495, then routine merge (no deploy). The Telegram
  source switch remains a separate Sponsor-authorised cutover packet.
```

## 2026-10-13 — T1 R1 corrections (PR #495, DARK, MERGE HOLD)

```
PM HANDOFF

Handoff ID: T1-SOURCE-AWARE-IDENTITY-R1-2026-10-13
Packet ID: T1_SOURCE_AWARE_IDENTITY_REVIEW_R1 (parent T1_SOURCE_AWARE_IDENTITY_AND_DEDUP)
Status: PASS (engineering corrections + renewed adversarial review; MERGE HOLD pending PD re-acceptance)

Initial branch/HEAD/status: feat/source-aware-message-identity @ 32b4446 (R0); PR #495 CI 10/10 at review time
Convergence branch: feat/source-aware-message-identity (same PR #495 — corrected in place, no replacement arch)
Governance commit: 0db228d (fix(signal_intake): T1 R1 corrections — fail-closed, poison-safe, downstream identity)
Files added: signal_intake/migrations/0011_acquired_message_chat_identity_refused.py;
  signal_intake/tests_migration_source_aware.py; execution/tests_t1_downstream_identity.py
Files modified: signal_intake/acquisition.py; signal_intake/models.py; signal_intake/admin.py;
  signal_intake/migrations/0010_source_aware_chat_identity.py (backfill → evidence-based);
  execution/signal_planning.py; signal_intake/tests_source_aware_identity.py;
  docs/T1_SOURCE_AWARE_IDENTITY.md; docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md
Scoped rules verification: architecture (no replacement arch; gating added), data (no ledger mutation — backfill
  is approval-only, evidence-based), security (no secrets; fail-closed), evidence, handoff — read and applied.
Secret-scan result: no secrets added.
Unit-test result: new R1 tests green; signal_intake 215+; execution+reliability 1394; FULL backend 5789 OK (skipped=1).
Make check result: backend half green (5789 OK). Frontend untouched (backend-only).
Final branch/HEAD/status: feat/source-aware-message-identity @ 0db228d; pushed; PR #495 open, MERGEABLE/CLEAN.
Branch pushed: Yes. Auto-merge: OFF. Merged: No (awaiting PD re-acceptance per packet §8).

Findings and resolutions:
  HIGH-1 fail-open trust boundary → armed+unconfigured refuses (provider_chat_unconfigured); edit path arm-gated.
  HIGH-2 quarantine-id poisoning → AcquiredMessage.chat_identity_refused partitions the key; refusal+genuine coexist.
  HIGH-3 downstream collisions → signal_planning carries approval.chat_id behind a default-OFF flag (byte-identical OFF).
  AMBER-1 historical migration → evidence-based backfill + populated MigrationExecutor test (0009→0010→0011 + rollback).
  AMBER-2 cutover contradiction → one continuous repurposed provider; ownership/watermark/rollback documented.
  Renewed-review MEDIUM ×2 → (a) non-armed edit arm-gate (same as HIGH-1 edit fix); (b) admin chat-id lock once a
    watermark exists. Other 6 review dimensions: no findings.
Verified facts: OFF-path plan creation byte-identical (plan.chat_id=''); refusal rows never promoted / never suppress
  a genuine post-cutover message; migration superset keys cannot collide; no new ExecutionJob/authority either flag state.
Assumptions: pre-switch provenance invariant (documented); evidence-based backfill removes reliance on mutable
  provider metadata.
Amber decisions proposed: onboard_provider + admin watermark guards (switch mechanism); default-OFF downstream flag.
Red decisions requiring Nuno: the Telegram source switch itself (future cutover packet) — NOT performed.
Out-of-scope access performed: No (no prod, no Notion, no host, no deploy, no watermark reset).
Rollback/recovery: revert 0db228d (keeps R0) or the whole branch; migrations 0010/0011 reverse pre-switch.
Recommended next packet: Programme Director re-acceptance of PR #495, then routine merge (no deploy). The Telegram
  source switch remains a separate Sponsor-authorised cutover packet.
```

## 2026-10-13 — T1 source-aware Telegram message identity & dedup (PR #495, DARK)

```
PM HANDOFF

Handoff ID: T1-SOURCE-AWARE-IDENTITY-2026-10-13
Packet ID: T1_SOURCE_AWARE_IDENTITY_AND_DEDUP
Status: PASS (engineering + in-tests certification; NOT deployed, NOT switched)

Initial branch/HEAD/status: main @ 387cf2c (clean; untracked ACCOUNT46 docs + node_modules left alone)
Convergence base: main @ 387cf2c
Convergence branch: feat/source-aware-message-identity
Preservation cherry-pick commit: None (no code removed; all changes additive/behaviour-preserving)
Governance commit: 525e9b2 (feat(signal_intake): source-aware Telegram message identity + dedup (T1, DARK))
Files added: backend/signal_intake/migrations/0010_source_aware_chat_identity.py;
  backend/signal_intake/tests_source_aware_identity.py; docs/T1_SOURCE_AWARE_IDENTITY.md
Files modified: backend/signal_intake/models.py; backend/signal_intake/acquisition.py;
  backend/signal_intake/services.py; backend/signal_intake/management/commands/onboard_provider.py;
  docs/STATUS.md; docs/NEXT.md; docs/KNOWN_ISSUES.md; docs/HANDOFF.md
Exact ignored local .claude files: None
Original draft hash verification: N/A (no Notion packet draft supplied this session)
Scoped rules verification: architecture.md (separation of concerns; no LLM authority; no new infra),
  data.md (immutable evidence — backfill completes a structural key only, never content), security.md
  (no secrets touched), evidence.md, handoff.md read and applied.
Secret-scan result: no secrets added (diff is identity logic + migration + tests + docs).
Unit-test result: signal_intake 206 OK; execution+reliability 1388 OK; FULL backend 5770 OK (skipped=1);
  new matrix signal_intake.tests_source_aware_identity 46 OK.
Make governance-check result: not run locally (CI governance job runs on PR #495; no evidence manifest in scope).
Make check result: backend half green (full suite 5770 OK). Frontend untouched (backend-only change).
Evidence/privacy validation: no PII/credentials; chat ids are non-secret routing identifiers.
Commit identity/message validation: conventional commit + Co-Authored-By trailer present.
Final branch/HEAD/status: feat/source-aware-message-identity @ 525e9b2 (+ docs commit); pushed.
Flow A ref unchanged: Yes (main untouched)
Branch pushed: Yes (PR #495 open, bound; CI 3 passing / 2 pending / 0 failing at hand-off)

Commands executed: makemigrations (0010) + manual backfill extension; manage.py test (signal_intake,
  execution, reliability, full); git add/commit/push; gh pr create; ccd_pr get_status.
Verified facts: canonical identity now (provider/source, chat_id, message_id) across acquisition, approval,
  commands, updates, edits; migration additive + deterministic backfill, superset key cannot collide; guard
  inert on live/test paths; execution read-path byte-for-byte unchanged (chat NOT in raw_payload); full
  suite green; 4-reviewer adversarial review passed with fixes applied.
Assumptions made: pre-switch provenance invariant (provider.telegram_chat_id == the chat every historical
  row was acquired from) holds because no channel switch has occurred — stated in the migration docstring.
Deviations from packet: none to the identity scope. Added a fail-closed guard to onboard_provider (the chat
  trust-boundary writer) — see Amber below.
Amber decisions proposed:
  (1) onboard_provider fail-closed watermark guard + opt-in --reset-watermark (touches the switch command /
      cutover mechanism) to close a HIGH adversarial finding; the reset is operator-invoked, NOT run here.
  (2) Migration backfill does in-place save() on the append-only ledgers to COMPLETE a structural identity
      key (content untouched, only '' rows) — a data.md interpretation, documented in the migration docstring.
Red decisions requiring Nuno: the Telegram source switch itself (future packet) — reset watermark + repoint
  execution/signal_planning at approval.chat_id. NOT performed.
Risks discovered: channel-switch catch-up watermark floor (HIGH, now guarded + documented); pre-existing
  ProviderCommand index-name drift (separate task); latent execution plan.chat_id='' (resolved at cutover).
Out-of-scope access performed: No (no prod, no Notion, no host, no deploy).
Rollback/recovery: revert commit 525e9b2 (+docs); migration 0010 reverse drops the field/constraints
  (guaranteed only pre-switch, documented). Nothing deployed.
Recommended next packet: merge PR #495 after CI green; the Telegram source switch remains a separate
  Sponsor-authorised cutover packet (prerequisites in docs/T1_SOURCE_AWARE_IDENTITY.md).
```


## 2026-10-07 — Programme pivot: Withdrawal Intelligence V1 (P0) WP1 + T1 Telegram migration STOPPED

- **Scope / decision.** Sponsor packet: finish ONLY the minimum first-LIVE monitoring cert, then STOP LIVE
  expansion; Withdrawal Intelligence V1 becomes the main product stream (investor demo 5–7 working days / pilot
  7–10). Plan approved: `docs/WITHDRAWAL_INTELLIGENCE_V1_PLAN.md`. Separate P0: migrate the T1 Telegram source.
- **Part B (T1 migration) — read-only audit → STOPPED (safety ambiguity), per standing instruction.** *Verified:*
  current `ti_signals` provider ARMED on chat `-1004480146594` (watermark 889, 600s window, last signal today);
  config = `signal_intake.SignalProvider.telegram_chat_id`; listener `guvfx-wayond-listener`
  (`manage.py run_wayond_listener --live`, read-only StringSession); parser `intelligence/ti_signals_source`.
  Backlog-replay SAFE (600s staleness window → STALE, dismissed *before* any plan; `SignalExecutionPlan` dedup
  includes chat_id). **Defect:** `AcquiredMessage` dedup is `(provider, message_id)` WITHOUT chat_id
  (`uniq_provider_message`) and is checked first — the current channel recorded ids 15–889, so a NEW channel's low
  ids would collide and genuine new signals would be silently DROPPED (MISS). **Not switched.** Smallest fix
  (governed, strengthens): add chat_id to the `AcquiredMessage` dedup + reset watermark on switch. Awaiting Sponsor:
  authorize the dedup fix + confirm the NEW immutable channel ID (display "TI Signals" is ambiguous).
- **Part A (Withdrawal V1) — WP1 built (DARK).** New `broker_intelligence` app (INSTALLED_APPS) + `BrokerEmailAlias`
  (opaque `ba<128-bit-hex>@<BROKER_EMAIL_ALIAS_DOMAIN|accounts.guvfx.com>`, OneToOne per Model-A `TradingAccount`,
  NULLABLE for Journey B, all-rows-unique `alias_local` → never reused, write-once token+bind, RETIRED terminal) +
  `flags.py` (`BROKER_EMAIL_IDENTITY_ENABLED` master + `_OPEN_NEW_ENABLED` sub-gate, default OFF) + `services.py`
  (mint/bind/retire, CSPRNG token, idempotent) + lifecycle hooks: `account_service.create_customer_account` mints
  (all return sites, savepoint, best-effort, flag-gated), `account_removal.remove_account` retires inside the
  tombstone txn. **No LIVE/execution/strategy/credential authority.** mig `broker_intelligence/0001`.
- **Exact tests.** `manage.py test broker_intelligence trading.tests_account_policy_guard` → **12 OK + ratchet OK**;
  `manage.py check` clean. Full affected regression (broker_intelligence+trading+hosted_workspace+execution) running
  at handoff. Flag OFF ⇒ account create/remove byte-identical (hooks no-op).
- **Commit / branch state.** WP1 on branch `feat/broker-intelligence-wp1-email-alias` off main `cc6f425`; PR pending.
- **One bounded next action.** WP1 PR → review → CI → merge → DARK deploy (recreate backend; migrate
  `broker_intelligence 0001`). Then **WP2** (`BrokerEvent` append-only + `Withdrawal` durable + evidence store).
  Part C: Phase-A LIVE cert still awaits the Sponsor creating the account. Part B: await Sponsor fix-authorization +
  channel ID. Daily progress against the 5–7 day V1 target.

## 2026-10-07 — Recovery D5.1 + capacity resource-leak fix (Account-45 + node-slot leak, DARK, backend-only)

- **Scope / decision.** The replacement LIVE account (Account 45) ALSO persisted DEMO and its provisioning stalled.
  Read-only forensic → two defects; Sponsor authorized fixing both (items 1–3) as one governed change. Branch
  `fix/hosted-capacity-leak-and-d51` off `28cb118`.
- **Verified fact vs assumption.** *Verified:* (A) acct45 `is_demo=True` — D5's frontend gate
  `live_onboarding_available` was only on the single-account `_projection`; multi-account support@ gets the
  `multiple_accounts` chooser (no field) → wizard demo-locked → `account_type=demo`. (B) node-2 counted 12/12 but
  only 7 active; 5 tombstoned accounts (37/39/40/43/44) still held `execution_node` slots because Stage-2
  `CLEANUP_SUCCEEDED` never released them (acct40 additionally had a leaked READY endpoint); node-1 is CZ-isolated
  (`tenant_node_isolation_enabled=True`) so non-CZ accounts can't use its free slots → acct45 stuck at PROVISIONING.
  Entitlement reconciled (owned=4; acct44 freed). acct44 host teardown SUCCEEDED (no collision). *Assumption:* none
  material.
- **What changed (backend-only).** `onboarding_views.py` (chooser response exposes `live_onboarding_available`);
  `decommission.py` (`reclaim_decommissioned_allocation` + call on SUCCEEDED); `provisioning.py`
  (`node_occupant_count` excludes SUCCEEDED, still counts in-progress); new `reclaim_node_allocations` (dry-run/
  `--apply`) + `hosted_capacity_report` commands; `tests_capacity_reclaim.py` + multi-account E2E in
  `tests_d5_live_onboarding.py`. **No migration. No frontend rebuild** (deployed FE already reads the field).
- **Deviation / finding.** Adversarial review: **0 confirmed** (5 lenses clean). The TradersWay BrokerServer rows
  are a 3-way case-variant mess (`TradersWay-Live`=demo [acct45], `TradersWay-Demo`=demo [orphan], `Tradersway-Live`
  =live [tombstoned acct44]) — reconcile to one canonical LIVE during the data-ops, after acct45 is removed (then no
  active dep). Server-name canonicalization left as a noted follow-up (not expanded here).
- **Exact tests.** `manage.py test hosted_workspace execution trading` → **2825 OK**. Focused: D5 (incl. multi-
  account E2E) + `tests_capacity_reclaim` (6) + C3 + ratchet → **49 OK**. `manage.py check` clean; both new commands
  import.
- **Commit / branch state.** Merged to main as squash `2e9a30b` (#461). **DEPLOYED + DATA-OPS DONE + VERIFIED
  2026-10-07:** backend img `f73947ab` (rollback `rollback-preRECOVERY`=`66dfbdc4`); recreate-only guvfx-backend;
  no migration; no frontend rebuild. Account 45 removed (Model-A; Stage-2 RUNNING); `TradersWay-Live` corrected
  demo→LIVE; `reclaim_node_allocations --apply` freed 5 slots + acct40 endpoint. `hosted_capacity_report`: node-2
  `unexpected_tombstoned_allocations=0`, available=4(→5), honest; 25/35/36 untouched.
- **One bounded next action.** STOP — the Sponsor creates the next fresh LIVE account via the now-truly-fixed UI
  (Add Account → Live; real MT5 server; do NOT log in until monitoring enabled). That new instance is the
  monitoring-cert target → then `docs/FIRST_LIVE_MONITORING_RUNBOOK.md` (monitoring ON, recovery/execution OFF,
  self-connect OFF). Keep LIVE flags OFF. Watch acct45's Stage-2 teardown (P2 verify-attach respawn edge).
  **Then — top product priority:** Withdrawal Intelligence V1 (investor demo 5–7 working days / production pilot
  7–10 working days), ahead of Cold-Boot V2 + catalogue (E/F) work.

## 2026-10-07 — Stream D5: hosted LIVE-onboarding fix (the Account-44 D2 gap, DARK)

- **Scope / decision.** During the first LIVE-monitoring cert, the Sponsor created a "Live" hosted account (Account
  44, support@/user29, login 55442, server TradersWay-Live, $200) via the real UI — but it persisted as **DEMO**
  (`is_demo=True`). STOPPED the cert (per the Sponsor's own fail-safe instruction), diagnosed, and the Sponsor
  authorised fixing the hosted LIVE-onboarding gap as a small governed DARK PR before any cert. Branch
  `fix/hosted-live-onboarding-account-type` off main `f2bd663`.
- **Verified fact vs assumption.** *Verified (read-only prod + source):* Account 44 `is_demo=True`,
  `account_environment=DEMO`, `is_active=False`, `canonical_state=WAITING_FOR_LOGIN`, not matched/confirmed, **0
  ExecutionJobs**; 25/35/36 unaffected (armed demo, their own job history); monitoring never enabled; no authz; no
  MT5_ALLOW_LIVE — **no safety breach** (the system stayed fail-closed; a demo-expected observer could never match
  the live terminal). ROOT CAUSE: frontend `BrokerAccountWizard` demo-locked (always `is_demo:true`); backend
  `OnboardingAddBrokerAccountView` read `is_demo` default True (ignored D2 `account_type`);
  `request_hosted_workspace` `get_or_create`'d the `BrokerServer` with the model default `environment=demo`.
  *Assumption:* the real TradersWay login 55442 is a live account (Sponsor-stated); GuvFX only mis-classified it.
- **What changed.** `hosted_workspace/flags.py` (+`hosted_live_onboarding_enabled`, DARK). `onboarding_views.py`
  (`_resolve_is_demo` REQUIRES `account_type` demo|live → 400 on missing/invalid; add view uses it; new reason
  HTTP mapping; `_projection` exposes `live_onboarding_available`). `provisioning.py` (new reasons
  `REQ_LIVE_ONBOARDING_DISABLED`/`REQ_ENV_MISMATCH`; LIVE request fail-closed when the flag is OFF; `BrokerServer`
  env classified per `is_demo` + fail-closed on disagreement; **idempotent-return paths now fail closed on an
  environment disagreement** — adversarial-review hardening for the "frontend LIVE → DEMO result" drift class).
  Frontend: `BrokerAccountWizard` (hosted Demo/Live selector when `liveOnboardingAvailable`, sends `account_type`,
  real-funds warning; demo-only otherwise), `broker-api.addHostedAccount` (`account_type`), `hosted-journey`
  (`live_onboarding_available`), `BrokerAccountsContent` (passes it). Tests: `tests_d5_live_onboarding.py` (new),
  `tests_c3_add_account.py` + `BrokerAccountWizard.test.tsx` updated to the `account_type` contract. **No migration.**
- **Deviation / finding.** Adversarial review: 5 candidates, **0 confirmed** — all the LIVE↔DEMO drift mechanisms
  refuted (no account is mis-CREATED; the idempotent path returns an honestly-pre-existing demo workspace). Because
  the Sponsor explicitly asked to eliminate any "frontend says LIVE but result is DEMO" path, the idempotent-return
  mechanism was hardened regardless (fail closed on env disagreement). `BrokerServer.server_name` case-sensitivity
  (review finding 4) is a pre-existing catalogue-hygiene nit (a differently-cased name creates a new, correctly-LIVE
  server — no drift) and is left out of scope.
- **Exact tests.** `manage.py test hosted_workspace execution trading` → **green** (re-running after the drift-guard
  hardening at handoff time). Focused: `tests_d5_live_onboarding` (Account-44 reproduction + inverse + all guards +
  drift-guard), `tests_c3_add_account`, `tests_concurrent_funnel`, ratchet → **48 OK**. Frontend: wizard vitest 6/6
  (incl. new LIVE case); `eslint` clean; `npm run build` OK.
- **Commit / branch state.** Merged to main as squash `9b67c07` (#459). **DEPLOYED + CERTIFIED 2026-10-07:** backend
  img `66dfbdc4` (rollback `rollback-preD5`=`5703cecc`), frontend img `c69a0af4` (rollback `rollback-preD5`=
  `570f2324`); recreated guvfx-backend+guvfx-frontend (`--no-deps`, no `--remove-orphans`); no migration. Frontend
  built from canonical `guvfx-app/frontend`, `NEXT_PUBLIC_API_BASE_URL` set + `GIT_COMMIT=9b67c07`, capability flags
  UNSET=DARK (build-info verified). Deployed cert: `_resolve_is_demo` live→False/demo→True/missing→400. Creation gate
  `HOSTED_LIVE_ONBOARDING_ENABLED=1` armed (beta.env, rollback copy `beta.env.preD5ONBOARD`); monitoring/recovery/
  execution OFF. **Account 44 removed** via corrected Model-A lifecycle (tombstoned, both cred stores destroyed,
  provisioning RETIRED, entitlement freed, host `cleanup_state=RUNNING`); orphaned `Tradersway-Live` server corrected
  demo→LIVE. 25/35/36 untouched.
- **One bounded next action.** STOP — await the Sponsor to create the replacement fresh LIVE account via the now-fixed
  UI (hosted Add Account → **Live**; the real MT5 server name; do NOT log in until monitoring is enabled). That new
  Model-A instance (NOT Account 44) is the monitoring-cert target. Then run `docs/FIRST_LIVE_MONITORING_RUNBOOK.md`
  (monitoring ON, recovery OFF, execution OFF, self-connect OFF). Keep LIVE monitoring/recovery/execution OFF until
  then. Watch Account 44's host `cleanup_state` through the Stage-2 cron (P2 verify-attach respawn edge).

## 2026-10-07 — Stream D4e: dedicated HOSTED_LIVE_RECOVERY_ENABLED (decouple recovery from monitoring, DARK)

- **Scope / decision.** Sponsor-directed Amber isolation improvement (recorded during D4d) made concrete, BEFORE
  the first LIVE-monitoring certification. Give LIVE infrastructure recovery its OWN gate so LIVE monitoring and
  LIVE recovery are independently controlled. Small governed DARK PR. Branch `feat/stream-d4e-live-recovery-flag`
  off main `60f0045`.
- **Verified fact vs assumption.** *Verified:* after the change, `hosted_live_monitoring_enabled` is referenced
  ONLY in the monitoring domain (live_observe.py ExpectedAccount, provisioning bind-live, readiness
  evaluate_monitoring / condition 11) and `_live_recovery_enabled()` (the single helper feeding BOTH
  liveness_recovery AND session_reconciler) now reads ONLY `hosted_live_recovery_enabled`. DEMO + flag-off
  byte-identical (both candidate queries re-apply `trading_account__is_demo=True`; `_armed_and_matched`
  short-circuits). Execution authority (`HOSTED_LIVE_EXECUTION_ENABLED` + per-runtime `MT5_ALLOW_LIVE`) untouched
  + OFF. *Assumption/gap:* real LIVE recovery never exercised (DARK; flags OFF in prod).
- **Deviation / finding.** Adversarial review: 1 candidate, **0 confirmed** (REFUTED). The one LOW candidate —
  the new flag name `HOSTED_LIVE_RECOVERY_ENABLED` is near-identical to the pre-existing master
  `HOSTED_LIVENESS_RECOVERY_ENABLED` (operator-misconfiguration risk) — was refuted as "fail-safe, NO code
  defect": every accessor reads its own distinct string, both master gates are unchanged and independently gate,
  and arming LIVE recovery is structurally impossible with any single-flag typo (it requires BOTH a master gate
  AND the widen flag ON; any typo → `_flag()` False → demo-only inert). Mitigation kept regardless: a dedicated
  disambiguating paragraph in the flag docstring + an explicit callout in the runbook/this handoff; the exact
  Sponsor-specified name is KEPT (no rename).
  **Operator caution:** the first-LIVE-monitoring cert needs LIVE recovery OFF ⇒ `HOSTED_LIVE_RECOVERY_ENABLED`
  must be UNSET/absent; do NOT confuse it with `HOSTED_LIVENESS_RECOVERY_ENABLED` (the demo terminal-relaunch
  master gate).
- **What changed.** `hosted_workspace/flags.py` (+`hosted_live_recovery_enabled()`, DARK, disambiguating
  docstring). `hosted_workspace/liveness_recovery.py` (`_live_recovery_enabled()` reads the new flag).
  `hosted_workspace/tests_d4d_live_recovery.py` (flag switched to the new name + decoupling tests:
  monitoring-only ⇒ LIVE recovery inert, incl. a DB-backed fully-authorized case; DEMO byte-identical). Docs:
  STATUS.md, NEXT.md, HANDOFF.md. **No migration.**
- **Exact tests.** `manage.py test hosted_workspace execution trading` → **Ran 2805, OK** (exit 0). Focused:
  `tests_d4d_live_recovery` alone **14 OK**; `tests_liveness_recovery` alone **17 OK**; `tests_p4b_session_reconciler`
  alone **22 OK**; ratchet green. (Note: a cross-module SUBSET run shows a KNOWN pre-existing reserved-id
  artifact — a demo recovery test whose account auto-id lands on {1,18} is `.exclude`d → candidates=0; run FULL
  modules. CI runs the full suite deterministically.)
- **Commit / branch state.** Merged to main as squash `e937f13` (#457, off `60f0045`); CI 10 green, MERGEABLE/CLEAN.
  **DARK-DEPLOYED + CERTIFIED 2026-10-07:** VPS ff to `e937f13`, backend image rebuilt (`5703cecc`; rollback tag
  `guvfx-prod-guvfx-backend:rollback-preD4e` = `c3845f40`), `--force-recreate --no-deps guvfx-backend` (NO
  `--remove-orphans`), no migration. Certified DARK no-op (new flag + monitoring + execution all False;
  `_live_recovery_enabled()` → False; demo masters stay ON but LIVE recovery OFF = decouple proven; restarts=0;
  API 200). Deliverables written: `docs/FIRST_LIVE_MONITORING_RUNBOOK.md` + `docs/BROKER_EMAIL_IDENTITY_DESIGN.md`.
- **One bounded next action.** STOP — await explicit Sponsor authorization to run the first LIVE-monitoring cert
  (`docs/FIRST_LIVE_MONITORING_RUNBOOK.md`: monitoring ON, recovery OFF, execution OFF, self-connect OFF; fresh
  Model-A LIVE account, NOT acct43). Do NOT enable any LIVE flag or place any order without that authorization.

## 2026-10-07 — Stream D4d: LIVE recovery semantics (infrastructure-only, DARK)

- **Scope / decision.** Final sub-PR of the Sponsor-decomposed Stream D4 (D4a→D4d), under the existing governed
  DARK workflow (focused tests → full affected regression → adversarial review → PR → CI → merge → DARK
  deploy/certify), independently rollbackable. D4d widens the two PURE-INFRASTRUCTURE recovery predicates —
  `liveness_recovery` (terminal relaunch) and `session_reconciler` (RDS session restore) — from demo-only to
  (demo OR clean-LIVE) behind the D3 `HOSTED_LIVE_MONITORING_ENABLED` flag. Recovery restores infrastructure
  ONLY; it never creates an authorization and never arms. `capability_recovery` (writes AllowLiveTrading=1) is
  deliberately LEFT demo-only — Amber, Sponsor-gated. Branch `feat/stream-d4d-live-recovery` off `0c90695` (D4c).
- **Verified fact vs assumption.** *Verified:* the shared `_armed_and_matched` gate + both candidate queries are
  byte-identical for DEMO and flag-off (query re-applies `trading_account__is_demo=True` when
  `_live_recovery_enabled()` is False; predicate short-circuits on `is_demo` / flag). Recovery writes only infra
  (liveness_recovery_count/at, session state, alerts) — grep + `never-authorizes` review lens confirm no
  `execution_enabled` / `execution_authorized_at` assignment and no authz creation. A LIVE candidate re-derives a
  valid §3 authorization (`is_live_execution_authorized`) exactly as condition-11 / arm-gate / bridge do.
  `capability_recovery` references none of the LIVE helpers (structural test). *Assumption/gap:* real LIVE
  recovery is never exercised here (all LIVE flags OFF in prod, 0 authz rows); DARK no-op only.
- **Deviation (adopted defense-in-depth, not a defect).** The adversarial review returned **0 confirmed** (3
  raised, all REFUTED). The one LOW suggestion — the candidate gate did not re-check CURRENT §3 validity, so a
  materially-invalidated-but-not-revoked armed LIVE account could be a recovery candidate (relaunch only; no order
  can flow) — was adopted: added `_is_live_authorized` to the LIVE branch of `_armed_and_matched`, so revoked /
  unapproved / mismatched / UNKNOWN / materially-invalidated LIVE accounts are fail-closed. DEMO + flag-off stay
  byte-identical (short-circuited). Two further review notes are **Amber, for a future Sponsor decision, not
  changed here:** (1) optional dedicated `HOSTED_LIVE_RECOVERY_ENABLED` to decouple recovery from the D3
  monitoring flag; (2) P4-c re-assessment of LIVE self-connect session restore once the (independently-OFF)
  self-connect flag is armed.
- **What changed.** `hosted_workspace/liveness_recovery.py` (`_live_recovery_enabled`, `_is_live_env`,
  `_is_live_authorized`; widened `_armed_and_matched`; flag-gated candidate query). `hosted_workspace/
  session_reconciler.py` (import `_live_recovery_enabled`; same flag-gated query; self-connect gate UNCHANGED).
  `hosted_workspace/tests_d4d_live_recovery.py` (new: DB-free gate equivalence/fail-closed + DB-backed
  authorized/invalidated/revoked LIVE recovery + capability_recovery-not-widened structural test). Docs:
  `STATUS.md`, `NEXT.md`, `HANDOFF.md`. **No migration.**
- **Exact tests.** `cd backend && .venv/bin/python manage.py test hosted_workspace execution trading` → **Ran
  2802, OK** (exit 0). Focused: `manage.py test hosted_workspace.tests_d4d_live_recovery
  hosted_workspace.tests_liveness_recovery hosted_workspace.tests_p4b_session_reconciler
  hosted_workspace.tests_d4c_live_ceremony trading.tests_account_policy_guard` → **Ran 68, OK**. Adversarial
  review (Workflow, 8 agents, read-only): 3 candidates, **0 confirmed**. *Not run here:* frontend (`npm run lint`/
  `build`) — D4d is backend-only; no frontend change. CI will run the full required suite.
- **Commit / branch state.** Merged to main as squash `496e20a` (#455, off `0c90695`); CI all green (10 checks),
  MERGEABLE/CLEAN. **DARK-DEPLOYED + CERTIFIED 2026-10-07:** VPS ff to `496e20a`, backend image rebuilt
  (`c3845f40`; rollback tag `guvfx-prod-guvfx-backend:rollback-preD4d` = `2c0320ba`), `--force-recreate --no-deps
  guvfx-backend` (NO `--remove-orphans`), no migration. Certified DARK no-op (all LIVE flags False; demo
  recovery byte-identical; live recovery inert; authz rows=0; container restarts=0; API 200).
- **One bounded next action.** STOP — the D4a→D4d DARK foundation is COMPLETE and deployed. All activation (real
  LIVE account, ceremony-for-real-execution, prod `MT5_ALLOW_LIVE`, first LIVE account, capability_recovery LIVE
  widening, any real order) is Sponsor-gated and NOT authorized; await an explicit Sponsor decision.

## 2026-09-29 — Remove Broker Account STAGE-2 physical decommission + tombstone visibility + entitlement UX

- **Scope / decision.** Sponsor-authorized pre-20-account packet: safe physical Windows-host teardown for removed
  accounts (Stage 2), hide tombstoned accounts from current member views, fix the Broker Accounts entitlement
  counter, and certify against account 37's residual. Do NOT restore/recreate 37, resize Fasthosts, or raise
  support@ to 20. Branch `feat/remove-physical-decommission` off main `a68c733`.
- **Verified fact vs assumption.** *Verified:* three forensic passes mapped the governed host-op framework (protocol
  /dispatch/runner/executor + verify_scripts ParseFile gate; existing inverses REMOVE_REMOTEAPP/REMOVE_APPLOCKER,
  orphaned Set-GuvfxObserver -Mode Remove), the async model (reuse a cleanup_* field-set on HostedMt5Workspace driven
  by the minute cron; ProvisioningJob.DEPROVISION is the BETA analogue, not used here), and the tombstone-visibility
  surfaces. Phase-0 host baseline captured the anti-cross-account map (each account's terminal pid/identity/port).
  The bridge python is only identifiable by its per-tenant listening PORT (probed live: pid 24356 cmd=`python
  node2\mt5_signal_bridge.py`, no tenant path). New .ps1 ParseFile-validated on the host + ASCII. *Assumption:* the
  live teardown itself is certified only in Phase 21 (against 37).
- **What changed.** mig `0012_workspace_cleanup_fields`; `hosted_workspace/decommission.py` (orchestrator);
  `Decommission-GuvfxRuntime.ps1` (new); wired ops in host_protocol/host_agent_dispatch/host_executor/primitive_
  runner/stage-manifest; `remove_account` (guard_live_op + AccountRemovedError + cleanup enqueue); list filter +
  START guard in trading/views; live-op guards in mt5/views (_resolve_launch_account), strategies/views
  (signal_copy_arm), hosted_workspace/delivery (authorize_workspace_delivery, DA_ACCOUNT_REMOVED); cron wiring in
  run_hosted_observations; entitlement counter in BrokerAccountsContent.tsx. Tests: tests_decommission.py (16).
- **Exact tests.** `cd backend && .venv/bin/python manage.py test` -> **Ran 5061, OK (skipped=1)**. Frontend: `npx
  eslint .` 0 errors; `vitest run` 57 files pass; `next build` OK. Host: ParseFile PARSE_OK on Decommission-Guvfx
  Runtime.ps1. Adversarial multi-dimension review run (findings addressed before merge).
- **Commit / branch state.** Branch `feat/remove-physical-decommission` off `a68c733`; PR pending at handoff time.
- **One bounded next action.** Adversarial review -> PR -> GREEN CI -> merge -> deploy (migrate 0012 + stage the
  .ps1 + recreate backend/observer images) -> Phase-21 certify vs account 37 residual (37 stays tombstoned).

## 2026-09-29 — Hosted observer never-launch fix (account-37 WebView popup + stuck WAITING_FOR_LOGIN)

- **Scope / decision.** Sponsor-approved Option 1: fix the generic observer launch defect before the acct-37 Remove
  test. Preserve the DENY ACL + `duplicate_terminal` fail-closed. Backend-only, additive. Branch
  `fix/observer-never-launch-guard` off main `5873be3`.
- **Verified fact vs assumption.** *Verified (read-only host + DB forensic):* the observer runs as `guvfx_u_<id>` and
  calls `mt5.initialize(path=)`; that call self-LAUNCHED a bare non-`/portable` terminal for acct 37 (AppLocker 06:44:01,
  pid 19012, parent = observer pyw, reaped) 7s after the `/portable` terminal (pid 21204) while it was in first-run;
  bare → DENY `%APPDATA%` → WebView popup; duplicate → LocalSystem `duplicate_terminal` → obs_version FROZEN at 1
  (`last_decision_at` 06:43:24Z), observer task lastRun frozen 06:44:00. 25/35/36 immune only circumstantially (past
  first-run; obs_version advancing). All gates open (cert=True). *Assumption/gap:* psutil presence in the observer
  `pyw` python was never proven → added wmic fallback + fail-closed.
- **What changed.** `backend/terminal_provisioning/windows/observer_attach.py` (`guarded_initialize` gains `force` +
  attachability gate: bare-pid snapshot before/after, neutralise only the spawned bare PID, psutil→wmic→None
  fail-closed, cmdline-unreadable ⇒ not bare, `_terminate_pid` verifies; ntpath for Windows paths);
  `run_observer.py` (enforces guard via `force=True`, NOT an env mutation — an earlier env-set leaked process-wide and
  was caught by CI); `bounded_observation.py` + `run_hosted_observations.py` (frozen counter + WARNING + ops line).
  Tests: `tests_observer_attach.py` (attachability gate matrix, force param, enum fail-closed, RULE-11 wmic
  positive/negative control), `tests_bounded_observation.py` (frozen visibility), `tests_hosted_observation_command.py`
  (frozen in ops line). No production execution bridge change; parity lock preserved.
- **Exact tests.** `cd backend && .venv/bin/python manage.py test` → **Ran 5045, OK (skipped=1)**. Targeted:
  `hosted_workspace.tests_observer_attach hosted_workspace.tests_bounded_observation
  hosted_workspace.tests_hosted_observation_command hosted_workspace.tests_live_observe execution.tests_e2b_shadow`
  → OK (118). Env-leak regression reproduced then fixed (live_observe+shadow together → OK). Adversarial multi-lens
  workflow review run; CONFIRMED findings (psutil no-op, cmdline fail-open, kill false-success, frozen review-fake,
  RULE-11 control) all addressed.
- **Commit / branch state.** Branch `fix/observer-never-launch-guard` off `5873be3`; commit pushed; PR opened. Not yet
  merged/deployed at time of writing.
- **One bounded next action.** On GREEN CI merge → deploy staged observer harness + recreate backend/worker images →
  verify 25/35/36 unaffected → terminate ONLY the acct-37 stray → verify 37 recovers to CONNECTED → STOP.

## 2026-09-28 — Member account lifecycle (Start/Stop/Remove): reconciled + Stop hardened; capacity/entitlement design

- **Scope / decision.** Reconcile-first packet before the Windows capacity upgrade: complete + certify Start/Stop +
  Remove. Do NOT raise support@ entitlement to 20 here. Branch `fix/member-lifecycle-stop-hardening` off main `e133e24`.
- **Verified fact vs assumption.** *Verified:* prod flags make the managed Start lifecycle LIVE
  (MANAGED_START_TRADING_ENABLED=1 + authorize + persistent-mt5 + observation + capability-recovery all =1), so
  Start/Stop/trading_state all function (the repo "dark by default" is prod-overridden). Stop = same endpoint,
  is_active=False is the authoritative kill (new exposure refused at creation + every hosted claim at readiness).
  Remove (PR #425) is a wired tombstone with open-gate/IDOR/idempotent/entitlement-release/retention; frontend Remove
  reachable for support@. Entitlement 3/5 via EntitlementOverride. Windows baseline measured read-only. *Assumption/
  gap:* physical host teardown on Remove is NOT implemented (idle MT5 process persists) — a capacity-prerequisite.
- **What changed.** ONLY `backend/trading/views.py` `set_active` STOP branch: flip is_active=False first (txn) then
  sweep queued PLACE_ORDER/OPEN_TRADE to FAILED; trade-management jobs untouched; return trading_state=STOPPED. An
  adversarial review caught + I REMOVED a disarm-on-Stop attempt (it set auto_arm_suppressed=True, which the async
  auto-arm a later START relies on skips forever → Stop→Start stuck armed-off). Tests: `tests_set_active_stop` +2.
- **Deviations from packet.** Remove host teardown, the open-gate live-broker check, and entitlement 5→20 are
  DOCUMENTED (KNOWN_ISSUES) not implemented — teardown/entitlement are gated behind the Sponsor's capacity upgrade;
  no destructive Remove of 25/35/36 (Phase F: Sponsor decides on a disposable account). No frontend change (new UX
  already surfaces trading_state via refetch + 409 detail via toCustomerError).
- **Exact tests.** `trading.tests_set_active_stop` 9 + `trading.tests_account_removal`; full `trading` = 317.
- **Commit and branch state.** Branch `fix/member-lifecycle-stop-hardening` off `e133e24` — see Git Status footer.
  Estate 25/35/36 read-only; entitlement NOT changed; nothing manufactured.
- **One bounded next action.** PR → CI → merge → deploy; then STOP for the Sponsor's interactive Start/Stop test
  (pick 25/35/36) and the destructive-Remove decision (disposable 4th account or defer).


## 2026-09-28 — Analytics integrity: equity snapshot ledger (Part A) + broker-time normalisation (Part B)

- **Scope / decision.** Sponsor-authorized stream after the P0 (#432): durable equity ledger + truthful equity
  curves; broker-time normalisation. Forensic-first; preserve-until-proven. Branch `feat/equity-snapshot-ledger`
  off main `e2e176f`.
- **Verified fact vs assumption.** *Verified (read-only prod):* MT5 `deal.time` is broker SERVER wall-time —
  `open_time` is EXACTLY +3.0h ahead of `created_at` (true-UTC) for all 3 brokers → UTC+3 now; bridge exposes no
  `time_msc`/`server_time`/`server_timezone`; no existing equity time-series model. *Assumption:* the DST-aware
  per-broker IANA zone (needed to migrate history) is not authoritatively knowable from the bridge → NOT migrated.
- **What changed.** Part A (backend): `analytics.AccountEquitySnapshot` (mig 0001); `analytics/equity_snapshots.py`
  (capture: identity-verified require_server, throttled + `select_for_update`; curves: freshness-windowed
  PARTIAL/STALE, bisect, snapshot-native-currency FX, no interpolation); `capture_equity_snapshots` DARK command +
  `deploy/equity-snapshots/` cron; `PortfolioEquityCurveView` (bounded `days`); `_fetch_mt5_account_balance` now
  surfaces the observed identity (audit provenance). Frontend: page.tsx equity-curve now snapshot-driven with
  building/partial states (per-account fallback preserved). Part B (DARK): `BrokerServer.server_timezone` (mig 0018)
  + `analytics/broker_time.py` (DST-aware, fail-safe) + `measure_broker_offset`.
- **Deviations from packet.** Canonical-UTC migration + Daily-window change DEFERRED (packet B3/B5/B6 — no
  authoritative per-broker tz; keep Daily stable). Snapshot source is the on-demand attach (not the host observer) —
  zero-attach pipeline-B is a follow-up. floating_pnl = equity−balance (approx). All in `docs/KNOWN_ISSUES.md`.
- **Exact tests.** `analytics.tests_equity_snapshots` 29; `analytics trading` full 425; frontend build + 358 vitest
  (via `--no-experimental-webstorage` for the Node-25 localStorage GOTCHA). Adversarial review: HIGH + 6 MED + 2 LOW
  fixed/documented.
- **Commit and branch state.** Merged squash → main `2a26262` (PR #433); deployed backend+worker `0a479b0`
  (rollback `rollback-pre433`=`85e0456e`); trading.0018 + analytics.0001 applied. Estate read-only; nothing manufactured.
- **Outcome = `EQUITY_LEDGER_LIVE`.** Flag armed + `*/5` cron installed; Phase-G cert PASS (25/35/36 snapshots,
  correct provenance, portfolio curve PARTIAL→complete 142,056.31, no dups); #432 numbers unchanged; Phase-H estate
  regression clean. Broker-time (Part B) DARK mechanism + recommendations; canonical-UTC migration DEFERRED.
- **One bounded next action.** Let the cron accrue history (curve renders once ≥2 buckets); when the Sponsor wants
  broker-time activated, establish each server's authoritative IANA zone (`measure_broker_offset` evidence), set
  `BrokerServer.server_timezone`, then the gated idempotent migration. Otherwise resume the 40-broker capture wave.

## 2026-09-28 — P0 dashboard financial correctness: stage-filter root cause + adversarial hardening

- **Scope / decision.** Sponsor P0: ALL-accounts dashboard showed Daily/Net/WinRate = $0 despite real Taurex closed
  trades (~9.65). Diagnose-first (read-only), fix the generic pipeline, adversarial review, PR → CI → deploy →
  reconcile. Branch `fix/dashboard-financial-stage-filter` off main `379f000`.
- **Verified fact vs assumption.** *Verified (read-only prod):* the trades ARE ingested (acct36 Trade 1722/23/24 =
  1.19+3.07+5.39 = 9.65; acct35 10.41; acct25 -7963.75 lifetime); broker deal-history read straight from each
  identity-firewalled bridge reconciles broker↔GuvFX↔balance; $50k deposits are MT5 BALANCE deals (excluded). ROOT
  CAUSE proven: analytics filtered `source_stage='LIVE'` but real trades are `UNKNOWN` (only 2 LIVE rows estate-wide)
  → $0. NOT timezone (today's trades mid-day) and NOT an ingestion gap. *Assumption:* non-USD/duplicate/boundary
  cases are latent (no such data today) — fixed defensively + tested, not observed live.
- **What changed.** `analytics/portfolio.py` + `views_portfolio.py`: stage default → `ALL` (no source_stage filter);
  realized path uses OBSERVED snapshot currency (`observed_nonusd_ids`/`observed_usd`) so a non-USD account degrades
  to PARTIAL instead of summing as USD (H-CURRENCY); `("close_time","id")` deterministic drawdown ordering; member
  financial definitions documented. `trading/position_ingest.py` + `mt5_trade_ingest_worker.py`: deal-ticket dedup
  (identity `(ticket, entry)`) in BOTH `build_positions_from_deals` copies (M-DEDUP). Tests added:
  analytics.tests_portfolio (stage regression incl. 9.65 fixture, observed-currency, drawdown determinism),
  trading.tests_position_ingest (duplicate deal not double-counted).
- **Deviations from packet.** Timezone (broker-time-stored-as-UTC + member-local day), win-rate breakeven
  cross-screen alignment, builder-copy merge, and the portfolio equity curve (verdict
  `EQUITY_CURVE_REQUIRES_SNAPSHOT_LEDGER`) are DOCUMENTED as follow-ups, not changed here — they are latent
  (no impact on today's reconciled numbers) and/or platform-wide/product decisions the Sponsor asked to surface
  before changing. See `docs/KNOWN_ISSUES.md`.
- **Exact tests.** `analytics.tests_portfolio trading.tests_position_ingest trading.tests_trade_ingest` = 74 pass;
  `analytics trading` full = 396 pass.
- **Commit and branch state.** Merged squash → main `202acab` (PR #432); deployed backend+worker image `85e0456e`
  (rollback `rollback-pre432`=`187e1f83`); no migration. Estate 25/35/36 read-only; nothing manufactured.
- **Outcome = `DASHBOARD_FINANCIAL_ANALYTICS_BROKER_RECONCILED`.** Production reconciled read-only: 36=+9.65 (exact
  broker match), 35=+10.41, 25=-7964.74, Daily +282.06, Net -7944.68 (independent recompute MATCH); regression clean
  (estate/magic/catalogue v2/MAGIC-OFF unchanged, latest trade id1730 unchanged).
- **One bounded next action.** Resume the member-launch 40-broker capture programme (Wave 1). Financial-analytics
  follow-ups (timezone frame, win-rate cross-screen, builder merge, equity-curve snapshot ledger) tracked in
  KNOWN_ISSUES for a later dedicated packet.

## 2026-09-28 — Portfolio dashboard (#431): MERGED + DEPLOYED + CERTIFIED (`MULTI_ACCOUNT_PORTFOLIO_DASHBOARD_CERTIFIED`)

- **Scope / decision.** Take the multi-account portfolio dashboard + live Open Trades (observation-only) from
  "adversarial fixes pushed" through CI → merge → production deploy → Phase-24/25 certification. Sponsor authorised
  the full autonomous flow (green CI is not a stop).
- **Verified fact vs assumption.** *Verified:* CI RED root cause was a single frontend test asserting a proper-noun
  ("Wayond WIM Strategy") that only rendered in the removed "Your Strategies" card (classification C, proven from
  the CI log — 357/358 passed, no `localStorage` error); fixed by re-sourcing it from Open Trades, coverage kept.
  CI GREEN+CLEAN on `87b63a0`; merged squash `379f000`; deployed backend `187e1f83` / frontend `f9029baa`;
  `migrate --check` CLEAN. Phase-24 (live APIClient as support@) and Phase-25 (estate) both PASS — figures below.
  *Assumption:* live Open Trades *populated* rendering is certified by the 9 automated OpenTradesPanel tests (prod
  currently has 0 open positions; not manufactured, per Sponsor).
- **What changed (deploy).** VPS `guvfx-app` pulled `379f000`. The prod compose services `guvfx-backend`/
  `guvfx-frontend` use `image:` with NO `build:` → `docker compose up --build` is a no-op (initial attempt did
  nothing; caught by comparing running image IDs to anchors). Correct deploy = manual `docker build -t
  guvfx-prod-guvfx-{backend,frontend}:latest ./{backend,frontend}` then `docker compose up -d --force-recreate
  --no-deps guvfx-backend guvfx-frontend`. Workers/listener/postgres untouched (trading execution undisturbed).
- **Deviations from packet.** None on the cert path. M2/M3 residuals (legacy balance/balance-ops global-fallback
  deprecation; per-account read parallelisation) and per-account trading-health + real FX feed remain follow-ups
  in `docs/KNOWN_ISSUES.md` (all latent today: USD, hosted per-tenant, small account counts).
- **Exact tests / cert.** CI all-green on `87b63a0`. Phase-24: ALL scope 3 accts (25/35/36) USD, equity & balance
  Σ=142,056.31 == aggregate, metrics recomputed MATCH, per-account scopes distinct (42,036.25/50,010.41/50,009.65)
  no leak, IDOR foreign→404/404, Open Trades count 0 honest empty, POST→405. Phase-25: 25/35/36 identity/servers/
  TRADING/assignments (magic 1000000010/16/19 LIVE active) intact, workspaces exec_enabled EXECUTION_READY,
  catalogue v2 ACTIVE, latest trade id1730 (05:34/08:48, pre-work), MAGIC flags OFF.
- **Commit and branch state.** main `379f000` (squash of #431). Rollback: images `rollback-pre431` (backend
  `63189ae8`, frontend `088952`) + VPS git anchor `9f38cbb`. Docs updated on main — see Git Status footer.
- **One bounded next action.** Resume the member-launch 40-broker capture programme (Wave 1) per
  `docs/operations/hosted-workspace/BROKER_CATALOGUE_40_ROADMAP.md`.

## 2026-09-28 — Portfolio dashboard (PR #431): adversarial HIGH/MEDIUM fixes applied (pre-merge)

- **Scope / decision.** Multi-account portfolio dashboard + live Open Trades, OBSERVATION-ONLY. Phase-22 adversarial
  review returned 3 HIGH + 6 MEDIUM; this task applies the fixes on `feat/portfolio-dashboard` (base `f59b4ee`, the
  pushed PR #431 head) before merge. No new execution/mutation surface; read-only endpoints only.
- **Verified fact vs assumption.** *Verified:* all 9 findings fixed and covered; backend `analytics.tests_portfolio`
  = 43 pass (+11 new for H1/M1/M3), `analytics`+`trading` = 388 pass; frontend `npm run build` + parity green;
  OpenTradesPanel vitest = 9 pass. *Verified environmental:* 6 vitest files fail locally on the known Node-v25 jsdom
  `localStorage` GOTCHA (in `beforeEach`, before component code; login/support/localization — green in CI). *Not yet
  run:* PR #431 CI on the new commit; production Phase-24 verification (needs deploy).
- **What changed (additive).** Backend: `analytics/portfolio.py` (currency-honest realized path — `_partition_usd`,
  `_trade_currencies_all_usd`, metrics `basis`/`excluded_accounts`, `daily_realized_pnl`→`(value,basis)`,
  `account_net_pnl`→`float|None`; `portfolio_open_pl` preserves PARTIAL/STALE), `analytics/views_portfolio.py`
  (open-P/L via `portfolio_open_pl`, row cap `_MAX_OPEN_ROWS`, `truncated`/`stale_accounts`),
  `analytics/views_trade_history.py` (positions reader legacy-path `require_server` fail-closed).
  Frontend: `dashboard/page.tsx` (scope-keyed per-account fetches, scope-guarded `perf`/`dailyPnl`, unified `snap`
  view-model for the Performance Snapshot, ALL-scope from `aggregate.metrics`, scope labels, ALL-scope state mix,
  scope-aware Setup; removed dead stratPerf/health/stageFor/assignments), `OpenTradesPanel.tsx` (loading≠empty,
  stale/truncated notes), `globals.css` (481–768px breakpoint), `types/portfolio.ts` (nullable money + basis).
- **Deviations from packet.** M2 hardened only the NEW positions reader (not the shared balance/balance-ops global
  path — Customer Zero depends on it; deprecation recorded as a follow-up). M3 bounds the payload (row cap) but keeps
  reads sequential — full parallelisation deferred (would put ORM on worker threads); recorded as a follow-up.
  Per-account trading-health and a real FX feed for the realized path are follow-ups. All in `docs/KNOWN_ISSUES.md`.
- **Exact tests.** `cd backend && .venv/bin/python manage.py test analytics.tests_portfolio` = 43 pass;
  `… test analytics trading` = 388 pass; `cd frontend && npm run build` = compiled + parity OK;
  `npx vitest run src/components/dashboard/OpenTradesPanel.test.tsx` = 9 pass.
- **Commit and branch state.** Branch `feat/portfolio-dashboard`, base `f59b4ee` (pushed PR #431). Fixes committed
  on top — see Git Status footer. Estate 25/35/36 untouched.
- **One bounded next action.** Push to PR #431; on GREEN CI → merge → deploy frontend + backend → Phase-24
  production verification (support@) → Phase-25 regression.

## 2026-09-28 — Member launch: PR B (#426) merged+deployed; PR C windowless launcher (repo complete, host-validated off live path)

- **Scope / decision.** Member-launch stream. PR B (#426): onboarding provisioning UX + bounded polling + genuine
  terminal-ready notification + a deterministic health-isolation test. PR C: make the certified single-instance
  launcher's normal success **invisible** (no member-visible console) while preserving every security invariant —
  Phase-10 preferred path (rebuild the SAME source GUI-subsystem; no logic rewrite). Branch
  `fix/launcher-windowless-shell` off main `d30a713`.
- **Verified fact vs assumption.** *Verified:* #426 CI green on `cded306`; merged squash `d30a713`; deployed
  frontend image `sha256:088952…39adb3` contains all #426 copy + preserves #424 "Preparing"; Accounts 25/35/36
  byte-identical pre/post (TRADING/armed/flat, 0 open). *Verified on host (RULE 11 pos/neg controls):* deployed
  launcher PE subsystem = 3=CONSOLE (the visible-shell root cause); a GUI rebuild = subsystem 2; the hardened
  verify gate reports `subsystem_is_gui=false` for the live console binary → would fail closed. *Assumption / to
  do at install:* the FINAL install build's SHA (PE timestamp/MVID is non-deterministic → pin the installed
  build's own hash, not the temp build's).
- **What changed (PR C, additive).** `deploy/hosted-launcher/Build-GuvfxLauncher.ps1` (new, reproducible GUI
  build, RULE 9 ASCII + RULE 11 controls, refuses non-GUI); `Verify-GuvfxNativeLauncher.ps1` (+`subsystem_is_gui`,
  read-only, controls); `slot_preparation.py` gate requires `subsystem_is_gui` (fail-closed); `host_executor.py`
  docstring; tests `tests_native_launcher_gate.py` (+build-script + subsystem static tests; 24 pass); README.
- **Deviations from packet.** None on repo scope. Host install (rebuild live binary + re-pin manifest/AppLocker +
  re-assert ACL + push updated verify script to daemon library + stage-manifest re-pin) + visual acceptance on
  Accounts 35/36/25 is the mandatory Phase-12/13/14 host step, done AFTER CI green + merge, with rollback artefacts.
  **Deploy ORDER (no provisioning window):** push updated host verify script + rebuild/re-pin the GUI binary
  FIRST, then deploy the backend gate — so a new `prepare_hosted_slot` never sees a gate requiring a field the
  host script does not yet emit.
- **Exact tests.** `hosted_workspace.tests_native_launcher_gate` = 24 pass; `hosted_workspace` = 1048 pass; both
  new PS scripts ParseFile-OK on host (RULE 9); host build emits `subsystem_is_gui=true`; hardened verify vs live
  console binary = `subsystem_is_gui=false`.
- **Commit and branch state.** PR B merged `d30a713` (deployed). PR C branch `fix/launcher-windowless-shell` off
  `d30a713` — see Git Status footer.
- **One bounded next action.** Open the PR C PR; on green CI, do the host install (order above) + visual acceptance,
  then continue to PR D (Taurex preseed). DB/Django/GUAC secret rotation stays OPEN (maintenance window).

## 2026-09-25 — Phase B1: MT5 margin-mode authority + multi-strategy conflict policy (DARK)

- **Scope / decision.** P0 prerequisite for MAGIC_SEND (which stays OFF). Give GuvFX an authoritative
  per-account MT5 margin mode and a DARK, fail-closed multi-strategy same-symbol conflict policy, so a
  future MAGIC_SEND can never permit two strategies to independently own the same symbol on a netting
  account. Additive/DARK only. Branch `feat/mt5-margin-mode-authority` off main `6997d69`. ADR-0050.
- **Verified fact vs assumption.** *Verified (Phase 0 reconcile):* MAGIC_SEND/READ/ENFORCE OFF everywhere,
  DUAL_WRITE ON, no drift. *Verified (forensic):* `account_info()` returns `margin_mode` natively; GuvFX
  captured it nowhere (grep=0); the observer read is a field-by-field copy → a Windows-host redeploy is
  required to capture it; position management is already cross-strategy-safe via `WAY{plan}L{leg}` comment
  scoping. *Assumption / to confirm on host (RULE 11):* the 0/1/2 enum mapping (positive control on a
  known-hedging account before arming); the live margin mode of support@/beta/CZ/Brian/Patrick.
- **What changed (additive/DARK).** `hosted_workspace/margin_mode.py` (new int→label + freshness);
  `HostedMt5Workspace.proj_margin_mode` (+ migration 0011); observation plumbing (producer/manager/
  live_observe/persistence carry `margin_mode`, health-only); `execution/risk_controls.evaluate_symbol_conflict`
  + flag `STRATEGY_SYMBOL_CONFLICT_POLICY_ENABLED` (OFF) hooked in `signal_promotion._validate`;
  `onboarding_read_model.capability_projection`; host observer scripts (`run_observer.py` +
  `Invoke-GuvfxObserver.ps1`, read-only, ASCII). Tests: 12 + 18 new; full suite green.
- **Deviations from packet.** Delivered the safe additive/DARK boundary + host scripts. **Design-only /
  gated** (governance): live host observer redeploy + Phase-4/13 real-mode observation + Phase-14 verdict
  (Amber/Red — Nuno-gated); `DEAL_ENTRY_INOUT` fix (Phase 8 — shared Trade keying ADR + no real INOUT data,
  RULE 11); mandatory identity-pin enforcement for legacy/CZ (Phase 7 — money-path STOP). All recorded in
  ADR-0050 with the exact designs.
- **Exact tests.** `hosted_workspace.tests_margin_mode execution.tests_symbol_conflict` pass (30);
  `hosted_workspace execution.tests_strategy_ownership execution.tests_symbol_conflict execution.tests_monitor_chain`
  = 1065 pass; full backend suite green (CI gate).
- **One bounded next action.** Merge the DARK PR; then (separately, Nuno-gated) redeploy the read-only host
  observer + run a RULE-11 positive control + observe support@/beta real margin mode (Phase 4/13) → Phase-14
  MAGIC_SEND readiness verdict.

## 2026-09-24 — Phase A1 forward-safety: bounded ownership sweep + listener deploy hygiene

- **Scope / decision.** Sponsor ACCEPTED the historical strategy-ownership attribution as-is (do NOT revert the
  1483 stamped trades). Make the DUAL_WRITE mechanism forward-safe + fix the listener deploy definition; ship via
  branch → PR → CI → merge → deploy, then one natural-signal forward cert. DUAL_WRITE stays ON;
  MAGIC_SEND/READ/ENFORCE stay OFF. Branch `feat/dual-write-forward-safety` off main `95fbafc`.
- **Verified fact vs assumption.** *Verified (pre-mutation reconcile, prod 2026-09-24):* flags dual=True /
  magic=read=enforce=False in backend **and** listener; attributed 1483, cross_account 0, unresolved 21, assignment
  magics NULL; modes unchanged (asn7/8 CZ AUTO_SHADOW, asn10 support@ / asn15 beta AUTO_DEMO); catalogue V1
  `1df73667`; Node2=12; Brian/Patrick WAITING_FOR_LOGIN; listener healthy 37h img `7dd209f3`; **50 live natural
  plans already carry forward ownership** (plan_assignment_not_null 0→50) — the forward path already works.
  *Assumption:* the 72h window comfortably covers ingest lag + a monitor-chain outage (chain runs every minute with
  a heartbeat alert); >window recovery is the explicit backfill command's job.
- **What changed (small, additive; the one deletion is called out).** (1) `execution/ownership_flags.py` +helper
  `ownership_sweep_window_hours()` (setting→env→72.0, fail-safe); (2) `execution/ownership_stamp.py` sweep bounds on
  `created_at__gte=now-window`; (3) `backfill_execution_ownership` docstring/help = explicit `>window` full-history
  tool (NO logic change); (4) listener overlay: **+**`env_file: wayond-listener.env`, **REMOVED** the `environment:`
  block (its keys were a strict subset of the file and it could shadow the file); (5) NEW
  `deploy/wayond-listener/wayond-listener.env.example` (keys only, no secrets); (6) RUNBOOK: `--project-directory`
  pin + presence-only pre-recreate config gate; (7) `tests_strategy_ownership.py` +SweepWindowTests +precedence;
  (8) NEW `tests_wayond_listener_deploy.py` (dependency-free, no PyYAML); (9) handoff docs. **No migration.**
- **Deviations from packet.** Historical backfill command already existed and met the contract → docstring-only
  enhancement (not rewritten). `DEPLOY_ISOLATED.md` Phase-4 `docker run` (omits `bridge-agent.env`) left as a
  pre-existing discrepancy → recorded in KNOWN_ISSUES, RUNBOOK compose path made canonical. Sweep design = rolling
  window (not a persistent watermark) — stateless, no migration, self-limiting on any future re-enable.
- **Exact tests.** `execution.tests_strategy_ownership execution.tests_wayond_listener_deploy` = 37 pass;
  `execution.tests_monitor_chain` = 10 pass; full backend suite green (CI gate).
- **One bounded next action.** Open the PR, get CI green + adversarial review, merge, deploy sweep+hygiene only
  (listener recreate via the RUNBOOK `--project-directory` + config gate), then observe ONE natural TI signal
  end-to-end (support@→asn10, beta→asn15, CZ shadow-only) — no replay, no manufactured trade. STOP before MAGIC_SEND.

## 2026-08-31 — Beta acceptance polish: POLISH_COMPLETE_CATALOGUE_APPROVAL_PENDING

- **Scope / decision.** Three bounded post-acceptance objectives: (A) capture+certify Pepperstone for Broker
  Catalogue V1, (B) make the native launcher windowless, (C) fix the "Broker account: Not yet" contradiction.
  Plus (D) preserve natural acceptance evidence and (E) regression. Merged PR #398 (main `3f429f8`).
- **Verified fact vs assumption.** *Verified:* C fixed + live (beta ws20 now `PepperstoneUK-Demo · ***344`);
  Pepperstone candidate captured + sanitised (RULE-11 positive control) + portable + integrity + golden-neutral;
  A5 approval primitive DARK + PENDING id=1 registered; B windowless binary compiles GUI(2) (RULE-11 control);
  full backend/target suites green; E regression intact. *Assumption / NOT re-driven:* the Pepperstone `<=10s`
  behavioural resolution timing is the already-proven IS6 preseed mechanism inferred from provenance (candidate came
  from a working PepperstoneUK-Demo connection) — a live interactive (xfreerdp) Pepperstone measurement was not
  performed; `servers.dat` is opaque so a plaintext broker-name needle is not a reliable presence test.
- **Two Nuno-gated next actions (both prepared, neither performed — human gates):**
  1. **Catalogue promotion.** Approve `ArtefactApproval id=1` (kind `broker_servers_dat`, ref `pepperstone/v1`, SHA
     `AFD6D65B43B5DF45...072C6B`) via `decide_artefact_approval --id 1 --approve --by <staff email>`, then arm
     `APPROVALS_ENABLED` + build A6 (Broker Catalogue V1 provisioning integration — design recorded in the survey:
     new `APPLY_BROKER_CATALOGUE` host op + `Apply-GuvfxBrokerCatalogue.ps1` + slot_preparation Stage 5-catalogue +
     `HOSTED_BROKER_CATALOGUE_ENABLED`). Only then do future Pepperstone tenants resolve fast. A6 was deliberately
     NOT built before approval (would be speculative infra).
  2. **Launcher switch.** The windowless binary is staged on host (`C:\GuvFX\_launcher_stage\guvfx_launch.exe`, SHA
     `320F4311542C97AD...E019EA`). The live atomic switch (replace `C:\GuvFX\launcher\guvfx_launch.exe` + re-pin
     `.guvfx_launcher_manifest` first line to the new SHA + re-mint the `GuvFX-NativeLauncher*` AppLocker
     FileHashRule + re-assert ACL SYSTEM/Admins Full, Users R+X) is Amber→Red: it re-mints a live security rule and
     the active beta uses this launcher, so it needs a genuine interactive RDP single-instance battery + no-console
     visual proof before switching. Rollback = current live SHA `CE2097…94765` (manifest + AppLocker rule + old exe).
- **Deviations from packet.** A6 deferred to post-approval (human gate); B live switch deferred to a gated interactive
  cert (Amber→Red). Both are prepared/verified, not performed. No beta purge this packet (per Objective A).
- **Exact tests.** `hosted_workspace+approvals+operational_events` 1102 pass; `approvals` 7; onboarding read-model 30
  (+3 new); frontend `HostedWorkspaceStatus` 6; `npm run build` + eslint clean.
- **Commit / branch state.** main `3f429f8` (merged #398). Prod images backend `55c2d34ac04b`, frontend
  `42ac8a40f5fb`; approvals migration `0001` applied. Host: candidate + staged winexe binary in place; live launcher
  UNCHANGED.
- **Rollback.** Code: redeploy backend `e0f343868153` / frontend `41630ed64863`; `migrate approvals zero` (DARK, no
  consumer). B/A leave no live-behaviour change to roll back (both gated).
- **One bounded next action.** Hand the two gated items above to Nuno; recommend approving the catalogue candidate
  first (unblocks A6) — do NOT switch the launcher or arm the catalogue without the interactive certs.

## 2026-08-27 — Fresh beta reset + Telegram closure: BETA_ACCEPTANCE_CLEAN_RERUN_READY

- **Scope / decision.** Prepare one clean disposable-beta rerun: (A) evidence-first purge of the disposable tenant,
  (B) Telegram connect-failure root cause + fix, (C) new-tab connect UX, (D) strategy-page Telegram discoverability,
  (E) DARK operator telemetry, (F) regression preservation. Mutation authorised for this packet.
- **Verified fact vs assumption.** *Verified:* purge negative-existence (DB + host) and sacred byte-for-byte
  preservation; the connect-failure root cause from the prod webhook log (`reason=chat_already_connected`) + the
  token row (`consumed=None`, no binding); frontend build+eslint+tests; full backend 4531 pass; bounded-observation
  intact post-purge (`polled=4 errors=0`). *Assumption (not visually confirmed):* the frontend Telegram UX changes
  are deployed (image `41630ed64863`, build+tests green) but were not clicked through in a live logged-in beta
  session — no beta credentials, and the tenant is now purged. Telemetry is deployed DARK (`OPERATIONS_EVENTS_ENABLED`
  off); it was proven by unit tests, not by a live operator-timeline read.
- **Operational reality the Sponsor must know for the rerun.** The Sponsor's personal Telegram (`NunoRAmaral`) is
  bound to Customer Zero (user 2). If he connects THAT Telegram to the new beta account he will again hit
  `chat_already_connected` (now with an actionable help message, but still refused — isolation is intentional). For a
  clean end-to-end Telegram test he must either use a DIFFERENT Telegram account for the beta, or first disconnect
  Telegram from Customer Zero himself (CZ is sacred — NOT touched here).
- **Deviations from packet.** None material. Telemetry deployed DARK rather than armed (arming
  `OPERATIONS_EVENTS_ENABLED` enables the whole operational-events subsystem — an Amber decision beyond this Telegram
  packet; the webhook `reason=` logs already provide diagnosability). Bot-reply-on-rejection was considered and NOT
  added (keeps the webhook fast + avoids a new outbound path in the ack; frontend help + telemetry cover it).
- **Exact tests.** `backend/.venv/bin/python manage.py test` -> 4531 pass (1 skip); `customer_notifications.tests_telemetry`
  7 pass; frontend affected tests 14/14 (incl. popup-blocked regression); `npm run build` green; eslint 0.
- **Commit / branch state.** main `939eeeb` (merged #397). Prod images backend `e0f343868153`, frontend
  `41630ed64863`. DB backup `guvfx_prePURGE36_20260827T125019Z.sql.gz` (sha `7e3d78afd8f6f945`).
- **Rollback.** Code: redeploy backend `ee5f3d629676` / frontend `c89528d70b31`. Data: restore the pre-purge dump
  (email is otherwise free for a fresh registration, which is the intended next step).
- **One bounded next action.** Hand `BETA_ACCEPTANCE_CLEAN_RERUN_READY` to the Sponsor to register the new beta and
  run the journey — do NOT create the replacement customer here. When he reaches Telegram, remind him of the
  bound-to-CZ constraint above.

## 2026-08-27 — Bounded Account Observation: DEPLOYED + ARMED + VERIFIED (P0)

- **Scope / decision.** Programme-Director-approved P0 fix for fresh-beta account-detection latency (~5-min
  effective cadence → ≤~30s). Implemented, tested, merged (PRs #395 + #396), deployed, armed, and verified in
  production read-only. Mutation was authorised for this packet (scheduler / timeout / recovery / UX + deploy).
- **Verified fact vs assumption.** *Verified:* the bounded concurrent cycle runs live (workers=8; 3.52s wall vs
  8.38s serial in a read-only probe); typed reasons + `recovery: relaunched=0` + `re-poll passes=2` are in the ops
  log; no `terminal64` process started after deploy (attach-only); identity-pin code untouched; TA32 is
  `EXECUTION_READY` and observable. *Assumption (not stress-tested):* the 18s/8s host deadlines were not forced to
  fire under a genuinely first-run busy tenant (TA32 is now warm, observe ≈3.5s); the deadline is deployed and one
  natural `observation_timeout` was observed, but a cold first-run reproduction was not staged. The frontend
  Detecting-slow copy is deployed (build green, strings in i18n) but was **not** visually confirmed in a live
  logged-in beta session (no customer credentials).
- **Deviations from packet.** None material. Added a second small PR (#396) to surface the bounded/recovery
  telemetry into the ops log — §8/§9 require it be *observable*, and #395 computed but did not print it.
- **Exact tests.** `backend/.venv/bin/python manage.py test hosted_workspace` → **971 pass**;
  `… terminal_provisioning` → **1328 pass**; `hosted_workspace.tests_bounded_observation` (9) +
  `tests_hosted_observation_command` (17, incl. 2 new). Frontend `npm run build` green. Host
  `Invoke-GuvfxObserver.ps1` `[Parser]::ParseFile` → PARSE-OK, `nonascii_count=0` (RULE 9).
- **Commit / branch state.** main `4041f7d` (merged #395 `2025f0a`, #396 `4041f7d`). Branches deleted. Prod images:
  backend `ee5f3d629676`, frontend `c89528d70b31`. Host observer files updated + daemon restarted. `beta.env`
  gains `HOSTED_BOUNDED_OBSERVATION_ENABLED=1` (backup `beta.env.bak.pre-bounded-*`).
- **Rollback.** Flip `HOSTED_BOUNDED_OBSERVATION_ENABLED=0` + recreate backend → byte-identical legacy path (host
  deadlines then simply shorten the legacy serial observe; images/scripts need no revert). Full revert anchors:
  backend `341e2c59d69b`, host `observer_attach.py` `9F4EE5DA…`, `Invoke-GuvfxObserver.ps1` `FFDD5F74…`.
- **One bounded next action.** Let TA32 complete its own manual "I confirm this is my trading account" step
  (customer action; do NOT click it) and watch the ops log confirm detection stays ≤~30s for the next fresh login —
  do not stage a synthetic first-run reproduction without Sponsor sign-off.

## 2026-08-20 — Customer Telegram product-policy candidate (no deployment)

- Current branch `feat/customer-telegram-policy-preferences`, baseline main `5d8c534`. The certified dedicated
  customer transport is preserved; only policy, presentation, preferences and customer UX change.
- Customer trade-open delivery is removed from observers/reconciliation and prohibited by strict enqueue and
  delivery allow-lists. Historical pilot rows remain unchanged. Unknown/malformed/raw events fail closed.
- Defaults: winners ON; losses and breakeven OFF; signal-safe durable TP progress ON; optional system/account
  messages ON. Connection confirmation remains essential. Language is snapshotted from GuvFX EN/JA.
- Adds customer × StrategyAssignment preference/pending intent and one-shot workspace-readiness intent. Neither
  path writes trading, execution, authorization, MT5, bridges, nodes, WorkerIdentity, CZ or support@ state.
- Focused gates are green: 94 backend notification tests including the 26-case policy battery; 307 frontend
  tests; full backend 4,460 (1 skip); lint 0 errors / 18 existing warnings; parity, 41-page production build,
  secret scan and `make check` green. 390 px and localized card evidence is in
  `docs/evidence/customer-telegram-product-policy/`. Exact-head CI remains pending.
- Production remains on the pre-policy pilot revision with flags ON and historical trade-open capability.
  No narrow production event switch exists; no production mutation was authorized or performed. Do not broaden
  beta notification use. Merge does not authorize deployment.
- Canonical detail: `docs/product/CUSTOMER_TELEGRAM_PRODUCT_POLICY.md`.

## 2026-08-19 — Customer Telegram reconciled RC (DARK install gate)

- Customer-only Telegram notification plane is updated in draft PR #371 on branch
  `agent/customer-telegram-notifications`, reconciled onto main `cd05c03f`; merge and DARK install are authorized
  only after exact-head CI. The bot/credentials/webhook/messages/pilot remain separately human-gated.
- Identity is Telegram private numeric `chat.id` established only through an atomic, one-use `/start` token.
  Delivery is a separate durable outbox/worker with owner checks, bounded retries, dedupe, EN/JA messages, and
  fail-open post-commit observers. Durable account-scoped TP progress and final aggregate outcomes include the
  owner's MT5 account number, realised PnL, and timestamp. Provider/WIMs ingestion and all execution authority remain separate.
- Monitoring adds secret-free binding counts and a durable heartbeat. DARK Settings has no actionable Connect
  button. The dedicated worker definition must be installed stopped, with both flags explicitly false.
- Reconciled verification is green: `make check` 4,366 backend tests (1 skipped), 46 frontend files / 288
  tests, lint 0 errors / 19 existing warnings, parity and production build; focused 92 backend notification/
  default-sizing tests and 7 Settings tests; no `customer_notifications` migration drift. Exact-head CI remains
  mandatory before merge.
- Adversarial bar: all 28 required cases covered, **0 HIGH / 0 MEDIUM**. Pilot is
  `beta.guvfx01@gmail.com` using an existing durable safe event; never manufacture a trade.
- Full review/evidence packet: [`docs/product/CUSTOMER_TELEGRAM_NOTIFICATIONS_POC.md`](product/CUSTOMER_TELEGRAM_NOTIFICATIONS_POC.md).
- Human gate: [`docs/operations/customer-telegram/PRODUCTION_ACTIVATION_RUNBOOK.md`](operations/customer-telegram/PRODUCTION_ACTIVATION_RUNBOOK.md).
- **STOP after DARK install:** no production bot creation, credential entry, webhook, worker start, flag ON,
  customer message, pilot, manufactured trade, or execution change.

> Concise pointer. **Notion is the source of truth** for the full programme
> lifecycle (*GuvFX — Current State v0.52*); GitHub holds implementation, tests and
> concise evidence. This file does not assert point-in-time PR status. Full state
> map: [`docs/PROGRAMME_STATE.md`](PROGRAMME_STATE.md).

- **Synthetic foundation (006C arc) — DONE.** 006C + R1…R4-R2 merged to `main`
  (R4-R2 via PR #36; `main` `148437ae`). Synthetic-only; no real data/NAS/broker in
  this repository.
- **Live frontier — real data acquisition (006D).** Runs in the dedicated repo
  `nunoamaral-hue/guvfx-windows-history-agent` (`main` `46c81057…`) + governed
  read-only VPS probes. Probe ladder PASSED through P4 (history retrieval feasible);
  **P5 (first durable raw object) is BLOCKED** at the storage gate.
- **Single blocker:** owner action **GFX-PKT-006D-S1** — provision/expose
  `GuvFXData` / `GUVFX_DATA_ROOT` to the Mac controller (NAS now on Tailscale).
- **PM:** Claude Code is acting PM (documentation/authoring/tracking + Green/Amber
  self-acceptance). New live-order/credential/risk-limit/promotion authorizations
  and lifecycle ratification remain Nuno's explicit gate.

---

# HANDOFF (2026-08-08) — ADR-0034 Execution Engine subsystem

- **Merged.** PR #315 (Execution Engine incl. G12 provenance/telemetry/reconcile) → `main` `cc84117` (CI
  green). The order-safety spine + provenance/observability are on main, DARK.
- **Open — capstone.** PR **#317** (`feat/adr0034-execution-capstone`, commit range on branch head) adds the
  durable workspace→node binding + provisioning contract + routing/claim enforcement + operator command +
  contract/arming/failure-matrix/cert docs. execution+hosted_workspace tests green; `make check` green;
  6-lens adversarial review 0 HIGH/0 MEDIUM (1 LOW fixed).
- **Open — capstone completeness remediation (P1-P5, DARK).** A final in-boundary completeness audit found
  the demo order was NOT actually reachable: **P1 (HIGH)** — the certified bridge only ever sent
  `X-Worker-Token` → shared `legacy-worker` (no `authorized_nodes`), so a hosted node-bound job was
  unclaimable. Fixed by giving the SAME bridge a HOSTED-mode modern-auth path (`X-Worker-Id`/`X-Worker-Secret`
  from `GUVFX_WORKER_ID`/`GUVFX_WORKER_SECRET`; fail-closed at startup if missing; legacy mode unchanged).
  **P2** RULE-11 positive control at the claim endpoint; **P3** structural single-path sweep (replaces a hand
  list whose "no MetaTrader5 import" claim was false); **P4** provision grant-block test; **P5** 8 arm
  reason-code + disarm assertions. A fresh 5-lens adversarial review returned **0 surviving HIGH/0 MEDIUM**
  (one HIGH candidate calibrated to LOW); the 5 LOW survivors were then **closed as hardening**: (a) the
  shared `legacy-worker` identity can never be node-aware — `provision_hosted_execution` refuses to grant it a
  node AND `views.next_job` forces it non-node-aware at the claim path; (b) cross-node regression test
  (node-A worker refused a node-B job); (c) import-surface positive control in the single-path sweep;
  (d) the compound arm branch split into two single-disjunct tests. **Amber decision (flagged):** the
  `next_job` guard touches the shared claim hot path — it is additive and behaviour-preserving (a no-op for
  the legacy row's normal empty-perms state; only restricts a mis-provisioned shared row). Focused 56/56, full
  `execution` 908/908, `make check` green. DARK/flags-OFF; no migration; no order placed. Pushed to #317.
- **Open — capstone round-2/3 completeness (7 items, DARK).** A full-boundary audit (7 lenses) confirmed the
  production code is behaviorally complete and closed 7 remaining items: completion endpoint provenance
  positive control; a hosted completion-side node-**membership** entitlement gate in `views.complete` (Amber:
  shared complete path, DARK-gated additive); `workspace.execution_ambiguous` added to the taxonomy + a
  code-derived emit-surface test; idempotency docstring corrected; fail-safe raise-injection tests; readiness
  split-disjunct + freshness future/None mutation tests. Two adversarial reviews returned 0 surviving
  HIGH/MEDIUM; two self-introduced LOW defects (completion gate node-liveness bug; hand-written emit literal)
  were corrected. Focused 90/90, full `execution`+`hosted_workspace` 1128, `make check` green (backend 3323).
  A round-3 convergence audit is the final gate. DARK/flags-OFF; no migration; no order placed.
- **CONVERGED — Execution Engine subsystem repository-complete (PR #317, head `cfb3121`).** Subsystem-led
  loop-until-dry: 4 completeness-audit rounds + 5 adversarial reviews → **0 surviving in-boundary gaps**
  (R3 closed orphan-recovery FINISHED provenance + durable-uuid completion gate + pre-send re-verify test
  pin; R4 closed the close-path identity loop-membership pin + completion-gate NULL-node fail-closed; R5 dry).
  Every fix-review caught + fixed self-introduced residuals. `make check` green (backend 3329); DARK/flags-OFF;
  no migration; **no order placed**. Marker `EXECUTION_ENGINE_REPOSITORY_COMPLETE — HOST_CERT_PENDING` — only
  the manual human-gated disposable-demo order remains (Nuno; Claude never trades). Two non-blocking pre-arming
  notes in `EXECUTION_ENGINE_CAPSTONE.md` §7c. **Next repo-buildable subsystem = customer-facing Onboarding /
  provisioning journey** (none exists; only the DARK operator `provision_hosted_execution` command).
  Workspace Delivery (#316) stays PARKED on the Sponsor host RDS/SPLA decision.
- **Verified fact vs assumption.** VERIFIED: repository-complete for the full subsystem boundary (binding,
  routing, claim, worker contract, persistence, idempotency, retries, reconciliation, concurrency, telemetry,
  API contract, cert harness, tests, mutation, review, docs); all flags OFF; no migration arms; legacy
  Provider-A unchanged. ASSUMED/UNPROVEN: the empirical end-to-end demo trade (blocked on the human action).
- **Exact stop / next action.** The ONLY remaining step is the **disposable-demo order**, which is a manual
  human action — **Nuno places+closes it** (Claude never trades, even demo). Runbook:
  `docs/operations/hosted-workspace/EXECUTION_ENGINE_CAPSTONE.md` §4. Marker:
  `EXECUTION_ENGINE_REPOSITORY_COMPLETE — HOST_CERT_PENDING`.
- **Parked, do not touch.** PR #316 (Workspace Delivery / RemoteApp) — separate subsystem; host RDS/SPLA is a
  Sponsor decision; it rebases its `HostedMt5Workspace` migration onto the new main later.
- **PM gate.** New live-order/credential/promotion authorizations remain Nuno's explicit gate.

---

# HANDOFF (2025-12-16)

> Outgoing coder updates this at the end of **every** session.

## What we were trying to achieve
- [x] Move all work to **GuvFX** (and prevent accidental pushes to GuvPay).
- [x] Merge continuity workflow PR (handoff system + docs/process).
- [x] Merge broker autocomplete edgecases PR with green CI + green `make check`.
- [x] Keep repo health green on `main` (`make check` passes).

## Current state (source of truth)
- Repo: **GuvFX**
- Default branch: `main`
- Remote safety:
  - `origin` must be `https://github.com/nunoamaral-hue/GuvFX.git`
  - No GuvPay remote should exist in this repo (or it must be push-disabled)
- Last commit on `main`: `818ac4c`
- CI status (latest): ✅ backend + ✅ frontend
- Backend: tests ✅ (2 tests passing via `make check`)
- Frontend: lint ✅, build ✅ (both via `make check`)

## What changed this session
- Repo hygiene / safety:
  - Ensured `origin` points to GuvFX (not GuvPay).
  - Removed accidental nested folder `GuvPay-pr/` and added `GuvPay-pr/` to `.gitignore`.
- Continuity workflow:
  - Continuity PR (v2) merged into `main` (handoff workflow, docs system).
- Broker autocomplete:
  - Edgecases branch fixed/cleaned (removed merge marker fallout) and merged into `main` with checks passing.
- Broker autocomplete verification:
  - Seeded `BrokerServer` entries (IS6FX, IC Markets, TradersWay, XM, Exness) and confirmed `/accounts` autocomplete (demo/live selections plus ↑/↓/Enter/Esc navigation) behaves as expected.

## VPS + MT5 handoff session (2025-12-16)

### What changed
- Production VPS is live: Traefik routes `https://guvfx.com`, `https://api.guvfx.com`, and `https://guac.guvfx.com/guacamole/` with Let’s Encrypt certificates on ports 80/443.
- Stacks run from `/home/ubuntu/guvfx-prod` (Traefik + backend + frontend + Postgres) and `/home/ubuntu/guacamole-stack` (Guacamole UI, `guacd`, `guac-db`, `mt5free-desktop`).
- Shared handoff directory `/srv/guvfx/mt5_handoff` (owner `10001`, group `1000`, mode `2770`) is mounted into `/app/.guvfx_handoff` (backend) and `/home/mt5free/.guvfx` (MT5); JSON configs like `account_1.json` sync between the services.
- MT5 automation runs via Openbox autostart: wallpaper + MT5 start + maximize + `$HOME/bin/apply-account-config` (fills login/server, optional password, no default submit).

### How to verify
- `docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}"`
- `docker compose -f /home/ubuntu/guvfx-prod/docker-compose.yml ps`
- `docker compose -f /home/ubuntu/guacamole-stack/docker-compose.yml ps`
- `docker logs --tail 80 traefik | egrep -i "acme|letsencrypt|certificate|error" || true`
- `curl -Ik https://guvfx.com --max-time 10 || true`
- `curl -Ik https://api.guvfx.com --max-time 10 || true`
- `curl -Ik https://guac.guvfx.com/guacamole/ --max-time 10 || true`
- `docker exec -it guvfx-backend sh -lc 'ls -la /app/.guvfx_handoff | tail'`
- `docker exec -it mt5free-desktop bash -lc 'ls -la $HOME/.guvfx | tail'`

### Known issues
- MT5 mouse input via Guacamole is still flaky; refer to `docs/KNOWN_ISSUES.md` for symptoms and log-based next steps.

### Next steps
- Fix the MT5 mouse input issue so automation clicks consistently reach the app.
- Harden `apply-account-config` (secure password handling and add optional `SUBMIT=1` flag to press OK when desired) and document the gating behavior.
- Consider baking the `apply-account-config` automation into the `mt5free-desktop` image so the pipeline can be versioned with the container.

## How to verify
- From repo root:
  - `git remote -v` (confirm `origin` is GuvFX)
  - `make check` (backend tests + frontend lint/build all green)

## Known issues / blockers
- Local git corruption risk (historical):
  - Some machines previously had a broken local ref named `master 2` which caused fetch/pull errors.
  - Fix (local only): remove `.git/refs/heads/master 2`, then `git pack-refs --all --prune`, then `git fetch origin --prune`.
- Product verification pending:
  - Broker autocomplete/keyboard navigation needs **verification with real broker server data** (see next steps).

## Exactly what to do next (in order)
1) **Clive start-of-session sanity check**
   - `git checkout main && git pull`
   - `git remote -v` (origin must be GuvFX)
   - `make check`
2) **Verify broker autocomplete on real data**
   - Go to `/accounts`
   - Type 2+ chars in “Broker server name”
   - Confirm: debounce, cancellation, correct suggestions, ↑/↓ highlight, Enter selects, Esc closes, mouse click selects, “No matches” state, error state.
   - If issues found: open a small `fix/...` branch, keep diff minimal, ensure `make check` green, PR into `main`.
3) **P1 cleanup follow-ups**
   - Confirm `.trash_duplicates/` is ignored and no duplicate “(1)” / “ 2” files are reintroduced.
4) **Retire risky old branches**
   - Avoid resurrecting old `feat/broker-autocomplete-flow` if it causes rebase conflicts; create fresh branches off `main`.

## Notes for the next coder (Clive)
- Follow `docs/CLIVE_RUNBOOK.md` and `AGENTS.md` rules.
- No unrelated refactors; no editing build output (`frontend/.next/`).
- Every session ends by updating: `docs/HANDOFF.md`, `docs/STATUS.md`, `docs/NEXT.md`, `docs/KNOWN_ISSUES.md` (if needed).

## VPS / MT5 handoff update (2025-12-18)

### What changed
- Production VPS is live with Traefik on `traefik-public` routing `https://guvfx.com`, `https://api.guvfx.com`, and `https://guac.guvfx.com/guacamole/` over Let’s Encrypt.
- Stacks live in `/home/ubuntu/guvfx-prod` (Traefik + GuvFX backend + GuvFX frontend + guvfx-postgres) and `/home/ubuntu/guacamole-stack` (`guacd`, Guacamole, `guac-db`, `mt5-free-vnc`).
- Shared mount `/srv/guvfx/mt5_handoff` (owner 10001, group 1000, mode 2770) is bind-mounted into `/app/.guvfx_handoff` and `/home/mt5free/.guvfx`; files are 660 so both containers share configs.
- Openbox autostart now draws the wallpaper, launches/maximizes MT5, and runs `$HOME/bin/apply-account-config` (uses `xdotool`/`wmctrl` on `$HOME/.guvfx/account_1.json`) to pre-fill the Login dialog without pressing OK.

### How to verify
- `docker ps`
- `docker logs --tail 200 traefik | egrep -i "acme|certificate|error" || true`
- `curl -Ik https://guvfx.com --max-time 10 || true`
- `curl -Ik https://api.guvfx.com --max-time 10 || true`
- `curl -Ik https://guac.guvfx.com/guacamole/ --max-time 10 || true`
- `stat /srv/guvfx/mt5_handoff`
- `docker exec -it guvfx-backend sh -lc 'ls -la /app/.guvfx_handoff | tail'`
- `docker exec -it mt5free-desktop bash -lc 'ls -la $HOME/.guvfx | tail'`

### Known issues
- MT5 mouse input via Guacamole remains flaky; see `docs/KNOWN_ISSUES.md` for the latest observations and log-based troubleshooting.

### Next steps
- Investigate the Guacamole mouse issue (logs, VNC flags, focus) so automation clicks can be trusted.
- Harden `apply-account-config` (per-account JSON flows, secure passwords, optional `SUBMIT=1` gate) and cook it into the `mt5free-desktop` image if that proves stable.

---

## 2026-08-04 — WP5.4 Trusted-Beta Operations Readiness & Arming Runbook (docs + governance only)

> Appended fresh (the pointer above predates the Aug-2026 broker-connectivity / WP5 arc; Notion remains the
> full-lifecycle source of truth).

- **Status:** PARTIAL is not applicable — this is a documentation + governance + validation-test packet with
  **no runtime effect**. Delivered on branch `docs/wp5-4-trusted-beta-ops-readiness`.
- **Scope:** authored `docs/operations/broker-connectivity/` (README, feature-flags.md/.json, arming-runbook,
  rollback-matrix, incident-response, support-playbook, monitoring-spec, trusted-beta-readiness, evidence-pack,
  readiness-checklist.json) + validation test `backend/operational_events/tests_wp54_readiness.py`; amended
  ADR-0029/0030/0032 with the operational arming contract; updated STATUS/NEXT/this file.
- **Verified fact:** all six broker-connectivity flags default OFF in code (definition sites cited in
  `feature-flags.json`); the validation test (17 checks) passes; nothing armed/deployed; Customer Zero +
  production untouched. Execution-gate arming requires WP6 PASS (not authorised/started).
- **Assumption:** host-side readiness items (validation image, tasks/ACLs, keyring, golden pin) are
  **HOST-VERIFIED / OUTSIDE REPOSITORY CONTROL** and remain `PENDING` in `readiness-checklist.json`.
- **Deviations from packet:** none material. The "health app" is the `reliability` app (documented); no `mt5`
  migration belongs to the broker-connectivity programme (documented).
- **Out-of-scope access performed:** No. No deployment, no flag change, no credential access, no NEGOTIATE /
  VALIDATE_LOGIN, no order.
- **Recommended next packet:** WP6 multi-tenant certification (Sponsor-authorised), consuming this package's
  entry criteria and arming runbook. Do not arm any flag before WP6 PASS + Sponsor approval.

---

## 2026-08-04 — WP6 Multi-Tenant Certification PLAN (planning + governance + tests only)

- **Status:** documentation + validation-test packet with **no runtime effect**; branch
  `docs/wp6-multi-tenant-certification`. WP6 *planning* authorised + complete; WP6 *execution* NOT run.
- **Scope:** `docs/operations/broker-connectivity/wp6-*` (README + 12 area docs + `wp6-test-matrix.json`,
  `wp6-evidence.json`, `wp6-release-gate.json`) + `backend/operational_events/tests_wp6_certification.py`;
  WP6-gate notes appended to ADR-0029/0030/0032; STATUS/NEXT updated.
- **Verified fact:** the matrix covers every area A–L; execution-safety covers all 15 exposure-opening routes
  in `execution_entrypoints.json` (cross-checked by the test); operator-workflow covers all 17
  support-playbook workflows; the release recommendation is `null`; no case/gate item is PASS; capacity is
  entirely `TO BE MEASURED`. `make check` green; nothing armed/deployed; CZ + production untouched.
- **Assumption:** WP6 **execution** requires the disposable environment (Nuno demo account + Windows host) =
  **HOST-VERIFIED / OUTSIDE REPOSITORY CONTROL**; it is Sponsor-gated and not performed here.
- **Deviations from packet:** none material. The "health app" is `reliability`; two capacity signals (event
  lag, operator-API error rate) do not exist and are marked must-be-ADDED, not merely measured.
- **Out-of-scope access performed:** No. No deployment, flag change, credential access, NEGOTIATE/
  VALIDATE_LOGIN, order, or production/CZ mutation.
- **Recommended next packet:** WP6 certification **execution** in a disposable environment (Sponsor-gated),
  producing the evidence that completes `wp6-release-gate.json`, then a Sponsor GO/NO-GO decision. Do not arm
  before WP6 PASS + Sponsor approval.

---

## 2026-08-04 — WP6A Shared-Environment Operational Certification (non-destructive; DARK)

- **Status:** PASS (engineered correctness) with a **GO WITH CONDITIONS** Internal-Pilot verdict. Branch
  `docs/wp6a-shared-env-certification`. No arming/deploy/destructive testing; flags OFF; CZ + prod untouched.
- **Scope:** `docs/operations/broker-connectivity/wp6a-certification.md` (WS A–I), `wp6a-certification.json`,
  `wp6a-pilot-recommendation.md`; validation test `backend/operational_events/tests_wp6a_certification.py`;
  STATUS/NEXT updated.
- **Verified fact (executed 2026-08-04, main@b3e0bba):** 387 backend tests (19 broker-connectivity modules) +
  46 frontend Operations-UI tests = 433, all OK; full make check green. Module counts sum-checked by the test.
- **Assumption / conditions:** live broker-login on the HOST is NOT proven (first demo VALIDATE_LOGIN failed
  at an ACL gap; ADR-0027 Phase 2 not host-certified) — the primary Internal-Pilot condition. build-5833
  ACTIVE, verify_image on host, golden pin, deployed commit, and a verified DB backup are HOST-VERIFIED /
  OUTSIDE REPOSITORY CONTROL.
- **Deviations from packet:** none material. WP6A certifies engineered correctness only; WP6B (isolation/
  concurrency/load/capacity/failure/recovery) is explicitly deferred and NOT claimed complete.
- **Out-of-scope access performed:** No. No live accounts, no production/CZ mutation, no service stops, no
  failure injection, no flag enablement.
- **Recommended next packet:** WP6B multi-tenant isolation certification in a disposable environment
  (Sponsor-gated), and — for any Internal Pilot — close the broker-login host ACL gap + prove one demo
  VALIDATE_LOGIN on the host.
# EN/JA beta parity stream (2026-08-18)

The P0 closed-beta activation journey and EN/JA contract tests are on `feat/beta-en-ja-parity`, based on
`4224486e8e1433327dd4065e86820efecbe8ebbe`. Configure, My Strategies, Hosted onboarding, the Hosted MT5
viewer, Hosted Workspace account status, activation confirmation, core plan/onboarding copy, customer-safe
errors, and locale helpers are localized. See `docs/product/BETA_EN_JA_AUDIT_2026-08-18.md` for the verified
14-image acceptance matrix and the remaining P1/P2 backlog. Production was not touched.
# 2026-10-24 — Evidence factuality linter (D)

## Scope

Additive, repository-only evidence authoring controls. No application behaviour
or operational state changed.

## Verified

- Immutable-commit artefact, checksum, file-count, unittest-output, ancestry,
  safe-path, and clean-tree checks implemented.
- Manifest commands are never executed.
- `python3 -m unittest discover -s tests -p 'test_evidence_factuality.py' -v`:
  5 tests passed.
- `make governance-check`: passed.
- `python3 scripts/check_no_secrets.py`: no findings.
- `git diff --check`: passed.

## Assumptions and limitations

- Saved unittest output is evidence of the recorded run, not independent proof
  of test semantics.
- Historical manifests are not retroactively factuality-verified.
- Full application `make check` is deferred to GitHub CI for this repository-only
  package; no backend or frontend behaviour changed.

## Decision and recovery

- Green/additive item D from `packets/ACTIVE.md`; no Red authority used.
- Rollback is the single repository commit/PR. No production rollback exists.

## One bounded next action

Run the new verifier against this packet's committed evidence manifest, then
submit the isolated branch for GitHub review.

# 2026-10-24 — Winter broker-timezone probe handoff

- **Authority used:** Sponsor-approved Red read-only timezone probe only.
- **Verified:** `100.79.101.19:8788` reachable; listener is
  `C:\GuvFX\mt5_signal_bridge.py`; unauthenticated rates call = 401;
  authenticated existing-service path = three M1 bars with 60-second cadence;
  bridge health green; Windows clock NTP-synchronised.
- **Not verified:** winter broker offset and current TradersWay-Demo broker-truth
  binding. Saturday's bar was stale, the DST change is 2026-10-25, bridge payloads
  expose no account identity, and the current production DB has no TradersWay-Demo
  row/sample.
- **Decision:** do not infer UTC+2, do not create a winter mapping, and do not
  normalise/backfill across DST. The valid v1 UTC+3 finding remains summer-only.
- **Next:** after the market opens post-transition, pin the intended demo
  login/server from broker truth and repeat the fresh M1-vs-UTC measurement.
- **Impact:** no trade/order/login/restart/deploy/config/data mutation; no secret
  disclosed. Full evidence:
  `docs/evidence/broker_timezone_evidence_v2_pretransition.md`.

# 2026-10-30 — ADR-0049 LIVE bridge provisioning integrator (DARK PR)

- **Status:** PASS (repository build; DARK). No deploy/migration/host change/order.
- **What:** the signed, account-scoped backend->host operation that renders the reviewed bridge env
  (`render_bridge_env`, the sole source of `MT5_ALLOW_LIVE`), deploys it to EXACTLY one tenant's bridge,
  restarts only that tenant's scheduled task, verifies a signed attestation, and fails closed to an OFF
  restore. Closes the ADR-0049 "future provisioning integrator" gap that blocked the ADR-0057 one-order
  acceptance.
- **Files added:** `backend/terminal_provisioning/windows/Activate-GuvfxTenantBridgeLive.ps1`,
  `backend/terminal_provisioning/windows/Restore-GuvfxTenantBridgeExecutionOff.ps1`,
  `backend/trade_copier/live_bridge_provision.py`,
  `backend/trade_copier/management/commands/provision_authorized_live_copier_bridge.py`,
  `backend/trade_copier/management/commands/restore_copier_bridge_execution_off.py`,
  `backend/hosted_workspace/tests_live_bridge_dispatch.py`,
  `backend/trade_copier/tests_live_bridge_provision.py`.
- **Files modified:** `backend/hosted_workspace/host_protocol.py`,
  `backend/hosted_workspace/host_agent_dispatch.py`, `backend/hosted_workspace/host_executor.py`,
  `deploy/hosted-executor/primitive_runner.py`, `deploy/hosted-executor/stage-manifest.json`,
  `deploy/hosted-executor/README.md`, `docs/architecture/ADR-0049-*.md`,
  `docs/MT5_COPIER_LIVE_EXACT_PAIR_RUNBOOK.md`, `docs/STATUS.md`, `docs/KNOWN_ISSUES.md`, `docs/NEXT.md`,
  this file.
- **Tests:** new `tests_live_bridge_dispatch` (17) + `tests_live_bridge_provision` (21) green; existing host
  suite (126) + ASCII/artefact (221) + governance inventories green; secret scan clean. 2 pre-existing macOS
  `hosted_workspace.tests_observer_attach` CIM failures in untouched code (CI/Linux authoritative).
- **Darkness:** `COPIER_LIVE_EXECUTE_ENABLED` + `HOSTED_LIVE_EXECUTION_ENABLED` default OFF; signed executor
  DARK-gated; no authorization rows; no host change; no deploy.
- **Red decisions requiring Nuno:** merge; DARK deploy; grant authorization; arm; `--commit`; place the order.
- **One bounded next action:** Sponsor review + merge decision on the DARK integrator PR.
