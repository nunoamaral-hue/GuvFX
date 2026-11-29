"""Fills → shared metrics ledger bridge (GuvFX-TIM roadmap: connect reconciled
fills to the canonical realised-P&L ledger that metric parity consumes).

Turns a reconciled stream of intent/order/acknowledgement/fill events into a
**versioned, timestamped realised-P&L ledger** with stable event ids and
provenance back to the originating order and fill. The ledger is the single
source of truth the three application paths agree on (replay, Strategy Lab's
drawdown helper, reporting's closed-trade stats).

Pinned conventions (ledger_version "1.0", curve "realised_only"):
  * **Inventory / cost basis:** weighted-average cost (WAC) per symbol.
  * **Realised P&L** is recognised at a position-REDUCING fill:
    ``closed_qty * (fill_price - avg_cost) * direction`` (long direction +1).
  * **Fees** are attributed to the round-trip and realised AT CLOSE together with
    the P&L: a reducing fill releases the proportional share of the position's
    accumulated open fees (``closed_qty / position_qty``) plus its own fee. An
    **open position** at period end contributes nothing to the realised curve —
    its accumulated fees are deferred to its eventual close (matching the broker
    ``Trade`` model, where commission lives on the closed trade, and reporting,
    which counts only closed trades).
  * **Ordering rule:** events are processed in ``(time_utc, sequence)`` order,
    deduplicated by ``event_id``. Each ledger event's id is ``"ledger:<fill id>"``
    (stable, tied to its originating fill).
  * **Equity** = ``start_equity + Σ realised net``; **net return** =
    ``Σ realised net / start_equity``; **max drawdown** = peak-to-trough on the
    realised equity curve (the starting-equity offset cancels, so it equals the
    money drawdown reporting and Strategy Lab compute).
  * Single currency for v1. A position **flip** (a fill larger than the open
    position, crossing through zero) is **rejected** — out of scope for v1.

Float-free: quantities, prices, fees and P&L are ``decimal.Decimal``, emitted as
canonical strings. ``to_metric_ledger`` projects to the ``metric_parity`` ledger.
"""

from __future__ import annotations

from decimal import Decimal

from research.market_data.contracts import (
    ContractError,
    canonical_json_bytes,
    sha256_hex,
)
from research.market_data.order_state import SIDES, _sort_key, _validate_common

LEDGER_VERSION = "1.0"
CURVE = "realised_only"
COST_BASIS = "weighted_average"


def _dec(value, field: str, *, positive=False, non_negative=False) -> Decimal:
    if not isinstance(value, str):
        raise ContractError(f"{field} must be a decimal string")
    try:
        d = Decimal(value)
    except Exception:
        raise ContractError(f"{field} is not a valid decimal") from None
    if not d.is_finite():
        raise ContractError(f"{field} must be finite")
    if positive and d <= 0:
        raise ContractError(f"{field} must be positive")
    if non_negative and d < 0:
        raise ContractError(f"{field} must be non-negative")
    return d


class _Pos:
    __slots__ = ("qty", "avg", "open_fee")

    def __init__(self):
        self.qty = Decimal(0)     # signed: long +, short -
        self.avg = Decimal(0)
        self.open_fee = Decimal(0)


def build_ledger(fill_events: list[dict], *, start_equity: str, currency: str = "USD") -> dict:
    """Reconcile fills into the versioned realised-P&L ledger (see module docstring).

    Deterministic and idempotent: duplicate ``event_id``s are ignored, and the
    output depends only on the ``(time_utc, sequence)`` order, not delivery order.
    """
    start = _dec(start_equity, "start_equity")
    ordered = sorted(fill_events, key=_sort_key)
    orders: dict[str, dict] = {}
    positions: dict[str, _Pos] = {}
    seen: dict[str, bytes] = {}
    ledger: list[dict] = []
    seq = 0

    for ev in ordered:
        _validate_common(ev)
        eid = ev["event_id"]
        key = canonical_json_bytes(ev)
        prev = seen.get(eid)
        if prev is not None:
            if prev != key:
                raise ContractError("conflicting duplicate event_id (same id, different payload)")
            continue  # identical re-delivery: idempotent
        seen[eid] = key
        etype = ev["event_type"]
        oid = ev["order_id"]
        symbol = ev["symbol"]

        if etype in ("intent", "order"):
            side = ev.get("side")
            if side not in SIDES:
                raise ContractError("intent/order side must be buy or sell")
            if "size" not in ev:
                raise ContractError("intent/order missing field: size")
            size = _dec(ev["size"], "size", positive=True)
            cur = orders.get(oid)
            if cur is None:
                orders[oid] = {"symbol": symbol, "side": side, "size": size}
            elif cur["symbol"] != symbol or cur["side"] != side or cur["size"] != size:
                raise ContractError("order field mismatch across events")
            continue
        if etype == "acknowledgement":
            if oid not in orders:
                raise ContractError("acknowledgement for unknown order")
            continue
        if etype != "fill":
            raise ContractError("unknown event_type")

        o = orders.get(oid)
        if o is None:
            raise ContractError("fill for unknown order")
        if o["symbol"] != symbol:
            raise ContractError("fill symbol does not match order")
        for req in ("filled_qty", "price"):
            if req not in ev:
                raise ContractError(f"fill missing field: {req}")
        qty = _dec(ev["filled_qty"], "filled_qty", positive=True)
        price = _dec(ev["price"], "price", positive=True)
        fee = _dec(ev.get("fee", "0"), "fee", non_negative=True)
        side = o["side"]
        signed = qty if side == "buy" else -qty

        p = positions.setdefault(symbol, _Pos())
        cur_qty = p.qty
        same_dir = cur_qty == 0 or (cur_qty > 0 and signed > 0) or (cur_qty < 0 and signed < 0)

        if same_dir:
            # Opening / increasing: WAC update, accumulate fee; no realised event.
            total_abs = abs(cur_qty) + qty
            p.avg = (abs(cur_qty) * p.avg + qty * price) / total_abs
            p.qty = cur_qty + signed
            p.open_fee = p.open_fee + fee
            continue

        # Reducing / closing. Reject a flip (fill larger than the open position).
        if qty > abs(cur_qty):
            raise ContractError("position flip (fill exceeds open position) not supported in v1")
        direction = Decimal(1) if cur_qty > 0 else Decimal(-1)
        avg_at_close = p.avg
        gross = qty * (price - avg_at_close) * direction
        frac = qty / abs(cur_qty)
        released_open_fee = p.open_fee * frac
        released_fee = released_open_fee + fee
        p.open_fee = p.open_fee - released_open_fee
        p.qty = cur_qty - direction * qty
        if p.qty == 0:
            p.avg = Decimal(0)
            p.open_fee = Decimal(0)
        net = gross - released_fee

        ledger.append({
            "sequence": seq,
            "time_utc": ev["time_utc"],
            "event_id": f"ledger:{eid}",
            "kind": "realised_pnl",
            "symbol": symbol,
            "realized_pnl": str(net),
            "gross_pnl": str(gross),
            "fee": str(released_fee),
            "position_after": str(p.qty),
            "provenance": {
                "order_id": oid,
                "fill_event_id": eid,
                "closed_qty": str(qty),
                "avg_cost": str(avg_at_close),
                "fill_price": str(price),
            },
        })
        seq += 1

    return {
        "ledger_version": LEDGER_VERSION,
        "curve": CURVE,
        "cost_basis": COST_BASIS,
        "currency": currency,
        "start_equity": str(start),
        "events": ledger,
    }


def to_metric_ledger(ledger: dict) -> dict:
    """Project the fills ledger to the ``metric_parity`` ledger (realised net per event)."""
    return {
        "schema_version": "1.0",
        "currency": ledger["currency"],
        "start_equity": ledger["start_equity"],
        "events": [
            {
                "sequence": e["sequence"],
                "time_utc": e["time_utc"],
                "event_id": e["event_id"],
                "realized_pnl": e["realized_pnl"],
                "label": e["provenance"]["order_id"],
            }
            for e in ledger["events"]
        ],
    }


def realised_series(ledger: dict) -> list[Decimal]:
    """The per-event realised net P&L series (Decimal), in ledger order."""
    return [Decimal(e["realized_pnl"]) for e in ledger["events"]]


def ledger_digest(ledger: dict) -> str:
    """SHA-256 over canonical JSON of the versioned ledger (provenance included)."""
    return sha256_hex(canonical_json_bytes(ledger))
