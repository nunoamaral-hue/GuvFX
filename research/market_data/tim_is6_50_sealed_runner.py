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

SOURCES. For this packet only the ``synthetic`` source is wired (deterministic fabricated bars; no network, no
MT5, no broker, no live identity or rates read). The ``live-bridge`` source is Sponsor-gated and intentionally
NOT implemented here, so this module cannot perform a live read. Tests inject their own fixture transport into
``run_oneshot`` directly.
"""
from __future__ import annotations

import argparse
import json
import sys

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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="One-shot TIM IS6FX #50 sealed opening capture (manual; metadata-only).")
    ap.add_argument("--source", choices=["synthetic", "live-bridge"], default="synthetic",
                    help="synthetic (this packet) or live-bridge (Sponsor-gated; not implemented here).")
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
    args = ap.parse_args(argv)

    if args.source == "live-bridge":
        raise NotImplementedError(
            "the live-bridge transport is Sponsor-gated and intentionally not provided in this packet; "
            "no live identity or rates read is performed here")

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
