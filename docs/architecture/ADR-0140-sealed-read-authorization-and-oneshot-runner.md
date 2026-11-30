# ADR-0140 — Sealed-store identity-derived read authorization + one-shot capture runner (GFX-TIM-IS6-50-SEAL)

- **Status:** Proposed (implementation PR; stacked on #721). PM owns the lifecycle state; this ADR is not self-approved.
- **Date:** 2026-11-30
- **Scope:** `research/market_data/tim_is6_50_sealed_store.py`, new `tim_is6_50_sealed_read_authority.py`, new
  `tim_is6_50_sealed_runner.py`, the sealed-store verifier, and synthetic tests. No deploy, no host, no live read.

## Context

PR #720 merged the sealed store + capture library; PR #721 added the operator verifier + handoff. Two gaps were
found (recorded in TIM Programme Control, 2026-11-30):

1. **Read authorization was self-asserted.** `read_payload(reader_identity, reader_role, ...)` ignored
   `reader_identity` and authorized purely on the caller-supplied `reader_role` string. A blocked principal could
   read rows before close by passing a non-blocked role.
2. **No deployed entrypoint.** `capture()` is a library with no runnable, bounded, manually-invoked wrapper.

The capture host and sealed-destination filesystem are not pinned by committed code; both are operator-declared.

## Decision

1. **Identity-derived read authorization (API change, intentional).** `SealedStore.read_payload` now takes
   `reader_principal` + an injected `role_resolver` and derives the effective role; it has **no role parameter**,
   so a caller cannot assert a role. An identity that resolves to no known reader role is denied (deny-unknown).
   The pre-close blocked-role policy is unchanged. This is an approved API-surface change (this ADR + the Sponsor
   packet), not an in-passing edit; the only callers (the store's own fixtures and the verifier) are updated in
   the same PR.
2. **Application boundary** `tim_is6_50_sealed_read_authority`: `IdentityRoleRegistry` (authenticated principal →
   reader role; fail-closed on unknown) and `SealedReadAuthority.read_rows` (resolves the current authenticated
   principal via an injected `principal_provider` — default: the OS account of the **effective UID** via a trusted
   `pwd` lookup, **not** `$LOGNAME`/`$USER`, so the environment cannot spoof the identity — derives the role, and
   reads at a **trusted clock** via an injected `clock_provider`; an unresolved principal/clock fails closed). The
   read path exposes **neither a role nor a time argument**, so a blocked
   principal can assert neither an alternate role nor a post-close instant. The barrier therefore holds at two
   layers — OS ACLs on the sealed root AND this application boundary.
3. **One-shot runner** `tim_is6_50_sealed_runner`: a manual, non-scheduled entrypoint around `capture()` requiring
   an explicit exclusive cutoff + completed-bar anchor, an explicit confirmation of the pinned #50
   account/server/symbol binding, bounded requests, a configured repo-external sealed destination, and
   metadata-only output. For this packet only a synthetic fixture transport is wired; the live-bridge transport is
   Sponsor-gated and intentionally raises `NotImplementedError`, so no live read is possible from this module.
4. **Proposed topology:** a dedicated **Linux** runner with **POSIX** storage, with the **Windows MT5 bridge kept
   separate** (read-only data source). See `docs/TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md`. On POSIX the store's
   `0700/0600` owner-only seal applies natively and is verifiable by the committed verifier. If a Windows runner
   were ever required instead, the `os.fchmod` crash (task_6574c3b6) must be fixed first and the seal carried by
   NTFS ACLs verified with `icacls` + a read attempt as each blocked account.

## Consequences

- The sealed read path can no longer be bypassed by a self-asserted role; unknown identities are denied.
- `read_payload`'s signature changed; any future caller must go through `SealedReadAuthority` or supply an
  authenticated principal + resolver. No production caller existed, so blast radius is the fixtures + verifier.
- The runner makes a bounded, fail-closed, metadata-only capture reproducible and reviewable before any live run.
- Actual-host enforcement (OS ACLs, real service identities, the deployed registry binding, fresh UTC bounds)
  remains **UNVERIFIED** until performed on the declared host; the live decision stays separate.
