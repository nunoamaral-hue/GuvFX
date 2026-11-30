# TIM IS6FX #50 — capture runner, read authority, host/filesystem proposal + operator checklist (GFX-TIM-IS6-50-SEAL)

> **STOP line.** Implementation + synthetic fixtures only. No merge, no host provisioning, no bridge rollout, no
> live identity or rates read, no capture. Scheduling + trading off; evaluator idle; EURUSD forward window
> `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` sealed. The live decision is separate and must use **fresh** UTC
> bounds taken after the host checks pass.

Implements ADR-0140 on branch `feat/tim-is6-50-sealed-runner`, stacked on PR #721.

## 1. Proposed host, filesystem, and service identities

**Recommendation: a dedicated Linux runner with POSIX storage; keep the Windows MT5 bridge separate.**

| element | proposal |
|---|---|
| **Capture runner host** | A dedicated **Linux** VM/container, separate from the trading terminal. It is an authenticated HTTP client to the #50 bridge over the existing private network and holds the sealed destination locally. |
| **Sealed destination filesystem** | **POSIX** (ext4/xfs) local volume; `GUVFX_DATA_ROOT` an absolute, repo-external path; sealed root `0700` owned by the `capture` identity. The merged store's `0700/0600` owner-only seal applies natively and is checkable by the committed verifier. |
| **Service identities** | Four distinct Linux system accounts — `capture`, `evaluator`, `researcher`, `release_builder`. Only `capture` owns/writes the sealed tree; the others get no traverse/read. The application boundary (`SealedReadAuthority`) maps each OS account → role. |
| **Windows MT5 bridge (separate)** | `scripts/mt5_signal_bridge.py` runs on the Windows terminal host (`MT5_TERMINAL_PATH` → #50), exposing read-only `/mt5/snapshots/account` + `/mt5/snapshots/rates?bind_identity=1` behind `GUVFX_AGENT_TOKEN`. No sealed storage lives on Windows. |

**Why Linux-first:** POSIX gives real cross-identity filesystem denial that the verifier exercises; it keeps the
seal off the trading host (least privilege); and it sidesteps the merged store's Windows `os.fchmod` crash.

**Known from configuration (committed):** the pinned binding (`guvfx_account_50` / login `51763832` /
`IS6Technologies-Live` / EURUSD→`EURUSD.std` / M1), the window bounds, bounded-paging defaults (≤1000 rows,
≤64 pages, 0 failed pages), the `bind_identity=1` echo route, the store's `0700/0600` + atomic write-once, and
the new identity-derived read authority. `GUVFX_DATA_ROOT` is validated absolute + repo-external with **no**
committed value.

**Operator must still verify (UNVERIFIED until on-host):**
1. the actual Linux runner host and the four provisioned service accounts;
2. the concrete `GUVFX_DATA_ROOT` sealed root, owned by `capture`, mode `0700`;
3. cross-identity **filesystem** denial — run the committed verifier once **as each** identity;
4. the deployed `IdentityRoleRegistry` maps each real OS account → its role (application binding);
5. the bridge host env (`MT5_TERMINAL_PATH`, `MT5_EXPECTED_LOGIN`, `MT5_EXPECTED_SERVER`, `GUVFX_AGENT_TOKEN`) and reachability;
6. **fresh** exclusive UTC bounds reconciled at run time.

**If a Windows runner is required instead (scoped, not chosen):** (a) fix `os.fchmod` first (it raises an uncaught
`AttributeError` on Windows → the first sealed write crashes; tracked as `task_6574c3b6`); (b) carry the seal with
**NTFS ACLs** — `icacls <root>` showing only `capture` with write and blocked accounts without read, **plus an
actual read attempt as each blocked account → access-denied**, plus a positive control (RULE-11); (c) the read
authority's `principal_provider` resolves the authenticated Windows identity (token/SID → account).

## 2. One-shot runner (`research/market_data/tim_is6_50_sealed_runner.py`)

Manual, non-scheduled. Requires (fail-closed) all of: `--cutoff-utc` (explicit, minute-aligned, exclusive),
`--as-of-utc` (completed-bar anchor), `--confirm-binding` (must equal the pinned binding), bounded requests
(`--page-rows`≤1000, `--max-pages`≤64, positive `--timeout-s`; failed pages tolerated is fixed at 0, not a CLI
knob), `--sealed-root` (absolute, repo-external), and the approved calendar. Output is **metadata only**. `--source synthetic` is the
only wired source; `--source live-bridge` raises `NotImplementedError` (Sponsor-gated). Tested with fixtures for
identity mismatch, an incomplete bar, unexpected gaps (quarantine, nothing sealed), and write-once idempotency.

## 3. Read authority (`tim_is6_50_sealed_read_authority.py` + store change)

`read_payload` now derives the role from the authenticated principal via an injected resolver and has **no role
argument**; unknown identities are denied. `SealedReadAuthority.read_rows` resolves the current authenticated
principal and reads with the derived role. Negative tests prove a blocked principal cannot read by supplying an
alternate role (there is none), and that an unknown identity is denied.

**Operator test on the chosen filesystem (how the real identities are exercised):** register each OS service
account in the deployed `IdentityRoleRegistry`; run, as each blocked account, a read through `SealedReadAuthority`
(or the verifier's check 9) against a synthetic sealed artifact before close → must be denied; confirm `capture`
(or any identity post-close) is allowed; confirm an unregistered account is denied. On POSIX also confirm the
`0700` directory blocks a direct filesystem read as each blocked account; on Windows use `icacls` + the read
attempt as each account.

## 4. Remaining operator checklist (UNVERIFIED until performed on the declared host)

- [ ] Declare the Linux runner host + provision the four service accounts.
- [ ] Create `GUVFX_DATA_ROOT` sealed root owned by `capture`, mode `0700`, repo-external.
- [ ] Run the committed verifier once **as each** identity; record the redacted 10-check table (checks 6–8 and the
      identity-bound 9/10 move to VERIFIED here).
- [ ] Configure + evidence the deployed `IdentityRoleRegistry` (each OS account → role); prove the negative case.
- [ ] Confirm the separate Windows bridge env + reachability (no secret in evidence).
- [ ] (If the live capture is later approved) take **fresh** exclusive UTC bounds at run time; retention remains
      **UNMEASURED** until the capture's own coverage verdict confirms it.
