"""Metric parity over a frozen event ledger (GuvFX-TIM roadmap).

Pure-Python, standard-library unittest. Proves the equity / net-return /
max-drawdown metrics (a) equal the hand-calculated expectations, (b) are
path-independent — computing over the whole ledger equals a replay stitched from
a checkpoint (the same observation boundaries) — and (c) are byte-stable (pinned
digest). No QuantStats / external dependency.

    .venv-research/bin/python -m unittest discover -s tests -p 'test_market_data_metric_parity.py' -v
"""

import copy
import json
import os
import sys
import unittest
from decimal import Decimal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data.contracts import ContractError  # noqa: E402
from research.market_data import metric_parity as mp  # noqa: E402

FIX = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "metric_parity", "frozen_ledger_v1.json")

# Deterministic benchmark reference for the committed frozen ledger.
GOLDEN_METRICS_DIGEST = "401da2e79e361e5bfd2975e452741e7de248975db06627715a9418807a22c1dc"


def _load():
    with open(FIX, encoding="utf-8") as fh:
        return json.load(fh)


class MetricParityTests(unittest.TestCase):
    def setUp(self):
        self.ledger = _load()
        self.metrics = mp.compute_metrics(self.ledger)

    def test_hand_calculated_metrics(self):
        m = self.metrics
        self.assertEqual(m["observation_count"], 7)
        self.assertEqual(m["final_equity"], "100500.00")
        # net return = (100500 - 100000) / 100000 = 0.005
        self.assertEqual(m["net_return"], "0.005000000000")
        # peak 103500 at e2; trough 99500 at e3 -> max abs drawdown 4000
        self.assertEqual(m["max_drawdown_abs"], "4000.00")
        # max drawdown ratio = 4000 / 103500 (independent Decimal hand-formula)
        expected_ratio = (Decimal("4000") / Decimal("103500")).quantize(mp._RATIO_QUANT)
        self.assertEqual(m["max_drawdown_ratio"], str(expected_ratio))
        self.assertEqual(m["equity_curve"], [
            "100000.00", "102000.00", "103500.00", "99500.00",
            "102500.00", "101500.00", "104000.00", "100500.00",
        ])
        self.assertEqual(m["peak_curve"], [
            "100000.00", "102000.00", "103500.00", "103500.00",
            "103500.00", "103500.00", "104000.00", "104000.00",
        ])

    def test_path_independent_replay_from_checkpoint(self):
        """Full fold must equal a replay resumed from a mid-ledger checkpoint."""
        events = self.ledger["events"]
        for k in (1, 3, 5):
            state = mp.LedgerState(Decimal(self.ledger["start_equity"]))
            mp.fold(events[:k], state)           # process up to the checkpoint
            mp.fold(events[k:], state)           # resume (same state object)
            self.assertEqual(mp.finalize(state), self.metrics, f"mismatch at checkpoint {k}")

    def test_deterministic_digest_matches_golden(self):
        self.assertEqual(mp.metrics_digest(self.metrics), GOLDEN_METRICS_DIGEST)

    def test_recompute_is_stable(self):
        self.assertEqual(mp.compute_metrics(copy.deepcopy(self.ledger)), self.metrics)

    # ---- negative / integrity ----
    def test_duplicate_event_id_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"][2]["event_id"] = "e1"
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_non_increasing_sequence_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"][3]["sequence"] = 2
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_non_increasing_time_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"][3]["time_utc"] = "2025-03-03T15:00:00Z"  # == e3's time
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_non_decimal_pnl_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"][0]["realized_pnl"] = 2000.0  # float, not a decimal string
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_prohibited_key_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"][0]["token"] = "x"
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_empty_events_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["events"] = []
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_negative_start_equity_rejected(self):
        led = copy.deepcopy(self.ledger)
        led["start_equity"] = "-1.00"
        with self.assertRaises(ContractError):
            mp.compute_metrics(led)

    def test_fold_screens_prohibited_key_on_resume(self):
        # The direct fold() restart path must also reject a prohibited key.
        state = mp.LedgerState(Decimal(self.ledger["start_equity"]))
        bad = copy.deepcopy(self.ledger["events"][0])
        bad["token"] = "x"
        with self.assertRaises(ContractError):
            mp.fold([bad], state)


if __name__ == "__main__":
    unittest.main()
