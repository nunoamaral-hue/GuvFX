# TIM HTF-pullback native XAUUSD pilot runner (ADR-0149, Part 46 / Part 47)

**Status: DARK / review-only.** This packet builds and fixture-tests the dedicated, operator-invoked
runner for the **existing Part 45** XAUUSD pilot. It performs **no live reads, no operational signing, no
pin-store writes, and no gate changes**. The live range gate stays **disabled**. Scheduling and trading
stay **off**; the EURUSD forward window and the frozen study holdout stay **sealed**; the broad gold
calendar (`is6_xauusd_std_v1`) stays **PENDING**.

The runner is the single wiring that was missing when Part 45 deployed the reviewed `#50` bridge code: it
automates manual steps 2a-5 of [`TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md`](TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md)
end to end, reusing the already-reviewed components unchanged.

**Part-45 deployment state (reconciled, read before running).** The reviewed `#50` bridge code is **already
deployed** on `WIN-RD8VDS93DK7` (live `C:\GuvFX\tenants\50\mt5_signal_bridge.py`); the range-gate route is
**disabled** (the tenant env was restored to its pristine backup, so the route answers `403
rates_range_pilot_disabled`); the tenant watchdog `GuvFX_TenantBridgeWatchdog_50` is **re-enabled and
active**; `:8788` is untouched. So enabling the pilot is **an operator gate re-enable, not a redeploy** --
run [`set_range_gate_env.ps1 -Action enable`](#safe-tenant-environment-edit-enable--disable-the-gate) on
the host, restart the tenant bridge via Task Scheduler, do the single authorised read, then disable again.
No code is shipped and no watchdog change is made by enabling the gate.

## What it does (one command)

    preflight  ->  bounded D1/H4/M15 native range READ  ->  stage signing inputs
               ->  managed signing  ->  verified admission (x3)
               ->  SAVE the governed Strategy Lab study  ->  REPRODUCE it

Management command: `backtests/management/commands/run_tim_is6_50_native_pilot.py`
(`python manage.py run_tim_is6_50_native_pilot ...`). It is a thin CLI over
`backtests.tim_is6_50_native_pilot_runner.run_native_pilot`, which composes:

| Layer | Module | Responsibility |
|-------|--------|----------------|
| research (Django-free) | `research/market_data/tim_is6_50_native_pilot_pipeline.py` | preflight -> read -> stage -> sign -> admit |
| Django-aware | `backtests/tim_is6_50_native_pilot_runner.py` | the two governed steps above + save + reproduce |
| operator CLI | `backtests/management/commands/run_tim_is6_50_native_pilot.py` | argument surface, value-blind report |

Nothing constructs its own authority: the **bridge transport** and the **managed signer** are injected.
The study is pinned to the frozen `PILOT_XAUUSD_2026_11_SPEC`, so a release can never supply its own
calendar. Output is **value-blind** -- ids, digests, counts, a verdict and booleans only, never a price,
login, key, or signature byte.

## Preflight gates (all run before any broker call)

`preflight(...)` fails closed, in this order, and the transport is never touched if any gate raises:

1. **approved pilot pin** -- the supplied out-of-band pin store contains `is6_xauusd_std_pilot_20261104_20261124_v1`
   as `approved`, and its pinned digest equals the pinned pilot digest `e04bb1d7...7926e7a`;
2. **calendar bind** -- the pilot calendar binds by id and digest;
3. **operator-evidence acceptance** -- the same acceptance record admission requires (`utc_axis_anchor`,
   `d1_server_day_boundary`, `native_grid_alignment`);
4. **identity** -- the identity probe binds to the pinned `#50` identity (`IS6Technologies-Live`, XAUUSD)
   offline, with no broker call;
5. **destination** -- the research-storage root is absolute and outside the Git repository;
6. **signing config** -- the managed signing key id is pinned `active`, `ed25519-v1`, and valid at
   `created_at_utc`;
7. **per-timeframe bounds** -- the bounded, date-anchored D1/H4/M15 range requests build and prove
   in-bounds (a wrong/zero offset, or a span crossing the pinned DST change, fails closed here).

## Two-phase signing and resume

The one bounded broker read happens **only when no complete staged inputs already exist**. This gives two
operator shapes:

* **Full run** (managed signer reachable on-host): read -> stage -> sign -> admit -> study -> reproduce in
  one invocation, with `--signer-cmd` wrapping the approved `GuvFX_TimBatchSigner` handoff (below).
* **Stage-only, then resume** (the usual shape -- managed signer invoked out-of-band): `--stage-only` reads
  and stages, then stops. The operator hands each `staging/<release>/{manifest.json, request.fields.json}`
  to `GuvFX_TimBatchSigner`, which writes `staging/<release>/manifest.sig.json`. `--resume` then admits +
  runs + reproduces **with no second broker read**.

Resume and re-run are idempotent and fail-closed:
* **One-shot acquisition (Part 47).** Before the first broker call the pipeline atomically claims a durable
  per-root marker (`acquisition.oneshot.json`, `O_EXCL`). A rerun that finds the marker claimed but staging
  **incomplete** -- an interrupted acquisition or a concurrent start that lost the race -- **fails closed
  with a value-blind recovery report and never re-reads the broker**. The broker is read at most once per
  research root, ever; a genuine re-acquire is a deliberate operator action (remove the marker + any partial
  staging). A rerun that finds **complete** staging skips the read and the marker entirely.
* a resume with **incomplete** staging refuses (it will not read the broker);
* an already-signed release is **not** re-signed; an already-admitted release is **not** re-admitted (no
  duplicate publication);
* **Verified admission reuse (Part 47).** An already-admitted release is reused only after re-establishing
  the full release->admission binding: the staged signed release re-verifies against the pinned
  **operational public key**, the staged canonical parquet matches its signed digest, and the admitted
  parquet on disk equals that same signed, trust-verified digest. A matching hash recorded inside a local
  admission manifest alone is **not** sufficient; a mismatched or tampered admission is **rejected**, never
  silently reused or overwritten.
* the Strategy Lab study is idempotent on `(owner, --idempotency-key)` -- a re-run yields the **same**
  study, never a second one.

## The operator command

Full run (inline signer):

```
python manage.py run_tim_is6_50_native_pilot \
  --owner research@example.com --idempotency-key xauusd-pilot-2026-11-run1 \
  --dest-root /srv/guvfx/research_data \
  --calendar-pinstore /srv/guvfx/approved_calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json \
  --bridge-base-url https://<#50-bridge>:8807 \
  --trust-store /srv/guvfx/trust_store/operational_public_keys.json \
  --signing-key-id ed25519-<fingerprint32> \
  --created-at-utc 2026-11-25T12:00:00Z \
  --key-not-before-utc 2026-11-01T00:00:00Z --key-not-after-utc 2027-01-01T00:00:00Z \
  --contract-bundle-digest <sha256> --validator-bundle-digest <sha256> \
  --utc-axis-anchor-ref <ref> --d1-boundary-ref <ref> --d1-boundary-local-min 0 \
  --native-grid-alignment-ref <ref> \
  --signer-cmd 'powershell -File C:/GuvFX/signer/wf_sign_fields.ps1 -FieldsFile {fields} -OutFile {out}'
```

Stage-only, then resume:

```
python manage.py run_tim_is6_50_native_pilot ...same scope args... --stage-only
# sign each staged release out-of-band with GuvFX_TimBatchSigner (writes manifest.sig.json), then:
python manage.py run_tim_is6_50_native_pilot ...same scope args... --resume
```

**Secrets never go on the command line.** The bridge agent token is read from an environment variable
(name via `--agent-token-env`, default `GUVFX_AGENT_TOKEN`) and the command fails closed if it is unset.
`--server-utc-offset-seconds` defaults to `7200` (+2, the pinned pilot-window offset). `--expected-login`
is optional and, when set, pins the per-page identity echo to that `#50` login.

## Managed-signer handoff (`--signer-cmd`) -- reconciled with the existing signer

`--signer-cmd` does **not** sign; it wraps the **existing managed Windows signer** and keeps the private
key in place. The signer is the on-demand scheduled task **`GuvFX_TimBatchSigner`** on `WIN-RD8VDS93DK7`
under `guvfx_tim_producer`; its Ed25519 **private key lives only in `C:\ProgramData\GuvFX\TIM\signing`**
(ADR-0124 custody binding) and is never exported, never passed to this command, and never seen by the
Django process. TIM holds the **verification** half only (`tim_release_signing_v3`), per ADR-0070
("the producer signs; TIM only verifies").

The seam contract is **fields-file in -> signature-envelope-file out**: the command writes the staged
`request.fields.json` to `{fields}`, runs `--signer-cmd`, and reads the returned v3 envelope from `{out}`
(then structurally validates it before writing `manifest.sig.json`). The approved invocation the wrapper
must perform is exactly the Windows stage-2 handoff in
[`ops/tim_release_workflow/wf_sign.ps1`](../ops/tim_release_workflow/wf_sign.ps1):

1. stage the candidate + `request.fields.json` (+ validation receipt) into the signer's single-slot batch
   inbox, clearing any stale slot first;
2. `Start-ScheduledTask -TaskName GuvFX_TimBatchSigner` and wait for it to leave `Running`;
3. retrieve the single-slot `release.signature.json`, rejecting stale output whose `release_id` /
   `manifest_digest` do not match the candidate.

Because the key stays host-side in the task's custody, the **stage-only -> out-of-band sign -> resume**
shape is the norm: `--stage-only` produces the `request.fields.json` set, the operator drives
`GuvFX_TimBatchSigner` out-of-band to write each `manifest.sig.json`, and `--resume` admits with no second
broker read. The fixture test `test_signer_handoff_fields_in_envelope_out_rehearsal` rehearses this exact
seam contract with a **disposable** key (never the real one).

## Run-and-cleanup procedure

1. **Preflight first.** A dry identity/scope failure will stop before any broker read -- so a bad pin,
   dest, offset, identity, or signing key is caught with the transport untouched.
2. **Run once** (full, or stage-only -> resume). Confirm the value-blind report: `read_performed`,
   `releases_signed`/`releases_admitted` all true, `study_id` set, `reproducible: True`.
3. **Reproduce is the acceptance proof.** `reproducible: True` means a cold reproduce produced the
   byte-identical result digest. If it is `False`, treat the run as failed and stop.
4. **Cleanup.** A read writes no trading state and places no orders, so there is nothing to unwind on the
   broker. The staged + admitted files under `--dest-root` are research artefacts outside the repo; retain
   them as the study's immutable inputs (they are the reproduce source) or remove the `--dest-root`
   directory if the study is being discarded. Do **not** commit them.
5. **Disable the gate** on the host afterwards (see below). The gate is only ever enabled for the single
   authorized Part-45 pilot read and is returned to disabled immediately after.

## Scoped pin artifact -- installation

The committed artifact
[`research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json`](../research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json)
is the approved pin for **this** pilot: calendar id `is6_xauusd_std_pilot_20261104_20261124_v1`, digest
`e04bb1d7...7926e7a`, status `approved`.

* This packet **does not install** it to any live data root. Installation is a PM/Sponsor action: copy the
  file onto the host (recommended under the research data root, e.g.
  `$GUVFX_DATA_ROOT/approved_calendars/`) and pass its path to the runner via `--calendar-pinstore`.
* **Caution -- pilot vs the older M1 scoped calendar.** Do not confuse this native D1/H4/M15 pilot
  calendar (`is6_xauusd_std_pilot_20261104_20261124_v1`, `e04bb1d7...`) with the earlier **M1** scoped
  calendar (`is6_xauusd_std_scoped_20261124_v1`, digest `9731aa27...`). They are different calendars for
  different pilots; the runner's preflight pins the native one by digest and fails closed on any other.

## Safe tenant environment edit (enable / disable the gate)

[`deploy/tim-50-range-gate/set_range_gate_env.ps1`](../deploy/tim-50-range-gate/set_range_gate_env.ps1)
toggles **only** the three range-gate keys in the `GuvFX_TenantBridge_50` tenant env file, preserving every
other line (the bridge token, base URL, the pinned `#50` identity configuration, and the watchdog's
variables) byte-for-byte, with a timestamped backup first:

```
# enable (host only; the login is never written to Git):
.\set_range_gate_env.ps1 -EnvFile C:\path\to\tenant_50.env -Action enable -ExpectedLogin <#50 login>
# disable (returns the route to 403-disabled; touches no MT5):
.\set_range_gate_env.ps1 -EnvFile C:\path\to\tenant_50.env -Action disable
```

* **RULE 1:** the script never starts/stops a service. After it edits the file, the operator restarts
  `GuvFX_TenantBridge_50` via **Task Scheduler** (`Stop-ScheduledTask` / `Start-ScheduledTask`), never
  `Start-Process`/`nohup`.
* **RULE 9:** the script is ASCII-only; validate it with
  `[System.Management.Automation.Language.Parser]::ParseFile(...)` on the host before its first run (the
  command is in the script header). It leaves `:8788` and every other route untouched.

This is the same safe edit as Part 45's `APPLY_AND_ROLLBACK.md` step 3 / rollback, packaged so enabling or
disabling the gate preserves the existing identity configuration and watchdog.

## CI evidence

`backtests/tests_tim_is6_50_native_pilot_runner.py` -- 22 tests, all passing -- rehearses the whole command
path with fixture transports and a disposable key:

* the full path runs, signs (x3), admits (x3), saves, and reproduces byte-identically;
* bad pin / repo-internal dest / wrong offset / identity mismatch / untrusted signing key each **stop
  before any broker read** (the in-process transport is never called);
* stage-only then resume does **no second read**; a re-run is idempotent with **no second read and no
  second study**; a resume without staging refuses;
* **one-shot acquisition (Part 47):** partial staging, an interrupted acquisition, and a concurrent start
  each **fail closed with no second broker read**; a fresh run persists the durable marker;
* **verified admission binding (Part 47):** an uninterrupted run binds; a valid resume reuses the verified
  admission with no re-admit; a tampered admission, a self-consistent-hash-only admission, and a reuse
  without the pinned key are each **rejected** with no second read; end-to-end, a tampered admission is
  refused on re-run through the operator command;
* **managed-signer handoff (Part 47):** the fields-in/envelope-out seam, rehearsed with a disposable key
  and the approved `GuvFX_TimBatchSigner` invocation contract, produces a trust-verifiable v3 envelope;
* the committed pin artifact loads and its pinned digest is the approved pilot digest;
* the report carries no raw prices.

Run: `cd backend && .venv/bin/python manage.py test backtests.tests_tim_is6_50_native_pilot_runner`.

## Out of scope for this packet

No live reads, operational signing, pin-store writes, or gate changes. The gate stays disabled;
scheduling/trading stay off; the EURUSD forward window and frozen holdout stay sealed; the broad gold
calendar stays PENDING; no dealing-desk outreach; no rollout to any other bridge instance; `:8788`
untouched.
