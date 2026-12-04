# GuvFX-TIM — HTF-pullback November XAUUSD pilot: Part-50 CONSOLIDATED receipt

**Status: consolidation + adversarial verification (ADR-0149, Part 50). Read-only + fixtures only.** No live range
read, no production image rebuild, no operational signing, no pin-store write, no NAS publication. The #50 range gate
stays **OFF**. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window `[2026-11-30, 2026-12-19)` + frozen holdout
SEALED; broad gold `is6_xauusd_std_v1` PENDING. Value-blind throughout (ids/digests/labels/counts/timestamps/status
only — no OHLC, login, token, key, or signature). **The full pilot batch (Part-45) is UNUSED.**

Date: 2026-12-04. Author: authorized #50 operator session. Method: existing operator access (reused) + code/doc reads +
one adversarially-verified trace workflow (2 trace agents + 2 verifier agents + 1 fixture-run agent; 5/5 done, 0
errors) + the Part-49 preflight receipt (`docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md`, whose §7 is corrected and §1
extended by this packet).

This receipt consolidates **what is verified** and **the exact remaining gap**. It does not advance lifecycle (PM-owned).

---

## A. Identity — #50 account / server / XAUUSD.std binding (Task 1, part 1) — **CONFIRMED**

Confirmed from two independent authoritative sources + the Part-49 chart as supporting evidence:

1. **Deployed #50 bridge identity config** (`C:\GuvFX\tenants\50\bridge.env.bat`, read **value-blind** via a probe
   that prints key *names* + match *booleans* only; the full login was never printed):
   `MT5_EXPECTED_LOGIN` = the recorded #50 login (last-two digits matched → `…32`); `MT5_EXPECTED_SERVER =
   IS6Technologies-Live`; **no `MT5_RATES_RANGE_PILOT_ENABLED` flag present → gate OFF**; no token in this file.
2. **Repo (authoritative binding):** `research/market_data/tim_instrument_registry.py:33 SERVER_IDENTITY =
   "IS6Technologies-Live"`; approved instrument `broker_native_symbol = "XAUUSD.std"`;
   `tim_is6_50_xauusd_native_candles.py BROKER_NATIVE_SYMBOL = "XAUUSD.std"` + `bind_pilot_identity`;
   `tim_is6_50_xauusd_pilot.py` names *"the first historical XAUUSD.std M1 batch on IS6Technologies-Live account #50"*.
3. **Supporting:** the Part-49 terminal viewer (a **sibling** `IS6Technologies-Live` account, login `…31`, a different
   workstream) proved the XAUUSD.std native grid/offset on that server.

**Result:** #50 = login `…32` / server `IS6Technologies-Live` / symbol `XAUUSD.std`. Because the Part-49 axis facts
(D1 boundary, H4/M15 grid, +2 offset) are **server + symbol properties**, and #50 is on the **same** server and symbol,
they **transfer to #50**. The Part-49 caveat "viewed a different account, not #50-direct" is therefore **resolved** for
the binding; what remains on the axis is the **PM-owned Amber** (server-display-clock anchor vs raw-epoch — a
measurement/consistency note, *not* adjudicated here) and the operator's formal assertion of the three acceptance refs,
ideally anchored on a **#50-window candle** via the §7 calibration (gate stays OFF this packet).

> *Host aside (out of Part-50 scope, posture-neutral):* the `…\50` tenant-bridge **service** was not found under a
> `*Bridge*/*Tenant*` name (services present: `GuvFXBetaAgent` Running, `GuvFXHostedExecutor` Running, `GuvFXTimSigner`
> **Stopped** — divergent from the Part-48 "bridge Running / signer Ready" snapshot). Bridge liveness was **not**
> re-verified this packet; it does not affect posture — the gate is OFF, so no live read is possible either way.

## B. Timestamp calibration — §7 of the preflight receipt CORRECTED (Task 1, part 2)

The earlier §7 draft proposed subtracting a **current** NTP-UTC instant from a **November** candle's raw time — which
is meaningless (a November candle's true-UTC cannot come from a December wall-clock; a live-clock reading only measures
the present-day offset, which the Part-49 inspection already did: current server display = real UTC + 2 h on 2026-12-04).

**Corrected method** (now in `docs/TIM_HTF_PULLBACK_P49_PREFLIGHT_RECEIPT.md` §7): compare **one specific in-window
(November) candle's reported raw server-local open** against an **independent, dated UTC reference for that same
candle**. Both interpretations, for a candle whose true-UTC open is externally fixed at `T_utc`, with reported raw
`t_raw` (+2 regime ⇒ `t_raw = T_utc + 7200 s`):

| Interpretation | Rule | Predicted true-UTC open | vs reference `T_utc` |
|---|---|---|---|
| **A — treat server-local as UTC** | `utc := t_raw` | `T_utc + 2 h` | **off by +2 h → MISMATCH** |
| **B — subtract offset** (staging path) | `utc := t_raw − 7200` | `T_utc` | **MATCH** |

- **Independent reference (external, non-circular):** *primary* — a scheduled high-impact USD macro release inside
  `[2026-11-04, 2026-11-24)` at a precise published UTC minute (e.g. CPI/PPI/retail sales at 13:30 UTC), from an
  independent economic calendar, pinning the M1 candle that carries the XAUUSD spike; *secondary* — the weekly session
  open (≈ Sun 22:00 UTC), with the caveat that the exact session-open server minute is partly what is under test.
- **Exact smallest request** (gate OFF here; enable is a separate explicit operator step): **one** bounded **M1**
  `XAUUSD.std` range request over `date_from = T_ref − 10 min` … `date_to = T_ref + 10 min` (true-UTC bounds; the gate
  shifts them onto the server clock internally); ~20 bars; the anchor is the spike/first bar. Not the whole window;
  single timeframe only.
- **Controls (RULE 11):** correctly-scoped → `200` + `mode:"range"` + #50 identity echo **and a bar at/near `T_ref`**
  (positive control mandatory before any negative is trusted); out-of-scope (`EURUSD`, `H1`, `date_to` 1 s past the
  bound) → `400`/`403`, no bars.
- **Pass criteria:** `t_raw − 7200 == T_utc` to within one M1 interval **and** interpretation A is off by exactly +2 h
  ⇒ interpretation **B** validated in-window; recorded `7200` offset holds for November. Otherwise STOP and resolve.

This calibration is **proposed, not run**; the gate stays OFF. It is the one step that would anchor the acceptance refs
on a #50-window candle rather than on the current-day clock + a sibling account.

## C. Research destination (Task 2, Blocker B) — **NOT verifiable from records; gap is LARGER than previously framed**

**Mechanism (verified exact, by direct read):** the destination resolves through
`research/market_data/config.py:resolve_real_data_root` on env `GUVFX_DATA_ROOT`, fail-closed (must be set, absolute,
repo-external; **no default, no repo fallback**; `backend/guvfx_backend/settings.py:193 GUVFX_DATA_ROOT = env(...)`
with no default). The runner `run_tim_is6_50_native_pilot` has **`--dest-root` required** and injects
`environ={GUVFX_DATA_ROOT: str(dest_root)}`, so the **effective destination is whatever `--dest-root` the operator
passes**, re-validated at preflight/staging/admission. `admit_signed_native_release` writes
`<dest_root>/admitted/<name>/{bars.parquet, admission_manifest.json}` (schema `guvfx.nas_admission.v1`); the reader
`htf_pullback_dataset_api.py` resolves the root fail-closed and digest-verifies TOCTOU-safe, `access=read_only`.

**Verdict: `verified_from_records = false`.** No approved TIM admitted-release destination (host + absolute path) is
recorded anywhere in code, docs, ADRs, or packets. It cannot be reverse-traced because **no `guvfx.nas_admission.v1`
object has ever been written** (no prior artefact to read a path from). Only a **dev** value
(`/Users/nunoamaral/GuvFXData`) and **labelled `/srv/...` examples** exist.

**Adversarial verifier confirmed the verdict and corrected two supporting-narrative overreaches (gap is LARGER):**
- **Correction 1 — the existing NAS workflow's writer is out-of-repo.** `research/market_data/storage.py:RawStore` is
  **synthetic-only** (`limitations=["synthetic_test_only"]`, M1-only) and did **not** write the recorded real
  `guvfx.raw.mt5.rates.v1` object (that uses a different content-addressed `raw/objects`+`raw/manifests` layout; a
  whole-tree grep finds no in-repo writer of it). The real RAW writer is **out-of-repo** (the separate
  `guvfx-windows-history-agent`), unidentified. So the only "verified NAS workflow" is partly out-of-repo.
- **Correction 2 — the destination host is undecided, and is NOT the broker server.** `IS6Technologies-Live` is the
  MT5 **broker/trading** server (the #50 login server), **not** a storage host. The handoff docs
  (`TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md` §1, `TIM_IS6_50_OPERATOR_VERIFICATION_HANDOFF.md` §0-1) **recommend a
  separate dedicated Linux runner, kept distinct from the Windows MT5 bridge**, with host OS (Linux vs Windows) **still
  an open proposal**. So Blocker B is bigger than "declare a path": the **machine and OS are not settled**.
- **Non-conflation holds:** the Synology NAS Tailscale peer `100.73.130.98` is recorded only as the off-host **DB/DR
  backup** target; **no** record links it to the `GuvFXData` market-data root. The `GuvFXData` share itself is recorded
  as provisioned (2026-06-28) for **RAW ingestion**, explicitly **NOT** the TIM admitted destination.

**Recorded constraints the declared value must satisfy (not the value):** absolute, repo-external, mode `0700` (POSIX)
or NTFS-ACL equivalent, owned by the `capture` service identity, on the Sponsor-named capture-runner host.

> **Security finding (redacted, flagged — not fixed this packet).** Two committed handoff docs
> (`TIM_IS6_50_OPERATOR_VERIFICATION_HANDOFF.md`, `TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md`) carry the #50 MT5 login in
> **cleartext**, contrary to the project's value-blind posture for the #50 identity. This predates Part 50 and is **not**
> in any file this packet edits. Recommend the operator review whether those docs should redact the login. *(No secret is
> reproduced here; the login is withheld.)*

## D. Contract / validator bundle digests (Task 2, Blocker C) — **recomputed; NOT match-verifiable from records**

**Mechanism (verified):** `contract_bundle_digest` + `validator_bundle_digest` are **operator-supplied run-time
parameters**, passed verbatim through `run_native_pilot` → `acquire_stage_sign_admit` → the stager (which writes them
into a **v0.4** manifest: `_MANIFEST_SCHEMA_V04="3.1"`, `_CONTRACT_VERSION_V04="0.4"`) → `signing_material_v3`
(NUL-joined into the signed material). **`preflight()` runs no bundle-digest cross-check**; the pipeline binds only
**self-consistency** (staged `manifest.*_digest == signature.*_digest`). Only the calendar pin (`e04bb1d7…`) is pinned.

**Verdict: `verified_from_records = false`.** No accepted #50 / operational XAUUSD-v0.4 release manifest or envelope,
and not the trust store, records a concrete contract/validator bundle digest — so the values cannot be match-verified
against an accepted record.

**Offline recompute** (the in-repo `_bundle_digest` recipe; RULE 11 positive+negative controls passed; **independently
reproduced** by a second agent with a standalone `python3 -I` script — identical). Digests are not secrets:

| Value | sha256 |
|---|---|
| `contract_bundle_digest` (over the 11 `TIM_V0_3_SCHEMA_FILES`) | `001ea4f599e2310616f07b32e54233e4e94fd9701c8c181f3984f212240ee334` |
| validator **candidate A** = `sha256(tim_contracts_v0_3.py)` | `eb487f13b85dca600d76e84bc950d4e28952958850de698f52b1e2e391cf8798` |
| validator **candidate B** = `sha256(tim_contracts_v0_4.py)` | `056fc014db98346a86003c0e40aa19ee122ad1984b6714a86bdf469c3ee5e568` |

**Production validator = candidate B (`tim_contracts_v0_4.py`) — BY INFERENCE, not a records match.** Grounds: the #50
stager writes a v0.4 manifest; the only tool hashing the v0.4 module is `tim_session_release_builder.py`; and the
v0.4-only session validators (`validate_gap_set_v1`, `validate_no_tick_evidence_v1`,
`validate_session_quality_coverage_v2`, `validate_session_timezone_evidence_v2`) have **no `.schema.json` counterparts**,
so only candidate B captures the v0.4 contract surface.

**Verifier nuances (no overreach, but recorded for honesty):**
- Candidate B as "the production validator" is **module-identity reasoning, pending Sponsor declaration**, not a
  verified concrete-digest fact. State it as a *candidate*.
- **Completeness:** candidate A's value (`eb487f13…`, the **v0.3** module) **is** committed — as a bare file checksum in
  `evidence/manifests/GFX-EVD-TIM-C3-coverage-and-evidence-correction.json:70`. It is the **only** recomputed value
  appearing in any committed evidence, and it is **candidate A (v0.3)** — which cuts *against* B being "the production
  validator" and **reinforces** the open v0.3-vs-v0.4 inconsistency rather than resolving it.
- Two further gaps: (a) the recompute is **commit-sensitive** — `tim_contracts_v0_4.py` + the 11 v0.3 schema files must
  be pinned at an **exact commit/tag** for the signed digest to be reproducible; (b) for a v0.4 release the contract
  bundle still hashes **only the v0.3 schema list** (no v0.4 list / `research/contracts/v0_4/` exists), so it does **not**
  cover the v0.4-only session schemas — whether that is authoritative for v0.4 is itself undeclared.

**Trust config (read, value-blind):** one active operational key (`ed25519-ff37421d…`, `ed25519-v1`, valid
2026-11-26→2027-11-26); `tim_signing_cross_repo_lock.json` pins field order + NUL-join with **placeholder** test
vectors, not real digests. Signer host `WIN-RD8VDS93DK7`, task `GuvFX_TimBatchSigner Ready` (per record). No key bytes
or signatures read/reproduced.

## E. Signer transfer + resume fixtures (Task 2) — **PASS (fixture-level)**

`backend/.venv/bin/python manage.py test backtests.tests_tim_is6_50_native_pilot_runner` → **22 passed, 0 failed, 0
skipped** (1.480 s; local PostgreSQL available; `test_dev` DB migrated, ran, destroyed cleanly). No source changes.

- **Transfer seam PASS** — `test_signer_handoff_fields_in_envelope_out_rehearsal`: imports the operator's own
  `_subprocess_signer`, feeds a staged `request.fields.json` in → envelope out via a **disposable-key fake managed
  signer** honouring the same `wf_sign.ps1 --fields-file/--out` contract, then verifies the v3 envelope with
  `validate_release_signature_v3` + `verify_operational_release_signature_v3` against the pinned (disposable) trust
  store, incl. the K-7 manifest↔envelope identity bind.
- **Resume PASS** — `test_stage_only_then_resume_does_no_second_read`: stage-only = exactly **3** transport calls (one
  bounded read per D1/H4/M15), no admission/study_id; `resume=True` → `read_performed False`, transport calls stay at
  **3** (0 additional broker reads), producing `study_id` + `reproducible=True` + signed/admitted. Supporting:
  `test_valid_resume_reuses_verified_admission_no_readmit` and `test_resume_without_staging_refuses_and_does_not_read`
  both PASS.
- **Caveat:** fixture-level seams only (in-process fake bridge + disposable key); this does **not** exercise the real
  #50 bridge, the real managed signer, or the operational trust key — all out of scope here.

---

## Consolidated status — what is verified vs the exact remaining gap

**Verified this packet:**
- #50 identity/server/symbol binding (login `…32` / `IS6Technologies-Live` / `XAUUSD.std`); Part-49 axis facts transfer
  as server+symbol properties; gate confirmed OFF from the #50 bridge config. *(A)*
- §7 calibration method corrected (in-window candle vs external dated UTC reference; both interpretations; exact request
  + controls + pass criteria). *(B)*
- Destination **mechanism** (fail-closed `GUVFX_DATA_ROOT`, `--dest-root`-driven). *(C)*
- Digest **mechanism** + the three concrete recomputes (RULE-11 controlled, independently reproduced) + production
  validator **candidate** identity. *(D)*
- Signer transfer + resume **fixtures** PASS 22/0/0. *(E)*

**Exact remaining gap (unchanged blockers, sharpened):**
- **Blocker A (axis):** PM-owned Amber un-adjudicated; operator's 3 acceptance refs not yet formally asserted on a
  #50-window candle. *(Owner: PM + operator.)*
- **Blocker B (destination):** approved TIM admitted-release destination **host + OS + absolute repo-external path**
  undeclared; **same-as-`GuvFXData`-NAS vs separate sealed root** undecided. *(Owner: Sponsor.)*
- **Blocker C (digests/bundle):** authoritative validator (`sha256(tim_contracts_v0_4.py)`=B?), whether the v0.3-schema
  contract bundle is authoritative for v0.4 (or a v0.4 schema list must be authored first), and the **exact commit/tag**
  to pin — all undeclared. *(Owner: Sponsor + operator.)*
- **Signer:** real-bridge / real-managed-signer / operational-key path unexercised by design (fixtures only).

### Decisions the existing records cannot settle (surfaced for the governance path — no action taken)

1. **Destination (B):** declare the capture-runner host + OS (records *recommend* a dedicated Linux runner, distinct
   from the Windows MT5 bridge — not decided) and the sealed absolute repo-external `GUVFX_DATA_ROOT`; and decide
   **explicitly** whether it is the same physical `GuvFXData` NAS as RAW ingestion or a separate sealed root (records
   keep them distinct — the no-assumption rule forbids reuse-by-default).
2. **Bundle (C):** declare the authoritative validator bundle (candidate B?) and whether the v0.3-schema contract bundle
   is authoritative for a v0.4 release, and pin the exact commit/tag for both sha256.

These are Sponsor / Sponsor+operator governance decisions near the signing/data boundary (Amber/Red); they are **not**
settleable from code, docs, or any packet, and nothing here advances them.

---

### Posture (unchanged)

#50 range gate **OFF**; no live range read; no image rebuild; no operational signing; no pin-store write; no NAS
publication performed. Scheduling/trading OFF; evaluator IDLE; EURUSD forward window `[2026-11-30, 2026-12-19)` + frozen
holdout SEALED; broad gold `is6_xauusd_std_v1` PENDING; Part-45 full pilot batch UNUSED. Lifecycle PM-owned.
