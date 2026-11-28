"""READ-ONLY IS6FX account #50 (EURUSD M1) rates acquisition engine (GFX-TIM-IS6-50-ACQ).

Bounded, transport-injected, fail-closed acquisition of COMPLETED M1 bid bars for the pinned IS6FX #50
source, landing immutable raw evidence that the GUVFX-TIM session release builder ingests
(``tools/tim_session_release_builder.py``).

Design (reuse, do NOT invent a broker-connection pattern):
  * The engine never imports ``MetaTrader5``/sockets/HTTP. It speaks only to an INJECTED reader whose
    shape mirrors the sanctioned read-only transport pattern already in this package
    (``agent_client.Transport`` + the host bridge's identity-pinned ``read_identity``):
      - ``reader.probe_identity() -> bytes``   (an identity/health probe; JSON)
      - ``reader.export_rates(request_bytes: bytes) -> bytes``   (one v2 ``copy_rates_range`` page; JSON)
    The real reader is wired by the operator to the governed, attach-only, identity-pinned host bridge
    range endpoint; the host owns the MetaTrader5 import. This module performs NO live acquisition.
  * Contracts are the committed v2 ones (``tim_contracts.validate_export_{request,response}_v2``,
    ``validate_acquisition_watermark``). Immutable landing mirrors ``storage.py`` (unique staging dir +
    atomic ``os.replace``, write-once, quarantine-don't-destroy, repo-external root via ``config.py``).

Guarantees:
  * EXACT identity binding — account ``mt5_is6_live_50`` (``guvfx_account_50``), server
    ``IS6Technologies-Live``, EURUSD/M1/bid_ohlc/bid. ANY mismatch (wrong account/server/symbol) fails
    closed; the engine never reads from a different source.
  * Completed-bar anchoring — only bars whose half-open end is at or before a stable completed-minute
    anchor (``floor_minute(as_of)``) are accepted; the in-progress current bar is never collected, so
    re-runs over the same window are deterministic and idempotent.
  * Bounded paging — the window is split into bounded, contiguous chunks with a hard page cap.
  * Before/after monitoring — identity, connection health and bar-count/coverage sanity are checked and
    recorded BEFORE and AFTER collection.
  * Leakage barrier — a range overlapping the registered prospective forward window is refused unless the
    single post-close acquisition is explicitly authorized, keeping the forward window out of dev/test.

Nothing here places, sizes or approves any order; there is no write path to the broker.
"""
from __future__ import annotations

import calendar
import math
import os
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

from . import config
from . import tim_contracts as T
from .contracts import (
    INSTANT_UTC_RE,
    MINUTE_UTC_RE,
    ContractError,
    canonical_json_bytes,
    find_prohibited_key,
    parse_canonical_utc_instant,
    scan_raw_for_prohibited_key_tokens,
    sha256_hex,
    strict_json_loads,
)

# --------------------------------------------------------------------------------------------------
# Pinned IS6FX #50 identity (the ONLY source this engine will read). These are identifiers/labels — a
# server label and a non-credential account scope — never a login, password, token or account number.
# --------------------------------------------------------------------------------------------------
SOURCE_ID = "mt5_is6_live_50"
ACCOUNT_SCOPE = "guvfx_account_50"
ACCOUNT_REFERENCE = "guvfx_account_50"
SERVER_IDENTITY = "IS6Technologies-Live"
BROKER_ID = "is6fx"
CANONICAL_SYMBOL = "EURUSD"
BROKER_NATIVE_SYMBOL = "EURUSD.std"
TIMEFRAME = "M1"
REPRESENTATION = "bid_ohlc"
PRICE_BASIS = "bid"
LIMITATION = "internal_research_only"

# Registered prospective forward test window (preregistration digest c18b3f49..., addendum
# GFX-TIM-IS6-50-FWD-MEANREV-ADDENDUM-01). Half-open, UTC. Dev/test data must never fall inside it.
FORWARD_WINDOW_START_UTC = "2026-11-30T00:00:00Z"
FORWARD_WINDOW_END_UTC = "2026-12-19T00:00:00Z"

# Coverage acceptance gates (configurable). Defaults are the forward-test acceptance thresholds: at least
# 15000 accepted completed M1 samples AND at least 10 trading days each carrying >= 600 bars.
DEFAULT_MIN_TOTAL_BARS = 15000
DEFAULT_MIN_TRADING_DAYS = 10
DEFAULT_MIN_BARS_PER_DAY = 600

# Bounded paging defaults.
DEFAULT_CHUNK_MINUTES = 1440          # one calendar day of M1 bars per page (the paging STRIDE)
DEFAULT_MAX_PAGES = 64                # hard upper bound on pages for one acquisition
DEFAULT_MAX_FAILED_PAGES = 0          # a missing/failed page is a recorded incident; > this count aborts
# Adjacent pages deliberately overlap by this many minutes at the boundary. MT5 range queries are
# endpoint-inclusive and a retry can re-deliver a boundary bar, so a robust collector re-requests the
# boundary minute and relies on idempotent dedupe (identical) + fail-closed conflict (differing).
DEFAULT_OVERLAP_MINUTES = 1

# quality_flags bit field (UINTEGER in the canonical candle DDL).
QF_NONE = 0
QF_VOLUME_MISSING = 1

_Q18 = Decimal(10) ** -18
_RAW_BAR_KEYS = ("event_start_utc", "event_end_utc", "open", "high", "low", "close", "tick_volume",
                 "quality_flags")


class AcquisitionError(RuntimeError):
    """Base class for a fail-closed acquisition abort."""


class IdentityMismatchError(AcquisitionError):
    """Observed account/server/symbol identity does not match the pinned IS6FX #50 binding."""


class ConnectionHealthError(AcquisitionError):
    """The source terminal is not connected / the symbol is not available."""


class DataIntegrityError(AcquisitionError):
    """Bars conflict across pages (same minute, different values), or the merged series is not monotone."""


class CoverageError(AcquisitionError):
    """Accepted coverage is below the acceptance gates; the acquisition is aborted and quarantined."""


class WindowNotClosedError(AcquisitionError):
    """The requested window has not fully closed at ``as_of`` (would read the in-progress bar)."""


class LeakageBarrierError(AcquisitionError):
    """The requested range overlaps the registered prospective forward window without authorization."""


class SecurityStopError(AcquisitionError):
    """A prohibited credential/account-number key was present in a probe/response; body not persisted."""


class ReaderError(AcquisitionError):
    """The injected reader could not deliver a page (transport/terminal failure). A bounded number of
    these is tolerated as a recorded incident (a missing page); exceeding the bound aborts."""


# --------------------------------------------------------------------------------------------------
# time helpers (integer epoch arithmetic only — no float)
# --------------------------------------------------------------------------------------------------
def _epoch_min(minute_utc: str, field: str) -> int:
    if not isinstance(minute_utc, str) or not MINUTE_UTC_RE.match(minute_utc):
        raise AcquisitionError(f"{field} must be a minute-aligned UTC 'Z' instant")
    try:
        dt = datetime.fromisoformat(minute_utc.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError as exc:
        raise AcquisitionError(f"{field} is not a valid calendar instant") from exc
    return calendar.timegm(dt.timetuple()) // 60


def _min_iso(epoch_min: int) -> str:
    return datetime.fromtimestamp(epoch_min * 60, timezone.utc).strftime("%Y-%m-%dT%H:%M:00Z")


def _floor_minute(instant_utc: str, field: str) -> int:
    """Floor a UTC instant (seconds / optional fraction) to its whole minute, as an epoch-minute int."""
    if not isinstance(instant_utc, str) or not INSTANT_UTC_RE.match(instant_utc):
        raise AcquisitionError(f"{field} must be a UTC 'Z' instant")
    try:
        inst = parse_canonical_utc_instant(instant_utc)
    except ContractError as exc:
        raise AcquisitionError(f"{field} is not a valid calendar instant") from exc
    return inst.epoch_seconds // 60


def _ranges_overlap(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    """True if half-open [a_start,a_end) intersects [b_start,b_end)."""
    return a_start < b_end and b_start < a_end


# --------------------------------------------------------------------------------------------------
# price / volume normalisation to the canonical candle representation
# --------------------------------------------------------------------------------------------------
def canonical_price(value) -> str:
    """A delivered bid price -> a DECIMAL(38,18) fixed-point decimal string (the canonical candle
    precision the builder's raw NDJSON uses). The shortest round-trip decimal of the delivered value is
    taken first (``str(float)``), then quantized to 18 fractional places, round-half-even. Deterministic,
    lossless for FX-precision quotes, and free of any broker-connection dependency."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataIntegrityError("bar price is not a number")
    if not math.isfinite(value):
        raise DataIntegrityError("bar price is not finite")
    d = Decimal(str(value)).quantize(_Q18, rounding=ROUND_HALF_EVEN)
    return format(d, "f")


def _tick_volume(volume) -> tuple[int, int]:
    """Return (tick_volume:int>=0, quality_flags_bit). Null volume -> 0 with the VOLUME_MISSING flag."""
    if volume is None:
        return 0, QF_VOLUME_MISSING
    if isinstance(volume, bool) or not isinstance(volume, (int, float)):
        raise DataIntegrityError("bar volume is not a number")
    if not math.isfinite(volume) or volume < 0:
        raise DataIntegrityError("bar volume is negative or not finite")
    return int(volume), QF_NONE


def _bar_to_raw(bar: dict) -> dict:
    """A validated v2 response bar -> the canonical raw-NDJSON bar (builder ``_ndjson`` shape)."""
    tv, qf = _tick_volume(bar["volume"])
    return {
        "event_start_utc": bar["event_start_utc"],
        "event_end_utc": bar["event_end_utc"],
        "open": canonical_price(bar["open"]),
        "high": canonical_price(bar["high"]),
        "low": canonical_price(bar["low"]),
        "close": canonical_price(bar["close"]),
        "tick_volume": tv,
        "quality_flags": qf,
    }


def ndjson_bytes(raw_bars) -> bytes:
    """Serialise raw bars to NDJSON exactly like ``tim_session_release_builder._ndjson``: one canonical
    JSON object per line (keys sorted, compact), trailing newline."""
    return b"\n".join(canonical_json_bytes({k: rb[k] for k in _RAW_BAR_KEYS}) for rb in raw_bars) + b"\n"


# --------------------------------------------------------------------------------------------------
# bounded page planning
# --------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Page:
    index: int
    start_utc: str
    end_utc: str


def plan_pages(range_start_min: int, range_end_min: int, *, chunk_minutes: int, max_pages: int,
               overlap_minutes: int = DEFAULT_OVERLAP_MINUTES) -> list[Page]:
    """Plan bounded half-open pages advancing by ``chunk_minutes`` and covering [start, end), where each
    page's QUERY range extends ``overlap_minutes`` past its stride into the next page (boundary robustness;
    the overlap minutes are deduped on merge). Fails closed if the plan would exceed ``max_pages`` (never
    unbounded/open-ended)."""
    if chunk_minutes <= 0:
        raise AcquisitionError("chunk_minutes must be positive")
    if overlap_minutes < 0:
        raise AcquisitionError("overlap_minutes must not be negative")
    if range_end_min <= range_start_min:
        raise AcquisitionError("range_end must be after range_start")
    total = range_end_min - range_start_min
    needed = (total + chunk_minutes - 1) // chunk_minutes
    if needed > max_pages:
        raise AcquisitionError(
            f"bounded plan needs {needed} pages, exceeds max_pages={max_pages}; narrow the range or raise the cap")
    pages, cursor, idx = [], range_start_min, 0
    while cursor < range_end_min:
        stride_end = min(cursor + chunk_minutes, range_end_min)
        query_end = min(stride_end + overlap_minutes, range_end_min)
        pages.append(Page(index=idx, start_utc=_min_iso(cursor), end_utc=_min_iso(query_end)))
        cursor, idx = stride_end, idx + 1
    return pages


# --------------------------------------------------------------------------------------------------
# identity binding + verification
# --------------------------------------------------------------------------------------------------
def build_export_request(start_utc: str, end_utc: str) -> dict:
    """A pinned, self-consistent v2 ``copy_rates_range`` request for one page. No credential of any kind."""
    base = {
        "schema_version": "2.0", "operation": "copy_rates_range", "source_id": SOURCE_ID,
        "account_scope": ACCOUNT_SCOPE, "canonical_symbol": CANONICAL_SYMBOL,
        "broker_native_symbol": BROKER_NATIVE_SYMBOL, "timeframe": TIMEFRAME,
        "representation": REPRESENTATION, "price_basis": PRICE_BASIS,
        "range_start_utc": start_utc, "range_end_utc": end_utc, "range_semantics": "[start,end)",
    }
    req = {**base, "request_id": T.compute_export_request_id_v2({**base, "request_id": ""})}
    T.validate_export_request_v2(req)
    return req


_PROBE_FIELDS = ("source_id", "account_scope", "server_identity", "broker_native_symbol",
                 "canonical_symbol", "account_type", "terminal_build", "connected", "symbol_present",
                 "observed_at_utc")


def verify_identity_probe(probe: dict, *, phase: str) -> dict:
    """Fail-closed check of an identity/health probe against the pinned IS6FX #50 binding. Returns a
    recorded check dict. Raises on ANY mismatch (wrong account/server/symbol) or unhealthy connection."""
    if not isinstance(probe, dict):
        raise IdentityMismatchError(f"{phase} probe is not an object")
    missing = [f for f in _PROBE_FIELDS if f not in probe]
    if missing:
        raise IdentityMismatchError(f"{phase} probe missing fields: {sorted(missing)}")
    expected = {
        "source_id": SOURCE_ID, "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
        "broker_native_symbol": BROKER_NATIVE_SYMBOL, "canonical_symbol": CANONICAL_SYMBOL,
    }
    for field, exp in expected.items():
        if probe[field] != exp:
            raise IdentityMismatchError(f"{phase} probe {field} mismatch (pinned binding violated)")
    if probe["connected"] is not True:
        raise ConnectionHealthError(f"{phase} probe reports the source terminal is not connected")
    if probe["symbol_present"] is not True:
        raise ConnectionHealthError(f"{phase} probe reports {CANONICAL_SYMBOL} is not available")
    if not isinstance(probe["observed_at_utc"], str) or not INSTANT_UTC_RE.match(probe["observed_at_utc"]):
        raise IdentityMismatchError(f"{phase} probe observed_at_utc is not a UTC instant")
    return {
        "phase": phase, "identity_ok": True, "connected": True, "symbol_present": True,
        "server_identity": probe["server_identity"], "account_scope": probe["account_scope"],
        "account_type": probe["account_type"], "terminal_build": probe["terminal_build"],
        "observed_at_utc": probe["observed_at_utc"],
    }


def _verify_response_identity(resp: dict, page: Page) -> None:
    """Fail-closed check that a page response is for the pinned source and the EXACT requested page."""
    for field, exp in (("source_id", SOURCE_ID), ("account_scope", ACCOUNT_SCOPE),
                       ("canonical_symbol", CANONICAL_SYMBOL), ("broker_native_symbol", BROKER_NATIVE_SYMBOL),
                       ("timeframe", TIMEFRAME), ("representation", REPRESENTATION),
                       ("price_basis", PRICE_BASIS), ("provenance", "NATIVE")):
        if resp.get(field) != exp:
            raise IdentityMismatchError(f"page {page.index} response {field} mismatch (pinned binding violated)")
    if resp.get("range_start_utc") != page.start_utc or resp.get("range_end_utc") != page.end_utc:
        raise DataIntegrityError(f"page {page.index} response range does not match the requested page")


# --------------------------------------------------------------------------------------------------
# immutable landing (mirrors storage.py hardening: unique staging + atomic replace; write-once)
# --------------------------------------------------------------------------------------------------
def _resolve_root(out_root) -> Path:
    path = config._validate_root_path(out_root)  # absolute + outside the repo, else DataRootError
    return path.resolve()


def _scan_prohibited(obj_or_bytes, label: str) -> None:
    if isinstance(obj_or_bytes, (bytes, bytearray)):
        if scan_raw_for_prohibited_key_tokens(obj_or_bytes):
            raise SecurityStopError(f"prohibited credential/account key token in {label}; body not persisted")
    else:
        bad = find_prohibited_key(obj_or_bytes)
        if bad:
            raise SecurityStopError(f"prohibited key {bad!r} in {label}; body not persisted")


def _write_exclusive(path: Path, data: bytes) -> None:
    with open(path, "xb") as fh:
        fh.write(data)


def _atomic_land(root: Path, rel_parts, files: dict) -> Path:
    """Build a directory in unique staging and atomically promote it. ``files`` maps relative path ->
    bytes. Never overwrites: a late winner is resolved by the caller. Returns the final directory."""
    final_dir = root.joinpath(*rel_parts)
    staging_parent = root / ".staging"
    staging_parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(dir=staging_parent, prefix="acq-"))
    try:
        for rel, data in files.items():
            dest = staging.joinpath(*rel.split("/"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            _write_exclusive(dest, data)
        final_dir.parent.mkdir(parents=True, exist_ok=True)
        os.replace(staging, final_dir)  # atomic; raises if final_dir already exists
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
    return final_dir


# --------------------------------------------------------------------------------------------------
# the acquisition driver
# --------------------------------------------------------------------------------------------------
def acquire(reader, *, range_start_utc: str, range_end_utc: str, as_of_utc: str, out_root,
            code_commit: str, chunk_minutes: int = DEFAULT_CHUNK_MINUTES, max_pages: int = DEFAULT_MAX_PAGES,
            max_failed_pages: int = DEFAULT_MAX_FAILED_PAGES, min_total_bars: int = DEFAULT_MIN_TOTAL_BARS,
            min_trading_days: int = DEFAULT_MIN_TRADING_DAYS, min_bars_per_day: int = DEFAULT_MIN_BARS_PER_DAY,
            authorize_forward_window: bool = False) -> dict:
    """Acquire COMPLETED IS6FX #50 EURUSD M1 bars over [range_start, range_end), landing immutable raw
    evidence + an acquisition watermark + before/after monitoring. Fail-closed throughout.

    ``reader`` must expose ``probe_identity() -> bytes`` and ``export_rates(request_bytes) -> bytes``.
    Returns an outcome dict on success; raises a typed :class:`AcquisitionError` (after writing a
    quarantine/incident bundle) on any fail-closed condition.
    """
    root = _resolve_root(out_root)
    start_min = _epoch_min(range_start_utc, "range_start_utc")
    end_min = _epoch_min(range_end_utc, "range_end_utc")
    if end_min <= start_min:
        raise AcquisitionError("range_end_utc must be after range_start_utc")

    # Leakage barrier: a range touching the registered forward window is refused unless the single
    # post-close acquisition is explicitly authorized.
    fw_start, fw_end = _epoch_min(FORWARD_WINDOW_START_UTC, "fw_start"), _epoch_min(FORWARD_WINDOW_END_UTC, "fw_end")
    if _ranges_overlap(start_min, end_min, fw_start, fw_end) and not authorize_forward_window:
        raise LeakageBarrierError(
            "requested range overlaps the registered prospective forward window; refused "
            "(set authorize_forward_window=True only for the single post-close acquisition)")

    # Completed-bar anchor: never read the in-progress bar. effective_end = min(range_end, floor(as_of)).
    anchor_min = _floor_minute(as_of_utc, "as_of_utc")
    effective_end = min(end_min, anchor_min)
    if effective_end <= start_min:
        raise WindowNotClosedError(
            "no completed bars in range at as_of (window has not closed past range_start)")
    if authorize_forward_window and anchor_min < fw_end:
        raise WindowNotClosedError(
            "authorized forward-window acquisition requires as_of at/after the forward window close")

    acquisition_id = sha256_hex(canonical_json_bytes({
        "source_id": SOURCE_ID, "account_scope": ACCOUNT_SCOPE, "canonical_symbol": CANONICAL_SYMBOL,
        "timeframe": TIMEFRAME, "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
        "effective_end_utc": _min_iso(effective_end)}))[:32]
    rel_base = ("acquisitions", "mt5", SOURCE_ID, ACCOUNT_SCOPE, CANONICAL_SYMBOL, TIMEFRAME, acquisition_id)

    monitoring = {"source_id": SOURCE_ID, "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
                  "canonical_symbol": CANONICAL_SYMBOL, "timeframe": TIMEFRAME, "acquisition_id": acquisition_id,
                  "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
                  "effective_end_utc": _min_iso(effective_end), "as_of_utc": as_of_utc,
                  "checks": [], "page_incidents": [], "verdict": "PENDING", "limitations": [LIMITATION]}

    def _quarantine_and_raise(exc: AcquisitionError, reason: str, extra_files: dict | None = None) -> None:
        monitoring["verdict"] = "QUARANTINED"
        monitoring["quarantine_reason"] = reason
        files = {"monitoring.json": canonical_json_bytes(monitoring)}
        if extra_files:
            files.update(extra_files)
        qrel = ("quarantine", "mt5", SOURCE_ID, ACCOUNT_SCOPE, CANONICAL_SYMBOL, TIMEFRAME,
                acquisition_id, reason)
        try:
            if not root.joinpath(*qrel).exists():
                _atomic_land(root, qrel, files)
        except OSError:
            pass  # a prior identical quarantine won the race; the evidence is already retained
        raise exc

    # -- BEFORE monitoring: identity + connection health --------------------------------------------
    try:
        before_bytes = reader.probe_identity()
        _scan_prohibited(before_bytes, "identity probe (before)")
        before = strict_json_loads(before_bytes)
        _scan_prohibited(before, "identity probe (before)")
        before_check = verify_identity_probe(before, phase="before")
    except (AcquisitionError, ContractError) as exc:
        err = exc if isinstance(exc, AcquisitionError) else IdentityMismatchError(str(exc))
        _quarantine_and_raise(err, "identity_before")
    monitoring["checks"].append(before_check)

    # -- bounded, paged collection ------------------------------------------------------------------
    pages = plan_pages(start_min, effective_end, chunk_minutes=chunk_minutes, max_pages=max_pages)
    merged: dict = {}
    duplicate_count = 0
    page_files: dict = {}
    source_available = None
    collector_observed = None
    avail_iso = observed_iso = None
    failed_pages = 0

    for page in pages:
        req = build_export_request(page.start_utc, page.end_utc)
        req_bytes = canonical_json_bytes(req)
        page_files[f"pages/{page.index:03d}.request.json"] = req_bytes
        resp_bytes = None
        try:
            resp_bytes = reader.export_rates(req_bytes)
            _scan_prohibited(resp_bytes, f"page {page.index} response")
            resp = strict_json_loads(resp_bytes)
            _scan_prohibited(resp, f"page {page.index} response")
            T.validate_export_response_v2(resp)
            if resp.get("request_id") != req["request_id"]:
                raise DataIntegrityError(f"page {page.index} response request_id does not echo the request")
            _verify_response_identity(resp, page)
        except SecurityStopError as exc:
            _quarantine_and_raise(exc, "security_stop")
        except IdentityMismatchError as exc:
            page_files[f"pages/{page.index:03d}.response.json"] = _redact_for_quarantine(resp_bytes)
            _quarantine_and_raise(exc, "identity_mismatch", page_files)
        except DataIntegrityError as exc:
            page_files[f"pages/{page.index:03d}.response.json"] = _redact_for_quarantine(resp_bytes)
            _quarantine_and_raise(exc, "data_integrity", page_files)
        except (ReaderError, ContractError) as exc:
            # A missing/malformed page is a bounded, recorded incident (e.g. a gap), not an identity breach.
            failed_pages += 1
            monitoring["page_incidents"].append({"page": page.index, "range_start_utc": page.start_utc,
                                                 "range_end_utc": page.end_utc, "reason": type(exc).__name__})
            if failed_pages > max_failed_pages:
                _quarantine_and_raise(
                    ReaderError(f"{failed_pages} failed pages exceeds max_failed_pages={max_failed_pages}"),
                    "failed_pages", page_files)
            continue
        page_files[f"pages/{page.index:03d}.response.json"] = resp_bytes

        # Track the overall PIT lineage (latest availability / observation across accepted pages).
        a, o = parse_canonical_utc_instant(resp["source_available_at_utc"]), \
            parse_canonical_utc_instant(resp["collector_observed_at_utc"])
        if source_available is None or a > source_available:
            source_available, avail_iso = a, resp["source_available_at_utc"]
        if collector_observed is None or o > collector_observed:
            collector_observed, observed_iso = o, resp["collector_observed_at_utc"]

        for bar in resp["bars"]:
            m = _epoch_min(bar["event_start_utc"], "bar.event_start_utc")
            if m + 1 > effective_end:   # completed-bar anchor: drop the in-progress / post-anchor bar
                continue
            key_bytes = canonical_json_bytes(bar)
            if m in merged:
                if canonical_json_bytes(merged[m]) == key_bytes:
                    duplicate_count += 1            # idempotent duplicate across overlapping pages
                    continue
                _quarantine_and_raise(
                    DataIntegrityError(f"conflicting bars for minute {_min_iso(m)} across pages"),
                    "bar_conflict", page_files)
            merged[m] = bar

    if not merged:
        _quarantine_and_raise(CoverageError("no bars collected in range"), "empty", page_files)

    # -- merged-series integrity (defence in depth) + anchor assertion ------------------------------
    ordered_min = sorted(merged)
    ordered_bars = [merged[m] for m in ordered_min]
    try:
        T.validate_bar_sequence(ordered_bars, TIMEFRAME, start_min * 60, effective_end * 60, "merged")
    except ContractError as exc:
        _quarantine_and_raise(DataIntegrityError(f"merged series integrity failure: {exc}"), "merged_integrity",
                              page_files)

    # -- coverage sanity ----------------------------------------------------------------------------
    per_day: dict[str, int] = {}
    for m in ordered_min:
        per_day[_min_iso(m)[:10]] = per_day.get(_min_iso(m)[:10], 0) + 1
    days_meeting_min = sum(1 for n in per_day.values() if n >= min_bars_per_day)
    longest_run = cur = 1
    for i in range(1, len(ordered_min)):
        cur = cur + 1 if ordered_min[i] == ordered_min[i - 1] + 1 else 1
        longest_run = max(longest_run, cur)
    internal_missing = (ordered_min[-1] - ordered_min[0] + 1) - len(ordered_min)
    coverage = {"accepted_bar_count": len(ordered_min), "trading_days": len(per_day),
                "trading_days_meeting_min": days_meeting_min, "min_bars_per_day": min_bars_per_day,
                "longest_contiguous_run": longest_run, "internal_missing_minutes": internal_missing,
                "first_event_start_utc": _min_iso(ordered_min[0]), "last_event_start_utc": _min_iso(ordered_min[-1]),
                "duplicate_count": duplicate_count, "min_total_bars": min_total_bars,
                "min_trading_days": min_trading_days}
    monitoring["coverage"] = coverage

    if len(ordered_min) < min_total_bars or days_meeting_min < min_trading_days:
        _quarantine_and_raise(
            CoverageError(f"insufficient coverage: {len(ordered_min)} bars (need {min_total_bars}), "
                          f"{days_meeting_min} qualifying days (need {min_trading_days})"),
            "insufficient_coverage", page_files)

    # -- PIT chain: effective_end <= source_available <= collector_observed <= ingested -------------
    ingested_iso = as_of_utc
    chain = [("effective_end", parse_canonical_utc_instant(_min_iso(effective_end))),
             ("source_available_at_utc", source_available), ("collector_observed_at_utc", collector_observed),
             ("ingested_at_utc", parse_canonical_utc_instant(ingested_iso))]
    for (n1, v1), (n2, v2) in zip(chain, chain[1:]):
        if v2 < v1:
            _quarantine_and_raise(DataIntegrityError(f"PIT chain violated: {n2} precedes {n1}"), "pit_chain",
                                  page_files)

    # -- build the accepted raw landing bundle ------------------------------------------------------
    raw_bars = [_bar_to_raw(b) for b in ordered_bars]
    raw_ndjson = ndjson_bytes(raw_bars)
    content_sha = sha256_hex(raw_ndjson)
    watermark_end_iso = _min_iso(effective_end)

    watermark = {"schema_version": "1.0", "source_id": SOURCE_ID, "canonical_symbol": CANONICAL_SYMBOL,
                 "timeframe": TIMEFRAME, "representation": REPRESENTATION, "price_basis": PRICE_BASIS,
                 "watermark_event_end_utc": watermark_end_iso, "range_semantics": "[start,end)",
                 "last_raw_object_sha256": content_sha, "landed_and_verified": True, "validated": True,
                 "quality_accepted": True, "advanced_at_utc": ingested_iso, "limitations": [LIMITATION]}
    T.validate_acquisition_watermark(watermark)

    # -- AFTER monitoring: identity + health re-check -----------------------------------------------
    try:
        after_bytes = reader.probe_identity()
        _scan_prohibited(after_bytes, "identity probe (after)")
        after = strict_json_loads(after_bytes)
        _scan_prohibited(after, "identity probe (after)")
        after_check = verify_identity_probe(after, phase="after")
    except (AcquisitionError, ContractError) as exc:
        err = exc if isinstance(exc, AcquisitionError) else IdentityMismatchError(str(exc))
        _quarantine_and_raise(err, "identity_after", page_files)
    after_check["accepted_bar_count"] = len(ordered_min)
    monitoring["checks"].append(after_check)
    monitoring["content_sha256"] = content_sha
    monitoring["verdict"] = "ACCEPTED"

    receipt = {"schema_version": "1.0", "acquisition_id": acquisition_id, "source_id": SOURCE_ID,
               "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY, "broker_id": BROKER_ID,
               "canonical_symbol": CANONICAL_SYMBOL, "broker_native_symbol": BROKER_NATIVE_SYMBOL,
               "timeframe": TIMEFRAME, "representation": REPRESENTATION, "price_basis": PRICE_BASIS,
               "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
               "range_semantics": "[start,end)", "watermark_event_end_utc": watermark_end_iso,
               "as_of_utc": as_of_utc, "source_available_at_utc": avail_iso,
               "collector_observed_at_utc": observed_iso, "ingested_at_utc": ingested_iso,
               "code_commit": code_commit, "page_count": len(pages), "row_count": len(ordered_min),
               "content_sha256": content_sha, "raw_file_size_bytes": len(raw_ndjson),
               "coverage": coverage, "object_state": "ACCEPTED", "limitations": [LIMITATION]}

    files = {"eurusd_m1.raw.ndjson": raw_ndjson, "watermark.json": canonical_json_bytes(watermark),
             "acquisition_receipt.json": canonical_json_bytes(receipt),
             "monitoring.json": canonical_json_bytes(monitoring),
             "probe.before.json": canonical_json_bytes(before_check),
             "probe.after.json": canonical_json_bytes(after_check)}
    files.update(page_files)

    final_dir = root.joinpath(*rel_base)
    status = "ACCEPTED"
    if final_dir.exists():
        # Idempotent re-run over the same window: identical raw bytes -> ALREADY_PRESENT, else conflict.
        existing = final_dir / "eurusd_m1.raw.ndjson"
        if existing.is_file() and existing.read_bytes() == raw_ndjson:
            status = "ALREADY_PRESENT"
        else:
            _quarantine_and_raise(
                DataIntegrityError("re-run produced different raw bytes for the same window (non-idempotent)"),
                "raw_conflict", page_files)
    else:
        try:
            _atomic_land(root, rel_base, files)
        except OSError:
            existing = final_dir / "eurusd_m1.raw.ndjson"
            if existing.is_file() and existing.read_bytes() == raw_ndjson:
                status = "ALREADY_PRESENT"
            else:
                _quarantine_and_raise(
                    DataIntegrityError("late race produced different raw bytes for the same window"),
                    "raw_conflict", page_files)

    return {"status": status, "acquisition_id": acquisition_id, "accepted_dir": str(final_dir),
            "content_sha256": content_sha, "row_count": len(ordered_min),
            "watermark_event_end_utc": watermark_end_iso, "coverage": coverage,
            "watermark": watermark, "receipt": receipt, "monitoring": monitoring}


def _redact_for_quarantine(resp_bytes) -> bytes:
    """Return response bytes for quarantine retention, or a redaction marker if a prohibited token is present
    or the bytes are unavailable (never persist a credential/account body)."""
    if not isinstance(resp_bytes, (bytes, bytearray)):
        return b'{"redacted":"response_unavailable"}'
    if scan_raw_for_prohibited_key_tokens(resp_bytes):
        return b'{"redacted":"prohibited_key_present_body_not_persisted"}'
    return bytes(resp_bytes)


def plan_only(*, range_start_utc: str, range_end_utc: str, as_of_utc: str,
              chunk_minutes: int = DEFAULT_CHUNK_MINUTES, max_pages: int = DEFAULT_MAX_PAGES,
              authorize_forward_window: bool = False) -> dict:
    """Offline planning (no reader, no landing): the identity binding, the window-closed anchor, the
    bounded page plan and the acceptance gates. Enforces the leakage barrier. Used by the CLI dry-run."""
    start_min = _epoch_min(range_start_utc, "range_start_utc")
    end_min = _epoch_min(range_end_utc, "range_end_utc")
    if end_min <= start_min:
        raise AcquisitionError("range_end_utc must be after range_start_utc")
    fw_start, fw_end = _epoch_min(FORWARD_WINDOW_START_UTC, "fw_start"), _epoch_min(FORWARD_WINDOW_END_UTC, "fw_end")
    if _ranges_overlap(start_min, end_min, fw_start, fw_end) and not authorize_forward_window:
        raise LeakageBarrierError("requested range overlaps the registered prospective forward window; refused")
    anchor_min = _floor_minute(as_of_utc, "as_of_utc")
    effective_end = min(end_min, anchor_min)
    if effective_end <= start_min:
        raise WindowNotClosedError("no completed bars in range at as_of")
    pages = plan_pages(start_min, effective_end, chunk_minutes=chunk_minutes, max_pages=max_pages)
    return {"source_id": SOURCE_ID, "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
            "canonical_symbol": CANONICAL_SYMBOL, "broker_native_symbol": BROKER_NATIVE_SYMBOL,
            "timeframe": TIMEFRAME, "range_start_utc": range_start_utc, "range_end_utc": range_end_utc,
            "effective_end_utc": _min_iso(effective_end), "as_of_utc": as_of_utc, "page_count": len(pages),
            "pages": [{"index": p.index, "start_utc": p.start_utc, "end_utc": p.end_utc} for p in pages],
            "gates": {"min_total_bars": DEFAULT_MIN_TOTAL_BARS, "min_trading_days": DEFAULT_MIN_TRADING_DAYS,
                      "min_bars_per_day": DEFAULT_MIN_BARS_PER_DAY}, "limitations": [LIMITATION]}
