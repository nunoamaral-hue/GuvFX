"""Deterministic order-state reconciliation (GuvFX-TIM roadmap: execution
simulator). Folds a synthetic stream of intent / order / acknowledgement / fill
events into order states, positions and realized PnL, such that a replay yields
**identical** results regardless of delivery order or duplication, and can resume
from a checkpoint after a restart.

Dependency-free and float-free: quantities, prices and fees are canonical decimal
strings compared with ``decimal.Decimal``. The reconciler is:

  * **idempotent** — a repeated ``event_id`` is ignored (no double-counting);
  * **order-independent** — events are folded in (time_utc, sequence) order, so an
    out-of-order delivery reconciles to the same state;
  * **resumable** — the fold state is serialisable, so reconciling a prefix then
    the suffix equals reconciling the whole stream (restart recovery).

PnL is cash-basis: ``realized_pnl = Σ(sell proceeds − buy cost) − fees``. It is
the true realized PnL when a symbol's net position is flat; positions are also
reported so a non-flat book is explicit.
"""

from __future__ import annotations

from decimal import Decimal, localcontext

from research.market_data.contracts import (
    ContractError,
    canonical_json_bytes,
    find_prohibited_key,
    parse_canonical_utc_instant,
    sha256_hex,
)

EVENT_TYPES = ("intent", "order", "acknowledgement", "fill")
SIDES = ("buy", "sell")
_STATUS = {"intended": 0, "working": 1, "acknowledged": 2, "partially_filled": 3, "filled": 4}


class ReconcileState:
    """Serialisable fold state — a restart reloads this and continues."""

    __slots__ = ("orders", "cash", "positions", "fees_total", "seen_ids", "event_count")

    def __init__(self):
        self.orders: dict[str, dict] = {}
        self.cash: dict[str, Decimal] = {}         # per-symbol: sell proceeds − buy cost (ex fees)
        self.positions: dict[str, Decimal] = {}    # per-symbol net qty (buy +, sell −)
        self.fees_total = Decimal(0)
        # event_id -> canonical bytes of the event, so an identical re-delivery is
        # skipped (idempotent) while a CONFLICTING duplicate (same id, different
        # payload) is rejected. Persists across fold() calls for restart dedup.
        self.seen_ids: dict[str, bytes] = {}
        self.event_count = 0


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


def _sort_key(ev: dict):
    # Presence is checked here (sorting runs before _validate_common) so a missing
    # ordering field fails closed with ContractError, not a bare KeyError.
    if not isinstance(ev, dict) or "time_utc" not in ev or "sequence" not in ev:
        raise ContractError("event missing ordering field: time_utc/sequence")
    inst = parse_canonical_utc_instant(ev["time_utc"])
    seq = ev["sequence"]
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
        raise ContractError("event.sequence must be a non-negative integer")
    # UtcInstant is unhashable but orderable; pair with sequence for a total order.
    return (inst.epoch_seconds, inst, seq)


def _validate_common(ev: dict) -> None:
    if not isinstance(ev, dict):
        raise ContractError("event must be an object")
    if find_prohibited_key(ev):
        raise ContractError("prohibited key in event")
    for req in ("event_id", "event_type", "order_id", "symbol", "time_utc", "sequence"):
        if req not in ev:
            raise ContractError(f"event missing field: {req}")
    if ev["event_type"] not in EVENT_TYPES:
        raise ContractError("event_type invalid")
    for s in ("event_id", "order_id", "symbol"):
        if not isinstance(ev[s], str) or not ev[s]:
            raise ContractError(f"{s} must be a non-empty string")


def fold(events: list[dict], state: ReconcileState) -> ReconcileState:
    """Fold events into ``state`` in (time, sequence) order, idempotently.

    Decimal math runs at a wide fixed precision so sums stay exact and
    order-independent at any realistic scale.
    """
    ordered = sorted(events, key=_sort_key)
    with localcontext() as ctx:
        ctx.prec = 60
        _fold_ordered(ordered, state)
    return state


def _fold_ordered(ordered: list[dict], state: ReconcileState) -> None:
    for ev in ordered:
        _validate_common(ev)
        eid = ev["event_id"]
        key = canonical_json_bytes(ev)
        prev = state.seen_ids.get(eid)
        if prev is not None:
            if prev != key:
                raise ContractError("conflicting duplicate event_id (same id, different payload)")
            continue  # idempotent: identical re-delivery counted once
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
            existing = state.orders.get(oid)
            if existing is None:
                state.orders[oid] = {
                    "symbol": symbol, "side": side, "size": size,
                    "status": "intended" if etype == "intent" else "working",
                    "filled_qty": Decimal(0), "fees": Decimal(0),
                }
            else:
                if existing["symbol"] != symbol or existing["side"] != side or existing["size"] != size:
                    raise ContractError("order field mismatch across events")
                if etype == "order":
                    existing["status"] = _max_status(existing["status"], "working")

        elif etype == "acknowledgement":
            o = state.orders.get(oid)
            if o is None:
                raise ContractError("acknowledgement for unknown order")
            if o["symbol"] != symbol:
                raise ContractError("acknowledgement symbol does not match order")
            o["status"] = _max_status(o["status"], "acknowledged")

        elif etype == "fill":
            o = state.orders.get(oid)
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
            new_filled = o["filled_qty"] + qty
            if new_filled > o["size"]:
                raise ContractError("fill exceeds order size (overfill)")
            o["filled_qty"] = new_filled
            o["fees"] = o["fees"] + fee
            o["status"] = "filled" if new_filled == o["size"] else _max_status(o["status"], "partially_filled")
            side = o["side"]
            signed = qty if side == "buy" else -qty
            state.positions[symbol] = state.positions.get(symbol, Decimal(0)) + signed
            notional = qty * price
            # cash = sell proceeds − buy cost (fees tracked separately)
            delta = notional if side == "sell" else -notional
            state.cash[symbol] = state.cash.get(symbol, Decimal(0)) + delta
            state.fees_total = state.fees_total + fee

        state.seen_ids[eid] = key
        state.event_count += 1


def _max_status(a: str, b: str) -> str:
    """Status only advances; a late/duplicate lower-rank event never regresses it."""
    return a if _STATUS[a] >= _STATUS[b] else b


def finalize(state: ReconcileState) -> dict:
    """Canonical reconciled summary.

    ``realized_pnl`` is **cash-basis** (``Σ(sell proceeds − buy cost) − fees``): it
    equals true realized P&L only when every symbol is FLAT. ``all_flat`` says
    whether that holds; ``positions`` exposes any open net quantity. A
    weighted-average-cost realised-P&L ledger with open-position handling is a
    separate, richer artifact (the fills→ledger bridge).
    """
    with localcontext() as ctx:
        ctx.prec = 60
        realized = sum(state.cash.values(), Decimal(0)) - state.fees_total
    all_flat = all(q == 0 for q in state.positions.values())
    return {
        "event_count": state.event_count,
        "all_flat": all_flat,
        "orders": {
            oid: {
                "symbol": o["symbol"], "side": o["side"],
                "size": str(o["size"]), "status": o["status"],
                "filled_qty": str(o["filled_qty"]), "fees": str(o["fees"]),
            }
            for oid, o in sorted(state.orders.items())
        },
        "positions": {s: str(q) for s, q in sorted(state.positions.items())},
        "net_cash_flow": {s: str(c) for s, c in sorted(state.cash.items())},
        "fees_total": str(state.fees_total),
        "realized_pnl": str(realized),
    }


def reconcile(events: list[dict], state: ReconcileState | None = None) -> dict:
    """Reconcile a full event stream into the canonical state summary."""
    state = state or ReconcileState()
    fold(events, state)
    return finalize(state)


def state_digest(summary: dict) -> str:
    """SHA-256 over canonical JSON of the reconciled summary."""
    return sha256_hex(canonical_json_bytes(summary))
