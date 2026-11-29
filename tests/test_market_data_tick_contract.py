"""Bid/ask quote-tick contract + deterministic replay/benchmark checks.

Standard-library unittest only; the tick contract and replay are pure Python (no
DuckDB, no network, no real systems). Run with either interpreter, e.g.:

    .venv-research/bin/python -m unittest discover -s tests -p 'test_market_data_tick_contract.py' -v

ADDITIVE: exercises research/market_data/tick_contracts.py; touches no existing
module, fixture or gate. Derives M1 bid bars from quote ticks and proves the
derivation is deterministic (byte-stable digest) and point-in-time.
"""

import copy
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data.contracts import ContractError, ProhibitedKeyError  # noqa: E402
from research.market_data import tick_contracts as tc  # noqa: E402

TICK_FIX_DIR = os.path.join(REPO_ROOT, "tests", "fixtures", "market_data", "tick")
POSITIVE = os.path.join(TICK_FIX_DIR, "synthetic_bid_ask_ticks_v1.json")
CROSSED = os.path.join(TICK_FIX_DIR, "negative", "crossed_quote.json")

# Deterministic benchmark reference: the SHA-256 of the canonical replayed bars for
# the committed positive fixture. Any change to the replay output changes this.
GOLDEN_REPLAY_DIGEST = "30640b5e76c75ca784bf72d2913152b4ad8d4ed91772d5b1fd7f515ba1188f75"


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class TickContractTests(unittest.TestCase):
    def setUp(self):
        self.export = _load(POSITIVE)

    def test_positive_fixture_validates(self):
        tc.validate_tick_export(self.export)  # must not raise

    def test_crossed_quote_fixture_rejected(self):
        with self.assertRaises(ContractError):
            tc.validate_tick_export(_load(CROSSED))

    def test_prohibited_key_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][0]["token"] = "x"
        with self.assertRaises(ProhibitedKeyError):
            tc.validate_tick_export(e)

    def test_non_monotonic_time_rejected(self):
        e = copy.deepcopy(self.export)
        # Make tick 3 earlier than tick 2 while keeping it inside the range.
        e["ticks"][3]["time_utc"] = "2025-01-02T00:00:00.200Z"
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_duplicate_sequence_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][1]["sequence"] = 0
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_non_increasing_sequence_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][2]["sequence"] = 1  # equal to tick 1, time still increases
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_tick_at_range_end_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][-1]["time_utc"] = e["range_end_utc"]  # half-open: end excluded
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_tick_before_range_start_rejected(self):
        e = copy.deepcopy(self.export)
        # minute-aligned start later than tick 0 (00:00:00.100) -> tick precedes start
        e["range_start_utc"] = "2025-01-02T00:01:00Z"
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_non_minute_aligned_range_rejected(self):
        # Range bounds must be minute-aligned so replay bars (minute-floored) stay
        # inside the range and the three functions agree.
        for bound, val in (("range_start_utc", "2025-01-02T00:00:30Z"),
                           ("range_end_utc", "2025-01-02T00:03:00.500Z")):
            e = copy.deepcopy(self.export)
            e[bound] = val
            with self.assertRaises(ContractError):
                tc.validate_tick_export(e)

    def test_non_canonical_price_rejected(self):
        for bad in ("1", "-1.1", "1.1e3", "01.5", "1.", "abc", 1.1):
            e = copy.deepcopy(self.export)
            e["ticks"][0]["bid"] = bad
            with self.assertRaises(ContractError):
                tc.validate_tick_export(e)

    def test_zero_price_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][0]["bid"] = "0.00000"
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_bad_size_rejected(self):
        for bad in ("-1", "01", "1.5", "", "0x1"):
            e = copy.deepcopy(self.export)
            e["ticks"][0]["bid_size"] = bad
            with self.assertRaises(ContractError):
                tc.validate_tick_export(e)

    def test_unknown_tick_field_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"][0]["spread"] = "0.0002"
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_unknown_export_field_rejected(self):
        e = copy.deepcopy(self.export)
        e["venue"] = "synthetic"
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)

    def test_empty_ticks_rejected(self):
        e = copy.deepcopy(self.export)
        e["ticks"] = []
        with self.assertRaises(ContractError):
            tc.validate_tick_export(e)


class TickReplayTests(unittest.TestCase):
    def setUp(self):
        self.export = _load(POSITIVE)
        tc.validate_tick_export(self.export)
        self.start = tc.parse_canonical_utc_instant(self.export["range_start_utc"]).epoch_seconds

    def test_replay_bars_match_expected_ohlc(self):
        bars = tc.replay_ticks_to_bid_bars(self.export)
        self.assertEqual([b["time_epoch_s"] for b in bars],
                         [self.start, self.start + 60, self.start + 120])
        # Minute 0: open/high/low/close from the four ticks in that minute.
        self.assertEqual(bars[0], {
            "sequence": 0, "time_epoch_s": self.start,
            "open": "1.10010", "high": "1.10025", "low": "1.10005", "close": "1.10015",
        })
        # Minute 1: two equal bids -> all four prices equal, first occurrence kept.
        self.assertEqual(bars[1], {
            "sequence": 1, "time_epoch_s": self.start + 60,
            "open": "1.10020", "high": "1.10020", "low": "1.10020", "close": "1.10020",
        })
        # Minute 2: single tick.
        self.assertEqual(bars[2], {
            "sequence": 2, "time_epoch_s": self.start + 120,
            "open": "1.10050", "high": "1.10050", "low": "1.10050", "close": "1.10050",
        })

    def test_replay_is_deterministic(self):
        d1 = tc.replay_digest(tc.replay_ticks_to_bid_bars(self.export))
        d2 = tc.replay_digest(tc.replay_ticks_to_bid_bars(copy.deepcopy(self.export)))
        self.assertEqual(d1, d2)

    def test_replay_matches_golden_digest(self):
        digest = tc.replay_digest(tc.replay_ticks_to_bid_bars(self.export))
        self.assertEqual(
            digest, GOLDEN_REPLAY_DIGEST,
            "replay output changed; update GOLDEN_REPLAY_DIGEST intentionally if the "
            "change is approved",
        )

    def test_replay_is_point_in_time(self):
        """Dropping a later minute's ticks must not change earlier bars."""
        full = tc.replay_ticks_to_bid_bars(self.export)
        trimmed_export = copy.deepcopy(self.export)
        # Remove the minute-2 tick (the last one); minutes 0 and 1 must be identical.
        trimmed_export["ticks"] = trimmed_export["ticks"][:-1]
        trimmed = tc.replay_ticks_to_bid_bars(trimmed_export)
        self.assertEqual(trimmed, full[:2])

    def test_replayed_bars_pass_structural_validation(self):
        bars = tc.replay_ticks_to_bid_bars(self.export)
        tc.validate_replayed_bars(bars, self.export)  # must not raise

    def test_validate_replayed_bars_rejects_out_of_range(self):
        bars = tc.replay_ticks_to_bid_bars(self.export)
        bars[0]["time_epoch_s"] = self.start - 60
        with self.assertRaises(ContractError):
            tc.validate_replayed_bars(bars, self.export)

    def test_replay_self_validates_bad_export(self):
        # replay is fail-closed: an invalid export raises ContractError, never an
        # untyped decimal error or a silently-wrong bar.
        bad_price = copy.deepcopy(self.export)
        bad_price["ticks"][0]["bid"] = "not-a-number"
        with self.assertRaises(ContractError):
            tc.replay_ticks_to_bid_bars(bad_price)
        out_of_order = copy.deepcopy(self.export)
        out_of_order["ticks"][0]["time_utc"] = "2025-01-02T00:02:30Z"  # breaks ordering
        with self.assertRaises(ContractError):
            tc.replay_ticks_to_bid_bars(out_of_order)


if __name__ == "__main__":
    unittest.main()
