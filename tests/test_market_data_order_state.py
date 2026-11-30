"""Order-state reconciliation / execution-simulator checks (GuvFX-TIM roadmap).

Pure-Python, standard-library unittest. Proves a deterministic replay of an
intent/order/acknowledgement/fill stream yields identical order states, positions
and PnL under:
  * normal order,
  * out-of-order delivery (reversed stream),
  * duplicate delivery (repeated fills; no double-counting),
  * restart recovery (reconcile a prefix, then resume with the suffix).

    .venv-research/bin/python -m unittest discover -s tests -p 'test_market_data_order_state.py' -v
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
from research.market_data import order_state as osr  # noqa: E402

FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "order_state", "canonical_stream_v1.json")

GOLDEN_STATE_DIGEST = "d4792f18d17dfed698145eaf2c3006c7e0260001d5097fbe85041800ab46f12c"


def _events():
    with open(FIX, encoding="utf-8") as fh:
        return json.load(fh)["events"]


class OrderStateTests(unittest.TestCase):
    def setUp(self):
        self.events = _events()
        self.summary = osr.reconcile(self.events)

    def test_hand_calculated_reconciliation(self):
        s = self.summary
        self.assertEqual(s["event_count"], 9)
        self.assertEqual(s["orders"]["O1"]["status"], "filled")
        self.assertEqual(s["orders"]["O1"]["filled_qty"], "100000")
        self.assertEqual(s["orders"]["O1"]["fees"], "5.00")       # 3.00 + 2.00
        self.assertEqual(s["orders"]["O2"]["status"], "filled")
        self.assertEqual(s["orders"]["O2"]["filled_qty"], "100000")
        self.assertEqual(s["positions"]["EURUSD"], "0")           # flat: 100000 buy − 100000 sell
        self.assertEqual(s["fees_total"], "10.00")                # 3 + 2 + 5
        # cash = 100000*1.10500 (sell) − 100000*1.10000 (buy) = 500; realized = 500 − 10 fees
        self.assertEqual(s["realized_pnl"], "490.00000")

    def test_out_of_order_delivery_is_identical(self):
        shuffled = list(reversed(self.events))
        s2 = osr.reconcile(shuffled)
        self.assertEqual(s2, self.summary)
        self.assertEqual(osr.state_digest(s2), osr.state_digest(self.summary))

    def test_all_flat_flag_true_for_flat_book(self):
        self.assertTrue(self.summary["all_flat"])

    def test_conflicting_duplicate_event_id_rejected(self):
        # Same event_id, DIFFERENT payload -> rejected (not silently dropped).
        ev = copy.deepcopy(self.events)
        clash = copy.deepcopy(ev[3])      # a fill
        clash["filled_qty"] = "999"       # same id, different qty
        ev.append(clash)
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_identical_duplicate_is_idempotent(self):
        ev = copy.deepcopy(self.events)
        ev.append(copy.deepcopy(ev[3]))   # exact duplicate -> skipped
        self.assertEqual(osr.reconcile(ev), self.summary)

    def test_missing_ordering_field_raises_contract_error(self):
        ev = copy.deepcopy(self.events)
        del ev[0]["time_utc"]             # dereferenced during sort, before validation
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_ack_symbol_mismatch_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[2]["symbol"] = "GBPUSD"        # ack for a different symbol than its order
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_duplicate_fills_not_double_counted(self):
        # Re-deliver every fill twice (same event_id) interleaved with the stream.
        dupped = []
        for ev in self.events:
            dupped.append(ev)
            if ev["event_type"] == "fill":
                dupped.append(copy.deepcopy(ev))   # exact duplicate id
        s2 = osr.reconcile(dupped)
        self.assertEqual(s2["positions"]["EURUSD"], "0")
        self.assertEqual(s2["realized_pnl"], "490.00000")
        self.assertEqual(s2["orders"]["O1"]["filled_qty"], "100000")
        self.assertEqual(s2, self.summary)

    def test_restart_recovery_matches_full(self):
        # Crash after the prefix, reload state, resume with the suffix.
        for k in (3, 5, 7):
            state = osr.ReconcileState()
            osr.fold(self.events[:k], state)
            osr.fold(self.events[k:], state)
            self.assertEqual(osr.finalize(state), self.summary, f"restart at {k}")

    def test_partial_fill_status_then_filled(self):
        # After only the first partial fill, O1 is partially_filled, not filled.
        state = osr.ReconcileState()
        osr.fold(self.events[:4], state)   # I1,N1,A1,F1 (60000 of 100000)
        mid = osr.finalize(state)
        self.assertEqual(mid["orders"]["O1"]["status"], "partially_filled")
        self.assertEqual(mid["orders"]["O1"]["filled_qty"], "60000")
        self.assertEqual(mid["positions"]["EURUSD"], "60000")

    def test_deterministic_digest_matches_golden(self):
        self.assertEqual(osr.state_digest(self.summary), GOLDEN_STATE_DIGEST)

    # ---- negative / integrity ----
    def test_overfill_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[4]["filled_qty"] = "50000"   # 60000 + 50000 > 100000
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_fill_for_unknown_order_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[3]["order_id"] = "O9"        # fill references an order never declared
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_order_field_mismatch_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[1]["size"] = "90000"         # order size disagrees with intent
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_prohibited_key_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[0]["token"] = "x"
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_bad_side_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[0]["side"] = "long"
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_non_decimal_price_rejected(self):
        ev = copy.deepcopy(self.events)
        ev[3]["price"] = 1.1           # float, not a decimal string
        with self.assertRaises(ContractError):
            osr.reconcile(ev)

    def test_missing_field_rejected(self):
        ev = copy.deepcopy(self.events)
        del ev[3]["price"]
        with self.assertRaises(ContractError):
            osr.reconcile(ev)


if __name__ == "__main__":
    unittest.main()
