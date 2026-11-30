"""Deterministic forward-test EVALUATOR for TIM IS6FX #50 EURUSD M1.

GuvFX TIM governed market-data research — internal_research_only.

This module implements, EXACTLY and without redesign, the frozen evaluation
methods of the preregistered prospective forward test:

  * registration : ``forward_test_prereg.json``
        id      GFX-TIM-IS6-50-FWD-MEANREV-2026-11-28
        sha256  c18b3f49a54b9ae4a4e82923f82bf8d9ce8ba1116e321b1b3ba72320b5e0896f
  * addendum 01  : ``forward_test_prereg_addendum_01.json``
        id      GFX-TIM-IS6-50-FWD-MEANREV-ADDENDUM-01
        sha256  23aedf0e2f67363f483e129bca113b0f9f02c49fa0ba8b7347386e187236c85a
  * frozen config: ``study_r2_frozen_config.json``
        id      GFX-TIM-IS6-50-RULEVMODEL-R2
        sha256  3009b9a5eade7c8439cac28adc3fc4e5f3b1f8264c1074d2bab9d12c1344cf92

What this module IS:
  A pure-function evaluator that, given a FROZEN prior training slice and a test
  surface, fits the fit-once methods ONCE on the training slice, evaluates the
  frozen rule and comparators on the test surface, and emits a verdict + metrics.

What this module is NOT (hard governance invariant — ``.claude/rules`` architecture
and research):
  It NEVER places, sizes, or approves any order. There is no trading, paper,
  shadow, or broker code path anywhere in this file. "Promotion" here means
  MORE RESEARCH ONLY and never paper/live — that requires the human-gated
  governance decision path, not a metric.

Determinism (``.claude/rules`` evidence):
  No randomness, no shuffle, no wall-clock in the result. Ridge is solved in
  closed form by exact Gaussian elimination. Identical inputs produce a
  byte-identical ``canonical_json`` result. Standard library only — the core
  evaluator and its fixtures carry no numpy/pandas/scipy/duckdb dependency so
  they run in the market-data-foundation CI job. ``load_bars_from_parquet`` is
  the only duckdb-dependent helper and is imported lazily.

Point-in-time correctness (``.claude/rules`` data):
  The prediction for bar t uses only returns up to and including r_t; the label
  is the realized next return r_{t+1}. Features/labels are contiguity-gated so no
  gap (weekend/session boundary) is ever crossed, and a strict temporal embargo
  plus a monotonic-timestamp guard reject look-ahead and shuffled input.

Authoritative training slice (addendum 01, Sponsor-confirmed 2026-11-28):
  the corrected parquet
    sha256 99d9912f98cffb742d1320dc2cc369ef8cbd9c4fbc4bb18dfc302e950713897c
  (admitted release rel_is6_50_eurusd_m1_v0_4). The stale pre-correction
    sha256 2644eb08b662b851e311c5b036e39659948c2733812ea0316b0e3273af29b532
  carried in study_r2_frozen_config.json is SUPERSEDED and is rejected as the
  training slice.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, Iterable, Mapping, Sequence

# --------------------------------------------------------------------------- #
# Frozen authorities (pinned; see module docstring)                            #
# --------------------------------------------------------------------------- #

PREREG_ID = "GFX-TIM-IS6-50-FWD-MEANREV-2026-11-28"
PREREG_SHA256 = "c18b3f49a54b9ae4a4e82923f82bf8d9ce8ba1116e321b1b3ba72320b5e0896f"
ADDENDUM_ID = "GFX-TIM-IS6-50-FWD-MEANREV-ADDENDUM-01"
ADDENDUM_SHA256 = "23aedf0e2f67363f483e129bca113b0f9f02c49fa0ba8b7347386e187236c85a"
FROZEN_CONFIG_ID = "GFX-TIM-IS6-50-RULEVMODEL-R2"
FROZEN_CONFIG_SHA256 = "3009b9a5eade7c8439cac28adc3fc4e5f3b1f8264c1074d2bab9d12c1344cf92"

# Authoritative vs superseded training-slice content digests.
AUTHORITATIVE_TRAINING_PARQUET_SHA256 = (
    "99d9912f98cffb742d1320dc2cc369ef8cbd9c4fbc4bb18dfc302e950713897c"
)
SUPERSEDED_TRAINING_PARQUET_SHA256 = (
    "2644eb08b662b851e311c5b036e39659948c2733812ea0316b0e3273af29b532"
)

# Frozen method + protocol constants (study_r2_frozen_config.json + prereg).
# The evaluator is parameterised ONLY by this frozen set; any override is
# validated to equal it (no tuning on the test surface).
FROZEN = {
    "methods": [
        "baseline_majority",
        "baseline_persistence",
        "rule_momentum",
        "rule_meanreversion",
        "model_linear",
    ],
    "candidate": "rule_meanreversion",
    "baselines": ["baseline_majority", "baseline_persistence"],
    "K_lagged_returns": 5,
    "sum_window": 5,
    "ridge": 1e-08,
    "embargo_bars": 5,
    "train_days": 5,
    "test_days": 1,
    "final_holdout_days": 3,
    "trading_day_min_bars": 600,
    "timeframe_seconds": 60,
    "edge_margin_pp": 1.0,
    "round_trip_cost_price": 8e-05,
    "min_contiguous_m1_samples": 15000,
    "min_trading_days_ge600": 10,
    "label": "contiguous next-bar direction; flats excluded; no shuffle; no test tuning",
}

UP = 1
DOWN = -1

VERDICT_PROMOTE = "PROMOTE_TO_FURTHER_RESEARCH"
VERDICT_H0 = "H0_RETAINED"
PROMOTION_MEANS = (
    "MORE research only; NEVER paper/live (human-gated governance path required)"
)

SCHEMA_VERSION = "tim-forward-evaluator/1.0"


# --------------------------------------------------------------------------- #
# Errors — all fail closed                                                     #
# --------------------------------------------------------------------------- #

class EvaluatorError(RuntimeError):
    """Base class for all evaluator failures (fail closed)."""


class FrozenConfigError(EvaluatorError):
    """A supplied config deviates from the frozen, preregistered parameters."""


class LeakageError(EvaluatorError):
    """A look-ahead / embargo / time-order integrity violation was detected."""


class InsufficientSampleError(EvaluatorError):
    """The test surface is below the preregistered min-usable-sample floor."""


class SupersededDatasetError(EvaluatorError):
    """The stale 2644eb08 slice was offered as the training slice."""


class UnknownDatasetError(EvaluatorError):
    """A training-slice digest that is neither authoritative nor the known stale one."""


class DegenerateFitError(EvaluatorError):
    """The ridge normal-equations system was singular (fail closed, never silent)."""


class MissingDatasetDigestError(EvaluatorError):
    """No training-slice digest was supplied / could be computed (fail closed)."""


class EvidenceManifestError(EvaluatorError):
    """An evidence manifest does not identify the reviewed/tested commit."""


class ManifestDigestMismatchError(EvaluatorError):
    """The computed canonical-parquet file digest disagrees with the release manifest."""


# --------------------------------------------------------------------------- #
# Bar / Sample model                                                           #
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Bar:
    """One M1 bar: UTC epoch seconds of the bar start and the close price."""

    ts: int
    close: float


@dataclass(frozen=True)
class Sample:
    """One usable (features, label) pair built at decision bar t.

    All quantities are knowable at bar t except ``next_return`` / ``label``,
    which are the realised t->t+1 move being predicted.
    """

    ts: int                       # decision bar start (epoch seconds)
    features: tuple               # K lagged returns [r_{t-4}..r_t], price units
    last_return: float            # r_t (for persistence)
    sum_window: float             # sum of the last ``sum_window`` returns
    next_return: float            # r_{t+1} (price units) — the predicted quantity
    label: int                    # UP / DOWN = sign(next_return); flats excluded


# --------------------------------------------------------------------------- #
# Small deterministic numeric helpers (pure Python, exact Gaussian elim.)      #
# --------------------------------------------------------------------------- #

def _round(x: float, ndigits: int = 12) -> float:
    """Round for stable, reproducible evidence across runs/platforms."""
    return round(float(x), ndigits)


def _solve(matrix: list, rhs: list) -> list:
    """Solve a small dense linear system by Gaussian elimination w/ partial pivot.

    Deterministic; raises :class:`DegenerateFitError` on a (near-)zero pivot.
    """
    n = len(matrix)
    a = [list(row) + [rhs[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = col
        best = abs(a[col][col])
        for r in range(col + 1, n):
            if abs(a[r][col]) > best:
                best = abs(a[r][col])
                pivot = r
        if best < 1e-15:
            raise DegenerateFitError("singular ridge system (zero pivot)")
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
        inv = 1.0 / a[col][col]
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col] * inv
            if factor == 0.0:
                continue
            for c in range(col, n + 1):
                a[r][c] -= factor * a[col][c]
    return [a[i][n] / a[i][i] for i in range(n)]


# --------------------------------------------------------------------------- #
# Config validation (no tuning: the only accepted config is the frozen one)    #
# --------------------------------------------------------------------------- #

def validate_config(config: Mapping | None) -> dict:
    """Return the frozen config, rejecting any deviation.

    A caller may pass the loaded prereg/frozen-config dict for provenance; every
    overlapping key MUST equal the frozen value. This is the structural guard
    against tuning the methods or thresholds on the test surface.
    """
    frozen = {k: v for k, v in FROZEN.items()}
    if config is None:
        return frozen
    if not isinstance(config, Mapping):
        raise FrozenConfigError("config must be a mapping or None")
    for key, supplied in config.items():
        if key not in frozen:
            continue
        if supplied != frozen[key]:
            raise FrozenConfigError(
                "config['%s']=%r deviates from frozen %r" % (key, supplied, frozen[key])
            )
    return frozen


def assert_authoritative_training_digest(digest: str) -> None:
    """Pin the training slice to 99d9912f; reject missing, superseded, or unknown.

    Fail closed: an absent/blank digest is rejected first, so a governed run can
    never evaluate an un-pinned slice.
    """
    d = (digest or "").strip().lower()
    if not d:
        raise MissingDatasetDigestError(
            "training-slice digest is missing/blank; the governed path must "
            "compute it from the approved parquet before evaluation"
        )
    if d == SUPERSEDED_TRAINING_PARQUET_SHA256:
        raise SupersededDatasetError(
            "training slice 2644eb08 is SUPERSEDED (pre-correction); "
            "use the corrected 99d9912f (addendum 01)"
        )
    if d != AUTHORITATIVE_TRAINING_PARQUET_SHA256:
        raise UnknownDatasetError(
            "training-slice digest %r is not the authoritative 99d9912f slice" % digest
        )


# --------------------------------------------------------------------------- #
# Integrity guards on raw bars                                                 #
# --------------------------------------------------------------------------- #

def _check_monotonic(bars: Sequence[Bar], label: str) -> None:
    """Reject non-strictly-increasing timestamps (shuffle / duplicate / reorder)."""
    for i in range(1, len(bars)):
        if bars[i].ts <= bars[i - 1].ts:
            raise LeakageError(
                "%s timestamps are not strictly increasing at index %d "
                "(shuffle breaks time order / no-look-ahead)" % (label, i)
            )


# --------------------------------------------------------------------------- #
# Sample construction (contiguity-gated, no look-ahead)                        #
# --------------------------------------------------------------------------- #

def build_samples(bars: Sequence[Bar], config: Mapping | None = None) -> list:
    """Build usable samples from a strictly-increasing bar series.

    A sample exists at decision bar t iff bars t-K .. t+1 form one contiguous
    run of 1-minute bars (so the K lagged returns and the next-bar label never
    cross a gap) AND the next-bar return is non-flat (flats excluded).
    """
    cfg = validate_config(config)
    k = cfg["K_lagged_returns"]
    win = cfg["sum_window"]
    step = cfg["timeframe_seconds"]
    need = max(k, win)
    _check_monotonic(bars, "series")

    # Per-bar returns and contiguity with the previous bar.
    n = len(bars)
    out: list = []
    for t in range(need, n - 1):
        # label bar t+1 must be contiguous with t
        if bars[t + 1].ts - bars[t].ts != step:
            continue
        # the need+1 bars t-need .. t must be a contiguous run
        contiguous = True
        for j in range(t - need + 1, t + 1):
            if bars[j].ts - bars[j - 1].ts != step:
                contiguous = False
                break
        if not contiguous:
            continue
        rets = [bars[j].close - bars[j - 1].close for j in range(t - k + 1, t + 1)]
        next_return = bars[t + 1].close - bars[t].close
        if next_return == 0.0:
            continue  # flat label excluded
        sum_window = sum(
            bars[j].close - bars[j - 1].close for j in range(t - win + 1, t + 1)
        )
        out.append(
            Sample(
                ts=bars[t].ts,
                features=tuple(rets),
                last_return=rets[-1],
                sum_window=sum_window,
                next_return=next_return,
                label=UP if next_return > 0.0 else DOWN,
            )
        )
    return out


def trading_day_bar_counts(bars: Sequence[Bar]) -> list:
    """Return [(utc_date_str, count), ...] in chronological date order."""
    import datetime

    counts: dict = {}
    order: list = []
    for b in bars:
        d = datetime.datetime.fromtimestamp(b.ts, datetime.timezone.utc).strftime("%Y-%m-%d")
        if d not in counts:
            counts[d] = 0
            order.append(d)
        counts[d] += 1
    return [(d, counts[d]) for d in order]


def eligible_trading_days(bars: Sequence[Bar], min_bars: int) -> list:
    """UTC dates (chronological) whose bar count is >= ``min_bars``."""
    return [d for d, c in trading_day_bar_counts(bars) if c >= min_bars]


def bars_in_dates(bars: Sequence[Bar], dates: Iterable[str]) -> list:
    import datetime

    keep = set(dates)
    return [
        b
        for b in bars
        if datetime.datetime.fromtimestamp(b.ts, datetime.timezone.utc).strftime("%Y-%m-%d")
        in keep
    ]


# --------------------------------------------------------------------------- #
# The frozen methods                                                           #
# --------------------------------------------------------------------------- #

def predict_meanreversion(sample: Sample) -> int:
    """Frozen rule: predict UP iff sum(last 5 contiguous returns) < 0 (fade)."""
    return UP if sample.sum_window < 0.0 else DOWN


def predict_momentum(sample: Sample) -> int:
    """Comparator: predict UP iff sum(last 5 contiguous returns) > 0 (follow)."""
    return UP if sample.sum_window > 0.0 else DOWN


def predict_persistence(sample: Sample) -> int:
    """Baseline: sign of the last return (strict; exact-zero -> DOWN)."""
    return UP if sample.last_return > 0.0 else DOWN


def fit_majority(fit_samples: Sequence[Sample]) -> int:
    """Fit-once baseline: the majority label of the fit window (tie -> UP)."""
    ups = sum(1 for s in fit_samples if s.label == UP)
    downs = len(fit_samples) - ups
    return UP if ups >= downs else DOWN


def fit_linear(fit_samples: Sequence[Sample], config: Mapping | None = None) -> tuple:
    """Fit-once ridge regression of next-bar return on K lagged returns.

    Returns ``(weights, intercept)``. Ridge penalty is applied to the slope
    coefficients only (the intercept is unpenalised); lambda is the frozen
    ``ridge`` (1e-08). Closed form, exact, deterministic.
    """
    cfg = validate_config(config)
    k = cfg["K_lagged_returns"]
    lam = cfg["ridge"]
    if len(fit_samples) <= k + 1:
        raise DegenerateFitError("too few fit samples for ridge K=%d" % k)
    dim = k + 1  # intercept + K slopes
    ztz = [[0.0] * dim for _ in range(dim)]
    zty = [0.0] * dim
    for s in fit_samples:
        z = [1.0] + list(s.features)
        y = s.next_return
        for i in range(dim):
            zty[i] += z[i] * y
            zi = z[i]
            row = ztz[i]
            for j in range(dim):
                row[j] += zi * z[j]
    for i in range(1, dim):  # penalise slopes only, not the intercept (index 0)
        ztz[i][i] += lam
    coef = _solve(ztz, zty)
    return tuple(coef[1:]), coef[0]


def predict_linear(sample: Sample, weights: Sequence[float], intercept: float) -> int:
    """Predict UP iff the fitted next-bar return is strictly positive."""
    yhat = intercept + sum(w * x for w, x in zip(weights, sample.features))
    return UP if yhat > 0.0 else DOWN


# --------------------------------------------------------------------------- #
# Core: fit once on fit samples, evaluate every method on test samples         #
# --------------------------------------------------------------------------- #

def _evaluate_methods(
    fit_samples: Sequence[Sample],
    test_samples: Sequence[Sample],
    config: Mapping | None = None,
) -> dict:
    """Fit fit-once methods on ``fit_samples``; score all methods on ``test_samples``.

    ``fit_samples`` is NEVER the test surface (enforced by callers via the
    embargo/temporal guards). Returns per-method accuracy, correct count, sample
    count, and cost-aware PnL proxy.
    """
    cfg = validate_config(config)
    cost = cfg["round_trip_cost_price"]

    majority = fit_majority(fit_samples)
    weights, intercept = fit_linear(fit_samples, cfg)

    def _predictor(name):
        if name == "baseline_majority":
            return lambda s: majority
        if name == "baseline_persistence":
            return predict_persistence
        if name == "rule_momentum":
            return predict_momentum
        if name == "rule_meanreversion":
            return predict_meanreversion
        if name == "model_linear":
            return lambda s: predict_linear(s, weights, intercept)
        raise EvaluatorError("unknown method %r" % name)

    results = {}
    n = len(test_samples)
    for name in cfg["methods"]:
        pred = _predictor(name)
        correct = 0
        pnl = 0.0
        for s in test_samples:
            p = pred(s)
            if p == s.label:
                correct += 1
            # cost-aware PnL proxy, in price units: take the predicted direction,
            # earn the realised next-bar move, pay the round-trip cost on every
            # directional bar (flats are already excluded).
            pnl += (p * s.next_return) - cost
        results[name] = {
            "accuracy": _round(correct / n) if n else 0.0,
            "n_correct": correct,
            "n_samples": n,
            "cost_aware_pnl_total": _round(pnl),
            "cost_aware_pnl_per_bar_mean": _round(pnl / n) if n else 0.0,
        }
    fit_info = {
        "n_fit_samples": len(fit_samples),
        "majority_class": majority,
        "model_linear_weights": [_round(w) for w in weights],
        "model_linear_intercept": _round(intercept),
    }
    return {"methods": results, "fit": fit_info}


def _decide(method_metrics: dict, config: Mapping) -> dict:
    """Apply the frozen decision rule to the candidate vs the best baseline."""
    cfg = config
    candidate = cfg["candidate"]
    cand = method_metrics[candidate]
    baselines = {b: method_metrics[b]["accuracy"] for b in cfg["baselines"]}
    best_name = max(baselines, key=lambda b: (baselines[b], b))
    best_acc = baselines[best_name]
    edge_pp = _round((cand["accuracy"] - best_acc) * 100.0, 10)
    cand_pnl = cand["cost_aware_pnl_total"]
    promote = edge_pp >= cfg["edge_margin_pp"] and cand_pnl > 0.0
    if promote:
        reason = (
            "candidate edge %.4fpp >= %.1fpp AND cost-aware PnL %.8g > 0"
            % (edge_pp, cfg["edge_margin_pp"], cand_pnl)
        )
    else:
        reason = (
            "edge %.4fpp vs margin %.1fpp / cost-aware PnL %.8g: H0 (no edge)"
            % (edge_pp, cfg["edge_margin_pp"], cand_pnl)
        )
    return {
        "candidate": candidate,
        "candidate_accuracy": cand["accuracy"],
        "candidate_cost_aware_pnl_total": cand_pnl,
        "best_baseline": best_name,
        "best_baseline_accuracy": best_acc,
        "edge_pp": edge_pp,
        "edge_margin_pp": cfg["edge_margin_pp"],
        "verdict": VERDICT_PROMOTE if promote else VERDICT_H0,
        "verdict_reason": reason,
        "promotion_means": PROMOTION_MEANS,
    }


# --------------------------------------------------------------------------- #
# Public evaluator: single fit-once forward evaluation                         #
# --------------------------------------------------------------------------- #

def evaluate_forward(
    training_bars: Sequence[Bar],
    test_bars: Sequence[Bar],
    *,
    training_digest: str,
    test_digest: str,
    config: Mapping | None = None,
    enforce_authoritative_training: bool = False,
) -> dict:
    """Evaluate the frozen forward test on a test surface.

    Fit-once semantics (prereg split_protocol): baseline_majority and
    model_linear are fit ONCE on the last ``train_days`` trading days of the
    frozen training slice and NEVER refit on the test surface. The parameter-free
    methods (mean-reversion, momentum, persistence) carry no fit.

    Guards (fail closed): monotonic timestamps on both series; the test surface
    must begin strictly after the fit-window end plus the embargo (no overlap,
    no look-ahead); the test surface must meet the min-usable-sample floor.
    """
    cfg = validate_config(config)
    if enforce_authoritative_training:
        assert_authoritative_training_digest(training_digest)

    _check_monotonic(training_bars, "training")
    _check_monotonic(test_bars, "test")

    # Fit window = last train_days eligible trading days of the training slice.
    elig = eligible_trading_days(training_bars, cfg["trading_day_min_bars"])
    if len(elig) < cfg["train_days"]:
        raise InsufficientSampleError(
            "training slice has %d eligible trading days; need >= %d for the fit window"
            % (len(elig), cfg["train_days"])
        )
    fit_dates = elig[-cfg["train_days"]:]
    fit_bars = bars_in_dates(training_bars, fit_dates)
    fit_samples = build_samples(fit_bars, cfg)

    # Embargo: drop the last embargo_bars fit samples nearest the boundary.
    emb = cfg["embargo_bars"]
    fit_samples_emb = fit_samples[:-emb] if emb and len(fit_samples) > emb else fit_samples
    if len(fit_samples_emb) <= cfg["K_lagged_returns"] + 1:
        raise InsufficientSampleError("fit window too small after embargo")

    # Temporal embargo between train and test (no overlap, strict gap).
    fit_end_ts = max(b.ts for b in fit_bars)
    test_start_ts = min(b.ts for b in test_bars)
    min_gap = emb * cfg["timeframe_seconds"]
    if test_start_ts <= fit_end_ts + min_gap:
        raise LeakageError(
            "test surface starts at %d which is not strictly beyond fit end %d + "
            "embargo %d bars (overlap/leakage)" % (test_start_ts, fit_end_ts, emb)
        )

    # Build and gate the test surface.
    test_samples = build_samples(test_bars, cfg)
    days_ge = len(eligible_trading_days(test_bars, cfg["trading_day_min_bars"]))
    n_usable = len(test_samples)
    if (
        n_usable < cfg["min_contiguous_m1_samples"]
        or days_ge < cfg["min_trading_days_ge600"]
    ):
        raise InsufficientSampleError(
            "test surface below min-usable-sample: usable_samples=%d (need >= %d), "
            "trading_days_ge%d=%d (need >= %d) -> ABORT"
            % (
                n_usable,
                cfg["min_contiguous_m1_samples"],
                cfg["trading_day_min_bars"],
                days_ge,
                cfg["min_trading_days_ge600"],
            )
        )

    scored = _evaluate_methods(fit_samples_emb, test_samples, cfg)
    decision = _decide(scored["methods"], cfg)

    return {
        "schema_version": SCHEMA_VERSION,
        "evaluation_kind": "forward_oos_fit_once",
        "deterministic": True,
        "forward_in_time_only": True,
        "authorities": _authorities_block(),
        "frozen_config": cfg,
        "datasets": {
            "training_slice": {
                "sha256": training_digest,
                "role": "frozen_prior_training_slice (fit-once; never refit on fresh data)",
                "authoritative_sha256": AUTHORITATIVE_TRAINING_PARQUET_SHA256,
                "superseded_sha256": SUPERSEDED_TRAINING_PARQUET_SHA256,
                "authoritative_enforced": bool(enforce_authoritative_training),
            },
            "test_surface": {
                "sha256": test_digest,
                "role": "forward_oos_test_surface (whole window is the sole test surface)",
            },
        },
        "fit_window": {
            "trading_dates": fit_dates,
            "fit_end_ts": fit_end_ts,
            "embargo_bars": emb,
            "n_fit_samples_pre_embargo": len(fit_samples),
            "n_fit_samples_used": len(fit_samples_emb),
            **scored["fit"],
        },
        "sample_summary": {
            "n_test_bars": len(test_bars),
            "n_usable_samples": n_usable,
            "trading_days_ge_min_bars": days_ge,
            "min_contiguous_m1_samples": cfg["min_contiguous_m1_samples"],
            "min_trading_days_ge600": cfg["min_trading_days_ge600"],
        },
        "methods": scored["methods"],
        "decision": decision,
    }


# --------------------------------------------------------------------------- #
# R2-style within-slice walk-forward (reproduction / validation only)          #
# --------------------------------------------------------------------------- #

def evaluate_r2_style(
    bars: Sequence[Bar],
    *,
    dataset_digest: str,
    config: Mapping | None = None,
) -> dict:
    """Re-implement the frozen R2 rule-vs-model protocol as a walk-forward.

    This is a reproduction/validation utility, NOT the forward test. It evaluates
    the same frozen methods over a single historical slice with a rolling
    (train_days=5 -> test_days=1) walk-forward, a 5-bar embargo between train and
    test, and the final ``final_holdout_days`` eligible days held out as
    non-decisional (EXPOSED_BY_R1_BURNED_NON_DECISIONAL). Unlike the forward
    test, this refits per test day — correct for a historical study and the
    reason the forward test instead fits once and never refits on fresh data.

    NOTE: the original R2 harness was never committed to this repository; this is
    a faithful re-implementation of the frozen protocol, not a byte-for-byte
    replay. Any difference from a previously recorded figure is reported, not
    forced to match.
    """
    cfg = validate_config(config)
    _check_monotonic(bars, "slice")

    elig = eligible_trading_days(bars, cfg["trading_day_min_bars"])
    hold = cfg["final_holdout_days"]
    decision_days = elig[:-hold] if hold else list(elig)
    train_days = cfg["train_days"]
    emb = cfg["embargo_bars"]

    pooled = {m: {"correct": 0, "n": 0, "pnl": 0.0} for m in cfg["methods"]}
    used_test_days = []
    cost = cfg["round_trip_cost_price"]

    for idx, day in enumerate(decision_days):
        if idx < train_days:
            continue  # not enough preceding eligible days to fit
        fit_dates = decision_days[idx - train_days: idx]
        fit_bars = bars_in_dates(bars, fit_dates)
        fit_samples = build_samples(fit_bars, cfg)
        fit_samples_emb = (
            fit_samples[:-emb] if emb and len(fit_samples) > emb else fit_samples
        )
        if len(fit_samples_emb) <= cfg["K_lagged_returns"] + 1:
            continue
        test_bars = bars_in_dates(bars, [day])
        test_samples = build_samples(test_bars, cfg)
        if not test_samples:
            continue
        majority = fit_majority(fit_samples_emb)
        weights, intercept = fit_linear(fit_samples_emb, cfg)
        used_test_days.append(day)
        for s in test_samples:
            preds = {
                "baseline_majority": majority,
                "baseline_persistence": predict_persistence(s),
                "rule_momentum": predict_momentum(s),
                "rule_meanreversion": predict_meanreversion(s),
                "model_linear": predict_linear(s, weights, intercept),
            }
            for name, p in preds.items():
                acc = pooled[name]
                acc["n"] += 1
                if p == s.label:
                    acc["correct"] += 1
                acc["pnl"] += (p * s.next_return) - cost

    method_metrics = {}
    for name in cfg["methods"]:
        a = pooled[name]
        n = a["n"]
        method_metrics[name] = {
            "accuracy": _round(a["correct"] / n) if n else 0.0,
            "n_correct": a["correct"],
            "n_samples": n,
            "cost_aware_pnl_total": _round(a["pnl"]),
            "cost_aware_pnl_per_bar_mean": _round(a["pnl"] / n) if n else 0.0,
        }
    decision = (
        _decide(method_metrics, cfg)
        if method_metrics[cfg["candidate"]]["n_samples"]
        else {"verdict": VERDICT_H0, "verdict_reason": "no decision samples"}
    )
    return {
        "schema_version": SCHEMA_VERSION,
        "evaluation_kind": "r2_style_walk_forward_reproduction",
        "deterministic": True,
        "forward_in_time_only": True,
        "reproduction_note": (
            "Re-implementation of the frozen R2 protocol; the original R2 harness "
            "was not committed. Differences from any recorded figure are reported, "
            "not forced."
        ),
        "authorities": _authorities_block(),
        "frozen_config": cfg,
        "dataset": {"sha256": dataset_digest},
        "walk_forward": {
            "eligible_trading_days": len(elig),
            "final_holdout_days_excluded": hold,
            "decision_days_available": len(decision_days),
            "test_days_scored": len(used_test_days),
            "train_days": train_days,
            "embargo_bars": emb,
        },
        "methods": method_metrics,
        "decision": decision,
    }


# --------------------------------------------------------------------------- #
# Provenance + canonical serialisation                                         #
# --------------------------------------------------------------------------- #

def _authorities_block() -> dict:
    return {
        "preregistration_id": PREREG_ID,
        "preregistration_sha256": PREREG_SHA256,
        "addendum_id": ADDENDUM_ID,
        "addendum_sha256": ADDENDUM_SHA256,
        "frozen_config_id": FROZEN_CONFIG_ID,
        "frozen_config_sha256": FROZEN_CONFIG_SHA256,
        "internal_research_only": True,
        "no_execution_path": True,
    }


def canonical_json(result: Mapping) -> str:
    """Deterministic JSON: sorted keys, compact separators, UTF-8 safe."""
    return json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


# --------------------------------------------------------------------------- #
# Optional parquet loader (lazy duckdb; not used by the stdlib fixtures)       #
# --------------------------------------------------------------------------- #

def load_bars_from_parquet(path: str) -> list:
    """Load M1 bars (event_start_utc -> epoch seconds, close -> float), sorted.

    Requires duckdb (research venv / market-data-foundation CI job). The path is
    configuration, never hard-coded (``.claude/rules`` data); bulk data lives
    outside the repository.
    """
    import calendar

    import duckdb  # lazy: keeps the core evaluator standard-library only

    con = duckdb.connect(":memory:")
    try:
        rows = con.execute(
            "SELECT event_start_utc, close FROM read_parquet(?) ORDER BY event_start_utc",
            [path],
        ).fetchall()
    finally:
        con.close()
    bars = []
    for ts, close in rows:
        bars.append(Bar(ts=int(calendar.timegm(ts.timetuple())), close=float(close)))
    return bars


# --------------------------------------------------------------------------- #
# Governed forward path (computes + enforces the digest) + evidence guard      #
# --------------------------------------------------------------------------- #

def compute_training_slice_digest(path: str) -> str:
    """Stream the SHA-256 of the training-slice canonical-parquet FILE BYTES.

    CONFIRMED semantics: the authoritative ``99d9912f`` is the SHA-256 of the
    canonical-parquet FILE (exact bytes) — the value the approved release
    manifest binds as ``files[logical_role=canonical_parquet].digest.value``
    (algorithm sha256), cross-checked by the quality-coverage
    ``canonical_file.sha256`` and bound (with the manifest digest) by the READY
    marker + signature. It is NOT an encoding-independent row digest: a
    re-encoded parquet of the same rows is a different file with a different
    digest, so the manifest pins one byte-exact file. The governed path computes
    this itself and never trusts a caller-supplied digest. Bulk data lives
    outside the repo; the path is configuration.
    """
    if not path:
        raise MissingDatasetDigestError(
            "governed path requires a training-slice parquet path"
        )
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_parquet_digest_from_manifest(manifest: Mapping) -> str:
    """Return the sha256 the approved release manifest binds to its single
    canonical-parquet file (``files[logical_role=canonical_parquet].digest.value``).

    This is the manifest field that ``99d9912f`` must equal. Fail closed unless
    exactly one canonical_parquet file is present with a 64-hex sha256 digest.
    """
    if not isinstance(manifest, Mapping):
        raise ManifestDigestMismatchError("release manifest must be a mapping")
    files = [
        f for f in (manifest.get("files") or [])
        if isinstance(f, Mapping) and f.get("logical_role") == "canonical_parquet"
    ]
    if len(files) != 1:
        raise ManifestDigestMismatchError(
            "release manifest must carry exactly one canonical_parquet file"
        )
    digest = files[0].get("digest") or {}
    algorithm = str(digest.get("algorithm") or "").lower()
    value = str(digest.get("value") or "").strip().lower()
    if algorithm != "sha256" or len(value) != 64 or any(
        c not in "0123456789abcdef" for c in value
    ):
        raise ManifestDigestMismatchError(
            "canonical_parquet digest must be a sha256 (algorithm + 64-hex value)"
        )
    return value


def verify_training_slice_against_manifest(parquet_path: str, manifest: Mapping) -> str:
    """Compute the canonical-parquet FILE digest and require it to equal the
    digest the approved release manifest binds. Returns the digest; raises on
    mismatch. Ties the evaluated slice to the approved release record, not just
    the hard-coded constant."""
    computed = compute_training_slice_digest(parquet_path)
    bound = canonical_parquet_digest_from_manifest(manifest)
    if computed != bound:
        raise ManifestDigestMismatchError(
            "computed canonical-parquet file digest does not match the release "
            "manifest's bound canonical_parquet digest"
        )
    return computed


def _read_training_slice(path: str) -> tuple:
    """Read the training-slice parquet ONCE; return ``(raw_bytes, sha256_hex)``.

    The governed path reads the external file exactly here, and derives BOTH the
    digest (what is verified) and the bars (what is used) from this single
    in-memory copy — so the bytes loaded are provably the bytes verified against
    99d9912f. Nothing downstream re-reads the path, which closes the
    verify-then-load replacement window (TOCTOU): a swap of the on-disk file after
    this read cannot change what is pinned or what is evaluated.
    """
    if not path:
        raise MissingDatasetDigestError(
            "governed path requires a training-slice parquet path"
        )
    with open(path, "rb") as fh:
        raw = fh.read()
    return raw, hashlib.sha256(raw).hexdigest()


def _load_bars_from_bytes(raw: bytes) -> list:
    """Parse M1 bars from in-memory parquet bytes. duckdb reads from a private
    temp file that WE write with exactly these verified bytes — never the caller's
    path again — so the parsed bars derive from the pinned bytes."""
    import os
    import tempfile

    fd, tmp = tempfile.mkstemp(suffix=".parquet")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(raw)
        return load_bars_from_parquet(tmp)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def evaluate_forward_governed(
    training_parquet_path: str,
    test_bars: Sequence[Bar],
    *,
    test_digest: str,
    config: Mapping | None = None,
    bytes_loader: Callable[[bytes], list] | None = None,
    release_manifest: Mapping | None = None,
    code_revision: str | None = None,
) -> dict:
    """Governed forward evaluation: read the training-slice parquet ONCE, ENFORCE
    the authoritative 99d9912f pin on those exact bytes, then load the bars from
    the SAME bytes — so the bytes loaded are provably the bytes verified (no
    verify-then-load replacement / TOCTOU).

    Enforcement is NOT optional on this path (unlike ``evaluate_forward``'s
    opt-in ``enforce_authoritative_training`` flag): a missing, superseded, or
    unknown slice fails closed here. When a ``release_manifest`` is supplied, the
    computed digest is additionally required to equal the manifest's bound
    canonical_parquet digest (ties the slice to the approved release), compared
    against the single-read digest (no extra path read). ``bytes_loader`` parses
    bars from the verified in-memory bytes (default: a duckdb read of a private
    temp file holding exactly those bytes); it is NEVER handed the caller's path.
    ``code_revision`` binds the evidence to the revision tested. The frozen
    protocol, thresholds, costs and forward window are unchanged.
    """
    raw, training_digest = _read_training_slice(training_parquet_path)
    if release_manifest is not None:
        bound = canonical_parquet_digest_from_manifest(release_manifest)
        if training_digest != bound:
            raise ManifestDigestMismatchError(
                "computed canonical-parquet file digest does not match the release "
                "manifest's bound canonical_parquet digest"
            )
    assert_authoritative_training_digest(training_digest)  # fail closed on the pin
    loader = bytes_loader if bytes_loader is not None else _load_bars_from_bytes
    training_bars = loader(raw)  # the SAME bytes that were hashed + pinned
    result = evaluate_forward(
        training_bars,
        test_bars,
        training_digest=training_digest,
        test_digest=test_digest,
        config=config,
        enforce_authoritative_training=True,
    )
    result["governed"] = {
        "path": "evaluate_forward_governed",
        "training_digest_computed": training_digest,
        "training_digest_semantics": "canonical_parquet_file_sha256",
        "bytes_verified_equals_loaded": True,
        "single_read": True,
        "manifest_bound": release_manifest is not None,
        "authoritative_enforced": True,
        "code_revision": code_revision,
    }
    return result


def validate_evidence_manifest(manifest: Mapping) -> dict:
    """Fail closed unless the evidence manifest identifies the tested commit.

    Governance (handoff rule): evidence must bind to a specific reviewed
    revision; a null/blank ``head_commit`` is rejected, as is a non-hex id.
    """
    if not isinstance(manifest, Mapping):
        raise EvidenceManifestError("evidence manifest must be a mapping")
    head = str(manifest.get("head_commit") or "").strip().lower()
    if not head:
        raise EvidenceManifestError(
            "evidence manifest must identify the tested commit "
            "(head_commit is null/blank)"
        )
    if len(head) < 7 or any(c not in "0123456789abcdef" for c in head):
        raise EvidenceManifestError(
            "evidence manifest head_commit must be a hex commit id (>= 7 chars)"
        )
    return dict(manifest)
