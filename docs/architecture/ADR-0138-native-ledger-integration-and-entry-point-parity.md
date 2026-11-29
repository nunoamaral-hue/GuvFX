# ADR-0138 — Native ledger integration + metric parity through real entry points

- **Status:** Proposed (repository + synthetic fixtures only; DARK; STOP before merge — Sponsor review required)
- **Date:** 2026-11-29
- **Area:** backend (`research` namespace, `backtests`, `trading`, `analytics`) + repo-root `research/market_data`
- **Depends on:** **#713** (ADR-0136, reviewed head `b19a65c0`) and **#714 / ADR-0137** (the fills→ledger bridge). Stacked on #714; **do not merge before #713 then #714**.
- **Supersedes:** the `sys.modules` / file-path import shim and the hand-seeded reporting rows used in the ADR-0137 parity test.

## Context

Packet K proved the ledger *calculation* and drove the three paths, but through a `sys.modules` import shim (the canonical code was unreachable from Django), a direct call to Strategy Lab's drawdown helper, and hand-created `Trade` rows standing in for ingestion. This change makes the integration **native**: the ledger is importable normally, and parity is proven through **real authenticated application entry points**.

## Decision

### 1. Resolve the `research` namespace collision (native import)
The canonical ledger/metrics code lives once at the repo root in `research/market_data` (shared by the research-venv tools, the replay CLI, and CI). The backend ships its own regular package `backend/research/` (`data_loader`, `backtest_harness`) which shadowed the name, so `research.market_data` was unimportable from Django and no `sys.path` ordering fixed it (a regular package wins over a namespace one). `backend/research/__init__.py` now **extends its package search path** to include the repo-root `research` directory (self-contained, computed from `__file__`, so it works in any checkout and in CI). Result: `import research.market_data` resolves to the single canonical location in **every runtime** — Django, replay tools, CI — and the backend's own `research` submodules are found first and unaffected. The parity test imports natively; the shim is removed. (A fuller alternative — relocating/packaging the modules or renaming the backend `research` app — was rejected as higher-blast-radius: it would break the 141-test market-data foundation and touch the production signal-engine import path.)

### 2. Two additive, authenticated, owner-scoped entry points
- **Strategy Lab — `backtests.realised_fill_study.run_realised_fill_study(user, *, fills, start_equity, …)`** — builds the ledger via the shared `fill_ledger` contract and reports realised equity/return/drawdown using **Strategy Lab's own** `_max_drawdown` helper (the one that produces `StrategyLabResult.max_drawdown`) over the realised cumulative — an INDEPENDENT metric path, not a replay call. Raises `PermissionDenied` without an authenticated user; the result carries each event's order/fill **provenance** and the ledger digest. Additive to the existing bar-based flow (unchanged); returns a result object (no new model/migration).
- **Reporting — `trading.fill_ledger_ingest.ingest_realised_fill_ledger(user, account, ledger)`** — an owner-scoped ingestion of the realised ledger into `Trade` rows (`profit = gross`, `commission = −fee` ⇒ reporting `_net` = realised net; `close_time` = event time; provenance in the ticket + comment; idempotent by `(account, ticket)`; `source_stage = TEST`). The real `analytics.portfolio._closed_trade_stats` then computes over the ingested rows. This is a SEPARATE, additive ingestion path from the broker-driven MT5 worker — it carries no broker credentials and ingests only an already-reconciled ledger.

### 3. Conventions (unchanged from ADR-0137, v1 realised-only)
WAC cost basis; realised P&L at a reducing fill; fees at close; open positions excluded; identical observation boundaries (per closed round-trip); Decimal in the ledger/replay, rounded at the 2 dp display boundary (the application paths compute in their native float and agree at display). Mark-to-market, position flips and multiple currencies are outside v1.

## Parity — one fill stream through the three REAL entry points

| metric | expected | strategy_lab | reporting | replay |
| --- | --- | --- | --- | --- |
| realised net P&L | 371.00 | 371.00 | 371.00 | 371.00 |
| max drawdown | 305.00 | 305.00 | 305.00 | 305.00 |

Final equity 100371.00 (Strategy Lab study + replay); net return **0.371%** before display rounding (0.37% at 2 dp). Fixture `ledger_digest` `3889a83c…d3d5d6`.

**Entry points exercised:** `run_realised_fill_study` (Strategy Lab), `ingest_realised_fill_ledger` + `_closed_trade_stats` (reporting), `metric_parity.compute_metrics` (replay). No import shim, no metric-helper substitution (the helper runs inside its entry point), no hand-seeded reporting rows.

## Consequences / remaining limits (reported)
- **Existing report semantics preserved:** ingested study trades are `source_stage = TEST`, so a LIVE report excludes them (verified); broker reports and historical results on a different equity basis are untouched.
- **The fill→Trade ingestion is a NEW additive path**, not the broker MT5 worker; a production broker-sourced flow remains separate. The Strategy Lab entry point is an additive study type, not the existing bar-based backtest.
- **No persistence/migration:** both entry points return/ingest without a new model (the study returns a result object). Persisting a `RealisedFillStudy` record and exposing DRF endpoints are follow-ups if wanted.
- Position **flip**, **multi-currency**, and **mark-to-market** equity remain out of v1 (MTM would add `open_qty × (mark − avg_cost)` per boundary; `analytics.equity_snapshots` already reports MTM/balance curves, preserved).

## Verification
- `backend/backtests/tests_metric_parity_integration.py` (Django) — **9 tests**: three-entry-point agreement vs hand-calc; provenance through results; open-position exclusion; ownership checks (unauthenticated study, non-owner ingestion); existing-report-semantics (TEST excluded from LIVE); conflicting-duplicate rejection; duplicates/out-of-order ledger stability; replay checkpoint recovery; idempotent re-ingestion. `manage.py check` clean; `backtests.tests_strategy_lab` + `analytics.tests_portfolio` unaffected.
- Native import verified in the Django runtime and the research-venv layout.

## Backend image packaging proof (2026-11-29)

The Packet L `__path__` bridge resolved the collision in a dev checkout but relied on the repo-root `research/` dir being a sibling of `backend/` — which the **backend image build context (`backend/`) did not include**, so the canonical ledger was absent from the image. Fixed the packaging: the backend image now builds from the **repository-root context** and `COPY research /research` ships the canonical package; `backend/Dockerfile` copies `backend → /app` (unchanged `/app` layout) and `research → /research`, and `backend/research/__init__.py` adds `/research` to the `research` package path. A repo-root `.dockerignore` keeps the context lean. **The release build command changes** from `docker build backend/` to `docker build -f backend/Dockerfile -t guvfx-backend:latest --build-arg GIT_COMMIT=$(git rev-parse HEAD) .` (repo-root context) — a required deploy-process update, flagged for Sponsor; **not deployed in this packet**.

**Image-level proof (fresh container, no mount, no sys.modules/path shim):**
- Image digest `sha256:ae98befd9e0bf22eef3e4fe688d8c74d6f7d92d86ecd4989227cf1681da6f400`.
- `from research.market_data import fill_ledger, metric_parity, order_state, contracts` → **import OK**; `fill_ledger.__file__ = /research/market_data/fill_ledger.py` (the packaged location). The Strategy Lab study entry point imports too.
- `python manage.py check` → **no issues**.
- Frozen fixture in the built runtime: `ledger_digest = 3889a83c…d3d5d6` (byte-exact), net **371.00**, final equity **100371.00000**, max drawdown **305.00000**, net return **0.003710000000** → **PASS**.

### Release-command alignment + context hygiene (2026-11-29, Packet O)

The "flagged for Sponsor" release-command change is now reflected across the supported forward-looking build paths, so an operator following any current runbook builds from the repo-root context: `docs/OPERATIONS_RUNBOOK.md`, `docs/OPERATIONS_DASHBOARD.md`, `docs/EMAIL_DEPLOYMENT_GUIDE.md`, `docs/T1_PRODUCTION_DARK_DEPLOYMENT_RUNBOOK.md`, `docs/MT5_MONITORING_SCALE_DARK_DEPLOYMENT.md`, `docs/operations/hosted-workspace/DELIVERY_TRANSPORT_AND_DEPLOY_NOTES.md`, `docs/operations/broker-connectivity/ipr-deploy-package.md`. **Downstream:** the Wayond listener (`FROM ${BACKEND_IMAGE}` — runs the Django app) now inherits the ledger because its `DEPLOY_ISOLATED.md` base build uses the repo-root context and the isolated transport also rsyncs `research/`. **Context hygiene:** `.dockerignore` now excludes `**/.env`, `*.env`, `**/*.key|*.pem|*.p12|*.pfx`, and `**/*.sqlite3|*.sqlite` — with the broader context `COPY backend /app` would otherwise bake `backend/.env` into `/app/.env`; verified absent in the rebuilt image. Historical deploy log entries (`docs/STATUS.md`, `docs/HANDOFF.md`) retain the old command as a dated record and are **not** rewritten. Repository changes only; no deployment.
