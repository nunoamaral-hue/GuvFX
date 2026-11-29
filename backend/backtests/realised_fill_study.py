"""Strategy Lab — realised-fill research run (GuvFX-TIM roadmap, ADR-0138).

An authenticated, owner-scoped Strategy Lab entry point that runs a *realised-fill
study*: it consumes a reconciled fill stream via the canonical
``research.market_data.fill_ledger`` contract and reports realised equity / net
return / maximum drawdown using Strategy Lab's OWN metric mathematics (the
evaluator's ``_max_drawdown`` over the realised cumulative — the same helper that
produces ``StrategyLabResult.max_drawdown``). It is therefore an INDEPENDENT metric
path from the Decimal replay reference, sharing only the ledger contract (the
realised series and observation boundaries).

This is additive to the existing bar-based Strategy Lab flow (spec → job →
evaluate(bars)); it does not change it. Provenance from every ledger event (its
order and fill ids) is preserved through the returned result.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from django.core.exceptions import PermissionDenied

# The canonical ledger contract (repo-root research.market_data — importable in the
# Django runtime via the backend `research` package's extended search path).
from research.market_data import fill_ledger as _fl
# Strategy Lab's OWN drawdown helper (the evaluator's), not a replay/metric_parity call.
from backtests.strategy_lab import _max_drawdown

ORIGIN = "realised_fill"


@dataclass(frozen=True)
class RealisedFillStudyResult:
    owner_id: int
    origin: str
    ledger_digest: str
    observation_count: int
    start_equity: str
    realised_pnl: str          # 2dp display
    final_equity: str          # 2dp display
    net_return_pct: str        # 2dp display (percent)
    max_drawdown: str          # 2dp display
    provenance: list = field(default_factory=list)


def _q2(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"))


def run_realised_fill_study(user, *, fills, start_equity, symbol="EURUSD", currency="USD") -> RealisedFillStudyResult:
    """Run an owner-scoped realised-fill study and return its result.

    Raises ``PermissionDenied`` without an authenticated user. The metrics are
    computed with Strategy Lab's own float math over the realised cumulative, and
    rounded at the display boundary; the canonical ledger stays Decimal.
    """
    if user is None or not getattr(user, "is_authenticated", False):
        raise PermissionDenied("authentication required")

    ledger = _fl.build_ledger(fills, start_equity=str(start_equity), currency=currency)
    start = Decimal(ledger["start_equity"])

    # Realised cumulative (floats) — the Strategy Lab representation.
    cumulative, running = [], 0.0
    provenance = []
    for ev in ledger["events"]:
        running += float(Decimal(ev["realized_pnl"]))
        cumulative.append(running)
        provenance.append({
            "event_id": ev["event_id"],
            "order_id": ev["provenance"]["order_id"],
            "fill_event_id": ev["provenance"]["fill_event_id"],
        })

    net = cumulative[-1] if cumulative else 0.0
    max_dd = _max_drawdown(cumulative)            # Strategy Lab's own helper
    final_equity = start + Decimal(str(net))
    net_return_pct = (Decimal(str(net)) / start * 100) if start != 0 else Decimal(0)

    return RealisedFillStudyResult(
        owner_id=user.id,
        origin=ORIGIN,
        ledger_digest=_fl.ledger_digest(ledger),
        observation_count=len(cumulative),
        start_equity=str(start),
        realised_pnl=str(_q2(net)),
        final_equity=str(_q2(final_equity)),
        net_return_pct=str(_q2(net_return_pct)),
        max_drawdown=str(_q2(max_dd)),
        provenance=provenance,
    )
