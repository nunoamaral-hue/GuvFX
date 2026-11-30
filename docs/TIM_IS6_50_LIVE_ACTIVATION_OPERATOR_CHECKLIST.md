# TIM IS6FX #50 — live-read activation: operator checklist (GFX-TIM-IS6-50-SEAL, ADR-0140)

> **STOP line.** This PR WIRES `--source live-bridge` but keeps live mode **disabled by default**. It performs no
> live read (fake-bridge tests only, external network disabled). The one bounded live capture below is a
> **separate Sponsor decision**; nothing here provisions a host, rolls out a bridge, reads live, or captures.

## A. Preconditions — intended Linux host + real service identities (each a separate Sponsor-gated step; UNVERIFIED until done)

1. **Dedicated Linux runner host** provisioned (POSIX), separate from the Windows MT5 bridge.
2. **Four OS service identities** — `capture`, `evaluator`, `researcher`, `release_builder`; the runner runs as **`capture`**.
3. **Sealed destination** `GUVFX_DATA_ROOT/<fw-prefix>` owned by `capture`, mode `0700`, absolute + repo-external.
4. **Cross-identity enforcement VERIFIED** — run the committed verifier once **as each** identity (the redacted 10-check table PASS: capture writes; evaluator/researcher/release_builder denied on filesystem + application).
5. **Deployed `IdentityRoleRegistry`** maps each OS account → role (evidence the negative case: a blocked principal cannot read, and an unregistered one is denied).
6. **Windows #50 bridge** reachable from the runner, with `MT5_TERMINAL_PATH` → #50, `MT5_EXPECTED_LOGIN=51763832`, `MT5_EXPECTED_SERVER=IS6Technologies-Live`, and `GUVFX_AGENT_TOKEN` provisioned **on the bridge** (the server-side credential).
7. **Approved calendar pin** file on the host + its approved `calendar_id`.

## B. Activation — the one bounded live capture (Sponsor decision; run as `capture`)

1. Pin the approved **endpoint** and supply the token via the environment **only** — never CLI args, never logged:
   `export GUVFX_BRIDGE_ALLOWED_ENDPOINT=https://<approved-#50-bridge-host>[:<port>]` (comma-separated; the
   **scheme — which must be https — normalized host, and effective port** are pinned; case, trailing dot, and
   default-vs-explicit port are normalized) and `export GUVFX_AGENT_TOKEN=…` (from the secret store). The full
   endpoint of `--bridge-url` (scheme + host + port) must match a pinned endpoint and be https, or the run fails
   closed **before the token is sent** — a scheme downgrade or a different port on the approved host is refused.
2. Reconcile **fresh** exclusive, minute-aligned UTC bounds at run time (completed bars only): `cutoff = floor_minute(now)`; `as_of >= cutoff`.
3. Run, with explicit activation:
   ```
   python3 -m research.market_data.tim_is6_50_sealed_runner \
     --source live-bridge --activate-live-read \
     --bridge-url https://<#50-bridge-host> \
     --cutoff-utc <fresh> --as-of-utc <fresh> \
     --confirm-binding guvfx_account_50:51763832:IS6Technologies-Live:EURUSD \
     --sealed-root <GUVFX_DATA_ROOT>/<fw-prefix> \
     --calendar-pin <approved-pin.json> --calendar-id <approved-id> \
     --code-commit <rev> --timeout-s <N> --page-rows <3..1000> --max-pages <1..64>
   ```
4. Without `--activate-live-read` the command fails closed (`rc=1`, "DISABLED by default") and makes **zero** network calls. Every precondition (activation, url, token presence, binding, calendar pin, bounds, cutoff, sealed root) is validated **before** any transport is built, so a failed preflight makes zero network calls.

## C. Evidence (redacted; credentials out)

Record only metadata: source revision, UTC bounds, coverage verdict (COMPLETE/INCOMPLETE/QUARANTINED), accepted/expected/closure/unexplained counts, `content_sha256`, elapsed. **Never** the agent token, bar rows, or prices — the runner's output and receipts are metadata-only and the token is never printed. **Retention UNMEASURED** until the capture's own coverage verdict confirms the opening bars against the approved calendar.
