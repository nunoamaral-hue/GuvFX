"""Fixture tests for the additive historical bid/ask quote contract v1 (GFX-TIM-BIDASK-QUOTE).

SYNTHETIC ONLY. Proves: existing signed bid_ohlc releases still validate unchanged;
the new bid_ask_quote representation carries through the quote/quality/coverage/release
layers; incomplete bid/ask fixtures (missing side, crossed, stale, gap, out-of-order,
conflicting duplicate, one-sided coverage) are rejected; executable-side pricing; and
modeled (quote-derived) fills are kept distinct from broker-observed fills.

Run:
    python3 -m unittest discover -s tests -p 'test_tim_bid_ask_quote_contract.py' -v
"""
from __future__ import annotations

import copy
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_bid_ask_quote_contract_v1 as Q  # noqa: E402
from research.market_data import tim_contracts as C  # noqa: E402

_FIXTURE = os.path.join(
    REPO_ROOT, "tests", "fixtures", "market_data", "tim", "bid_ask",
    "bid_ask_quote_series_v1.json")


def _series():
    with open(_FIXTURE) as fh:
        return json.load(fh)


class TestBidOhlcPreserved(unittest.TestCase):
    """The additive contract must not change existing bid_ohlc validation."""

    def test_existing_bid_ohlc_quality_still_validates(self):
        with open(os.path.join(
                REPO_ROOT, "tests", "fixtures", "market_data", "tim",
                "market_data_quality_report_v1.json")) as fh:
            q = json.load(fh)
        C.validate_quality_report(q)  # unchanged: no raise
        self.assertEqual(q["representation"], "bid_ohlc")

    def test_bid_ohlc_validators_still_reject_bid_ask(self):
        # The bid_ohlc validator is NOT widened: swapping in bid_ask_quote is rejected.
        with open(os.path.join(
                REPO_ROOT, "tests", "fixtures", "market_data", "tim",
                "market_data_quality_report_v1.json")) as fh:
            q = json.load(fh)
        q["representation"] = "bid_ask_quote"
        with self.assertRaises(C.ContractError):
            C.validate_quality_report(q)

    def test_both_representations_are_admissible_only_here(self):
        self.assertTrue(Q.representation_is_admissible("bid_ohlc"))
        self.assertTrue(Q.representation_is_admissible("bid_ask_quote"))
        self.assertFalse(Q.representation_is_admissible("mid_ohlc"))


class TestQuoteSeries(unittest.TestCase):
    def test_complete_series_validates(self):
        s = Q.validate_quote_series(_series())
        self.assertEqual(s["coverage_status"], "COMPLETE")
        self.assertEqual(s["accepted_quotes"], 4)

    def test_missing_side_rejected(self):
        s = _series()
        del s["quotes"][1]["ask"]
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(s)

    def test_crossed_quote_rejected(self):
        s = _series()
        s["quotes"][2]["bid"] = 1.10099  # bid > ask
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(s)

    def test_out_of_order_rejected(self):
        s = _series()
        s["quotes"][2]["event_time_utc"] = "2026-10-26T07:59:00Z"  # before predecessor
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(s)

    def test_conflicting_duplicate_rejected(self):
        s = _series()
        dup = copy.deepcopy(s["quotes"][1])
        dup["ask"] = dup["ask"] + 0.00005  # same ts, different price
        s["quotes"].insert(2, dup)
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(s)

    def test_identical_duplicate_deduped(self):
        s = _series()
        s["quotes"].insert(2, copy.deepcopy(s["quotes"][1]))
        summary = Q.validate_quote_series(s)
        self.assertEqual(summary["duplicate_quotes"], 1)
        self.assertEqual(summary["coverage_status"], "COMPLETE")

    def test_stale_span_quarantines(self):
        s = _series()
        s["quotes"][3]["event_time_utc"] = "2026-10-26T08:20:00Z"  # 17-min gap > max_stale 300s
        with self.assertRaises(C.QuarantineRequired):
            Q.validate_quote_series(s)

    def test_unexplained_gap_quarantines(self):
        s = _series()
        s["quotes"][3]["event_time_utc"] = "2026-10-26T08:04:00Z"  # 120s gap > step 60s, < max_stale
        with self.assertRaises(C.QuarantineRequired):
            Q.validate_quote_series(s)


class TestExecutableSidePricing(unittest.TestCase):
    def test_buy_lifts_ask_sell_hits_bid(self):
        q = _series()["quotes"][0]
        self.assertEqual(Q.executable_price("buy", q), q["ask"])
        self.assertEqual(Q.executable_price("sell", q), q["bid"])

    def test_unknown_side_rejected(self):
        with self.assertRaises(C.ContractError):
            Q.executable_price("hold", _series()["quotes"][0])


class TestModeledVsObserved(unittest.TestCase):
    def test_modeled_requires_quote_ref_and_no_broker_id(self):
        self.assertEqual(
            Q.validate_fill_source_record(
                {"fill_source": "modeled_from_quotes", "quote_ref": "q-1"}),
            "modeled_from_quotes")
        with self.assertRaises(C.ContractError):
            Q.validate_fill_source_record({"fill_source": "modeled_from_quotes"})
        # A quote-derived fill can never be dressed up as a broker-observed one.
        with self.assertRaises(C.ContractError):
            Q.validate_fill_source_record(
                {"fill_source": "modeled_from_quotes", "quote_ref": "q-1",
                 "broker_execution_id": "x-9"})

    def test_observed_requires_broker_execution_id(self):
        self.assertEqual(
            Q.validate_fill_source_record(
                {"fill_source": "observed_broker_record", "broker_execution_id": "x-9"}),
            "observed_broker_record")
        with self.assertRaises(C.ContractError):
            Q.validate_fill_source_record({"fill_source": "observed_broker_record"})


class TestQualityCoverageReleaseCarryThrough(unittest.TestCase):
    def _quality(self, **over):
        base = {
            "schema_version": "1.0", "representation": "bid_ask_quote",
            "source_id": "synthetic_eurusd_bidask", "canonical_symbol": "EURUSD",
            "timeframe": "M1", "price_basis": "bid_ask",
            "range_start_utc": "2026-10-26T08:00:00Z", "range_end_utc": "2026-10-26T09:00:00Z",
            "range_semantics": "[start,end)", "expected_quote_count": 60,
            "observed_bid_count": 60, "observed_ask_count": 60, "missing_side_count": 0,
            "crossed_count": 0, "stale_count": 0, "unexplained_gap_count": 0,
            "quality_status": "PASS", "quarantine_reasons": [],
            "evaluated_at_utc": "2026-10-27T00:00:00Z", "limitations": [],
        }
        base.update(over)
        return base

    def test_quality_pass_requires_both_sides_complete(self):
        Q.validate_bid_ask_quality_report(self._quality())  # no raise
        # one-sided (ask short) cannot PASS
        with self.assertRaises(C.ContractError):
            Q.validate_bid_ask_quality_report(self._quality(observed_ask_count=40))

    def test_coverage_complete_requires_both_sides(self):
        cov = {
            "schema_version": "1.0", "representation": "bid_ask_quote",
            "release_id": "rel_synth_bidask", "canonical_symbol": "EURUSD", "timeframe": "M1",
            "range_start_utc": "2026-10-26T08:00:00Z", "range_end_utc": "2026-10-26T09:00:00Z",
            "expected_quote_count": 60, "observed_bid_count": 60, "observed_ask_count": 60,
            "completeness_status": "COMPLETE", "limitations": [],
        }
        Q.validate_bid_ask_coverage(cov)  # no raise
        cov["observed_ask_count"] = 50
        with self.assertRaises(C.ContractError):
            Q.validate_bid_ask_coverage(cov)  # COMPLETE but one-sided -> hard error

    def test_coverage_short_quarantines(self):
        cov = {
            "schema_version": "1.0", "representation": "bid_ask_quote",
            "release_id": "rel_synth_bidask", "canonical_symbol": "EURUSD", "timeframe": "M1",
            "range_start_utc": "2026-10-26T08:00:00Z", "range_end_utc": "2026-10-26T09:00:00Z",
            "expected_quote_count": 60, "observed_bid_count": 50, "observed_ask_count": 50,
            "completeness_status": "INCOMPLETE", "limitations": ["short"],
        }
        with self.assertRaises(C.QuarantineRequired):
            Q.validate_bid_ask_coverage(cov)

    def _release(self, **over):
        base = {
            "schema_version": "1.0", "release_id": "rel_synth_bidask",
            "source_id": "synthetic_eurusd_bidask", "canonical_symbol": "EURUSD",
            "asset_class": "fx", "timeframe": "M1", "representation": "bid_ask_quote",
            "price_basis": "bid_ask", "range_start_utc": "2026-10-26T08:00:00Z",
            "range_end_utc": "2026-11-27T22:00:00Z", "range_semantics": "[start,end)",
            "row_count": 1000, "release_completeness": "COMPLETE",
            "partial_release_allowed": False,
            "licensing_classification": "internal_research_only", "limitations": [],
        }
        base.update(over)
        return base

    def test_release_carries_representation_and_leakage_barrier(self):
        Q.validate_bid_ask_release(self._release())  # no raise; ends before the sealed window
        # ending inside the sealed window is rejected (leakage barrier)
        with self.assertRaises(C.ContractError):
            Q.validate_bid_ask_release(self._release(range_end_utc="2026-12-10T00:00:00Z"))
        # partial releases prohibited
        with self.assertRaises(C.ContractError):
            Q.validate_bid_ask_release(self._release(partial_release_allowed=True))


class TestIntraMsSeq(unittest.TestCase):
    """ADDITIVE within-millisecond ordinal: preserves distinct same-ms ticks; a seq-less series is unchanged."""

    T = "2026-10-26T08:00:00.100Z"

    def _with(self, quotes, step=1, stale=60):
        s = copy.deepcopy(_series())
        s["expected_step_seconds"] = step
        s["max_stale_seconds"] = stale
        s["quotes"] = quotes
        return s

    def _q(self, bid, ask, seq=None):
        q = {"event_time_utc": self.T, "bid": bid, "ask": ask}
        if seq is not None:
            q["intra_ms_seq"] = seq
        return q

    def test_seqless_same_ms_different_price_still_conflicts(self):
        with self.assertRaises(C.ContractError):   # backward compat: no ordinal -> same-ms conflict, unchanged
            Q.validate_quote_series(self._with([self._q(1.1, 1.2), self._q(1.3, 1.4)]))

    def test_same_ms_distinct_via_seq_preserved(self):
        summary = Q.validate_quote_series(self._with([self._q(1.1, 1.2), self._q(1.3, 1.4, seq=1)]))
        self.assertEqual(summary["accepted_quotes"], 2)
        self.assertEqual(summary["coverage_status"], "COMPLETE")

    def test_same_key_different_price_conflicts(self):
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(self._with([self._q(1.1, 1.2, seq=1), self._q(1.3, 1.4, seq=1)]))

    def test_same_key_same_price_deduped(self):
        summary = Q.validate_quote_series(self._with([self._q(1.1, 1.2, seq=2), self._q(1.1, 1.2, seq=2)]))
        self.assertEqual(summary["accepted_quotes"], 1)
        self.assertEqual(summary["duplicate_quotes"], 1)

    def test_seq_out_of_order_within_ms_rejected(self):
        with self.assertRaises(C.ContractError):
            Q.validate_quote_series(self._with([self._q(1.1, 1.2, seq=2), self._q(1.3, 1.4, seq=1)]))

    def test_invalid_seq_rejected(self):
        for bad in (-1, 1.5, True, "1"):
            with self.assertRaises(C.ContractError):
                Q.validate_quote_series(self._with([self._q(1.1, 1.2, seq=bad)]))

    def test_same_ms_distinct_contributes_no_gap(self):
        # three distinct ticks in ONE ms, step=1 stale=2 -> no stale/gap; coverage COMPLETE, accepted 3
        quotes = [self._q(1.1, 1.2), self._q(1.3, 1.4, seq=1), self._q(1.5, 1.6, seq=2)]
        summary = Q.validate_quote_series(self._with(quotes, step=1, stale=2))
        self.assertEqual(summary["accepted_quotes"], 3)
        self.assertEqual(summary["coverage_status"], "COMPLETE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
