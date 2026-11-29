"""Application metric parity through the THREE real entry points (GuvFX-TIM, ADR-0138).

One frozen synthetic fill stream is sent through the actual authenticated
application entry points and compared at the same observation boundaries (per
closed round-trip) against hand calculations:

  * Strategy Lab — backtests.realised_fill_study.run_realised_fill_study (uses the
    evaluator's own _max_drawdown; owner-scoped).
  * reporting    — trading.fill_ledger_ingest.ingest_realised_fill_ledger (owner-
    scoped) ingests the ledger into Trade rows, then the real
    analytics.portfolio._closed_trade_stats computes over them.
  * replay       — research.market_data.metric_parity.compute_metrics (Decimal).

No import shim (research.market_data is importable natively), no direct
metric-helper substitution (the Strategy Lab helper runs INSIDE its entry point),
and no hand-seeded reporting rows (Trade rows come from the ingestion service).

    cd backend && .venv/bin/python manage.py test backtests.tests_metric_parity_integration
"""
import json
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.test import TestCase

# Native imports — the backend `research` package extends its path to the repo-root
# canonical ledger, so no sys.path / sys.modules shim is needed.
from research.market_data import fill_ledger as fl
from research.market_data import metric_parity as mp

from analytics.portfolio import _closed_trade_stats            # real reporting computation
from backtests.realised_fill_study import run_realised_fill_study  # Strategy Lab entry point
from trading.fill_ledger_ingest import ingest_realised_fill_ledger  # reporting ingestion
from trading.models import BrokerServer, Trade, TradingAccount

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "fill_ledger", "synthetic_fills_v1.json")

from decimal import Decimal

EXP_NET = Decimal("371.00")
EXP_MAX_DD = Decimal("305.00")
EXP_FINAL_EQUITY = Decimal("100371.00")
EXP_NET_RETURN_PCT = Decimal("0.37")       # 0.371% -> 0.37 at 2dp


def _q2(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"))


class MetricParityThroughEntryPoints(TestCase):
    def setUp(self):
        with open(FIX, encoding="utf-8") as fh:
            self.doc = json.load(fh)
        self.fills = self.doc["events"]
        self.start_equity = self.doc["start_equity"]
        # The canonical ledger (shared contract across all three paths).
        self.ledger = fl.build_ledger(self.fills, start_equity=self.start_equity, currency="USD")
        User = get_user_model()
        self.user = User.objects.create_user(username="owner", email="o@x.invalid", password="x")
        self.other = User.objects.create_user(username="other", email="o2@x.invalid", password="x")
        srv, _ = BrokerServer.objects.get_or_create(server_name="Parity-Demo-1")
        self.account = TradingAccount.objects.create(
            user=self.user, name="Parity", broker_name="Parity", account_number="90099001",
            is_demo=True, is_active=True, broker_server=srv)
        self.account.account_currency = "USD"
        self.account.save()

    # ---- the three REAL entry points ----
    def _strategy_lab(self):
        return run_realised_fill_study(self.user, fills=self.fills, start_equity=self.start_equity)

    def _reporting(self):
        ingest_realised_fill_ledger(self.user, self.account, self.ledger)   # supported ingestion flow
        stats = _closed_trade_stats([self.account.id], stage="TEST")        # real reporting
        return {"net": _q2(stats["net_total"]), "max_dd": _q2(stats["max_dd"])}

    def _replay(self):
        m = mp.compute_metrics(fl.to_metric_ledger(self.ledger))
        return {"net": _q2(m["final_equity"]) - _q2(self.start_equity),
                "max_dd": _q2(m["max_drawdown_abs"]),
                "final_equity": _q2(m["final_equity"]),
                "net_return": Decimal(m["net_return"])}

    def test_three_entry_points_agree_with_hand_calc(self):
        lab = self._strategy_lab()
        report = self._reporting()
        replay = self._replay()

        print("\n metric            | expected | strat_lab | reporting | replay")
        print(f" realised net P&L  | {EXP_NET:>8} | {lab.realised_pnl:>9} | {report['net']:>9} | {replay['net']:>6}")
        print(f" max drawdown      | {EXP_MAX_DD:>8} | {lab.max_drawdown:>9} | {report['max_dd']:>9} | {replay['max_dd']:>6}")
        print(f" final equity (strat_lab {lab.final_equity}, replay {replay['final_equity']}); "
              f"net return {lab.net_return_pct}% (replay exact {Decimal(replay['net_return']) * 100}%)")

        # realised net P&L: all three agree with the hand calc.
        self.assertEqual(Decimal(lab.realised_pnl), EXP_NET)
        self.assertEqual(report["net"], EXP_NET)
        self.assertEqual(replay["net"], EXP_NET)
        # max drawdown: all three agree.
        self.assertEqual(Decimal(lab.max_drawdown), EXP_MAX_DD)
        self.assertEqual(report["max_dd"], EXP_MAX_DD)
        self.assertEqual(replay["max_dd"], EXP_MAX_DD)
        # final equity + net return (Strategy Lab study + replay).
        self.assertEqual(Decimal(lab.final_equity), EXP_FINAL_EQUITY)
        self.assertEqual(replay["final_equity"], EXP_FINAL_EQUITY)
        self.assertEqual(Decimal(lab.net_return_pct), EXP_NET_RETURN_PCT)
        self.assertEqual(replay["net_return"], Decimal("0.003710000000"))   # 0.371% before display rounding

    def test_provenance_preserved_through_results(self):
        lab = self._strategy_lab()
        # Study result carries each realised event's order/fill provenance.
        self.assertEqual([p["order_id"] for p in lab.provenance], ["OB", "OD", "OF", "OH"])
        self.assertEqual(lab.ledger_digest, fl.ledger_digest(self.ledger))
        # Ingested Trades carry the ledger provenance in the ticket + comment.
        ingest_realised_fill_ledger(self.user, self.account, self.ledger)
        tickets = sorted(t.ticket for t in Trade.objects.filter(account=self.account))
        self.assertTrue(all(t.startswith("ledger:") for t in tickets))
        self.assertIn("order OB", Trade.objects.get(account=self.account, ticket="ledger:FB1").comment)

    def test_open_position_excluded_and_four_events(self):
        self.assertEqual(len(self.ledger["events"]), 4)   # OI open -> no realised event
        self._reporting()
        self.assertEqual(Trade.objects.filter(account=self.account).count(), 4)

    def test_ownership_checks(self):
        with self.assertRaises(PermissionDenied):
            run_realised_fill_study(AnonymousUser(), fills=self.fills, start_equity=self.start_equity)
        with self.assertRaises(PermissionDenied):
            ingest_realised_fill_ledger(self.other, self.account, self.ledger)   # not the owner

    def test_existing_reports_keep_prior_semantics(self):
        # TEST-stage ingested trades must NOT appear in a LIVE report (prior semantics).
        self._reporting()
        live = _closed_trade_stats([self.account.id], stage="LIVE")
        self.assertEqual(live["total"], 0)

    def test_conflicting_duplicate_rejected(self):
        from research.market_data.contracts import ContractError
        bad = list(self.fills) + [dict(self.fills[6], price="1.20000")]   # same id, different price
        with self.assertRaises(ContractError):
            fl.build_ledger(bad, start_equity=self.start_equity, currency="USD")

    def test_duplicates_and_out_of_order_same_ledger(self):
        digest = fl.ledger_digest(self.ledger)
        rev = fl.build_ledger(list(reversed(self.fills)), start_equity=self.start_equity, currency="USD")
        self.assertEqual(fl.ledger_digest(rev), digest)
        dup = list(self.fills) + [dict(self.fills[6])]
        self.assertEqual(fl.ledger_digest(fl.build_ledger(dup, start_equity=self.start_equity, currency="USD")), digest)

    def test_replay_checkpoint_recovery(self):
        ml = fl.to_metric_ledger(self.ledger)
        full = mp.compute_metrics(ml)
        for k in (1, 2, 3):
            state = mp.LedgerState(Decimal(ml["start_equity"]))
            mp.fold(ml["events"][:k], state)
            mp.fold(ml["events"][k:], state)
            self.assertEqual(mp.finalize(state), full, f"restart at {k}")

    def test_idempotent_reingestion(self):
        a = ingest_realised_fill_ledger(self.user, self.account, self.ledger)
        b = ingest_realised_fill_ledger(self.user, self.account, self.ledger)   # re-ingest
        self.assertEqual(Trade.objects.filter(account=self.account).count(), 4)
        self.assertEqual([t.ticket for t in a], [t.ticket for t in b])
