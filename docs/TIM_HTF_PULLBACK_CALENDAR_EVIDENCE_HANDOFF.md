# TIM HTF-pullback — read-only operator handoff: gold-calendar evidence still needed

**Status:** READ-ONLY evidence request. Nothing here authorises a change, a pin approval, a
retrieval job, scheduling, trading, or any dealing-desk contact. The broader `is6_xauusd_std_v1`
gold-calendar pin stays **PENDING** until the three facts below are verified from existing approved
MT5 records or terminal evidence. (GuvFX-TIM Part 28, ADR-0147.)

**Audience:** operator with read access to the already-authorised IS6FX Live **#50** terminal /
the existing approved MT5 records. **Do not contact the dealing desk.** Prefer evidence that already
exists (an MT5 symbol-specification screen, a specification export, a historical server-time record)
over anything that would require a new acquisition.

**Value-blind:** report hours, offsets, dates and session flags only. Do **not** paste account
numbers, credentials, tokens, or prices.

---

## Why this is needed (the one discrepancy to resolve)

The candidate gold calendar and the verified IS6 #50 server clock agree on the **offset value**
(both +2 in late November) but **disagree on when the autumn transition happens**:

| Calendar | Timezone model | Autumn fall-back to +2 (winter) |
|---|---|---|
| Candidate `is6_xauusd_std_v1` | Europe/Athens (**EU-DST**) | **2026-10-25T01:00Z** (last Sun Oct) |
| Verified IS6 #50 (from `is6_eurusd_std_v1`, confirmed US-DST) | US-DST | **2026-11-01T06:00Z** (first Sun Nov) |

So there is a **discrepancy band `[2026-10-25T01:00Z, 2026-11-01T06:00Z)`** in which the candidate
gold calendar says **+2** while the IS6 #50 clock is still **+3**. Consequences for the first study:

- **Pilot entries are unaffected.** The admissible study interval `[2026-11-02T00:00Z,
  2026-11-28T00:00Z)` lies entirely **after** both transitions, so every in-window 4H/15M bar is at
  **+2** under either model. The in-window gate (ADR-0147) and the pilot window do not depend on the
  discrepancy.
- **The warm-up is affected.** The first in-window setups read warm-up daily/4H candles from the
  **last session-days of October** — notably **Thu 2026-10-29 and Fri 2026-10-30**, which fall
  **inside** the discrepancy band. Which server-day a warm-up bar maps to, and whether its open is
  in session, depends on whether the true offset on those dates is **+2** (EU model) or **+3** (US
  model). This must be pinned before the warm-up candles can be aligned.

The candidate gold calendar also currently declares **no holidays and no exceptional sessions**,
which cannot be right across **US Thanksgiving (Thu 2026-11-26)** — an in-window date.

---

## The three facts to verify (smallest read-only check for each)

### 1. Actual `XAUUSD.std` trading hours and the daily break
- **Retrieve:** on the #50 terminal, the **Symbol Specification** for `XAUUSD.std` (Market Watch →
  Symbols → `XAUUSD.std` → Specification), or an existing specification export — the **trading
  session schedule** (per weekday open/close) and the **daily maintenance break**.
- **Report:** each weekday's session open/close and the daily break, stated in **server time**, and
  whether gold's weekly open is Sunday evening (server) or Monday.
- **Why:** the candidate encodes a daily break at local **22:00–23:00** (observed as the UTC 20:00
  4H bar being out of session at +2) and Mon–Fri sessions. Confirm the real break and weekly open
  against the terminal rather than the assumption.

### 2. The 26–27 November 2026 holiday / half-day exceptions
- **Retrieve:** the #50 terminal's session schedule / any broker calendar notice already on record
  for **Thu 2026-11-26** and **Fri 2026-11-27** for `XAUUSD.std`.
- **Report:** for each of the two dates — fully closed, a shortened (half-day) session with its
  exact server open/close, or a normal session.
- **Why:** the candidate has `holidays: []` and `exceptional_sessions_local: {}`. US Thanksgiving is
  in-window; a missing holiday/half-day would otherwise be counted as in-session coverage and could
  create a spurious in-window opportunity or mislabel an unexplained gap.

### 3. Historical server time + candle alignment for the warm-up dates
- **Retrieve:** from existing #50 history/terminal evidence, the **server-time UTC offset actually
  in force on 2026-10-29 and 2026-10-30** (and, if cheap, across `[2026-10-25, 2026-11-01)`), e.g.
  the server timestamp of a known bar versus its UTC instant, or the terminal's server-time display
  against UTC.
- **Report:** the offset (+2 or +3) on **Thu 2026-10-29** and **Fri 2026-10-30**, and confirmation
  of which UTC instants the D1 (00:00 server-day boundary), H4 and M15 bars open at on those dates.
- **Why:** this resolves EU-DST vs US-DST directly for the warm-up window. If #50 is +3 on those
  dates (US model), the candidate's +2 is wrong there and the warm-up alignment / the calendar's
  `utc_offset_rules` autumn transition must be corrected before a real run.

---

## What happens with each answer

- **If #50 is confirmed US-DST (+3 until 2026-11-01T06:00Z):** the candidate `is6_xauusd_std_v1`
  autumn transition is wrong and must be corrected to the US fall-back before approval; the pilot
  window entries are still correct (+2), but the warm-up dates re-map. The scoped one-day
  `is6_xauusd_std_scoped_20261124_v1` (US-DST) is the precedent.
- **If #50 is genuinely EU-DST for gold:** the candidate stands as-is for offsets, but items 1–2
  (break + Thanksgiving exceptions) may still require edits.
- **Either way:** the 26–27 Nov exceptions (item 2) and the real break (item 1) are folded into the
  calendar before the pin is proposed for approval.

Once these are verified, the corrected calendar is the input to the existing signing/admission
workflow and the offline fixture writer (`research.market_data.tim_htf_fixture_writer`, ADR-0147),
which binds the calendar digest and stages the D1/H4/M15 fixtures. **Approval of the pin, admission
of the releases, signing and NAS publication remain human/PM-gated and are out of scope here.**

## Explicitly NOT requested
- No dealing-desk contact; no new tick/bar acquisition; no live read beyond the already-authorised
  #50 read surface; no scheduling, trading, or evaluator run; the EURUSD forward window stays sealed.
