# GuvFX-TIM — HTF-pullback November XAUUSD pilot: Part-49 preflight receipt

**Status: evidence + fixture preflight (ADR-0149, Part 49). Read-only + fixtures only.** No live range read, no
production image rebuild, no operational signing, no pin-store write, no NAS publication. The #50 range gate stays
**OFF**. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window `[2026-11-30, 2026-12-19)` + frozen holdout
SEALED; broad gold `is6_xauusd_std_v1` PENDING. Value-blind throughout (ids/digests/labels/counts/timestamps/status
only — no OHLC, login, token, key, or signature).

Date: 2026-12-04. Author: authorized #50 operator session. Method: code/doc reads + one adversarially-verified
investigation workflow (4 evidence dimensions + 3 refutation passes, all CONFIRMED) + one fixture suite run; Programme
Control read for the Part-48 record.

---

## 1. Evidence sources — axis / timestamp (raw vs normalized)

**Raw bridge convention (deployed #50 range route).** `GET /mt5/snapshots/rates_range` →
`serve_pilot_rates_range` → `fetch_ohlc_rates_range` → `mt5.copy_rates_range(...)`
(`scripts/mt5_signal_bridge.py`). Each bar's `time` is forwarded **verbatim as the raw MT5 epoch**, which is on the
**broker-server clock**; the bridge does no timezone arithmetic and **makes no UTC claim** (docstring, lines
~1841-1843 / 1880-1881). The gate's `_PILOT_RR_OFFSET_SECONDS = 7200` is applied **only to the approved true-UTC
request bounds** (shifting them onto the server clock for validation), **never to the response**.

**Normalized candles (what staging accepts).** `research/market_data/tim_is6_50_xauusd_native_candles.py:
native_bridge_pages_to_utc_rows` converts raw→true-UTC with a **single subtraction applied exactly once**:
`utc = server_epoch − server_utc_offset_seconds`. The offset is **required, explicit, no default**; it is
**reconciled against the pinned calendar at the resulting UTC instant** (fail-closed on a wrong/zero offset, a
non-minute offset, or a span crossing the +3→+2 DST change). Pilot-window regime = **+2 / 7200 s**. Downstream
`map_source_open_to_event_start_utc` is the identity map on the already-subtracted open (so the offset lives in one
place).

**Retained dated evidence (what it proves — and does NOT).** Per RULE 11 / scope honesty:

| File | Date | Terminal | Symbol/route | Result | Scope |
|------|------|----------|--------------|--------|-------|
| `docs/evidence/broker_timezone_evidence_v1.md` | 2026-07-01 | TradersWay-Demo | EURUSD M1, count route | UTC+3 (EEST summer), "server − 3h" | summer-only, DST-dependent |
| `docs/evidence/broker_timezone_evidence_v2_pretransition.md` | 2026-10-24 | TradersWay-Demo | EURUSD M1 | PARTIAL / time-gated — winter offset NOT established (market closed → stale bar) | reachability + controls only |
| `docs/evidence/broker_timezone_evidence_v2_winter.md` | 2026-11-19 | TradersWay-Demo (isolated loopback) | EURUSD M1, count route | **UTC+2 / 7200 s VERIFIED** — 3 completed bars, implied offsets [7200,7200,7200] s, residuals [1,2,3] s | winter-season + single-observation bound |

Plus a **Non-retained** #50-source M1 control recorded in TIM Programme Control (2026-11-30: newest bar server
`20:37Z` vs real UTC `18:37Z` ⇒ **+2** on the Live #50 source). **Exact UTC comparison on record:** the v2-winter
triple (raw server epoch − independent NTP-UTC epoch = 7200 s, residuals ≤3 s) and the #50 M1 control (+2).

**All retained repo evidence is TradersWay-Demo / EURUSD / M1 / count-route** → it proves the `copy_rates`
**mechanism** (epochs are server-local; true UTC = subtract the offset), **not the #50 axis, not XAUUSD/gold, not any
D1/H4/M15 boundary or grid, and not via the range route.**

**UPDATE 2026-12-04 — gathered firsthand via the authorized terminal inspection** (Nuno authenticated; agent
read-only, value-blind). New record: `docs/evidence/broker_timezone_evidence_v3_is6live_xauusd_terminal.md`. On
`IS6Technologies-Live` / `XAUUSD.std`: (a) **D1 server-day boundary = 00:00 server** (`d1_boundary_local_min = 0`;
daily bar `2026.11.26 00:00`); (b) **H4 grid 00/04/08/12/16/20**, **M15 grid :00/:15/:30/:45** (bars `2026.11.24 12:00`,
`2026.12.04 14:15` + axis labels; the 04:00/20:00 and :30/:45 points are *entailed* by the pinned interval, not each
separately observed); (c) **independent in-band UTC anchor = +2** (real UTC `15:10:20Z` vs server display clock
`17:10:21`, skew-corrected 7200 s). 3-refuter adversarial check: offset + grid CONFIRMED (high); governance refuter
required two caveats, both applied below. **Two scope limits (do not treat the evidence as "#50-direct"):** (1) the
viewer connected to a **different IS6Technologies-Live account, not the TIM #50 terminal** (logins differ by last
digit; the inspected one matches a separate workstream) — the facts transfer only because the offset/boundary/grid are
**server+symbol properties**, and #50 is on `IS6Technologies-Live`/`XAUUSD.std` **per record** (operator to confirm
that binding); (2) the anchor reads the **server display clock**, so it corroborates the **server-offset premise** the
staging `−7200` subtraction relies on — **consistent with** the "+2-must-be-subtracted" side and **inconsistent with**
the "treat-as-UTC" side — stated as a **measurement/consistency note, not a verdict** on the PM-owned Amber (not
adjudicated here). The operator still formally asserts the three acceptance refs against the reconciled #50 binding.

**UPDATE 2026-12-04 (Part 50) — #50 binding CONFIRMED, caveat (1) closed.** Via the established operator access, the
deployed **#50 bridge identity config** (`C:\GuvFX\tenants\50\bridge.env.bat`, read value-blind — key names + match
booleans only) pins `MT5_EXPECTED_LOGIN` = the recorded #50 login (last-two match confirmed; full value never printed)
and `MT5_EXPECTED_SERVER = IS6Technologies-Live`; no symbol and **no range-gate flag** present (gate stays OFF).
Corroborated in-repo: `tim_instrument_registry.py:33 SERVER_IDENTITY = "IS6Technologies-Live"`, approved instrument
`broker_native_symbol = "XAUUSD.std"`; `tim_is6_50_xauusd_native_candles.py BROKER_NATIVE_SYMBOL = "XAUUSD.std"` +
`bind_pilot_identity`; `tim_is6_50_xauusd_pilot.py` names *"the first historical XAUUSD.std M1 batch on
IS6Technologies-Live account #50"*. **So #50 = login `…32` / `IS6Technologies-Live` / `XAUUSD.std`.** This differs from
the Part-49 viewer (a sibling `IS6Technologies-Live` account, login `…31`), so the §1 axis facts — **server+symbol
properties** — **transfer to #50**: caveat (1) is resolved. Caveat (2) (server-display-clock anchor vs raw-epoch; the
PM-owned Amber) is unchanged and still un-adjudicated. The §7 in-window calibration remains the one way to anchor the
axis on a **#50-window candle** itself (gate OFF; not run here). *Host aside (out of scope, posture-neutral):* the
`…\50` tenant-bridge **service** was not found under `*Bridge*/*Tenant*` (services present: `GuvFXBetaAgent` Running,
`GuvFXHostedExecutor` Running, `GuvFXTimSigner` **Stopped**) — bridge liveness not re-verified this packet; the gate is
OFF regardless, so no live read is possible.

## 2. Host + approved destination

- **Research runner (approved, merged):** `backend/backtests/management/commands/run_tim_is6_50_native_pilot.py`
  (`Command.handle`) → `backtests/tim_is6_50_native_pilot_runner.py:run_native_pilot` → research pipeline
  (`research/market_data/tim_is6_50_native_pilot_pipeline.py`: `preflight` → `acquire_stage_sign_admit`) →
  **SAVE** via `backtests/htf_pullback_dataset_api.py:submit_study_from_dataset` → **REPRODUCE** via
  `backtests/htf_pullback_study_api.py:reproduce`. Present on `main` at merge commit `03b25f2d`; imports resolve;
  wired end-to-end (confirmed `git show 03b25f2d --stat`).
- **Internal destination:** env var **`GUVFX_DATA_ROOT`** (`research/market_data/config.py`), validated fail-closed
  (absolute + repo-external, **no default, no repo fallback**). The runner does **not** read Django
  `settings.GUVFX_DATA_ROOT`; it injects `environ={GUVFX_DATA_ROOT: str(dest_root)}`, so the effective destination is
  the required **`--dest-root`** CLI argument. Validated at three points (preflight, staging, admission) against the
  same value.
- **Production destination value: UNDECLARED / UNVERIFIED.** Only a dev value is recorded
  (`/Users/nunoamaral/GuvFXData`); the `/srv/...` paths in the command docstring are **examples**. A `GuvFXData` NAS
  root exists but was provisioned for the RAW-ingestion workstream (`guvfx.raw.mt5.rates.v1`), **not** the TIM
  admitted-release destination. → **BLOCKER B: Sponsor must declare the sealed repo-external root (host + absolute path).**
- **Execution host:** **not** the production `guvfx-backend` container — its image predates the merged runner (built
  ~6 days before the 2026-12-04 merge), so an in-prod run would require an **unauthorized** image rebuild. Execution
  would run from a fresh checkout + venv (local, or a VPS host-side checkout) with `--dest-root` = the declared sealed
  root.
- **Prior signed NAS releases:** **none** of kind `guvfx.nas_admission.v1` exist. The only prior real NAS object is a
  RAW `guvfx.raw.mt5.rates.v1` object (different schema + location) → nothing to reconcile the admission writer
  against yet. The admission **writer** (`research/market_data/tim_native_release_adapter.py:admit_signed_native_release`
  → `<dest_root>/admitted/<name>/{bars.parquet, admission_manifest.json}`, schema `guvfx.nas_admission.v1`) and the
  governed **reader** (`htf_pullback_dataset_api._read_admitted_ohlc`) reconcile **structurally** (manifest fields,
  `canonical_parquet{relative_path, sha256}` digest-verified, `access=read_only`).

## 3. Bundle digests

- `--contract-bundle-digest` / `--validator-bundle-digest` are **not pinned anywhere in-repo**; they are **required,
  operator-supplied, run-time CLI inputs**, passed verbatim through runner → pipeline → stager into the staged **v0.4**
  manifest and the v3 signing material (`research/market_data/tim_release_signing_v3.py:signing_material_v3`). The
  pilot preflight does **not** cross-check them against any pinned reference (only the calendar pin is pinned; the only
  binding is self-consistency: staged `manifest.*_digest == signature.*_digest`).
- **Resolution recipe (in-repo, run-time):** contract bundle = `_bundle_digest(paths)` (per-file `sha256_hex` of each
  sorted path, NUL-joined, then `sha256_hex` of the material) over `research/contracts/v0_3/<n>.schema.json` for `n`
  in `research/market_data/tim_contracts_v0_3.py:TIM_V0_3_SCHEMA_FILES`; validator bundle = `sha256_hex` of a single
  validator-module file. (Recipe lives in `tools/tim_release_v0_3_synthetic_smoke.py`,
  `tools/tim_session_release_builder.py`, `tools/tim_release_v3_operational_proof.py`.)
- → **BLOCKER C (newly surfaced ambiguity): the repo is internally inconsistent about the authoritative bundle for a
  v0.4 manifest.** The v0.3 smoke + v3-operational-proof hash `tim_contracts_v0_3.py` as the validator bundle; the
  v0.4 session builder hashes `tim_contracts_v0_4.py`; all three reuse the **v0.3** schema-file list for the contract
  bundle, and **no v0.4 schema-file list exists**. Which set the #50 v0.4 pilot must hash is a **Sponsor/operator
  decision not recorded in code, docs, or any packet**. Once declared, the operator computes the two 64-hex values at
  run time. (ADR-0124 exists but pins no concrete digest; keep strictly separate from the calendar pin `e04bb1d7…`.)

## 4. Scoped pin

`is6_xauusd_std_pilot_20261104_20261124_v1`, digest `e04bb1d7ef622ab8ef4b46fa172cbb1eec18fadb74189f5d54fe7784f7926e7a`,
status `approved`. Committed at `research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json`;
fixture-verified to load and match `PILOT_CALENDAR_DIGEST`. **NOT installed** to any destination `approved_calendars`
pin store (gated on the declared data root per §2; a pin-store write is explicitly out of scope for Part 49). It is a
**calendar** pin — not a contract/validator bundle digest.

## 5. Signer readiness

- Managed signer task **`GuvFX_TimBatchSigner`** Ready on `WIN-RD8VDS93DK7`; `C:\ProgramData\GuvFX\TIM\{batch,signing}`
  present; private key in place (never exported/passed). TIM holds verify-only (ADR-0070/0124).
- **Fixtures: `backtests.tests_tim_is6_50_native_pilot_runner` = 22 / 0 / 0 (pass/fail/skip).**
  - **Transfer** seam: `test_signer_handoff_fields_in_envelope_out_rehearsal` — drives the **same** `_subprocess_signer`
    symbol the live operator uses (fields-file in → envelope-file out) with a **disposable** key, producing a
    structurally valid + **trust-verifiable** v3 envelope (schema + operational-signature verify against the pinned
    disposable key + K-7 manifest↔envelope identity bind).
  - **Resume:** `test_stage_only_then_resume_does_no_second_read` — stage-only = exactly 3 bounded reads (one per
    D1/H4/M15); `--resume` = **0** additional broker reads, signs + admits + saves + reproduces; plus idempotency,
    refuse-without-staging, and tampered-admission-refused coverage.
- **GAP (not a Part-49 blocker, recorded):** the fixtures do **not** exercise the real out-of-band `wf_sign.ps1`
  handoff (candidate.zip packaging, `validation.receipt.json` pairing, `Start-ScheduledTask` trigger/poll, stale-output
  clear, `sig_matches_expected` reconciliation); and the host-side wrapper `C:\GuvFX\signer\wf_sign*.ps1` + staging dir
  `C:\Users\administrator\activation_stage\wf` are **not installed on the host** (repo `ops/tim_release_workflow/wf_sign.ps1`
  must be placed + RULE 9 AST-validated before first use). The fixtures use placeholder bundle digests (sha256 of
  `cb`/`vb`), not the real values (§3).

## 6. Remaining blockers

| # | Blocker | Owner | To clear |
|---|---------|-------|----------|
| A | Gold native D1/H4/M15 **axis evidence** — **GATHERED firsthand 2026-12-04** (D1 boundary 00:00 server; H4 00/04/08/12/16/20; M15 :00/:15/:30/:45; UTC anchor +2). **#50 binding now CONFIRMED (Part 50)** via the #50 bridge config + repo (login `…32`/`IS6Technologies-Live`/`XAUUSD.std`); the Part-49 viewer was a sibling account → axis facts transfer as **server+symbol** properties. Residual: PM axis Amber not adjudicated; refs not on a #50-window candle | operator + PM | operator formally asserts the 3 acceptance refs; PM adjudicates the axis Amber; optional §7 #50-window calibration (gate OFF) |
| B | Sealed production **`GUVFX_DATA_ROOT`** undeclared | Sponsor | declare **host + OS (still open — recommend a dedicated Linux runner, NOT the broker server)** + absolute repo-external path; **decide same-as-GuvFXData-NAS vs separate sealed root** (records keep them distinct — no-assumption rule) |
| C | Authoritative **contract/validator bundle** undeclared (v0.3 vs v0.4 inconsistency) + digests to be computed | Sponsor + operator | declare the authoritative bundle (validator = `sha256(tim_contracts_v0_4.py)`=B? ; is the v0.3-schema contract bundle authoritative for v0.4, or author a v0.4 list?) + **exact commit/tag** to pin; operator computes the two sha256 at run time. Recomputes + full Part-50 trace in `TIM_HTF_PULLBACK_P50_CONSOLIDATED_RECEIPT.md` |
| — | Signer out-of-band wrapper + staging dir not on host | operator | place `wf_sign.ps1` + dirs (RULE 9 AST-validate) |
| — | Scoped pin not installed | operator | install into the declared data-root `approved_calendars` (gated on B) |

**Access decision — RESOLVED 2026-12-04.** Nuno chose "sign in, inspect now" and authenticated; the authorized
read-only, value-blind terminal inspection was performed in the user's Chrome (agent entered no credentials).
Outcome in §1 + the new evidence record. **New residual (not an access block):** the terminal-access viewer bound to a
**different `IS6Technologies-Live` account, not the TIM #50 terminal**, so the axis facts stand as **server-wide**
evidence that transfers to #50 pending the operator's confirmation of #50's server/symbol binding (a #50-direct viewer,
if one exists, or the proposed gate-on calibration §7, would remove the transfer step).

## 7. Proposed (NOT run) smallest in-scope range calibration — CORRECTED (Part 50)

Only if the raw range response must still be tested after the §1 terminal-inspection evidence. **Separate from the full
Part-45 batch; NOT run in this packet; the gate stays OFF until a deliberate, separately-permissioned operator enable.**

**Correction (Part 50).** The earlier draft proposed capturing a *current* NTP-UTC instant at request time and taking
`raw − NTP-UTC` as the offset. That is wrong: a **November** candle's true-UTC open cannot be derived from a
**December** wall-clock, and a live-clock reading only measures the *present-day* offset (the §1 inspection already did
that — current server display clock = real UTC + 2 h, on 2026-12-04). To validate the **pilot window**, a specific
in-window candle's reported raw server-local time must be compared against an **independent, dated UTC reference for
that same candle**. The reference must be **external** — not the broker's own candle timestamp (that would be circular).

**Both interpretations (the discriminating test).** Take one in-window candle whose true-UTC open is independently
fixed at `T_utc`, with reported raw server-local open `t_raw`. In the +2 regime `t_raw = T_utc + 7200 s`:

| Interpretation | Rule | Predicted true-UTC open | vs reference `T_utc` |
|---|---|---|---|
| **A — treat server-local as UTC** (no subtraction) | `utc := t_raw` | `T_utc + 2 h` | **off by +2 h → MISMATCH** |
| **B — subtract offset** (staging `native_bridge_pages_to_utc_rows`) | `utc := t_raw − 7200` | `T_utc` | **MATCH** |

A single in-window candle with a known external UTC reference discriminates A from B: alignment under **B** together
with a clean **+2 h** miss under **A** confirms the subtraction for the window. Any other residual (e.g. +3 h, or 0) is
a finding to resolve **before** the pilot — do not proceed on assumption.

**Independent dated reference (pick one, external):**
- **Primary — a scheduled high-impact USD macro release** inside `[2026-11-04, 2026-11-24)` at a precise published UTC
  minute (e.g. a US CPI/PPI/retail-sales print at 13:30 UTC), taken from an **independent economic calendar**. Its
  official UTC time pins the M1 candle that carries the XAUUSD volatility spike. Fully external to the broker config.
- **Secondary — the weekly session open** (structural): the XAUUSD trading week opens ≈ Sun 22:00 UTC. *Caveat:* the
  exact session-open server minute is partly what the calibration tests (the pilot calendar trims gold to
  `01:05–23:55 +2`), so the macro-release anchor is preferred as the non-circular reference.

**Exact smallest request** (gate OFF here; the enable is a separate, explicit operator step). With the operator having
temporarily enabled the gate (NOT in this packet), issue **one** bounded **M1** `XAUUSD.std` range request over a narrow
true-UTC span bracketing the chosen reference instant `T_ref` — `date_from = T_ref − 10 min`, `date_to = T_ref + 10 min`
(the gate maps these onto the server clock internally); expect ~20 bars, the anchor being the spike bar (macro) or the
week's first bar (session). **Not** the whole Nov-4→24 window, and only the single timeframe needed to carry the anchor.
- **Controls (RULE 11):** the correctly-scoped probe → `200` + `mode:"range"` + the #50 identity echo *and* a bar at/near
  `T_ref`; an out-of-scope probe (`symbol=EURUSD`, `timeframe=H1`, or a `date_to` one second past the pinned TF bound) →
  `400`/`403` with **no** bars. The positive control (a bar is actually returned at the anchor) is mandatory before any
  negative is trusted.

**Pass criteria.** `t_raw − 7200 == T_utc` to within one M1 interval **and** `t_raw` (interpretation A) is off by
exactly +2 h ⇒ interpretation **B** validated **in-window**; the recorded `7200` offset holds for November. Otherwise
STOP and resolve.

**What it retains:** a dated, value-blind #50 **in-window calibration record** (the chosen reference + its external
source, the candle's raw time, the normalised `t_raw − 7200`, the reference `T_utc`, the match residual, and the +2 h
A-interpretation miss) — no OHLC, no login — e.g.
`docs/evidence/broker_timezone_evidence_v3_50_gold_inwindow.md` + a canonical JSON fixture, analogous to the v2-winter
record. It anchors the operator acceptance refs **in the pilot window** (§1's inspection established them only on the
current-day clock and on a *different* account).

## 8. Proposed smallest reviewed wording correction (raw vs normalized conflation)

**One** conflation found (behaviour is correct; wording only; PM/review sign-off before applying):
`research/market_data/tim_is6_50_xauusd_native_candles.py`, docstring of `map_source_open_to_event_start_utc`
(~lines 76-78). It states the bridge's reported instant **is** `event_start_utc` "exactly as the existing M1 reader
(`tim_is6_50_bridge_reader`) already does" — but the bridge instant is **raw server-local**, and that M1 reader is the
**recorded wrong-side (Amber) case** the same module flags (~lines 480-482) and the checklist flags (~lines 149-151).

- **Proposed replacement (first paragraph):** make clear that **in the native path this function receives the
  already-offset-corrected true-UTC open produced by `native_bridge_pages_to_utc_rows`, so the canonical-"Z"
  normalisation here is the identity**; and **drop** the "exactly as the existing M1 reader already does" analogy (that
  reader is the recorded wrong-side case and must not be cited as the model). No behaviour change (the callsite already
  feeds the post-subtraction true-UTC open).

---

### Posture (unchanged)

#50 range gate **OFF**; no live range read; no image rebuild; no operational signing; no pin-store write; no NAS
publication performed. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window + frozen holdout SEALED; broad
gold `is6_xauusd_std_v1` PENDING. Lifecycle PM-owned.
