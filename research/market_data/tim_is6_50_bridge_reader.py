"""Concrete read-only reader adapting the EXISTING count-based IS6FX #50 bridge routes into the #734 pilot
reader contract (GFX-TIM-IS6-50-BRIDGE-READER, ADR-0142). READ-ONLY, gated, additive.

The deployed :8807 bridge does NOT implement ``copy_rates_range`` (``POST /mt5/history/rates/export``); it
exposes the COUNT-BASED ``/mt5/snapshots/account`` + ``/mt5/snapshots/rates`` (``copy_rates_from_pos`` with the
opt-in ``bind_identity=1`` echo) — see ``tim_is6_50_sealed_capture`` and ``tim_is6_50_live_bridge_transport``.
This adapter supplies the bounded historical read the #734 pilot needs by mapping that count-based transport
into the pilot's reader contract WITHOUT adding a bridge route:

    reader.probe_identity() -> bytes                    (an identity/health probe; JSON)
    reader.export_rates(request_bytes: bytes) -> bytes  (one v2 ``copy_rates_range`` page; JSON)

It reuses the proven bounded-paging + identity-echo discipline of the sealed capture: newest->oldest count
paging with an overlap, per-page identity echo verified fail-closed, IN-WINDOW COMPLETED bars only, conflicting
(moving) overlap bars fail closed, hard page/row/timeout caps and zero failed pages. It NEVER fills a missing
minute (the pilot surfaces the gap), and the response is bound to the pinned Live #50 / broker-native identity
three times over (account snapshot, per-page echo, and the assembled response the pilot re-verifies).

**Prepared, NOT wired.** The bridge ``transport`` (``account_snapshot()`` / ``rates(...)``) is INJECTED. This
module performs no live call on import and none in its tests (a fake in-process bridge drives it; no transport
performs any network). A real read is a SEPARATE Sponsor-gated step: an operator wires
``tim_is6_50_live_bridge_transport.LiveBridgeTransport`` to the :8807 origin (agent token from the bridge launch
context, never a CLI argument or log) and passes the resulting reader to
``tim_is6_50_xauusd_pilot.acquire_pilot_batch``. Nothing here schedules, trades, retrieves real data on its own,
or signs.
"""
from __future__ import annotations

import datetime as _dt
import hmac
import json
import math
from decimal import ROUND_HALF_EVEN, Decimal

from . import tim_instrument_registry as REG
from . import tim_session_calendar as CAL

# Bounded-paging budget (all hard-capped; the bridge itself also caps count at 1000).
DEFAULT_PAGE_ROWS = 1000
DEFAULT_MAX_PAGES = 64
DEFAULT_OVERLAP_ROWS = 2
DEFAULT_MAX_FAILED_PAGES = 0

_Q18 = Decimal(10) ** -18
_SNAPSHOT_FIELDS = ("account_login", "account_server", "trade_mode")
# Identity fields of the copy_rates_range request that must echo the pinned instrument.
_REQUEST_ECHO = ("source_id", "account_scope", "canonical_symbol", "broker_native_symbol", "timeframe",
                 "representation", "price_basis")


class BridgeReaderError(Exception):
    """Base for a fail-closed bridge-reader failure. The reader never returns on an uncertain read."""


class BridgeRequestError(BridgeReaderError):
    """The ``copy_rates_range`` request does not match the pinned instrument identity or a valid window."""


class BridgeIdentityError(BridgeReaderError):
    """An account snapshot or a rates page did not echo the pinned Live #50 / broker-native identity."""


class BridgeIntegrityError(BridgeReaderError):
    """A malformed bar, a conflicting (moving) overlap bar, or page/transport failures beyond tolerance."""


class BridgeCoverageError(BridgeReaderError):
    """The bounded page budget was exhausted before the requested window start could be reached."""


def _ct_eq(a, b) -> bool:
    """Constant-time, total string equality (never raises)."""
    return hmac.compare_digest(str(a).encode("utf-8"), str(b).encode("utf-8"))


def _min_iso(epoch_min: int) -> str:
    return _dt.datetime.fromtimestamp(epoch_min * 60, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:00Z")


def _canon_price(value) -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BridgeIntegrityError("bar price is not a number")
    if not math.isfinite(value):
        raise BridgeIntegrityError("bar price is not finite")
    return format(Decimal(str(value)).quantize(_Q18, rounding=ROUND_HALF_EVEN), "f")


def _loads(b):
    if isinstance(b, (bytes, bytearray)):
        b = b.decode("utf-8")
    return json.loads(b)


def _dumps(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


class Is6Live50BridgeReader:
    """Adapt the count-based #50 bridge transport into the pilot reader contract for one approved instrument.

    ``transport`` exposes ``account_snapshot()`` and ``rates(symbol, timeframe, count, start_pos, timeout_s)``
    (``tim_is6_50_live_bridge_transport.LiveBridgeTransport`` against the :8807 origin, or a fake bridge in
    tests). ``spec`` is an approved ``InstrumentSpec`` (default XAUUSD). ``expected_login`` is the pinned Live
    #50 login — compared constant-time and NEVER persisted, returned, or logged.
    """

    def __init__(self, transport, *, spec=None, expected_login, timeout_s,
                 page_rows: int = DEFAULT_PAGE_ROWS, max_pages: int = DEFAULT_MAX_PAGES,
                 overlap_rows: int = DEFAULT_OVERLAP_ROWS, max_failed_pages: int = DEFAULT_MAX_FAILED_PAGES):
        self._t = transport
        self._spec = spec or REG.XAUUSD
        if not isinstance(expected_login, str) or not expected_login:
            raise BridgeReaderError("expected_login is required (identity binding fails closed)")
        self._login = expected_login
        if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
            raise BridgeReaderError("an explicit positive timeout_s is required")
        self._timeout = float(timeout_s)
        if not isinstance(page_rows, int) or not (1 <= page_rows <= DEFAULT_PAGE_ROWS):
            raise BridgeReaderError(f"page_rows must be 1..{DEFAULT_PAGE_ROWS}")
        if not isinstance(max_pages, int) or not (1 <= max_pages <= DEFAULT_MAX_PAGES):
            raise BridgeReaderError(f"max_pages must be 1..{DEFAULT_MAX_PAGES}")
        if not isinstance(overlap_rows, int) or not (0 <= overlap_rows < page_rows):
            raise BridgeReaderError("overlap_rows must be 0..page_rows-1")
        if not isinstance(max_failed_pages, int) or max_failed_pages < 0:
            raise BridgeReaderError("max_failed_pages must be a non-negative integer")
        self._page_rows = page_rows
        self._max_pages = max_pages
        self._overlap = overlap_rows
        self._max_failed = max_failed_pages
        self._trade_mode = None  # bound at the identity snapshot; the whole read is guarded by it

    # ---- identity probe ------------------------------------------------------------------------------------
    def _verify_snapshot(self, snap, *, phase: str) -> int:
        if not isinstance(snap, dict):
            raise BridgeIdentityError(f"{phase} snapshot is not an object")
        if snap.get("ok") is False:
            raise BridgeIdentityError(f"{phase} snapshot is not ok")
        for f in _SNAPSHOT_FIELDS:
            if f not in snap:
                raise BridgeIdentityError(f"{phase} snapshot is missing an identity field")
        if not _ct_eq(snap["account_login"], self._login):
            raise BridgeIdentityError(f"{phase} snapshot login does not match the pinned Live #50 binding")
        if not _ct_eq(snap["account_server"], self._spec.server_identity):
            raise BridgeIdentityError(f"{phase} snapshot server does not match the pinned binding")
        tm = snap["trade_mode"]
        if isinstance(tm, bool) or not isinstance(tm, int):
            raise BridgeIdentityError(f"{phase} snapshot trade_mode is not an integer")
        if tm != 2:
            raise BridgeIdentityError(f"{phase} snapshot is not a REAL/LIVE (trade_mode=2) account")
        return tm

    def _verify_page_identity(self, page, *, trade_mode: int) -> None:
        if not isinstance(page, dict) or page.get("ok") is not True:
            raise BridgeIntegrityError("rates page is not ok")
        for f in _SNAPSHOT_FIELDS:
            if f not in page:
                raise BridgeIdentityError("rates page is missing the identity echo (bind_identity required)")
        if not _ct_eq(page["account_login"], self._login):
            raise BridgeIdentityError("rates page login does not match the pinned Live #50 binding")
        if not _ct_eq(page["account_server"], self._spec.server_identity):
            raise BridgeIdentityError("rates page server does not match the pinned binding")
        ptm = page["trade_mode"]
        if isinstance(ptm, bool) or not isinstance(ptm, int) or ptm != trade_mode:
            raise BridgeIdentityError("rates page trade_mode drifted from the account snapshot")
        if page.get("symbol") != self._spec.broker_native_symbol:
            raise BridgeIdentityError("rates page symbol is not the approved broker-native mapping")
        if str(page.get("timeframe", "")).upper() != self._spec.timeframe:
            raise BridgeIdentityError("rates page timeframe is not the approved timeframe")

    def probe_identity(self) -> bytes:
        """Identity/health probe: read ``/mt5/snapshots/account`` and confirm SYMBOL PRESENCE with a single
        bounded ``count=1`` page whose identity echo must bind to the same pinned terminal. Returns the probe
        in the pilot's shape; raises fail-closed on any drift (the raw login never appears in the output)."""
        tm = self._verify_snapshot(self._t.account_snapshot(), phase="probe")
        page = self._t.rates(symbol=self._spec.broker_native_symbol, timeframe=self._spec.timeframe,
                             count=1, start_pos=0, timeout_s=self._timeout)
        self._verify_page_identity(page, trade_mode=tm)  # a missing symbol => bridge not-ok => fail closed
        self._trade_mode = tm  # bind ONLY after the full identity + symbol-presence check passes
        probe = {"source_id": self._spec.source_id, "account_scope": self._spec.account_scope,
                 "server_identity": self._spec.server_identity,
                 "broker_native_symbol": self._spec.broker_native_symbol,
                 "canonical_symbol": self._spec.canonical_symbol,
                 "connected": True, "symbol_present": True, "trade_mode": tm}
        return _dumps(probe)

    # ---- export: satisfy a copy_rates_range request via bounded count-based paging --------------------------
    def _validate_request(self, req) -> tuple:
        if not isinstance(req, dict):
            raise BridgeRequestError("request is not an object")
        if req.get("operation") != "copy_rates_range":
            raise BridgeRequestError("request operation must be copy_rates_range")
        for f in _REQUEST_ECHO:
            if req.get(f) != getattr(self._spec, f):
                raise BridgeRequestError(f"request {f} does not match the pinned instrument")
        s, e = req.get("range_start_utc"), req.get("range_end_utc")
        try:
            smin, emin = CAL._epoch_min(s), CAL._epoch_min(e)
        except Exception as exc:  # non-minute-aligned / malformed instant
            raise BridgeRequestError("request window is not a minute-aligned UTC range") from exc
        if emin <= smin:
            raise BridgeRequestError("request window must be a non-empty half-open range")
        return smin, emin

    def _raw_bar(self, m: int, bar: dict) -> dict:
        tv = bar.get("tick_volume", bar.get("volume"))
        if tv is None:
            tv = 0
        if isinstance(tv, bool) or not isinstance(tv, (int, float)) or not math.isfinite(tv) or tv < 0:
            raise BridgeIntegrityError("bar tick_volume is negative or not a number")
        for k in ("open", "high", "low", "close"):
            if k not in bar:
                raise BridgeIntegrityError("bar is missing an OHLC field")
        return {"event_start_utc": _min_iso(m), "event_end_utc": _min_iso(m + 1),
                "open": _canon_price(bar["open"]), "high": _canon_price(bar["high"]),
                "low": _canon_price(bar["low"]), "close": _canon_price(bar["close"]), "tick_volume": int(tv)}

    def export_rates(self, request_bytes) -> bytes:
        """Return one ``copy_rates_range``-shaped response for the requested window, assembled from bounded
        count-based pages. In-window COMPLETED bars only; missing minutes are NOT filled (the pilot surfaces the
        gap). Identity-echo and integrity failures fail closed. The EXACT pilot window is enforced by the pilot
        BEFORE this is ever called; this method additionally binds the request to the pinned instrument."""
        req = _loads(request_bytes)
        smin, emin = self._validate_request(req)
        if self._trade_mode is None:  # standalone call (the pilot probes first); bind identity now
            self._trade_mode = self._verify_snapshot(self._t.account_snapshot(), phase="export")
        tm = self._trade_mode

        merged: dict[int, dict] = {}
        start_pos = 0
        pages = 0
        failed = 0
        reached_start = False
        end_of_history = False
        stride = max(1, self._page_rows - self._overlap)

        while pages < self._max_pages and not reached_start and not end_of_history:
            try:
                page = self._t.rates(symbol=self._spec.broker_native_symbol, timeframe=self._spec.timeframe,
                                     count=self._page_rows, start_pos=start_pos, timeout_s=self._timeout)
            except Exception as exc:  # transport/timeout failure -> retry the SAME position; fail closed on budget
                failed += 1
                pages += 1
                if failed > self._max_failed:
                    raise BridgeIntegrityError(f"{failed} failed pages exceeds tolerance") from exc
                continue  # do NOT advance start_pos: a transient failure must never silently skip positions
            pages += 1
            self._verify_page_identity(page, trade_mode=tm)
            data = page.get("data")
            if not isinstance(data, list):
                raise BridgeIntegrityError("rates page data is not a list")
            if not data:
                end_of_history = True
                break
            for bar in data:
                t = bar.get("time")
                if not isinstance(t, int) or isinstance(t, bool) or t % 60 != 0:
                    raise BridgeIntegrityError("bar time is not a minute-aligned epoch second")
                m = t // 60
                if m >= emin:
                    continue  # out of window (future / incomplete relative to the requested range) -> skip
                if m < smin:
                    reached_start = True  # paged past the requested window start
                    continue
                raw = self._raw_bar(m, bar)
                if m in merged:
                    if _dumps(merged[m]) == _dumps(raw):
                        continue  # idempotent overlap re-read
                    raise BridgeIntegrityError(f"conflicting bars for minute {_min_iso(m)} across pages")
                merged[m] = raw
            start_pos += stride

        if not reached_start and not end_of_history and pages >= self._max_pages:
            raise BridgeCoverageError("page cap reached before the requested window start was reached")

        bars = [merged[m] for m in sorted(merged)]
        resp = {"schema_version": "2.0", "source_id": self._spec.source_id,
                "account_scope": self._spec.account_scope, "canonical_symbol": self._spec.canonical_symbol,
                "broker_native_symbol": self._spec.broker_native_symbol, "timeframe": self._spec.timeframe,
                "representation": self._spec.representation, "price_basis": self._spec.price_basis,
                "provenance": "NATIVE", "range_start_utc": req["range_start_utc"],
                "range_end_utc": req["range_end_utc"], "range_semantics": "[start,end)",
                "bar_count": len(bars), "bars": bars}
        return _dumps(resp)


def make_live_bridge_reader(*, base_url: str, agent_token: str, timeout_s: float, spec=None,
                            expected_login: str, http_get=None):
    """Operator helper (NOT wired): build the concrete reader over the live :8807 bridge transport. Performs no
    network on construction. The caller is responsible for the Sponsor gate; the agent token comes from the
    bridge launch context, never a CLI argument or a log."""
    from . import tim_is6_50_live_bridge_transport as LBT
    transport = LBT.LiveBridgeTransport(base_url=base_url, agent_token=agent_token, timeout_s=timeout_s,
                                        http_get=http_get)
    return Is6Live50BridgeReader(transport, spec=spec or REG.XAUUSD, expected_login=expected_login,
                                 timeout_s=timeout_s)
