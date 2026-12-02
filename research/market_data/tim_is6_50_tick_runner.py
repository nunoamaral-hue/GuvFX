"""Gated, historical-only operator entry point for the read-only #50 tick export (GFX-TIM-IS6-50-TICKS, ADR-0140).

ONE bounded, read-only HISTORICAL tick export, DISABLED BY DEFAULT. It ties export_ticks (the #729 orchestration)
to Mt5TickAdapter (the #730 real transport) behind a gate, enforces a HISTORICAL-ONLY interval, and performs NO
read unless EXPLICITLY activated with an injected MT5 client.

> **Prepared, NOT wired.** Without ``activate=True`` AND an injected ``mt5_client``, this performs NO read and
> returns a DISABLED verdict (zero adapter construction, zero MT5 touch). The real ``MetaTrader5`` module is NEVER
> imported at module scope; the CLI imports it lazily only on activation. Tests inject a fake MT5 and run offline.

Historical-only (fail-closed): the interval ``[start, end)`` must end **at or before the sealed forward window
open** (``2026-11-30T00:00:00Z``; a leakage barrier applied to EVERY symbol, not only EURUSD) AND must NOT extend
into the future; the span is bounded. No scheduling, no trading, no evaluator: this only reads historical ticks,
validates them against the merged bid/ask contract, and returns the series + metadata-only provenance for the
operator to retain (internal_research_only).
"""
from __future__ import annotations

import datetime as _dt

from . import tim_bid_ask_quote_contract_v1 as QC
from .tim_is6_50_mt5_tick_adapter import Mt5TickAdapter
from .tim_is6_50_tick_export import (
    DEFAULT_MAX_TICKS,
    SEALED_WINDOW_START_UTC,
    VERIFIED_SYMBOLS,
    BoundsError,
    SymbolError,
    TickExportError,
    export_ticks,
)

# A bounded historical batch: at most ~32 days in one request (a monthly batch); a larger span is refused so the
# operator narrows it. Configurable per call.
DEFAULT_MAX_SPAN_SECONDS = 32 * 24 * 3600


class HistoricalOnlyError(TickExportError):
    """The interval is not strictly historical: it ends after the sealed forward window open, or in the future."""


def run_historical_tick_export(
    *,
    symbol: str,
    start_utc: str,
    end_utc: str,
    server_utc_offset_seconds: int,
    code_commit: str,
    mt5_client=None,
    activate: bool = False,
    now_utc: str | None = None,
    not_after_utc: str = SEALED_WINDOW_START_UTC,
    max_span_seconds: int = DEFAULT_MAX_SPAN_SECONDS,
    expected_step_seconds: int = 1,
    max_stale_seconds: int = 60,
    max_ticks: int = DEFAULT_MAX_TICKS,
    timeout_s: float | int | None = None,
) -> dict:
    """Run ONE gated, historical-only read-only tick export. Returns either a DISABLED verdict (no read) or the
    ``export_ticks`` result augmented with ``read_performed``/``historical_only_ok``. Inputs are validated BEFORE
    the gate, so a disabled call still reports a malformed/non-historical request; the read happens only when
    ``activate`` is true AND an ``mt5_client`` is supplied."""
    # -- 1. bounds parse + half-open ---------------------------------------------------------------------------
    try:
        start_sec = QC._epoch_instant(start_utc, "start_utc", "runner")
        end_sec = QC._epoch_instant(end_utc, "end_utc", "runner")
    except QC.ContractError as exc:
        raise BoundsError(str(exc)) from exc
    if not (start_sec < end_sec):
        raise BoundsError("half-open [start, end) requires start < end")
    # -- 2. HISTORICAL-ONLY: end at or before the sealed window open (all symbols) AND not in the future -------
    try:   # surface a malformed not_after_utc/now_utc uniformly as BoundsError (a TickExportError), like step 1
        sealed_sec = QC._epoch_instant(not_after_utc, "not_after", "runner")
        now_sec = (QC._epoch_instant(now_utc, "now_utc", "runner") if now_utc is not None
                   else _dt.datetime.now(_dt.timezone.utc).timestamp())
    except QC.ContractError as exc:
        raise BoundsError(str(exc)) from exc
    if end_sec > sealed_sec:
        raise HistoricalOnlyError(
            f"historical-only: end_utc must be at or before {not_after_utc} (sealed forward window open)")
    if end_sec > now_sec:
        raise HistoricalOnlyError("historical-only: end_utc must not be in the future")
    # -- 3. bounded span ---------------------------------------------------------------------------------------
    if isinstance(max_span_seconds, bool) or not isinstance(max_span_seconds, int) or max_span_seconds <= 0:
        raise BoundsError("max_span_seconds must be a positive integer")
    if (end_sec - start_sec) > max_span_seconds:
        raise BoundsError(f"interval span exceeds max_span_seconds={max_span_seconds}; narrow the batch")
    # -- 4. verified symbol (fail fast, before any gate/adapter) -----------------------------------------------
    canonical = (symbol or "").upper()
    if canonical not in VERIFIED_SYMBOLS:
        raise SymbolError(f"symbol {canonical!r} has no verified broker-native mapping")
    # -- 5. GATE: disabled by default -- no activation or no client => NO read, NO adapter construction --------
    if not activate or mt5_client is None:
        return {
            "status": "DISABLED",
            "reason": "historical tick export is disabled by default; requires activate=True and an MT5 client",
            "symbol": canonical,
            "range_start_utc": start_utc,
            "range_end_utc": end_utc,
            "server_utc_offset_seconds": server_utc_offset_seconds,
            "historical_only_ok": True,
            "read_performed": False,
        }
    # -- 6. ACTIVATED: construct the adapter + run the export (reuses the #50 identity + offset handling) -------
    adapter = Mt5TickAdapter(mt5_client, server_utc_offset_seconds=server_utc_offset_seconds)
    out = export_ticks(
        adapter, symbol=symbol, start_utc=start_utc, end_utc=end_utc, code_commit=code_commit,
        expected_step_seconds=expected_step_seconds, max_stale_seconds=max_stale_seconds,
        max_ticks=max_ticks, timeout_s=timeout_s)
    out["read_performed"] = True
    out["historical_only_ok"] = True
    return out


def main(argv=None) -> int:
    """CLI: DISABLED by default. Prints metadata-only status + provenance (never prices, never the raw login).
    ``--activate`` is required to perform a real read; the real MetaTrader5 module is imported lazily only then."""
    import argparse
    import json

    p = argparse.ArgumentParser(
        description="Gated, historical-only read-only #50 tick export (DISABLED by default).")
    p.add_argument("--symbol", required=True)
    p.add_argument("--start", required=True, help="UTC 'Z' instant, inclusive")
    p.add_argument("--end", required=True, help="UTC 'Z' instant, exclusive (half-open)")
    p.add_argument("--offset-seconds", type=int, required=True,
                   help="broker-server UTC offset from APPROVED timezone evidence (no default)")
    p.add_argument("--commit", required=True)
    p.add_argument("--activate", action="store_true",
                   help="perform the real read (requires MetaTrader5 on this host); omitted => DISABLED, no read")
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--stale", type=int, default=60)
    p.add_argument("--max-ticks", type=int, default=DEFAULT_MAX_TICKS)
    p.add_argument("--timeout", type=float, default=30.0)
    args = p.parse_args(argv)

    client = None
    if args.activate:
        import MetaTrader5 as client  # noqa: F811 - lazy, only on activation; never imported at module scope

    try:
        out = run_historical_tick_export(
            symbol=args.symbol, start_utc=args.start, end_utc=args.end,
            server_utc_offset_seconds=args.offset_seconds, code_commit=args.commit,
            mt5_client=client, activate=args.activate,
            expected_step_seconds=args.step, max_stale_seconds=args.stale,
            max_ticks=args.max_ticks, timeout_s=args.timeout)
    except TickExportError as exc:
        print(json.dumps({"status": "REFUSED", "error": type(exc).__name__, "detail": str(exc)}))
        return 2

    status = out.get("status")
    print(json.dumps({"status": status, "read_performed": out.get("read_performed", False),
                      "provenance": out.get("provenance")}, default=str)[:4000])
    return 0 if status in ("OK", "EMPTY", "INCOMPLETE") else 1   # DISABLED => rc=1 (not activated)


__all__ = ["run_historical_tick_export", "HistoricalOnlyError", "DEFAULT_MAX_SPAN_SECONDS", "main"]


if __name__ == "__main__":   # pragma: no cover
    raise SystemExit(main())
