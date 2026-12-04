"""Live MT5-bridge transport for the TIM IS6FX #50 sealed capture (GFX-TIM-IS6-50-SEAL, ADR-0140).

An authenticated, READ-ONLY HTTP client to the #50 bridge that satisfies the transport contract the capture
library expects: ``account_snapshot()`` and ``rates(symbol, timeframe, count, start_pos, timeout_s)``.

> **Wired but DISABLED by default.** The one-shot runner's ``--source live-bridge`` connects this transport, but
> only after explicit operator activation (``--activate-live-read``), a provisioned ``--bridge-url``, the agent
> token in ``$GUVFX_AGENT_TOKEN`` (never a CLI argument), the pinned #50 binding and an approved calendar pin --
> every precondition validated BEFORE any transport is constructed, so a failed preflight makes zero network calls.
> The real live read against a real bridge remains a SEPARATE Sponsor-gated operator step (fresh UTC bounds,
> provisioned host). This module performs no live call on import and none in its tests.

Design (fail-closed):
  * **Authentication** — every request sends the mandatory ``X-GuvFX-Agent-Token`` header; a missing/blank token
    or base URL fails at construction. (The bridge's own token check is constant-time and fail-closed server-side.)
  * **Bounded paging** — ``count`` is capped at <= 1000 (the bridge's own cap); an out-of-range ``count``/
    ``start_pos`` is refused before any request.
  * **Timeouts** — an explicit positive timeout is required and passed to every request.
  * **Identity echo** — rates are always requested with ``bind_identity=1``; the per-page identity the bridge
    echoes is verified by the capture library (this transport only transports; it never relaxes that check).
  * **Transport/HTTP/parse failures** raise ``LiveBridgeError``; the capture driver counts them as failed pages
    (zero tolerated by default). No bar rows or prices are logged here.

``http_get`` is injectable so tests drive a fake in-process bridge with external network disabled; the default
uses ``urllib`` and is never exercised by the tests.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Callable
from urllib.parse import urlencode

AGENT_TOKEN_HEADER = "X-GuvFX-Agent-Token"
DEFAULT_MAX_COUNT = 1000
_ALLOWED_SCHEMES = ("http://", "https://")
# A <=1000-bar M1 metadata page is far smaller than this; cap the default read to fail closed on a flood.
_MAX_BODY_BYTES = 4 * 1024 * 1024


class LiveBridgeError(RuntimeError):
    """A fail-closed live-bridge transport failure (auth, transport, HTTP status, or malformed response)."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse to follow HTTP redirects: a 3xx must surface as a non-200 (fail closed), never silently re-send the
    agent token to another host nor accept a different host's body as the pinned bridge's."""

    def redirect_request(self, *args, **kwargs):
        return None


def _urllib_get(url: str, headers: dict, timeout_s: float):
    """Default HTTP GET via urllib with redirects REFUSED and the body size BOUNDED. Only ever used against a real
    bridge; the test suite injects a fake and runs with external network disabled, so this is not exercised there."""
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers=headers, method="GET")  # noqa: S310 - scheme validated in __init__
    try:
        with opener.open(req, timeout=timeout_s) as resp:
            status = getattr(resp, "status", None) or resp.getcode()
            body = resp.read(_MAX_BODY_BYTES + 1)
    except urllib.error.HTTPError as exc:   # a refused 3xx or any 4xx/5xx -> surface the status, fail closed
        return exc.code, b""
    if len(body) > _MAX_BODY_BYTES:
        raise LiveBridgeError("bridge response exceeded the maximum body size")
    return status, body


class LiveBridgeTransport:
    def __init__(self, *, base_url: str, agent_token: str, timeout_s: float,
                 http_get: Callable[[str, dict, float], tuple] | None = None,
                 max_count: int = DEFAULT_MAX_COUNT) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise LiveBridgeError("base_url is required")
        if not base_url.startswith(_ALLOWED_SCHEMES):
            raise LiveBridgeError("base_url must be an http(s) URL")
        if not isinstance(agent_token, str) or not agent_token:
            raise LiveBridgeError("agent token is required (authentication fails closed)")
        if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
            raise LiveBridgeError("an explicit positive timeout_s is required")
        if not isinstance(max_count, int) or not (1 <= max_count <= DEFAULT_MAX_COUNT):
            raise LiveBridgeError(f"max_count must be 1..{DEFAULT_MAX_COUNT}")
        self._base = base_url.rstrip("/")
        self._token = agent_token
        self._timeout_default = float(timeout_s)
        self._http_get = http_get or _urllib_get
        self._max_count = max_count

    def _get_json(self, path: str, params: dict, timeout_s: float) -> dict:
        if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
            raise LiveBridgeError("an explicit positive timeout_s is required")
        url = self._base + path
        if params:
            url = url + "?" + urlencode(params)
        headers = {AGENT_TOKEN_HEADER: self._token, "Accept": "application/json"}
        try:
            status, body = self._http_get(url, headers, timeout_s)
        except LiveBridgeError:
            raise
        except Exception as exc:  # timeout / connection / anything -> a failed page, never a leak
            raise LiveBridgeError(f"transport failure: {type(exc).__name__}") from exc
        if status != 200:
            raise LiveBridgeError(f"bridge returned HTTP {status}")
        try:
            text = body.decode("utf-8") if isinstance(body, (bytes, bytearray)) else body
            obj = json.loads(text)
        except Exception as exc:
            raise LiveBridgeError("bridge response was not valid JSON") from exc
        if not isinstance(obj, dict):
            raise LiveBridgeError("bridge response was not a JSON object")
        return obj

    def account_snapshot(self) -> dict:
        return self._get_json("/mt5/snapshots/account", {}, self._timeout_default)

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s) -> dict:
        if isinstance(count, bool) or not isinstance(count, int) or not (1 <= count <= self._max_count):
            raise LiveBridgeError(f"count must be 1..{self._max_count} (bounded paging)")
        if isinstance(start_pos, bool) or not isinstance(start_pos, int) or start_pos < 0:
            raise LiveBridgeError("start_pos must be a non-negative integer")
        params = {"symbol": symbol, "timeframe": timeframe, "count": count, "start_pos": start_pos,
                  "bind_identity": 1}
        return self._get_json("/mt5/snapshots/rates", params, timeout_s)

    def rates_range(self, *, symbol, timeframe, date_from, date_to, timeout_s) -> dict:
        """Date-bounded historical read: GET /mt5/snapshots/rates_range, identity echo always requested.

        ``date_from``/``date_to`` are epoch SECONDS on the clock the bridge expects; this transport only transports
        them and performs no timezone arithmetic. Fail closed on non-integer or non-increasing bounds before any
        request. Every pilot-scope constraint (account, symbol, per-timeframe bounds) is the governed caller's
        responsibility, applied before this is called. The shared ``rates`` (count/position) path is untouched."""
        if isinstance(date_from, bool) or isinstance(date_to, bool) \
                or not isinstance(date_from, int) or not isinstance(date_to, int):
            raise LiveBridgeError("date_from and date_to must be integer epoch seconds")
        if date_from >= date_to:
            raise LiveBridgeError("date_from must be strictly less than date_to")
        params = {"symbol": symbol, "timeframe": timeframe, "date_from": date_from,
                  "date_to": date_to, "bind_identity": 1}
        return self._get_json("/mt5/snapshots/rates_range", params, timeout_s)
