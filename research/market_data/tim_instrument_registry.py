"""GuvFX-TIM approved-instrument registry (ADR-0141). ADDITIVE over the v0.4 session-aware release path.

THE authority for which instruments the IS6FX #50 historical-M1 path may acquire, build, and release. Each
approved instrument pins its canonical + broker-native symbol, asset class, canonical file stem, currency
precision, and the id of the pinned session calendar it REQUIRES. Anything not listed fails closed.

  * ``EURUSD`` is the pre-existing default (behaviour-preserving — identical identity/precision to the
    hard-coded EURUSD the v0.4 builder shipped).
  * ``XAUUSD`` (gold) is added here: broker-native ``XAUUSD.std``, ``asset_class="metal"``, bound to the
    gold session calendar ``is6_xauusd_std_v1`` (which carries a daily session break).

Value-blind and dependency-light (stdlib + the sibling calendar module for the candidate-pin helper only).
This module carries NO timezone offsets — the dated UTC-offset rules live in the pinned session calendars
(JSON under ``calendars/``), never here. The identity fields below are identifiers/labels (a server label,
a non-credential account scope); a login, password, token or account number is never recorded or accepted.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

# Mirror of research.market_data.tim_contracts.CANONICAL_SYMBOL_RE / ASSET_CLASSES, duplicated so this module
# stays importable without the heavier contracts module. They MUST agree with the contracts (asserted in
# tests). canonical_symbol: starts alnum, then 3..32 of [A-Z0-9._-]; asset_class: one of the approved set.
CANONICAL_SYMBOL_RE = re.compile(r"^[A-Z0-9][A-Z0-9._-]{2,31}$")
ASSET_CLASSES = ("fx", "metal", "index", "commodity", "crypto", "equity")

# IS6FX #50 live source identity (identifiers/labels — never a credential). Shared by every instrument that
# the engine reads from this one source/account/server.
SOURCE_ID = "mt5_is6_live_50"
SERVER_IDENTITY = "IS6Technologies-Live"
ACCOUNT_SCOPE = "guvfx_account_50"
ACCOUNT_REFERENCE = "guvfx_account_50"
BROKER_ID = "is6fx"
LIMITATION = "internal_research_only"

_CALENDAR_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calendars")


class InstrumentError(Exception):
    """Base for instrument-registry failures. Fail-closed: the registry never yields a silent approval."""


class UnapprovedInstrumentError(InstrumentError):
    """A requested instrument/broker symbol is not in the approved registry. It must never be acquired,
    built, or released. Fail closed."""


class IdentityBindingError(InstrumentError):
    """A live-account identity probe does not match the pinned instrument identity (wrong source, account,
    server, or symbol; not connected; symbol absent; not a live account). Fail closed, value-blind."""


class CalendarMismatchError(InstrumentError):
    """A pinned session calendar does not match the instrument that REQUIRES it. Fail closed."""


@dataclass(frozen=True)
class InstrumentSpec:
    """One approved instrument. Frozen; every field is an identifier/label, never a credential or a price."""
    canonical_symbol: str
    broker_native_symbol: str
    asset_class: str
    file_stem: str
    base_currency: str
    quote_currency: str
    price_precision: int
    volume_precision: int
    required_calendar_id: str
    source_id: str = SOURCE_ID
    server_identity: str = SERVER_IDENTITY
    account_scope: str = ACCOUNT_SCOPE
    account_reference: str = ACCOUNT_REFERENCE
    broker_id: str = BROKER_ID
    timeframe: str = "M1"
    representation: str = "bid_ohlc"
    price_basis: str = "bid"
    limitation: str = LIMITATION

    def __post_init__(self):
        if not CANONICAL_SYMBOL_RE.match(self.canonical_symbol):
            raise InstrumentError("instrument: bad canonical_symbol %r" % (self.canonical_symbol,))
        if not (isinstance(self.broker_native_symbol, str) and 0 < len(self.broker_native_symbol) <= 64):
            raise InstrumentError("instrument: bad broker_native_symbol")
        if self.asset_class not in ASSET_CLASSES:
            raise InstrumentError("instrument: asset_class must be one of %r" % (ASSET_CLASSES,))
        if not re.match(r"^[a-z0-9][a-z0-9_]{1,31}$", self.file_stem):
            raise InstrumentError("instrument: bad file_stem %r" % (self.file_stem,))
        for cur in (self.base_currency, self.quote_currency):
            if not re.match(r"^[A-Z]{3}$", cur):
                raise InstrumentError("instrument: currency must be a 3-letter code (%r)" % (cur,))
        for p in (self.price_precision, self.volume_precision):
            if not (isinstance(p, int) and not isinstance(p, bool) and 0 <= p <= 12):
                raise InstrumentError("instrument: precision must be an int in [0,12]")
        if not (isinstance(self.required_calendar_id, str) and 0 < len(self.required_calendar_id) <= 128):
            raise InstrumentError("instrument: bad required_calendar_id")
        if self.timeframe != "M1" or self.representation != "bid_ohlc" or self.price_basis != "bid":
            raise InstrumentError("instrument: only M1 bid_ohlc/bid is supported")


# ---- the approved registry (the single authority) ----------------------------------------------------
EURUSD = InstrumentSpec(
    canonical_symbol="EURUSD", broker_native_symbol="EURUSD.std", asset_class="fx", file_stem="eurusd_m1",
    base_currency="EUR", quote_currency="USD", price_precision=5, volume_precision=2,
    required_calendar_id="is6_eurusd_std_v1")

XAUUSD = InstrumentSpec(
    canonical_symbol="XAUUSD", broker_native_symbol="XAUUSD.std", asset_class="metal", file_stem="xauusd_m1",
    base_currency="XAU", quote_currency="USD", price_precision=2, volume_precision=2,
    required_calendar_id="is6_xauusd_std_v1")

APPROVED_INSTRUMENTS = {s.canonical_symbol: s for s in (EURUSD, XAUUSD)}
_BY_BROKER_NATIVE = {s.broker_native_symbol: s for s in APPROVED_INSTRUMENTS.values()}
DEFAULT_INSTRUMENT = EURUSD


def resolve_instrument(instrument) -> InstrumentSpec:
    """Resolve an InstrumentSpec from an approved canonical symbol (str) or an InstrumentSpec. An unapproved
    symbol fails closed. ``None`` is NOT accepted here (callers choose the default explicitly)."""
    if isinstance(instrument, InstrumentSpec):
        approved = APPROVED_INSTRUMENTS.get(instrument.canonical_symbol)
        if approved is None or approved != instrument:
            raise UnapprovedInstrumentError("instrument %r is not an approved registry entry"
                                            % (instrument.canonical_symbol,))
        return approved
    if isinstance(instrument, str):
        spec = APPROVED_INSTRUMENTS.get(instrument)
        if spec is None:
            raise UnapprovedInstrumentError("instrument %r is not approved" % (instrument,))
        return spec
    raise UnapprovedInstrumentError("instrument must be an approved canonical symbol or InstrumentSpec")


def resolve_by_broker_native(broker_native_symbol: str) -> InstrumentSpec:
    """Resolve by the broker-native symbol (e.g. ``XAUUSD.std``). Fail closed on anything unapproved."""
    spec = _BY_BROKER_NATIVE.get(broker_native_symbol)
    if spec is None:
        raise UnapprovedInstrumentError("broker-native symbol %r is not approved" % (broker_native_symbol,))
    return spec


# Approved, PM-reviewed interval-SCOPED session calendars that an instrument's pilot may bind IN ADDITION to
# its gold (full-week) calendar (ADR-0143). A scoped calendar restricts the schedule to a single historical
# window (e.g. the first XAUUSD pilot batch over [2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z)); the gold
# calendar stays the canonical full-session authority and is NOT affected. Fail-closed: a calendar id absent
# from both the gold id and this set is refused. Keyed by canonical symbol; same source_id still required.
_SCOPED_CALENDAR_IDS = {
    "XAUUSD": ("is6_xauusd_std_scoped_20261124_v1",),
}


def approved_calendar_ids(spec: InstrumentSpec) -> tuple:
    """The calendar ids this instrument may bind: its gold ``required_calendar_id`` plus any approved scoped
    calendars (ADR-0143). The gold id is always first."""
    return (spec.required_calendar_id,) + tuple(_SCOPED_CALENDAR_IDS.get(spec.canonical_symbol, ()))


def require_matching_calendar(spec: InstrumentSpec, calendar: dict) -> None:
    """A pinned session calendar MUST be one this instrument may bind — its gold ``required_calendar_id`` or an
    approved interval-scoped calendar (ADR-0143) — and MUST be pinned to the same source. A mismatch fails
    closed (an XAUUSD build cannot borrow the EURUSD/FX calendar, and vice versa)."""
    cal_id = calendar.get("calendar_id") if isinstance(calendar, dict) else None
    allowed = approved_calendar_ids(spec)
    if cal_id not in allowed:
        raise CalendarMismatchError("calendar %r does not match instrument %s (requires %r or an approved scoped calendar)"
                                    % (cal_id, spec.canonical_symbol, spec.required_calendar_id))
    if calendar.get("source_id") != spec.source_id:
        raise CalendarMismatchError("calendar source_id does not match instrument %s" % (spec.canonical_symbol,))


# Identity-probe fields the pinned instrument binds (the live-account health gate). These are labels only;
# a login/password/token/account_number must never appear in a probe and is not read here.
_IDENTITY_FIELDS = ("source_id", "account_scope", "server_identity", "broker_native_symbol", "canonical_symbol")


def verify_identity_probe(probe: dict, spec: InstrumentSpec, *, phase: str = "read") -> None:
    """Verify a live-account identity/health probe against the pinned instrument identity. Fail-closed and
    value-blind: raises IdentityBindingError naming the FIELD (never a value) on any mismatch. Mirrors the
    IS6 #50 acquisition engine's binding so the engine can delegate here. ``trade_mode``, when the probe
    carries it (e.g. a bridge account snapshot), MUST be 2 (REAL/LIVE)."""
    if not isinstance(probe, dict):
        raise IdentityBindingError("identity probe (%s): not an object" % (phase,))
    for f in _IDENTITY_FIELDS:
        if probe.get(f) != getattr(spec, f):
            raise IdentityBindingError("identity probe (%s): %s does not match the pinned instrument" % (phase, f))
    if probe.get("connected") is not True:
        raise IdentityBindingError("identity probe (%s): account not connected" % (phase,))
    if probe.get("symbol_present") is not True:
        raise IdentityBindingError("identity probe (%s): broker symbol not present" % (phase,))
    if "trade_mode" in probe and probe.get("trade_mode") != 2:
        raise IdentityBindingError("identity probe (%s): account is not a REAL/LIVE account" % (phase,))


def instrument_mapping_evidence(spec: InstrumentSpec, *, source_id: str, limitations) -> dict:
    """A VERIFIED ``source_instrument_mapping_v1`` for this instrument (broker-native -> canonical identity).
    Shape matches research.market_data.tim_contracts.MAPPING_FIELDS; used as the synthetic fallback when a
    real mapping record is not supplied (production builds require the real record)."""
    return {"schema_version": "1.0", "source_id": source_id, "broker_native_symbol": spec.broker_native_symbol,
            "canonical_symbol": spec.canonical_symbol, "asset_class": spec.asset_class,
            "price_precision": spec.price_precision, "volume_precision": spec.volume_precision,
            "mapping_status": "VERIFIED", "ambiguity_reason": None, "limitations": list(limitations)}


def watermark_evidence(spec: InstrumentSpec, *, source_id: str, watermark_event_end_utc: str,
                       last_raw_object_sha256: str, advanced_at_utc: str, limitations) -> dict:
    """An ``acquisition_watermark_v1`` bound to this instrument. Synthetic fallback shape only."""
    return {"schema_version": "1.0", "source_id": source_id, "canonical_symbol": spec.canonical_symbol,
            "timeframe": "M1", "representation": "bid_ohlc", "price_basis": "bid",
            "watermark_event_end_utc": watermark_event_end_utc, "range_semantics": "[start,end)",
            "last_raw_object_sha256": last_raw_object_sha256, "landed_and_verified": True, "validated": True,
            "quality_accepted": True, "advanced_at_utc": advanced_at_utc, "limitations": list(limitations)}


def canonical_instrument_evidence(spec: InstrumentSpec, *, limitations) -> dict:
    """A ``canonical_instrument_v1`` for this instrument (the stable canonical identity)."""
    return {"schema_version": "1.0", "canonical_symbol": spec.canonical_symbol, "asset_class": spec.asset_class,
            "base_currency": spec.base_currency, "quote_currency": spec.quote_currency,
            "price_precision": spec.price_precision, "volume_precision": spec.volume_precision,
            "price_basis_default": "bid", "limitations": list(limitations)}


def load_candidate_calendar(calendar_id: str) -> dict:
    """Load a CANDIDATE pinned session calendar (JSON under ``calendars/``). These are review candidates, not
    the approved operational pin store (that is operator-provided out-of-band). Fail closed on an unknown id."""
    if not re.match(r"^[a-z0-9][a-z0-9_]{1,127}$", calendar_id or ""):
        raise InstrumentError("bad calendar_id %r" % (calendar_id,))
    path = os.path.join(_CALENDAR_DIR, calendar_id + ".json")
    if not os.path.isfile(path):
        raise InstrumentError("no candidate calendar for %r" % (calendar_id,))
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def candidate_pin_store(calendar_ids=None) -> dict:
    """Build an APPROVED calendar pin store (the shape ``tim_calendar_pin_store.from_dict`` consumes) over the
    CANDIDATE calendars — for review and synthetic tests only. Digests are computed from the calendar bytes."""
    from . import tim_session_calendar as CAL  # local import keeps the registry core dependency-free
    ids = list(calendar_ids) if calendar_ids is not None else [s.required_calendar_id
                                                               for s in APPROVED_INSTRUMENTS.values()]
    entries = []
    for cid in ids:
        cal = load_candidate_calendar(cid)
        CAL.validate_calendar(cal)
        entries.append({"calendar_id": cal["calendar_id"], "calendar_digest": CAL.calendar_digest(cal),
                        "status": "approved", "calendar": cal})
    return {"schema_version": "1.0", "calendars": entries}
