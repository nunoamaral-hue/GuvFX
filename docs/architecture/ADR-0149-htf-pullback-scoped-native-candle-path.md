# ADR-0149 — HTF-pullback study: scoped read-only native-candle path for the November XAUUSD pilot

- **Status:** Proposed — DARK (repository + fixtures only; no live scheduling, acquisition, shadow/demo,
  broker read, or execution; the prospective evaluator stays idle, the sealed EURUSD forward window
  `[2026-11-30, 2026-12-19)` stays sealed, the frozen study and its holdout are preserved). **Review-only:
  this ADR's PR is NOT to be merged on this packet, and no live retrieval, operational signing, pin-store
  write, NAS publication, admission receipt, calendar approval, or deployment is performed. Lifecycle
  status is PM-owned; this ADR does not advance it. The broad gold calendar `is6_xauusd_std_v1` stays
  PENDING.**
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 39)
- **Builds on / refines:** ADR-0146 (the governed approved-dataset-reference run path and the
  `guvfx.nas_admission.v1` admitted-release contract), ADR-0147 (the in-window gate + the deterministic
  offline fixture writer), ADR-0148 (version-aware replay, confirmation-time cutoff, and the native-candle
  *preparation* step), ADR-0141 (XAUUSD M1 instrument enablement), ADR-0142 (the IS6 #50 bridge reader),
  ADR-0143 (the XAUUSD scoped pilot calendar), ADR-0070/0073/0076/0124/0127 (the producer-signs /
  TIM-verifies release-signature boundary and the v3 envelope). Git is authoritative for this
  implementation and evidence.
- **Supersedes / replaces:** nothing is deleted or rewritten. Purely additive: two new, scoped research
  modules and three new fixture test files. The M1-only instrument registry, the M1 bridge reader and ALL
  their callers, the `tim_htf_fixture_writer` validators/writer, the signed-release builder/CLI, the
  governed reader and the frozen study are **untouched**.

## Context

ADR-0148 §3 landed `tim_htf_fixture_writer.prepare_native_candles` — a normaliser that derives a native
candle's `close_time` from its open and re-runs the writer's admission validators. Two correctness facts
that a first *real* IS6 #50 XAUUSD pilot would hit were not yet resolved, and are the subject of this ADR:

1. **Native broker H4/D1 bars under the IS6 +2 offset are NOT on the UTC grid.** The writer's alignment
   validator (`_validate_timeframe_candles`, `om % tf_min == 0`, where `om` is the **true-UTC** open in
   epoch-minutes) demands D1 at UTC-midnight and H4 at UTC 4-hour boundaries. That holds only for a UTC /
   offset-0 server or for the synthetic UTC-aligned fixtures. A real IS6 #50 server runs at UTC+2 for the
   whole pilot window (the pinned pilot calendar's only in-force rule), so its **daily** bar opens at
   server-00:00 = **22:00Z** (`1320 % 1440 ≠ 0`) and its **H4** bars at server 00/04/08/12/16/20 =
   22/02/06/10/14/18Z (`% 240 ≠ 0`). Both would be **refused** by the UTC-grid check. (M15 is unaffected:
   a whole-hour offset leaves quarter-hours on the grid, which is why the M1→M15/H4 history never exercised
   this and the sealed EURUSD M1 release never could — every minute is trivially 1-minute-aligned.)
   Re-stamping native bars onto the UTC grid would **mis-place** them (a server-midnight daily bar would
   move two hours), destroying the native broker-day boundary. So the native path needs a **server-grid**
   alignment check — "aligned iff, projected to the broker's server-local clock via the pinned offset, the
   open sits on the broker's native grid" — which admits native H4/D1 with their boundaries intact.

2. **No governed path carries a native D1/H4/M15 release through the signature-verification contract into
   admission.** The only writer of the admitted `guvfx.nas_admission.v1` format
   (`tim_htf_fixture_writer`) goes raw-candles → admitted **UNSIGNED** and verifies no signature; the
   signed v0.4 pipeline (`tim_session_release_builder` / `tim_release_cli`) terminates at a signed,
   published *release* under `exchange/releases/<id>/` whose Ed25519 signature is never carried into an
   admitted directory — and it hard-pins **M1** (`tim_instrument_registry` + the builder), so it cannot
   emit D1/H4/M15 at all. The release→admission bridge is missing.

The governed reader (`htf_pullback_dataset_api`) and the evaluator impose **no** grid alignment — they
consume `event_start_utc` and the pinned calendar (`is_in_session`: `local = UTC + offset`) — so native
off-UTC-grid opens flow through them correctly. The gap is entirely on the **producer/admission** side.

## Decision

Two new, narrowly-scoped, read-only research modules (pure stdlib + DuckDB; no Django, no backend import),
reachable **only** for IS6 Live #50, `XAUUSD`/`XAUUSD.std`, the named pilot `xauusd-pilot-2026-11-04-24`
and its bounded dates. Everything shared stays untouched; the M1-only invariant is preserved by **not**
relaxing `InstrumentSpec` — the native timeframe is a concept of the new module, which reuses the XAUUSD
registry entry's *identity* fields only.

### 1. `research/market_data/tim_is6_50_xauusd_native_candles.py` — gated native acquisition + staging

- **Scope gate (fail-closed).** Only the pilot name, `XAUUSD`/`XAUUSD.std`, source `mt5_is6_live_50`, and
  the pilot calendar (id **and** pinned digest `e04bb1d7…`) are accepted. Identity is bound by reusing the
  registry's `verify_identity_probe` (source_id / account_scope / server_identity / broker_native_symbol /
  canonical_symbol + connected + symbol_present + `trade_mode == 2` REAL/LIVE). Unsupported timeframes,
  out-of-range dates, and any read at/after the **hard cap `2026-11-26T00:00:00Z`** are refused (open
  `< cap` **and** close `≤ cap`), as is any read before the acquisition floor `2026-11-01T00:00:00Z`.
- **The single UTC mapping, defined once.** `map_source_open_to_event_start_utc` is the IDENTITY map
  (canonical `Z` normalisation only): the IS6 #50 bridge reports each bar's open on its reported time axis
  and — exactly as the existing M1 reader already does — that instant **is** `event_start_utc`. It is
  applied in exactly one place; every downstream instant derives from it. The claim that the reported axis
  is *true UTC* (not server-local-as-epoch) is **not** proven in code — it is the `utc_axis_anchor`
  acceptance check below.
- **Native (server-grid) alignment — preserves the broker boundary.** A bar's open, projected to
  server-local time via the pinned calendar offset, must sit on the broker's native grid:
  `(open_min + offset) % tf_min == 0` for H4/M15 (server grid from server-midnight), and for **D1** the
  server-local open-minute-of-day must equal an **operator-evidenced** server-day boundary (never assumed
  server-midnight). A broker-midnight daily candle at UTC+2 (open `22:00Z`, local `00:00`) is therefore
  **accepted** with its native boundary; a UTC-midnight daily candle (`00:00Z`, local `02:00`) is
  **refused** as not natively aligned.
- **Operator-evidence acceptance checks (explicit, before admission).** Alignment facts that code cannot
  prove are positively asserted by the #50 operator via `assert_native_acceptance`: `utc_axis_anchor` (an
  independent in-band UTC anchor confirms the source axis is true UTC), `d1_server_day_boundary` (the
  evidenced server-day boundary minute), and `native_grid_alignment` (H4/M15 sit on the broker grid). Each
  must be present, `accepted: true`, and carry a non-empty evidence reference, or preparation fails closed.
  This keeps the broad gold calendar legitimately pending while making the native D1 boundary an
  *evidenced input*, not a guess (ADR-0148's pending-evidence item, promoted to an explicit gate).
- **Staging (UNSIGNED).** `stage_signing_inputs` writes, per timeframe under an isolated caller-supplied
  root, the admitted OHLC parquet and the **minimal v0.4-contract** `manifest.json` + `request.fields.json`
  the managed signer consumes — binding `files[canonical_parquet].digest`, the K-7 release context
  (release_id / contract+validator bundle digests / signing_key_id / producer_identity) and the pinned
  calendar id+digest. **It never signs, admits, approves a pin, or publishes.** The full evidence-bearing
  v0.4 manifest (eligibility / broker_server / timezone / licensing / watermark / mapping / gap / quality)
  remains the operator's to assemble from real broker evidence; this scoped stager binds and carries the
  canonical parquet so the signature → admission → runner path can be proven.

### 2. `research/market_data/tim_native_release_adapter.py` — signed-release → admitted-release

The missing bridge, timeframe-generic but output-scoped. `admit_signed_native_release(signed_dir,
dest_root, *, name, trust_store)`:

1. reads the signed release's `manifest.json` **raw bytes** + `manifest.sig.json`;
2. verifies with the existing `tim_release_signing_v3.verify_operational_release_signature_v3(sig,
   manifest_bytes, trust_store=…, manifest=…)` — which fail-closes on a malformed envelope, a
   manifest-digest tamper, a K-7 identity mismatch, an unknown / revoked / out-of-window key, a synthetic
   (non-operational) signature, or an invalid Ed25519 signature — the public key coming only from the
   pinned trust store;
3. resolves the single `logical_role == "canonical_parquet"` file and re-hashes its bytes against the
   signed `digest.value` (the same `hashlib.sha256` check the reader performs);
4. enforces the output scope — `canonical_symbol` resolves to `XAUUSD` via the registry, `timeframe ∈
   {D1, H4, M15}`, `dest_root` absolute and repo-external (via `config`);
5. writes `<dest_root>/admitted/<name>/bars.parquet` (verified bytes, copied) + `admission_manifest.json`
   (`guvfx.nas_admission.v1`, `access: read_only`), **reusing the exact constants and manifest shape** of
   `tim_htf_fixture_writer` so there is one admitted-format definition.

This makes the **release-to-admission binding** explicit and verifiable: the admitted parquet is the
signed parquet, and the admitted manifest's `sha256` is re-derived from the verified bytes.

### Explicitly OUT of scope (review-only boundary, honoured in code)

No live broker read, no operational signing (the managed signer is out-of-band; fixtures sign with a
disposable **test** key), no write to the operational approved pin store, no NAS publication, no admission
receipt, no calendar approval, no deployment, no scheduler, no model/migration/API/frontend change, no
change to the M1 registry/reader/callers or the fixture-writer validators. The broad gold calendar stays
pending.

## Consequences

- **Native H4/D1 are admissible with their broker boundaries intact**, by a server-grid check that is
  correct for any offset (the UTC-grid check is its offset-0 special case), without touching the shared
  writer or its synthetic UTC-grid fixtures.
- **The full path is provable end-to-end with test keys**: native candles → staged v0.4 signing inputs →
  (managed signer / test key) → signature verification → admitted release → governed runner → a saved,
  reproducible study (`reproduce` digest equals the stored digest).
- **The M1-only invariant and every existing caller are preserved** — the native timeframe never enters
  `InstrumentSpec`; the native path is a separate, scoped module.
- **Still fail-closed today**: no live retrieval, no operational key pinned, no approved pin written, no
  publication. A real pilot run needs the operator's native read, the managed signature, the approved
  pin written to the out-of-band store, and the three acceptance checks positively evidenced.

## Remaining evidence / approval for the first real run (PM / operator; not code)

1. The three **operator-evidence acceptance checks** positively asserted from the #50 terminal: the
   true-UTC axis anchor, the server-day boundary minute, and the H4/M15 native-grid alignment.
2. The **managed operational signature** over the full evidence-bearing v0.4 manifest for each of the
   three releases, and the matching public key pinned to the out-of-band operational trust store (a
   separate Sponsor GO).
3. The **approved** pilot calendar pin `is6_xauusd_std_pilot_20261104_20261124_v1` (digest `e04bb1d7…`)
   written to the PM/Sponsor-owned out-of-band pin store (the scoped pin artifact is prepared + proven;
   physical placement is the PM's step). The broad gold `is6_xauusd_std_v1` stays pending.
4. The authorised #50 operator's **bounded native read** of D1/H4/M15 over the pilot window + warm-up,
   strictly before the `2026-11-26T00:00:00Z` cap.

## Verification

- `tests/test_tim_is6_50_xauusd_native_candles.py` (research venv): the single UTC mapping; server-grid
  alignment accepting a broker-midnight D1 at UTC+2 and rejecting a UTC-midnight D1 and a UTC-grid H4;
  wrong-timeframe and wrong-day inputs; the warm-up and the latest variant-B M15 entry + H4 exit tail; the
  hard cap; the acceptance-check and identity / pilot-calendar gates — all fail-closed.
- `tests/test_tim_native_release_adapter.py` (research venv): a staged native release signed with a
  disposable test key verifies and admits; the admitted manifest binds the same parquet sha256; and a
  tampered parquet, a tampered manifest, a wrong / revoked / expired key, a synthetic signature, a
  non-XAUUSD symbol, an unsupported timeframe and an in-repo destination each fail closed.
- `backend/backtests/tests_htf_pullback_native_pilot.py` (Django): native pilot candles → staged signing
  inputs → test-key signature → adapter admission (×3) → the governed runner persists a study under the
  pilot calendar and `reproduce` yields the identical `result_digest` (one saved, reproducible pilot
  result), value-blind.

## Addendum — Part 40 (operator entry point, acceptance recording, read-method naming; review-only)

Part 40 keeps PR #748 review-only and changes no shipped path. It names the operator path end to end,
collapses the two-call staging glue into one gated entry point, and binds the operator's acceptance into
the signed manifest. All changes are additive to `tim_is6_50_xauusd_native_candles.py` and its fixtures;
no shared file is modified.

### Approved native D1/H4/M15 read method, and the exact entry point into the staging code

- **Approved read method (operator-performed).** The authorised IS6 Live #50 operator performs a bounded,
  read-only native D1/H4/M15 read at the **#50 terminal read surface** (the application's terminal-access
  page embedding the #50 RemoteApp — not Guacamole). The deployed `:8807` signal bridge's
  `fetch_ohlc_rates` is already timeframe-capable (`TIMEFRAME_MAP` covers M1/M15/H4/D1) and returns the
  canonical `{time, open, high, low, close, tick_volume}` rows plus an identity echo, but **no *governed*
  caller drives it above M1**: the M1 reader `Is6Live50BridgeReader` is M1-pinned by the registry
  invariant. There is therefore no governed programmatic D1/H4/M15 reader today, and this packet
  deliberately does **not** create one — selecting/relaxing the read surface is a PM-owned architecture
  decision. For the pilot, the native rows are operator-read and supplied to the staging code **as data**.
- **Exact entry point.** `acquire_and_stage_pilot_native(native_by_tf, dest_root, *, calendar,
  acceptance_evidence, identity_probe, signing_key_id, contract_bundle_digest, validator_bundle_digest,
  created_at_utc, key_validity, …)` is the single operator call. `native_by_tf` is the operator-read
  `{"D": [...], "H4": [...], "M15": [...]}` rows. It runs the two gated steps under one fail-closed
  boundary — `prepare_pilot_native_candles` (scope / identity / calendar / acceptance / native-alignment /
  read-window gates) then `stage_signing_inputs` (UNSIGNED v0.4 signing inputs per timeframe, under the
  isolated repo-external `dest_root`). It never reads a live broker, signs, admits, writes a pin, or
  publishes. The prior two-call glue is preserved (the entry point simply wraps it); the end-to-end test
  now drives through this one call.

### How the operator records the three alignment facts, and how they bind into admission

`build_native_acceptance_record(utc_axis_anchor_ref, d1_server_day_boundary_ref,
server_day_boundary_local_min, native_grid_alignment_ref)` assembles the operator-evidence record from the
four hand-recorded facts (three evidence references + the evidenced D1 server-day boundary minute) and
round-trips it through `assert_native_acceptance`, so the record is guaranteed to pass the exact
fail-closed gate admission applies — the builder cannot weaken the gate. The operator records: the
**source UTC reference** as the `utc_axis_anchor` evidence ref (the claim that the source axis is true UTC
is an operator assertion, never a code assumption); the **broker daily-candle boundary** as the
`d1_server_day_boundary` ref plus `server_day_boundary_local_min` (the server-local minute-of-day the
broker's day opens — e.g. `0` for broker-midnight under +2); and **H4/M15 alignment** as the
`native_grid_alignment` ref. When the same `acceptance_evidence` is passed to staging, its normalised,
value-blind form and its digest (`operator_acceptance` + `operator_acceptance_digest`,
`sha256(canonical_json_bytes(record))`) are bound into every manifest and request, so the three assertions
travel through the managed signature into admission. Passing no acceptance leaves the staged bytes
byte-for-byte unchanged (the regression guard asserts this), so the unsigned-staging callers are
unaffected.

### Two facts that must not drift (from the Part-40 read-path investigation)

1. **The bridge is already HTF-capable; what is missing is a *governed caller*, and its read surface is
   PM-owned.** No change to the `:8807` bridge is needed to read native D1/H4/M15 — the capability exists.
   This packet does not add a governed native reader or a bridge-page normaliser, because doing so would
   require choosing/relaxing the read surface, which is an approved-decision (Amber/Red) item, not an
   in-passing edit. The native path consumes operator-read rows instead.
2. **Identity is proven in exactly one place on the read path, and a future native reader must reuse it.**
   The M1 reader's `_verify_page_identity` (login / server / trade_mode / symbol / timeframe echo) is the
   single identity-echo contract. The native path binds the same contract via `identity_probe` +
   `_reg.verify_identity_probe` (REAL `trade_mode == 2`, source/account/server/symbol match, connected).
   When a governed native reader is later authorised it must reuse that one identity-echo contract, not
   fork a second — a duplicated identity path is the architecture smell this packet avoids.

## Addendum — Part 41 (the operator handoff adapter + a timestamp-axis architectural finding; review-only, HELD)

Part 41 authorized the repository-only merge of #748 (done, at the reviewed head) and one bounded pilot
run under conditions, and required proving the actual handoff from the #50 terminal to
`acquire_and_stage_pilot_native` **before any live read**. Proving it surfaced a correctness gap and an
architectural inconsistency; the smallest adapter that closes the gap is added here (new branch off merged
main), review-only, with **retrieval HELD**.

### The export procedure and how its output reaches the staging function

The only timeframe-capable #50 export is the deployed `:8807` bridge `fetch_ohlc_rates(symbol, timeframe ∈
{D1,H4,M15}, count, start_pos, bind_identity=True)` (`scripts/mt5_signal_bridge.py`), which returns
`{time: <MT5 copy_rates epoch>, open, high, low, close, tick_volume}` rows plus a READ-ONLY identity echo.
There is **no governed reader for D1/H4/M15** — `Is6Live50BridgeReader` and the sealed capture are hard-pinned
to M1 by the registry invariant (`InstrumentSpec.__post_init__`), so they reject any non-M1 page. Before Part
41, nothing converted a native bridge page into the `native_by_tf` dict `acquire_and_stage_pilot_native`
consumes. Part 41 adds that single transfer function:
`native_bridge_pages_to_utc_rows(pages_by_tf, *, calendar, server_utc_offset_seconds) -> native_by_tf`.

### The timestamp axis — an architectural inconsistency surfaced, not papered over (RULE 2, RULE 11)

The bridge forwards each bar's `time` as the **raw MT5 `copy_rates_from_pos` epoch**, with no conversion and
no axis label. The repository is **internally inconsistent** about what that epoch means for this same #50
terminal:

- The approved tick adapter `tim_is6_50_mt5_tick_adapter` (ADR-0140) states MT5 reports times in
  **BROKER-SERVER time** and reaches true UTC by **subtracting** an explicit, operator-evidenced
  `server_utc_offset_seconds` (no default; the seasonal offset is evidenced in
  `docs/evidence/broker_timezone_evidence_v1.md` / `..._v2_winter.md`).
- The governed **candle** readers (`tim_is6_50_bridge_reader`, `tim_is6_50_sealed_capture`) and the native
  identity map `map_source_open_to_event_start_utc` instead reinterpret the **same** MT5 epoch directly **as
  UTC**, applying no offset.

Both cannot be correct for a clock the two paths share. This is recorded as an **architectural finding for
the PM** (near the packet boundary ⇒ Amber): it is not "fixed" here — the sealed EURUSD M1 path stays sealed
and untouched. The axis is **not** decidable from code alone (per RULE 11 the MT5 server-time property is not
asserted from code); it is resolved operationally by the `utc_axis_anchor` acceptance check plus the
evidenced offset.

### The smallest adapter (mirrors the approved tick-adapter convention)

`native_bridge_pages_to_utc_rows` follows the tick adapter's evidenced broker-server convention, not the
candle readers' identity treatment:

- `server_utc_offset_seconds` is **required, explicit, no default** (same discipline and evidence source as
  the tick adapter); it is **never hard-coded**.
- The offset is applied **exactly once** — here and only here — as `true_utc = server_epoch − offset`; the
  downstream `map_source_open_to_event_start_utc` stays the identity map, so there is a single conversion
  site.
- It is **reconciled against the pinned pilot calendar**: for every converted bar, the calendar offset in
  force at the *resulting* UTC instant must equal `server_utc_offset_seconds`. A wrong offset, a non-minute
  offset, or a span that crosses a DST change fails closed (single-regime, self-consistent). For the pilot
  window the only consistent value is the pinned +2 (`7200s`); `0` (the candle readers' implicit assumption)
  is **rejected**.
- Output rows (`{open_time: <UTC Z>, open, high, low, close[, tick_volume]}`) feed straight into
  `acquire_and_stage_pilot_native`.

**Limitation (stated, not hidden).** The downstream native-alignment gate is **not** an independent axis
safety-net: it checks each bar's server-local minute against the operator-asserted
`d1_server_day_boundary` minute, so a self-consistently wrong axis (wrong read *and* wrong asserted boundary)
would pass. The adapter reduces that risk by forcing the offset to be stated explicitly and reconciled
against the reviewed calendar, but axis correctness still ultimately rests on the operator's `utc_axis_anchor`
and `d1_server_day_boundary` evidence. For M15 a whole-hour offset error is invisible to the grid check; D1
and H4 constrain it.

### Posture

The adapter reads nothing, pages no bridge, signs nothing, admits nothing, stages nothing — it transforms
rows the operator has already read, so **retrieval stays HELD** pending the Sponsor-gated live read. This
addendum's change is additive (one new function + fixtures) on a new review-only branch; #748 remains the
merged work and this adapter PR is **not** authorized to merge on this packet.

## Addendum — Part 42 (correct the request to a bounded date range; establish the axis from dated evidence; authorize the #749 repo-only merge)

Part 42 authorizes a repository-only merge of #749 after the conditions below, and one bounded XAUUSD run
through the approved #50 route. It corrects the **request** the operator checklist described, establishes the
timestamp convention from **dated** evidence, and keeps the live retrieval HELD. The change is additive (one
new request-builder + its fixtures + a docstring/checklist correction) on the same review-only branch.

### Correction 1 — the read is a date-anchored range, not a count from the latest bar

Part 40/41 described the export as `fetch_ohlc_rates(..., count, start_pos=0)`. That is wrong for this pilot:
`start_pos=0` is the **most recent** bar and `count` walks *backwards* from it, so a count-based read returns
today's candles (≈ December 2026) — it overshoots the hard cap `2026-11-26T00:00:00Z` and cannot reach the
November window by date at all. The authorized read must be a **source-side historical range** per timeframe,
covering the approved warm-up and exit tail and **proven to stay within the authorized bounds**.

`build_bounded_native_range_request(slot, *, calendar, server_utc_offset_seconds)` (and the three-slot
convenience `build_bounded_native_range_requests`) build that request and prove the bounds fail-closed,
reading nothing:

- `date_to` = hard cap **minus one timeframe duration** — the latest bar-open whose close is still ≤ the cap.
- `date_from` = `max(acquisition floor, +2-regime-start)`. The floor `2026-11-01T00:00:00Z` lies in the prior
  +3 regime; the pinned calendar's pilot offset becomes effective at `2026-11-01T06:00:00Z`. A single-regime
  request is required for the offset reconciliation to hold, so `date_from` clamps **up** to the regime start
  (derived from the calendar rules via `_regime_start_min`, never hard-coded). Resulting per-TF true-UTC
  request bounds: D1 `[2026-11-01T06:00:00Z, 2026-11-25T00:00:00Z]`, H4 `[…, 2026-11-25T20:00:00Z]`,
  M15 `[…, 2026-11-25T23:45:00Z]` — all strictly inside `[floor, cap)`.
- Both endpoints are run through the existing per-bar `assert_read_window`; by monotonicity, both in-bounds ⇒
  every returnable bar in-bounds (open ≥ floor, open < cap, close ≤ cap). A wrong/zero/pre-transition offset,
  a non-minute offset, an unknown slot, or a span crossing the +3→+2 change raises **before any network call**.
- The request also carries server-local echoes `date_from_server_epoch`/`date_to_server_epoch` = true-UTC
  **+** offset — the exact inverse of the response-side subtraction, so the single-conversion invariant is
  explicit on both sides.

**The deployed `:8807` route cannot express this request.** `fetch_ohlc_rates` wraps
`copy_rates_from_pos` only; there is no `copy_rates_range`/date-anchored form on the bridge. So the
request-bounding adapter is built and fixture-tested, but the **live native read remains HELD** pending a
range-capable retrieval path at the #50 terminal. The checklist no longer offers a `start_pos`/`count`
substitute.

**Where bounds are enforced (checklist wording corrected).** The raw `:8807` route applies **no** bounds of
its own. The authorized interval is enforced *downstream* — first by this request builder's bounds proof, then
by `assert_read_window` inside `native_bridge_pages_to_utc_rows`/prepare. Part 40/41 checklist text that read
as though "the code refuses" at the route is corrected to attribute the refusal to the downstream gate.

### Correction 2 — the axis, established from dated evidence (RULE 11)

Part 41 recorded the axis as an unresolved inconsistency. Part 42 resolves the **mechanism** from dated
read-only probes: `docs/evidence/broker_timezone_evidence_v1.md` (summer, +3) and
`..._v2_winter.md` (winter, +2, VERIFIED) each measured a real MT5 terminal's `copy_rates` bar epoch **ahead**
of an independent NTP-UTC instant by exactly the server offset. That proves MT5 `copy_rates` epochs are
**server-local**, and true UTC is reached by **subtracting** the offset once — the direction
`native_bridge_pages_to_utc_rows` already takes, and the one the approved tick adapter takes.

Scope honesty (RULE 11 / RULE 7): those two probes are on a **TradersWay-Demo** terminal, so they prove the
`copy_rates` *mechanism*, not the #50 axis itself. The #50 pilot offset (+2 this window) is
first-hand/pin-corroborated; the authoritative #50-native axis anchor remains the operator's step-1
`utc_axis_anchor` acceptance evidence, which admission still requires. Native daily-boundary and H4/M15
alignment are confirmed by the module's grid gates; the shared M1 and tick readers are **unchanged**.

The Part-41 "both cannot be correct" finding stands as a **PM-owned Amber** item: the governed candle readers
(`tim_is6_50_bridge_reader`, deals endpoint) still treat the same epoch *as* UTC. Characterising those paths
as "on the wrong side" is an **extrapolation from the mechanism evidence**, not a dated probe of those exact
code paths — flagged for the PM, not fixed here (the sealed EURUSD M1 path stays sealed).

### Posture

Scheduling and trading stay off; the prospective evaluator stays idle; the EURUSD forward window and the
frozen study holdout stay sealed; no dealing-desk outreach, no deployment. #749 is authorized to merge
**repository-only** once Corrections 1–2 land and the five required CI checks pass, with the branch preserved.
Everything live beyond that — the operator's range-capable retrieval of the three datasets, the managed
signature, the scoped pin placement (`…7926e7a`), admission to internal research storage, and the single
named pilot run — remains **HELD** on the operator / managed-signer / PM.

## Addendum — Part 43 (qualify one executable, date-bounded native read path; review-only, HELD)

Part 42 merged #749 (`d7c2713e`) and established that the request must be a bounded **date range** and that the
axis **subtracts once**. Part 43 answers the remaining question — *can that bounded request actually be
executed?* — and qualifies exactly one path, as evidence + fixture work only. No live retrieval, signing,
pin-store write, NAS publication, deployment, or dealing-desk outreach; scheduling and trading stay off; the
evaluator stays idle; the EURUSD forward window and the frozen study holdout stay sealed.

### Finding: the existing authorized route cannot express the request

The deployed `:8807` route is `fetch_ohlc_rates` → `mt5.copy_rates_from_pos(symbol, tf, start_pos, count)` — a
**count from a position**, `start_pos=0` being the latest bar. It carries no dates, cannot target the pilot
window by date, and cannot prove it stays below the hard cap. There is **no** `copy_rates_range` form anywhere
on the deployed route. So the existing route **cannot** meet the requirement; a new, range-capable read path is
needed (and, because it changes the bridge, needs deployment approval before any live read).

### The one focused change (fixture-tested, DARK)

A clean primitive/caller split that respects the Windows-primitive boundary (the bridge knows nothing of the
pilot):

1. **Bridge generic primitive** — `scripts/mt5_signal_bridge.py`: `GET /mt5/snapshots/rates_range` →
   `fetch_ohlc_rates_range(symbol, timeframe, date_from, date_to, bind_identity=False)` →
   `mt5.copy_rates_range(symbol, tf, utcfromtimestamp(date_from), utcfromtimestamp(date_to))`. Validation is
   **MT5-free and runs first** (`validate_rates_range_params`: symbol present, known timeframe, integer
   `date_from < date_to`, and a generic **bars-cap** `_RATES_RANGE_MAX_BARS = 5000` over `_TF_SECONDS`). Same
   row shape and same opt-in identity echo as the count route; `mode: "range"` and the echoed bounds are added.
   It enforces **no pilot scope** — that is deliberately not the primitive's job. The shared M1, count/position
   and tick paths are untouched.
2. **Transport method** — `research/market_data/tim_is6_50_live_bridge_transport.py`:
   `rates_range(symbol, timeframe, date_from, date_to, timeout_s)` — integer/increasing bounds enforced before
   any request, identity echo always requested; it only transports (no timezone arithmetic, no offset literal).
3. **Governed research-side reader** — `research/market_data/tim_is6_50_xauusd_native_candles.py`:
   `acquire_pilot_native_range(...)`. It binds the **full pilot scope before any broker call** — the named
   pilot, the registry identity bind (same as the M1 engine), and the proven-in-bounds requests from the merged
   `build_bounded_native_range_requests` (which also binds the pinned calendar). Only then does it transport
   each timeframe, bind every page to the verified terminal (`_assert_native_page_identity`: echoed
   `account_server`/`trade_mode == 2`/non-empty login, same login across pages), confirm the symbol/timeframe/
   `mode`/bounds echo, prove **every returned bar's epoch is within `[date_from, date_to]`**, and convert to
   true UTC exactly once via the merged `native_bridge_pages_to_utc_rows`. Output is value-blind (no price, no
   raw login).

### Evidence

- `tests/test_mt5_bridge_rates_range.py` — the bridge pure helpers and the validation-first contract
  (bad timeframe/bounds rejected before any MT5 contact; bars-cap; `bind_identity` default off; `_TF_SECONDS`
  totality), no MT5 / network.
- `tests/test_tim_is6_50_live_bridge_transport.py` — `TestRatesRange`: params + `bind_identity=1` sent,
  non-integer/non-increasing bounds and bad timeout rejected before any request, auth + HTTP failures fail
  closed; against the in-process fake with external network disabled.
- `tests/test_tim_is6_50_xauusd_native_candles.py` — `AcquirePilotNativeRangeTests`: happy path → true-UTC
  `native_by_tf` that feeds `prepare`; the **upper bound** and lower bound (bar past/before `date_to`/`date_from`
  rejected); **warm-up + entry/exit tails** present; **identity** (missing echo, wrong server, non-live
  `trade_mode`, cross-page login mismatch) rejected; **UTC mapping** subtracts the offset exactly once; and
  scope bound **before any call** (wrong pilot name / bad probe / wrong calendar / wrong offset / bad timeout /
  missing transport — transport never touched). Value-blind provenance asserted.
- CI: both new test files are wired into `.github/workflows/ci.yml`; the existing
  `test_no_utc_plus_two_or_offset_constant` scan (in `test_market_data_foundation.py`) continues to forbid
  offset literals in `research/market_data/*.py` and passes (no forbidden literal introduced).

### Adversarial review (4-dimension, adversarially verified)

A multi-agent review (reader-correctness / bridge-primitive / governance-posture / test-honesty, each finding
adversarially verified) returned **5 confirmed** findings — 1 minor, 4 nits — all **fixed in this packet**; a
reviewer-raised "major" (a wrong-login page on the right server being accepted) was **refuted** as the
deliberate, documented value-blind default (the login pin is optional and applies only when the probe carries
an expected login). Fixes: (minor) `validate_rates_range_params` now rejects out-of-range epochs (negative, or
beyond `_MAX_RANGE_EPOCH` = `253402300799`) **MT5-free and up front**, so a malformed range fails closed with a
400 instead of raising inside `copy_rates_range` (a 500 after MT5 init); (nit) the bars-cap now **fails closed**
when a timeframe valid in `TIMEFRAME_MAP` lacks a `_TF_SECONDS` entry (no fail-open on future drift); (nit) the
missing/malformed-bounds message is corrected to "must be provided as integer epoch seconds"; (nits,
test-honesty) added tests that exercise the acquire-level per-bar type guards independently of the converter
backstop, the optional login-pin branch (match passes / mismatch fails closed), and a probe-derived identity
assertion on the happy path. Affected suites after the fixes: bridge-range + identity-echo + native + transport
**133 OK**.

### Remaining before it can run (unchanged posture)

The repository path is executable and proven; it is **HELD** on: (a) **deploying** `GET /mt5/snapshots/rates_range`
to the #50 bridge host — the deployment-approval change, whose test evidence is the two bridge/transport suites
above; and (b) the four PM/Sponsor approvals in the operator checklist (bounded-read GO before the
`2026-11-26T00:00:00Z` cap; operational signing GO + public-key pin; pilot-calendar pin placement; merge of the
Part-43 DARK PR). The Part-41 "both cannot be correct" axis finding remains a **PM-owned Amber** item,
unchanged and not touched here.

## Addendum — Part 44 (close the deployment gap: enforce the pilot scope at the bridge route; review-only, HELD)

Part 43 proved the bounded native read path works end to end, with **all pilot scope in the governed caller**
(`acquire_pilot_native_range`) and the bridge route left as a **generic** date-range transport. That left a
deployment gap: the day the route is deployed to the #50 host, it would be a generic, always-on date-range read
for any symbol/timeframe/window that the token-holder could call. Part 44 closes that gap by enforcing the pilot
scope **at the bridge route as well**, so the deployed surface is defence-in-depth, not a single governed-caller
check. No merge, deployment, live retrieval, signing, pin-store write or NAS publication is authorised here; #750
stays review-only; scheduling/trading stay off and the evaluator idle; the EURUSD forward window and the frozen
holdout stay sealed.

### Decision — the deployed route is a disabled-by-default, #50-scoped gate; the primitive stays generic

The reusable primitive `fetch_ohlc_rates_range` is **unchanged and stays internal** — it keeps no pilot semantics,
honouring the primitive-layer boundary (a transport knows epochs and rows, not account #50). What changes is only
the **deployed HTTP route** `GET /mt5/snapshots/rates_range`, which is now the pilot gate `serve_pilot_rates_range`
(in `scripts/mt5_signal_bridge.py`):

- **Disabled by default.** `load_pilot_rates_range_config()` returns `None` unless `MT5_RATES_RANGE_PILOT_ENABLED`
  is truthy; the route then returns `403 rates_range_pilot_disabled` and touches no MT5. The route is inert on any
  host until an operator explicitly enables it for the #50 pilot.
- **Fail closed when enabled but unconfigured.** The expected identity comes from env
  (`MT5_RATES_RANGE_PILOT_EXPECTED_LOGIN` / `_EXPECTED_SERVER`); if either is unset, the route returns
  `503 rates_range_pilot_misconfigured` and never serves. No identity is hard-coded in the repository.
- **Scope required before any bars.** When enabled and configured, before any MT5 contact the route enforces (pure,
  MT5-free) the pilot **symbol** (`XAUUSD.std`), an allowed **timeframe** (`D1`/`H4`/`M15`), and a server-clock
  `[date_from, date_to]` **inside** the approved per-timeframe bounds (upper bound = the `2026-11-26T00:00Z` hard cap
  minus one bar; equality is "inside", so the governed caller's exact bounds pass). An out-of-scope symbol, a
  disallowed timeframe, or an out-of-range window is refused with `400` **before any MT5 contact at all**.
- **Identity bound before any rates call.** A pre-fetch identity read (injectable; MT5 `account_info` by default)
  must match the expected login **and** server (constant-time `hmac.compare_digest`) and be live (`trade_mode==2`),
  or the route returns `403 account_identity_mismatch` / `502 account_identity_unavailable` **before** the
  `copy_rates_range` call runs. As belt-and-suspenders the fetched page's own identity echo is re-checked, so a
  terminal that changed account between the pre-check and the fetch cannot leak another account's bars.
- **Value-blind.** The gate code (`serve_pilot_rates_range` and the handler) emits **no** log records; refusal
  bodies carry only `{ok, error}` — never the login, server, or any price; **no price is ever logged on this path**.
  (The identity attach goes through the shared `guarded_initialize`, which — only when `MT5_GUARDED_ATTACH` is
  enabled — emits its standard **masked-login + server** audit line, exactly as for the count/M1/tick routes; that
  line is pre-existing and unchanged here, so Part 44 introduces no new log exposure.) The approved bounds are
  governance constants, not secrets.

The count path (`fetch_ohlc_rates` / `_handle_rates_request`), the M1 path, and the tick path are **untouched**.
The server-clock offset in force across the pinned window (`+7200`) appears only in `scripts/` (outside the
`research/market_data/*.py` forbidden-literal scan), so the scan is unaffected.

Because the governed caller reaches the bridge through this same route, the two enforcement layers now agree:
with the route enabled for #50 the governed caller's in-scope requests pass; with it disabled (the default) the
governed caller fails closed on a `403`. This is an approved change to the established route pattern (recorded
here), not an in-passing edit.

### Evidence

- `tests/test_mt5_bridge_rates_range.py` — new `TestPilotRatesRangeRoute` (19) + `TestPilotScopeConstants` (5)
  proving: disabled by default and misconfigured (missing login **or** server, incl. whitespace-only) → refused
  with **no** reader/fetcher call; out-of-scope symbol / disallowed timeframe / out-of-range window → `400`
  **before any MT5 contact** (recording reader and fetcher never called); wrong account **and non-live
  `trade_mode`** → `403` **after** the identity read but with the **rates fetcher never called**; identity
  unavailable → `502` (reader consulted, no fetch); a failed fetch → `400`; an allowed request → `200` reaching the
  generic primitive **once** with the exact validated args `("XAUUSD.std","D1",lo,hi,bind_identity=True)` and the
  existing row shape; the exact approved bounds accepted and one second outside rejected; echoed-identity / non-live
  echo mismatch refused; the **real `config=None` default path** (env → `load_pilot_rates_range_config` → the real
  `_PILOT_RR_*` constants) driven through `serve`; the approved window ISO pairs, the `+7200` offset, the hard cap,
  and per-TF `hi == cap − one bar` pinned to **independent hand-computed literals**; and `assertNoLogs(level=DEBUG)`
  over the gate body. All MT5 access injected — runs without MetaTrader5. The file is already wired into CI (Part 43).
- Regression: `test_mt5_bridge_rates_range` **42 OK**, plus `test_tim_is6_50_live_bridge_transport` +
  `test_tim_is6_50_xauusd_native_candles` + `test_market_data_foundation` (forbidden-literal scan) **252 OK**, and
  `test_tim_is6_50_bridge_reader` **17 OK** — no regressions; the forbidden-literal scan stays green.

### Adversarial review (4-dimension, adversarially verified)

A multi-agent review (gate-bypass / primitive-internality+unchanged-paths / value-blindness+logging / test-honesty,
each finding adversarially verified) returned **0 gate-bypass findings** — no out-of-scope request can reach
`copy_rates_range`, no other account's bars can leak, the primitive stays generic, and count/M1/tick are unchanged.
Of 9 confirmed lower-severity findings (all nits/minors after verification), the load-bearing ones were **fixed in
this packet**: the `503`-misconfigured guard now treats a whitespace-only expected identity as unset (env values
stripped) rather than letting it surface as a per-request `403`; the "never logged" claim was **corrected** to state
accurately that the gate code emits no logs and no price is ever logged, while the shared `guarded_initialize`
masked-login + server audit line is pre-existing and unchanged (no new exposure); and the tests were hardened to pin
`trade_mode==2` at both the pre-check and the echo (a `return True` mutation now fails), to pin the governance
window/offset/hard-cap to independent literals (a widened bound now fails), to drive the real `config=None` path, to
assert the reader was consulted on `502`, and to run `assertNoLogs` at `DEBUG`. Each new discriminating test was
proven load-bearing by a positive control (mutate the source → the test fails). One nit was **accepted without a
code change**: the test's hard-coded `51763832` / `IS6Technologies-Live` is the established repo-wide fixture
identity and the **source** is env-driven and clean — removing it is a separate repo-wide cleanup, not a Part-44
change.

### Remaining before it can run (unchanged posture)

Unchanged from Part 43, with the deployment-approval gate now describing this gated route specifically: the route
must be **deployed** to the #50 host **and enabled** (`MT5_RATES_RANGE_PILOT_ENABLED` + the expected identity env)
by the operator — the operator checklist's route-confirmation step proves it is gated (flag OFF → `403` disabled;
after enabling, an out-of-scope probe → `400` with no bars pulled) before the first governed read. The four
PM/Sponsor approvals are unchanged. #750 remains review-only; the Part-41 axis finding remains a PM-owned Amber
item, not touched here.

## Addendum — Part 46 (the operator-invoked runner that wires preflight→read→stage→sign→admit→save→reproduce; review-only, DARK)

Part 45 deployed the reviewed #50 bridge code (the Part-44 gated route) and returned #50 to safe state, but the
pilot could not actually run: the end-to-end wiring — the one command that walks the operator through the whole
checklist — did not exist, so each step was still a manual, error-prone handoff. Part 46 builds that wiring **as a
reviewed PR only**. It changes no shipped path, reads no live broker, performs no operational signing, writes no
pin store, and changes no gate. The live range gate stays disabled; scheduling/trading stay off; the EURUSD forward
window and the frozen study holdout stay sealed; the broad gold calendar stays PENDING.

### What it adds

One documented command automating checklist steps 2a–5, composed over the **already-reviewed** components, none
of them modified:

- `research/market_data/tim_is6_50_native_pilot_pipeline.py` — the Django-free half: `preflight(...)` (seven
  fail-closed pre-broker gates: approved pilot pin + pinned digest, calendar bind, operator acceptance, identity,
  repo-external dest, signing-key trust/validity, per-timeframe in-bounds proof) and `acquire_stage_sign_admit(...)`
  (the single bounded read via the existing `acquire_pilot_native_range`, then `acquire_and_stage_pilot_native`,
  the injected managed-signer seam validated by `validate_release_signature_v3`, and `admit_signed_native_release`).
- `backtests/tim_is6_50_native_pilot_runner.py` — the Django-aware composition: preflight → acquire/stage/sign/admit
  → `submit_study_from_dataset` (pinned to the frozen `PILOT_XAUUSD_2026_11_SPEC`) → `reproduce`.
- `backtests/management/commands/run_tim_is6_50_native_pilot.py` — the single operator CLI. The bridge agent token
  is read from an env var by name (never on the command line), the managed signer is an out-of-band `--signer-cmd`
  subprocess seam, and `--stage-only` / `--resume` support out-of-band signing.
- `research/market_data/calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json` — the scoped pin
  artifact (calendar `is6_xauusd_std_pilot_20261104_20261124_v1`, digest `e04bb1d7…7926e7a`, `approved`).
  **Not installed** by this packet; installation is a PM/Sponsor host action. It is distinct from the older **M1**
  scoped calendar (`is6_xauusd_std_scoped_20261124_v1`, `9731aa27…`); the preflight pins the native one by digest.
- `deploy/tim-50-range-gate/set_range_gate_env.ps1` — the safe Part-45 tenant env edit, packaged: it toggles only
  the three range-gate keys while preserving the bridge token, base URL, pinned `#50` identity configuration and
  the watchdog byte-for-byte, with a timestamped backup. ASCII-only (RULE 9); it starts no service (RULE 1 — the
  operator restarts `GuvFX_TenantBridge_50` via Task Scheduler).
- `docs/TIM_HTF_PULLBACK_NATIVE_PILOT_RUNNER.md` — the one command, the gates, two-phase signing/resume, the
  run-and-cleanup procedure, pin installation, and the env edit.

### Design: the single broker read, and resume

The one broker interaction — the bounded range read — occurs **only when no complete staged inputs already exist**.
A `--stage-only` run reads once and stages; `--resume` signs and admits from the staged files with **no second
broker read, no duplicate publication, and no second study** (admission skips an already-admitted release; the
study is idempotent on `(owner, idempotency_key)`). A resume with incomplete staging refuses rather than reading.
Both injected seams (transport, managed signer) are never constructed by the pipeline. Layering keeps the research
read/stage/sign/admit Django-free and the owner-scoped study/reproduce Django-aware, so the data/research vs.
execution/governance separation holds.

One small hardening surfaced while wiring the CLI: an identity-bind failure raises `InstrumentError`
(not a `ValueError`), so the command maps it explicitly to a clean, value-blind operator error rather than letting a
traceback escape. No reused module was changed.

### Fixture evidence

`backtests/tests_tim_is6_50_native_pilot_runner.py` — **11 tests, all passing** — rehearses the exact command path
with an in-process call-spied fake bridge and a disposable Ed25519 key in an isolated repo-external root: the full
path runs/signs/admits/saves and reproduces byte-identically; bad pin / repo-internal dest / wrong offset / identity
mismatch / untrusted signing key each stop before the transport is called; stage-only→resume does no second read;
a re-run is idempotent with no second read and no second study; a resume without staging refuses; the committed pin
artifact loads and its pinned digest is the approved pilot digest; the report carries no raw prices. Run:
`cd backend && .venv/bin/python manage.py test backtests.tests_tim_is6_50_native_pilot_runner`.

### Remaining before it can run (unchanged posture)

Unchanged from Part 44/45: the gated route must be deployed to the #50 host and enabled by the operator, the four
PM/Sponsor approvals are unchanged, and the first governed read stays HELD. Part 46 is review-only; the Part-41 axis
finding remains a PM-owned Amber item, not touched here.

## Part 47 addendum — durability, admission-reuse integrity, and signer/deploy reconciliation (2026-12-04)

Review-only hardening of the Part-46 runner on the same branch / PR (#752). No merge, live read, operational
signing, pin-store write, or gate change; scheduling/trading stay off; the EURUSD forward window and the frozen
holdout stay sealed; the deployed #50 range gate stays disabled.

**1. Durable one-shot acquisition (prevents a second broker read on an ordinary rerun).** The Part-46 guard read
the broker whenever staged inputs were not *complete*, so a crash mid-stage (partial staging) would re-read on an
ordinary rerun. `acquire_stage_sign_admit` now atomically claims a durable per-root marker
(`acquisition.oneshot.json`, `os.O_EXCL`) **before** the first broker call. A rerun that finds the marker claimed
but staging incomplete — an interrupted acquisition, or a concurrent start that lost the atomic race — **fails
closed with a value-blind recovery report and never re-reads the broker**. Complete staging still short-circuits to
sign/admit (resume / idempotent) without touching the marker. The marker is never silently removed: a genuine
re-acquire is a deliberate operator action. The broker is therefore read at most once per research root, ever.

**2. Verified admission reuse (a local hash match is insufficient).** Part-46 skipped re-admission when the admitted
parquet merely matched the hash recorded *inside its own* admission manifest — self-consistent, but not bound to a
trusted release. `_verify_admission_binding` now re-establishes the full release→admission binding before any reuse:
the staged signed release re-verifies against the pinned **operational public key** (incl. the K-7 manifest↔envelope
identity bind, the key resolved only from the trust store), the staged canonical parquet matches its signed digest,
and the admitted parquet on disk equals that **same signed, trust-verified digest**. A mismatched, tampered, or
self-consistent-only admission, or a reuse attempted without the pinned key, is **rejected** (never silently reused
or overwritten). The owner-scoped Strategy Lab study stays idempotent on `(owner, idempotency_key)`.

**3. Signer handoff + Part-45 deployment reconciliation.** The Part-46 `--signer-cmd` example implied a direct
`tim_signing_provider.py sign-release` subprocess. It is reconciled to the **existing managed signer**: the on-demand
Windows task `GuvFX_TimBatchSigner` on `WIN-RD8VDS93DK7`, whose Ed25519 private key stays in
`C:\ProgramData\GuvFX\TIM\signing` (ADR-0124) and is never passed. The seam contract (fields-file in → envelope-file
out) is unchanged; the approved invocation it wraps is the `ops/tim_release_workflow/wf_sign.ps1` stage→trigger→retrieve
handoff. The runner doc and `set_range_gate_env.ps1` header now record the Part-45 receipt: the #50 bridge **code is
already deployed**, the range gate is **disabled** (pristine env), and `GuvFX_TenantBridgeWatchdog_50` is **active** —
so enabling the pilot is an operator **gate re-enable, not a redeploy**, and no watchdog change.

### Fixture evidence (Part 47)

`backtests/tests_tim_is6_50_native_pilot_runner.py` — now **22 tests, all passing**. New coverage: one-shot marker
(partial staging / interrupted acquisition / concurrent start each fail closed with no second read; fresh run
persists the marker); admission binding (uninterrupted binds; valid resume reuses; tampered / self-consistent-only /
un-pinned-key reuse each rejected; end-to-end tampered admission refused through the operator command); and the
managed-signer handoff rehearsed with a disposable key producing a trust-verifiable v3 envelope. Broader regression:
`backtests` 189 and `tests/` market-data/native/adapter/pilot 270, all green. The `set_range_gate_env.ps1` change was
a comment-only, ASCII-only edit; the RULE 9 host AST-parse gate is unchanged and still required before first run.

Full `make check` (CI parity) exits 2, RED only on the SAME pre-existing/environmental issues as Part 46, none touching
Part-47 code (verified by failing-test identity, RULE 11): the backend suite ran 9391 tests (11 more than Part 46 = the
+11 Part-47 tests, all passing) with 4 failures — `core.tests_adr_governance.test_no_new_duplicate_adr_numbers`
(untracked macOS-duplicate ADR-0086 files), two `hosted_workspace.tests_observer_attach` CIM/WMI tests (macOS), and
`trade_copier.emitter.tests_bundle` (untracked `oneshot_attest_task_template 2.xml`). make halts at backend-test, so
frontend steps were not reached; this packet changed no frontend files. The untracked clutter is local-working-tree
only, so a fresh CI checkout does not see it.

### Remaining before it can run (unchanged)

Unchanged from Part 44/45/46: the operator re-enables the already-deployed gate, the four PM/Sponsor approvals are
unchanged, and the first governed read stays HELD. Part 47 is review-only; the Part-41 axis finding remains a
PM-owned Amber item, not touched here.

## Addendum — Part 48 (authorized #752 merge executed; live pilot fails closed on unmet preconditions; no broker read; 2026-12-04)

Part 48 (Nuno / Sponsor chat packet) is the first authorization to go beyond review-only: it authorizes the repository
merge of #752 and execution of the single Part-45 XAUUSD pipeline batch (scoped-pin install, managed signing in place,
admission of the three releases), and reaffirms this session as the authorized #50 Windows operator.

**Phase 1 — merge (DONE).** #752 was reconciled at `42a4cc6d` (a clean superset of `main @ db80748b`; merge-base ==
main head; 2 commits — Part 46 `daeba5ff` + Part 47 `42a4cc6d` — +2169 additive over 12 files), with all five required
checks green on that exact reviewed head (backend / frontend / governance / market-data-foundation /
research-foundation). Merged with an exact-head guard (`--match-head-commit 42a4cc6d`) preserving the branch; `main` is
now merge commit `03b25f2d`; the post-merge push CI on `main` = success. The stale "[REVIEW-ONLY / DARK]" PR title
marker was cleared first (Part-45 precedent).

**Phase 2 — preconditions (read-only, gate off).** Confirmed firsthand on `WIN-RD8VDS93DK7`: the live
`C:\GuvFX\tenants\50\mt5_signal_bridge.py` SHA-256 `87d3a3e1…f5f4e7` matches the Part-45 receipt; `GuvFX_TenantBridge_50`
Running, `:8807` listening, watchdog `GuvFX_TenantBridgeWatchdog_50` Ready, gate disabled
(`MT5_RATES_RANGE_PILOT_ENABLED` absent in `bridge.env.bat` → route 403), `:8788` untouched; managed signer
`GuvFX_TimBatchSigner` Ready with `C:\ProgramData\GuvFX\TIM\{batch,signing}` present; the approved operational key
`ed25519-ff37421d…` is active in the committed trust store (valid 2026-11-26→2027-11-26). The hard cap is a data bound
(per-bar `assert_read_window`), not a wall-clock deadline, so running now over historical bars is code-consistent.

**Phase 3 — HELD; NOT performed; no broker read.** The live pilot fails closed at three real preconditions that cannot
be met with recorded evidence and must not be fabricated:
  * **(A)** the step-1 operator acceptance-evidence refs (`utc_axis_anchor`, `d1_server_day_boundary` + the evidenced
    boundary minute, `native_grid_alignment`) are unrecorded; they are the explicit human axis-safety control, and the
    `utc_axis_anchor` true-UTC assertion rests on the still-open PM-owned Amber axis finding, which the model will not
    adjudicate;
  * **(B)** the production `GUVFX_DATA_ROOT` destination is UNVERIFIED / UNDECLARED (no data-root pin store to receive
    the scoped pin, so the pin was not installed — installing to a guessed path would breach the no-assumption rule);
  * **(C)** the contract/validator bundle digests are unresolved to real values.
No gate was enabled, no `:8807` range route was called, nothing was signed or admitted. Deliverables (study id, replay
verdict, three release ids, coverage, unresolved setups) are NONE — the accepted "insufficient evidence is acceptable"
outcome. The checklist's time-relative "read strictly before the cap" wording now reads as past and is flagged for
Sponsor reconciliation against the data-bound cap. Posture preserved throughout: scheduling/trading OFF; evaluator
IDLE; EURUSD forward window + frozen holdout SEALED; broad gold PENDING. Lifecycle PM-owned (recorded in Programme
Control, not advanced).
