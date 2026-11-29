"""Strict, dependency-free validation of the bid/ask quote-tick contract, plus a
deterministic tick→bid-bar replay (GuvFX-TIM market-data roadmap: bid/ask tick
contract fixtures + deterministic benchmark/replay).

This is an ADDITIVE sibling of ``contracts.py``. It does not touch, supersede or
re-validate the v1 ``bid_ohlc`` bar export contract. The existing contract models
native bid OHLC bars only; this module adds the quote-tick (bid/ask) record
contract the roadmap calls for, and a point-in-time replay that derives M1 bid
OHLC bars from those ticks.

Design invariants kept identical to ``contracts.py``:
  * No floating point anywhere. Prices and sizes are canonical decimal STRINGS,
    compared with ``decimal.Decimal`` and emitted verbatim (never reformatted), so
    the replay output and its digest are byte-stable across runs and machines.
  * No credential/account keys may appear in any payload.
  * Half-open ``[start,end)`` range semantics; strictly increasing time.
  * Error messages never echo payload values.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from research.market_data.contracts import (
    ContractError,
    MINUTE_UTC_RE,
    ProhibitedKeyError,
    SLUG_RE,
    SYMBOL_RE,
    canonical_json_bytes,
    find_prohibited_key,
    parse_canonical_utc_instant,
    sha256_hex,
)

REPRESENTATION = "bid_ask_tick"
SCHEMA_VERSION = "1.0"
RANGE_SEMANTICS = "[start,end)"

# Canonical positive decimal price: integer part then a dot then 1..12 fractional
# digits. No sign, no exponent, no bare integer (a quote always has a fraction).
PRICE_RE = re.compile(r"^[0-9]+\.[0-9]{1,12}$")
# Canonical non-negative size: a plain decimal integer (no leading zeros unless the
# value is exactly "0"), representing a volume in the broker's own units.
SIZE_RE = re.compile(r"^(?:0|[1-9][0-9]*)$")

EXPORT_FIELDS = (
    "schema_version", "representation", "symbol", "source_id", "account_scope",
    "price_basis", "range_start_utc", "range_end_utc", "range_semantics",
    "ticks", "limitations",
)
TICK_FIELDS_REQUIRED = ("sequence", "time_utc", "bid", "ask")
TICK_FIELDS_OPTIONAL = ("bid_size", "ask_size")
TICK_FIELDS_ALLOWED = frozenset(TICK_FIELDS_REQUIRED + TICK_FIELDS_OPTIONAL)


def _decimal(value: str, field: str) -> Decimal:
    try:
        return Decimal(value)
    except (InvalidOperation, ValueError, TypeError):
        raise ContractError(f"{field} is not a valid decimal") from None


def _require_price(value, field: str) -> Decimal:
    if not isinstance(value, str) or not PRICE_RE.match(value):
        raise ContractError(f"{field} must be a canonical positive decimal string")
    d = _decimal(value, field)
    if d <= 0:
        raise ContractError(f"{field} must be strictly positive")
    return d


def _require_size(value, field: str) -> None:
    if not isinstance(value, str) or not SIZE_RE.match(value):
        raise ContractError(f"{field} must be a canonical non-negative integer string")


def _require_scope(value, field: str) -> None:
    if not isinstance(value, str) or not SLUG_RE.match(value):
        raise ContractError(f"{field} must be a lowercase safe slug")
    if len(value) > 64:
        raise ContractError(f"{field} exceeds 64 characters")
    if not any(c.isalpha() for c in value):
        raise ContractError(f"{field} must contain at least one letter and not be all digits")


def validate_tick_export(export: dict) -> None:
    """Validate a bid/ask quote-tick export against the tick contract.

    Raises ``ContractError`` (or ``ProhibitedKeyError``) on any violation. On
    return the export is guaranteed replay-safe: ticks are strictly time-ordered,
    non-crossed, positive, and wholly inside the half-open request range.
    """
    if not isinstance(export, dict):
        raise ContractError("export must be an object")
    prohibited = find_prohibited_key(export)
    if prohibited:
        raise ProhibitedKeyError(f"prohibited key in export: {prohibited}")
    extra = set(export) - set(EXPORT_FIELDS)
    if extra:
        raise ContractError(f"unknown export fields: {sorted(extra)}")
    for field in EXPORT_FIELDS:
        if field not in export:
            raise ContractError(f"export missing field: {field}")

    if export["schema_version"] != SCHEMA_VERSION:
        raise ContractError("export schema_version must be '1.0'")
    if export["representation"] != REPRESENTATION:
        raise ContractError("export representation must be bid_ask_tick")
    if export["price_basis"] != "quote":
        raise ContractError("export price_basis must be 'quote'")
    if not isinstance(export["symbol"], str) or not SYMBOL_RE.match(export["symbol"]):
        raise ContractError("symbol must match ^[A-Z0-9]{3,12}$")
    if not isinstance(export["source_id"], str) or not SLUG_RE.match(export["source_id"]):
        raise ContractError("source_id must be a lowercase safe slug")
    if len(export["source_id"]) > 64:
        raise ContractError("source_id exceeds 64 characters")
    _require_scope(export["account_scope"], "account_scope")
    if export["range_semantics"] != RANGE_SEMANTICS:
        raise ContractError("range_semantics must be [start,end)")

    # Range bounds are minute-aligned (second ":00", no sub-second), matching the
    # M1 / v1 bar contract. A sub-minute start would be inconsistent with the
    # minute-floored replay bars (whose first bar's label can precede a non-aligned
    # start), so it is rejected here rather than surfacing later in
    # validate_replayed_bars.
    for bound in ("range_start_utc", "range_end_utc"):
        if not isinstance(export[bound], str) or not MINUTE_UTC_RE.match(export[bound]):
            raise ContractError(f"{bound} must be a minute-aligned UTC 'Z' instant")
    start = parse_canonical_utc_instant(export["range_start_utc"])
    end = parse_canonical_utc_instant(export["range_end_utc"])
    if not (end > start):
        raise ContractError("range_end_utc must be later than range_start_utc")

    if not isinstance(export["limitations"], list) or not all(
        isinstance(x, str) for x in export["limitations"]
    ):
        raise ContractError("limitations must be a list of strings")

    ticks = export["ticks"]
    if not isinstance(ticks, list) or not ticks:
        raise ContractError("ticks must be a non-empty list")

    seen_seq: set[int] = set()
    prev_time = None
    prev_seq: int | None = None
    for tick in ticks:
        if not isinstance(tick, dict):
            raise ContractError("tick must be an object")
        keys = set(tick)
        if not set(TICK_FIELDS_REQUIRED).issubset(keys) or not keys.issubset(TICK_FIELDS_ALLOWED):
            raise ContractError("tick has wrong field set")

        seq = tick["sequence"]
        if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
            raise ContractError("tick.sequence must be a non-negative integer")
        if seq in seen_seq:
            raise ContractError("tick.sequence must be unique")
        if prev_seq is not None and seq <= prev_seq:
            raise ContractError("tick.sequence must be strictly increasing")

        t = parse_canonical_utc_instant(tick["time_utc"])
        if prev_time is not None and not (t > prev_time):
            raise ContractError("tick time_utc must be strictly increasing")
        if not (start <= t and t < end):
            raise ContractError("tick time outside half-open request range")

        bid = _require_price(tick["bid"], "tick.bid")
        ask = _require_price(tick["ask"], "tick.ask")
        if ask < bid:
            raise ContractError("tick is crossed: ask must be >= bid")
        if "bid_size" in tick:
            _require_size(tick["bid_size"], "tick.bid_size")
        if "ask_size" in tick:
            _require_size(tick["ask_size"], "tick.ask_size")

        seen_seq.add(seq)
        prev_time = t
        prev_seq = seq


def _minute_epoch(instant) -> int:
    """Floor an instant to its minute, as an integer Unix epoch second.

    Point-in-time: only the whole-second component matters, so a tick's
    sub-second fraction never carries it into a different minute bucket.
    """
    return (instant.epoch_seconds // 60) * 60


def replay_ticks_to_bid_bars(export: dict) -> list[dict]:
    """Deterministically derive M1 bid OHLC bars from a validated tick export.

    Point-in-time by construction: a bar for minute ``m`` is built only from ticks
    whose minute floor equals ``m``; a later tick can never alter an earlier bar.
    ``open`` is the first bid in the minute (input order), ``close`` the last,
    ``high``/``low`` the max/min bid (ties resolve to the first occurrence). Prices
    are the ticks' own canonical decimal strings, emitted verbatim — no float, no
    reformatting — so the result is byte-stable.

    Self-validating: it runs ``validate_tick_export`` first, so it is fail-closed
    (a bad price or out-of-order tick raises ``ContractError``, never an untyped
    error or a silently-wrong open/close) and safe to call on any input.
    """
    validate_tick_export(export)
    buckets: dict[int, dict] = {}
    order: list[int] = []
    for tick in export["ticks"]:
        instant = parse_canonical_utc_instant(tick["time_utc"])
        minute = _minute_epoch(instant)
        bid_str = tick["bid"]
        bid_val = Decimal(bid_str)
        if minute not in buckets:
            buckets[minute] = {
                "open": bid_str, "high": bid_str, "low": bid_str, "close": bid_str,
                "high_val": bid_val, "low_val": bid_val,
            }
            order.append(minute)
            continue
        b = buckets[minute]
        b["close"] = bid_str
        if bid_val > b["high_val"]:
            b["high_val"] = bid_val
            b["high"] = bid_str
        if bid_val < b["low_val"]:
            b["low_val"] = bid_val
            b["low"] = bid_str

    bars: list[dict] = []
    for sequence, minute in enumerate(sorted(order)):
        b = buckets[minute]
        bars.append({
            "sequence": sequence,
            "time_epoch_s": minute,
            "open": b["open"],
            "high": b["high"],
            "low": b["low"],
            "close": b["close"],
        })
    return bars


def replay_digest(bars: list[dict]) -> str:
    """SHA-256 over canonical JSON of the replayed bars — the deterministic
    benchmark reference. Identical inputs always yield this digest."""
    return sha256_hex(canonical_json_bytes(bars))


def validate_replayed_bars(bars: list[dict], export: dict) -> None:
    """Check the replay output's own structural invariants (dependency-free).

    Deliberately NOT ``contracts.validate_response``: that is the native-bar v1
    contract and requires numeric (float) OHLC. These bars keep decimal-string
    prices, so they are validated here on their own terms.
    """
    if not isinstance(bars, list) or not bars:
        raise ContractError("replayed bars must be a non-empty list")
    start = parse_canonical_utc_instant(export["range_start_utc"]).epoch_seconds
    end = parse_canonical_utc_instant(export["range_end_utc"]).epoch_seconds
    prev_t: int | None = None
    for i, bar in enumerate(bars):
        if set(bar) != {"sequence", "time_epoch_s", "open", "high", "low", "close"}:
            raise ContractError("replayed bar has wrong field set")
        if bar["sequence"] != i:
            raise ContractError("replayed bar.sequence must be dense and ordered")
        t = bar["time_epoch_s"]
        if not isinstance(t, int) or isinstance(t, bool):
            raise ContractError("replayed bar.time_epoch_s must be an integer")
        if t % 60 != 0:
            raise ContractError("replayed bar.time_epoch_s must be minute-aligned")
        if not (start <= t < end):
            raise ContractError("replayed bar outside half-open range")
        if prev_t is not None and not (t > prev_t):
            raise ContractError("replayed bars must be strictly time-ordered")
        o = _decimal(bar["open"], "replayed bar.open")
        h = _decimal(bar["high"], "replayed bar.high")
        lo = _decimal(bar["low"], "replayed bar.low")
        c = _decimal(bar["close"], "replayed bar.close")
        if not (lo <= h):
            raise ContractError("replayed bar high must be >= low")
        if not (lo <= o <= h) or not (lo <= c <= h):
            raise ContractError("replayed bar open/close must lie within [low, high]")
        prev_t = t
