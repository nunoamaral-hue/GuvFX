"""Application metric parity through the THREE real paths (GuvFX-TIM roadmap).

One frozen synthetic fill stream is turned into the canonical realised-P&L ledger
(the fills→ledger bridge), then the SAME realised series is driven through the
three actual application code paths and compared at the same observation
boundaries (per closed round-trip) against hand-calculated expectations:

  * replay      — research.market_data.metric_parity.compute_metrics (Decimal)
  * strategy_lab — backtests.strategy_lab._max_drawdown (the evaluator's own helper)
  * reporting   — analytics.portfolio._closed_trade_stats over real Trade rows

All three share the peak-to-trough-on-cumulative drawdown convention, so with
storage of the SAME series they must agree on realised net P&L and max drawdown
(money). This is NOT three calls to the standalone helper: strategy_lab and
reporting are the live application functions, driven on real inputs (a float
cumulative and real Trade DB rows respectively).

Precision is kept internally exact (Decimal in the ledger) and compared at the
display boundary (2 dp), matching the float application paths.

    cd backend && .venv/bin/python manage.py test backtests.tests_metric_parity_integration
"""
import importlib.util
import json
import os
import sys
import types
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

# INTEGRATION GAP (reported, not hidden): the canonical ledger/metric code lives in
# the repo-root `research` NAMESPACE package (`research/market_data/*`, no __init__),
# which the Django process cannot import as `research.market_data` because the
# backend ships its OWN regular package `backend/research/` (data_loader etc.) that
# shadows the name. A regular package always wins over a namespace package, so no
# sys.path ordering fixes it. Here we load the four repo-root modules directly by
# file path and register them under `research.market_data.*` in sys.modules (the
# backend `research` package has no `market_data` submodule, so nothing it uses is
# touched). In production these modules would need to live in an importable location
# (or be packaged) for the reporting / Strategy Lab paths to consume the ledger
# without this shim — that is the exact remaining integration gap.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_MD_DIR = os.path.join(REPO_ROOT, "research", "market_data")


def _install_tim_modules():
    if "research.market_data.fill_ledger" in sys.modules:
        return
    pkg = sys.modules.get("research.market_data")
    if pkg is None:
        pkg = types.ModuleType("research.market_data")
        pkg.__path__ = [_MD_DIR]
        sys.modules["research.market_data"] = pkg
    for name in ("contracts", "order_state", "metric_parity", "fill_ledger"):
        dotted = f"research.market_data.{name}"
        spec = importlib.util.spec_from_file_location(dotted, os.path.join(_MD_DIR, f"{name}.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[dotted] = mod
        spec.loader.exec_module(mod)
        setattr(pkg, name, mod)


_install_tim_modules()
fl = sys.modules["research.market_data.fill_ledger"]
mp = sys.modules["research.market_data.metric_parity"]

from analytics.portfolio import _closed_trade_stats          # noqa: E402  (reporting path)
from backtests.strategy_lab import _max_drawdown             # noqa: E402  (Strategy Lab path)
from trading.models import BrokerServer, Trade, TradingAccount  # noqa: E402

FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "fill_ledger", "synthetic_fills_v1.json")

# Hand-calculated expectations for the committed fixture (see its description):
EXP_NET = Decimal("371.00")
EXP_MAX_DD = Decimal("305.00")
EXP_FINAL_EQUITY = Decimal("100371.00")
EXP_NET_RETURN_PCT = Decimal("0.37")   # 371 / 100000 = 0.371% -> 0.37 at 2dp


def _q2(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"))


class MetricParityThroughApplicationPaths(TestCase):
    def setUp(self):
        with open(FIX, encoding="utf-8") as fh:
            self.doc = json.load(fh)
        self.ledger = fl.build_ledger(
            self.doc["events"], start_equity=self.doc["start_equity"], currency=self.doc["currency"])
        self.metric_ledger = fl.to_metric_ledger(self.ledger)
        # The shared realised net series (one value per closed round-trip).
        self.series = [Decimal(e["realized_pnl"]) for e in self.ledger["events"]]

    # ---- the three application paths ----
    def _replay(self) -> dict:
        m = mp.compute_metrics(self.metric_ledger)
        return {"net": _q2(m["final_equity"]) - _q2(self.ledger["start_equity"]),
                "max_dd": _q2(m["max_drawdown_abs"]),
                "final_equity": _q2(m["final_equity"]),
                "net_return_pct": (Decimal(m["net_return"]) * 100).quantize(Decimal("0.01"))}

    def _strategy_lab(self) -> dict:
        # The evaluator's own drawdown helper, driven on the realised cumulative (floats).
        cumulative, running = [], 0.0
        for v in self.series:
            running += float(v)
            cumulative.append(running)
        return {"net": _q2(cumulative[-1]), "max_dd": _q2(_max_drawdown(cumulative))}

    def _reporting(self) -> dict:
        # Drive the REAL reporting computation over synthetic closed Trade rows built
        # from the same ledger: profit = gross, commission = -fee -> _net = realised net.
        User = get_user_model()
        user = User.objects.create_user(username="parity", email="parity@x.invalid", password="x")
        srv, _ = BrokerServer.objects.get_or_create(server_name="Parity-Demo-1")
        acct = TradingAccount.objects.create(
            user=user, name="Parity", broker_name="Parity", account_number="90099001",
            is_demo=True, is_active=True, broker_server=srv)
        acct.account_currency = "USD"
        acct.save()
        base = timezone.now() - timedelta(days=1)
        for i, ev in enumerate(self.ledger["events"]):
            gross = Decimal(ev["gross_pnl"])
            fee = Decimal(ev["fee"])
            Trade.objects.create(
                account=acct, ticket=f"P{i}", symbol=ev["symbol"], side="BUY", volume=1,
                open_time=base + timedelta(minutes=i), close_time=base + timedelta(minutes=i, seconds=30),
                open_price=1, close_price=2,
                profit=gross, commission=-fee, swap=0, source_stage="TEST")
        stats = _closed_trade_stats([acct.id], stage="TEST")
        return {"net": _q2(stats["net_total"]), "max_dd": _q2(stats["max_dd"])}

    # ---- parity ----
    def test_three_paths_agree_with_hand_calc(self):
        replay = self._replay()
        lab = self._strategy_lab()
        report = self._reporting()

        # Expected-vs-actual table (printed for the evidence record).
        rows = [
            ("realised net P&L", EXP_NET, replay["net"], lab["net"], report["net"]),
            ("max drawdown", EXP_MAX_DD, replay["max_dd"], lab["max_dd"], report["max_dd"]),
        ]
        print("\n metric            | expected | replay   | strat_lab | reporting")
        for name, exp, r, l, rep in rows:
            print(f" {name:<17}| {exp:>8} | {r:>8} | {l:>9} | {rep:>9}")
        print(f" final equity (replay) {replay['final_equity']}  net return {replay['net_return_pct']}%")

        # realised net P&L: all three agree, and equal the hand calc.
        self.assertEqual(replay["net"], EXP_NET)
        self.assertEqual(lab["net"], EXP_NET)
        self.assertEqual(report["net"], EXP_NET)
        # max drawdown (money): all three agree, and equal the hand calc.
        self.assertEqual(replay["max_dd"], EXP_MAX_DD)
        self.assertEqual(lab["max_dd"], EXP_MAX_DD)
        self.assertEqual(report["max_dd"], EXP_MAX_DD)
        # replay-only metrics (need a starting equity): equity + net return.
        self.assertEqual(replay["final_equity"], EXP_FINAL_EQUITY)
        self.assertEqual(replay["net_return_pct"], EXP_NET_RETURN_PCT)

    def test_open_position_excluded_from_realised(self):
        # The fixture's OI buy stays open: 4 realised events, not 5; reporting has 4 trades.
        self.assertEqual(len(self.ledger["events"]), 4)
        self._reporting()
        self.assertEqual(Trade.objects.count(), 4)

    def test_duplicates_and_out_of_order_yield_same_ledger(self):
        digest = fl.ledger_digest(self.ledger)
        reversed_ledger = fl.build_ledger(
            list(reversed(self.doc["events"])), start_equity=self.doc["start_equity"], currency="USD")
        self.assertEqual(fl.ledger_digest(reversed_ledger), digest)
        dupped = list(self.doc["events"]) + [dict(self.doc["events"][6])]  # re-deliver a fill
        dup_ledger = fl.build_ledger(dupped, start_equity=self.doc["start_equity"], currency="USD")
        self.assertEqual(fl.ledger_digest(dup_ledger), digest)

    def test_checkpoint_recovery_same_metrics(self):
        # Replay after restart: fold a prefix of the metric ledger, then the suffix,
        # and get the identical metrics — no double counting.
        events = self.metric_ledger["events"]
        full = mp.compute_metrics(self.metric_ledger)
        for k in (1, 2, 3):
            state = mp.LedgerState(Decimal(self.metric_ledger["start_equity"]))
            mp.fold(events[:k], state)
            mp.fold(events[k:], state)
            self.assertEqual(mp.finalize(state), full, f"restart at {k}")
