"""Read-only HISTORICAL bid/ask TICK export via ``copy_ticks_range`` (GFX-TIM-IS6-50-TICKS).

A sibling to the sealed bar capture. It REUSES the #50 account/server identity binding (and runs behind the same
agent-authenticated transport the bar path uses), reads broker TICKS -- not bars -- for an EXPLICIT symbol over an
EXPLICIT half-open UTC interval ``[start, end)``, and emits a paired bid/ask quote series that validates against
the merged ``tim_bid_ask_quote_contract_v1`` contract, plus a METADATA-ONLY provenance receipt (source identity,
bounds, price precision, counts, identity bracket -- no order/execution anywhere).

Guards:
  * EXPLICIT symbol (only a VERIFIED canonical->broker-native mapping) and explicit half-open UTC bounds.
  * Bounded request + response: an explicit positive timeout and a hard tick cap; a truncated response FAILS CLOSED
    (never silently drops ticks).
  * SEALED EURUSD window: a EURUSD request overlapping the registered forward window
    ``[2026-11-30T00:00Z, 2026-12-19T00:00Z)`` is REFUSED (leakage barrier).
  * Identity bracket: the #50 (login, server, trade_mode) is verified BEFORE and AFTER, and the per-response echo
    must match; the raw login is compared constant-time and discarded (never persisted/logged).
  * Legitimate ticks that share a whole-second timestamp are PRESERVED via millisecond ``event_time_utc``; distinct
    ticks that share a MILLISECOND are PRESERVED via an additive within-ms ordinal ``intra_ms_seq`` (the contract
    keys quotes by ``(event_time_utc, intra_ms_seq)``). Only byte-identical ticks (same ms + same bid/ask) collapse
    (deduped); nothing is silently dropped or refused for sharing a millisecond.
Nothing here connects to a broker order path, places/sizes/approves any order, or reads the sealed forward window.
"""
from __future__ import annotations

import math

from . import tim_bid_ask_quote_contract_v1 as QC
from .tim_is6_50_sealed_capture import (
    ACCOUNT_SCOPE,
    EXPECTED_LOGIN,
    OPENING_START_UTC as SEALED_WINDOW_START_UTC,
    SERVER_IDENTITY,
    WINDOW_END_UTC as SEALED_WINDOW_END_UTC,
    CaptureError,
    _ct_eq,
    _verify_snapshot,
)

SOURCE_ID = "mt5_is6_live_50"            # matches the approved calendar/source identity for #50
REPRESENTATION = QC.REPRESENTATION       # "bid_ask_quote"
PRICE_BASIS = QC.PRICE_BASIS             # "bid_ask"
FILL_SOURCE = "modeled_from_quotes"      # these quotes can source MODELED fills only (never broker-observed)
LIMITATION = "internal_research_only"

# Canonical -> broker-native symbol, verified mapping + price precision. Only symbols listed here may be exported;
# XAUUSD and others are added ONLY after their broker-native mapping and contract specs are verified (see docs).
VERIFIED_SYMBOLS = {
    "EURUSD": {"broker_native": "EURUSD.std", "asset_class": "fx", "digits": 5},
}

DEFAULT_MAX_TICKS = 2_000_000            # hard response cap for one export; a larger result fails closed


class TickExportError(RuntimeError):
    """Base class for a fail-closed tick-export abort."""


class SymbolError(TickExportError):
    """The requested symbol has no verified canonical->broker-native mapping."""


class BoundsError(TickExportError):
    """The interval is absent, not a UTC 'Z' instant, or not a positive half-open [start, end)."""


class SealedWindowError(TickExportError):
    """A EURUSD request overlaps the registered sealed forward window (leakage barrier)."""


class IdentityMismatchError(TickExportError):
    """The observed (login, server, trade_mode, symbol) does not match the pinned #50 binding."""


class TransportError(TickExportError):
    """The tick response could not be delivered (transport/terminal failure)."""


class ResponseLimitError(TickExportError):
    """The tick response hit the hard cap (truncated); refused rather than silently dropping ticks."""


class QuoteIntegrityError(TickExportError):
    """A tick is missing a quote side, is non-positive/crossed, or is out of time order."""


def _instant_ms(epoch_ms: int) -> str:
    """Epoch MILLISECONDS -> canonical UTC 'Z' instant, millisecond precision when non-zero (so distinct ticks in
    the same second keep distinct timestamps). Float-free."""
    if not isinstance(epoch_ms, int) or isinstance(epoch_ms, bool):
        raise QuoteIntegrityError("tick time_msc must be an integer epoch-millisecond value")
    import datetime as _dt
    whole, ms = divmod(epoch_ms, 1000)
    base = _dt.datetime.fromtimestamp(whole, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    return base + (f".{ms:03d}Z" if ms else "Z")


def _overlaps_sealed(start_sec: float, end_sec: float) -> bool:
    ss = QC._epoch_instant(SEALED_WINDOW_START_UTC, "sealed_start", "sealed")
    se = QC._epoch_instant(SEALED_WINDOW_END_UTC, "sealed_end", "sealed")
    return start_sec < se and end_sec > ss      # half-open interval overlap


def _canon_price(value, digits: int, side: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise QuoteIntegrityError(f"tick {side} is not a number")
    if not math.isfinite(value):
        raise QuoteIntegrityError(f"tick {side} is not a finite price")
    rounded = round(float(value), digits)
    if rounded <= 0:   # positivity on the ROUNDED value, mirroring the contract: never emit a <=0 quote
        raise QuoteIntegrityError(f"tick {side} is not positive after rounding to {digits} digits")
    return rounded


def _verify_tick_identity(resp: dict, *, expected_login: str, trade_mode: int, native_symbol: str) -> None:
    """Fail-closed check that a tick response came from the SAME pinned #50 terminal and symbol."""
    for f in ("account_login", "account_server", "trade_mode"):
        if f not in resp:
            raise IdentityMismatchError("tick response is missing the identity echo")
    if not _ct_eq(resp["account_login"], expected_login):
        raise IdentityMismatchError("tick response login does not match the pinned #50 binding")
    if not _ct_eq(resp["account_server"], SERVER_IDENTITY):
        raise IdentityMismatchError("tick response server does not match the pinned #50 binding")
    if resp["trade_mode"] != trade_mode:
        raise IdentityMismatchError("tick response trade_mode drifted from the account snapshot")
    if resp.get("symbol") != native_symbol:
        raise IdentityMismatchError("tick response symbol is not the requested broker-native symbol")


def export_ticks(transport, *, symbol: str, start_utc: str, end_utc: str, code_commit: str,
                 timeframe: str = "M1", expected_step_seconds: int = 1, max_stale_seconds: int = 60,
                 max_ticks: int = DEFAULT_MAX_TICKS, timeout_s: float | int | None = None,
                 expected_login: str = EXPECTED_LOGIN) -> dict:
    """Export #50 historical ticks for ``symbol`` over ``[start_utc, end_utc)`` and return
    ``{"status", "quote_series"?, "provenance", "contract_summary"?}``. ``transport`` exposes ``account_snapshot()``
    and ``copy_ticks_range(symbol, start_utc, end_utc, max_ticks, timeout_s)``. Fail-closed throughout; the
    ``quote_series`` validates against ``tim_bid_ask_quote_contract_v1.validate_quote_series``."""
    # -- 0. bounds / symbol / limits --------------------------------------------------------------------------
    canonical = (symbol or "").upper()
    mapping = VERIFIED_SYMBOLS.get(canonical)
    if mapping is None:
        raise SymbolError(f"symbol {canonical!r} has no verified broker-native mapping")
    native = mapping["broker_native"]
    digits = mapping["digits"]
    if not (isinstance(max_ticks, int) and 1 <= max_ticks <= DEFAULT_MAX_TICKS):
        raise BoundsError(f"max_ticks must be 1..{DEFAULT_MAX_TICKS}")
    if timeout_s is None or isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
        raise BoundsError("an explicit positive timeout_s is required")
    if not (isinstance(expected_step_seconds, int) and expected_step_seconds >= 1):
        raise BoundsError("expected_step_seconds must be a positive integer")
    if not (isinstance(max_stale_seconds, int) and max_stale_seconds >= expected_step_seconds):
        raise BoundsError("max_stale_seconds must be an integer >= expected_step_seconds")
    if timeframe not in QC.TIMEFRAMES:
        raise BoundsError(f"timeframe must be one of {QC.TIMEFRAMES}")
    try:
        start_sec = QC._epoch_instant(start_utc, "start_utc", "bounds")   # UTC 'Z' instant (sub-second allowed)
        end_sec = QC._epoch_instant(end_utc, "end_utc", "bounds")
    except QC.ContractError as exc:
        raise BoundsError(str(exc)) from exc
    if not (start_sec < end_sec):
        raise BoundsError("half-open [start, end) requires start < end")
    # -- 1. SEALED EURUSD window (leakage barrier) ------------------------------------------------------------
    if canonical == "EURUSD" and _overlaps_sealed(start_sec, end_sec):
        raise SealedWindowError(
            f"EURUSD request [{start_utc}, {end_utc}) overlaps the sealed forward window "
            f"[{SEALED_WINDOW_START_UTC}, {SEALED_WINDOW_END_UTC})")

    base_prov = {"source_id": SOURCE_ID, "account_scope": ACCOUNT_SCOPE, "server_identity": SERVER_IDENTITY,
                 "canonical_symbol": canonical, "broker_native_symbol": native, "asset_class": mapping["asset_class"],
                 "price_digits": digits, "timestamp_precision": "millisecond", "range_start_utc": start_utc,
                 "range_end_utc": end_utc, "interval": "half_open", "source": "copy_ticks_range",
                 "code_commit": code_commit, "limitations": [LIMITATION]}

    # -- 2. BEFORE identity snapshot --------------------------------------------------------------------------
    try:
        before = _verify_snapshot(transport.account_snapshot(), phase="before", expected_login=expected_login)
    except CaptureError as exc:   # reuse the capture identity/health check; surface as a tick-export identity error
        raise IdentityMismatchError(str(exc)) from exc
    trade_mode = before["trade_mode"]

    # -- 3. bounded copy_ticks_range ---------------------------------------------------------------------------
    try:
        resp = transport.copy_ticks_range(symbol=native, start_utc=start_utc, end_utc=end_utc,
                                          max_ticks=max_ticks + 1, timeout_s=timeout_s)   # +1 detects truncation
    except TickExportError:
        raise
    except Exception as exc:  # transport/timeout/terminal failure
        raise TransportError(f"copy_ticks_range failed: {type(exc).__name__}") from exc
    if not isinstance(resp, dict) or resp.get("ok") is not True:
        raise TransportError("tick response was not ok")
    _verify_tick_identity(resp, expected_login=expected_login, trade_mode=trade_mode, native_symbol=native)
    raw = resp.get("ticks")
    if not isinstance(raw, list):
        raise TransportError("tick response 'ticks' is not a list")
    if len(raw) > max_ticks or resp.get("truncated") is True:
        raise ResponseLimitError(f"tick response exceeded max_ticks={max_ticks} (truncated); refuse and narrow")

    # -- 4. convert + filter to [start, end); preserve order + same-second distinct ----------------------------
    # half-open [start, end) at MILLISECOND precision: include iff start_sec <= tms/1000 < end_sec, i.e.
    # tms >= ceil(start_sec*1000) and tms < ceil(end_sec*1000). ceil (not floor) honors a sub-ms bound
    # exactly; for whole-second / whole-ms bounds ceil == floor, so the common case is unchanged.
    start_ms = math.ceil(start_sec * 1000)
    end_ms = math.ceil(end_sec * 1000)
    quotes = []
    prev_ms = None
    prev_px = None
    duplicates = 0
    ms_seq = 0
    for i, t in enumerate(raw):
        if not isinstance(t, dict):
            raise QuoteIntegrityError(f"tick[{i}] is not an object")
        tms = t.get("time_msc")
        if not isinstance(tms, int) or isinstance(tms, bool):
            raise QuoteIntegrityError(f"tick[{i}].time_msc must be an integer epoch-millisecond value")
        if tms < start_ms or tms >= end_ms:     # half-open, millisecond-precise
            continue
        if prev_ms is not None and tms < prev_ms:
            raise QuoteIntegrityError(f"tick[{i}] is out of time order")
        if t.get("bid") is None or t.get("ask") is None:
            raise QuoteIntegrityError(f"tick[{i}] is missing a quote side (both bid and ask required)")
        bid = _canon_price(t["bid"], digits, "bid")
        ask = _canon_price(t["ask"], digits, "ask")
        if bid > ask:
            raise QuoteIntegrityError(f"tick[{i}] is a crossed quote (bid > ask)")
        if prev_ms is not None and tms == prev_ms:
            # same millisecond: a byte-identical repeat (same bid/ask as the immediately previous tick) is
            # deduped; a DISTINCT same-ms tick is PRESERVED with an incrementing within-millisecond ordinal.
            # MT5 CAN return distinct ticks sharing a time_msc (its own copy_ticks_range example does), so the
            # contract keys quotes by (event_time_utc, intra_ms_seq) and nothing is silently dropped or refused.
            if (bid, ask) == prev_px:
                duplicates += 1
                continue
            ms_seq += 1
        else:
            ms_seq = 0
        prev_ms, prev_px = tms, (bid, ask)
        q = {"event_time_utc": _instant_ms(tms), "bid": bid, "ask": ask}
        if ms_seq:                      # omit seq 0 -> a one-quote-per-ms series is byte-for-byte unchanged
            q["intra_ms_seq"] = ms_seq
        quotes.append(q)

    # -- 5. empty history -> explicit EMPTY verdict (no series; the contract requires >=1 quote) ---------------
    try:
        after = _verify_snapshot(transport.account_snapshot(), phase="after", expected_login=expected_login)
    except CaptureError as exc:
        raise IdentityMismatchError(str(exc)) from exc
    if after["trade_mode"] != trade_mode:
        raise IdentityMismatchError("trade_mode drifted between before and after snapshots")
    if not quotes:
        return {"status": "EMPTY", "quote_series": None,
                "provenance": {**base_prov, "coverage_status": "EMPTY", "accepted_quotes": 0,
                               "identity_before": before, "identity_after": after}}

    # -- 6. build the contract quote_series + validate it ------------------------------------------------------
    series = {"schema_version": QC.SCHEMA_VERSION, "representation": REPRESENTATION, "source_id": SOURCE_ID,
              "canonical_symbol": canonical, "broker_native_symbol": native, "timeframe": timeframe,
              "price_basis": PRICE_BASIS, "fill_source": FILL_SOURCE,
              "expected_step_seconds": expected_step_seconds, "max_stale_seconds": max_stale_seconds,
              "quotes": quotes}
    try:
        summary = QC.validate_quote_series(series)
        coverage = summary["coverage_status"]
    except QC.QuarantineRequired as exc:
        summary = {"coverage_status": "INCOMPLETE", "reason": "incomplete_quote_coverage"}
        coverage = "INCOMPLETE"
        _ = exc  # the series is retained; coverage is a metadata verdict, not raised to the caller
    provenance = {**base_prov, "coverage_status": coverage, "accepted_quotes": len(quotes),
                  "duplicate_quotes": duplicates, "first_event_utc": quotes[0]["event_time_utc"],
                  "last_event_utc": quotes[-1]["event_time_utc"],
                  "intra_ms_ordinal_used": any("intra_ms_seq" in q for q in quotes),
                  "identity_before": before, "identity_after": after}
    # status mirrors the contract's coverage verdict: OK only when coverage is COMPLETE, else INCOMPLETE,
    # so a caller never reads OK for a series that would itself QuarantineRequired on re-validation.
    status = "OK" if coverage == "COMPLETE" else "INCOMPLETE"
    return {"status": status, "quote_series": series, "provenance": provenance, "contract_summary": summary}
