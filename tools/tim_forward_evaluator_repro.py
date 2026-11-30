#!/usr/bin/env python3
"""Deterministic R2-style reproduction CLI for the TIM IS6FX #50 evaluator.

GuvFX TIM governed market-data research — internal_research_only.

Runs the frozen R2 rule-vs-model protocol (walk-forward) over one or more
historical EURUSD M1 Parquet slices and emits deterministic JSON evidence: the
dataset sha256, the frozen config, per-method pooled accuracy, the mean-reversion
edge over the best baseline, the cost-aware PnL proxy, and the verdict.

This is a reproduction/validation utility — it NEVER places, sizes, or approves
any order. "Promote" means MORE research only.

Paths are configuration (``.claude/rules`` data): supply them as arguments or via
``TIM_IS6_CORRECTED_PARQUET`` / ``TIM_IS6_STALE_PARQUET``. Bulk data lives outside
the repository and is never committed.

Usage:
    python3 tools/tim_forward_evaluator_repro.py /path/to/eurusd_m1.parquet [more...]
    TIM_IS6_CORRECTED_PARQUET=/path/to/corrected.parquet \
        python3 tools/tim_forward_evaluator_repro.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_forward_evaluator as E  # noqa: E402


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _classify(digest: str) -> str:
    if digest == E.AUTHORITATIVE_TRAINING_PARQUET_SHA256:
        return "AUTHORITATIVE_CORRECTED_99d9912f"
    if digest == E.SUPERSEDED_TRAINING_PARQUET_SHA256:
        return "SUPERSEDED_STALE_2644eb08"
    return "OTHER"


def reproduce(path: str) -> dict:
    digest = _sha256(path)
    bars = E.load_bars_from_parquet(path)
    result = E.evaluate_r2_style(bars, dataset_digest=digest)
    result["dataset"]["classification"] = _classify(digest)
    result["dataset"]["n_bars"] = len(bars)
    return result


def _summary_line(res: dict) -> str:
    d = res["decision"]
    m = res["methods"]
    cls = res["dataset"]["classification"]
    cand = E.FROZEN["candidate"]
    return (
        "[%s] sha256=%s bars=%d test_days=%d | %s acc=%.4f vs best_baseline %s acc=%.4f "
        "-> edge=%+.4fpp cost_aware_pnl=%+.8g | VERDICT=%s"
        % (
            cls,
            res["dataset"]["sha256"][:12],
            res["dataset"]["n_bars"],
            res["walk_forward"]["test_days_scored"],
            cand,
            m[cand]["accuracy"],
            d["best_baseline"],
            d["best_baseline_accuracy"],
            d["edge_pp"],
            d["candidate_cost_aware_pnl_total"],
            d["verdict"],
        )
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", nargs="*", help="Parquet slice path(s).")
    parser.add_argument("--json", action="store_true",
                        help="Emit full canonical JSON per slice (in addition to the summary).")
    args = parser.parse_args(argv)

    paths = list(args.parquet)
    for env in ("TIM_IS6_CORRECTED_PARQUET", "TIM_IS6_STALE_PARQUET"):
        p = os.environ.get(env, "")
        if p and p not in paths:
            paths.append(p)
    if not paths:
        parser.error("no parquet path(s): pass as arguments or set "
                     "TIM_IS6_CORRECTED_PARQUET / TIM_IS6_STALE_PARQUET")

    results = []
    for path in paths:
        if not os.path.isfile(path):
            print("MISSING: %s" % path, file=sys.stderr)
            return 2
        res = reproduce(path)
        results.append(res)
        print(_summary_line(res))
        if args.json:
            print(E.canonical_json(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
