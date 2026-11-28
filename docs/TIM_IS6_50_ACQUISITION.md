# GuvFX-TIM — IS6FX #50 EURUSD M1 rates acquisition (GFX-TIM-IS6-50-ACQ)

Reviewed, **READ-ONLY**, fixture-tested acquisition tool for the preregistered prospective forward test
(registration digest `c18b3f49…`, addendum `GFX-TIM-IS6-50-FWD-MEANREV-ADDENDUM-01`). This packet builds
the **tool only**. It performs **no live acquisition** — the forward window
`[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)` is prospective and does not exist yet.

- Engine: [`research/market_data/tim_is6_50_acquisition.py`](../research/market_data/tim_is6_50_acquisition.py)
- CLI: [`tools/tim_is6_50_rates_acquire.py`](../tools/tim_is6_50_rates_acquire.py)
- Tests (fixture-only, stdlib): [`tests/test_tim_is6_50_acquisition.py`](../tests/test_tim_is6_50_acquisition.py)

## 1. What it does (and its boundaries)

Acquires **completed** M1 bid bars for the pinned IS6FX #50 source over a half-open window and lands
**immutable raw evidence** that the session release builder
([`tools/tim_session_release_builder.py`](../tools/tim_session_release_builder.py)) ingests, plus an
acquisition watermark and before/after monitoring.

**Reuse, not reinvention.** The engine never imports `MetaTrader5`, sockets or HTTP (enforced by an
isolation test). It speaks only to an **injected reader** whose shape mirrors the sanctioned read-only
transport already in `research/market_data/` (`agent_client.Transport`) plus the host bridge's
identity-pinned `read_identity` pattern:

| method | returns | role |
|--------|---------|------|
| `reader.probe_identity()` | JSON bytes | identity + connection-health probe (server, account scope, symbol) |
| `reader.export_rates(request_bytes)` | JSON bytes | one v2 `copy_rates_range` page (`agent_market_data_export_response_v2`) |

The **real** reader is wired by the operator to the governed, **attach-only, identity-pinned** host bridge
(the `guarded_initialize` / `evaluate_binding` pattern in `scripts/mt5_signal_bridge.py`, which owns the
`MetaTrader5` import on the Windows host). Least privilege, read-only: **no orders, no writes to the
broker.** See §5 for the current host gap.

## 2. Exact identity binding (fail-closed)

| field | pinned value |
|-------|--------------|
| `source_id` | `mt5_is6_live_50` |
| `account_scope` / account reference | `guvfx_account_50` |
| `server_identity` | `IS6Technologies-Live` |
| `broker_id` | `is6fx` |
| `canonical_symbol` / `broker_native_symbol` | `EURUSD` / `EURUSD.std` |
| timeframe / representation / price basis | `M1` / `bid_ohlc` / `bid` |

**ANY** mismatch — wrong account, wrong server, wrong symbol, disconnected terminal, a page response for a
different source, or a page whose declared range ≠ the requested page — **fails closed**: the engine lands
nothing but a quarantine record and raises. The server identity is verified via the identity probe
**before and after** collection (the v2 response carries no server label), so a mid-collection account/server
switch is caught. Credentials and account numbers are never in any request/response; a prohibited key
triggers a security stop that persists only a digest, never the body.

## 3. Correctness guarantees

- **Completed-bar anchoring.** `effective_end = min(range_end, floor_minute(as_of))`. Only bars whose
  half-open end is ≤ `effective_end` are accepted; the in-progress current bar is never collected. The
  watermark advances to `effective_end`, so re-runs over the same window are deterministic and idempotent
  (identical raw bytes → `ALREADY_PRESENT`; different bytes → fail-closed conflict).
- **Bounded paging.** The window is split into bounded, overlap-by-one pages (stride `chunk_minutes`, hard
  `max_pages` cap). The boundary overlap makes the collector robust to endpoint-inclusive broker range
  queries and retries: identical boundary bars are **deduped** idempotently; a boundary bar delivered with
  a **different** value across pages is a fail-closed `DataIntegrityError` ("moving data").
- **Missing pages** are bounded, recorded incidents (a gap); exceeding `max_failed_pages` aborts.
- **Coverage sanity (before/after).** Accepted bars must meet the acceptance gates (defaults: **≥ 15000**
  accepted M1 samples **and ≥ 10 trading days each with ≥ 600 bars**); below either gate → abort +
  quarantine, **no watermark**. Longest contiguous run and internal missing minutes are recorded.
- **Point-in-time correctness.** The chain `effective_end ≤ source_available ≤ collector_observed ≤
  ingested` is asserted; no look-ahead. Raw evidence is immutable (unique staging + atomic replace,
  write-once); suspect data is quarantined, never destroyed; the data root is configurable and repo-external.

## 4. Leakage barrier

The engine **refuses** any range overlapping the registered forward window unless
`authorize_forward_window=True` (the single post-close acquisition, which additionally requires `as_of` at
or after the window close). All dev/test data uses **past** windows only. The fresh-window **outcome** data
must be kept away from the evaluator until `2026-12-19T00:00:00Z`: landings live under a distinct
`acquisitions/mt5/…/EURUSD/M1/<id>/` prefix and the evaluator must not read any forward-window landing
before the window closes.

### Output bundle (per accepted acquisition, under the repo-external data root)
`eurusd_m1.raw.ndjson` (builder `_ndjson` format: canonical-sorted keys, DECIMAL(38,18) decimal-string OHLC,
int `tick_volume`/`quality_flags`) · `watermark.json` (`acquisition_watermark_v1`) ·
`acquisition_receipt.json` · `monitoring.json` + `probe.before.json`/`probe.after.json` ·
`pages/NNN.request.json` / `pages/NNN.response.json`.

## 5. Cache-retention finding (reported — NOT executed)

**Question.** Can the existing #50 terminal / data cache retain the WHOLE registered forward window
(`[2026-11-30, 2026-12-19)`, 15 trading days ≈ 15,600 M1 bars) until a single bulk collection AFTER the
window closes?

**Finding: retention over the full window is PLAUSIBLE BUT NOT GUARANTEED; do not rely on it.**

Verifiable from this repository:
- The host bridge today exposes only **count/position-based** `copy_rates_from_pos` at
  `/mt5/snapshots/rates` (`scripts/mt5_signal_bridge.py:1700`). The **range** path `copy_rates_range` /
  `/mt5/history/rates/export` that this tool's reader needs **does not exist yet** — it is declared as a
  future endpoint. So the end-of-window bulk-read path is not even built.

MT5 terminal behaviour (external; **must be confirmed on the #50 host**, per the no-assumption rule):
- M1 history available to `copy_rates_*` is capped by the terminal's **"Max bars in chart"** setting —
  **default ≈ 100,000 bars (~3 months of M1)**, comfortably larger than ~15,600 bars. So a healthy,
  continuously-running terminal with default-or-larger settings and EURUSD synced **could** hold the window.
- BUT the cap is **not rigid**, changes **require a terminal restart**, and `copy_rates_*` only returns
  history that has actually been **downloaded/synced**; a restart, resync, symbol not being charted, or the
  **broker server's own scroll-back limit** (community reports ~32,768 bars on fresh M1 charts) can leave
  the far end of the window **absent** until re-downloaded. End-of-window bulk retention is therefore a
  **single point of failure** with no point-in-time guarantee.

**Recommendation: BOUNDED INCREMENTAL COLLECTION during the window (do not wait for the close).**

- **Cadence:** run the engine once per UTC trading day over the day's closed window, e.g. after
  `00:05Z` collect `[prev_day 00:00Z, this_day 00:00Z)` with `as_of = now` (so only completed bars land).
  Each run is an independent, idempotent `acquire()` call landing its own immutable daily bundle; the
  watermark advances per day. ~15 small runs over the window.
- **Immutability & rebuildability:** each day's raw NDJSON + receipt + watermark is written once; a re-run
  of the same day is `ALREADY_PRESENT` (or fails closed on byte conflict). Daily bundles are concatenated
  by the normalizer into the canonical Parquet the builder ingests.
- **Hard leakage barrier:** daily outcome bundles land under the forward-window prefix and are **not read
  by the evaluator** until `2026-12-19T00:00:00Z`. Collection and evaluation stay strictly separated; the
  engine's `authorize_forward_window` gate + `as_of`-after-close guard are the enforcement points for the
  final consolidated read.
- **Early detection:** daily runs surface gaps/outages/identity drift immediately (before/after monitoring
  + coverage sanity) instead of discovering a hole only after the window has closed and the cache has aged.

**Pre-collection host checks (operator, before the window opens):** confirm the #50 terminal's "Max bars in
chart" ≥ the window, confirm EURUSD is charted/synced and the terminal runs continuously, and build +
review the governed read-only `copy_rates_range` range endpoint + identity probe on the host bridge
(attach-only, identity-pinned). None of this is done here.

## 6. Usage

```bash
# Offline plan (identity, anchor, bounded pages, gates) — no reader, no network:
python3 tools/tim_is6_50_rates_acquire.py plan \
  --range-start-utc 2026-09-07T00:00:00Z --range-end-utc 2026-09-08T00:00:00Z \
  --as-of-utc 2026-09-08T00:05:00Z

# Acquire with an operator-supplied governed read-only reader (host bridge range + identity probe):
python3 tools/tim_is6_50_rates_acquire.py acquire \
  --reader my_governed_pkg.is6_50_reader:build_reader \
  --range-start-utc ... --range-end-utc ... --as-of-utc ... \
  --out-root "$GUVFX_DATA_ROOT" --code-commit "$(git rev-parse HEAD)"
```

Tests: `python3 -m unittest discover -s tests -p 'test_tim_is6_50_acquisition.py' -v` (stdlib only; the CI
`governance` job runs it on every PR).
