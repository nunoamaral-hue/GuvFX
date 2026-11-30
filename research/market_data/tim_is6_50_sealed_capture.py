"""One-time SEALED capture of the TIM IS6FX #50 EURUSD M1 forward-window OPENING portion (GFX-TIM-IS6-50-SEAL).

Precautionary, read-only, mid-window preservation of the OPENING bars of the registered prospective forward
window, kept SEALED from the evaluator/researchers until the window closes. This path is deliberately SEPARATE
from the post-close acquisition engine (``tim_is6_50_acquisition``) and from the forward-test evaluator; it never
relaxes their leakage barrier.

How it differs from the post-close acquisition:
  * It reads the EXISTING count-based bridge route ``/mt5/snapshots/rates`` (``copy_rates_from_pos``) through a
    BOUNDED position adapter, instead of a ``copy_rates_range`` endpoint (which the host does not implement).
  * It writes through a SEALED store (``tim_is6_50_sealed_store``), not the acquisition landing the release
    builder ingests — so an opening-window payload is never visible to the evaluator before close.

Identity binding (the whole interval is guarded):
  * BEFORE and AFTER collection it reads the existing ``/mt5/snapshots/account`` snapshot and verifies the
    OBSERVED (login, server, trade_mode) equal the pinned #50 binding (login 51763832, IS6Technologies-Live).
  * EVERY rates page is requested with the opt-in identity echo (``bind_identity=1``) and must echo the SAME
    (login, server, trade_mode); any drift fails closed. The raw login is compared constant-time and DISCARDED
    — it is never persisted to the sealed store, the receipt, or a log.

Bounded, fail-closed collection:
  * Explicit minute-aligned EXCLUSIVE cutoff; only COMPLETED bars (< cutoff <= floor(as_of)); timestamps outside
    [opening_start, cutoff) are dropped.
  * Page rows <= 1000, pages <= 64, explicit timeout, ZERO failed pages tolerated.
  * Overlapping position pages + stable timestamps detect shifts when new bars arrive; identical bars dedupe,
    conflicting (moving) bars fail closed; collection stops if coverage/continuity cannot be established.
  * Coverage is reconciled against the APPROVED pinned session calendar (``tim_calendar_pin_store``): scheduled
    closures are distinguished from unexplained gaps; any unexplained gap -> INCOMPLETE (quarantined).

Receipts are METADATA ONLY (bounds, counts, coverage verdict, hashes, reason codes). No prices or bar rows ever
appear in a receipt or a log. Nothing here places, sizes or approves any order; there is no broker write path.
"""
from __future__ import annotations

import calendar as _calmod
import hmac
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal

from . import tim_session_calendar as CAL
from .contracts import (
    INSTANT_UTC_RE,
    MINUTE_UTC_RE,
    ContractError,
    canonical_json_bytes,
    parse_canonical_utc_instant,
    sha256_hex,
)
from .tim_is6_50_sealed_store import CAPTURE_WRITER_IDENTITY, SealedStoreError

# -- pinned IS6FX #50 binding (identifiers/labels; the raw login is config, compared then discarded) ----------
ACCOUNT_SCOPE = "guvfx_account_50"
EXPECTED_LOGIN = "51763832"
SERVER_IDENTITY = "IS6Technologies-Live"
CANONICAL_SYMBOL = "EURUSD"
BROKER_NATIVE_SYMBOL = "EURUSD.std"          # approved broker-native mapping
TIMEFRAME = "M1"
REPRESENTATION = "bid_ohlc"
PRICE_BASIS = "bid"
LIMITATION = "internal_research_only_sealed_forward_window"

# Registered prospective forward window (half-open, UTC). The capture's cutoff must be strictly inside it.
OPENING_START_UTC = "2026-11-30T00:00:00Z"
WINDOW_END_UTC = "2026-12-19T00:00:00Z"

# Bounded paging / acceptance defaults.
DEFAULT_PAGE_ROWS = 1000             # hard per-page row cap (the bridge also caps count at 1000)
DEFAULT_MAX_PAGES = 64               # hard page cap for one capture
DEFAULT_OVERLAP_ROWS = 2             # positions re-read at each page boundary (shift detection + dedupe)
DEFAULT_MAX_FAILED_PAGES = 0         # zero failed pages tolerated

_Q18 = Decimal(10) ** -18


class CaptureError(RuntimeError):
    """Base class for a fail-closed sealed-capture abort."""


class IdentityMismatchError(CaptureError):
    """Observed (login, server, symbol, trade_mode) does not match the pinned #50 binding."""


class ConnectionHealthError(CaptureError):
    """The identity snapshot reports the source terminal is not usable."""


class CutoffError(CaptureError):
    """The cutoff is absent, not minute-aligned, not exclusive/completed, or outside the opening window."""


class DataIntegrityError(CaptureError):
    """Conflicting (moving) bars across overlapping pages, or a malformed bar."""


class CoverageError(CaptureError):
    """Coverage/continuity against the approved session calendar cannot be established (unexplained gap)."""


class TransportError(CaptureError):
    """A rates page could not be delivered (transport/terminal failure). Zero are tolerated by default."""


# -- time helpers (integer epoch arithmetic; no float) --------------------------------------------------------
def _epoch_min(minute_utc: str, field: str) -> int:
    if not isinstance(minute_utc, str) or not MINUTE_UTC_RE.match(minute_utc):
        raise CutoffError(f"{field} must be a minute-aligned UTC 'Z' instant")
    dt = datetime.fromisoformat(minute_utc.replace("Z", "+00:00")).astimezone(timezone.utc)
    return _calmod.timegm(dt.timetuple()) // 60


def _floor_minute_instant(instant_utc: str, field: str) -> int:
    if not isinstance(instant_utc, str) or not INSTANT_UTC_RE.match(instant_utc):
        raise CaptureError(f"{field} must be a UTC 'Z' instant")
    try:
        inst = parse_canonical_utc_instant(instant_utc)
    except ContractError as exc:
        raise CaptureError(f"{field} is not a valid calendar instant") from exc
    return inst.epoch_seconds // 60


def _min_iso(epoch_min: int) -> str:
    return datetime.fromtimestamp(epoch_min * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:00Z")


def _ct_eq(a: str, b: str) -> bool:
    """Constant-time string equality (both sides encoded to bytes; total — never raises)."""
    return hmac.compare_digest(str(a).encode("utf-8"), str(b).encode("utf-8"))


def _canon_price(value) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataIntegrityError("bar price is not a number")
    if not math.isfinite(value):
        raise DataIntegrityError("bar price is not finite")
    d = Decimal(str(value)).quantize(_Q18, rounding=ROUND_HALF_EVEN)
    return format(d, "f")


# -- cutoff + bounds validation (offline-safe) ----------------------------------------------------------------
def validate_cutoff(range_start_utc: str, cutoff_utc: str, as_of_utc: str) -> tuple[int, int]:
    """Validate the explicit, minute-aligned, EXCLUSIVE cutoff against the opening window and the completed-bar
    rule. Returns (start_min, cutoff_min). Fail closed."""
    if not _ct_eq(range_start_utc, OPENING_START_UTC):
        raise CutoffError(f"opening interval must begin at {OPENING_START_UTC}")
    if cutoff_utc is None:
        raise CutoffError("an explicit cutoff_utc is required (no default)")
    start_min = _epoch_min(range_start_utc, "range_start_utc")
    cutoff_min = _epoch_min(cutoff_utc, "cutoff_utc")      # also enforces minute alignment
    win_end_min = _epoch_min(WINDOW_END_UTC, "window_end")
    if cutoff_min <= start_min:
        raise CutoffError("cutoff must be after the opening start")
    if cutoff_min >= win_end_min:
        raise CutoffError("cutoff must be strictly inside the forward window (a post-close read is out of scope)")
    anchor_min = _floor_minute_instant(as_of_utc, "as_of_utc")
    if cutoff_min > anchor_min:
        raise CutoffError("cutoff exceeds the latest completed minute at as_of (would include an incomplete bar)")
    return start_min, cutoff_min


# -- identity binding -----------------------------------------------------------------------------------------
_SNAPSHOT_FIELDS = ("account_login", "account_server", "trade_mode")


def _verify_snapshot(snap: dict, *, phase: str, expected_login: str) -> dict:
    """Fail-closed check of an account snapshot against the pinned #50 binding. Returns a recorded, login-free
    check dict (the raw login is compared then discarded)."""
    if not isinstance(snap, dict):
        raise IdentityMismatchError(f"{phase} snapshot is not an object")
    if snap.get("ok") is False:
        raise ConnectionHealthError(f"{phase} snapshot not ok: {str(snap.get('error'))[:40]}")
    missing = [f for f in _SNAPSHOT_FIELDS if f not in snap]
    if missing:
        raise IdentityMismatchError(f"{phase} snapshot missing fields: {sorted(missing)}")
    if not _ct_eq(snap["account_login"], expected_login):
        raise IdentityMismatchError(f"{phase} snapshot login does not match the pinned #50 binding")
    if not _ct_eq(snap["account_server"], SERVER_IDENTITY):
        raise IdentityMismatchError(f"{phase} snapshot server does not match {SERVER_IDENTITY}")
    tm = snap["trade_mode"]
    if not isinstance(tm, int) or isinstance(tm, bool):
        raise IdentityMismatchError(f"{phase} snapshot trade_mode is not an integer")
    return {"phase": phase, "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
            "trade_mode": tm, "identity_ok": True}


def _verify_page_identity(page: dict, *, expected_login: str, trade_mode: int) -> None:
    """Fail-closed check that a rates page came from the SAME pinned #50 terminal (opt-in identity echo)."""
    for f in _SNAPSHOT_FIELDS:
        if f not in page:
            raise IdentityMismatchError("rates page is missing the identity echo (bind_identity required)")
    if not _ct_eq(page["account_login"], expected_login):
        raise IdentityMismatchError("rates page login does not match the pinned #50 binding")
    if not _ct_eq(page["account_server"], SERVER_IDENTITY):
        raise IdentityMismatchError("rates page server does not match the pinned #50 binding")
    if page["trade_mode"] != trade_mode:
        raise IdentityMismatchError("rates page trade_mode drifted from the account snapshot")
    if page.get("symbol") != BROKER_NATIVE_SYMBOL:
        raise IdentityMismatchError("rates page symbol is not the approved broker-native EURUSD mapping")
    if str(page.get("timeframe", "")).upper() != TIMEFRAME:
        raise IdentityMismatchError("rates page timeframe is not M1")


# -- the bounded position adapter + capture driver ------------------------------------------------------------
@dataclass(frozen=True)
class _PageIncident:
    page_index: int
    reason: str


def _artifact_key(start_min: int, cutoff_min: int) -> str:
    return "seal-" + sha256_hex(canonical_json_bytes({
        "source": ACCOUNT_SCOPE, "server": SERVER_IDENTITY, "symbol": CANONICAL_SYMBOL, "tf": TIMEFRAME,
        "start": _min_iso(start_min), "cutoff": _min_iso(cutoff_min)}))[:32]


def _bar_to_raw(bar: dict) -> dict:
    """A validated bridge bar {time,open,high,low,close,tick_volume} -> the canonical sealed raw bar."""
    tv = bar.get("tick_volume")
    if tv is None:
        tv = 0
    if isinstance(tv, bool) or not isinstance(tv, (int, float)) or not math.isfinite(tv) or tv < 0:
        raise DataIntegrityError("bar tick_volume is negative or not a number")
    return {"event_start_utc": _min_iso(int(bar["_m"])), "event_end_utc": _min_iso(int(bar["_m"]) + 1),
            "open": _canon_price(bar["open"]), "high": _canon_price(bar["high"]),
            "low": _canon_price(bar["low"]), "close": _canon_price(bar["close"]), "tick_volume": int(tv)}


def _ndjson(raw_bars) -> bytes:
    keys = ("event_start_utc", "event_end_utc", "open", "high", "low", "close", "tick_volume")
    return b"\n".join(canonical_json_bytes({k: rb[k] for k in keys}) for rb in raw_bars) + b"\n"


def capture(transport, *, store, calendar_pin_store, calendar_id: str, cutoff_utc: str, as_of_utc: str,
            code_commit: str, range_start_utc: str = OPENING_START_UTC,
            writer_identity: str = CAPTURE_WRITER_IDENTITY, expected_login: str = EXPECTED_LOGIN,
            page_rows: int = DEFAULT_PAGE_ROWS, max_pages: int = DEFAULT_MAX_PAGES,
            overlap_rows: int = DEFAULT_OVERLAP_ROWS, max_failed_pages: int = DEFAULT_MAX_FAILED_PAGES,
            timeout_s: float | int | None = None) -> dict:
    """Capture the COMPLETED #50 EURUSD M1 opening bars over [range_start, cutoff), seal them, and return a
    METADATA-ONLY receipt. ``transport`` exposes ``account_snapshot()`` and
    ``rates(symbol, timeframe, count, start_pos, timeout_s)``. Fail-closed throughout; incomplete output is
    quarantined (metadata only) and prior artifacts are preserved."""
    # -- 0. argument bounds ----------------------------------------------------------------------------------
    if not isinstance(page_rows, int) or not (1 <= page_rows <= DEFAULT_PAGE_ROWS):
        raise CaptureError(f"page_rows must be 1..{DEFAULT_PAGE_ROWS}")
    if not isinstance(max_pages, int) or not (1 <= max_pages <= DEFAULT_MAX_PAGES):
        raise CaptureError(f"max_pages must be 1..{DEFAULT_MAX_PAGES}")
    if not isinstance(overlap_rows, int) or not (0 <= overlap_rows < page_rows):
        raise CaptureError("overlap_rows must be 0..page_rows-1")
    if timeout_s is None or not (isinstance(timeout_s, (int, float)) and not isinstance(timeout_s, bool)
                                 and timeout_s > 0):
        raise CaptureError("an explicit positive timeout_s is required")
    start_min, cutoff_min = validate_cutoff(range_start_utc, cutoff_utc, as_of_utc)

    # approved session calendar (resolved from the out-of-band pin store; the release under inspection never
    # supplies its own calendar).
    approved = calendar_pin_store.approved(calendar_id)
    if not approved:
        raise CoverageError(f"calendar_id {calendar_id!r} is not an approved pin")
    cal = approved["calendar"]
    cal_digest = approved["calendar_digest"]

    art_key = _artifact_key(start_min, cutoff_min)
    base_meta = {"schema_version": "1.0", "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
                 "canonical_symbol": CANONICAL_SYMBOL, "broker_native_symbol": BROKER_NATIVE_SYMBOL,
                 "timeframe": TIMEFRAME, "representation": REPRESENTATION, "price_basis": PRICE_BASIS,
                 "range_start_utc": _min_iso(start_min), "cutoff_utc": _min_iso(cutoff_min),
                 "as_of_utc": as_of_utc, "calendar_id": calendar_id, "calendar_digest": cal_digest,
                 "code_commit": code_commit, "limitations": [LIMITATION]}

    def _quarantine(reason_code: str, detail: str, extra: dict | None = None):
        meta = dict(base_meta)
        meta.update({"coverage_verdict": "QUARANTINED", "reason_code": reason_code, "detail": detail})
        if extra:
            meta.update(extra)
        try:
            store.quarantine(writer_identity=writer_identity, artifact_key=art_key, reason_meta=meta)
        except SealedStoreError:
            pass  # a non-capture writer_identity is itself the finding; the typed CaptureError still raises

    # -- 1. BEFORE identity snapshot -------------------------------------------------------------------------
    try:
        before = _verify_snapshot(transport.account_snapshot(), phase="before", expected_login=expected_login)
    except CaptureError as exc:
        _quarantine("identity_before", str(exc))
        raise
    trade_mode = before["trade_mode"]

    # -- 2. bounded, overlapping position paging (newest -> oldest), keyed by absolute minute -----------------
    merged: dict[int, dict] = {}
    duplicate_count = 0
    failed_pages = 0
    shift_events = 0
    incidents: list[_PageIncident] = []
    start_pos = 0
    pages_used = 0
    reached_start = False
    end_of_history = False
    prev_newest_min: int | None = None
    stride = max(1, page_rows - overlap_rows)   # positions advanced per page (overlap re-reads the boundary)

    while pages_used < max_pages and not reached_start and not end_of_history:
        try:
            page = transport.rates(symbol=BROKER_NATIVE_SYMBOL, timeframe=TIMEFRAME, count=page_rows,
                                   start_pos=start_pos, timeout_s=timeout_s)
        except Exception as exc:  # transport/timeout failure (fixture raises TransportError)
            failed_pages += 1
            incidents.append(_PageIncident(pages_used, type(exc).__name__))
            if failed_pages > max_failed_pages:
                _quarantine("page_failed", f"{failed_pages} failed pages exceeds max_failed_pages={max_failed_pages}")
                raise TransportError(
                    f"{failed_pages} failed pages exceeds max_failed_pages={max_failed_pages}") from exc
            start_pos += stride
            pages_used += 1
            continue
        pages_used += 1

        if not isinstance(page, dict) or page.get("ok") is not True:
            failed_pages += 1
            incidents.append(_PageIncident(pages_used - 1, "not_ok"))
            if failed_pages > max_failed_pages:
                _quarantine("page_failed", "a rates page was not ok")
                raise TransportError("a rates page was not ok")
            start_pos += stride
            continue
        try:
            _verify_page_identity(page, expected_login=expected_login, trade_mode=trade_mode)
        except CaptureError as exc:
            _quarantine("identity_page", str(exc))
            raise
        data = page.get("data")
        if not isinstance(data, list):
            _quarantine("page_malformed", "rates page data is not a list")
            raise DataIntegrityError("rates page data is not a list")
        if not data:
            end_of_history = True            # no more bars at this depth -> stop; coverage check decides verdict
            break

        page_newest_min = None
        for bar in data:
            t = bar.get("time")
            if not isinstance(t, int) or isinstance(t, bool) or t % 60 != 0:
                _quarantine("page_malformed", "bar time is not a minute-aligned epoch second")
                raise DataIntegrityError("bar time is not a minute-aligned epoch second")
            m = t // 60
            page_newest_min = m if page_newest_min is None else max(page_newest_min, m)
            if m >= cutoff_min:
                continue                      # exclude incomplete / post-cutoff bars
            if m < start_min:
                reached_start = True          # paged past the opening-window start
                continue
            bar = {**bar, "_m": m}
            if m in merged:
                if canonical_json_bytes(_bar_to_raw(merged[m])) == canonical_json_bytes(_bar_to_raw(bar)):
                    duplicate_count += 1      # idempotent overlap
                    continue
                _quarantine("bar_conflict", f"conflicting bars for minute {_min_iso(m)} across pages")
                raise DataIntegrityError(f"conflicting bars for minute {_min_iso(m)} across pages")
            merged[m] = bar

        # Shift detection: without drift a page advanced by ``stride`` positions has newest minute exactly
        # ``prev_newest_min - stride``; a HIGHER newest minute means new bars arrived between pages and the
        # positions drifted. Minute-keying + overlap keep this harmless (the continuity check backstops any gap
        # a too-small overlap missed); we only RECORD it.
        if prev_newest_min is not None and page_newest_min is not None and page_newest_min > prev_newest_min - stride:
            shift_events += 1
        if page_newest_min is not None:
            prev_newest_min = page_newest_min
        start_pos += stride

    if not reached_start and not end_of_history and pages_used >= max_pages:
        _quarantine("page_cap", f"page cap {max_pages} reached before the opening start was covered")
        raise CoverageError(f"page cap {max_pages} reached before the opening start was covered; continuity "
                            "cannot be established")
    if not merged:
        _quarantine("empty", "no bars collected in the opening interval")
        raise CoverageError("no bars collected in the opening interval")

    # -- 3. calendar-reconciled coverage: scheduled closures vs unexplained gaps -----------------------------
    ordered_min = sorted(merged)
    try:
        cov = CAL.classify_coverage(cal, ordered_min, _min_iso(start_min), _min_iso(cutoff_min))
    except CAL.CalendarError as exc:
        _quarantine("calendar_error", str(exc))
        raise CoverageError(f"calendar reconciliation failed: {exc}") from exc
    longest = cur = 1
    for i in range(1, len(ordered_min)):
        cur = cur + 1 if ordered_min[i] == ordered_min[i - 1] + 1 else 1
        longest = max(longest, cur)
    coverage = {"expected_bar_count": cov["expected_bar_count"], "observed_in_session": cov["observed_in_session"],
                "scheduled_closure_minutes": cov["scheduled_closure_minutes"],
                "unexplained_missing_minutes": cov["unexplained_missing_minutes"],
                "longest_contiguous_run": longest, "accepted_bar_count": len(ordered_min),
                "duplicate_count": duplicate_count, "shift_events": shift_events, "failed_pages": failed_pages,
                "pages_used": pages_used, "first_event_start_utc": _min_iso(ordered_min[0]),
                "last_event_start_utc": _min_iso(ordered_min[-1])}

    if cov["unexplained_missing_minutes"] > 0:
        _quarantine("unexplained_gap", f"{cov['unexplained_missing_minutes']} unexplained missing minutes",
                    {"coverage": coverage})
        raise CoverageError(f"{cov['unexplained_missing_minutes']} unexplained missing minutes vs the approved "
                            "session calendar; coverage cannot be established")

    # -- 4. AFTER identity snapshot (guards the interval end) -------------------------------------------------
    try:
        after = _verify_snapshot(transport.account_snapshot(), phase="after", expected_login=expected_login)
    except CaptureError as exc:
        _quarantine("identity_after", str(exc), {"coverage": coverage})
        raise
    if after["trade_mode"] != trade_mode:
        _quarantine("identity_after", "trade_mode drifted between before and after snapshots", {"coverage": coverage})
        raise IdentityMismatchError("trade_mode drifted between before and after snapshots")

    # -- 5. seal the payload (ROWS -> sealed store only) + metadata-only receipt -----------------------------
    raw_bars = [_bar_to_raw(merged[m]) for m in ordered_min]
    payload = _ndjson(raw_bars)
    content_sha = sha256_hex(payload)
    receipt_meta = dict(base_meta)
    receipt_meta.update({"coverage_verdict": "COMPLETE", "reason_code": "accepted", "account_bound": True,
                         "trade_mode": trade_mode, "row_count": len(ordered_min), "coverage": coverage,
                         "artifact_key": art_key})
    put_result = store.put(writer_identity=writer_identity, artifact_key=art_key, payload=payload,
                           receipt_meta=receipt_meta)

    # -- 6. verify the sealed write WITHOUT exposing rows ----------------------------------------------------
    verify = store.verify(artifact_key=art_key, expected_sha256=content_sha)

    return {"status": put_result["status"], "artifact_key": art_key, "content_sha256": content_sha,
            "row_count": len(ordered_min), "coverage": coverage, "coverage_verdict": "COMPLETE",
            "reason_code": "accepted", "verify": verify, "range_start_utc": _min_iso(start_min),
            "cutoff_utc": _min_iso(cutoff_min), "before": before, "after": after}


def plan_only(*, cutoff_utc: str, as_of_utc: str, range_start_utc: str = OPENING_START_UTC,
              page_rows: int = DEFAULT_PAGE_ROWS, max_pages: int = DEFAULT_MAX_PAGES) -> dict:
    """Offline validation (no transport, no store): the binding, the cutoff/window checks and the bounded-page
    budget. Used by a CLI dry-run and to exercise cutoff boundaries without any live call."""
    start_min, cutoff_min = validate_cutoff(range_start_utc, cutoff_utc, as_of_utc)
    span = cutoff_min - start_min
    min_pages = (span + page_rows - 1) // page_rows
    bounded = min_pages <= max_pages
    return {"account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY, "expected_login_pinned": True,
            "canonical_symbol": CANONICAL_SYMBOL, "broker_native_symbol": BROKER_NATIVE_SYMBOL,
            "timeframe": TIMEFRAME, "range_start_utc": _min_iso(start_min), "cutoff_utc": _min_iso(cutoff_min),
            "window_minutes": span, "min_pages_at_full_rows": min_pages, "page_rows": page_rows,
            "max_pages": max_pages, "fits_page_budget": bounded, "limitations": [LIMITATION]}
