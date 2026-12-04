# Broker timezone / native-grid evidence — v3 (IS6Technologies-Live, XAUUSD.std, live terminal inspection)

**Type:** dated, value-blind evidence record (ADR-0149 Part 49, Task 1 — "the authorized MT5 terminal inspection to
establish the broker daily boundary and native H4/M15 grid … Record the source and exact UTC comparison").
**Read-only.** No order placed/modified/cancelled; no trade control touched; no account setting changed; no sign-out.
Only chart timeframe was switched to read bar times, then restored to H4 (the state found). **Value-blind:** only
times/structure recorded — the MT5 status bar also shows OHLC/volume, which were **not** recorded.

## Source

- **Date:** 2026-12-04.
- **Access:** user-authenticated MT5 RemoteApp viewer at `guvfx.com/trading/terminal-access` (workspace label
  "IS6FX G02"), driven read-only via Claude-in-Chrome in the user's own signed-in Chrome. The agent did **not** enter
  any credentials; the user authenticated.
- **Terminal:** server **`IS6Technologies-Live`** ("IS6 Technologies Ltd", Hedge), symbol **`XAUUSD.std`**
  ("Gold vs US Dollar"). Tiny-balance monitoring account, no open positions.
- **THIS IS NOT THE #50 TERMINAL (material):** the terminal-access viewer connected to **this user's workspace
  terminal**, whose login (per the recorded account inventory) matches a **different account on the same server — a
  separate workstream, not the TIM #50 account** (the two logins differ by their last digit; the inspected one is the
  other workstream's, not #50's). So the authorized "#50 terminal inspection" could **not**, through this viewer, view
  the #50 terminal itself; it viewed a **different IS6Technologies-Live account**.
- **Why the facts still transfer (server-wide properties):** the server→UTC offset, the D1 server-day boundary, and the
  H4/M15 grids are properties of **the trade server + the symbol**, identical for every account logged into the same
  trade server viewing the same symbol. The viewer's server is firsthand-verified `IS6Technologies-Live`; the symbol is
  `XAUUSD.std`. The record states the TIM #50 account is also on `IS6Technologies-Live` and uses `XAUUSD.std`, so these
  facts apply to #50 **provided** the operator confirms that binding (server name + symbol). This is a server-property
  transfer corroborated by record, **not** a direct firsthand read of #50; the operator must confirm #50's
  server/symbol binding before asserting these as formal **#50** acceptance refs. (Account numbers are sensitive and are
  not reproduced here.)

## Exact UTC comparison (independent in-band anchor)

| Quantity | Value | Method |
|----------|-------|--------|
| Real UTC | `2026-12-04T15:10:20Z` | host `date -u`, captured ~1 s before the clock read below |
| MT5 server clock (Market Watch header) | `17:10:21` | read from the live terminal |
| **Server − UTC** | **+2 h 00 m = 7200 s** | 17:10:21 − 15:10:20 = +2:00:01 raw; the UTC sample was taken ~1 s *before* the clock read ⇒ skew-corrected **+2:00:00 = 7200 s** (skew bounds it to 1:59:59–2:00:01, which cannot reach +3 or 0) |

⇒ the IS6Technologies-Live server **display clock** reads **UTC+2** in this (December / winter) period — consistent
with the US-DST-tracked fallback to +2 on 2026-11-01 recorded earlier, and with the pilot window's +2 regime. This is a
reading of the Market Watch **display** clock, not of the bridge's raw epoch bytes; it corroborates the **server-offset
premise** that the staging subtraction relies on, not the pipeline epoch semantics directly.

## Native grid (read from bar open times + time-axis labels)

| Timeframe | Firsthand reading | Grid established |
|-----------|-------------------|------------------|
| **D1** | daily bar status-bar time `2026.11.26 00:00` | **server-day boundary = 00:00 server** (i.e. `d1_boundary_local_min = 0`; = 22:00 UTC previous day at +2). Not an off-midnight boundary. |
| **H4** | bar status-bar time `2026.11.24 12:00`; axis labels `…00:00 / 08:00 / 16:00`, day labels at `00:00` (`16 Nov 00:00`, `24 Nov 00:00`, `2 Dec 00:00`, `4 Dec 00:00`) | **H4 grid = 00:00 / 04:00 / 08:00 / 12:00 / 16:00 / 20:00 server**, aligned to server-midnight |
| **M15** | bar status-bar time `2026.12.04 14:15`; axis labels hourly at `:00` including `4 Dec 00:00` | **M15 grid = :00 / :15 / :30 / :45**, aligned to the hour and to server-midnight |

## Controls / RULE 11

- This is a **positive** reading from the live source (not a negative finding). Three independent cross-checks agree:
  the live clock anchor (+2), the D1 bar boundary (00:00 server), and the H4/M15 grids (both anchored to server-midnight
  00:00). The measurement path is shown to produce concrete, mutually-consistent values — not silence.
- The MT5 Market Watch header is the **server** clock (MT5 convention); the real-UTC side is an independent host clock.

## Relation to the staging normalization (measurement, not adjudication)

`research/market_data/tim_is6_50_xauusd_native_candles.py: native_bridge_pages_to_utc_rows` converts the raw
server-local epoch to true UTC by subtracting the offset once (`utc = server_epoch − 7200` in the +2 regime). The
measured server **display** offset of +2 is **consistent with** the "+2-must-be-subtracted" side of the Amber and
**inconsistent with** the "treat server-local as UTC" side.

**Stated as a consistency note, NOT as a verdict on the Amber.** This record does not adjudicate the PM-owned Amber
("readers treat the server-local epoch as UTC" vs "it is +2 and must be subtracted — both cannot be correct"): no code
is changed, the Amber is **not** declared resolved, and no side is pronounced "the wrong side". Two scope limits are
kept explicit: (a) the anchor reads the Market Watch **display** clock, so it corroborates the **server-offset
premise** the subtraction relies on, not the pipeline's raw-epoch semantics directly; (b) it is taken on a terminal
whose login is not yet reconciled to #50 (see Source). The formal #50 acceptance refs (`utc_axis_anchor_ref`,
`d1_server_day_boundary_ref` + `server_day_boundary_local_min`, `native_grid_alignment_ref`) are **left for the
operator to assert** against the reconciled #50 account. This record is the supporting measurement only.

## What remains (for the operator / PM)

1. **Confirm #50's server/symbol binding** — the viewer showed a *different* account on `IS6Technologies-Live`, not #50.
   Confirm the TIM #50 account is on the trade server named exactly `IS6Technologies-Live` and trades `XAUUSD.std`, so
   the server-wide facts transfer. (If a #50-specific viewer exists, a direct #50 read would remove the transfer step.)
2. **Operator formal assertion** of the three acceptance refs, now that the supporting evidence exists:
   `d1_boundary_local_min = 0`, H4 grid `00/04/08/12/16/20` server, M15 grid `:00/:15/:30/:45`, UTC anchor `+2`.
3. **PM adjudication** of the axis Amber (not performed here).
