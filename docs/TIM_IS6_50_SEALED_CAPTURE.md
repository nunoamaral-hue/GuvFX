# TIM IS6FX #50 — one-time SEALED opening-portion capture (GFX-TIM-IS6-50-SEAL)

Repository build + synthetic fixtures for a **precautionary, read-only, one-time** capture of the OPENING bars of
the registered EURUSD forward window `[2026-11-30T00:00:00Z, 2026-12-19T00:00:00Z)`, kept **sealed from the
evaluator and researchers until the window closes**. This path is deliberately **separate** from the post-close
acquisition engine (`research/market_data/tim_is6_50_acquisition.py`) and from the forward-test evaluator; it
never relaxes their leakage barrier.

> **STOP line.** This packet is repository + synthetic fixtures only. Nothing here was merged, deployed, rolled
> out to a host, or run against a live endpoint. **No live identity or rates call, no real storage write, no
> schedule, no evaluator run, no forward-window bar was accessed.** The live capture itself requires separate
> Sponsor approval (below).

## 1. Existing identity route — finding + the smallest read-only safeguard

**Account snapshot route (reused):** `GET /mt5/snapshots/account` → `fetch_account_snapshot` returns the OBSERVED
`account_login`, `account_server`, `trade_mode` from `mt5.account_info()` on the bridge's own `MT5_TERMINAL_PATH`
terminal. This establishes the #50 binding: a caller compares observed `(login, server, trade_mode)` to the
pinned expected `(51763832, IS6Technologies-Live, …)`.

**Host binding + auth:** both routes attach to the SAME `MT5_TERMINAL_PATH` in the SAME bridge process, serialized
under the SAME MT5 lock, behind the SAME mandatory, constant-time, fail-closed `GUVFX_AGENT_TOKEN`
(`X-GuvFX-Agent-Token`). So within one bridge instance the snapshot and the rates read hit the same terminal; the
#50 binding is operator config (point `MT5_TERMINAL_PATH` at #50; set `MT5_EXPECTED_LOGIN=51763832`,
`MT5_EXPECTED_SERVER=IS6Technologies-Live`).

**Gap (what guards the interval between the identity check and the rates requests):** `GET /mt5/snapshots/rates`
returned **no identity**, so nothing tied a rates page to the verified #50 terminal — the identity check and the
rates read were decoupled.

**Smallest read-only safeguard (implemented in this branch; Amber decision authorized by the packet; NOT rolled
out):** an **opt-in identity echo** on the rates route. With `?bind_identity=1`, `fetch_ohlc_rates` attaches the
observed `(account_login, account_server, trade_mode)` (same fields the account route already exposes to the same
authenticated caller), failing closed if identity is unavailable. **Default (no `bind_identity`) is byte-for-byte
unchanged** — behaviour-preserving for every existing consumer. The capture engine then guards the whole interval:
(a) verifies the BEFORE account snapshot equals #50; (b) verifies EVERY rates page's echoed identity equals #50;
(c) verifies the AFTER snapshot is unchanged. The raw login is compared constant-time and **discarded** — never
persisted to the sealed store, the receipt, or a log.

Files: `scripts/mt5_signal_bridge.py` (`build_rates_identity_echo`, `parse_bind_identity`, `fetch_ohlc_rates`
`bind_identity` param). Fixture-verified in `tests/test_mt5_bridge_rates_identity_echo.py`.

## 2. The sealed capture path (separate from acquisition + evaluator)

- `research/market_data/tim_is6_50_sealed_capture.py` — bounded count-based position adapter over
  `/mt5/snapshots/rates`, identity bracket, completed-bar exclusive cutoff, overlapping pages + minute-keyed
  stitch (shift-tolerant), dedupe/conflict, calendar-reconciled coverage, metadata-only receipt.
- `research/market_data/tim_is6_50_sealed_store.py` — write-once/atomic store; capture-identity-only writer;
  blocked reader roles (`evaluator`/`researcher`/`release_builder`) cannot read rows before
  `2026-12-19T00:00:00Z`; `verify()` re-hashes without exposing rows; receipts are metadata-only; quarantine
  preserves prior artifacts.

Bounds: page rows ≤ 1000, pages ≤ 64, explicit positive timeout, **zero** failed pages. The adapter keys bars by
absolute UTC minute (not position), so new bars forming between pages drift positions harmlessly; the coverage
check backstops any gap a too-small overlap missed.

## 3. Verification (synthetic only)

`tests/test_tim_is6_50_sealed_capture.py` (34) + `tests/test_mt5_bridge_rates_identity_echo.py` (4) = **38 tests**,
standard library only, no network/MT5/broker/evaluator. They cover: wrong identity/server/symbol (before/after/
per-page), shifting pages, overlapping duplicates, conflicting (moving) bars, cutoff boundaries (missing/
unaligned/at-or-after-close/after-as_of/not-after-start/wrong-opening-start), calendar closures vs unexplained
gaps, page-cap and timeout/transport failures, sealed-access denial (non-capture writer; evaluator/researcher
pre-close read; post-close read allowed), verify-without-rows + tamper detection, metadata-only receipts,
write-once (ALREADY_PRESENT vs conflict), filesystem write-once + quarantine-preserves, and import isolation.

## 4. Separate LIVE capture approval request (Sponsor decision — nothing started)

- **Proposed cutoff:** an explicit, minute-aligned, EXCLUSIVE `cutoff_utc` strictly inside the window and at or
  before the latest completed minute at run time, e.g. `[2026-11-30T00:00:00Z, 2026-12-01T00:00:00Z)` for the
  first UTC day (operator sets the exact cutoff at run time). One capture, **not** a schedule.
- **Source binding:** GuvFX account #50 — `account_scope=guvfx_account_50`, MT5 login **51763832**, server
  **IS6Technologies-Live**, EURUSD → **EURUSD.std**; identity bracket before + per-page + after; fail-closed on any
  mismatch. Bridge set with `MT5_EXPECTED_LOGIN`/`MT5_EXPECTED_SERVER`; rates called with `bind_identity=1`.
- **Read limits:** `count ≤ 1000`/request, pages ≤ 64, explicit timeout, `max_failed_pages=0`, read-only
  (`copy_rates_from_pos` only), no terminal-setting change, no other account/symbol probed.
- **Destination + writer identity:** repo-external **sealed** root under a forward-window prefix; the single
  capture writer identity (`tim_is6_50_sealed_capture`) is the only writer; atomic write-once; production adds OS
  ACLs on the sealed root.
- **Access verification:** evaluator/researcher/release-builder cannot read payload ROWS before
  `2026-12-19T00:00:00Z`; an operator can `verify()` a complete write (re-hash) **without** reading rows.
- **Metadata-only receipt:** requested bounds, `coverage_verdict` (COMPLETE/INCOMPLETE/QUARANTINED), accepted/
  expected/scheduled-closure/unexplained-missing counts, longest contiguous run, duplicate/shift counts, pages
  used, `content_sha256` + per-field hashes, and failure reason codes. **No prices, bar rows, charts, returns or
  study results** — in the receipt or any log.
- **Dates left unprotected:** everything **after the chosen cutoff** (≈ the rest of 1 Dec → 18 Dec). One capture
  preserves only the opening portion; it does not replace the post-close whole-window read nor a daily cadence if
  retention proves insufficient.
- **Retention caveat:** host M1 retention is **unmeasured**; the opening bars must **not** be represented as
  recoverable until the capture's own coverage verdict verifies them against the approved session calendar.
