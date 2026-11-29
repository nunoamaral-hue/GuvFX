"""Deterministic metric parity over a frozen event ledger (GuvFX-TIM roadmap:
metric parity / QuantStats reference, pure-Python cross-check).

A *frozen event ledger* is an immutable, timestamped series of realized-PnL
events applied to a starting equity. This module folds it into an equity curve,
net return and maximum drawdown, deterministically and **float-free** (all money
and ratios are ``decimal.Decimal`` and emitted as canonical strings). The point
is parity: the same metrics must come out whatever the observation boundary —
computing over the whole ledger must equal stitching a replay from a checkpoint —
and must equal the hand-calculated expectations pinned in the test.

No QuantStats / external reporting dependency is introduced (not authorised); the
expected equity, net return and max drawdown are hand-derived and checked here.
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

SCHEMA_VERSION = "1.0"
# Fixed scale for derived ratios (net return, drawdown ratio). Money keeps the
# ledger's own scale exactly; ratios are quantized at this scale, ROUND_HALF_EVEN.
_RATIO_QUANT = Decimal("0.000000000001")  # 1e-12
_PRECISION = 60


class LedgerState:
    """Mutable fold state — fully serialisable, so a replay can resume from it."""

    __slots__ = ("equity", "peak", "max_dd_abs", "max_dd_ratio", "curve", "peaks",
                 "count", "last_seq", "last_time", "seen_ids", "start_equity")

    def __init__(self, start_equity: Decimal):
        self.start_equity = start_equity
        self.equity = start_equity
        self.peak = start_equity
        self.max_dd_abs = Decimal(0)
        self.max_dd_ratio = Decimal(0)
        self.curve = [start_equity]
        self.peaks = [start_equity]
        self.count = 0
        self.last_seq: int | None = None
        self.last_time = None
        self.seen_ids: set[str] = set()


def _require_decimal(value, field: str) -> Decimal:
    if not isinstance(value, str):
        raise ContractError(f"{field} must be a decimal string")
    try:
        d = Decimal(value)
    except Exception:
        raise ContractError(f"{field} is not a valid decimal") from None
    if not d.is_finite():
        raise ContractError(f"{field} must be finite")
    return d


def validate_ledger(ledger: dict) -> None:
    if not isinstance(ledger, dict):
        raise ContractError("ledger must be an object")
    prohibited = find_prohibited_key(ledger)
    if prohibited:
        raise ContractError(f"prohibited key in ledger: {prohibited}")
    allowed = {"schema_version", "currency", "start_equity", "events"}
    if set(ledger) - allowed:
        raise ContractError(f"unknown ledger fields: {sorted(set(ledger) - allowed)}")
    for field in allowed:
        if field not in ledger:
            raise ContractError(f"ledger missing field: {field}")
    if ledger["schema_version"] != SCHEMA_VERSION:
        raise ContractError("ledger schema_version must be '1.0'")
    if _require_decimal(ledger["start_equity"], "start_equity") < 0:
        raise ContractError("start_equity must be non-negative")
    if not isinstance(ledger["events"], list) or not ledger["events"]:
        raise ContractError("events must be a non-empty list")
    for ev in ledger["events"]:
        if not isinstance(ev, dict) or set(ev) - {"sequence", "time_utc", "event_id", "realized_pnl", "label"}:
            raise ContractError("event has wrong field set")
        for req in ("sequence", "time_utc", "event_id", "realized_pnl"):
            if req not in ev:
                raise ContractError(f"event missing field: {req}")


def fold(events: list[dict], state: LedgerState) -> LedgerState:
    """Fold realized-PnL events into ``state`` in strict (time, sequence) order.

    Rejects duplicate ``event_id``, non-increasing ``sequence`` and non-increasing
    ``time_utc`` — a frozen ledger is append-only and strictly ordered, so a
    disordered or duplicated event is a producer error, not something to repair.
    """
    with localcontext() as ctx:
        ctx.prec = _PRECISION
        for ev in events:
            # Screen every event on the resume path too (not only via validate_ledger).
            if find_prohibited_key(ev):
                raise ContractError("prohibited key in event")
            eid = ev["event_id"]
            if not isinstance(eid, str) or not eid:
                raise ContractError("event_id must be a non-empty string")
            if eid in state.seen_ids:
                raise ContractError("event_id must be unique")
            seq = ev["sequence"]
            if not isinstance(seq, int) or isinstance(seq, bool) or seq < 0:
                raise ContractError("event.sequence must be a non-negative integer")
            if state.last_seq is not None and seq <= state.last_seq:
                raise ContractError("event.sequence must be strictly increasing")
            t = parse_canonical_utc_instant(ev["time_utc"])
            if state.last_time is not None and not (t > state.last_time):
                raise ContractError("event.time_utc must be strictly increasing")
            pnl = _require_decimal(ev["realized_pnl"], "realized_pnl")

            state.equity = state.equity + pnl
            if state.equity > state.peak:
                state.peak = state.equity
            dd = state.peak - state.equity
            if dd > state.max_dd_abs:
                state.max_dd_abs = dd
            if state.peak > 0:
                ratio = dd / state.peak
                if ratio > state.max_dd_ratio:
                    state.max_dd_ratio = ratio
            state.curve.append(state.equity)
            state.peaks.append(state.peak)
            state.count += 1
            state.last_seq = seq
            state.last_time = t
            state.seen_ids.add(eid)
    return state


def finalize(state: LedgerState) -> dict:
    """Produce the canonical, string-valued metric summary for ``state``."""
    with localcontext() as ctx:
        ctx.prec = _PRECISION
        net_return = Decimal(0)
        if state.start_equity != 0:
            net_return = (state.equity - state.start_equity) / state.start_equity
        net_return_q = net_return.quantize(_RATIO_QUANT)
        dd_ratio_q = state.max_dd_ratio.quantize(_RATIO_QUANT)
    return {
        "observation_count": state.count,
        "start_equity": str(state.start_equity),
        "final_equity": str(state.equity),
        "net_return": str(net_return_q),
        "max_drawdown_abs": str(state.max_dd_abs),
        "max_drawdown_ratio": str(dd_ratio_q),
        "equity_curve": [str(x) for x in state.curve],
        "peak_curve": [str(x) for x in state.peaks],
    }


def compute_metrics(ledger: dict) -> dict:
    """Validate a frozen ledger and fold it into the canonical metric summary."""
    validate_ledger(ledger)
    state = LedgerState(Decimal(ledger["start_equity"]))
    fold(ledger["events"], state)
    return finalize(state)


def metrics_digest(metrics: dict) -> str:
    """SHA-256 over canonical JSON of the metric summary — the parity reference."""
    return sha256_hex(canonical_json_bytes(metrics))
