# IS6FX #50 candidate session calendars (ADR-0141)

These JSON files are **candidate** pinned session calendars for the IS6FX #50 (`mt5_is6_live_50`,
`IS6Technologies-Live`) historical-M1 release path. They are the reviewable proposal for each instrument's
`required_calendar_id` declared in `tim_instrument_registry.py`.

- `is6_eurusd_std_v1.json` — EURUSD (`asset_class=fx`). Representative FX 24/5 schedule (Mon–Fri open,
  weekends closed). The **operational** EURUSD pin remains operator-provided out-of-band (the approved
  calendar pin store is not the release under inspection — see `tim_calendar_pin_store.py`); this file does
  not replace it.
- `is6_xauusd_std_v1.json` — XAUUSD (`asset_class=metal`). Same broker-server UTC-offset rules as EURUSD
  (one server), **plus a daily session break** (local 22:00–23:00) expressed as two spans per weekday. The
  break hours here are **representative and NOT yet broker-hours-evidenced**.

> **Status: CANDIDATE — not an approved operational pin.** Promotion to the approved pin store requires
> (a) IS6 `XAUUSD.std` broker trading-hours evidence (the exact daily break window and week open/close), and
> (b) PM approval of the calendar lifecycle. The PM owns that lifecycle; this PR does not advance it. The
> UTC-offset magnitude (EET/EEST +2/+3) matches the pinned EURUSD timezone evidence and the measured Live-#50
> winter offset; the **session hours** are the part awaiting evidence.

All `offset_seconds` values live here in JSON (never in `research/market_data/*.py`), so the dated offsets are
configuration, not hard-coded constants.
