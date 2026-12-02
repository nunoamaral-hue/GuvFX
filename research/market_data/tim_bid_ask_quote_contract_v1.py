"""Additive, versioned historical BID/ASK quote contract v1 (GFX-TIM-BIDASK-QUOTE).

ADDITIVE + VERSIONED: a SIBLING to the signed ``bid_ohlc`` contracts, never a
modification of them. The ``bid_ohlc`` enums in ``tim_contracts`` are untouched, so
every existing signed ``bid_ohlc`` release validates unchanged; this module adds the
``bid_ask_quote`` representation alongside. Synthetic/design contract: it acquires,
admits, downloads or reads NO feed and touches no real data.

Scope (carried through the quote -> quality -> coverage -> release layers):
  * paired bid/ask prices, UTC quote timestamps, source + symbol identity;
  * ordering and duplicate handling (identical deduped; conflicting rejected);
  * executable-side pricing (a buy lifts the ask, a sell hits the bid);
  * quality/coverage checks for missing sides, crossed quotes, stale quotes and
    unexplained gaps;
  * modeled (quote-derived) fills kept DISTINCT from broker-observed fills.

The registered EURUSD forward window [2026-11-30T00:00Z, 2026-12-19T00:00Z) stays
sealed: a pilot bid/ask release must END strictly before it (leakage barrier).
"""
from __future__ import annotations

import calendar
import datetime as _dt
import re

from .tim_contracts import (
    ASSET_CLASSES,
    CANONICAL_SYMBOL_RE,
    ContractError,
    LICENSING,
    QuarantineRequired,
    SLUG_RE,
    TIMEFRAMES,
    _array,
    _const,
    _exact_keys,
    _instant,
    _int,
    _no_prohibited,
    _number,
    _str,
    _str_array,
)

SCHEMA_VERSION = "1.0"
REPRESENTATION = "bid_ask_quote"
# bid_ohlc is PRESERVED; bid_ask_quote is ADDED. The existing bid_ohlc validators are
# not widened — admissibility of the new representation lives only in this module.
KNOWN_REPRESENTATIONS = ("bid_ohlc", REPRESENTATION)
PRICE_BASIS = "bid_ask"
FILL_SOURCES = ("modeled_from_quotes", "observed_broker_record")
SIDES = ("buy", "sell")

# Sealed EURUSD forward window open — a pilot release must end strictly before it.
SEALED_WINDOW_START_UTC = "2026-11-30T00:00:00Z"

INSTANT_UTC_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?Z$"
)


def representation_is_admissible(representation: str) -> bool:
    """Carry-through hook: both the preserved bid_ohlc and the new bid_ask_quote
    are admissible representations; anything else is not."""
    return representation in KNOWN_REPRESENTATIONS


def _epoch_instant(value, field, where) -> float:
    """Epoch seconds for a UTC 'Z' instant (sub-second allowed; quotes are not
    minute-aligned). Float-free on the whole-second part via calendar.timegm."""
    if not isinstance(value, str) or not INSTANT_UTC_RE.match(value):
        raise ContractError(f"{where}.{field} must be a UTC 'Z' instant")
    base, frac = value[:19], 0.0
    if "." in value:
        frac = float("0." + value[20:-1])
    try:
        dt = _dt.datetime.strptime(base, "%Y-%m-%dT%H:%M:%S")
    except ValueError as exc:
        raise ContractError(f"{where}.{field} is not a valid calendar instant") from exc
    return calendar.timegm(dt.timetuple()) + frac


def validate_quote(quote, where: str = "quote") -> tuple:
    """One paired quote. Both sides required and finite/positive; not crossed.

    Returns ``(ts_epoch, bid, ask)``. A missing side or a crossed quote
    (bid > ask) fails closed — the executable spread is undefined otherwise.
    """
    if not isinstance(quote, dict):
        raise ContractError(f"{where} must be an object")
    ts = _epoch_instant(quote.get("event_time_utc"), "event_time_utc", where)
    if quote.get("bid") is None:
        raise ContractError(f"{where}.bid is missing (both sides required)")
    if quote.get("ask") is None:
        raise ContractError(f"{where}.ask is missing (both sides required)")
    bid = _number(quote, "bid", where)
    ask = _number(quote, "ask", where)
    if bid <= 0 or ask <= 0:
        raise ContractError(f"{where}: bid/ask must be positive")
    if bid > ask:
        raise ContractError(f"{where}: crossed quote (bid {bid!r} > ask {ask!r})")
    return ts, bid, ask


def executable_price(side: str, quote) -> float:
    """Executable-side pricing: a BUY lifts the ASK, a SELL hits the BID."""
    s = (side or "").lower()
    if s not in SIDES:
        raise ContractError("side must be 'buy' or 'sell'")
    _ts, bid, ask = validate_quote(quote)
    return ask if s == "buy" else bid


SERIES_FIELDS = (
    "schema_version", "representation", "source_id", "canonical_symbol",
    "broker_native_symbol", "timeframe", "price_basis", "fill_source",
    "expected_step_seconds", "max_stale_seconds", "quotes",
)


def validate_quote_series(series) -> dict:
    """Validate a paired bid/ask quote series and return a coverage summary.

    Quotes are keyed by ``(event_time_utc, intra_ms_seq)`` where ``intra_ms_seq`` is an
    ADDITIVE, optional within-millisecond ordinal (default 0) that PRESERVES distinct
    ticks sharing one millisecond. A seq-less series is unchanged: every quote has seq 0,
    so same-millisecond different-price is still a conflict.

    Hard violations fail closed as ``ContractError``: bad identity, a missing side,
    a crossed quote, a non-negative-integer intra_ms_seq violation, out-of-order keys, or
    a conflicting duplicate (same ``(event_time_utc, intra_ms_seq)``, different prices).
    Resolvable coverage shortfalls — stale spans or unexplained gaps (measured on the
    millisecond axis) — fail closed as ``QuarantineRequired`` (never a silent PASS).
    Identical duplicates (same key and prices) are deduped, not rejected.
    """
    _no_prohibited(series, "quote_series")
    _exact_keys(series, SERIES_FIELDS, "quote_series")
    _const(series, "schema_version", "quote_series", SCHEMA_VERSION)
    _str(series, "representation", "quote_series", enum=(REPRESENTATION,))
    _str(series, "source_id", "quote_series", regex=SLUG_RE, max_len=64)
    _str(series, "canonical_symbol", "quote_series", regex=CANONICAL_SYMBOL_RE)
    _str(series, "broker_native_symbol", "quote_series", max_len=64)
    _str(series, "timeframe", "quote_series", enum=TIMEFRAMES)
    _str(series, "price_basis", "quote_series", enum=(PRICE_BASIS,))
    fill_source = _str(series, "fill_source", "quote_series", enum=FILL_SOURCES)
    step = _int(series, "expected_step_seconds", "quote_series", minimum=1)
    max_stale = _int(series, "max_stale_seconds", "quote_series", minimum=1)
    quotes = _array(series, "quotes", "quote_series")
    if not quotes:
        raise ContractError("quote_series: must carry at least one quote")

    # Quotes are keyed by (event_time_utc, intra_ms_seq). ``intra_ms_seq`` (ADDITIVE,
    # optional, default 0) is a within-MILLISECOND ordinal that disambiguates distinct
    # ticks sharing one millisecond -- the MT5 Python docs' own copy_ticks_range example
    # returns two ticks with the same time_msc and different bid. A seq-less series (every
    # quote seq 0, e.g. a bar series) behaves EXACTLY as before: same-ms different-price is
    # still a conflict. Coverage gaps/staleness are measured on the millisecond axis only.
    prev_key = None     # (ts, seq) of the last accepted quote
    prev_px = None      # (bid, ask) at prev_key
    prev_ts = None      # ts of the last accepted quote (gap/stale axis)
    accepted = 0
    duplicates = 0
    stale_spans = 0
    unexplained_gaps = 0
    for i, q in enumerate(quotes):
        ts, bid, ask = validate_quote(q, f"quote_series.quotes[{i}]")
        seq = q.get("intra_ms_seq", 0)
        if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
            raise ContractError(
                f"quote_series.quotes[{i}]: intra_ms_seq must be a non-negative integer"
            )
        key = (ts, seq)
        if prev_key is not None:
            if key < prev_key:
                raise ContractError(
                    f"quote_series.quotes[{i}]: out of order "
                    "((event_time_utc, intra_ms_seq) < previous)"
                )
            if key == prev_key:
                if (bid, ask) == prev_px:
                    duplicates += 1
                    continue
                raise ContractError(
                    f"quote_series.quotes[{i}]: conflicting duplicate "
                    "(same event_time_utc + intra_ms_seq, different bid/ask)"
                )
            if ts > prev_ts:      # a new millisecond -> measure coverage on the ms axis
                gap = ts - prev_ts
                if gap > max_stale:
                    stale_spans += 1
                elif gap > step:
                    unexplained_gaps += 1
        prev_key, prev_px, prev_ts = key, (bid, ask), ts
        accepted += 1

    summary = {
        "representation": REPRESENTATION,
        "fill_source": fill_source,
        "accepted_quotes": accepted,
        "duplicate_quotes": duplicates,
        "stale_spans": stale_spans,
        "unexplained_gaps": unexplained_gaps,
        "coverage_status": "COMPLETE"
        if (stale_spans == 0 and unexplained_gaps == 0)
        else "INCOMPLETE",
    }
    if summary["coverage_status"] != "COMPLETE":
        raise QuarantineRequired(
            "quote_series: stale/unexplained gaps -> quarantine "
            f"(incomplete_quote_coverage): {summary}"
        )
    return summary


def validate_fill_source_record(record, where: str = "fill") -> str:
    """Keep modeled (quote-derived) fills DISTINCT from broker-observed fills.

    A ``modeled_from_quotes`` fill must reference the quote it was derived from and
    must NOT carry a broker execution id; an ``observed_broker_record`` fill must
    carry a broker execution id. A quote-derived fill can never be labelled observed.
    """
    src = _str(record, "fill_source", where, enum=FILL_SOURCES)
    has_quote_ref = bool(record.get("quote_ref"))
    has_broker_id = bool(record.get("broker_execution_id"))
    if src == "modeled_from_quotes":
        if not has_quote_ref:
            raise ContractError(f"{where}: modeled_from_quotes requires a quote_ref")
        if has_broker_id:
            raise ContractError(
                f"{where}: a modeled (quote-derived) fill must not carry a "
                "broker_execution_id (modeled != observed)"
            )
    else:  # observed_broker_record
        if not has_broker_id:
            raise ContractError(
                f"{where}: observed_broker_record requires a broker_execution_id"
            )
    return src


BIDASK_QUALITY_FIELDS = (
    "schema_version", "representation", "source_id", "canonical_symbol", "timeframe",
    "price_basis", "range_start_utc", "range_end_utc", "range_semantics",
    "expected_quote_count", "observed_bid_count", "observed_ask_count",
    "missing_side_count", "crossed_count", "stale_count", "unexplained_gap_count",
    "quality_status", "quarantine_reasons", "evaluated_at_utc", "limitations",
)


def validate_bid_ask_quality_report(report) -> None:
    """Quality report carrying the bid_ask representation. A PASS requires BOTH
    sides fully observed (observed_bid == observed_ask == expected) and zero
    missing-side/crossed/stale/gap violations; a one-sided report cannot PASS."""
    _no_prohibited(report, "bidask_quality")
    _exact_keys(report, BIDASK_QUALITY_FIELDS, "bidask_quality")
    _const(report, "schema_version", "bidask_quality", SCHEMA_VERSION)
    _str(report, "representation", "bidask_quality", enum=(REPRESENTATION,))
    _str(report, "source_id", "bidask_quality", regex=SLUG_RE, max_len=64)
    _str(report, "canonical_symbol", "bidask_quality", regex=CANONICAL_SYMBOL_RE)
    _str(report, "timeframe", "bidask_quality", enum=TIMEFRAMES)
    _str(report, "price_basis", "bidask_quality", enum=(PRICE_BASIS,))
    rs = _epoch_instant(report.get("range_start_utc"), "range_start_utc", "bidask_quality")
    re_ = _epoch_instant(report.get("range_end_utc"), "range_end_utc", "bidask_quality")
    _const(report, "range_semantics", "bidask_quality", "[start,end)")
    expected = _int(report, "expected_quote_count", "bidask_quality", minimum=0)
    obs_bid = _int(report, "observed_bid_count", "bidask_quality", minimum=0)
    obs_ask = _int(report, "observed_ask_count", "bidask_quality", minimum=0)
    missing_side = _int(report, "missing_side_count", "bidask_quality", minimum=0)
    crossed = _int(report, "crossed_count", "bidask_quality", minimum=0)
    stale = _int(report, "stale_count", "bidask_quality", minimum=0)
    gaps = _int(report, "unexplained_gap_count", "bidask_quality", minimum=0)
    status = _str(report, "quality_status", "bidask_quality", enum=("PASS", "QUARANTINE", "FAIL"))
    reasons = _str_array(report, "quarantine_reasons", "bidask_quality")
    _instant(report["evaluated_at_utc"], "evaluated_at_utc", "bidask_quality")
    _str_array(report, "limitations", "bidask_quality")
    if re_ <= rs:
        raise ContractError("bidask_quality: range_end_utc must be after range_start_utc")
    both_sides_complete = obs_bid == expected and obs_ask == expected
    clean = both_sides_complete and missing_side == 0 and crossed == 0 and stale == 0 and gaps == 0
    if status == "PASS":
        if not clean:
            raise ContractError(
                "bidask_quality: PASS requires BOTH sides complete and zero "
                "missing-side/crossed/stale/gap violations"
            )
        if reasons:
            raise ContractError("bidask_quality: PASS must not carry quarantine_reasons")
    elif not reasons:
        raise ContractError(f"bidask_quality: {status} requires at least one quarantine reason")


BIDASK_COVERAGE_FIELDS = (
    "schema_version", "representation", "release_id", "canonical_symbol", "timeframe",
    "range_start_utc", "range_end_utc", "expected_quote_count", "observed_bid_count",
    "observed_ask_count", "completeness_status", "limitations",
)


def validate_bid_ask_coverage(coverage) -> None:
    """Coverage attestation: a COMPLETE coverage requires BOTH sides fully covered;
    a one-sided or short coverage fails closed (quarantine)."""
    _exact_keys(coverage, BIDASK_COVERAGE_FIELDS, "bidask_coverage")
    _const(coverage, "schema_version", "bidask_coverage", SCHEMA_VERSION)
    _str(coverage, "representation", "bidask_coverage", enum=(REPRESENTATION,))
    _str(coverage, "release_id", "bidask_coverage", regex=SLUG_RE, max_len=64)
    _str(coverage, "canonical_symbol", "bidask_coverage", regex=CANONICAL_SYMBOL_RE)
    _str(coverage, "timeframe", "bidask_coverage", enum=TIMEFRAMES)
    _epoch_instant(coverage.get("range_start_utc"), "range_start_utc", "bidask_coverage")
    _epoch_instant(coverage.get("range_end_utc"), "range_end_utc", "bidask_coverage")
    expected = _int(coverage, "expected_quote_count", "bidask_coverage", minimum=0)
    obs_bid = _int(coverage, "observed_bid_count", "bidask_coverage", minimum=0)
    obs_ask = _int(coverage, "observed_ask_count", "bidask_coverage", minimum=0)
    status = _str(coverage, "completeness_status", "bidask_coverage", enum=("COMPLETE", "INCOMPLETE"))
    _str_array(coverage, "limitations", "bidask_coverage")
    if status == "COMPLETE" and not (obs_bid == expected and obs_ask == expected):
        raise ContractError(
            "bidask_coverage: COMPLETE requires both sides fully covered "
            "(observed_bid == observed_ask == expected)"
        )
    if obs_bid < expected or obs_ask < expected:
        raise QuarantineRequired(
            "bidask_coverage: one-sided/short coverage -> quarantine "
            "(incomplete_quote_coverage)"
        )


BIDASK_RELEASE_FIELDS = (
    "schema_version", "release_id", "source_id", "canonical_symbol", "asset_class",
    "timeframe", "representation", "price_basis", "range_start_utc", "range_end_utc",
    "range_semantics", "row_count", "release_completeness", "partial_release_allowed",
    "licensing_classification", "limitations",
)


def validate_bid_ask_release(manifest) -> None:
    """Release manifest carrying representation=bid_ask_quote. Additive sibling to
    ``tim_contracts.validate_release_manifest_v2`` (which stays bid_ohlc-only). A
    pilot release must end strictly before the sealed forward window."""
    _no_prohibited(manifest, "bidask_release")
    _exact_keys(manifest, BIDASK_RELEASE_FIELDS, "bidask_release")
    _const(manifest, "schema_version", "bidask_release", SCHEMA_VERSION)
    _str(manifest, "release_id", "bidask_release", regex=SLUG_RE, max_len=64)
    _str(manifest, "source_id", "bidask_release", regex=SLUG_RE, max_len=64)
    _str(manifest, "canonical_symbol", "bidask_release", regex=CANONICAL_SYMBOL_RE)
    _str(manifest, "asset_class", "bidask_release", enum=ASSET_CLASSES)
    _str(manifest, "timeframe", "bidask_release", enum=TIMEFRAMES)
    _str(manifest, "representation", "bidask_release", enum=(REPRESENTATION,))
    _str(manifest, "price_basis", "bidask_release", enum=(PRICE_BASIS,))
    rs = _epoch_instant(manifest.get("range_start_utc"), "range_start_utc", "bidask_release")
    re_ = _epoch_instant(manifest.get("range_end_utc"), "range_end_utc", "bidask_release")
    _const(manifest, "range_semantics", "bidask_release", "[start,end)")
    _int(manifest, "row_count", "bidask_release", minimum=0)
    _str(manifest, "release_completeness", "bidask_release", enum=("COMPLETE", "INCOMPLETE"))
    if manifest.get("partial_release_allowed") is not False:
        raise ContractError("bidask_release: partial_release_allowed must be false")
    _str(manifest, "licensing_classification", "bidask_release", enum=LICENSING)
    _str_array(manifest, "limitations", "bidask_release")
    if re_ <= rs:
        raise ContractError("bidask_release: range_end_utc must be after range_start_utc")
    sealed = _epoch_instant(SEALED_WINDOW_START_UTC, "sealed", "bidask_release")
    if re_ > sealed:
        raise ContractError(
            "bidask_release: range_end_utc must be at or before the sealed forward "
            "window open (2026-11-30T00:00:00Z) — leakage barrier"
        )
