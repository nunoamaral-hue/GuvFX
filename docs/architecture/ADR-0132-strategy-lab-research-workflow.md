# ADR-0132 — Strategy Lab end-to-end research workflow (durable queue + deterministic verdict)

- **Status:** Accepted — DARK (repository + fixtures only; no live scheduling, acquisition, shadow/demo, or broker execution).
- **Ticket:** GFX-TIM-STRATEGY-LAB-FOUNDATION
- **Approving record:** Notion decision *"Continuous learning and controlled execution"* (29 November 2026),
  on *TIM Programme Control and Research Operations*. Git is authoritative for this implementation and its evidence.
- **Supersedes / replaces:** nothing. Additive extension of the `backtests` app.

## Context

The GuvFX Strategy Lab already exists as a research surface (`/analytics/strategy-lab` over the `backtests`
engine suite), but there is no persisted, authenticated record that links a *stated hypothesis → an editable
test specification → a durable queued run → a pass/fail verdict* as one unit. The continuous-learning decision
requires exactly that as the first build ("first prove the full Lab run, then add discovery"), with:
pinned dataset/strategy/config/evaluator revision, ownership and resource quotas, duplicate-safe submission,
cancellation, restart recovery, cross-user access checks, and the registered EURUSD forward window kept out of
development and tuning.

Two reusable patterns already exist in-repo: the `backtests` atomic-claim queue
(`BacktestJob`/`BacktestExecution` + `claim_next_execution` + `run_backtest_worker`) and the lease-based
restart recovery on `execution.ExecutionJob`. No heavy infrastructure (Celery/Kafka/Redis/K8s) is permitted.

## Decision

Extend the `backtests` app with a dedicated, self-contained subsystem (the existing pipeline is untouched):

1. **Models** (`backtests/models.py`, migration `0011_strategy_lab`): `StrategyLabSpecification` (editable,
   **versioned** — an edit creates a new version with an immutable lineage), `StrategyLabJob` (durable,
   owner-scoped, reusing the `BacktestStatus` enum — which already includes `CANCELLED` — plus a
   `lease_expires_at`/`recovered`/`recovery_reason` lease grafted from `execution.ExecutionJob`, a unique
   `idempotency_key`, explicit time/memory budgets, and a pinned evaluator revision), and an **immutable**
   `StrategyLabResult` (append-only, same guard pattern as `BacktestArtifact`).
2. **Deterministic evaluator** (`backtests/strategy_lab.py`) **owns the verdict** — `Evidence of edge` /
   `No edge demonstrated` / `Insufficient evidence` — computed from recorded evidence via a frozen research
   decision rule (directional accuracy vs a trivial baseline + cost-aware PnL gates). It is pure-stdlib and
   digest-stable (repeatability), and **fails closed** on any dataset window overlapping the sealed forward
   window. Any natural-language summary is produced here from the recorded numbers only.
3. **Durable queue + bounded worker** (`strategy_lab_services.py`, `run_strategy_lab_worker`): a single
   DB-backed queue drained by one worker via `select_for_update(skip_locked=True)`; per-user active-run quota;
   duplicate-safe submission; owner-requested cancellation honoured before/after claim; and a lease
   **reclaim** command (`reclaim_stale_lab_jobs`) that requeues lease-expired runs for restart recovery
   (NOT wired into any live scheduler by this change).
4. **Authenticated, owner-scoped API** under `/api/backtests/lab/` (create/revise spec, submit run, status,
   result, cancel) with ownership enforced at both the DRF and service layers.
5. **Frontend**: the dashboard "Research this setup" link carries setup context into the Lab, and a
   self-contained "Design & Test" panel drives spec → run → verdict.
6. Each completed run is recorded into the existing `ResearchObservation` registry (the Research Knowledge
   Base), giving continuous-research discovery a registry to deduplicate against later.

## Consequences

- **Governance invariants in code:** the sealed EURUSD forward window (30 Nov → 00:00 GMT 19 Dec 2026) is
  excluded by construction (refused at spec creation and again inside the evaluator); the deterministic
  evaluator owns the verdict; research workers and any future language-model adapter have **no broker-order
  authority**; nothing is scheduled, acquired live, shadowed, or executed.
- **Separation preserved:** research promotion and order execution stay outside the research job (as the
  existing `PromotionCandidate`/`ExecutionCandidate` already do).
- **Scope limits:** datasets are deterministic fixtures in this build; the live/approved dataset path and a
  live worker schedule are separately gated. A submitted run sits QUEUED until a worker drains it, which the
  UI states honestly.
- **Follow-on:** the Research Library (cited-hypothesis proposer + replaceable LM adapter) and the continuous
  discovery loop build on this subsystem's spec/registry interfaces.

## Verification

`backend/backtests/tests_strategy_lab.py` (18 tests, fixtures only): completed run end-to-end, blocked run
(insufficient sample), sealed-window refusal (service, evaluator, API), restart recovery, cross-user denial,
duplicate-safe submission, deterministic repeatability, per-user quota, cancellation, revision/versioning, and
the bounded worker command. Backend suite green; frontend ESLint clean + `next build` green.
