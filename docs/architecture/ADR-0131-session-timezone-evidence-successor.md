# ADR-0131 — Session timezone-evidence successor (TIM v0.4)

- **Status:** Proposed (repository-only; no real-data signing, NAS publication, or host change under this packet)
- **Date:** 2026-11-28
- **Supersedes / relates to:** ADR-0130 (session-aware market-data releases). Additive over the v0.3 contract
  (ADR-0073/0076). Does not change the signer interface (ADR-0124) or the producer-signs / TIM-verifies
  boundary (ADR-0070).

## Context

ADR-0130 closed the quality_report and gap_report roles for a real, weekend-gapped slice. The IS6FX #50 pilot
then surfaced a second structural limitation, in the **ninth** evidence role.

`timezone_evidence_v0_3` names exactly one **real IANA zone** (a VERIFIED status requires
`zoneinfo` to resolve `source_timezone`). The IS6 server clock is verified from the real bars to use the
**EET/EEST offset magnitude (+2/+3)** on **US-DST transition timing** (the change lands on the first Sunday of
November, 1 Nov 2026, not the EU date of 25 Oct). No IANA zone has that combination:

- EU-DST zones (`Europe/Athens`, `Asia/Beirut`, `Asia/Nicosia`, `Asia/Gaza`, fixed `Etc/GMT-2`) are a constant
  `+2` across the window (they switched on 25 Oct);
- `Africa/Cairo` is `+3/+2/+2` (it switches on 29 Oct, not 1 Nov);
- `America/New_York` has US-DST timing but the wrong magnitude (`-4/-5`);
- `Etc/GMT-3` is a constant `+3`.

A release window spanning the 1 Nov change therefore has **no truthful single-zone record**. The authoritative
offset already lives correctly in the v0.4 **approved calendar's `utc_offset_rules`**; the v0.3 timezone role
could not restate it. This is architectural, not operational.

## Decision

Introduce a **v0.4 session timezone-evidence successor**, additive over v0.3. v0.3 releases
(`contract_version == "0.3"`) keep the frozen single-IANA-zone validator; v0.4 releases
(`contract_version == "0.4"`) carry the successor in the same `timezone_evidence` role file (`timezone.json`):

1. **Explicit dated UTC offsets** (`validate_session_timezone_evidence_v2`,
   `research/market_data/tim_contracts_v0_4.py`). The record represents the source timezone as a list of
   `{effective_from_utc, offset_seconds, label}` rules — the **same shape the pinned calendar uses** — plus the
   bound `calendar_id` / `calendar_digest`, the release interval, a `dst_authority` label, and a VERIFIED
   status. The validator asserts **complete, unambiguous coverage**: rules strictly increase by effective
   instant (no overlap / no conflicting offset for one instant), adjacent rules must change the offset (no
   redundant rule), and the first rule must take effect at or before the range start (no uncovered period).
2. **Consumer binds it to the approved calendar** (`validate_session_timezone_against_calendar`, enforced in
   `tim_session_consumer.py`). The evidence's offset rules **must equal the approved calendar's rules** — so a
   **wrong transition date** or conflicting offset is rejected (`timezone_not_approved`) — its calendar/source
   binding must match the approved pin, and it must cover the release interval. A v0.3 IANA placeholder fails
   the v2 validator (`timezone_evidence_invalid`). The calendar is the authority; the evidence restates it.
3. **Real-data builder accepts verified evidence directly and fails closed**
   (`tools/tim_session_release_builder.py`). `build_session_release[_from_parquet]` now accept `broker`,
   `timezone_ev`, `mapping`, `watermark` (as well as `eligibility`, `licensing`). A production
   (`synthetic=False`) build **requires** every real record and raises `BuilderError` if one is missing;
   fixtures are only the synthetic/CI fallback. `session_timezone_evidence_from_calendar` derives the successor
   from the bound calendar. A cross-record check binds all nine roles to one release identity (source id,
   symbol, Parquet sha, range end, calendar digest, broker/eligibility server identity); this also corrected a
   pre-existing mapping fixture mismatch (`broker_native_symbol` `EURUSD` → `EURUSD.std`, to match the
   manifest).

The signer interface (request fields / v3 envelope) and the v0.3 contract are unchanged.

## Consequences

- The ninth evidence role can now be represented truthfully for a US-DST-tracked EET-offset broker across an
  offset change; a complete v0.4 release with **no fixture evidence** becomes buildable.
- A release cannot launder its timezone by naming a convenient IANA zone or shifting the transition date: the
  consumer rejects anything that does not match the approved calendar.
- v0.3 releases are unaffected (frozen path). CI proves the full build → sign → assemble → publish → validate
  path for a release spanning an offset change, plus wrong-transition, conflicting-calendar, placeholder, and
  production fail-closed rejection, with a disposable key and synthetic data only.
- Not in scope: operational signing, NAS publication, forward-test fitting. Account #50 live monitoring is
  unchanged.
