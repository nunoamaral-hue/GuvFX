# ADR-0145 — XAUUSD HTF pullback study: Strategy Lab UI + dedicated DRF endpoints (follow-up to ADR-0144)

- **Status:** Proposed — DARK (repository + synthetic fixtures only; no live scheduling, acquisition,
  shadow/demo, or broker execution). Lifecycle status is PM-owned; this ADR does not advance it.
- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (UI follow-up)
- **Builds on:** ADR-0144 (the HTF pullback study core + fixtures + owner-scoped `submit_study` /
  `get_study` / `reproduce` + immutable `HtfPullbackStudy` record + migration `0013`). Reuses the
  realised-fill DRF-views precedent (ADR-0139). Git is authoritative for this implementation and its
  evidence.
- **Supersedes / replaces:** nothing. Additive DRF views + one additive React panel on the existing
  Strategy Lab page. The generic Strategy Lab evaluator, bar flow, durable `StrategyLabJob` queue, and
  worker dispatch are **untouched**; ADR-0144's frozen study core and record are reused **unchanged**.

## Context

ADR-0144 shipped the HTF pullback study as a self-contained module with an owner-scoped service API
(`submit_study` / `get_study` / `reproduce`) and an immutable `HtfPullbackStudy` record, but **no HTTP
surface and no frontend** — those were explicitly deferred as a separate gated follow-on (as the
realised-fill study's were). This follow-up adds that surface so the study can be driven from the
existing Strategy Lab screen and a persisted result can be reopened and reproduced from the UI.

The open question ADR-0144 left for the PM was **how the user-facing `submit → run → reopen → reproduce`
should be wired**:

- **Option B — route through the generic queue.** Reuse the existing Strategy Lab submission / job-status
  / result screens by making the HTF study a `StrategyLabJob`. **Rejected.** The generic worker dispatch
  is hard-wired: `strategy_lab_services.py` does `payload = evaluate(view)` with a single evaluator and
  `StrategyLabJob` carries **no evaluator discriminator**. Routing the HTF study through it would require
  changing the shared, verdict-owning evaluator and job schema — an **Amber** change to the exact
  boundary ADR-0144 was built to avoid — and the generic per-minute-return result shape cannot carry the
  study's paired A/B per-opportunity evidence (dispositions, cost sensitivity, coverage).

- **Option A — dedicated parallel endpoints (chosen).** Mirror the realised-fill DRF views exactly: thin
  owner-scoped endpoints over the ADR-0144 service API, plus a sibling React panel that calls them. The
  generic queue is not touched. The study already runs **synchronously** inside `submit_study` and
  persists immediately, so there is no job lifecycle to reuse anyway — status is `completed` on submit.

## Decision

Add, as an **additive sibling** to the realised-fill views and the `DesignAndTest` panel:

1. **DRF views** (`backtests/htf_pullback_study_views.py`), all owner-scoped and `IsAuthenticated`:
   - `POST /api/backtests/htf-pullback-studies/` — body `{bundle, idempotency_key, spec?}`; runs
     `submit_study` synchronously and returns `201` with the full study dict (verdict, both variants,
     dispositions, cost sensitivity, coverage, digests, `input_ref`). Error mapping is explicit and
     fail-closed: `PermissionDenied → 403`, `StudyConflict → 409 idempotency_conflict`,
     `SealedWindowError → 400 sealed_window`, `StudyValidationError → 400 invalid_input`, and a defensive
     `ValueError → 400 invalid_input` (so a bad date range is a 400, never a 500).
   - `GET /api/backtests/htf-pullback-studies/<id>/` — owner-scoped reopen (`200` / `404`).
   - `POST|GET /api/backtests/htf-pullback-studies/<id>/reproduce/` — recompute from `input_ref`; returns
     stored vs recomputed `result_digest` and `matches`.
   - `GET /api/backtests/htf-pullback-studies/fixtures/` — the **whitelisted synthetic** fixtures the UI
     may submit (two: both-variants-take, and B-invalidation-beats-A), each labelled `synthetic: true`.
2. **Frontend panel** (`frontend/src/app/(app)/analytics/strategy-lab/HtfPullbackStudy.tsx`): a sibling of
   `DesignAndTest` on the existing `/analytics/strategy-lab` page, reusing `apiFetch` and the page's
   visual kit + EN/JA localizer. It loads the served fixtures, submits a chosen fixture with an
   idempotency key, and renders the verdict, the A-vs-B metric table, the disposition table, the nested
   after-cost sensitivity table, the coverage panel, and the persisted result id + digests + the
   `simulated fills/spread` label. It can reopen a persisted study by id and reproduce it.

Only **synthetic, in-code fixtures** are selectable from the UI; the endpoint whitelists them by name. No
market data, approved dataset, scheduler, or broker-order path is reachable from this surface.

## Consequences

- **Boundary preserved.** The generic evaluator, bar flow, queue, and worker dispatch are unchanged; this
  is an additive sibling (architecture.md: small additive change; no silent pattern replacement). The
  ADR-0144 study core and record are imported and reused **unmodified** (no new migration).
- **Governance invariants carried through the HTTP layer.** Owner-scoping and auth are enforced at the
  view (the service `get_study` has no auth of its own, so the view supplies the `IsAuthenticated` gate);
  the sealed EURUSD forward window (`[2026-11-30, 2026-12-19)`) is still refused with a `400`; the result
  stays deterministic end-to-end (submit → reopen → reproduce = identical `result_digest`). The
  `sealed_window` error echoes the published window boundary dates (a governance boundary, matching the
  deployed generic lab view), not a secret.
- **A profitable result is still not promotion** (research.md). On the shipped synthetic fixtures the UI
  shows `insufficient_evidence`; the coverage panel states the untouched out-of-sample data still needed.
- **Scope limits:** synthetic fixtures only; read/submit/reproduce only; no acquisition, scheduling, or
  promotion. DARK — no feature flag is required because every path is owner-scoped, auth-gated, and
  fixture-bound, but nothing here is wired to any live or approved dataset.

## Verification

- `backend/backtests/tests_htf_pullback_study_views.py` (**17 DRF tests**, APIClient + `force_authenticate`):
  auth required; submit → `201 insufficient_evidence` with both variants / dispositions / cost sensitivity
  / labels; the B-invalidation fixture yields a **non-zero disposition and a positive edge**; reopen
  returns the same digest and `input_ref`; reproduce matches; idempotent re-submit returns the same id;
  same key + different input → `409`; cross-user reopen → `404`; empty bundle → `400`; sealed window →
  `400`; a bad date range → `400` (not `500`); the fixtures endpoint; and a served-fixture round-trip.
- **61 HTF tests** (17 view + 44 ADR-0144 core/api) and the **full `backtests` app suite (104 tests)**
  pass on PostgreSQL.
- **Authenticated browser walkthrough** (localhost dev app, synthetic fixtures, test user): `submit → run
  → reopen → reproduce` demonstrated end-to-end — study **#1** (both variants take, edge `0.0000R`,
  A/B `+1.4667R`) and study **#2** (A takes and loses `−1.0300R`, B invalidated out → edge **`+1.0300R`**,
  disposition B `invalidated = 1`); reproduce showed stored digest == recomputed digest
  (`05eb9c29e59db60a…`); reopen fetched the persisted study #1 by id; both entry variants, the missed
  setup, the after-cost sensitivity (0.5×/1.0×/2.0×), and the `insufficient_evidence` verdict were all
  shown. **Persisted result ids: study #1 and study #2.**
