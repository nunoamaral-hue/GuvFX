"""Real read-only HISTORICAL MT5 tick adapter for TIM IS6FX #50 (GFX-TIM-IS6-50-TICKS, ADR-0140).

The concrete transport that satisfies the ``tim_is6_50_tick_export.export_ticks`` transport contract against a REAL
MetaTrader5 terminal: ``account_snapshot()`` and ``copy_ticks_range(symbol, start_utc, end_utc, max_ticks,
timeout_s)``. It is the "missing wiring" below the #729 orchestration layer, which ships only a synthetic fake
transport; this module is the adapter that would drive a live terminal under an operator-gated step.

> **Prepared, NOT wired.** No live MT5 read happens on import or in the tests. The real ``MetaTrader5`` module is
> NEVER imported at module scope; an operator injects a live client (``mt5_client=MetaTrader5``) only under a
> SEPARATE Sponsor-gated step with FRESH UTC bounds. The tests inject a FAKE MT5 and run with no external network.

Design (fail-closed; a narrow transport, not a policy layer):
  * **Identity binding** — the #50 ``(login, server, trade_mode)`` is read from ``account_info()`` and verified
    constant-time BEFORE any tick read; the raw login is compared and DISCARDED (never logged). Every tick
    response carries the identity echo that ``export_ticks`` re-verifies.
  * **Symbol binding** — only a VERIFIED broker-native symbol (``EURUSD.std``) is read; anything else is refused.
  * **Bounded request/response** — an explicit positive ``timeout_s`` and a hard ``max_ticks`` cap; a response
    exceeding the cap sets ``truncated=1`` so the caller fails closed (ticks are NEVER silently dropped).
  * **Sealed EURUSD window** — a EURUSD interval overlapping the registered forward window is refused here too
    (defense in depth), so no real read can touch the sealed window even if the adapter is driven directly.
  * **Broker-server <-> UTC time** — MT5 reports a tick's ``time_msc`` in BROKER-SERVER time (evidenced:
    ``docs/evidence/broker_timezone_evidence_v1.md`` summer UTC+3; ``..._v2_winter.md`` winter UTC+2 for the
    observed demo). The offset is DST-dependent and PER-BROKER, so it is NEVER hardcoded: an explicit,
    evidence-sourced ``server_utc_offset_seconds`` is REQUIRED. The adapter maps UTC request bounds -> server
    wall-clock for the MT5 call and each returned ``time_msc`` -> true UTC. A span that would cross a DST change
    needs a per-interval offset and is the caller's responsibility (one offset is applied uniformly here).
  * **Same-millisecond ticks** — MT5 CAN return distinct ticks that share a ``time_msc`` (ms is coarser than tick
    arrival in a fast market). The adapter PRESERVES every one: source order is kept and a monotonic ``seq`` is
    attached; it never collapses, reorders, or drops. The ms-keyed quote contract in ``export_ticks`` then
    dedupes byte-identical ticks and FAILS CLOSED (never silently) on a same-ms price conflict. Preserving
    same-ms DISTINCT-price ticks END TO END needs an approved within-ms-ordinal contract extension (see the
    operator doc); that is a separate PM-gated decision, not taken here.
  * **No order path** — only ``account_info`` and ``copy_ticks_range`` are ever called; nothing selects, sizes,
    places, or approves any order, and nothing mutates terminal/MarketWatch state.
"""
from __future__ import annotations

import datetime as _dt
import numbers

from . import tim_bid_ask_quote_contract_v1 as QC
from .tim_is6_50_sealed_capture import EXPECTED_LOGIN, SERVER_IDENTITY, _ct_eq
from .tim_is6_50_tick_export import (
    DEFAULT_MAX_TICKS,
    VERIFIED_SYMBOLS,
    BoundsError,
    IdentityMismatchError,
    ResponseLimitError,
    SealedWindowError,
    SymbolError,
    TickExportError,
    TransportError,
    _overlaps_sealed,
)

# COPY_TICKS_INFO selects ticks with Bid/Ask changes only (a bid/ask QUOTE series), never trade ticks whose
# bid/ask can be stale. The real MT5 module exposes mt5.COPY_TICKS_INFO; the fake mirrors it.
_SOURCE_TIME_BASIS = "broker_server"
SOURCE_TIME_BASIS = _SOURCE_TIME_BASIS

# Reverse map broker-native -> canonical, so the per-call symbol (already broker-native, as export_ticks passes
# it) is validated against the verified set and the sealed-window gate can be scoped to EURUSD.
_NATIVE_TO_CANONICAL = {m["broker_native"]: c for c, m in VERIFIED_SYMBOLS.items()}


def _as_int(value):
    """Python int from an int or numpy integer; None for anything else (bools are rejected)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, numbers.Integral):
        return int(value)
    return None


def _passthrough_price(value):
    """Normalise a numpy float to a Python float; pass non-numbers (None/garbage) through unchanged so the
    quote contract in export_ticks rejects a missing/invalid side rather than this transport masking it."""
    if isinstance(value, bool):
        return value
    if isinstance(value, numbers.Real):
        return float(value)
    return value


class Mt5TickAdapter:
    """A read-only historical tick transport backed by an injected MetaTrader5-like client.

    ``mt5_client`` must expose ``account_info()``, ``copy_ticks_range(symbol, date_from, date_to, flags)``,
    ``last_error()`` and the ``COPY_TICKS_INFO`` constant (the real ``MetaTrader5`` module does; tests inject a
    fake). ``server_utc_offset_seconds`` is the broker-server clock's offset from UTC for the requested span,
    taken from APPROVED timezone evidence for that broker+season (never inferred here)."""

    def __init__(self, mt5_client, *, server_utc_offset_seconds: int,
                 expected_login: str = EXPECTED_LOGIN) -> None:
        if mt5_client is None:
            raise TransportError("an MT5 client is required")
        if isinstance(server_utc_offset_seconds, bool) or not isinstance(server_utc_offset_seconds, int):
            raise BoundsError("server_utc_offset_seconds must be an explicit integer from approved timezone "
                              "evidence (no default; the IS6-Live winter offset is not yet established in-repo)")
        self._mt5 = mt5_client
        self._offset_s = int(server_utc_offset_seconds)
        self._expected_login = expected_login

    # -- transport contract -----------------------------------------------------------------------------------
    def account_snapshot(self) -> dict:
        try:
            acc = self._mt5.account_info()
        except Exception as exc:  # any terminal/read failure -> fail closed, never a pass
            raise TransportError(f"account_info failed: {type(exc).__name__}") from exc
        if acc is None:
            raise TransportError(f"account_info returned no account ({self._last_error()})")
        login = getattr(acc, "login", None)
        server = getattr(acc, "server", None)
        trade_mode = getattr(acc, "trade_mode", None)
        if login is None or server is None or trade_mode is None:
            raise TransportError("account_info is missing login/server/trade_mode")
        tm = _as_int(trade_mode)
        return {"ok": True, "account_login": str(login), "account_server": str(server),
                "trade_mode": tm if tm is not None else trade_mode}

    def copy_ticks_range(self, *, symbol, start_utc, end_utc, max_ticks, timeout_s) -> dict:
        # 1. bounded request
        if isinstance(max_ticks, bool) or not isinstance(max_ticks, int) or not (1 <= max_ticks <= DEFAULT_MAX_TICKS + 1):
            raise BoundsError(f"max_ticks must be 1..{DEFAULT_MAX_TICKS + 1}")
        if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
            raise BoundsError("an explicit positive timeout_s is required")
        # 2. symbol binding (export_ticks passes the broker-native symbol)
        canonical = _NATIVE_TO_CANONICAL.get(symbol)
        if canonical is None:
            raise SymbolError(f"symbol {symbol!r} is not a verified broker-native symbol")
        # 3. bounds -> epoch seconds, half-open
        try:
            start_sec = QC._epoch_instant(start_utc, "start_utc", "mt5")
            end_sec = QC._epoch_instant(end_utc, "end_utc", "mt5")
        except QC.ContractError as exc:
            raise BoundsError(str(exc)) from exc
        if not (start_sec < end_sec):
            raise BoundsError("half-open [start, end) requires start < end")
        # 4. SEALED EURUSD window (defense in depth; export_ticks also refuses before calling this)
        if canonical == "EURUSD" and _overlaps_sealed(start_sec, end_sec):
            raise SealedWindowError("EURUSD interval overlaps the sealed forward window (adapter barrier)")
        # 5. identity BEFORE the read (fail closed); echo re-verified by export_ticks
        echo = self._verified_echo()
        # 6. UTC bounds -> broker-server wall-clock datetimes for the MT5 call
        from_dt = self._server_wall_clock(start_sec)
        to_dt = self._server_wall_clock(end_sec)
        flags = self._tick_flag()
        # 7. the read -- only INFO (bid/ask) ticks; a None result is a failure, not an empty range
        try:
            raw = self._mt5.copy_ticks_range(symbol, from_dt, to_dt, flags)
        except Exception as exc:
            raise TransportError(f"copy_ticks_range failed: {type(exc).__name__}") from exc
        if raw is None:
            raise TransportError(f"copy_ticks_range returned no data ({self._last_error()})")
        # 8. bounded response: slice to the cap, flag truncation (never silently drop). Guard BOTH len() and the
        #    slice so a len-able-but-not-sliceable result (dict -> KeyError, set -> TypeError) also fails closed.
        try:
            total = len(raw)
            served = raw[:max_ticks]
        except (TypeError, KeyError) as exc:
            raise TransportError("copy_ticks_range result is not a sliceable sequence") from exc
        truncated = total > max_ticks
        # 9. convert broker-server ms -> UTC ms; preserve source order + same-ms distinctness via seq
        ticks = []
        for seq, rec in enumerate(served):
            try:
                tmsc = rec["time_msc"]
                bid = rec["bid"]
                ask = rec["ask"]
            except (KeyError, IndexError, TypeError, ValueError) as exc:
                # ValueError: a real numpy.void record raises ValueError('no field of name ...') on a missing field.
                raise TransportError(f"tick[{seq}] is missing a field ({type(exc).__name__})") from exc
            ms = _as_int(tmsc)
            if ms is None:
                raise TransportError(f"tick[{seq}].time_msc is not an integer epoch-millisecond value")
            ticks.append({"time_msc": ms - self._offset_s * 1000,
                          "bid": _passthrough_price(bid), "ask": _passthrough_price(ask), "seq": seq})
        return {"ok": True, "symbol": symbol, "ticks": ticks, "truncated": truncated,
                "source_time_basis": _SOURCE_TIME_BASIS, "server_utc_offset_seconds": self._offset_s, **echo}

    # -- internals --------------------------------------------------------------------------------------------
    def _verified_echo(self) -> dict:
        snap = self.account_snapshot()
        if not _ct_eq(snap["account_login"], self._expected_login):
            raise IdentityMismatchError("MT5 account login does not match the pinned #50 binding")
        if not _ct_eq(snap["account_server"], SERVER_IDENTITY):
            raise IdentityMismatchError("MT5 account server does not match the pinned #50 binding")
        tm = snap["trade_mode"]
        if isinstance(tm, bool) or not isinstance(tm, int):
            raise IdentityMismatchError("MT5 trade_mode is not an integer")
        return {"account_login": snap["account_login"], "account_server": snap["account_server"],
                "trade_mode": tm}

    def _server_wall_clock(self, utc_epoch_sec: float) -> _dt.datetime:
        # MT5 compares the passed datetime against its server-time clock, so hand it a NAIVE datetime whose
        # wall-clock equals (UTC + offset). Returned time_msc is corrected back by the same offset.
        server_epoch = utc_epoch_sec + self._offset_s
        return _dt.datetime.fromtimestamp(server_epoch, _dt.timezone.utc).replace(tzinfo=None)

    def _tick_flag(self):
        flag = getattr(self._mt5, "COPY_TICKS_INFO", None)
        if flag is None:
            raise TransportError("MT5 client does not expose COPY_TICKS_INFO")
        return flag

    def _last_error(self) -> str:
        try:
            return str(self._mt5.last_error())
        except Exception:
            return "unknown"


__all__ = ["Mt5TickAdapter", "SOURCE_TIME_BASIS"]
