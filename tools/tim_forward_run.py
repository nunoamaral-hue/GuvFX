#!/usr/bin/env python3
"""Operational IS6FX #50 forward-test runner — GOVERNED ROUTE ONLY.

GuvFX TIM governed market-data research — internal_research_only.

This is the ONLY operational entry point for the preregistered forward test, and
it can invoke *only* the governed route: it computes the canonical-parquet FILE
digest itself, enforces the authoritative ``99d9912f`` pin (and, when a release
manifest is supplied, the manifest-bound canonical_parquet digest), records the
tested code revision, then runs the frozen forward test. There is deliberately NO
flag to disable enforcement — an operator cannot bypass the pin from here, so the
operational evaluator cannot run an un-pinned or stale slice.

"Promote" means MORE research only; this never places, sizes, or approves any
order. Bulk parquet lives outside the repository; paths are configuration.

Usage:
    python3 tools/tim_forward_run.py \
        --training-parquet /path/to/eurusd_m1.parquet \
        --test-parquet     /path/to/forward_surface.parquet \
        [--release-manifest /path/to/dataset_release_manifest_v3.json] \
        [--code-revision <git-sha>]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_forward_evaluator as E  # noqa: E402


def _resolve_revision(explicit: str | None) -> str | None:
    """The revision actually tested: explicit arg, else GIT_COMMIT, else HEAD."""
    if explicit:
        return explicit
    env = os.environ.get("GIT_COMMIT")
    if env:
        return env
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
        ).strip()
    except Exception:
        return None


def run(
    training_parquet: str,
    test_parquet: str,
    *,
    release_manifest=None,
    code_revision: str | None = None,
    test_bars_loader=E.load_bars_from_parquet,
    training_bytes_loader=None,
) -> dict:
    """Governed-only operational run. The test-surface digest is computed from the
    test file too (no caller-supplied digest). Returns the evaluator result dict.

    The TRAINING slice is read ONCE inside ``evaluate_forward_governed`` (the bytes
    verified against 99d9912f are the bytes loaded); only the test surface is
    loaded by path here. Enforcement is delegated to ``evaluate_forward_governed``
    — this wrapper has no way to disable it, which keeps the operational route
    governed-only.
    """
    test_digest = E.compute_training_slice_digest(test_parquet)
    return E.evaluate_forward_governed(
        training_parquet,
        test_bars_loader(test_parquet),
        test_digest=test_digest,
        bytes_loader=training_bytes_loader,
        release_manifest=release_manifest,
        code_revision=code_revision,
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Governed-only IS6FX #50 forward runner")
    ap.add_argument("--training-parquet", required=True)
    ap.add_argument("--test-parquet", required=True)
    ap.add_argument(
        "--release-manifest",
        default=None,
        help="approved release manifest JSON; ties the slice to the manifest digest",
    )
    ap.add_argument("--code-revision", default=None)
    args = ap.parse_args(argv)

    manifest = None
    if args.release_manifest:
        with open(args.release_manifest) as fh:
            manifest = json.load(fh)
    try:
        result = run(
            args.training_parquet,
            args.test_parquet,
            release_manifest=manifest,
            code_revision=_resolve_revision(args.code_revision),
        )
    except E.EvaluatorError as exc:
        print(
            "GOVERNED RUN REFUSED: %s: %s" % (type(exc).__name__, exc),
            file=sys.stderr,
        )
        return 2
    print(E.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
