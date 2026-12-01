# ADR-0143 — First XAUUSD pilot binds the interval-scoped calendar by id AND digest

- **Status:** Proposed (repository-only; REVIEW PR — no merge, deployment, real market-data retrieval,
  operational signing, publication, or admission under this packet)
- **Date:** 2026-12-01
- **Builds on:** ADR-0141 (XAUUSD enablement + pilot acquisition boundary, #734), ADR-0142 (IS6FX #50 bridge
  reader, #735), ADR-0130 (pinned session calendars + out-of-band approved pin store). Additive; changes no
  signer interface, no deployment, no approved pin store.

## Context

The first XAUUSD.std M1 pilot is a bounded, historical batch over EXACTLY one window —
`[2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z)` (240 M1 minutes). Coverage must be admitted for that window
ONLY, and correctness must reduce to a single broker fact (the Nov-24 session), not the unconfirmed full-week
schedule. ADR-0141 bound the pilot to the broader **gold** calendar `is6_xauusd_std_v1` (full-week draft,
digest `65939514afd1b64ba6cd252c6969f2bdde11f01647278c91d4f081c625711888`), which is PENDING PM approval and
awaiting the IS6FX session-continuity reply.

TIM PM prepared an **interval-scoped** calendar, `is6_xauusd_std_scoped_20261124_v1`
(digest `9731aa27c4cc930b258e97c341aeb9d72428b77b0455af7026ce06249c00d852`, `validate_calendar` OK), that is in
session ONLY across the pilot window: `weekly_sessions_local = {}`, `holidays = []`,
`exceptional_sessions_local = {"2026-11-24": [["14:00","18:00"]]}`, with the same-server US-DST-tracked offset
rules (`+2` on Nov-24). Measured against `tim_session_calendar`: `expected_bar_count` over the pilot window =
**240**; same hours Nov-25 = 0; full Nov-24 day = 240 (only the scoped window). This confines correctness to
the single confirmed fact; the full-week gold schedule is not relied upon and stays PENDING/unused.

## Decision

The first XAUUSD pilot binds the **scoped** calendar throughout build, validation, and the signing-request
gate, by **id AND digest**:

1. **Artifact.** Commit `research/market_data/calendars/is6_xauusd_std_scoped_20261124_v1.json` (the PM draft,
   digest `9731aa27…`). `load_pilot_calendar()` self-checks the committed bytes against the pinned
   `PILOT_CALENDAR_ID` / `PILOT_CALENDAR_DIGEST` and fails closed on any mismatch.
2. **Pilot binding.** `tim_is6_50_xauusd_pilot.PILOT_CALENDAR_ID` becomes the scoped id (was the gold id); a new
   `PILOT_CALENDAR_DIGEST` pins the exact digest. The signing gate requires the passed calendar to be the
   scoped calendar by id AND digest, its pin to be APPROVED in the out-of-band store with a matching digest,
   AND the candidate to have passed session-release validation. Independent, fail-closed preconditions.
3. **Gold stays pending.** The pilot REFUSES any calendar other than the scoped one (`calendar_not_pilot_scoped`),
   so approving the pilot never binds or advances the gold calendar `is6_xauusd_std_v1` — its PENDING status is
   preserved. `GOLD_CALENDAR_ID` records it explicitly.
4. **Registry (additive).** `tim_instrument_registry` gains a module-level `_SCOPED_CALENDAR_IDS` map and
   `approved_calendar_ids(spec)`; `require_matching_calendar` now accepts an instrument's gold
   `required_calendar_id` OR an approved scoped calendar (XAUUSD → the Nov-24 scoped calendar), same source_id
   still required. The frozen `InstrumentSpec` (and its equality) is untouched; EURUSD and the gold path are
   byte-identical.
5. **Synthetic staging stays unsigned; operational candidate is rebuilt after approval.** `stage_coverage_evidence`
   still stages a `synthetic=True` candidate for PM coverage review while the pin is pending.
   `release_signing_request` now REFUSES a synthetic staging candidate (`candidate_is_synthetic_staging`).
   `operational_build_ready` + `build_operational_candidate` build the fresh OPERATIONAL (`synthetic=False`)
   candidate ONLY after the scoped pin is approved; the v0.4 builder still fails closed without the real
   evidence records, so the operational candidate can never be a relabelled synthetic one. The retained
   240-bar real Parquet rebuilds with `provenance = NATIVE` and full scoped coverage, reproducibly.

## Consequences

- The pilot's coverage/validation/signing are all computed against the single confirmed Nov-24 session.
- The gold full-week calendar remains a separate, PENDING decision; this PR neither approves nor binds it.
- Approval of the scoped pin and the operational build/sign remain PM/Sponsor-gated and OUT of this packet.

## Evidence / limitations (RULE 7)

Offline synthetic fixtures (no network, MT5, broker, real key, or real retrieval) prove: the scoped calendar
is pinned by id+digest (digest = `9731aa27…`, bar_count 240); wider/extended bounds are refused before any
request; mismatched passed-calendar and approved-pin digests are refused; an unapproved pin is refused; the
gold/FX calendars are refused (gold stays pending); the synthetic staging candidate is refused for signing;
the operational build is refused until approval and then fails closed without real evidence; and the retained
240 bars rebuild with NATIVE provenance and full scoped coverage. The approved operational pin store is
operator-provided out-of-band and is NOT modified here. No deployment, no real retrieval, no signing.
