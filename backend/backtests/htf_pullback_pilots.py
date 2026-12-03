"""Named HTF-pullback PILOT specifications (GuvFX-TIM, Part 36).

A *pilot* is a SEPARATE, named study specification that reuses the frozen
:class:`~backtests.htf_pullback_study.HtfPullbackSpec` core UNCHANGED and overrides
ONLY ``{calendar_id, date_from, date_to}``. It is a pure window + calendar variant,
NOT a re-parameterisation of the strategy: every setup / trigger / risk / verdict knob
is inherited verbatim from the frozen study, so a pilot can never silently alter the
frozen study's behaviour or its stored digests (the evaluator is a pure function and each
run persists its own immutable, owner-scoped record).

This module is ADDITIVE and governance-bounded:
  * It defines a WHITELIST of named specs. :func:`resolve_spec` maps a name to a spec and
    fails closed on anything else — it NEVER builds an arbitrary spec from free-form input,
    so the governed CLI exposes only reviewed, named windows (not open date/calendar knobs).
  * The pilot calendar it names is a CANDIDATE. It is NOT approved here: a pilot run still
    fails closed until that calendar is added as an APPROVED pin to the out-of-band pin
    store (PM/Sponsor-owned) and the native XAUUSD releases are admitted. Nothing in this
    module approves a calendar, retrieves data, signs, publishes, or deploys.

The first pilot is the Sponsor-approved window ``[2026-11-04, 2026-11-24)`` (Part 36): its
warm-up (2 binding daily candles: 2026-11-02 Mon + 2026-11-03 Tue) begins AFTER the
2026-11-01T06:00Z clock change, so it lives wholly in the stable UTC+2 regime, and its
<=6-H4 exit tail ends before 2026-11-26 — so the pilot depends on neither the
corroborated-only October +3 offset nor the holiday-degraded Thanksgiving sessions.
"""
from __future__ import annotations

from backtests.htf_pullback_study import HtfPullbackSpec

# The frozen study is the default; a caller selects it with this name (or None).
FROZEN_SPEC_NAME = "frozen"

# ---------------------------------------------------------------------------
# Pilot 1 — Sponsor-approved XAUUSD window [2026-11-04, 2026-11-24) (Part 36).
# ---------------------------------------------------------------------------
PILOT_XAUUSD_2026_11_NAME = "xauusd-pilot-2026-11-04-24"
PILOT_XAUUSD_2026_11_CALENDAR_ID = "is6_xauusd_std_pilot_20261104_20261124_v1"

# CANDIDATE scoped pilot calendar (UNAPPROVED). Offset model reused verbatim from the
# approved is6_eurusd_std_v1 pin (the evidenced IS6 #50 server clock; a server property,
# symbol-independent): for this pilot window only the +2 rule is ever in force; the +3 Oct
# rule is present-but-inert (never queried). Sessions use the trade-session LOWER-bound
# convention of the approved EURUSD pin (lower bound = the trade open, past the quote open):
# local 01:05-23:55 (server = UTC+2). Mon-Thu match the first-hand Part-34 XAUUSD.std reading
# (quote 01:00-24:00 / trade 01:05-23:55). The FRIDAY close is set to 23:55 from that same
# Part-34 reading; it is NOT independently evidenced in Git and does NOT mirror the EURUSD
# pin's trimmed Friday (23:50). It is immaterial to detection -- no H4/M15 grid bar opens in
# the 23:50-23:55 gap (see tests_htf_pullback_boundary) -- but it MUST be reconfirmed
# first-hand before pin approval (if the true Friday trade close is 23:50, re-pin with a new
# digest). holidays []: the pilot ends before 2026-11-26, so Thanksgiving is never queried
# and needs no (unverifiable) early-close entry.
#
# Governance: this dict is a candidate for PM/Sponsor approval. It is NOT written to the
# out-of-band approved pin store by any code here. Its content-addressed digest is pinned in
# PILOT_XAUUSD_2026_11_CALENDAR_DIGEST so the decision record and the code cannot drift.
PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE = {
    "calendar_id": PILOT_XAUUSD_2026_11_CALENDAR_ID,
    "source_id": "mt5_is6_live_50",
    "iana_timezone": "IS6-server US-DST-tracked (EEST+3 / EET+2)",
    "schema_version": "1.0",
    "timeframe_seconds": 60,
    "utc_offset_rules": [
        {"effective_from_utc": "2026-10-01T00:00:00Z", "label": "US-summer +3 (EDT)", "offset_seconds": 10800},
        {"effective_from_utc": "2026-11-01T06:00:00Z", "label": "US-winter +2 (EST; first Sun Nov)", "offset_seconds": 7200},
    ],
    "weekly_sessions_local": {
        "1": [["01:05", "23:55"]],
        "2": [["01:05", "23:55"]],
        "3": [["01:05", "23:55"]],
        "4": [["01:05", "23:55"]],
        "5": [["01:05", "23:55"]],
    },
    "holidays": [],
    "exceptional_sessions_local": {},
}
# sha256 of research.market_data.tim_session_calendar.canonical_bytes(...) over the candidate
# above. Pinned so a byte-level change to the candidate is caught by the digest test.
PILOT_XAUUSD_2026_11_CALENDAR_DIGEST = (
    "e04bb1d7ef622ab8ef4b46fa172cbb1eec18fadb74189f5d54fe7784f7926e7a"
)

PILOT_XAUUSD_2026_11_SPEC = HtfPullbackSpec(
    calendar_id=PILOT_XAUUSD_2026_11_CALENDAR_ID,
    date_from="2026-11-04",
    date_to="2026-11-24",
)

# Whitelist: pilot NAME -> frozen+window-only spec. The frozen study is NOT in this map; it is
# the default (None), so a caller cannot accidentally request a re-parameterised "frozen".
_NAMED_SPECS: dict[str, HtfPullbackSpec] = {
    PILOT_XAUUSD_2026_11_NAME: PILOT_XAUUSD_2026_11_SPEC,
}


class UnknownPilotSpec(KeyError):
    """A requested spec name is not a whitelisted pilot (fail-closed)."""


def spec_names() -> tuple[str, ...]:
    """The selectable spec names: the default frozen study plus every whitelisted pilot."""
    return (FROZEN_SPEC_NAME, *_NAMED_SPECS)


def resolve_spec(name: str | None) -> HtfPullbackSpec | None:
    """Resolve a whitelisted spec NAME to an :class:`HtfPullbackSpec`.

    Returns ``None`` for the default frozen study (name ``None``/``""``/``"frozen"``) — the
    dataset runner then builds the default ``HtfPullbackSpec()``. Any other name must be a
    whitelisted pilot, else :class:`UnknownPilotSpec` (fail-closed). This never constructs a
    spec from free-form date/calendar input.
    """
    if name is None or name == "" or name == FROZEN_SPEC_NAME:
        return None
    try:
        return _NAMED_SPECS[name]
    except KeyError:
        raise UnknownPilotSpec(name) from None
