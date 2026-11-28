#!/usr/bin/env python3
"""READ-ONLY IS6FX #50 EURUSD M1 rates acquisition CLI (GFX-TIM-IS6-50-ACQ).

Two subcommands over the fail-closed engine ``research.market_data.tim_is6_50_acquisition``:

  * ``plan``    — OFFLINE. Prints the acquisition plan: the pinned IS6FX #50 identity binding, the
                  completed-bar anchor, the bounded page plan and the acceptance gates. No reader, no
                  landing, no network. Enforces the leakage barrier.
  * ``acquire`` — Runs the engine against an OPERATOR-SUPPLIED read-only reader (``--reader mod:factory``,
                  dynamically imported) that mirrors the sanctioned, attach-only, identity-pinned host
                  bridge transport. This module never imports MetaTrader5 / HTTP itself and performs NO
                  live acquisition on its own — the governed host-side ``copy_rates_range`` range endpoint
                  and identity probe are provided by the injected reader.

Nothing here places, sizes or approves any order. There is no write path to the broker.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_acquisition as A  # noqa: E402


def _load_reader(spec: str):
    """Import an operator-supplied reader factory given ``package.module:factory`` and call it (no args).
    The factory returns an object exposing ``probe_identity()`` and ``export_rates(request_bytes)``."""
    if ":" not in spec:
        raise SystemExit("--reader must be 'package.module:factory'")
    mod_name, _, factory_name = spec.partition(":")
    factory = getattr(importlib.import_module(mod_name), factory_name)
    reader = factory()
    for method in ("probe_identity", "export_rates"):
        if not callable(getattr(reader, method, None)):
            raise SystemExit(f"reader from {spec} does not expose {method}()")
    return reader


def _common(sub):
    sub.add_argument("--range-start-utc", required=True, help="half-open window start, YYYY-MM-DDTHH:MM:00Z")
    sub.add_argument("--range-end-utc", required=True, help="half-open window end, YYYY-MM-DDTHH:MM:00Z")
    sub.add_argument("--as-of-utc", required=True, help="collector observation instant; the completed-bar anchor")
    sub.add_argument("--chunk-minutes", type=int, default=A.DEFAULT_CHUNK_MINUTES)
    sub.add_argument("--max-pages", type=int, default=A.DEFAULT_MAX_PAGES)
    sub.add_argument("--authorize-forward-window", action="store_true",
                     help="REQUIRED (only) for the single post-close acquisition of the registered forward window")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="READ-ONLY IS6FX #50 EURUSD M1 rates acquisition")
    subs = p.add_subparsers(dest="cmd", required=True)
    plan = subs.add_parser("plan", help="offline acquisition plan (no reader, no landing, no network)")
    _common(plan)

    acq = subs.add_parser("acquire", help="run the engine against an operator-supplied read-only reader")
    _common(acq)
    acq.add_argument("--reader", required=True, help="operator reader factory, 'package.module:factory'")
    acq.add_argument("--out-root", required=True, help="repo-external data root for immutable landing")
    acq.add_argument("--code-commit", required=True)
    acq.add_argument("--max-failed-pages", type=int, default=A.DEFAULT_MAX_FAILED_PAGES)
    acq.add_argument("--min-total-bars", type=int, default=A.DEFAULT_MIN_TOTAL_BARS)
    acq.add_argument("--min-trading-days", type=int, default=A.DEFAULT_MIN_TRADING_DAYS)
    acq.add_argument("--min-bars-per-day", type=int, default=A.DEFAULT_MIN_BARS_PER_DAY)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "plan":
            plan = A.plan_only(range_start_utc=args.range_start_utc, range_end_utc=args.range_end_utc,
                               as_of_utc=args.as_of_utc, chunk_minutes=args.chunk_minutes,
                               max_pages=args.max_pages,
                               authorize_forward_window=args.authorize_forward_window)
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        reader = _load_reader(args.reader)
        out = A.acquire(reader, range_start_utc=args.range_start_utc, range_end_utc=args.range_end_utc,
                        as_of_utc=args.as_of_utc, out_root=args.out_root, code_commit=args.code_commit,
                        chunk_minutes=args.chunk_minutes, max_pages=args.max_pages,
                        max_failed_pages=args.max_failed_pages, min_total_bars=args.min_total_bars,
                        min_trading_days=args.min_trading_days, min_bars_per_day=args.min_bars_per_day,
                        authorize_forward_window=args.authorize_forward_window)
        print(json.dumps({k: out[k] for k in ("status", "acquisition_id", "accepted_dir", "row_count",
                                              "content_sha256", "watermark_event_end_utc", "coverage")},
                         indent=2, sort_keys=True))
        return 0
    except A.AcquisitionError as exc:
        print(f"ACQUISITION ABORTED ({type(exc).__name__}): {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
