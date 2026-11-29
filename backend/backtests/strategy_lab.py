"""
Strategy Lab — deterministic evaluator + sealed-window barrier.

This module owns the *verdict*.  It is pure-stdlib and deterministic: for a
given specification it always produces the same metrics, the same
``result_digest`` and the same verdict.  No language model is involved; any
natural-language summary is produced here from the recorded numbers only.

Governance invariant (fail-closed): the sealed EURUSD prospective forward
window is excluded BY CONSTRUCTION.  ``assert_window_excludes_sealed_forward``
raises on any overlap and is called both when a specification is created and
again inside the evaluator, so neither development, tuning, nor a run can ever
read those dates.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import random
from dataclasses import dataclass, field

# Bumped whenever the evaluator's computation changes; pinned onto every job
# and recorded on every result for reproducibility.
EVALUATOR_REVISION = "strategy-lab-eval-v1"

# ---------------------------------------------------------------------------
# Sealed forward window — the hard leakage barrier.
# [SEALED_FORWARD_START, SEALED_FORWARD_END)  (end-exclusive), UTC dates.
# Matches the registered EURUSD prospective forward window
# (30 November 2026 -> 00:00 GMT 19 December 2026).
# ---------------------------------------------------------------------------
SEALED_FORWARD_START = dt.date(2026, 11, 30)
SEALED_FORWARD_END = dt.date(2026, 12, 19)

# Bars assumed per trading day for a 1-minute series (used only for the
# synthetic fixture generator and trading-day accounting).
_BARS_PER_TRADING_DAY = 1000


class SealedWindowError(ValueError):
    """Raised when a dataset window overlaps the sealed forward window."""


class DatasetUnavailableError(RuntimeError):
    """Raised when a real/approved dataset is requested in a context that cannot serve it."""


class InsufficientDataError(ValueError):
    """Raised when a dataset window yields no usable bars at all."""


def _as_date(value) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def windows_overlap(a_start: dt.date, a_end: dt.date, b_start: dt.date, b_end: dt.date) -> bool:
    """True if [a_start, a_end) and [b_start, b_end) overlap (end-exclusive)."""
    return a_start < b_end and a_end > b_start


def assert_window_excludes_sealed_forward(date_from, date_to) -> None:
    """
    Fail closed if [date_from, date_to) touches the sealed forward window.

    Called at specification creation AND inside the evaluator (defense in
    depth).  ``date_to`` is treated as the exclusive upper bound.
    """
    d_from = _as_date(date_from)
    d_to = _as_date(date_to)
    if d_to <= d_from:
        raise ValueError("date_to must be strictly after date_from")
    if windows_overlap(d_from, d_to, SEALED_FORWARD_START, SEALED_FORWARD_END):
        raise SealedWindowError(
            "dataset window overlaps the sealed forward window "
            f"[{SEALED_FORWARD_START.isoformat()}, {SEALED_FORWARD_END.isoformat()}); refused"
        )


# Hard upper bound on a specification's historical window span, to bound per-job
# CPU/memory for the single shared worker (the fixture generator produces
# ~1000 bars per trading day, and the evaluator builds several lists that size).
# Enforced at spec creation/revision and re-checked in the evaluator.
# memory_budget_mb / time_budget_seconds are advisory; THIS is the hard cost bound.
MAX_DATASET_SPAN_DAYS = 550


class WindowTooLargeError(ValueError):
    """Raised when a specification's dataset window exceeds MAX_DATASET_SPAN_DAYS."""


def assert_window_within_budget(date_from, date_to) -> None:
    span = (_as_date(date_to) - _as_date(date_from)).days
    if span > MAX_DATASET_SPAN_DAYS:
        raise WindowTooLargeError(
            f"dataset window spans {span} days; maximum is {MAX_DATASET_SPAN_DAYS}"
        )


# ---------------------------------------------------------------------------
# Deterministic fixture dataset.
# A real/approved dataset_ref (prefix "approved:") is NOT served here — that
# path is separately gated.  A "synthetic:"/"fixture:" ref yields a
# deterministic, seed-stable 1-minute return series so tests and CI are
# self-contained and leak-free.
# ---------------------------------------------------------------------------
def _trading_days(date_from: dt.date, date_to: dt.date) -> list[dt.date]:
    days = []
    cur = date_from
    while cur < date_to:
        if cur.weekday() < 5:  # Mon-Fri
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def load_returns(dataset_ref: str, date_from, date_to) -> tuple[list[float], list[dt.date]]:
    """
    Return (per_bar_returns, per_bar_day) for the pinned dataset window.

    Only deterministic fixture datasets are served here.  The sealed-window
    barrier is enforced before any data is produced.
    """
    assert_window_excludes_sealed_forward(date_from, date_to)

    d_from = _as_date(date_from)
    d_to = _as_date(date_to)
    ref = str(dataset_ref or "")

    if not (ref.startswith("synthetic:") or ref.startswith("fixture:")):
        # Approved/real datasets are out of scope for this repository+fixture
        # build; the live acquisition/admission path is separately gated.
        raise DatasetUnavailableError(
            f"dataset_ref '{ref}' is not a fixture dataset; real datasets are separately gated"
        )

    seed = int(hashlib.sha256(ref.encode("utf-8")).hexdigest()[:12], 16)
    rng = random.Random(seed)
    sigma = 0.0004  # ~4 bp per-minute amplitude; a research-null series

    returns: list[float] = []
    days: list[dt.date] = []
    for day in _trading_days(d_from, d_to):
        for _ in range(_BARS_PER_TRADING_DAY):
            returns.append((rng.random() - 0.5) * 2.0 * sigma)
            days.append(day)
    if not returns:
        raise InsufficientDataError("dataset window yields no trading-day bars")
    return returns, days


# ---------------------------------------------------------------------------
# Evaluation.
# ---------------------------------------------------------------------------
@dataclass
class SpecView:
    """A plain, framework-free view of the fields the evaluator needs."""

    symbol: str
    timeframe: str
    template: str
    dataset_ref: str
    date_from: dt.date
    date_to: dt.date
    parameters: dict = field(default_factory=dict)
    costs: dict = field(default_factory=dict)
    baseline: str = "no_change"
    success_criteria: dict = field(default_factory=dict)


def spec_view_from_model(spec) -> SpecView:
    return SpecView(
        symbol=spec.symbol,
        timeframe=spec.timeframe,
        template=spec.template,
        dataset_ref=spec.dataset_ref,
        date_from=_as_date(spec.date_from),
        date_to=_as_date(spec.date_to),
        parameters=dict(spec.parameters or {}),
        costs=dict(spec.costs or {}),
        baseline=spec.baseline or "no_change",
        success_criteria=dict(spec.success_criteria or {}),
    )


def _predict(template: str, window_returns: list[float]) -> int:
    """Return the predicted next-bar direction (+1 up / -1 down) for a rule."""
    s = sum(window_returns)
    if template == "mean_reversion":
        return 1 if s < 0 else -1
    if template == "momentum":
        return 1 if s > 0 else -1
    # Degenerate "always-up" rule used for buy_and_hold-style tests.
    return 1


def _max_drawdown(cumulative: list[float]) -> float:
    peak = 0.0
    max_dd = 0.0
    for v in cumulative:
        peak = max(peak, v)
        max_dd = max(max_dd, peak - v)
    return max_dd


def _digest(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def evaluate(spec: SpecView) -> dict:
    """
    Compute the deterministic result + verdict for a specification.

    Decision rule (the gates come from spec.success_criteria):
      * INSUFFICIENT_EVIDENCE if sample_bars < min_sample or
        trading_days < min_trading_days.
      * EVIDENCE_OF_EDGE if edge_vs_baseline_pp >= edge_margin_pp AND
        (cost_aware_pnl > 0 when require_cost_aware_pnl_positive).
      * NO_EDGE_DEMONSTRATED otherwise.
    """
    # Defense in depth: re-assert the barriers at evaluation time.
    assert_window_excludes_sealed_forward(spec.date_from, spec.date_to)
    assert_window_within_budget(spec.date_from, spec.date_to)

    returns, days = load_returns(spec.dataset_ref, spec.date_from, spec.date_to)

    gates = spec.success_criteria or {}
    k = int(spec.parameters.get("lookback", 5))
    k = max(1, k)
    cost_per_bar = float(spec.costs.get("cost_per_directional_bar", 8e-5))
    edge_margin_pp = float(gates.get("edge_margin_pp", 1.0))
    min_sample = int(gates.get("min_sample", 0))
    min_trading_days = int(gates.get("min_trading_days", 0))
    require_pnl_positive = bool(gates.get("require_cost_aware_pnl_positive", True))

    n = len(returns)
    # Labels: sign of the next bar's return; flats (exactly 0) excluded.
    preds: list[int] = []
    labels: list[int] = []
    signed_returns: list[float] = []
    for i in range(k, n - 1):
        nxt = returns[i + 1]
        if nxt == 0.0:
            continue
        label = 1 if nxt > 0 else -1
        pred = _predict(spec.template, returns[i - k + 1 : i + 1])
        preds.append(pred)
        labels.append(label)
        signed_returns.append(nxt)

    evaluated = len(labels)
    trading_days = len(set(days))

    def _verdict_payload(**extra) -> dict:
        base = {
            "net_expectancy_after_costs": 0.0,
            "uncertainty": 0.0,
            "max_drawdown": 0.0,
            "trade_count": 0,
            "baseline_label": spec.baseline,
            "accuracy": 0.0,
            "baseline_accuracy": 0.0,
            "edge_vs_baseline_pp": 0.0,
            "cost_aware_pnl": 0.0,
            "cost_sensitivity": {},
            "sample_bars": evaluated,
            "trading_days": trading_days,
            "evaluator_revision": EVALUATOR_REVISION,
        }
        base.update(extra)
        return base

    # Insufficient-evidence gate (checked before any edge claim).
    if evaluated == 0 or evaluated < min_sample or trading_days < min_trading_days:
        payload = _verdict_payload()
        payload["verdict"] = "insufficient_evidence"
        payload["tested_assumptions"] = _assumptions(spec, k, cost_per_bar)
        payload["data_limitations"] = _limitations(
            spec, evaluated, trading_days, min_sample, min_trading_days, insufficient=True
        )
        payload["result_digest"] = _digest(_digest_core(payload))
        payload["summary_text"] = _summary(spec, payload)
        return payload

    # Rule accuracy.
    correct = sum(1 for p, l in zip(preds, labels) if p == l)
    accuracy = correct / evaluated

    # Baseline accuracy.
    if spec.baseline in ("no_change", "majority"):
        ups = sum(1 for l in labels if l == 1)
        downs = evaluated - ups
        majority = 1 if ups >= downs else -1
        baseline_acc = (ups if majority == 1 else downs) / evaluated
    elif spec.baseline == "buy_and_hold":
        baseline_acc = sum(1 for l in labels if l == 1) / evaluated
    else:
        baseline_acc = 0.5

    edge_pp = (accuracy - baseline_acc) * 100.0

    # Cost-aware PnL: take the predicted direction each bar, pay a per-bar cost.
    def _pnl_at(mult: float) -> float:
        total = 0.0
        for p, r in zip(preds, signed_returns):
            total += p * r - cost_per_bar * mult
        return total

    cost_aware_pnl = _pnl_at(1.0)
    per_bar = [p * r - cost_per_bar for p, r in zip(preds, signed_returns)]
    mean_pnl = cost_aware_pnl / evaluated
    variance = sum((x - mean_pnl) ** 2 for x in per_bar) / evaluated if evaluated else 0.0
    stderr = math.sqrt(variance / evaluated) if evaluated else 0.0
    cumulative: list[float] = []
    running = 0.0
    for x in per_bar:
        running += x
        cumulative.append(running)
    max_dd = _max_drawdown(cumulative)
    trade_count = sum(1 for i in range(1, len(preds)) if preds[i] != preds[i - 1]) + (1 if preds else 0)

    cost_sensitivity = {
        "0.5x": round(_pnl_at(0.5), 10),
        "1.0x": round(cost_aware_pnl, 10),
        "2.0x": round(_pnl_at(2.0), 10),
    }

    payload = _verdict_payload(
        net_expectancy_after_costs=round(mean_pnl, 12),
        uncertainty=round(stderr, 12),
        max_drawdown=round(max_dd, 12),
        trade_count=trade_count,
        accuracy=round(accuracy, 10),
        baseline_accuracy=round(baseline_acc, 10),
        edge_vs_baseline_pp=round(edge_pp, 10),
        cost_aware_pnl=round(cost_aware_pnl, 12),
        cost_sensitivity=cost_sensitivity,
    )

    pnl_ok = (cost_aware_pnl > 0.0) if require_pnl_positive else True
    if edge_pp >= edge_margin_pp and pnl_ok:
        payload["verdict"] = "evidence_of_edge"
    else:
        payload["verdict"] = "no_edge_demonstrated"

    payload["tested_assumptions"] = _assumptions(spec, k, cost_per_bar)
    payload["data_limitations"] = _limitations(
        spec, evaluated, trading_days, min_sample, min_trading_days, insufficient=False
    )
    payload["result_digest"] = _digest(_digest_core(payload))
    payload["summary_text"] = _summary(spec, payload)
    return payload


def _digest_core(payload: dict) -> dict:
    """The subset of the result that defines reproducibility."""
    keys = [
        "verdict",
        "net_expectancy_after_costs",
        "uncertainty",
        "max_drawdown",
        "trade_count",
        "accuracy",
        "baseline_accuracy",
        "edge_vs_baseline_pp",
        "cost_aware_pnl",
        "cost_sensitivity",
        "sample_bars",
        "trading_days",
        "evaluator_revision",
    ]
    return {key: payload.get(key) for key in keys}


def _assumptions(spec: SpecView, k: int, cost_per_bar: float) -> list[str]:
    return [
        f"frozen rule family '{spec.template}' with lookback={k}",
        f"trivial baseline '{spec.baseline}'",
        f"flat per-directional-bar cost {cost_per_bar}",
        "next-bar contiguous direction label; exact-zero bars excluded",
        "no parameter tuning on the evaluated window; single evaluation",
    ]


def _limitations(spec, evaluated, trading_days, min_sample, min_trading_days, insufficient):
    items = [
        f"deterministic fixture dataset '{spec.dataset_ref}' (not live broker data)",
        f"{evaluated} evaluated bars across {trading_days} trading days",
        "historical only; the sealed forward window is excluded by construction",
    ]
    if insufficient:
        items.append(
            f"below the required sample ({min_sample} bars / {min_trading_days} trading days)"
        )
    return items


def _summary(spec: SpecView, payload: dict) -> str:
    """Deterministic one-paragraph summary built from recorded evidence only."""
    verdict_label = {
        "evidence_of_edge": "Evidence of edge",
        "no_edge_demonstrated": "No edge demonstrated",
        "insufficient_evidence": "Insufficient evidence",
    }.get(payload["verdict"], payload["verdict"])
    if payload["verdict"] == "insufficient_evidence":
        return (
            f"{verdict_label}: {spec.template} on {spec.symbol} {spec.timeframe} produced "
            f"{payload['sample_bars']} usable bars across {payload['trading_days']} trading days, "
            "below the registered minimum; no edge claim is made."
        )
    return (
        f"{verdict_label}: {spec.template} on {spec.symbol} {spec.timeframe} scored "
        f"{payload['accuracy'] * 100:.2f}% vs the {payload['baseline_label']} baseline "
        f"{payload['baseline_accuracy'] * 100:.2f}% (edge {payload['edge_vs_baseline_pp']:+.2f}pp); "
        f"cost-aware PnL {payload['cost_aware_pnl']:+.4f} over {payload['sample_bars']} bars."
    )
