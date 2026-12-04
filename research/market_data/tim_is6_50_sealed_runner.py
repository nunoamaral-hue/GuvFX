"""Explicit, MANUALLY-INVOKED one-shot runner for the TIM IS6FX #50 sealed opening capture (GFX-TIM-IS6-50-SEAL,
ADR-0140).

This is the single, deliberate entrypoint that wires the merged capture LIBRARY (``tim_is6_50_sealed_capture``)
to a transport, a sealed store and the approved session-calendar pin, and runs ONE capture. It is not a schedule
and starts nothing on its own; an operator invokes it once with explicit arguments.

It requires, and fails closed without, all of:
  * an explicit, minute-aligned, EXCLUSIVE ``--cutoff-utc`` and an explicit ``--as-of-utc`` completed-bar anchor;
  * an explicit confirmation of the approved #50 account/server/symbol binding (``--confirm-binding``) that must
    equal the pinned binding;
  * bounded requests (``--page-rows`` <=1000, ``--max-pages`` <=64, a positive ``--timeout-s``; failed pages
    tolerated is fixed at 0 and is deliberately NOT an operator knob);
  * a configured, absolute, repo-external sealed destination (``--sealed-root``);
  * an approved calendar pin and id.

Output is METADATA ONLY (coverage verdict, counts, hashes, bounds, reason codes) -- never a bar row or price.

SOURCES. ``synthetic`` (default) uses deterministic fabricated bars -- no network, MT5, broker, or live read.
``live-bridge`` is wired to the merged ``tim_is6_50_live_bridge_transport`` but is **DISABLED by default**: it
requires EXPLICIT operator activation (``--activate-live-read``), a ``--bridge-url`` whose full endpoint (scheme +
host + effective port) is PINNED by the ``GUVFX_BRIDGE_ALLOWED_ENDPOINT`` environment variable and must be
**https** (authenticated transport), so the credential can never be sent to a non-approved host, a different port,
or in cleartext; and the agent token in the ``GUVFX_AGENT_TOKEN`` environment variable (never a CLI argument).
EVERY live precondition is checked by ``_live_preflight`` BEFORE any transport is constructed -- the endpoint is
pinned before the token is even read -- so a failed preflight makes ZERO network calls. The token is never printed
nor placed in output/receipts. Tests exercise both sources against injected fixtures with external network
disabled; this module performs no live read in its tests.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from urllib.parse import urlsplit

from . import config as CFG
from . import tim_calendar_pin_store as PIN
from . import tim_is6_50_sealed_capture as C
from . import tim_is6_50_sealed_store as S
from . import tim_session_calendar as CAL

# The approved binding the operator must confirm verbatim (identifiers already public in-repo; no secret).
APPROVED_BINDING = ":".join([C.ACCOUNT_SCOPE, C.EXPECTED_LOGIN, C.SERVER_IDENTITY, C.CANONICAL_SYMBOL])


class RunnerError(RuntimeError):
    """A fail-closed runner precondition was not met."""


def _metadata_only(result: dict) -> dict:
    """Defence in depth: strip any row/price-ish key from the returned receipt before it is printed or logged.
    ``capture`` already returns metadata only; this guarantees it."""
    forbidden = S._RECEIPT_FORBIDDEN_KEYS

    def clean(obj):
        if isinstance(obj, dict):
            return {k: clean(v) for k, v in obj.items()
                    if not (isinstance(k, str) and k.strip().lower() in forbidden)}
        if isinstance(obj, list):
            return [clean(x) for x in obj]
        return obj

    return clean(result)


def run_oneshot(*, transport, store, calendar_pin_store, calendar_id: str, cutoff_utc: str, as_of_utc: str,
                code_commit: str, confirm_binding: str, timeout_s: float,
                page_rows: int = C.DEFAULT_PAGE_ROWS, max_pages: int = C.DEFAULT_MAX_PAGES,
                overlap_rows: int = C.DEFAULT_OVERLAP_ROWS,
                max_failed_pages: int = C.DEFAULT_MAX_FAILED_PAGES) -> dict:
    """Run exactly one sealed capture through the merged library and return a METADATA-ONLY receipt. Fail closed
    if the operator's confirmed binding does not equal the pinned #50 binding. ``transport``/``store``/
    ``calendar_pin_store`` are injected so tests can drive fixtures and no live dependency is implied."""
    if confirm_binding != APPROVED_BINDING:
        raise RunnerError("confirmed binding does not equal the pinned #50 account/server/symbol binding")
    result = C.capture(
        transport, store=store, calendar_pin_store=calendar_pin_store, calendar_id=calendar_id,
        cutoff_utc=cutoff_utc, as_of_utc=as_of_utc, code_commit=code_commit, page_rows=page_rows,
        max_pages=max_pages, overlap_rows=overlap_rows, max_failed_pages=max_failed_pages, timeout_s=timeout_s)
    return _metadata_only(result)


# -- synthetic source (this packet) ---------------------------------------------------------------------------
_SYNTH_IDENTITY = {"account_login": C.EXPECTED_LOGIN, "account_server": C.SERVER_IDENTITY, "trade_mode": 2}


def _em(minute_utc: str) -> int:
    import calendar as _c
    from datetime import datetime, timezone
    dt = datetime.strptime(minute_utc, "%Y-%m-%dT%H:%M:00Z").replace(tzinfo=timezone.utc)
    return _c.timegm(dt.timetuple()) // 60


def _synthetic_bar(m: int) -> dict:
    base = round(1.10000 + (m % 50) * 0.00001, 5)
    return {"time": m * 60, "open": base, "high": round(base + 0.00008, 5),
            "low": round(base - 0.00006, 5), "close": round(base + 0.00002, 5), "tick_volume": 10 + (m % 7)}


class SyntheticBridge:
    """A deterministic, in-memory transport. Serves count/position rates pages with the opt-in identity echo for a
    COMPLETE synthetic opening window. No network/MT5/broker/live call of any kind."""

    def __init__(self, start_min: int, cutoff_min: int) -> None:
        # include a few pre-window bars so the paging cleanly reaches the opening start.
        self._bars = {m: _synthetic_bar(m) for m in range(start_min - 5, cutoff_min)}
        self._identity = dict(_SYNTH_IDENTITY)

    def account_snapshot(self) -> dict:
        return {"ok": True, **self._identity}

    def rates(self, *, symbol, timeframe, count, start_pos, timeout_s):
        asc = [self._bars[m] for m in sorted(self._bars)]
        n = len(asc)
        hi = n - start_pos
        lo = max(0, hi - count)
        page = [dict(b) for b in asc[lo:hi]] if hi > 0 else []
        return {"ok": True, "symbol": symbol, "timeframe": timeframe, "count": len(page), "data": page,
                **self._identity}


_SYNTH_CALENDARS = {
    "24x7": {str(d): [["00:00", "24:00"]] for d in range(1, 8)},
    "break": {str(d): [["00:00", "00:30"], ["00:45", "24:00"]] for d in range(1, 8)},
}


def build_synthetic_pin(kind: str) -> tuple[PIN.CalendarPinStore, str]:
    weekly = _SYNTH_CALENDARS.get(kind)
    if weekly is None:
        raise RunnerError(f"unknown synthetic calendar {kind!r}")
    cal = {"schema_version": "1.0", "calendar_id": f"is6-eurusd-m1-synthetic-{kind}",
           "source_id": "synthetic", "iana_timezone": "Etc/UTC", "timeframe_seconds": 60,
           "utc_offset_rules": [{"effective_from_utc": "1970-01-01T00:00:00Z", "offset_seconds": 0,
                                 "label": "UTC"}],
           "weekly_sessions_local": weekly, "holidays": [], "exceptional_sessions_local": {}}
    store = PIN.from_dict({"schema_version": "1.0", "calendars": [
        {"calendar_id": cal["calendar_id"], "calendar_digest": CAL.calendar_digest(cal),
         "status": "approved", "calendar": cal}]})
    return store, cal["calendar_id"]


def _build_store(sealed_root: str) -> S.FilesystemSealedStore:
    # absolute + repo-external (fail closed); a synthetic run still uses a real, operator-chosen temp root.
    path = CFG._validate_root_path(sealed_root)
    return S.FilesystemSealedStore(str(path))


# -- live-bridge wiring (DISABLED by default; explicit operator activation required) --------------------------
AGENT_TOKEN_ENV = "GUVFX_AGENT_TOKEN"
# Approved bridge ENDPOINT(s), PINNED via the environment (comma-separated scheme://host[:port]). The agent token
# is never read or sent until the --bridge-url's full endpoint -- scheme + normalized host + effective port --
# matches one of these AND the transport is authenticated (https); so a scheme downgrade, a different port, or a
# foreign host can never receive the credential. Operator/Sponsor-provisioned (not committed), like the token.
BRIDGE_ALLOWED_ENDPOINT_ENV = "GUVFX_BRIDGE_ALLOWED_ENDPOINT"
_SCHEME_DEFAULT_PORT = {"https": 443, "http": 80}


class LivePreflightError(RunnerError):
    """A live-mode precondition failed. Raised BEFORE any transport is built or any network call is made."""


def _canon_endpoint(value: str):
    """Canonical ``(scheme, host, effective_port)`` of a URL or a ``scheme://host[:port]`` entry (a bare
    ``host[:port]`` is read as https); ``None`` when it cannot be parsed or has no host. ``scheme`` is lowercased;
    ``host`` is the lowercased connection hostname (userinfo and one trailing dot stripped, so ``https://ok@evil``
    resolves to ``evil`` and is rejected); ``port`` is the explicit port or the scheme default. A malformed
    authority yields ``None`` (fail closed), never an exception. Pinning the full tuple stops a scheme downgrade or
    a port swap on the approved host from receiving the token, while tolerating case/trailing-dot/default-port
    spelling differences."""
    text = value.strip()
    if not text:
        return None
    try:
        parts = urlsplit(text if "://" in text else "https://" + text)
        if parts.username or parts.password:
            return None   # reject userinfo: the gate host must equal the host urllib would actually connect to
        host = (parts.hostname or "").lower().rstrip(".")
        scheme = (parts.scheme or "").lower()
        if not host or not scheme:
            return None
        port = parts.port if parts.port is not None else _SCHEME_DEFAULT_PORT.get(scheme)
        if port is None:
            return None
        return (scheme, host, port)
    except ValueError:
        return None


def _live_preflight(args):
    """Validate EVERY live-read precondition OFFLINE, before any transport is constructed or any network call is
    made -- so a failed preflight performs ZERO network calls. Raises ``LivePreflightError`` on the first failure.
    Only inspects whether the agent token is PRESENT and non-blank in the environment; it never returns, logs, or
    prints the token value. Returns ``(approved calendar pin store, canonical https bridge URL)`` -- both offline."""
    if not getattr(args, "activate_live_read", False):
        raise LivePreflightError("live mode is DISABLED by default; pass --activate-live-read to explicitly enable it")
    if not args.bridge_url or "://" not in str(args.bridge_url):
        raise LivePreflightError("--bridge-url must be an https:// URL for --source live-bridge")
    # PIN the full ENDPOINT (scheme + normalized host + effective port) BEFORE the token is read, and REQUIRE
    # authenticated transport (https) -- so a scheme downgrade, a different port, a foreign host, or userinfo
    # smuggling cannot receive the token, and the token is never sent in cleartext.
    url_ep = _canon_endpoint(args.bridge_url)
    if url_ep is None:
        raise LivePreflightError("--bridge-url is not a parseable endpoint (a valid host, and no userinfo, is required)")
    if url_ep[0] != "https":
        raise LivePreflightError("the agent token requires authenticated transport: --bridge-url must be https")
    allowed_eps = set()
    for entry in os.environ.get(BRIDGE_ALLOWED_ENDPOINT_ENV, "").split(","):
        ep = _canon_endpoint(entry)
        if ep is None:
            continue
        if ep[0] != "https":
            raise LivePreflightError(
                f"a {BRIDGE_ALLOWED_ENDPOINT_ENV} entry is not https and can never authorize a token")
        allowed_eps.add(ep)
    if not allowed_eps:
        raise LivePreflightError(
            f"the approved bridge endpoint(s) must be pinned via the {BRIDGE_ALLOWED_ENDPOINT_ENV} environment "
            "variable before any token can be sent")
    if url_ep not in allowed_eps:
        raise LivePreflightError("--bridge-url is not an approved, pinned bridge endpoint (scheme/host/port)")
    if os.environ.get(AGENT_TOKEN_ENV, "").strip() == "":
        raise LivePreflightError(
            f"the agent token must be supplied via the {AGENT_TOKEN_ENV} environment variable, never a CLI argument")
    if args.confirm_binding != APPROVED_BINDING:
        raise LivePreflightError("confirmed binding does not equal the pinned #50 account/server/symbol binding")
    if not args.calendar_pin or not args.calendar_id:
        raise LivePreflightError("--calendar-pin and --calendar-id (an approved pin) are required for live mode")
    if not (isinstance(args.page_rows, int) and C.DEFAULT_OVERLAP_ROWS < args.page_rows <= C.DEFAULT_PAGE_ROWS):
        raise LivePreflightError(
            f"--page-rows must be {C.DEFAULT_OVERLAP_ROWS + 1}..{C.DEFAULT_PAGE_ROWS} (bounded; must exceed overlap)")
    if not (isinstance(args.max_pages, int) and 1 <= args.max_pages <= C.DEFAULT_MAX_PAGES):
        raise LivePreflightError(f"--max-pages must be 1..{C.DEFAULT_MAX_PAGES} (bounded requests)")
    if isinstance(args.timeout_s, bool) or not isinstance(args.timeout_s, (int, float)) or args.timeout_s <= 0:
        raise LivePreflightError("--timeout-s must be a positive number")
    C.validate_cutoff(C.OPENING_START_UTC, args.cutoff_utc, args.as_of_utc)   # cutoff/window, offline (no network)
    CFG._validate_root_path(args.sealed_root)                                 # absolute + repo-external, no creation
    try:                                                                      # load + approve the pin OFFLINE
        pin_store = PIN.load(args.calendar_pin)
    except (OSError, ValueError, PIN.CalendarPinError, CAL.CalendarError) as exc:
        raise LivePreflightError(f"the approved calendar pin could not be loaded ({type(exc).__name__})") from exc
    if pin_store.approved(args.calendar_id) is None:
        raise LivePreflightError("--calendar-id is not an approved pin in --calendar-pin")
    # The transport is given a CANONICAL https URL rebuilt from the pinned endpoint (lowercased scheme, bracketed
    # IPv6, explicit port, no userinfo), so the host it actually connects to is provably the approved host.
    _h = f"[{url_ep[1]}]" if ":" in url_ep[1] else url_ep[1]
    return pin_store, f"https://{_h}:{url_ep[2]}"


def _require_agent_token() -> str:
    """Return the agent token from the environment (never a CLI argument). Caller must not print or log it."""
    tok = os.environ.get(AGENT_TOKEN_ENV, "")
    if not tok.strip():
        raise LivePreflightError(f"the agent token must be supplied via the {AGENT_TOKEN_ENV} environment variable")
    return tok


def _build_live_transport(bridge_url: str, agent_token: str, timeout_s: float, page_rows: int):
    """Construct the merged LiveBridgeTransport. No network occurs here (only on account_snapshot/rates)."""
    from . import tim_is6_50_live_bridge_transport as LB
    return LB.LiveBridgeTransport(base_url=bridge_url, agent_token=agent_token, timeout_s=timeout_s,
                                  max_count=page_rows)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="One-shot TIM IS6FX #50 sealed opening capture (manual; metadata-only).")
    ap.add_argument("--source", choices=["synthetic", "live-bridge"], default="synthetic",
                    help="synthetic (default) or live-bridge (DISABLED by default; requires --activate-live-read).")
    ap.add_argument("--cutoff-utc", required=True, help="Explicit minute-aligned EXCLUSIVE cutoff (completed bars only).")
    ap.add_argument("--as-of-utc", required=True, help="Explicit completed-bar anchor; cutoff must be <= floor(as_of).")
    ap.add_argument("--sealed-root", required=True, help="Absolute, repo-external sealed destination root.")
    ap.add_argument("--confirm-binding", required=True,
                    help=f"Must equal the pinned binding: {APPROVED_BINDING}")
    ap.add_argument("--code-commit", required=True, help="Provenance: the code revision performing the capture.")
    ap.add_argument("--timeout-s", required=True, type=float, help="Explicit positive per-request timeout seconds.")
    ap.add_argument("--page-rows", type=int, default=C.DEFAULT_PAGE_ROWS)
    ap.add_argument("--max-pages", type=int, default=C.DEFAULT_MAX_PAGES)
    # max_failed_pages is fixed at 0 ("zero failed pages tolerated") -- deliberately NOT an operator knob.
    ap.add_argument("--synthetic-calendar", choices=sorted(_SYNTH_CALENDARS), default="24x7",
                    help="Approved synthetic calendar for --source synthetic.")
    ap.add_argument("--calendar-pin", help="Path to an approved calendar pin store (required for --source live-bridge).")
    ap.add_argument("--calendar-id", help="Approved calendar id (required for --source live-bridge).")
    ap.add_argument("--activate-live-read", action="store_true",
                    help="EXPLICIT operator activation for --source live-bridge (live mode is disabled without it).")
    ap.add_argument("--bridge-url", help=f"Live bridge base URL (http/https). The agent token comes from "
                                         f"${AGENT_TOKEN_ENV}, never a CLI argument.")
    args = ap.parse_args(argv)

    if args.source == "live-bridge":
        # Live mode is DISABLED by default and gated by --activate-live-read. _live_preflight validates EVERY
        # precondition BEFORE any transport is built, so a failed preflight makes ZERO network calls. The agent
        # token comes from the environment and is never printed or placed in output.
        from . import tim_is6_50_live_bridge_transport as LB
        try:
            pin_store, bridge_url = _live_preflight(args)   # validates OFFLINE; returns pin + canonical https URL
            agent_token = _require_agent_token()
            transport = _build_live_transport(bridge_url, agent_token, args.timeout_s, args.page_rows)
            store = _build_store(args.sealed_root)
            receipt = run_oneshot(
                transport=transport, store=store, calendar_pin_store=pin_store, calendar_id=args.calendar_id,
                cutoff_utc=args.cutoff_utc, as_of_utc=args.as_of_utc, code_commit=args.code_commit,
                confirm_binding=args.confirm_binding, timeout_s=args.timeout_s, page_rows=args.page_rows,
                max_pages=args.max_pages)
        except (RunnerError, C.CaptureError, S.SealedStoreError, CFG.DataRootError, LB.LiveBridgeError) as exc:
            print(json.dumps({"ok": False, "error_type": type(exc).__name__, "error": str(exc)}), file=sys.stderr)
            return 1
        print(json.dumps({"ok": True, "source": "live-bridge", "binding": APPROVED_BINDING, "receipt": receipt},
                         indent=2, sort_keys=True))
        return 0

    # synthetic source: build + run INSIDE the try so a malformed --cutoff-utc or --sealed-root produces the
    # clean machine-readable error path (rc=1) rather than an uncaught traceback. max_failed_pages stays 0.
    try:
        start_min = C._epoch_min(C.OPENING_START_UTC, "range_start_utc")
        cutoff_min = C._epoch_min(args.cutoff_utc, "cutoff_utc")
        transport = SyntheticBridge(start_min, cutoff_min)
        pin_store, calendar_id = build_synthetic_pin(args.synthetic_calendar)
        store = _build_store(args.sealed_root)
        receipt = run_oneshot(
            transport=transport, store=store, calendar_pin_store=pin_store, calendar_id=calendar_id,
            cutoff_utc=args.cutoff_utc, as_of_utc=args.as_of_utc, code_commit=args.code_commit,
            confirm_binding=args.confirm_binding, timeout_s=args.timeout_s, page_rows=args.page_rows,
            max_pages=args.max_pages)
    except (C.CaptureError, S.SealedStoreError, RunnerError, CFG.DataRootError) as exc:
        print(json.dumps({"ok": False, "error_type": type(exc).__name__, "error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, "source": "synthetic", "binding": APPROVED_BINDING, "receipt": receipt},
                     indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
