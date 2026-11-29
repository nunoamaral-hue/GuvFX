"""Durable realised-fill Study API + live-report isolation (GuvFX-TIM, ADR-0139).

Covers the durable Study API (submit/reload, idempotency, conflict, validation,
size bound, partial-failure atomicity, ownership), API-level parity (submit ->
reload -> compare with replay and research reporting), and the live-report
isolation (research-ingested trades stay out of live reports; a research scope
sees them; a different user cannot access/ingest; idempotent re-delivery).

    cd backend && .venv/bin/python manage.py test backtests.tests_realised_fill_study_api
"""
import json
import os
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from research.market_data import fill_ledger as fl
from research.market_data import metric_parity as mp

from analytics import portfolio as PF
from analytics.portfolio import _closed_trade_stats
from backtests.models import RealisedFillStudy
from backtests.realised_fill_study_api import ACCOUNTING_CONVENTION, _input_digest
from backtests.strategy_lab import EVALUATOR_REVISION
from trading.fill_ledger_ingest import ingest_realised_fill_ledger
from trading.models import BrokerServer, Trade, TradingAccount

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "fill_ledger", "synthetic_fills_v1.json")
SUBMIT_URL = "/api/backtests/realised-fill-studies/"

EXP = {"realised_pnl": "371.00", "final_equity": "100371.00", "net_return_pct": "0.37", "max_drawdown": "305.00"}


def _load():
    with open(FIX, encoding="utf-8") as fh:
        return json.load(fh)


def _acct(user, *, is_research=False, number="90099001"):
    srv, _ = BrokerServer.objects.get_or_create(server_name=f"Parity-Demo-{number}")
    a = TradingAccount.objects.create(
        user=user, name="Acct", broker_name="Acct", account_number=number,
        is_demo=True, is_active=True, broker_server=srv, is_research=is_research)
    a.account_currency = "USD"
    a.save()
    return a


class RealisedFillStudyApiTests(TestCase):
    def setUp(self):
        self.doc = _load()
        self.fills = self.doc["events"]
        self.start = self.doc["start_equity"]
        User = get_user_model()
        self.user = User.objects.create_user(username="owner", email="o@x.invalid", password="x")
        self.other = User.objects.create_user(username="other", email="o2@x.invalid", password="x")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def _submit(self, *, key="k1", fills=None, start=None, client=None):
        return (client or self.client).post(SUBMIT_URL, {
            "fills": fills if fills is not None else self.fills,
            "start_equity": start or self.start,
            "idempotency_key": key,
        }, format="json")

    # ---- Study API ----
    def test_submit_persists_four_metrics_and_metadata(self):
        r = self._submit()
        self.assertEqual(r.status_code, 201, r.content)
        b = r.json()
        self.assertEqual(b["display"], EXP)
        self.assertEqual(b["net_return"], "0.003710000000")           # exact, before display rounding
        self.assertEqual(b["ledger_digest"], fl.ledger_digest(fl.build_ledger(self.fills, start_equity=self.start, currency="USD")))
        self.assertEqual(b["accounting_convention"], "realised_only_wac_v1")
        self.assertEqual(b["evaluator_version"], "strategy-lab-eval-v1")
        self.assertEqual([p["order_id"] for p in b["provenance"]], ["OB", "OD", "OF", "OH"])
        self.assertEqual(b["observation_count"], 4)

    def test_reload_from_db_matches(self):
        sid = self._submit().json()["id"]
        # Reload through the GET endpoint (re-read from the DB — durable).
        r = self.client.get(f"{SUBMIT_URL}{sid}/")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["display"], EXP)
        self.assertEqual(r.json()["net_return"], "0.003710000000")

    def test_idempotent_same_key_and_input(self):
        a = self._submit(key="dup").json()["id"]
        b = self._submit(key="dup").json()["id"]
        self.assertEqual(a, b)
        self.assertEqual(RealisedFillStudy.objects.filter(owner=self.user).count(), 1)

    def test_conflict_same_key_different_input(self):
        self._submit(key="ck")
        altered = [dict(self.fills[0], fee="99.00")] + list(self.fills[1:])
        r = self._submit(key="ck", fills=altered)
        self.assertEqual(r.status_code, 409, r.content)
        self.assertEqual(r.json()["reason"], "idempotency_conflict")

    def test_empty_fills_rejected(self):
        r = self._submit(fills=[])
        self.assertEqual(r.status_code, 400, r.content)

    def test_malformed_fills_partial_failure_no_record(self):
        bad = list(self.fills)
        bad[2] = dict(bad[2])
        bad[2]["price"] = "not-a-number"
        r = self._submit(key="bad", fills=bad)
        self.assertEqual(r.status_code, 400, r.content)
        self.assertFalse(RealisedFillStudy.objects.filter(owner=self.user, idempotency_key="bad").exists())

    def test_ownership_reload_denied(self):
        sid = self._submit().json()["id"]
        other_client = APIClient(); other_client.force_authenticate(self.other)
        self.assertEqual(other_client.get(f"{SUBMIT_URL}{sid}/").status_code, 404)

    def test_unauthenticated_denied(self):
        anon = APIClient()
        self.assertIn(anon.post(SUBMIT_URL, {}, format="json").status_code, (401, 403))

    # ---- API parity (submit -> reload -> compare with replay + research reporting) ----
    def test_api_parity_vs_replay_and_research_reporting(self):
        study = self._submit().json()
        reloaded = self.client.get(f"{SUBMIT_URL}{study['id']}/").json()      # fresh read from DB

        ledger = fl.build_ledger(self.fills, start_equity=self.start, currency="USD")
        m = mp.compute_metrics(fl.to_metric_ledger(ledger))                    # replay
        replay = {"realised_pnl": _q2(Decimal(m["final_equity"]) - Decimal(self.start)),
                  "final_equity": _q2(m["final_equity"]), "max_dd": _q2(m["max_drawdown_abs"])}

        research = _acct(self.user, is_research=True, number="RSRCH")
        ingest_realised_fill_ledger(self.user, research, ledger)               # research reporting via ingestion
        stats = _closed_trade_stats([research.id], stage="TEST")
        report = {"net": _q2(stats["net_total"]), "max_dd": _q2(stats["max_dd"])}

        # All three agree at the same observation points.
        self.assertEqual(reloaded["display"]["realised_pnl"], "371.00")
        self.assertEqual(replay["realised_pnl"], Decimal("371.00"))
        self.assertEqual(report["net"], Decimal("371.00"))
        self.assertEqual(reloaded["display"]["max_drawdown"], "305.00")
        self.assertEqual(replay["max_dd"], Decimal("305.00"))
        self.assertEqual(report["max_dd"], Decimal("305.00"))
        self.assertEqual(reloaded["display"]["final_equity"], "100371.00")
        self.assertEqual(reloaded["display"]["net_return_pct"], "0.37")

    # ---- Reproduction from the RECOVERED input (not a digest copy) ----
    def test_reproduce_from_recovered_input(self):
        """A reloaded study recovers its original input and RECOMPUTES the ledger
        digest + all four metrics — reproduction, not copy-verification."""
        study = self._submit().json()
        # Fresh read from the DB (reload), as a cold reader would do.
        reloaded = self.client.get(f"{SUBMIT_URL}{study['id']}/").json()

        # 1. The input is durably RECOVERABLE (the exact digest preimage, not just a hash).
        ref = reloaded["input_ref"]
        self.assertTrue(ref and ref.get("fills"), "input must be recoverable for reproduction")
        self.assertEqual(len(ref["fills"]), len(self.fills))
        self.assertEqual(ref["start_equity"], self.start)            # raw string preserved byte-for-byte

        # 2. The resolved reference reproduces the immutable input_digest (preimage hash).
        from research.market_data import contracts as _c
        self.assertEqual(_c.sha256_hex(_c.canonical_json_bytes(ref)), reloaded["input_digest"])
        self.assertEqual(_input_digest(ref["fills"], ref["start_equity"], ref["symbol"], ref["currency"]),
                         reloaded["input_digest"])

        # 3. Recompute the ledger + metrics from the RECOVERED input using the RECORDED
        #    accounting convention and evaluator version — reproduction, not a copy.
        self.assertEqual(reloaded["accounting_convention"], ACCOUNTING_CONVENTION)
        self.assertEqual(reloaded["evaluator_version"], EVALUATOR_REVISION)
        ledger = fl.build_ledger(ref["fills"], start_equity=ref["start_equity"], currency=ref["currency"])
        self.assertEqual(fl.ledger_digest(ledger), reloaded["ledger_digest"])   # recomputed == stored
        m = mp.compute_metrics(fl.to_metric_ledger(ledger))

        # 4. Recomputed metrics equal the frozen hand-calc expectations AND the stored row.
        self.assertEqual(_q2(m["final_equity"]), Decimal("100371.00"))
        self.assertEqual(_q2(Decimal(m["final_equity"]) - Decimal(ref["start_equity"])), Decimal("371.00"))
        self.assertEqual(_q2(m["max_drawdown_abs"]), Decimal("305.00"))
        self.assertEqual(m["net_return"], "0.003710000000")
        self.assertEqual(reloaded["display"], EXP)
        self.assertEqual(reloaded["net_return"], "0.003710000000")

    # ---- Live-report isolation (step 3) ----
    def test_research_ingest_isolated_from_live_reports(self):
        ledger = fl.build_ledger(self.fills, start_equity=self.start, currency="USD")
        research = _acct(self.user, is_research=True, number="RSRCH")
        # Ingest twice -> one set (idempotent).
        ingest_realised_fill_ledger(self.user, research, ledger)
        ingest_realised_fill_ledger(self.user, research, ledger)
        self.assertEqual(Trade.objects.filter(account=research).count(), 4)

        # A live account with one real closed trade.
        live = _acct(self.user, is_research=False, number="LIVE1")
        Trade.objects.create(account=live, ticket="L1", symbol="EURUSD", side="BUY", volume=1,
                             open_time=research.created_at, close_time=research.created_at,
                             open_price=1, close_price=2, profit=25, commission=0, swap=0, source_stage="UNKNOWN")

        # Live universe excludes research accounts; research scope includes them.
        live_ids = [a.id for a in PF.owned_accounts(self.user)]
        self.assertIn(live.id, live_ids)
        self.assertNotIn(research.id, live_ids)
        research_ids = [a.id for a in PF.research_accounts(self.user)]
        self.assertEqual(research_ids, [research.id])

        # Live report counts/P&L/drawdown reflect ONLY the live account (prior semantics).
        live_stats = _closed_trade_stats(live_ids, stage="ALL")
        self.assertEqual(live_stats["total"], 1)
        self.assertEqual(_q2(live_stats["net_total"]), Decimal("25.00"))
        # Research-scoped report sees the fixture.
        res_stats = _closed_trade_stats(research_ids, stage="ALL")
        self.assertEqual(res_stats["total"], 4)
        self.assertEqual(_q2(res_stats["net_total"]), Decimal("371.00"))

        # Every live-reporting ROUTE (summary/open-trades/equity-curve) resolves accounts via
        # resolve_scope -> owned_accounts, so it inherits the exclusion: the default ALL-scope
        # excludes research, and explicit selection of a research account is denied (404, no oracle).
        route_accts, err = PF.resolve_scope(self.user, "ALL")
        self.assertIsNone(err)
        self.assertEqual([a.id for a in route_accts], [live.id])
        self.assertEqual(PF.resolve_scope(self.user, str(research.id)), (None, 404))

    def test_other_user_cannot_ingest_into_foreign_account(self):
        from django.core.exceptions import PermissionDenied
        research = _acct(self.user, is_research=True, number="RSRCH")
        ledger = fl.build_ledger(self.fills, start_equity=self.start, currency="USD")
        with self.assertRaises(PermissionDenied):
            ingest_realised_fill_ledger(self.other, research, ledger)


def _q2(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"))
