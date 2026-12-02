"""GuvFX-TIM first XAUUSD.std M1 pilot-batch acquisition boundary (ADR-0141). READ-ONLY, gated, additive.

The FIRST historical ``XAUUSD.std`` M1 bid-OHLC batch on ``IS6Technologies-Live`` account #50 is a bounded
pilot over EXACTLY one window:

    [2026-11-24T12:00:00Z, 2026-11-24T16:00:00Z)   (240 in-session M1 minutes; historical; pre forward-window)

This module is the thin ACQUISITION BOUNDARY above the existing read-only transport contract (the same
``reader.probe_identity()`` / ``reader.export_rates(request_bytes)`` interface the IS6 #50 rates engine drives)
and hands off to the v0.4 session-aware release builder/signer. It:

  * binds the approved source, broker-native symbol, canonical symbol and ``asset_class`` through the explicit
    instrument registry (``tim_instrument_registry``) — NEVER a hard-coded symbol;
  * ENFORCES the exact pilot window BEFORE any request is built or sent — an interval extending past either
    boundary is refused even when it still contains the 240 pilot minutes;
  * verifies the Live #50 account/server + symbol identity (fail-closed) before export;
  * validates returned rows: in-window only, minute-aligned, unique minutes; surfaces missing minutes as a
    coverage gap (never silently filled);
  * stages the exact-window coverage evidence for PM review WHILE the gold calendar pin is pending;
  * REFUSES to release an operational signing request until the matching approved calendar pin exists AND
    the candidate passes session-release validation.

Pure-logic (window gate, identity, row validation, signing gate) is dependency-light; the Parquet/build step
lazily imports the v0.4 builder (duckdb). Nothing here schedules, trades, retrieves real data, or signs.
"""
from __future__ import annotations

import json
import os

from . import tim_instrument_registry as REG
from . import tim_session_calendar as CAL

# The one authorized pilot window. Historical, half-open, UTC; ends well before the registered forward window.
PILOT_RANGE_START_UTC = "2026-11-24T12:00:00Z"
PILOT_RANGE_END_UTC = "2026-11-24T16:00:00Z"
PILOT_EXPECTED_MINUTES = 240
PILOT_INSTRUMENT = "XAUUSD"
# The pilot binds the INTERVAL-SCOPED calendar (ADR-0143) — in session ONLY across the exact pilot window —
# throughout build, validation and the signing-request gate, by id AND digest. The broader gold calendar
# (``GOLD_CALENDAR_ID``) stays PENDING and unused: the pilot refuses it, so approving the pilot never advances
# the gold calendar's status.
PILOT_CALENDAR_ID = "is6_xauusd_std_scoped_20261124_v1"
PILOT_CALENDAR_DIGEST = "9731aa27c4cc930b258e97c341aeb9d72428b77b0455af7026ce06249c00d852"
GOLD_CALENDAR_ID = "is6_xauusd_std_v1"


class PilotError(Exception):
    """Base for pilot-acquisition failures. Fail-closed: the boundary never sends on an uncertain request."""


class WindowBoundaryError(PilotError):
    """The requested interval is not EXACTLY the authorized pilot window. Refused before any request is sent —
    an interval extending past either boundary is refused even if it still contains the 240 pilot minutes."""


class OutOfWindowRowError(PilotError):
    """A returned row falls outside the exact pilot window (a protocol violation). Fail closed."""


class DuplicateMinuteError(PilotError):
    """Two returned rows share one minute. Fail closed (no silent de-duplication of a live read)."""


class MissingMinutesError(PilotError):
    """The returned batch does not cover all 240 pilot minutes. Surfaced, never silently filled."""


class SigningGateError(PilotError):
    """An operational signing request was requested before its preconditions (approved calendar pin AND
    passing session-release validation) hold, or for a synthetic staging candidate. Refused; stage coverage
    evidence for PM review instead."""


class OperationalBuildGateError(PilotError):
    """A fresh OPERATIONAL (``synthetic=False``) candidate build was requested before the scoped pilot calendar
    pin is APPROVED. Refused; the synthetic staging candidate stays the only artifact until approval."""


def _loads(b):
    if isinstance(b, (bytes, bytearray)):
        b = b.decode("utf-8")
    return json.loads(b)


def _dumps(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def enforce_pilot_window(range_start_utc: str, range_end_utc: str) -> None:
    """Fail-closed exact-window gate, applied at the acquisition boundary BEFORE any request is built or sent.
    Only the exact authorized window is permitted; any other interval — including one that merely EXTENDS past
    a boundary while still containing the 240 pilot minutes — is refused."""
    if range_start_utc != PILOT_RANGE_START_UTC or range_end_utc != PILOT_RANGE_END_UTC:
        raise WindowBoundaryError("pilot window is fixed to [%s, %s); refused %r -> %r"
                                  % (PILOT_RANGE_START_UTC, PILOT_RANGE_END_UTC, range_start_utc, range_end_utc))
    # Defensive: the fixed constants must themselves be a well-formed 240-minute half-open window.
    s, e = CAL._epoch_min(range_start_utc), CAL._epoch_min(range_end_utc)
    if e - s != PILOT_EXPECTED_MINUTES:
        raise WindowBoundaryError("pilot window must be exactly %d minutes" % PILOT_EXPECTED_MINUTES)


def expected_minutes(range_start_utc=PILOT_RANGE_START_UTC, range_end_utc=PILOT_RANGE_END_UTC):
    """The sorted epoch-minute set the pilot window must cover (every minute in the half-open range)."""
    return list(range(CAL._epoch_min(range_start_utc), CAL._epoch_min(range_end_utc)))


def build_pilot_request(spec, range_start_utc=PILOT_RANGE_START_UTC, range_end_utc=PILOT_RANGE_END_UTC) -> dict:
    """A v2 ``copy_rates_range`` request bound to the registry instrument identity + the exact pilot window.
    Built only AFTER the window gate passes."""
    enforce_pilot_window(range_start_utc, range_end_utc)
    return {"schema_version": "2.0", "operation": "copy_rates_range", "source_id": spec.source_id,
            "account_scope": spec.account_scope, "canonical_symbol": spec.canonical_symbol,
            "broker_native_symbol": spec.broker_native_symbol, "timeframe": "M1", "representation": "bid_ohlc",
            "price_basis": "bid", "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
            "range_semantics": "[start,end)"}


_RESPONSE_IDENTITY = ("source_id", "account_scope", "canonical_symbol", "broker_native_symbol", "timeframe",
                      "representation", "price_basis")


def _verify_response_identity(resp, spec, range_start_utc, range_end_utc) -> None:
    for f in _RESPONSE_IDENTITY:
        if resp.get(f) != getattr(spec, f):
            raise REG.IdentityBindingError("response %s does not match the pinned instrument" % f)
    if resp.get("provenance") != "NATIVE":
        raise REG.IdentityBindingError("response provenance must be NATIVE")
    if resp.get("range_start_utc") != range_start_utc or resp.get("range_end_utc") != range_end_utc:
        raise OutOfWindowRowError("response range does not echo the exact pilot window")


def _bar_minute(bar):
    ts = bar.get("event_start_utc")
    if not isinstance(ts, str):
        raise OutOfWindowRowError("bar missing event_start_utc")
    return CAL._epoch_min(ts)  # raises CalendarError on a non-minute-aligned / malformed instant


def validate_pilot_rows(bars, range_start_utc=PILOT_RANGE_START_UTC, range_end_utc=PILOT_RANGE_END_UTC):
    """Validate returned bars against the exact pilot window. Returns the sorted present epoch-minutes. Rows
    out of the window, or duplicate minutes, FAIL CLOSED; missing minutes are reported (present < expected),
    never silently filled."""
    s, e = CAL._epoch_min(range_start_utc), CAL._epoch_min(range_end_utc)
    seen = set()
    for bar in bars:
        m = _bar_minute(bar)
        if not (s <= m < e):
            raise OutOfWindowRowError("row at minute %d falls outside the pilot window [%d, %d)" % (m, s, e))
        if m in seen:
            raise DuplicateMinuteError("duplicate row for minute %d" % m)
        seen.add(m)
    return sorted(seen)


def acquire_pilot_batch(reader, *, spec=None, range_start_utc=PILOT_RANGE_START_UTC,
                        range_end_utc=PILOT_RANGE_END_UTC) -> dict:
    """Drive one read-only pilot acquisition over the SAME transport contract the IS6 #50 rates engine uses:

      1. enforce the exact window (BEFORE any reader call);
      2. probe + verify the Live #50 account/server + symbol identity (fail-closed) via the registry;
      3. build + send the bounded ``copy_rates_range`` request;
      4. verify the response identity echo + validate rows (in-window, unique);
      5. return the present minutes + expected minutes (missing surfaced, not filled).

    ``reader`` is an injected transport (a fake in tests; the operator's read-only reader in production). This
    function NEVER retrieves real data on its own and NEVER signs."""
    spec = spec or REG.resolve_instrument(PILOT_INSTRUMENT)
    enforce_pilot_window(range_start_utc, range_end_utc)  # step 1 — before any reader call
    probe = _loads(reader.probe_identity())
    REG.verify_identity_probe(probe, spec, phase="pre_request")  # step 2 — fail closed on mismatch
    request = build_pilot_request(spec, range_start_utc, range_end_utc)  # step 3
    resp = _loads(reader.export_rates(_dumps(request)))
    _verify_response_identity(resp, spec, range_start_utc, range_end_utc)  # step 4
    present = validate_pilot_rows(resp.get("bars") or [], range_start_utc, range_end_utc)
    expected = expected_minutes(range_start_utc, range_end_utc)
    return {"spec_symbol": spec.canonical_symbol, "broker_native_symbol": spec.broker_native_symbol,
            "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
            "present_minutes": present, "expected_minutes": expected,
            "present_count": len(present), "expected_count": len(expected),
            "missing_minutes": [m for m in expected if m not in set(present)],
            "bars": resp.get("bars") or []}


def require_complete_window(result: dict) -> None:
    """A pilot batch intended for release MUST cover every one of the 240 minutes. Missing minutes fail closed
    (they stay visible as a coverage gap in the v0.4 evidence; they are never silently filled)."""
    if result["missing_minutes"]:
        raise MissingMinutesError("pilot batch missing %d of %d minutes"
                                  % (len(result["missing_minutes"]), result["expected_count"]))


def load_pilot_calendar() -> dict:
    """Load the pinned interval-scoped pilot calendar from the registry and SELF-CHECK it against the pinned
    identity ``PILOT_CALENDAR_ID`` / ``PILOT_CALENDAR_DIGEST`` (fail-closed): the committed artifact and the
    pinned identity must agree, so a tampered or swapped calendar file can never silently flow into build,
    validation or the signing gate."""
    cal = REG.load_candidate_calendar(PILOT_CALENDAR_ID)
    CAL.validate_calendar(cal)
    if cal.get("calendar_id") != PILOT_CALENDAR_ID or CAL.calendar_digest(cal) != PILOT_CALENDAR_DIGEST:
        raise PilotError("pilot calendar artifact does not match the pinned id/digest")
    return cal


def _pilot_calendar_identity(calendar):
    """(ok, reason): ``calendar`` is EXACTLY the pinned scoped pilot calendar, bound by id AND digest. The gold
    calendar (or any other) is refused — so approving the pilot never binds or advances the gold calendar."""
    if not isinstance(calendar, dict) or calendar.get("calendar_id") != PILOT_CALENDAR_ID:
        return False, "calendar_not_pilot_scoped"
    if CAL.calendar_digest(calendar) != PILOT_CALENDAR_DIGEST:
        return False, "calendar_digest_not_pilot"
    return True, "ready"


def operational_build_ready(calendar, approved_pin_store):
    """Decide whether a fresh OPERATIONAL (``synthetic=False``) candidate may be built — i.e. whether the scoped
    pilot calendar pin is APPROVED. Preconditions (all required, fail-closed): (a) ``calendar`` is the pinned
    scoped pilot calendar by id AND digest; (b) its pin is APPROVED in the out-of-band store with a matching
    digest. Validation is NOT checked here (it runs on the built candidate, after the build). Returns
    (ready: bool, reason: str)."""
    ok, reason = _pilot_calendar_identity(calendar)
    if not ok:
        return False, reason
    pin = approved_pin_store.approved(PILOT_CALENDAR_ID) if approved_pin_store is not None else None
    if pin is None:
        return False, "calendar_pin_not_approved"
    if pin.get("calendar_digest") != PILOT_CALENDAR_DIGEST:
        return False, "calendar_pin_digest_mismatch"
    return True, "ready"


def signing_request_ready(calendar: dict, approved_pin_store, validation_receipt: dict):
    """Decide whether an OPERATIONAL signing request may be released. All required: (a) the scoped pilot
    calendar pin is APPROVED by id AND digest (``operational_build_ready``), and (b) the candidate passed
    session-release validation (``accepted`` is True). Returns (ready: bool, reason: str)."""
    ready, reason = operational_build_ready(calendar, approved_pin_store)
    if not ready:
        return False, reason
    if not (isinstance(validation_receipt, dict) and validation_receipt.get("accepted") is True):
        return False, "validation_not_passed"
    return True, "ready"


def _is_synthetic_staging(built) -> bool:
    """True if ``built`` is a synthetic staging candidate (``manifest.synthetic`` / ``non_operational``). Such a
    candidate is PM coverage review only and MUST NEVER be signed; the operational candidate is rebuilt fresh
    with ``synthetic=False`` after approval."""
    man = built.get("manifest") if isinstance(built, dict) else None
    if not isinstance(man, dict):
        return False
    return bool(man.get("synthetic")) or bool(man.get("non_operational"))


def release_signing_request(built: dict, calendar: dict, approved_pin_store, validation_receipt: dict) -> dict:
    """Release the operational signing request (the ``request.fields.json`` the producer signer consumes) ONLY
    when ``signing_request_ready`` holds AND ``built`` is an OPERATIONAL (non-synthetic) candidate. A synthetic
    staging artifact is refused and stays unsigned; stage coverage evidence for PM review instead. This never
    performs the signature itself."""
    if _is_synthetic_staging(built):
        raise SigningGateError("signing request refused: candidate_is_synthetic_staging")
    ready, reason = signing_request_ready(calendar, approved_pin_store, validation_receipt)
    if not ready:
        raise SigningGateError("signing request refused: %s" % reason)
    return dict(built["fields"])


def stage_coverage_evidence(base, *, parquet_path, calendar, release_id, source_id, signing_key_id,
                            producer_identity, created_at_utc, key_validity, synthetic=True):
    """Build the v0.4 XAUUSD release candidate from a normalized pilot Parquet and STAGE its coverage evidence
    (quality_coverage.json / gap.json / quality.json) for PM review WHILE the calendar pin is pending. Reuses
    the existing v0.4 session-aware builder unchanged; the builder is imported lazily (duckdb)."""
    import sys as _sys
    _tools = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")
    if _tools not in _sys.path:
        _sys.path.insert(0, _tools)
    import tim_session_release_builder as B  # noqa: E402  lazy (duckdb)
    built = B.build_session_release_from_parquet(
        base, parquet_path=parquet_path, calendar=calendar, release_id=release_id, source_id=source_id,
        signing_key_id=signing_key_id, producer_identity=producer_identity, created_at_utc=created_at_utc,
        key_validity=key_validity, synthetic=synthetic, instrument=PILOT_INSTRUMENT)
    coverage = {"calendar_pending": True, "staged_for_pm_review": True,
                "canonical_symbol": built["manifest"]["canonical_symbol"],
                "range_start_utc": PILOT_RANGE_START_UTC, "range_end_utc": PILOT_RANGE_END_UTC,
                "quality_verdict": built["quality_verdict"], "rel_dir": built["rel_dir"]}
    return built, coverage


def build_operational_candidate(base, *, parquet_path, calendar, approved_pin_store, release_id, source_id,
                                signing_key_id, producer_identity, created_at_utc, key_validity,
                                eligibility, licensing, broker, timezone_ev, mapping, watermark,
                                verified_no_tick_utc=()):
    """Build the FRESH OPERATIONAL (``synthetic=False``) XAUUSD pilot candidate from the retained real pilot
    Parquet — ONLY after the scoped pilot calendar pin is APPROVED (``operational_build_ready``). This is the
    candidate that is validated and then handed to the signing gate; the synthetic ``stage_coverage_evidence``
    artifact stays unsigned. A production build fails closed unless EVERY real evidence record is supplied (the
    v0.4 builder enforces this), so the operational candidate can never be a relabelled synthetic one. Reuses
    the existing v0.4 builder unchanged (imported lazily; duckdb)."""
    ready, reason = operational_build_ready(calendar, approved_pin_store)
    if not ready:
        raise OperationalBuildGateError("operational build refused: %s" % reason)
    import sys as _sys
    _tools = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools")
    if _tools not in _sys.path:
        _sys.path.insert(0, _tools)
    import tim_session_release_builder as B  # noqa: E402  lazy (duckdb)
    return B.build_session_release_from_parquet(
        base, parquet_path=parquet_path, calendar=calendar, release_id=release_id, source_id=source_id,
        signing_key_id=signing_key_id, producer_identity=producer_identity, created_at_utc=created_at_utc,
        key_validity=key_validity, verified_no_tick_utc=verified_no_tick_utc, synthetic=False,
        instrument=PILOT_INSTRUMENT, eligibility=eligibility, licensing=licensing, broker=broker,
        timezone_ev=timezone_ev, mapping=mapping, watermark=watermark)
