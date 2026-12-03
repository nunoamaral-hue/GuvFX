# TIM HTF-pullback study — approved gold-history requirements (planning)

- **Ticket:** GFX-TIM-STRATEGY-LAB-HTF-PULLBACK (follow-up)
- **Builds on:** ADR-0144 (the frozen XAUUSD HTF-pullback / 15-minute-confirmation study). Git is
  authoritative for the constants quoted here; they are read from
  `backend/backtests/htf_pullback_study.py` (`HtfPullbackSpec`).
- **Status:** planning document. No data is acquired, no scheduler/trade is started, and the EURUSD
  forward window `[2026-11-30, 2026-12-19)` remains sealed (a different instrument; quoted only to keep
  the discipline explicit). Lifecycle status is PM-owned.

This document states **what approved XAUUSD gold history the study needs before it can return anything
other than `insufficient_evidence`**, how large an untouched test must be for a *useful* (powered)
verdict rather than merely an *admissible* one, the warm-up and tail history, the chronological
development/holdout split, the calendar and cost assumptions, and how the existing approved 240-minute
release may be used for a pipeline check.

## 1. The frozen gates are an admissibility FLOOR, not sufficiency

The study (ADR-0144) refuses to render a verdict unless **all** of the following hold
(`HtfPullbackSpec`): `min_opportunities = 30`, `min_trades = 20` (each variant), `min_sessions = 10`.
Only then can it move off `insufficient_evidence`. These are a **floor for admissibility** — below them
no claim is even considered. They are **not** a sample size that makes a verdict trustworthy.

A *useful* verdict must distinguish the promotion margin `edge_margin_R = 0.10R` (the per-opportunity
edge of variant B over variant A) from zero with real statistical power. Because A and B are evaluated on
the **same** opportunities, the test is paired: the relevant quantity is `σ_d`, the standard deviation of
the per-opportunity R *difference* `R_B − R_A`. For a one-sided paired z-test at α = 0.05:

```
n ≈ (z_{1-α} + z_{1-β})^2 · σ_d^2 / Δ^2 ,   Δ = 0.10R
```

| σ_d (R) of the paired difference | n for 80% power | n for 90% power |
| --- | --- | --- |
| 0.30 | 56 | 78 |
| 0.50 | 155 | 215 |
| 0.70 | 304 | 420 |
| 1.00 | 619 | 857 |

`σ_d` is **not yet measured** (no eligible history), so these are illustrative. The paired difference is
often zero (when B's 15-minute entry lands at the same bar as A's next-4H entry) and is dominated by the
subset of opportunities where B sidesteps or re-prices a trade — a low-but-heavy-tailed distribution, so
a mid-range `σ_d ≈ 0.5–0.7R` is the prudent planning assumption.

> **Planning conclusion.** A credible, *powered* verdict needs on the order of **150–300 independent
> in-trend 4-hour pullback opportunities**, not 30. The 30-opportunity gate only keeps unpowered noise
> from being reported as a result. Any run that clears the floor but is far below the powered range must
> still be reported with its uncertainty band and an explicit "underpowered" note.

## 2. Independent 4-hour setups → session-days → calendar span

"Independent" here means setups that do not share overlapping trades or reused exit windows (the study's
dispositions already separate `taken / expired / missed / invalidated / unresolved`; count only the
decidable ones). The number of **session-days** of history needed is `n_opportunities / r`, where `r` is
the observed setup rate per in-session day. `r` is unmeasured; the study's own `coverage_report` reports
it from whatever data it is given (fixtures reported `r = 1.0`, which is not representative).

| assumed rate r (setups / in-session day) | session-days for 30 (floor) | session-days for 150 (powered, low) | session-days for 300 (powered, mid) |
| --- | --- | --- | --- |
| 1.00 (optimistic) | 30 | 150 | 300 |
| 0.50 | 60 | 300 | 600 |
| 0.25 (selective trend + 2-bar pullback) | 120 | 600 | 1200 |

At ~21 in-session days per month (the study's own constant): the packet's **30 session-days is the gate
floor and only at r ≈ 1.0** (≈ 1.43 months — matches the study's `coverage_report`). A powered verdict is
realistically **~7 months (optimistic) to ~2–4 years (selective)** of eligible XAUUSD gold history. The
true rate must be *measured* on a first tranche of approved history before the span is fixed; treat 30
session-days strictly as the planning floor, not the target.

## 3. Warm-up and tail history (point-in-time correctness)

Because replay reads only candles complete at the decision time, the eligible body must be padded:

- **Warm-up before the window (trend context + retracement guard):** `trend_lookback_days = 1` compares
  the last two *completed* daily closes, and the retracement guard references the last *completed* daily
  open ⇒ **≥ 2 completed D1 candles** before the first decision day. The 4-hour pullback run needs
  `pullback_len = 2` ⇒ **≥ 2 completed H4 candles** before the first eligible setup bar. Provide a few
  extra of each for safety.
- **15-minute coverage for variant B:** from each setup bar, up to `trigger_window_bars_15m = 16`
  *in-session* 15-minute candles must be present to find (or correctly fail to find) the confirmation
  trigger.
- **Tail / cool-down after the last setup:** `max_hold_bars = 6` ⇒ **≥ 6 completed H4 candles** (plus the
  trade's up-to-16 M15 candles) must exist *after* the last eligible setup's entry, or the trade returns
  `unresolved` and is not counted — which silently shrinks the sample. Reserve this tail explicitly.

All three timeframes (D1, H4, M15) must be present and mutually consistent across the whole padded span;
a gap in any one timeframe at a decision point removes that opportunity.

## 4. Chronological development / holdout split

The spec is already **frozen** (constants pinned, digest-stable) before any real data, so there is no
in-sample fitting to protect against *by construction*. The discipline (research.md: validate
chronologically, no tuning on the test window) still governs any **sensitivity** work:

- Split the eligible history **chronologically**, earliest-first. Recommended: **development = earliest
  ~40%** (coverage/throughput checks, measuring `r` and `σ_d`, any cost-sensitivity exploration) and an
  **untouched holdout = latest ~60%** that produces the reported verdict.
- **No tuning on the holdout.** The frozen constants are never adjusted using holdout outcomes; if a
  sensitivity sweep is ever run, it is confined to the development segment and its results never feed back
  into the spec. If the spec is ever changed, the holdout is burned and a fresh one is required.
- No shuffling that breaks time order; no survivorship/look-ahead (guaranteed in code by the point-in-time
  visibility rule, but the *data supply* must also be point-in-time: each candle carries its own
  observed/ingested time per data.md).

## 5. Gold calendar and cost assumptions

- **Calendar:** `is6_xauusd_std_v1` (Athens tz; Mon–Fri local sessions; winter UTC+2 / summer UTC+3; first
  offset rule effective 2025-10-26). Session membership gates **both** setup bars and the variant-B
  15-minute trigger window; out-of-session, holiday, and exceptional-session bars are excluded. "Completed
  daily" means a daily candle closed on the gold session day. The eligible history must be tagged with
  this calendar so the replay and the supply agree.
- **Costs are SIMULATED and labelled as such.** `spread_price = 0.30` price units, charged as a **full
  round-trip half-spread**, headline at `spread_scale = 1.0`, with the study re-running itself at
  **0.5× / 1.0× / 2.0×** for sensitivity. Results carry `fill_source = "simulated_from_candles"` and
  `spread_is_simulated = True`. These are **not** observed broker costs. Observed-cost verification is a
  **future dependency** on Part 21's historical bid/ask tick stack (#729–#732, ADR-0140); note that
  `bid_ask_quote` is not yet signable/NAS-admitted and no agent-readable gold tick route exists in the
  research environment today (Part 21 blockers).

## 6. Using the approved 240-minute release for a pipeline check only

The approved 240-minute (4-hour) XAUUSD release may be used for a **pipeline/plumbing check** *if and only
if the approved research runner can read it in the research environment*: load it → feed the point-in-time
replay → confirm the verdict machinery runs end-to-end and is digest-stable. It does **not** constitute
verdict evidence, for two reasons:

1. It is a **single timeframe** (240-min = H4). The study requires **D1 + H4 + M15 together**; with only
   H4 there is no trend-context daily series and no 15-minute trigger series, so variant B cannot be
   evaluated and the daily trend/retracement guard cannot be computed.
2. It is not an untouched, multi-session, point-in-time D1+H4+M15 gold history of the coverage in §1–§3.

So the 240-minute release proves *the plumbing*, not *an edge*. The verdict remains
`insufficient_evidence` until eligible D1+H4+M15 gold history of the stated coverage exists.

## 7. Remaining data dependency (summary for Programme Control)

The study cannot move off `insufficient_evidence` until the research environment holds **approved,
point-in-time, immutable XAUUSD gold history on all three timeframes (D1 + H4 + M15)**, session-tagged by
`is6_xauusd_std_v1`, comprising:

- **warm-up:** ≥ 2 completed D1 and ≥ 2 completed H4 before the window start;
- **body:** enough in-session days to clear the admissibility floor (≥ 30 opportunities / ≥ 20 trades per
  variant / ≥ 10 sessions) **and**, for a powered verdict, ~150–300 independent in-trend 2-bar-pullback
  opportunities (span depends on the measured setup rate `r` — measure it on a first tranche before fixing
  the span);
- **tail:** ≥ 6 completed H4 (plus up to 16 M15 per open trade) after the last eligible setup.

Today `GUVFX_DATA_ROOT` is unset in the research environment, so the real-data path fails closed and only
fixtures are available. The approved 240-minute release is a pipeline check only (§6). No acquisition is
started by this document.
