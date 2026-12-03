"""
Strategy Lab — XAUUSD higher-timeframe pullback study (GuvFX-TIM, ADR-0144).

Deterministic, pure-stdlib research study that answers ONE frozen question on
fixtures only:

    Does waiting for a 15-minute confirmation improve ENTRY on the same 4-hour
    XAUUSD pullback opportunities, versus entering at the next 4-hour candle
    after the 4-hour setup confirms?

This is an ADDITIVE Strategy Lab study in the spirit of ``realised_fill_study``
(ADR-0138/0139): it REUSES Strategy Lab primitives — the sealed-window barrier
and ``_max_drawdown`` from :mod:`backtests.strategy_lab`, the gold session
calendar via :mod:`research.market_data.tim_session_calendar`, and the canonical
digest helpers from :mod:`research.market_data.contracts` — but it does NOT
modify the generic evaluator, the bar flow, or the durable queue.

Everything here is point-in-time: a candle is visible at a decision time only if
it is COMPLETE and its close-time is at or before that decision time. Incomplete
or future candles are never read; exits are evaluated one candle at a time, in
order, after entry only. The gold session calendar gates entry eligibility.

The full frozen specification (setup / trigger / invalidation / exit / risk /
verdict / coverage) lives in ADR-0144 and is pinned, unchanged, as the module
constants below. The verdict vocabulary is Strategy Lab's own
(``insufficient_evidence`` / ``evidence_of_edge`` / ``no_edge_demonstrated``).

PnL is reported in **R-multiples** (multiples of the risked stop distance) so no
account balance, lot size, or money figure is invented. Every fill applies a
**simulated** half-spread and is labelled as such.
"""
from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass, field, replace

from backtests.strategy_lab import (
    SealedWindowError,
    _max_drawdown,
    assert_window_excludes_sealed_forward,
)
from research.market_data import contracts as _c
from research.market_data import tim_instrument_registry as _reg
from research.market_data import tim_session_calendar as _cal

# Evaluator revisions this build can reproduce. The revision is recorded on every result and hashed
# into both spec_digest and result_digest, so each revision has its OWN digest for the same inputs.
#   * v1 — the original study (ADR-0144): NO admissible-window gate; any complete, in-session H4 bar
#     with enough visible history is a setup candidate.
#   * v2 — ADR-0147 (+ Part 29 refinement): opportunity detection enforces the admissible study
#     interval [date_from 00:00Z, date_to 00:00Z) on the SETUP bar's CONFIRMATION (close) instant --
#     the moment the setup becomes knowable -- so a bar that opens in-window but closes at/after
#     date_to is NOT a study opportunity. Pre-window warm-up candles still inform the trend/pullback
#     of in-window setups via _visible; the post-window exit tail is used only for exits.
EVALUATOR_REVISION_V1 = "htf-pullback-study-v1"
EVALUATOR_REVISION_V2 = "htf-pullback-study-v2"
# Current revision stamped on NEW results. A persisted study is always replayed at ITS stored
# revision (see reproduce()), so upgrading this constant never changes an already-saved digest.
EVALUATOR_REVISION = EVALUATOR_REVISION_V2
# revision -> whether the in-window (confirmation-instant) gate is applied. v1 predates the gate.
_REVISION_WINDOW_GATE = {
    EVALUATOR_REVISION_V1: False,
    EVALUATOR_REVISION_V2: True,
}
# The revisions this build can faithfully reproduce (stable, insertion order).
SUPPORTED_EVALUATOR_REVISIONS = tuple(_REVISION_WINDOW_GATE)

STUDY_ID = "htf_pullback_confirmation_v1"
GOLD_CALENDAR_ID = "is6_xauusd_std_v1"


def is_supported_revision(revision: str) -> bool:
    """True iff this build can reproduce a study recorded at ``revision``."""
    return revision in _REVISION_WINDOW_GATE

# Verdict vocabulary (Strategy Lab's own; bare strings to keep this core
# Django-free — matches how backtests.strategy_lab emits verdicts).
VERDICT_INSUFFICIENT = "insufficient_evidence"
VERDICT_EVIDENCE_OF_EDGE = "evidence_of_edge"
VERDICT_NO_EDGE = "no_edge_demonstrated"

# Per-opportunity dispositions.
TAKEN = "taken"
EXPIRED = "expired"        # variant A: next 4H entry bar missing/out-of-session
MISSED = "missed"          # variant B: no 15M trigger within the window
INVALIDATED = "invalidated"  # price broke the invalidation level before entry
UNRESOLVED = "unresolved"  # fixture ran out of exit candles before an exit

_UP = "up"
_DOWN = "down"

# Rounding applied to every derived float before it enters the result/digest,
# for cross-platform digest stability.
_ROUND = 10


class StudySpecError(ValueError):
    """The frozen study specification is malformed."""


class BundleError(ValueError):
    """The candle bundle is malformed or internally inconsistent."""


class UnsupportedEvaluatorRevision(ValueError):
    """Asked to evaluate/replay at an evaluator revision this build cannot reproduce.

    Raised by :func:`evaluate_study` (and therefore by a cold reproduce) when a persisted study's
    recorded revision is not in :data:`SUPPORTED_EVALUATOR_REVISIONS` -- e.g. a record written by a
    newer build and replayed on an older one. It is an EXPLICIT, honest outcome: the replay refuses
    rather than silently recomputing at the current revision (which would fabricate a different,
    non-matching digest)."""


# ---------------------------------------------------------------------------
# Frozen specification.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class HtfPullbackSpec:
    """The frozen study specification. All knobs live here and nowhere else.

    ``date_from``/``date_to`` bound the admissible study interval as a half-open
    UTC range ``[date_from 00:00Z, date_to 00:00Z)``. Under EVALUATOR_REVISION v2
    an H4 setup is EVALUATED iff its bar CONFIRMS (closes) inside this interval --
    the cutoff is pinned at the instant the setup becomes knowable, so a bar that
    opens in-window but closes at/after ``date_to`` is NOT a study opportunity
    (enforced in :func:`detect_opportunities`). Pre-window warm-up candles still
    inform the trend and pullback of in-window setups but never create
    opportunities; the post-window exit tail is used only for exits; and the sealed
    forward window is refused outright. ``spread_scale`` is the cost-sensitivity
    multiplier applied to ``spread_price`` for a single run (1.0 is the headline;
    the study reruns itself at 0.5/1.0/2.0).
    """

    symbol: str = "XAUUSD"
    calendar_id: str = GOLD_CALENDAR_ID
    date_from: str = "2026-11-02"   # inclusive UTC date
    date_to: str = "2026-11-28"     # exclusive UTC date (precedes the sealed window)

    # Setup
    trend_lookback_days: int = 1
    pullback_len: int = 2

    # Trigger
    trigger_window_bars_15m: int = 16

    # Risk / exit (R-multiples)
    stop_mult: float = 1.0
    tp_mult: float = 1.5
    max_hold_bars: int = 6
    invalidation_buffer: float = 0.0

    # Simulated cost (price units)
    spread_price: float = 0.30
    spread_scale: float = 1.0

    # Verdict gates
    min_opportunities: int = 30
    min_trades: int = 20
    min_sessions: int = 10
    edge_margin_R: float = 0.10

    def validate(self) -> None:
        if self.trend_lookback_days < 1:
            raise StudySpecError("trend_lookback_days must be >= 1")
        if self.pullback_len < 1:
            raise StudySpecError("pullback_len must be >= 1")
        if self.trigger_window_bars_15m < 1:
            raise StudySpecError("trigger_window_bars_15m must be >= 1")
        if self.stop_mult <= 0 or self.tp_mult <= 0:
            raise StudySpecError("stop_mult and tp_mult must be > 0")
        if self.max_hold_bars < 1:
            raise StudySpecError("max_hold_bars must be >= 1")
        if self.spread_price < 0 or self.spread_scale < 0:
            raise StudySpecError("spread must be >= 0")
        # Sealed-window barrier at spec build (defense in depth; re-checked in run).
        assert_window_excludes_sealed_forward(self.date_from, self.date_to)

    def canonical(self, revision: str = EVALUATOR_REVISION) -> dict:
        """Canonical spec dict. ``revision`` stamps the evaluator revision (the ONLY
        revision-dependent field); it defaults to the current revision for new runs and is the
        STORED revision on a cold reproduce, so a v1 study's spec_digest stays reproducible."""
        return {
            "study_id": STUDY_ID,
            "symbol": self.symbol,
            "calendar_id": self.calendar_id,
            "date_from": self.date_from,
            "date_to": self.date_to,
            "trend_lookback_days": self.trend_lookback_days,
            "pullback_len": self.pullback_len,
            "trigger_window_bars_15m": self.trigger_window_bars_15m,
            "stop_mult": self.stop_mult,
            "tp_mult": self.tp_mult,
            "max_hold_bars": self.max_hold_bars,
            "invalidation_buffer": self.invalidation_buffer,
            "spread_price": self.spread_price,
            "spread_scale": self.spread_scale,
            "min_opportunities": self.min_opportunities,
            "min_trades": self.min_trades,
            "min_sessions": self.min_sessions,
            "edge_margin_R": self.edge_margin_R,
            "evaluator_revision": revision,
        }

    def digest(self, revision: str = EVALUATOR_REVISION) -> str:
        return _c.sha256_hex(_c.canonical_json_bytes(self.canonical(revision)))

    @classmethod
    def from_canonical(cls, d: dict) -> "HtfPullbackSpec":
        """Rebuild a spec from its canonical dict (ignores study_id / revision).

        Used to REPRODUCE a persisted study from its retained ``input_ref`` — a
        cold reader recomputes rather than copy-verifies.
        """
        fields = {
            k: d[k]
            for k in (
                "symbol", "calendar_id", "date_from", "date_to", "trend_lookback_days",
                "pullback_len", "trigger_window_bars_15m", "stop_mult", "tp_mult",
                "max_hold_bars", "invalidation_buffer", "spread_price", "spread_scale",
                "min_opportunities", "min_trades", "min_sessions", "edge_margin_R",
            )
            if k in d
        }
        return cls(**fields)


# ---------------------------------------------------------------------------
# Candles.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Candle:
    open_time: str   # canonical UTC 'Z', minute-aligned
    close_time: str  # canonical UTC 'Z', minute-aligned
    open: float
    high: float
    low: float
    close: float
    complete: bool

    @property
    def open_min(self) -> int:
        return _epoch_min(self.open_time)

    @property
    def close_min(self) -> int:
        return _epoch_min(self.close_time)


def _epoch_min(iso: str) -> int:
    """Epoch MINUTES for a canonical UTC 'Z', minute-aligned instant."""
    if not (isinstance(iso, str) and iso.endswith("Z") and len(iso) >= 20):
        raise BundleError("timestamp must be canonical UTC 'Z': %r" % (iso,))
    try:
        d = dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    except Exception:
        raise BundleError("unparseable UTC instant: %r" % (iso,))
    if d.second != 0:
        raise BundleError("timestamp must be minute-aligned: %r" % (iso,))
    return int(d.timestamp()) // 60


def _date_midnight_epoch_min(date_str: str) -> int:
    """Epoch MINUTES at 00:00:00Z of a 'YYYY-MM-DD' UTC date.

    Defines a study-interval boundary. The admissible interval is the half-open
    ``[date_from 00:00Z, date_to 00:00Z)``; under v2 an H4 setup is eligible iff its
    CONFIRMATION (close) instant falls in this interval (see
    :func:`detect_opportunities`).
    """
    try:
        d = dt.datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
    except Exception:
        raise StudySpecError("date must be 'YYYY-MM-DD': %r" % (date_str,)) from None
    return int(d.timestamp()) // 60


def _parse_candles(rows, label: str) -> list[Candle]:
    out: list[Candle] = []
    prev_open = None
    for r in rows:
        try:
            c = Candle(
                open_time=r["open_time"],
                close_time=r["close_time"],
                open=float(r["open"]),
                high=float(r["high"]),
                low=float(r["low"]),
                close=float(r["close"]),
                complete=bool(r["complete"]),
            )
        except (KeyError, TypeError) as exc:
            raise BundleError(f"{label}: malformed candle {r!r} ({exc})") from None
        if c.high < max(c.open, c.close) or c.low > min(c.open, c.close) or c.high < c.low:
            raise BundleError(f"{label}: inconsistent OHLC at {c.open_time}")
        if c.close_min <= c.open_min:
            raise BundleError(f"{label}: close_time must follow open_time at {c.open_time}")
        om = c.open_min
        if prev_open is not None and om <= prev_open:
            raise BundleError(f"{label}: candles must be strictly time-ordered at {c.open_time}")
        prev_open = om
        out.append(c)
    return out


# ---------------------------------------------------------------------------
# Calendar.
# ---------------------------------------------------------------------------
def load_gold_calendar(calendar_id: str = GOLD_CALENDAR_ID) -> dict:
    """Load and validate the pinned gold session calendar (JSON under calendars/)."""
    cal = _reg.load_candidate_calendar(calendar_id)
    _cal.validate_calendar(cal)
    return cal


def _in_session(cal: dict, candle: Candle) -> bool:
    """A candle is session-eligible for ENTRY iff its OPEN minute is in session."""
    return _cal.is_in_session(cal, candle.open_min)


# ---------------------------------------------------------------------------
# Point-in-time visibility.
# ---------------------------------------------------------------------------
def _visible(candles: list[Candle], decision_min: int) -> list[Candle]:
    """Candles complete AND closed at or before the decision minute (no look-ahead)."""
    return [c for c in candles if c.complete and c.close_min <= decision_min]


# ---------------------------------------------------------------------------
# Opportunity detection (frozen setup).
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Opportunity:
    setup_index: int       # index into the H4 list
    trend: str             # _UP / _DOWN
    setup_bar: Candle
    R: float               # risk unit = setup bar range
    session_local_day: int  # local day index of the setup bar open (for session counting)


def detect_opportunities(
    h4: list[Candle], daily: list[Candle], cal: dict, spec: HtfPullbackSpec,
    *, revision: str = EVALUATOR_REVISION,
) -> list[Opportunity]:
    opps: list[Opportunity] = []
    # Admissible study interval (half-open, UTC). The gate applies only for revisions that declare
    # it (v2+); v1 predates the gate and reproduces WITHOUT it (an unknown revision defaults to
    # gated, but evaluate_study refuses unknown revisions upstream).
    apply_window_gate = _REVISION_WINDOW_GATE.get(revision, True)
    window_from_min = _date_midnight_epoch_min(spec.date_from)
    window_to_min = _date_midnight_epoch_min(spec.date_to)
    for i, sb in enumerate(h4):
        if not sb.complete:
            continue
        # In-window gate (ADR-0147 + Part 29): a setup is eligible iff it becomes KNOWABLE within
        # the study window -- i.e. its 4H bar CLOSES (confirms) inside [date_from 00:00Z,
        # date_to 00:00Z). The cutoff is pinned at the confirmation instant, so a bar that opens
        # in-window but closes at/after date_to is NOT an opportunity. Pre-window warm-up candles
        # and the post-window exit tail stay visible to _visible() -- they inform the trend /
        # pullback of in-window setups and serve as exit candles -- but never become opportunities
        # themselves. This makes "only in-window opportunities are evaluated" a code invariant.
        if apply_window_gate and not (window_from_min <= sb.close_min < window_to_min):
            continue
        # Setups form only during live sessions: a setup bar on a fully-closed day
        # (weekend / holiday) is not a real opportunity and must not pad the
        # opportunities / sessions_covered insufficiency gates.
        if not _cal.is_in_session(cal, sb.open_min):
            continue
        decision = sb.close_min
        d_vis = _visible(daily, decision)
        if len(d_vis) < spec.trend_lookback_days + 1:
            continue
        dclose_last = d_vis[-1].close
        dclose_prev = d_vis[-1 - spec.trend_lookback_days].close
        if dclose_last > dclose_prev:
            trend = _UP
        elif dclose_last < dclose_prev:
            trend = _DOWN
        else:
            continue  # FLAT -> no setup

        h4_vis = _visible(h4, decision)
        if len(h4_vis) < spec.pullback_len:
            continue
        run = h4_vis[-spec.pullback_len:]
        if trend == _UP and not all(c.close < c.open for c in run):
            continue
        if trend == _DOWN and not all(c.close > c.open for c in run):
            continue

        daily_open = d_vis[-1].open
        if trend == _UP and not (sb.close > daily_open):
            continue
        if trend == _DOWN and not (sb.close < daily_open):
            continue

        R = sb.high - sb.low
        if R <= 0:
            continue  # degenerate setup bar; cannot size risk
        local_day = (sb.open_min + _cal._offset_at(cal["utc_offset_rules"], sb.open_min) // 60) // 1440
        opps.append(Opportunity(setup_index=i, trend=trend, setup_bar=sb, R=R, session_local_day=local_day))
    return opps


# ---------------------------------------------------------------------------
# Trade simulation (shared exit on H4 candles).
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class TradeOutcome:
    disposition: str          # TAKEN / EXPIRED / MISSED / INVALIDATED / UNRESOLVED
    realised_R: float | None  # None unless TAKEN-and-resolved
    exit_reason: str          # "target" / "stop" / "time_stop" / ""
    entry_time: str           # "" when no entry


def _half_spread(spec: HtfPullbackSpec) -> float:
    return (spec.spread_price * spec.spread_scale) / 2.0


def _simulate_exit(trend: str, entry_open: float, R: float, exit_candles: list[Candle], spec: HtfPullbackSpec) -> TradeOutcome:
    """Exit on H4 candles, in order, up to max_hold_bars. Pessimistic on an
    ambiguous intra-candle (both target and stop in range) -> stop first.

    Target/stop LEVELS are measured from the candle-open MID; the simulated
    half-spread is charged at BOTH entry and exit (a full round-trip), so entry
    and exit fills, and the cost sensitivity, are honest. Returns PnL in R.
    """
    hs = _half_spread(spec)
    stop_dist = spec.stop_mult * R
    tp_dist = spec.tp_mult * R
    if trend == _UP:
        E = entry_open + hs                 # buy fill (ask)
        T_lvl = entry_open + tp_dist        # levels from the mid
        S_lvl = entry_open - stop_dist
    else:
        E = entry_open - hs                 # sell fill (bid)
        T_lvl = entry_open - tp_dist
        S_lvl = entry_open + stop_dist

    checked = exit_candles[: spec.max_hold_bars]
    if not checked:
        return TradeOutcome(UNRESOLVED, None, "", "")

    for c in checked:
        if trend == _UP:
            hit_T = c.high >= T_lvl
            hit_S = c.low <= S_lvl
            if hit_S:                       # stop wins ties (pessimistic)
                exit_fill, reason = S_lvl - hs, "stop"
            elif hit_T:
                exit_fill, reason = T_lvl - hs, "target"
            else:
                continue
            realised = (exit_fill - E) / stop_dist
        else:
            hit_T = c.low <= T_lvl
            hit_S = c.high >= S_lvl
            if hit_S:
                exit_fill, reason = S_lvl + hs, "stop"
            elif hit_T:
                exit_fill, reason = T_lvl + hs, "target"
            else:
                continue
            realised = (E - exit_fill) / stop_dist
        return TradeOutcome(TAKEN, round(realised, _ROUND), reason, "")

    # No target/stop hit. A genuine time-stop requires the FULL max_hold horizon
    # to be covered by available candles; otherwise the horizon is truncated and
    # the outcome is UNRESOLVED (excluded from expectancy, never a win/loss).
    if len(exit_candles) < spec.max_hold_bars:
        return TradeOutcome(UNRESOLVED, None, "", "")

    # Time stop at the close of the last checked candle (mark-to-close in R).
    last = checked[-1]
    if trend == _UP:
        exit_fill = last.close - hs
        realised = (exit_fill - E) / stop_dist
    else:
        exit_fill = last.close + hs
        realised = (E - exit_fill) / stop_dist
    return TradeOutcome(TAKEN, round(realised, _ROUND), "time_stop", "")


def _variant_a(opp: Opportunity, h4: list[Candle], cal: dict, spec: HtfPullbackSpec) -> TradeOutcome:
    """4H-confirmation entry: enter at the open of the IMMEDIATELY NEXT 4H candle."""
    j = opp.setup_index + 1
    if j >= len(h4):
        return TradeOutcome(EXPIRED, None, "", "")
    entry = h4[j]
    if not _in_session(cal, entry):
        return TradeOutcome(EXPIRED, None, "", "")
    # Exit candles: from the entry 4H candle inclusive (entry is at its open).
    exit_candles = [c for c in h4[j:] if c.complete]
    out = _simulate_exit(opp.trend, entry.open, opp.R, exit_candles, spec)
    return replace(out, entry_time=entry.open_time)


def _variant_b(opp: Opportunity, h4: list[Candle], m15: list[Candle], cal: dict, spec: HtfPullbackSpec) -> TradeOutcome:
    """15M-confirmation entry: wait for a 15M trigger, then enter at the next
    in-session 15M open. Managed on 4H candles (exit isolates the entry effect)."""
    sb = opp.setup_bar
    inval = sb.low - spec.invalidation_buffer if opp.trend == _UP else sb.high + spec.invalidation_buffer

    # Forward 15M candles after the setup bar close, in order.
    forward = [c for c in m15 if c.complete and c.open_min >= sb.close_min]
    counted = 0
    trigger_idx = None
    for idx, c in enumerate(forward):
        if not _in_session(cal, c):
            continue  # out-of-session 15M candles do not count toward the window
        # Pre-entry invalidation (price broke the level before confirming).
        if opp.trend == _UP and c.low < inval:
            return TradeOutcome(INVALIDATED, None, "", "")
        if opp.trend == _DOWN and c.high > inval:
            return TradeOutcome(INVALIDATED, None, "", "")
        counted += 1
        if opp.trend == _UP and c.close > sb.high:
            trigger_idx = idx
            break
        if opp.trend == _DOWN and c.close < sb.low:
            trigger_idx = idx
            break
        if counted >= spec.trigger_window_bars_15m:
            return TradeOutcome(MISSED, None, "", "")
    if trigger_idx is None:
        return TradeOutcome(MISSED, None, "", "")

    # Entry = next in-session 15M candle after the trigger.
    entry = None
    for c in forward[trigger_idx + 1:]:
        if _in_session(cal, c):
            entry = c
            break
    if entry is None:
        return TradeOutcome(MISSED, None, "", "")

    # Exit on 4H candles strictly AFTER the entry time (avoid intra-candle look-ahead).
    exit_candles = [c for c in h4 if c.complete and c.open_min > entry.open_min]
    out = _simulate_exit(opp.trend, entry.open, opp.R, exit_candles, spec)
    return replace(out, entry_time=entry.open_time)


# ---------------------------------------------------------------------------
# Metrics.
# ---------------------------------------------------------------------------
def _variant_metrics(outcomes: list[TradeOutcome], opportunities: int) -> dict:
    taken = [o for o in outcomes if o.disposition == TAKEN and o.realised_R is not None]
    rs = [o.realised_R for o in taken]
    n = len(rs)
    total = round(sum(rs), _ROUND)
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r < 0]

    cumulative: list[float] = []
    run = 0.0
    for r in rs:
        run += r
        cumulative.append(run)
    max_dd = round(_max_drawdown(cumulative), _ROUND) if cumulative else 0.0

    if n >= 2:
        mean = sum(rs) / n
        # Sample variance (Bessel's correction) -> standard error of the mean; the
        # conventional, non-understated estimator at small N.
        var = sum((r - mean) ** 2 for r in rs) / (n - 1)
        stderr = math.sqrt(var / n)
    else:
        stderr = 0.0  # a single (or no) trade carries no estimable standard error

    return {
        "opportunities": opportunities,
        "trades_taken": n,
        "expired": sum(1 for o in outcomes if o.disposition == EXPIRED),
        "missed": sum(1 for o in outcomes if o.disposition == MISSED),
        "invalidated": sum(1 for o in outcomes if o.disposition == INVALIDATED),
        "unresolved": sum(1 for o in outcomes if o.disposition == UNRESOLVED),
        "net_expectancy_per_opportunity_R": round(total / opportunities, _ROUND) if opportunities else 0.0,
        "net_expectancy_per_trade_R": round(total / n, _ROUND) if n else 0.0,
        "total_R": total,
        "win_rate": round(len(wins) / n, _ROUND) if n else 0.0,
        "avg_win_R": round(sum(wins) / len(wins), _ROUND) if wins else 0.0,
        "avg_loss_R": round(sum(losses) / len(losses), _ROUND) if losses else 0.0,
        "max_drawdown_R": max_dd,
        "uncertainty_stderr_R": round(stderr, _ROUND),
        "exit_reasons": {
            "target": sum(1 for o in taken if o.exit_reason == "target"),
            "stop": sum(1 for o in taken if o.exit_reason == "stop"),
            "time_stop": sum(1 for o in taken if o.exit_reason == "time_stop"),
        },
    }


# ---------------------------------------------------------------------------
# Result.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class HtfPullbackStudyResult:
    verdict: str
    variant_a: dict
    variant_b: dict
    edge_per_opportunity_R: float
    cost_sensitivity: dict
    opportunities: int
    sessions_covered: int
    tested_assumptions: list
    data_limitations: list
    coverage_report: dict
    spread_is_simulated: bool
    fill_source: str
    calendar_id: str
    calendar_digest: str
    evaluator_revision: str
    spec_digest: str
    input_digest: str
    result_digest: str
    summary_text: str

    def to_dict(self) -> dict:
        return {
            "verdict": self.verdict,
            "variant_a": self.variant_a,
            "variant_b": self.variant_b,
            "edge_per_opportunity_R": self.edge_per_opportunity_R,
            "cost_sensitivity": self.cost_sensitivity,
            "opportunities": self.opportunities,
            "sessions_covered": self.sessions_covered,
            "tested_assumptions": self.tested_assumptions,
            "data_limitations": self.data_limitations,
            "coverage_report": self.coverage_report,
            "spread_is_simulated": self.spread_is_simulated,
            "fill_source": self.fill_source,
            "calendar_id": self.calendar_id,
            "calendar_digest": self.calendar_digest,
            "evaluator_revision": self.evaluator_revision,
            "spec_digest": self.spec_digest,
            "input_digest": self.input_digest,
            "result_digest": self.result_digest,
            "summary_text": self.summary_text,
        }


def _run_once(spec: HtfPullbackSpec, h4, daily, m15, cal, revision: str) -> tuple[list, list, list]:
    """Detect opportunities and run both variants for a single spread scale, at ``revision``."""
    opps = detect_opportunities(h4, daily, cal, spec, revision=revision)
    a = [_variant_a(o, h4, cal, spec) for o in opps]
    b = [_variant_b(o, h4, m15, cal, spec) for o in opps]
    return opps, a, b


def _bundle_digest(bundle: dict) -> str:
    """Digest over the EXACT candle bundle as supplied (reproduction reference)."""
    return _c.sha256_hex(_c.canonical_json_bytes(bundle))


def evaluate_study(
    spec: HtfPullbackSpec, bundle: dict, calendar: dict | None = None,
    *, revision: str = EVALUATOR_REVISION,
) -> HtfPullbackStudyResult:
    """Run the deterministic study over a candle bundle. Pure (no auth, no DB).

    ``bundle`` = {"symbol", "D":[...], "H4":[...], "M15":[...]} with canonical UTC
    'Z' candle times. ``calendar`` defaults to the pinned gold session calendar.

    ``revision`` selects the evaluator revision: it is stamped into spec_digest and
    result_digest and chooses the detection behaviour (see
    :data:`_REVISION_WINDOW_GATE`). It defaults to the current revision for new runs;
    a cold reproduce passes the study's STORED revision so an upgrade never changes an
    already-saved digest. An unreproducible revision fails closed with
    :class:`UnsupportedEvaluatorRevision` rather than silently recomputing at current.
    """
    if not is_supported_revision(revision):
        raise UnsupportedEvaluatorRevision(
            "evaluator revision %r cannot be reproduced by this build (supported: %s)"
            % (revision, ", ".join(SUPPORTED_EVALUATOR_REVISIONS))
        )
    spec.validate()
    # Defense in depth: re-assert the sealed-window barrier at run time.
    assert_window_excludes_sealed_forward(spec.date_from, spec.date_to)

    if not isinstance(bundle, dict):
        raise BundleError("bundle must be an object")
    cal = calendar if calendar is not None else load_gold_calendar(spec.calendar_id)
    _cal.validate_calendar(cal)
    # The spec's calendar_id is authoritative: a supplied calendar MUST match it, so the
    # stored calendar_id and calendar_digest can never disagree and a cold reproduce()
    # (which reloads by spec.calendar_id) recomputes the identical result_digest.
    if cal.get("calendar_id") != spec.calendar_id:
        raise StudySpecError(
            f"calendar_id mismatch: spec pins {spec.calendar_id!r} but the supplied calendar is "
            f"{cal.get('calendar_id')!r}; the spec's pinned calendar is authoritative"
        )

    daily = _parse_candles(bundle.get("D", []), "D")
    h4 = _parse_candles(bundle.get("H4", []), "H4")
    m15 = _parse_candles(bundle.get("M15", []), "M15")

    # Headline run (spread scale 1.0) owns the verdict + counts.
    headline = replace(spec, spread_scale=1.0)
    opps, a_out, b_out = _run_once(headline, h4, daily, m15, cal, revision)
    opportunities = len(opps)
    sessions_covered = len({o.session_local_day for o in opps})

    a_metrics = _variant_metrics(a_out, opportunities)
    b_metrics = _variant_metrics(b_out, opportunities)
    edge = round(
        b_metrics["net_expectancy_per_opportunity_R"] - a_metrics["net_expectancy_per_opportunity_R"],
        _ROUND,
    )

    # Cost sensitivity: rerun the WHOLE study at scaled spread.
    cost_sensitivity = {}
    for tag, scale in (("0.5x", 0.5), ("1.0x", 1.0), ("2.0x", 2.0)):
        s = replace(spec, spread_scale=scale)
        _o, ca, cb = _run_once(s, h4, daily, m15, cal, revision)
        am = _variant_metrics(ca, opportunities)
        bm = _variant_metrics(cb, opportunities)
        cost_sensitivity[tag] = {
            "a_per_opportunity_R": am["net_expectancy_per_opportunity_R"],
            "b_per_opportunity_R": bm["net_expectancy_per_opportunity_R"],
            "edge_per_opportunity_R": round(
                bm["net_expectancy_per_opportunity_R"] - am["net_expectancy_per_opportunity_R"], _ROUND
            ),
        }

    verdict = _verdict(spec, opportunities, sessions_covered, a_metrics, b_metrics, edge)
    coverage = _coverage_report(spec, opportunities, sessions_covered, a_metrics, b_metrics)

    spec_digest = spec.digest(revision)
    input_digest = _bundle_digest(bundle)
    calendar_digest = _cal.calendar_digest(cal)

    assumptions = _assumptions(spec)
    limitations = _limitations(spec, opportunities, a_metrics, b_metrics)

    core = {
        "verdict": verdict,
        "variant_a": a_metrics,
        "variant_b": b_metrics,
        "edge_per_opportunity_R": edge,
        "cost_sensitivity": cost_sensitivity,
        "opportunities": opportunities,
        "sessions_covered": sessions_covered,
        "spec_digest": spec_digest,
        "input_digest": input_digest,
        "calendar_digest": calendar_digest,
        "evaluator_revision": revision,
    }
    result_digest = _c.sha256_hex(_c.canonical_json_bytes(core))
    summary = _summary(spec, verdict, opportunities, a_metrics, b_metrics, edge)

    return HtfPullbackStudyResult(
        verdict=verdict,
        variant_a=a_metrics,
        variant_b=b_metrics,
        edge_per_opportunity_R=edge,
        cost_sensitivity=cost_sensitivity,
        opportunities=opportunities,
        sessions_covered=sessions_covered,
        tested_assumptions=assumptions,
        data_limitations=limitations,
        coverage_report=coverage,
        spread_is_simulated=True,
        fill_source="simulated_from_candles",
        calendar_id=spec.calendar_id,
        calendar_digest=calendar_digest,
        evaluator_revision=revision,
        spec_digest=spec_digest,
        input_digest=input_digest,
        result_digest=result_digest,
        summary_text=summary,
    )


# ---------------------------------------------------------------------------
# Verdict + narrative (deterministic, from recorded numbers only).
# ---------------------------------------------------------------------------
def _verdict(spec, opportunities, sessions, a, b, edge) -> str:
    if (
        opportunities < spec.min_opportunities
        or min(a["trades_taken"], b["trades_taken"]) < spec.min_trades
        or sessions < spec.min_sessions
    ):
        return VERDICT_INSUFFICIENT
    if edge >= spec.edge_margin_R and b["net_expectancy_per_opportunity_R"] > 0:
        return VERDICT_EVIDENCE_OF_EDGE
    return VERDICT_NO_EDGE


def _assumptions(spec: HtfPullbackSpec) -> list:
    return [
        f"frozen setup: daily trend (lookback {spec.trend_lookback_days}d) + run of "
        f"{spec.pullback_len} counter-trend 4H candles + retracement guard vs last daily open",
        "variant A enters at the immediately next 4H open; variant B after a 15M close beyond the "
        f"setup extreme within {spec.trigger_window_bars_15m} in-session 15M candles",
        "both variants managed on 4H candles (exit identical; only entry differs) to isolate the entry effect",
        f"risk unit R = setup-bar 4H range; stop {spec.stop_mult}R, target {spec.tp_mult}R, "
        f"time-stop {spec.max_hold_bars} 4H bars",
        f"SIMULATED spread {spec.spread_price} price units (half-spread each fill); ambiguous "
        "intra-candle (target and stop both in range) resolved pessimistically as a stop",
        "PnL reported in R-multiples; no account balance, lot size, or money figure is modelled",
        "point-in-time replay: only complete, closed candles are visible; gold session calendar gates entry",
        f"only setups whose 4H bar CONFIRMS (closes) within [{spec.date_from} 00:00Z, {spec.date_to} "
        "00:00Z) are evaluated; the cutoff is the instant the setup becomes knowable, so a bar that "
        "opens in-window but closes at/after the cutoff is excluded; warm-up candles before the "
        "window inform the setup and the post-window exit tail is used only for exits -- neither "
        "creates an opportunity",
    ]


def _limitations(spec, opportunities, a, b) -> list:
    items = [
        "fixture candle bundle (not a live or approved broker dataset); the approved 240-minute XAUUSD "
        "release is used only as a pipeline check when present in the research environment",
        f"{opportunities} opportunities detected; variant A took {a['trades_taken']}, variant B took "
        f"{b['trades_taken']} (B missed {b['missed']}, A expired {a['expired']})",
        "simulated spreads/fills are modelled, not broker-observed; exit granularity is 4H",
        "historical only; the sealed EURUSD forward window is excluded by construction",
    ]
    if a["unresolved"] or b["unresolved"]:
        items.append(
            f"{a['unresolved']} (A) / {b['unresolved']} (B) opportunities ran out of exit candles "
            "and are excluded from expectancy (coverage limitation, not a win/loss)"
        )
    return items


def _coverage_report(spec, opportunities, sessions, a, b) -> dict:
    # Observed setup frequency per in-session session-day of coverage.
    per_session = round(opportunities / sessions, _ROUND) if sessions else 0.0
    # Rough months to reach the gate at the observed rate (~21 session-days/month).
    needed_opps = spec.min_opportunities
    if per_session > 0:
        session_days_needed = math.ceil(needed_opps / per_session)
        months_needed = round(session_days_needed / 21.0, 2)
    else:
        session_days_needed = None
        months_needed = None
    return {
        "opportunities_observed": opportunities,
        "sessions_observed": sessions,
        "opportunities_per_session": per_session,
        "min_opportunities_required": spec.min_opportunities,
        "min_trades_required": spec.min_trades,
        "min_sessions_required": spec.min_sessions,
        "estimated_session_days_for_credible_test": session_days_needed,
        "estimated_months_for_credible_test": months_needed,
        "note": (
            "credible untouched out-of-sample test requires the above coverage of XAUUSD daily+4H+15M "
            "candles NOT used in design; fixtures here are insufficient"
        ),
    }


def _summary(spec, verdict, opportunities, a, b, edge) -> str:
    label = {
        VERDICT_INSUFFICIENT: "Insufficient evidence",
        VERDICT_EVIDENCE_OF_EDGE: "Evidence of edge",
        VERDICT_NO_EDGE: "No edge demonstrated",
    }.get(verdict, verdict)
    if verdict == VERDICT_INSUFFICIENT:
        return (
            f"{label}: {opportunities} XAUUSD 4H pullback opportunities (A took {a['trades_taken']}, "
            f"B took {b['trades_taken']}) is below the registered minimum "
            f"({spec.min_opportunities} opportunities / {spec.min_trades} trades / {spec.min_sessions} "
            "sessions); no claim about 15-minute confirmation is made."
        )
    return (
        f"{label}: 15M-confirmation entry (B) scored {b['net_expectancy_per_opportunity_R']:+.4f} R per "
        f"opportunity vs 4H-confirmation entry (A) {a['net_expectancy_per_opportunity_R']:+.4f} R "
        f"(edge {edge:+.4f} R) over {opportunities} opportunities; simulated spread."
    )
