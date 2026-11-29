"""Fills → shared metrics ledger bridge (GuvFX-TIM roadmap).

Pure-Python, standard-library unittest. Proves the bridge turns a reconciled fill
stream into the versioned realised-P&L ledger deterministically, with WAC cost
basis, fee-at-close, open-position handling and provenance; and that the projected
metric_parity ledger reproduces the hand-calculated equity/return/drawdown.

    .venv-research/bin/python -m unittest discover -s tests -p 'test_market_data_fill_ledger.py' -v
"""

import copy
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data.contracts import ContractError  # noqa: E402
from research.market_data import fill_ledger as fl  # noqa: E402
from research.market_data import metric_parity as mp  # noqa: E402

FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "fill_ledger", "synthetic_fills_v1.json")

GOLDEN_LEDGER_DIGEST = "3889a83cbff5fa3071e54d42bdcaa047a9e676ac5aaa9aa67191378e01d3d5d6"


def _load():
    with open(FIX, encoding="utf-8") as fh:
        return json.load(fh)


class FillLedgerTests(unittest.TestCase):
    def setUp(self):
        self.doc = _load()
        self.ledger = fl.build_ledger(
            self.doc["events"], start_equity=self.doc["start_equity"], currency=self.doc["currency"])

    def test_versioned_ledger_shape(self):
        self.assertEqual(self.ledger["ledger_version"], "1.0")
        self.assertEqual(self.ledger["curve"], "realised_only")
        self.assertEqual(self.ledger["cost_basis"], "weighted_average")
        self.assertEqual(self.ledger["currency"], "USD")
        self.assertEqual(self.ledger["start_equity"], "100000.00")

    def test_four_realised_events_open_position_excluded(self):
        # 8 closing-eligible orders -> 4 realised events (OA/OB, OC/OD, OE/OF, OG/OH);
        # the OI buy stays open and produces NO realised event.
        nets = [e["realized_pnl"] for e in self.ledger["events"]]
        self.assertEqual(nets, ["490.00000", "-206.00000", "392.00000", "-305.00000"])

    def test_fees_realised_at_close(self):
        # OA/OB round-trip: gross +500, open fees 2+2 and close fee 6 -> released 10 at close.
        a = self.ledger["events"][0]
        self.assertEqual(a["gross_pnl"], "500.00000")
        self.assertEqual(a["fee"], "10.00")
        self.assertEqual(a["realized_pnl"], "490.00000")

    def test_provenance_back_to_order_and_fill(self):
        a = self.ledger["events"][0]["provenance"]
        self.assertEqual(a["order_id"], "OB")
        self.assertEqual(a["fill_event_id"], "FB1")
        self.assertEqual(a["closed_qty"], "100000")
        self.assertEqual(a["avg_cost"], "1.10000")  # WAC of the two partial opening fills

    def test_partial_fills_averaged(self):
        # OA filled in two partials at the same price -> avg 1.10000, realised once at close.
        self.assertEqual(self.ledger["events"][0]["provenance"]["avg_cost"], "1.10000")

    def test_projected_metrics_match_hand_calc(self):
        m = mp.compute_metrics(fl.to_metric_ledger(self.ledger))
        self.assertEqual(m["final_equity"], "100371.00000")
        self.assertEqual(m["net_return"], "0.003710000000")
        self.assertEqual(m["max_drawdown_abs"], "305.00000")
        self.assertEqual(m["equity_curve"], [
            "100000.00", "100490.00000", "100284.00000", "100676.00000", "100371.00000"])

    def test_deterministic_digest(self):
        self.assertEqual(fl.ledger_digest(self.ledger), GOLDEN_LEDGER_DIGEST)

    def test_order_independent(self):
        shuffled = list(reversed(self.doc["events"]))
        other = fl.build_ledger(shuffled, start_equity=self.doc["start_equity"], currency="USD")
        self.assertEqual(fl.ledger_digest(other), GOLDEN_LEDGER_DIGEST)

    def test_identical_duplicate_idempotent(self):
        ev = copy.deepcopy(self.doc["events"])
        ev.append(copy.deepcopy(ev[6]))   # duplicate the OB closing fill
        other = fl.build_ledger(ev, start_equity=self.doc["start_equity"], currency="USD")
        self.assertEqual(fl.ledger_digest(other), GOLDEN_LEDGER_DIGEST)

    def test_conflicting_duplicate_rejected(self):
        ev = copy.deepcopy(self.doc["events"])
        clash = copy.deepcopy(ev[6])
        clash["price"] = "1.20000"        # same id, different payload
        ev.append(clash)
        with self.assertRaises(ContractError):
            fl.build_ledger(ev, start_equity=self.doc["start_equity"], currency="USD")

    def test_flip_rejected(self):
        # A sell larger than the open long position (would cross through zero) is rejected in v1.
        ev = copy.deepcopy(self.doc["events"])
        ev[6]["filled_qty"] = "150000"    # OB sells more than OA's 100000 long
        ev[4]["size"] = "150000"          # keep order size consistent to reach the flip guard
        with self.assertRaises(ContractError):
            fl.build_ledger(ev, start_equity=self.doc["start_equity"], currency="USD")

    def test_fill_for_unknown_order_rejected(self):
        ev = copy.deepcopy(self.doc["events"])
        ev[2]["order_id"] = "ZZ"
        with self.assertRaises(ContractError):
            fl.build_ledger(ev, start_equity=self.doc["start_equity"], currency="USD")

    def test_missing_fill_field_rejected(self):
        ev = copy.deepcopy(self.doc["events"])
        del ev[2]["price"]
        with self.assertRaises(ContractError):
            fl.build_ledger(ev, start_equity=self.doc["start_equity"], currency="USD")


if __name__ == "__main__":
    unittest.main()
