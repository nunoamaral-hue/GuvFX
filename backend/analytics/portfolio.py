"""analytics.portfolio — read-only multi-account portfolio projection for the dashboard.

OBSERVATION ONLY. Nothing here mutates account state, strategy, magic, sizing, execution, or the broker; it never
places or modifies an order. It resolves the authenticated member's owned, non-decommissioned accounts, aggregates
their balance/equity/P&L into USD (honestly — see ``portfolio_fx``), computes portfolio performance from the
UNDERLYING closed-trade set (never by averaging per-account percentages), and lists live open positions with
account attribution.

Live broker figures (balance/equity/currency and open positions) are read per-account from that account's OWN
per-tenant bridge via injected fetchers (the views wire the identity-firewalled, fail-closed readers in
``views_trade_history``); a fetch failure marks that account ``stale`` and never drops it silently.
"""
from __future__ import annotations

import concurrent.futures as _futures
import logging
import time
from typing import Callable, List, Optional

from django.utils import timezone

from analytics import portfolio_fx as FX
from analytics.equity_snapshots import DEFAULT_FRESHNESS_S as _LEDGER_FRESHNESS_S
from trading.models import Trade, TradingAccount

logger = logging.getLogger("guvfx.portfolio")

_MAGIC_BASE = 1_000_000_000   # magic = base + StrategyAssignment.id (Phase-A allocator)

# Overall wall-clock budget for the per-account LIVE-read fan-out (open positions + balances). Once elapsed,
# remaining accounts are marked STALE (the same partial-result path as a failed read, never dropped) so the
# dashboard settles promptly with the slow/unreachable accounts named. Kept below the client's fetch timeout so
# the browser receives the bounded partial rather than aborting.
_AGG_BUDGET_SECONDS = 10.0

# Per-account live-read cap, passed to each fetcher as a deadline-aware socket timeout. The fetchers' own default
# (urlopen timeout=10 in views_trade_history) is NOT enough on its own: the summary makes TWO serial live passes
# (positions, then balances), and a HUNG bridge blocks the full per-read timeout in EACH pass — so a single down
# account cost ~2x10s and (a) tipped the whole summary past the client's 18s deadline AND (b) consumed the budget
# so the HEALTHY accounts' balance reads were skipped (marked stale). Capping each read well below the budget keeps
# a hung account cheap (fails fast) so the healthy accounts are still read in both passes: with 2*cap < budget the
# second pass still has budget left for the fast accounts after the hung one fails. Worst-case total wall-clock is
# bounded to ~_AGG_BUDGET_SECONDS + one in-flight read, comfortably under the client deadline. (Design point: one
# hung account among healthy ones — the production topology; several simultaneously-hung accounts still settle
# bounded and honest-partial, only sooner-stale.)
_PER_READ_TIMEOUT_SECONDS = 3.0

# Live open-position reads fan out CONCURRENTLY across accounts (bounded worker pool) so total wall-clock is ~one
# read, not the SUM — one slow/unreachable account can never starve the accounts after it (no head-of-line blocking),
# and coverage scales to an arbitrary fleet size rather than a fixed 12. The cap bounds thread/connection use;
# accounts beyond it queue and still complete (or are named STALE if the overall budget elapses). Each read keeps its
# OWN per-read socket timeout (``_PER_READ_TIMEOUT_SECONDS``), so a read is never shortened by another account's.
_OPEN_POSITIONS_MAX_WORKERS = 16

# ``source_stage`` is a COMMENT-TAG CLASSIFIER inferred at ingest (TEST/LIVE/UNKNOWN — default UNKNOWN when the
# broker deal comment carries no recognised tag). It is NOT a performance dimension: virtually every real
# broker-observed trade is UNKNOWN (the TI/Wayond comments are "WAY.../[tp .]/[sl .]", not stage-tagged). So the
# member-facing analytics must NOT filter by it — doing so silently hides real closed trades and reports $0
# (P0 2026-09-28: dashboard filtered stage="LIVE" and showed Daily/Net/WinRate = 0 despite real broker profits).
# ``ALL`` (the default) applies NO source_stage filter, matching the established trade-history endpoint. A stage is
# only filtered when a caller explicitly asks for exactly "LIVE" or "TEST".
STAGE_ALL = "ALL"


def owned_accounts(user):
    """The dashboard portfolio universe: the user's OWNED, NON-decommissioned accounts (tombstones excluded).
    The accounts viewset does not exclude tombstones itself, so this helper is the canonical row source.
    Research-only accounts (``is_research``) are EXCLUDED so research/study trades never reach a live report."""
    return TradingAccount.objects.filter(
        user=user, disconnected_at__isnull=True, is_research=False
    ).order_by("id")


def research_accounts(user):
    """The user's research-only accounts — the explicit scope for a research report."""
    return TradingAccount.objects.filter(user=user, is_research=True).order_by("id")


def resolve_scope(user, scope: Optional[str]):
    """Return ``(accounts, error_status)``. ``scope='ALL'`` -> all owned non-decommissioned; a numeric id -> that
    single OWNED account. Fail-closed: a foreign/nonexistent id returns ``(None, 404)`` (identical to nonexistent,
    so there is no account-existence oracle); a malformed scope returns ``(None, 400)``. Never trusts the client."""
    qs = owned_accounts(user)
    s = (scope or "ALL").strip()
    if s.upper() == "ALL":
        return list(qs), None
    try:
        aid = int(s)
    except (TypeError, ValueError):
        return None, 400
    acc = qs.filter(id=aid).first()
    if acc is None:
        return None, 404
    return [acc], None


def mask_account(number: Optional[str]) -> str:
    n = (number or "").strip()
    return ("••••" + n[-4:]) if len(n) >= 4 else "••••"


def _net(t: Trade) -> float:
    return float((t.profit or 0) + (t.commission or 0) + (t.swap or 0))


def _account_is_usd(account) -> bool:
    return FX.normalise_currency(getattr(account, "account_currency", None)) == FX.USD


def _partition_usd(accounts, observed_nonusd_ids=None, unknown_ids=None):
    """Split ``accounts`` into (USD-denominated, non-USD/unresolved). The realized-P&L path can only be summed within
    a single denomination, so non-USD accounts are EXCLUDED from the sum and surfaced (never silently added).

    ``account_currency`` is not populated in production (always NULL -> USD), so a DB-only guard is inert. When the
    caller knows each account's OBSERVED currency (from the live balance snapshot — the same source the balance
    aggregate uses), it passes ``observed_nonusd_ids`` so the realized path degrades a non-USD account to PARTIAL
    exactly as the balance path does, instead of silently summing it as USD. ``unknown_ids`` are accounts whose
    denomination could NOT be established from any authoritative tenant-local source (``resolve_position_currency``
    -> ``UNKNOWN_CURRENCY``); they are excluded from the USD partition for the SAME reason a non-USD account is, so an
    unestablished-currency account's native sum is never denominated as dollars (ADR-0122, mirroring ADR-0120's daily
    fix)."""
    nonusd = set(observed_nonusd_ids or ()) | set(unknown_ids or ())
    def _is_usd(a):
        return _account_is_usd(a) and a.id not in nonusd
    usd = [a for a in accounts if _is_usd(a)]
    non_usd = [a for a in accounts if not _is_usd(a)]
    return usd, non_usd


def _trade_currencies_all_usd(ids, *, stage: str) -> bool:
    """True unless some in-scope CLOSED trade carries a non-USD (set, non-blank) profit/commission/swap currency.

    Blank/None is treated as USD (estate default). A single trade stores three INDEPENDENT currency fields, so
    ``_net`` (profit+commission+swap) is only a valid single-denomination number when all three are USD. One
    existence query; cheap. This is the guard that stops the realized path from ever summing mixed denominations
    (H1) — the exact invariant ``portfolio_fx`` was written to protect on the balance/open-P/L paths."""
    from django.db.models import Q
    if not ids:
        return True
    qs = Trade.objects.filter(account_id__in=ids, close_time__isnull=False)
    if stage in ("LIVE", "TEST"):
        qs = qs.filter(source_stage=stage)
    bad = Q()
    for f in ("profit_currency", "commission_currency", "swap_currency"):
        bad |= (Q(**{f"{f}__isnull": False}) & ~Q(**{f: ""}) & ~Q(**{f"{f}__iexact": FX.USD}))
    return not qs.filter(bad).exists()


def _empty_metrics(total, basis: str, excluded, *, state: str, reason, included_count: int) -> dict:
    """Metrics with every MONETARY/classified field withheld — used when the realized figures cannot be trusted as
    a single USD denomination (fail-closed: never emit a mixed-currency money number). ``total`` (trade count) is
    kept when it is still meaningful (mixed-currency PARTIAL) and ``None`` when there is no USD-eligible account at
    all (UNAVAILABLE) so the UI shows an explicit state, never a measured zero. ``state``/``reason`` are the
    machine state + safe category code; ``included_count``/``excluded_count`` expose the account split."""
    return {
        "total_trades": total, "wins": None, "losses": None, "breakeven": None,
        "win_rate_pct": None, "profit_factor": None, "profit_factor_infinite": False,
        "expectancy": None, "net_pnl_total": None, "gross_profit": None, "gross_loss": None,
        "max_drawdown_money": None,
        "breakeven_rule": "net>0 win; net<0 loss; net==0 breakeven (in total, not win/loss)",
        "basis": basis, "excluded_accounts": list(excluded),
        "state": state, "reason": reason,
        "included_count": included_count, "excluded_count": len(excluded),
    }


def _closed_trade_stats(ids, *, stage: str) -> dict:
    """Realized stats over the closed trades of ``ids`` in their NATIVE denomination (monetary sums are valid only
    WITHIN one currency; the caller labels or converts). Pure; no FX. Used by the single-currency conversion path."""
    qs = Trade.objects.filter(account_id__in=ids, close_time__isnull=False)
    if stage in ("LIVE", "TEST"):
        qs = qs.filter(source_stage=stage)
    rows = list(qs.order_by("close_time", "id").only("profit", "commission", "swap", "close_time", "account_id"))
    wins = losses = breakeven = 0
    gross_profit = gross_loss = net_total = 0.0
    peak = cum = max_dd = 0.0
    for t in rows:
        n = _net(t)
        net_total += n
        if n > 0:
            wins += 1
            gross_profit += n
        elif n < 0:
            losses += 1
            gross_loss += -n
        else:
            breakeven += 1
        cum += n
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)
    return {"total": len(rows), "wins": wins, "losses": losses, "breakeven": breakeven,
            "gross_profit": gross_profit, "gross_loss": gross_loss, "net_total": net_total, "max_dd": max_dd}


def _assemble_metrics(stats: dict, *, basis: str, excluded, state: str, reason, included_count: int,
                      rate: float = 1.0, fx: Optional[dict] = None) -> dict:
    """Build the metrics dict from native ``stats``, scaling MONETARY fields by ``rate`` (count/ratio fields are
    denomination-invariant, so a single positive FX factor leaves win rate / profit factor unchanged). ``fx`` adds
    the conversion-disclosure keys. Mirrors the inline USD computation; used only by the single-currency path."""
    total = stats["total"]
    gp = stats["gross_profit"] * rate
    gl = stats["gross_loss"] * rate
    net = stats["net_total"] * rate
    mdd = stats["max_dd"] * rate
    if gl > 0:
        pf, pf_inf = round(gp / gl, 3), False
    elif gp > 0:
        pf, pf_inf = None, True
    else:
        pf, pf_inf = None, False
    out = {
        "total_trades": total, "wins": stats["wins"], "losses": stats["losses"], "breakeven": stats["breakeven"],
        "win_rate_pct": round((stats["wins"] / total * 100.0), 2) if total else 0.0,
        "profit_factor": pf, "profit_factor_infinite": pf_inf,
        "expectancy": round(net / total, 2) if total else 0.0,
        "net_pnl_total": round(net, 2),
        "gross_profit": round(gp, 2), "gross_loss": round(gl, 2),
        "max_drawdown_money": round(mdd, 2),
        "breakeven_rule": "net>0 win; net<0 loss; net==0 breakeven (in total, not win/loss)",
        "basis": basis, "excluded_accounts": list(excluded),
        "state": state, "reason": reason,
        "included_count": included_count, "excluded_count": len(excluded),
    }
    if fx:
        out.update(fx)
    return out


def _single_currency_rate(accounts, observed_ccy, rate_source):
    """If every account in ``accounts`` shares ONE known non-USD currency that the vetted ``rate_source`` can convert
    to USD, return ``(currency, FxRate)``; else ``None`` (fail-closed). Converts a SINGLE-currency realized figure
    (e.g. a per-account GBP scope) to USD with disclosure WITHOUT mixing denominations: a mixed scope never reaches
    the caller's convert branch (it still has a USD-eligible account), and an unknown/missing observed currency gives
    no single currency so it stays unconverted. Without a vetted feed (``NullFxRateSource``) get_rate is None. ADR-0066."""
    if rate_source is None or not observed_ccy:
        return None
    ccys = {FX.normalise_currency(observed_ccy.get(a.id)) for a in accounts}
    if len(ccys) != 1:
        return None
    ccy = next(iter(ccys))
    # Never hand the UNKNOWN_CURRENCY sentinel to the rate source (ADR-0122): a homogeneous unestablished-currency
    # scope (e.g. every account fell back to a fresh snapshot whose currency is blank -> "UNKNOWN") must stay
    # UNAVAILABLE at the conversion boundary itself, not rely on the rate source declining an "UNKNOWN"->USD lookup.
    if not ccy or ccy in (FX.USD, FX.UNKNOWN_CURRENCY):
        return None
    fx = rate_source.get_rate(ccy, FX.USD)
    if fx is None or not fx.rate or fx.rate <= 0:
        return None
    return ccy, fx


def portfolio_metrics(accounts, *, stage: str = STAGE_ALL, observed_nonusd_ids=None,
                      rate_source=None, observed_ccy=None, unknown_ids=None) -> dict:
    """Portfolio performance computed from the UNDERLYING closed-trade set across ``accounts`` — NOT averaged.

    Definitions (single documented breakeven rule): a closed position's net = profit+commission+swap;
    net>0 = win, net<0 = loss, net==0 = breakeven (counted in the total, but neither win nor loss).
    win_rate = wins/total; profit_factor = Σ gross_profit / Σ |gross_loss| (None if there are no losing trades and
    no profit; flagged infinite if profit but zero loss); expectancy = Σ net / total; max_drawdown = peak-to-trough
    on the chronological cumulative-net curve.

    CURRENCY-HONEST (H1): non-USD accounts are excluded and surfaced under ``excluded_accounts`` (their realized
    P&L cannot be converted — no vetted FX feed), and if any included trade carries a non-USD currency the whole
    money block degrades to ``basis="PARTIAL"`` with the monetary fields withheld rather than summed across
    denominations. ``basis`` is ``"USD"`` only when every account is USD and no trade currency deviates.

    ``unknown_ids`` (ADR-0122): accounts whose denomination could not be established from any authoritative
    tenant-local source are excluded from the USD aggregate exactly like a non-USD account — their lifetime native
    P&L is never summed as dollars, so the money block degrades to PARTIAL/UNAVAILABLE rather than reporting a false
    USD figure. A direct caller that passes no ``unknown_ids`` keeps the documented blank->USD estate default.
    """
    usd_accounts, non_usd = _partition_usd(accounts, observed_nonusd_ids, unknown_ids)
    excluded = [a.id for a in non_usd]
    ids = [a.id for a in usd_accounts]

    if not ids and excluded:
        # Every eligible account was excluded (observed non-USD) and there is no vetted FX feed: the statistics
        # cannot be expressed in USD at all. Return an explicit UNAVAILABLE state with EVERY field (including the
        # trade count) withheld — NEVER measured zeros (the all-excluded dashboard bug reported 0 trades / $0 net /
        # 0% win rate as if real). An empty scope (no accounts, nothing excluded) falls through to the 0-trade path.
        # ADR-0066: a SINGLE non-USD currency scope with a vetted rate is CONVERTED to USD and disclosed (e.g. a
        # per-account GBP scope) — a single-denomination conversion, never a mix. Else keep the honest UNAVAILABLE.
        conv = _single_currency_rate(non_usd, observed_ccy, rate_source)
        if conv is not None:
            ccy, fx = conv
            stats = _closed_trade_stats(excluded, stage=stage)
            disclosure = {"fx_converted": True, "fx_currency": ccy, "fx_rate": fx.rate,
                          "fx_rate_as_of": fx.as_of, "fx_rate_source": fx.source}
            return _assemble_metrics(stats, basis="USD", excluded=[], state=FX.STATE_OK, reason=None,
                                     included_count=len(excluded), rate=fx.rate, fx=disclosure)
        return _empty_metrics(None, "PARTIAL", excluded, state=FX.STATE_UNAVAILABLE,
                              reason=FX.CURRENCY_UNCONVERTIBLE, included_count=0)

    if not _trade_currencies_all_usd(ids, stage=stage):
        # Mixed trade currencies within the (USD-account) set: cannot classify or sum honestly -> counts only.
        cqs = Trade.objects.filter(account_id__in=ids, close_time__isnull=False)
        if stage in ("LIVE", "TEST"):
            cqs = cqs.filter(source_stage=stage)
        return _empty_metrics(cqs.count(), "PARTIAL", excluded, state=FX.STATE_PARTIAL,
                              reason=FX.CURRENCY_UNCONVERTIBLE, included_count=len(ids))

    qs = Trade.objects.filter(account_id__in=ids, close_time__isnull=False)
    if stage in ("LIVE", "TEST"):
        qs = qs.filter(source_stage=stage)
    # Deterministic order: close_time has 1-second precision, so a same-second cluster (e.g. a multi-leg signal's
    # legs) needs a stable secondary key or max_drawdown_money becomes non-reproducible across identical data.
    rows = list(qs.order_by("close_time", "id").only("profit", "commission", "swap", "close_time", "account_id"))

    total = len(rows)
    wins = losses = breakeven = 0
    gross_profit = gross_loss = 0.0
    net_total = 0.0
    peak = cum = max_dd = 0.0
    for t in rows:
        n = _net(t)
        net_total += n
        if n > 0:
            wins += 1
            gross_profit += n
        elif n < 0:
            losses += 1
            gross_loss += -n
        else:
            breakeven += 1
        cum += n
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)

    if gross_loss > 0:
        pf, pf_inf = round(gross_profit / gross_loss, 3), False
    elif gross_profit > 0:
        pf, pf_inf = None, True                      # winners, no losers -> "infinite"
    else:
        pf, pf_inf = None, False                     # no completed trades either way
    return {
        "total_trades": total, "wins": wins, "losses": losses, "breakeven": breakeven,
        "win_rate_pct": round((wins / total * 100.0), 2) if total else 0.0,
        "profit_factor": pf, "profit_factor_infinite": pf_inf,
        "expectancy": round(net_total / total, 2) if total else 0.0,
        "net_pnl_total": round(net_total, 2),
        "gross_profit": round(gross_profit, 2), "gross_loss": round(gross_loss, 2),
        "max_drawdown_money": round(max_dd, 2),
        "breakeven_rule": "net>0 win; net<0 loss; net==0 breakeven (in total, not win/loss)",
        # basis is USD only when the whole scope is a single USD denomination; excluded non-USD accounts surfaced.
        "basis": ("USD" if not excluded else "PARTIAL"), "excluded_accounts": excluded,
        "state": (FX.STATE_PARTIAL if excluded else FX.STATE_OK),
        "reason": (FX.CURRENCY_UNCONVERTIBLE if excluded else None),
        "included_count": len(ids), "excluded_count": len(excluded),
    }


def _daily_native_by_account(account_ids, today, *, stage: str) -> dict:
    """``{account_id: (native_net, trade_count, {non-blank trade currencies})}`` over trades CLOSED on ``today``.

    ONE query for the whole scope (no per-account N+1). ``native_net`` is the account's same-day realized in its OWN
    denomination (profit+commission+swap); the currency set lets the caller fail closed on a mixed-denomination
    account instead of converting a mixed native sum by a single rate."""
    out: dict = {}
    ids = list(account_ids)
    if not ids:
        return out
    qs = Trade.objects.filter(account_id__in=ids, close_time__date=today)
    if stage in ("LIVE", "TEST"):
        qs = qs.filter(source_stage=stage)
    for t in qs.only("account_id", "profit", "commission", "swap",
                     "profit_currency", "commission_currency", "swap_currency"):
        net, n, ccys = out.get(t.account_id, (0.0, 0, set()))
        net += _net(t)
        n += 1
        for f in ("profit_currency", "commission_currency", "swap_currency"):
            raw = getattr(t, f)
            if raw:
                ccys.add(FX.normalise_currency(raw))
        out[t.account_id] = (net, n, ccys)
    return out


def _account_realized_currency(account, observed_ccy) -> str:
    """The account's realized denomination, resolved ONLY from an AUTHORITATIVE tenant-local source — the OBSERVED
    (fresh live / fresh tenant-local snapshot) currency, else the verified model ``account_currency`` — and NEVER
    defaulted to USD when neither is populated. ``resolve_position_currency`` returns ``UNKNOWN_CURRENCY`` in that case
    (exactly as the OPEN-POSITION path already does), so the realized aggregate EXCLUDES the account instead of
    silently summing its native figure as dollars (the blank/unknown-currency -> USD contamination; ADR-0120). The
    caller must pass an unknown-PRESERVING observed map (``build_summary`` builds ``realized_ccy`` the same way); a map
    that has already collapsed blank -> USD upstream would defeat this guard."""
    observed_ccy = observed_ccy or {}
    return FX.resolve_position_currency(observed_ccy.get(account.id), getattr(account, "account_currency", None))


def daily_realized_pnl_detail(accounts, *, stage: str = STAGE_ALL, observed_ccy=None,
                              rate_source: Optional[FX.FxRateSource] = None):
    """Today's REALIZED net P&L as a per-account, currency-honest USD aggregate — returns ``(UsdAggregate, today)``.

    Each account's same-day realized (profit+commission+swap of positions CLOSED on today's broker-server calendar
    date) is converted to USD INDEPENDENTLY — USD at identity, a non-USD account via the vetted ``rate_source`` —
    and the convertible contributions are summed, EXACTLY as the balance/equity totals already do
    (``portfolio_fx.aggregate_usd``). This replaces the previous whole-scope single-currency rule, under which a
    MIXED USD+non-USD population silently dropped every non-USD account, so a GBP account's same-day realized never
    reached the daily total and a GBP-only trading day read as ``$0.00`` (the pkt-131 defect).

    Only accounts that CLOSED a trade today become items: an account with no same-day trade contributes nothing and
    is NEVER an exclusion (its same-day realized is a true zero, not a coverage gap). An account whose same-day
    trades carry a denomination other than (or in addition to) the account currency is excluded fail-closed
    (``mixed_trade_currency``) — a mixed native sum is never converted by a single rate. The aggregate's ``state``
    is OK (all convertible), PARTIAL (some excluded — a measured total over the included subset, NEVER a false
    zero), UNAVAILABLE (same-day activity existed but NONE converted — ``total_usd`` is ``None``), or EMPTY (no
    account closed a trade today — a genuine ``0.0``). Deposits/withdrawals are broker BALANCE deals (no
    ``position_id``) and are never ingested as Trades, so they never contribute.

    ``today`` is ``timezone.now().date()`` (TIME_ZONE=UTC) compared against the stored broker-server ``close_time``,
    so the window is a broker-server calendar day (documented in KNOWN_ISSUES — a true-UTC / member-local frame is a
    platform-wide follow-up). AUTOMATIC: the account set is whatever the caller passes (the monitored population), so
    a newly monitored account enters the figure with no per-account packet or code change."""
    rs = rate_source or FX.NullFxRateSource()
    today = timezone.now().date()
    by_acct = _daily_native_by_account([a.id for a in accounts], today, stage=stage)
    items = []
    extra_excluded = []
    for a in accounts:
        native, n, ccys = by_acct.get(a.id, (0.0, 0, set()))
        if n == 0:
            continue                                        # no same-day trade -> contributes nothing, not a gap
        acct_cur = _account_realized_currency(a, observed_ccy)
        nonblank = {c for c in ccys if c}
        if acct_cur == FX.UNKNOWN_CURRENCY:
            # The account's denomination could not be established from any AUTHORITATIVE tenant-local source (no fresh
            # identity-matched live read, no fresh tenant-local snapshot, no verified model currency). Its same-day
            # realized must NEVER be summed as USD (the silent blank->USD contamination this guard removes; ADR-0120).
            # Exclude the account (``unknown_currency``) so the aggregate is PARTIAL (some others convertible) or
            # UNAVAILABLE (none) — never a fabricated $0.00 and never borrowed from another account's currency/rate
            # (the map is per-account id, so no cross-tenant substitution is possible). The native figure is surfaced
            # (labelled UNKNOWN) ONLY when it is a single honest denomination; if the same-day trade legs THEMSELVES
            # span more than one currency, ``native`` is a cross-currency fold and is WITHHELD (None), upholding the
            # same H1 invariant as the ``mixed_trade_currency`` branch below (a mixed sum is never shown as a number).
            extra_excluded.append({"account_id": a.id,
                                   "native": (None if len(nonblank) > 1 else round(native, 2)),
                                   "native_currency": FX.UNKNOWN_CURRENCY, "reason": "unknown_currency",
                                   "category": FX.CURRENCY_UNCONVERTIBLE})
            continue
        if nonblank and nonblank != {acct_cur}:
            # Trades declare a denomination other than (or beyond) the account currency: a single rate cannot
            # convert a mixed native sum. Exclude fail-closed; never fold a mixed denomination into one number (H1).
            # The native figure is withheld (None): ``native`` is profit+commission+swap across components whose
            # declared currencies are NOT all the account currency, so there is no honest single-denomination amount
            # to disclose — surfacing one would re-introduce the silent fold the guard exists to prevent.
            extra_excluded.append({"account_id": a.id, "native": None,
                                   "native_currency": acct_cur, "reason": "mixed_trade_currency",
                                   "category": FX.CURRENCY_UNCONVERTIBLE})
            continue
        items.append({"account_id": a.id, "amount": round(native, 2), "currency": acct_cur})
    agg = FX.aggregate_usd(items, rs)
    for mx in extra_excluded:
        agg.basis = "PARTIAL"
        agg.unconverted.append(mx)
    return agg, today


def daily_realized_pnl(accounts, *, stage: str = STAGE_ALL, observed_nonusd_ids=None,
                       rate_source=None, observed_ccy=None):
    """Back-compatible ``(value, basis)`` wrapper over :func:`daily_realized_pnl_detail` (per-account conversion).

    ``value`` is the summed USD of the convertible accounts' same-day realized — ``None`` when same-day activity
    existed but none converted (UNAVAILABLE; never a measured ``0.0``), ``0.0`` for a genuine no-trade or
    complete-zero day, else the measured figure. ``basis`` is ``"USD"`` when the figure is complete (or there was
    no activity) and ``"PARTIAL"`` when some same-day activity was excluded. ``observed_nonusd_ids`` is accepted for
    signature compatibility and is no longer consulted (per-account currency comes from ``observed_ccy`` / the
    account)."""
    agg, _today = daily_realized_pnl_detail(accounts, stage=stage, observed_ccy=observed_ccy, rate_source=rate_source)
    d = agg.as_dict()
    basis = "USD" if d["state"] in (FX.STATE_OK, FX.STATE_EMPTY) else "PARTIAL"
    return d["total_usd"], basis


def account_net_pnl(account, *, stage: str = STAGE_ALL, observed_usd=None, rate_source=None, account_ccy=None):
    """A single account's realized net P&L, or ``None`` when it cannot be reported as a trustworthy USD figure
    (non-USD account, or a trade with a non-USD currency component) — never a mixed-denomination sum.

    ``observed_usd`` (from the live balance snapshot currency) overrides the never-populated ``account_currency``
    when the caller knows it: False -> None (excluded, consistent with the balance path); True -> USD.

    ``account_ccy`` is the denomination the caller resolved from an AUTHORITATIVE tenant-local source (the live /
    fresh-snapshot currency, else the verified model currency). When it is ``UNKNOWN_CURRENCY`` the denomination
    could NOT be established, so the figure is withheld (``None``) and the native realized is NEVER summed as dollars
    — the blank/unknown-currency -> USD contamination this guard removes (ADR-0122, the lifetime counterpart of
    ADR-0120's daily fix). A missing ``account_ccy`` (``None``) is unchanged: a caller that does not resolve currency
    keeps the documented blank->USD estate default (used only by direct unit callers, never the dashboard path)."""
    if account_ccy == FX.UNKNOWN_CURRENCY:
        return None
    is_usd = observed_usd if observed_usd is not None else _account_is_usd(account)
    if is_usd:
        if not _trade_currencies_all_usd([account.id], stage=stage):
            return None
        qs = Trade.objects.filter(account_id=account.id, close_time__isnull=False)
        if stage in ("LIVE", "TEST"):
            qs = qs.filter(source_stage=stage)
        return round(sum(_net(t) for t in qs.only("profit", "commission", "swap")), 2)
    # ADR-0066: a single non-USD account converts via the vetted rate (disclosed at the summary level); else None.
    conv = _single_currency_rate([account], {account.id: account_ccy}, rate_source)
    if conv is None:
        return None
    _ccy, fx = conv
    qs = Trade.objects.filter(account_id=account.id, close_time__isnull=False)
    if stage in ("LIVE", "TEST"):
        qs = qs.filter(source_stage=stage)
    return round(sum(_net(t) for t in qs.only("profit", "commission", "swap")) * fx.rate, 2)


def _strategy_for_magic(account, magic) -> str:
    """Map an MT5 position magic (base + StrategyAssignment.id) to a strategy name for THIS account only. Returns ''
    when unknown/foreign (never guesses across accounts)."""
    try:
        m = int(magic)
    except (TypeError, ValueError):
        return ""
    if m <= _MAGIC_BASE:
        return ""
    from strategies.models import StrategyAssignment
    asn = StrategyAssignment.objects.filter(id=m - _MAGIC_BASE, account_id=account.id).select_related("strategy").first()
    return getattr(getattr(asn, "strategy", None), "name", "") or ""


def observed_currency_map(accounts) -> dict:
    """``{account_id: bridge-OBSERVED currency}`` from each account's LATEST durable equity-ledger snapshot — the
    estate's authoritative observed-currency store (written by the identity-verified equity ledger from the live
    bridge snapshot; the model's ``account_currency`` is unpopulated in prod). Used to label open-position P/L
    honestly so a GBP account is never silently reported as USD. A blank snapshot currency (unknown — never defaulted
    to USD at capture) and a missing snapshot both yield NO entry, so the caller falls back / marks the position
    UNKNOWN and fails closed. Read-only; ONE query (Postgres DISTINCT ON), no broker contact."""
    from analytics.models import AccountEquitySnapshot
    ids = [a.id for a in accounts]
    if not ids:
        return {}
    rows = (AccountEquitySnapshot.objects
            .filter(trading_account_id__in=ids)
            .order_by("trading_account_id", "-observed_at")
            .distinct("trading_account_id")
            .values_list("trading_account_id", "account_currency"))
    return {aid: cur for aid, cur in rows if cur}


def open_positions(accounts, *, fetch_positions: Callable, rate_source: FX.FxRateSource,
                   deadline: Optional[float] = None, observed_currency: Optional[dict] = None):
    """Live open positions across ``accounts`` with account attribution. ``fetch_positions(account)`` returns the
    broker position list (or None on failure). Position identity is ACCOUNT-SCOPED (``<account_id>:<ticket>``) so
    ticket 123 on two brokers never collides. Floating P/L is normalised to USD (PARTIAL if a currency can't
    convert). ``deadline`` (``time.monotonic()`` seconds) bounds the fan-out: once passed, remaining accounts are
    marked STALE without another live read (defaults to a fresh ``_AGG_BUDGET_SECONDS`` budget). Returns ``(rows,
    per_account_open)`` where per_account_open maps account_id -> {open_count, open_pl_usd, open_pl_basis, stale}."""
    rows: List[dict] = []
    per_account: dict = {}
    if deadline is None:
        deadline = time.monotonic() + _AGG_BUDGET_SECONDS
    obs = observed_currency or {}

    def _unavailable_entry(reason: str) -> dict:
        # One place that turns a low-level read reason into the per-account record: the safe UI category and the
        # structural/transient flag are derived in ``portfolio_fx`` (single source of truth), so the dashboard can
        # say WHY an account is excluded (e.g. a LIVE terminal structurally can't serve positions) instead of a
        # bare "stale" that reads as "reconnecting".
        cat = FX.position_reason_category(reason)
        return {"open_count": 0, "open_pl_usd": None, "open_pl_basis": "STALE", "stale": True, "pl_items": [],
                "unavailable_reason": reason, "unavailable_category": cat, "structural": FX.is_structural(cat)}

    # Currency-integrity (per account, up front — no DB here): label each account's open-position P/L with the
    # bridge-OBSERVED currency (passed in by the caller from the verified equity-ledger / live snapshot), falling back
    # to the stored account currency, and NEVER defaulting an unknown currency to USD — an unknown/non-USD P/L must be
    # excluded from the USD total (PARTIAL), not silently summed as dollars.
    cur_by_id = {a.id: FX.resolve_position_currency(obs.get(a.id), getattr(a, "account_currency", None))
                 for a in accounts}

    def _read_one(a):
        # One account's INDEPENDENT bounded live read (runs in a worker thread). Each account gets its OWN per-read
        # socket timeout (NOT a shared depleting budget), so a slow/hung bridge can never starve the accounts after
        # it. Close this worker thread's DB connection afterward so parallel reads never leak connections.
        try:
            return fetch_positions(a, timeout=_PER_READ_TIMEOUT_SECONDS)
        except Exception:  # noqa: BLE001 — a broker read must never break the dashboard
            logger.warning("portfolio: open-positions fetch raised for account %s", a.id)
            return {"unavailable": True, "reason": "bridge_unreachable"}
        finally:
            try:
                from django.db import connection
                connection.close()
            except Exception:  # noqa: BLE001
                pass

    # Fan the per-account live reads out CONCURRENTLY (bounded worker pool) so one slow account no longer consumes a
    # shared budget that starves the healthy accounts later in id order (no head-of-line blocking). Each read is still
    # individually bounded by its own socket timeout; the overall collection is bounded by ``deadline`` so the request
    # always settles — an account not collected in time is marked STALE (transient), named, never silently dropped.
    results: dict = {}
    if accounts:
        workers = max(1, min(len(accounts), _OPEN_POSITIONS_MAX_WORKERS))
        ex = _futures.ThreadPoolExecutor(max_workers=workers, thread_name_prefix="open-pos")
        try:
            fut_by_id = {ex.submit(_read_one, a): a.id for a in accounts}
            for fut in list(fut_by_id):
                aid = fut_by_id[fut]
                try:
                    results[aid] = fut.result(timeout=max(0.0, deadline - time.monotonic()))
                except _futures.TimeoutError:
                    pass                      # not collected within the overall budget -> read_timeout_budget below
                except Exception:  # noqa: BLE001
                    results[aid] = {"unavailable": True, "reason": "bridge_unreachable"}
        finally:
            # Never BLOCK on a straggler at teardown (that would re-introduce head-of-line blocking); its own socket
            # timeout bounds it and its DB connection is closed in ``_read_one``'s finally.
            ex.shutdown(wait=False, cancel_futures=True)

    # Assemble in ACCOUNT ORDER for a stable row list (independent of thread completion order). A distinct sentinel
    # separates "not collected within the budget" (read_timeout_budget) from a fetcher that RETURNED ``None`` (a
    # legacy/injected failure signal -> "unknown"), so the two never collapse to one reason.
    _unread = object()
    for a in accounts:
        cur = cur_by_id[a.id]
        res = results.get(a.id, _unread)
        if res is _unread:
            # The overall budget elapsed before this account's read was collected — TRANSIENT (it would likely
            # succeed on the next poll), named rather than dropped.
            per_account[a.id] = _unavailable_entry("read_timeout_budget")
            continue
        # The fetcher returns a position ``list`` on success, or a reason dict ``{"unavailable": True, "reason": …}``
        # on failure (ADR-0100). ``None`` is still accepted (legacy/injected fetchers) and treated as an unknown —
        # i.e. transient — exclusion, so prior behaviour is preserved.
        if isinstance(res, list):
            positions = res
        else:
            reason = (res.get("reason") if isinstance(res, dict) else None) or "unknown"
            per_account[a.id] = _unavailable_entry(reason)
            continue
        acct_rows = []
        pl_items = []
        for p in positions:
            try:
                magic = p.get("magic")
                native_pl = float(p.get("profit")) if p.get("profit") is not None else None
            except (TypeError, ValueError):
                native_pl = None
                magic = p.get("magic")
            usd = FX.to_usd(native_pl, cur, rate_source)
            acct_rows.append({
                "position_id": f"{a.id}:{p.get('ticket')}",
                "ticket": p.get("ticket"),
                "account_id": a.id,
                "broker": a.broker_name,
                "account_masked": mask_account(a.account_number),
                "symbol": p.get("symbol"),
                "side": p.get("side") or ("BUY" if p.get("type") == 0 else "SELL"),
                "volume": p.get("volume"),
                "open_price": p.get("price_open"),
                "current_price": p.get("price_current"),
                "pl_native": native_pl,
                "pl_native_currency": cur,
                "pl_usd": (round(usd["usd"], 2) if usd["ok"] else None),
                "strategy": _strategy_for_magic(a, magic),
            })
            pl_items.append({"account_id": a.id, "amount": native_pl, "currency": cur})
        rows.extend(acct_rows)
        agg = FX.aggregate_usd(pl_items, rate_source)
        per_account[a.id] = {"open_count": len(acct_rows),
                             # None (never a fabricated measured 0.0) when EVERY position was excluded as
                             # non-USD/unknown — a round(0.0) here would read as a real "$0.00" for e.g. a GBP account.
                             "open_pl_usd": (None if (agg.converted_count == 0 and agg.unconverted)
                                             else round(agg.total_usd, 2)),
                             "open_pl_basis": agg.basis, "stale": False,
                             # native per-position items kept so the TOP-LEVEL aggregate can preserve PARTIAL
                             # rather than re-summing an already-USD number (which would always read "USD"). (M1)
                             "pl_items": pl_items,
                             "unavailable_reason": None, "unavailable_category": None, "structural": False}
    return rows, per_account


def portfolio_open_pl(per_account, rate_source: FX.FxRateSource):
    """Top-level floating-P/L aggregate that PRESERVES per-account PARTIAL and STALE (M1).

    Aggregates the NATIVE per-position items across all non-stale accounts (so a non-convertible currency degrades
    the whole total to PARTIAL, instead of the previous re-aggregation of pre-summed USD which always reported
    "USD"), then forces PARTIAL and surfaces every STALE account whose positions could not be read at all — a
    partial floating-P/L total is never presented as complete. Returns ``(UsdAggregate, stale_ids)``."""
    items: List[dict] = []
    stale_ids: List = []
    for aid, v in per_account.items():
        if v.get("stale"):
            stale_ids.append(aid)
            continue
        items.extend(v.get("pl_items") or [])
    agg = FX.aggregate_usd(items, rate_source)
    if stale_ids:
        agg.basis = "PARTIAL"
        for aid in stale_ids:
            v = per_account.get(aid, {})
            # Carry the SPECIFIC per-account reason/category (not a blanket "stale_read") so a structurally
            # ineligible account (e.g. a LIVE terminal whose positions are demo-gated) is reported truthfully.
            agg.unconverted.append({"account_id": aid, "native": None, "native_currency": "",
                                    "reason": v.get("unavailable_reason") or "stale_read",
                                    "category": v.get("unavailable_category") or FX.STALE_OBSERVATION,
                                    "structural": bool(v.get("structural"))})
    return agg, stale_ids


def unavailable_accounts(per_account) -> List[dict]:
    """Per-account exclusion detail for accounts whose live positions could not be read, newest contract for the
    dashboard (ADR-0100): ``[{account_id, reason, reason_category, structural}]``. Structural entries are permanent
    for this read path (the UI must NOT render a transient "reconnecting" for them); transient entries are the
    retryable disconnects. Pure; derived from the ``open_positions`` per-account records."""
    out: List[dict] = []
    for aid, v in per_account.items():
        if not v.get("stale"):
            continue
        cat = v.get("unavailable_category") or FX.STALE_OBSERVATION
        out.append({"account_id": aid,
                    "reason": v.get("unavailable_reason") or "stale_read",
                    "reason_category": cat,
                    "structural": bool(v.get("structural")) or FX.is_structural(cat)})
    return out


# Dashboard data-integrity (GFX-DASHBOARD-DATA-INTEGRITY-001): the summary's balance/equity come from a LIVE
# per-account bridge read. When that read is unavailable (bridge down/slow, or the shared wall-clock budget was
# exhausted by an earlier hung account), the account previously collapsed to ``stale`` — and when that happened
# estate-wide the whole USD aggregate degraded to UNAVAILABLE even though the durable, identity-verified equity
# ledger held a FRESH observation for that same account. ``_equity_snapshot_fallback`` lets each account fall back
# to ITS OWN latest fresh ``AccountEquitySnapshot`` so an independently-fresh account stays INCLUDED (truthful
# PARTIAL), never excluded because a DIFFERENT account's bridge was down (per-account isolation; no cross-tenant
# read; no fabricated value). Reuses the equity-ledger staleness window (equity_snapshots.DEFAULT_FRESHNESS_S) so
# the two can never silently diverge.
_SUMMARY_SNAPSHOT_FRESHNESS_S = _LEDGER_FRESHNESS_S


def _equity_snapshot_fallback(account, *, now, freshness_s: float = _SUMMARY_SNAPSHOT_FRESHNESS_S):
    """``fetch_balance``-shaped dict from THIS account's latest durable equity snapshot, or ``None``.

    Returns a value ONLY when the latest ``AccountEquitySnapshot`` for ``account`` is fresh (observed within
    ``freshness_s`` seconds of ``now``) and carries at least one monetary figure. Never reads another account's
    rows (tenant isolation) and never fabricates a figure — a missing field stays ``None`` so the aggregate
    excludes it honestly rather than summing a zero. ``source``/``as_of``/``age_s`` are carried through so the UI
    can disclose that the figure is a durable-ledger observation and how old it is (never a silent substitution).
    """
    from analytics.models import AccountEquitySnapshot
    row = (AccountEquitySnapshot.objects
           .filter(trading_account_id=account.id)
           .order_by("-observed_at")
           .values("observed_at", "account_currency", "balance", "equity").first())
    if not row or row["observed_at"] is None:
        return None
    age_s = (now - row["observed_at"]).total_seconds()
    if age_s > freshness_s:
        return None
    if row["balance"] is None and row["equity"] is None:
        return None
    return {
        "balance": (float(row["balance"]) if row["balance"] is not None else None),
        "equity": (float(row["equity"]) if row["equity"] is not None else None),
        # A blank snapshot currency is UNKNOWN, not USD: the balance/equity path must fail CLOSED (excluded as
        # currency_unconvertible) exactly like the open-position path, never silently denominate a figure as USD.
        "currency": (row["account_currency"] or "").strip() or FX.UNKNOWN_CURRENCY,
        "as_of": row["observed_at"].isoformat(),
        "age_s": round(age_s, 1),
    }


def build_summary(user, scope: Optional[str], *, fetch_balance: Callable, fetch_positions: Callable,
                  rate_source: FX.FxRateSource, stage: str = STAGE_ALL):
    """Assemble the portfolio summary for ``scope``. Returns ``(payload, error_status)``."""
    from trading.trading_state import resolve_trading_state
    accounts, err = resolve_scope(user, scope)
    if err is not None:
        return None, err

    # One shared wall-clock budget across BOTH live-read passes (open positions + balances) so the whole summary
    # settles in bounded time even when an account's bridge is down; accounts not reached in time read stale.
    deadline = time.monotonic() + _AGG_BUDGET_SECONDS
    summary_now = timezone.now()   # single clock for the per-account durable-snapshot freshness check
    # Bridge-observed currency per account (verified equity ledger) so open-position P/L is labelled in its true
    # currency and a non-USD account is excluded from the USD total, never defaulted to USD (currency-integrity).
    open_rows, per_open = open_positions(accounts, fetch_positions=fetch_positions, rate_source=rate_source,
                                         deadline=deadline, observed_currency=observed_currency_map(accounts))
    # Per-account monitoring ENROLMENT stage (ADR-0103): a pure, read-only projection of why an account does or
    # does not currently produce dashboard data (READY / Setting up monitoring / Login required / Snapshot stale /
    # …). ONE bounded prefetch for the whole scope (no N+1); read-only, no host contact; NEVER changes which
    # accounts are in scope — it annotates them so "unavailable" is never indistinguishable from "zero".
    try:
        from execution import monitoring_enrolment as ENROL
        enrol_by_id = ENROL.evaluate_enrolment_for_accounts(accounts)
    except Exception:  # noqa: BLE001 — the enrolment annotation must never break the summary
        logger.warning("portfolio: enrolment projection failed", exc_info=True)
        ENROL, enrol_by_id = None, {}

    bal_items, eq_items = [], []
    acct_payloads = []
    trading_count = 0
    observed_ccy = {}   # {account_id: observed currency} — feeds the single-currency realized conversion (ADR-0066)
    observed_nonusd_ids = set()   # accounts whose OBSERVED (snapshot) currency is not USD — drives the realized
    #                               path's currency exclusion so metrics.basis agrees with balance_usd.basis (H1).
    # UNKNOWN-PRESERVING per-account realized currency (ADR-0120): resolved the SAME way as the open-position path
    # (``resolve_position_currency`` -> UNKNOWN_CURRENCY when no authoritative tenant-local source), so the DAILY
    # REALIZED aggregate EXCLUDES an unestablished-currency account instead of inheriting ``observed_ccy``'s
    # documented blank->USD balance/equity default. Kept SEPARATE so balance/equity/metrics behaviour is byte-identical.
    realized_ccy = {}
    for a in accounts:
        snap = None
        budget_left = deadline - time.monotonic()
        if budget_left <= 0:
            snap = None  # budget exhausted — skip the live balance read; this account reads stale
        else:
            try:
                snap = fetch_balance(a, timeout=min(_PER_READ_TIMEOUT_SECONDS, budget_left))
            except Exception:  # noqa: BLE001
                logger.warning("portfolio: balance fetch raised for account %s", a.id)
                snap = None
        equity_source = "live" if snap is not None else None
        # Fall back to THIS account's own fresh durable snapshot when the live read gave no usable figure
        # (unreachable bridge, exhausted budget, or a response with null balance AND equity) — never when a live
        # figure is in hand. The fallback only WINS when it actually carries a value, so a missing/stale snapshot
        # leaves the account honestly excluded rather than masking it. Provenance is set from THIS code path, not
        # from a bridge-controlled dict key.
        if snap is None or (snap.get("balance") is None and snap.get("equity") is None):
            fb = _equity_snapshot_fallback(a, now=summary_now)
            if fb is not None:
                snap, equity_source = fb, "snapshot"
        cur = FX.normalise_currency((snap or {}).get("currency") or getattr(a, "account_currency", None))
        observed_ccy[a.id] = cur
        # Unknown-safe realized denomination from the SAME resolved ``snap`` (fresh live read or fresh tenant-local
        # snapshot) and the verified model currency — NEVER the blank->USD default, so the realized aggregate fails
        # closed to UNKNOWN_CURRENCY instead of summing an unestablished-currency account as dollars (ADR-0120).
        rc = FX.resolve_position_currency((snap or {}).get("currency"), getattr(a, "account_currency", None))
        realized_ccy[a.id] = rc
        if cur != FX.USD:
            observed_nonusd_ids.add(a.id)
        balance = (snap or {}).get("balance")
        equity = (snap or {}).get("equity")
        stale = snap is None
        try:
            ts = resolve_trading_state(a)
            state = getattr(ts, "state", None) or (ts.get("state") if isinstance(ts, dict) else None)
            state_label = getattr(ts, "label", None) or (ts.get("label") if isinstance(ts, dict) else None)
        except Exception:  # noqa: BLE001
            state, state_label = "PREPARING", "Preparing"
        if state == "TRADING":
            trading_count += 1
        op = per_open.get(a.id, {})
        est = enrol_by_id.get(a.id)
        acct_payloads.append({
            "account_id": a.id, "broker": a.broker_name, "account_masked": mask_account(a.account_number),
            "currency": cur, "is_active": a.is_active,
            "trading_state": {"state": state, "label": state_label},
            "balance_native": balance, "equity_native": equity,
            # Provenance/freshness disclosure (never a silent substitution): "live" = fresh bridge read,
            # "snapshot" = durable equity-ledger fallback (``observed_as_of`` gives its instant), None = no fresh figure.
            "equity_source": equity_source,
            "observed_as_of": ((snap or {}).get("as_of") if equity_source == "snapshot" else None),
            # Lifetime per-account net P&L uses the UNKNOWN-PRESERVING realized currency ``rc`` (ADR-0122): an
            # account whose denomination could not be established (``rc == UNKNOWN_CURRENCY``) is withheld (None) by
            # account_net_pnl, never summed as USD. For an account whose currency is established from a NON-BLANK
            # source (the normal case) ``rc == cur``, so this is behaviour-identical to the prior ``cur`` argument.
            # The only divergence is a whitespace-only observed currency: ``cur``'s ``snap or model`` truthiness kept
            # the whitespace and defaulted it to USD, whereas ``rc`` falls through to the verified model currency — a
            # strict improvement (never a non-USD account mislabelled USD), not a regression.
            "net_pnl": account_net_pnl(a, stage=stage, observed_usd=(rc == FX.USD),
                                       rate_source=rate_source, account_ccy=rc),
            "open_count": op.get("open_count", 0), "open_pl_usd": op.get("open_pl_usd"),
            "stale": stale or op.get("stale", False),
            # Why this account's live positions are unavailable (ADR-0100): a safe category + a structural flag so
            # the UI distinguishes a permanent structural exclusion from a transient disconnect. None when positions
            # were read successfully (``position_structural`` is then False).
            "position_unavailable_category": op.get("unavailable_category"),
            "position_structural": bool(op.get("structural")),
            # Monitoring enrolment stage (ADR-0103): the account-level "why no data / data flowing" projection,
            # with safe customer copy. ``monitored`` drives the coverage numerator; ``monitoring_structural``
            # tells the UI not to imply "reconnecting" for a stage that will not self-heal by waiting.
            "monitoring_stage": (est.stage if est else "UNKNOWN"),
            "monitoring_ui_state": (est.ui_state if est else "Status unknown"),
            "monitoring_structural": bool(est.structural) if est else False,
            "monitored": bool(est.monitored) if est else False,
        })
        bal_items.append({"account_id": a.id, "amount": balance, "currency": cur})
        eq_items.append({"account_id": a.id, "amount": equity, "currency": cur})

    bal_agg = FX.aggregate_usd(bal_items, rate_source)
    eq_agg = FX.aggregate_usd(eq_items, rate_source)
    # Floating P/L: aggregate NATIVE items and carry through PARTIAL/STALE (M1), not a re-sum of per-account USD.
    open_pl_agg, open_stale = portfolio_open_pl(per_open, rate_source)
    # Accounts whose realized denomination could not be established from an authoritative tenant-local source
    # (ADR-0122): excluded from the USD LIFETIME metrics exactly as a non-USD account is, so an unestablished-currency
    # account's lifetime native P&L is never summed as dollars (the lifetime counterpart of the GFX-161 daily fix).
    unknown_ids = {aid for aid, rc in realized_ccy.items() if rc == FX.UNKNOWN_CURRENCY}
    metrics = portfolio_metrics(accounts, stage=stage, observed_nonusd_ids=observed_nonusd_ids,
                                rate_source=rate_source, observed_ccy=observed_ccy, unknown_ids=unknown_ids)
    # Daily realized P&L: a per-account, currency-honest USD aggregate (the SAME machinery as the balance total) so
    # EVERY monitored account's same-day realized contributes — a non-USD account is converted via the vetted rate,
    # and only genuinely non-convertible same-day activity is excluded (surfaced with its native figure, never
    # summed, never a false 0.0). Coverage counts the accounts whose same-day realized was actually summed vs
    # dropped, so "N included / M excluded" matches the figure rather than a blind denomination split.
    daily_agg, _daily_today = daily_realized_pnl_detail(accounts, stage=stage, observed_ccy=realized_ccy,
                                                        rate_source=rate_source)
    daily_d = daily_agg.as_dict()
    daily_val = daily_d["total_usd"]
    daily_state = daily_d["state"]
    daily_basis = "USD" if daily_state in (FX.STATE_OK, FX.STATE_EMPTY) else "PARTIAL"
    daily_excluded_detail = daily_d["unconverted"]      # [{account_id, native, native_currency, reason, category}]
    daily_excluded = [u["account_id"] for u in daily_excluded_detail]
    daily_included_count = daily_d["included_count"]

    payload = {
        "reporting_currency": FX.USD,
        "scope": (scope or "ALL"),
        "generated_at": timezone.now().isoformat(),
        "account_count": len(accounts),
        "trading_count": trading_count,
        "stale_accounts": open_stale,
        # Structured per-account reasons for accounts whose live positions could not be read (ADR-0100):
        # ``[{account_id, reason, reason_category, structural}]`` — the UI uses this to explain each exclusion.
        "unavailable_accounts": unavailable_accounts(per_open),
        # Monitoring-enrolment coverage (ADR-0103): the truthful "monitored N of M" rollup + per-stage breakdown
        # over the SAME account universe, so partial coverage is always explained by stage, never silently implied.
        "monitoring": (ENROL.coverage_rollup(enrol_by_id.values()) if ENROL else
                       {"total": len(accounts), "monitored": 0, "not_monitored": len(accounts), "by_stage": {}}),
        "accounts": acct_payloads,
        "aggregate": {
            "balance_usd": bal_agg.as_dict(),
            "equity_usd": eq_agg.as_dict(),
            "open_pl_usd": open_pl_agg.as_dict(),
            "daily_realized_pnl_usd": daily_val,            # None=UNAVAILABLE (never a false 0); 0.0=EMPTY/complete-zero
            "daily_realized_pnl_basis": daily_basis,        # "USD" | "PARTIAL" (back-compat 2-value)
            "daily_realized_pnl_state": daily_state,        # OK | PARTIAL | UNAVAILABLE | EMPTY (the honest state)
            # Day window is the stored broker-server ``close_time`` calendar date (≈UTC); named so the client never
            # mislabels the timezone. included/excluded COUNT same-day activity actually summed vs dropped.
            "daily_realized_pnl_window": "broker_server_calendar_day",
            "daily_realized_pnl_included_count": daily_included_count,
            "daily_realized_pnl_excluded_count": len(daily_excluded),
            "daily_realized_pnl_excluded_accounts": daily_excluded,                 # ids (back-compat)
            "daily_realized_pnl_excluded_detail": daily_excluded_detail,            # + native amount, currency, reason
            "metrics": metrics,
        },
    }
    return payload, None
