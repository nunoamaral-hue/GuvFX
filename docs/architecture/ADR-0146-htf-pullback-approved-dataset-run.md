# ADR-0146 — HTF-pullback study: approved-dataset-reference run path (governed runner, fixtures-proven)

- **Status:** Proposed — DARK (repository + fixtures only; no live scheduling, acquisition, shadow/demo,
  or broker execution; no approved XAUUSD history or approved gold-calendar pin exists in the research
  environment, so the real path FAILS CLOSED today). Lifecycle status is PM-owned; this ADR does not
  advance it.
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (Part 24)
- **Builds on:** ADR-0144 (the frozen HTF-pullback study core + durable record + owner-scoped
  `submit_study`), ADR-0145 (the fixture-only Strategy Lab panel + dedicated DRF endpoints), the
  fail-closed real-data-root resolver (`research.market_data.config.resolve_real_data_root`), the
  approved calendar pin store (`research.market_data.tim_calendar_pin_store`), and the on-disk NAS
  admission manifest (`guvfx.nas_admission.v1`). Git is authoritative for this implementation and evidence.
- **Supersedes / replaces:** nothing. Additive adapter + operator command inside the `backtests` app; the
  evaluator, the durable record, the Strategy Lab queue/UI, and `submit_study` are all untouched.

## Context

ADR-0144 ships the frozen HTF-pullback study and its durable, owner-scoped, idempotent record; ADR-0145
exposes it through Strategy Lab, but — deliberately — only over **fixtures**. The Part 24 packet asks
whether an approved multi-session XAUUSD history can be run through the governed study and reproduced.

Two findings bound the answer (both verified firsthand, RULE 11 — a negative is unproven until the
measurement path yields a known positive; here the same resolvers and loaders were exercised against a
**synthetic positive control** that runs end-to-end):

1. **No approved history / calendar is present.** There is no approved XAUUSD **D1/H4/M15** candle release
   in the research data root, and no approved `is6_xauusd_std_v1` gold-calendar pin — the only approved
   XAUUSD calendar is the scoped one-day `is6_xauusd_std_scoped_20261124_v1`, which does **not** match the
   study's frozen `spec.calendar_id`. The frozen study therefore cannot be run on real gold history yet.
2. **The fixture-only UI cannot submit approved history.** ADR-0145's panel accepts only in-request
   fixtures; it has no approved-dataset-reference intake.

The packet's own fallback applies: *"If the current fixture-only UI cannot submit approved history, prepare
a focused PR that takes an approved dataset reference and runs a bounded research job. Fixture-test that
path."* This ADR is that path.

## Decision

Add a self-contained, **fail-closed adapter** plus an operator command as an ADDITIVE sibling. It changes
nothing in the evaluator, the queue, the UI, or `submit_study`; it only resolves an **approved dataset
reference → candle bundle** and an **approved pin store → calendar**, both pinned to the study's FROZEN
spec, then calls the existing owner-scoped `submit_study` unchanged.

1. **Adapter** (`backtests/htf_pullback_dataset_api.py`): `submit_study_from_dataset(user, *, dataset_ref,
   calendar_pinstore_path, idempotency_key, spec=None, environ=None) -> (study, provenance)`.
   - **Data root** is resolved fail-closed via `resolve_real_data_root` — no default, no repository
     fallback; an unset / blank / relative / in-repo root is refused.
   - **`dataset_ref`** maps each bundle slot (`D`/`H4`/`M15`) to an **admitted release directory name**
     under `<root>/admitted/`. Every referenced path is resolved UNDER the validated root and refused if it
     escapes (traversal guard). The three single-timeframe releases are composed into one
     `{symbol, D, H4, M15}` bundle, bounded by `MAX_CANDLES`.
   - **Each admitted release** (`admission_manifest.json`, schema `guvfx.nas_admission.v1`) is verified:
     `canonical_symbol` must equal `spec.symbol`, `timeframe` must equal the slot's required MT5 label
     (`D1`/`H4`/`M15`), `access` must be `read_only`, and the canonical parquet's SHA-256 must match the
     manifest. Digest-check and parse read the **same in-memory bytes** (TOCTOU-safe). Columns required:
     `event_start_utc`, `event_end_utc`, `open`, `high`, `low`, `close`; admitted bars are complete by
     construction. OHLC is read via DuckDB (the repository's Parquet tool) as `DECIMAL(38,18)` or `DOUBLE`.
   - **The calendar comes ONLY from the approved pin store** (digest-verified by the store on load) and MUST
     match `spec.calendar_id`. A release cannot supply its own calendar; an unapproved/absent id is refused
     with `DatasetNotApproved`.
   - **Provenance** returned alongside the study is **value-blind** — release names, candle counts, calendar
     id/digest, symbol — never prices.
2. **Operator command** (`backtests/management/commands/run_htf_pullback_from_dataset.py`): resolves the
   owner (email or pk), calls the adapter, maps every failure to a value-blind `CommandError`, and prints a
   value-blind summary (ids, digests, counts, verdict — no prices). DARK: with no approved data it refuses.

No new migration, no model change, no API view, no frontend, no scheduler, no broker-order authority.

### Governance decision flagged for the PM (Amber)

The **shape of an approved dataset reference** — three named admitted single-timeframe releases plus an
out-of-band approved calendar pin, composed into the study bundle — is a new boundary into the governed
study. It is deliberately conservative (operator-only command; no web intake; fail-closed on every
boundary; frozen spec pins symbol and calendar) but it does establish *how* approved history would enter
the HTF study. Per `architecture.md` ("no silent architecture replacement") this is recorded here for an
explicit PM decision; it is **not** self-approved and remains DARK.

## Consequences

- **Fail-closed by construction and today in effect:** with no approved D1/H4/M15 release and no approved
  gold pin, both the command and the adapter refuse to run. When approved data later exists, the SAME
  frozen evaluator, sealed-window barrier, owner-scoping, idempotency, size bound and immutability apply
  unchanged, because the only new code is the reference→bundle / pin→calendar resolution.
- **Reproducibility preserved:** a study produced this way reopens and reproduces with a stable
  `result_digest` exactly as a fixture-submitted one does (it IS a `submit_study` call); the fixture tests
  prove a dataset run is byte-identical to the inline submit of the same candles + calendar.
- **A profitable result is still not promotion** (research.md). This path only makes an approved,
  point-in-time, chronologically-validated dataset *runnable*; promotion remains the governance decision
  path.
- **Scope limits:** operator command only; no UI, no network, no acquisition. The sealed EURUSD forward
  window stays sealed; scheduling and trading stay off; the prospective evaluator stays idle.

## Exact remaining data gap (for the PM / next step)

To run the frozen study on real gold history, the research environment must gain, as approved artefacts:
(a) three admitted `guvfx.nas_admission.v1` releases for **XAUUSD D1, H4 and M15** covering ≥30 session-days
with warm-up and complete candles, point-in-time correct; and (b) an **approved** `is6_xauusd_std_v1`
gold-calendar pin in the pin store. Both are governance/data-acquisition items, not code. The smallest next
step is the admission + approval of one such bounded D1/H4/M15 gold slice; the code to run it is landed and
fixture-proven here.

## Verification

`backend/backtests/tests_htf_pullback_dataset.py` (17 tests): a synthetic approved dataset (three admitted
OHLC parquet releases written via DuckDB + an approved pin store carrying `is6_xauusd_std_v1`) is built in
a temporary, repo-external data root. Proven: the governed run persists an owner-scoped study and is
**byte-identical** (`input_digest` + `result_digest`) to the inline fixture submit of the same candles and
calendar; reopen/reproduce match; idempotency; DECIMAL(38,18) and DOUBLE OHLC both read. Fail-closed:
unauthenticated → `PermissionDenied`; data root unset / in-repo → `DataRootError`; missing timeframe
release, path traversal → `DatasetUnavailable`; wrong symbol / wrong timeframe / non-`read_only` access /
canonical-parquet digest mismatch → `DatasetIntegrityError`; unapproved or absent calendar → `DatasetNotApproved`;
sealed-window spec → `SealedWindowError`; and the management command runs end-to-end with value-blind output.
Full `backtests` app suite green (104 tests) on the #743 study core (`e1140fc3`).
