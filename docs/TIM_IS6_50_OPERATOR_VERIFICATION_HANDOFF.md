# TIM IS6FX #50 — operator verification handoff (GFX-TIM-IS6-50-SEAL)

> **STOP line.** Documentation + a committed, reviewed synthetic verifier only. No host action, no bridge rollout,
> no live identity or rates read, no capture, no schedule, no evaluator run. The EURUSD forward window
> `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` stays sealed. The live capture and the #50-only echo rollout are
> a **separate Sponsor decision** (see the conditional request at the end).

Base: `origin/main 2f53f22e` (PR #720 merged). 40 synthetic fixtures green (36 sealed-store + 4 identity-echo).

> **Reconciled with the implementation (ADR-0140, branch `feat/tim-is6-50-sealed-runner`, stacked on this PR).**
> The app-binding requirement in B3 / check 10 is now **implemented**: `read_payload` derives the reader role from
> the authenticated principal and has no role argument (a blocked principal cannot read by supplying an alternate
> role; unknown identities are denied), and `SealedReadAuthority` is the boundary. The verifier's check 9 now
> exercises that real authority (plus a deny-unknown control). A one-shot runner wraps the capture library
> (synthetic-only; live-bridge Sponsor-gated). Proposed host/filesystem (a dedicated **Linux** runner with POSIX
> storage; Windows MT5 bridge kept separate) and the full operator checklist are in
> `docs/TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md`. On a POSIX runner the `os.fchmod` caveat below does not arise;
> it applies only if a Windows runner is later required (fix tracked as `task_6574c3b6`). Actual-host checks remain
> **UNVERIFIED** until performed.

## 0. Sponsor action (gate)

**Name an authorized operator** with shell access to the **intended #50 capture host** — the host whose bridge is
bound to GuvFX account #50 (MT5 login `51763832`, server `IS6Technologies-Live`), where the sealed destination
`<GUVFX_DATA_ROOT>/<fw-prefix>` will live. Nothing below runs until that operator is named.

## 1. Prerequisites the operator confirms or provisions (host)

- **B1 — sealed destination.** `<GUVFX_DATA_ROOT>/<fw-prefix>` exists, owned by the **`capture`** service identity,
  no group/other access.
- **B2 — four distinct OS service identities:** `capture`, `evaluator`, `researcher`, `release_builder`. Only
  `capture` may write/traverse the sealed tree.
- **B3 — application role binding.** The `reader_role` the application passes to the store is **derived from the
  authenticated OS identity**, never self-asserted by the caller.

**Host-OS honesty (must be read before B1/B2).** The store's owner-only hardening (`_harden_dir` /
`_write_once_owner_only`) uses POSIX `chmod`/`fchmod`.
- **On POSIX hosts** these set `0700` dirs / `0600` files from the first write, and the verifier checks them.
- **On Windows hosts** `os.chmod` only toggles the read-only bit and `fchmod` is unsupported (the store swallows
  the error) — **so the POSIX seal is inert there.** If #50 is a Windows host, the real seal is **NTFS ACLs** that
  must be provisioned for the four identities, and the verifier reports the mode/owner/filesystem checks as
  `UNVERIFIED (NON_POSIX...)`. The operator then verifies the ACLs with `icacls` **and** by attempting a read of
  the sealed payload as each blocked service account (expected: access denied). Do not treat Windows checks as
  passed on the verifier alone.

## 2. Procedure — run the committed verifier once as each identity

Script (committed on the review branch below; stdlib-only; imports the merged store; touches only `--root`;
prints redacted PASS/FAIL/UNVERIFIED — reason **codes** only, never a path/host/user/UID/byte/hash):

`research/market_data/tim_is6_50_sealed_verify.py`

Against an **isolated** `--root` (no real bars), in order:

1. as **capture** — `python3 research/market_data/tim_is6_50_sealed_verify.py --root <ISO> --map <capture_osuser>:capture`
2. as **evaluator** — `... --root <ISO> --map <evaluator_osuser>:evaluator`
3. as **researcher** — `... --root <ISO> --map <researcher_osuser>:researcher`
4. as **release_builder** — `... --root <ISO> --map <release_builder_osuser>:release_builder`
5. as **capture** — `... --root <ISO> --cleanup`  (removes the synthetic verify tree)

Pass one `--map OSUSER:ROLE` per run binding **that run's** authenticated OS user to its role (this is what makes
check 10 report `PASS (BOUND)` instead of `UNVERIFIED (SIMULATED)`). A self-asserted role that differs from the
bound identity is refused (`FAIL SELF_ASSERTED_MISMATCH`) — a built-in negative control.

## 3. Ten-check redacted result table (PASS / FAIL / UNVERIFIED — codes only)

| # | check | by identity |
|---|-------|-------------|
| 1 | capture publishes + `verify()` is metadata-only; non-capture write denied | capture |
| 2 | sealed dir `0700` / files `0600` / no group-or-other (POSIX; Windows → UNVERIFIED, use `icacls`) | capture |
| 3 | sealed artifacts owned by the acting (capture) identity (POSIX; Windows → UNVERIFIED) | capture |
| 4 | write-once: a differing second write refused, prior bytes intact | capture |
| 5 | quarantine metadata-only, `0700`/`0600`, preserves prior artifact | capture |
| 6 | **filesystem** read of the sealed payload DENIED | evaluator |
| 7 | **filesystem** read of the sealed payload DENIED | researcher |
| 8 | **filesystem** read of the sealed payload DENIED | release_builder |
| 9 | **application** row read DENIED to each blocked role before close; ALLOWED at/after close | capture + each |
| 10 | the role used for access is BOUND to the authenticated OS identity (not self-asserted) | each |

**Redaction:** PASS/FAIL/UNVERIFIED + reason code only. No paths, host names, user names, UIDs, bytes, real
hashes, bar rows, or prices — in the table or any log.

## 4. Build-environment evidence (already produced; dev box, synthetic, cleaned up)

On `2f53f22e`, POSIX dev box, isolated root removed after the run:

- **PASS:** 1, 2, 3, 4, 5, 9; and **10 = PASS (BOUND)** when the role is derived from the declared map (self-asserted
  role refused).
- **UNVERIFIED:** 6, 7, 8 — **missing prerequisite:** the four distinct OS service identities on the intended #50
  host (a single identity cannot demonstrate cross-identity filesystem denial). On a Windows #50 host, 2 and 3 are
  additionally UNVERIFIED by mode and carried by NTFS ACLs (`icacls`).

Checks 6–10 under the real principals turn VERIFIED only at #50-host provisioning (B1–B3). Provisioning the host is
also what the live capture requires, so the two converge.

## 5. Conditional Sponsor decision request (staged until checks 6–10 PASS)

Returned separately to the Sponsor; **nothing is started**.

- **Scope:** (1) **#50-only echo rollout** — single bridge; default route byte-identical; pre-flight parse-check +
  `MT5_EXPECTED_LOGIN=51763832` / `MT5_EXPECTED_SERVER=IS6Technologies-Live` confirm; rollback = revert the single
  file + restart. (2) **one bounded capture** (not a schedule).
- **Execution route:** `GET /mt5/snapshots/account` + `GET /mt5/snapshots/rates?bind_identity=1` — read-only, **not
  demo-walled**, **SUPPORTED, Sponsor-gated, NOT BLOCKED**; identity bracket before + per-page + after, fail-closed
  on mismatch; raw login compared constant-time and discarded.
- **Exact UTC bounds (reconciled to request time `2026-11-30T10:31:50Z`):**
  `[2026-11-30T00:00:00Z, 2026-11-30T10:31:00Z)` — half-open, minute-aligned, **end exclusive == start of the
  current incomplete minute** (`[10:31,10:32)`), last **complete** bar `[10:30Z, 10:31Z)`; **631 M1 minutes**. The
  operator re-reconciles `cutoff = floor_minute(now)` at execution.
- **Expected coverage:** `expected_bar_count(approved_calendar, start, cutoff)` — ≈631 in-session minutes minus
  declared closures; COMPLETE iff zero unexplained missing.
- **Unprotected dates:** `2026-11-30T10:31:00Z` → `2026-12-19T00:00:00Z` (not a substitute for the post-close read
  or a daily cadence). **Retention UNMEASURED.**

## 6. Safety

STOP before any bridge rollout, live identity/rates read, or capture. Scheduling + trading off; evaluator idle;
EURUSD window sealed. No secret/credential content here (paths/identities redacted). Candidate A deployment and the
operator-led DB recovery rehearsal remain separate; Research Library #711 and quote contract #712 are independent.
PM-owned lifecycle Status unchanged.
