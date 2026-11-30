"""Fixture tests for the TIM IS6FX #50 forward-test evaluator (standard library).

GuvFX TIM governed market-data research — internal_research_only.

FIXTURES ONLY. The preregistered PROSPECTIVE forward window (2026-11-30..2026-12-18
UTC) does not exist yet and MUST NOT appear in dev or tests — a hard leakage
barrier. Every synthetic fixture here uses neutral 2025 dates, far from that window.

Run:
    python3 -m unittest discover -s tests -p 'test_tim_forward_evaluator.py' -v

Covers:
  * deterministic byte-identical replay;
  * leakage rejection (embargo violation, shuffle/time-order, no look-ahead,
    fitting independent of the test surface, frozen-config tuning rejection);
  * insufficient-sample abort (below 15000 usable / 10 trading days >=600);
  * a PASS (promote-to-further-research) and a REJECT (H0) on controlled synthetic
    fixtures;
  * training-slice pinning (99d9912f authoritative; 2644eb08 rejected);
  * the R2-style walk-forward reproduction (synthetic), plus an opt-in real
    corrected-slice reproduction (skipped unless the parquet is provided).
"""

from __future__ import annotations

import calendar
import datetime
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_forward_evaluator as E  # noqa: E402

DAY_SECONDS = 24 * 3600
STEP = 3e-04  # 3 pip; comfortably above the 0.8 pip (8e-05) round-trip cost


def _date_ts(year: int, month: int, day: int) -> int:
    return calendar.timegm(datetime.date(year, month, day).timetuple())


def _build_series(n_days, bars_per_day, start_date_ts, gen, base=1.10000):
    """Build bars across ``n_days`` distinct UTC dates (one contiguous block/day).

    ``gen(j, rets)`` returns the price-difference return into bar j given the
    prior return stream. Day blocks are separated by a multi-hour gap so the
    contiguity gate excludes cross-day samples.
    """
    bars = []
    rets = []
    close = base
    for d in range(n_days):
        day0 = start_date_ts + d * DAY_SECONDS
        for m in range(bars_per_day):
            j = len(rets)
            if j == 0:
                r = 0.0
            elif j <= 5:
                r = 0.0001 if (j % 2) else -0.0001
            else:
                r = gen(j, rets)
            close = round(close + r, 8)
            rets.append(r)
            bars.append(E.Bar(ts=day0 + m * 60, close=close))
    return bars


def _gen_meanrev(j, rets):
    """Fade the last 5 returns -> the frozen mean-reversion rule is usually right."""
    s = sum(rets[j - 5:j])
    base = STEP if s < 0 else -STEP
    if j % 7 == 0:  # ~14% deterministic noise so accuracy is < 100%
        base = -base
    return base


def _gen_momentum(j, rets):
    """Follow the last 5 returns -> the mean-reversion rule is usually wrong."""
    s = sum(rets[j - 5:j])
    base = STEP if s > 0 else -STEP
    if j % 5 == 0:
        base = -base
    return base


# Built once (fast; ~42k bars total). Neutral 2025 dates only.
_TRAIN = _build_series(8, 1000, _date_ts(2025, 1, 6), _gen_meanrev)
_TEST_PASS = _build_series(17, 1000, _date_ts(2025, 3, 3), _gen_meanrev)
_TEST_REJECT = _build_series(17, 1000, _date_ts(2025, 3, 3), _gen_momentum)


class TestFrozenMethodsAndSamples(unittest.TestCase):
    def test_meanreversion_rule_is_the_frozen_fade(self):
        up = E.Sample(ts=0, features=(0, 0, 0, 0, 0), last_return=0.0,
                      sum_window=-1e-04, next_return=1e-04, label=E.UP)
        down = E.Sample(ts=0, features=(0, 0, 0, 0, 0), last_return=0.0,
                        sum_window=1e-04, next_return=-1e-04, label=E.DOWN)
        zero = E.Sample(ts=0, features=(0, 0, 0, 0, 0), last_return=0.0,
                        sum_window=0.0, next_return=1e-04, label=E.UP)
        self.assertEqual(E.predict_meanreversion(up), E.UP)      # sum<0 -> UP
        self.assertEqual(E.predict_meanreversion(down), E.DOWN)  # sum>0 -> DOWN
        self.assertEqual(E.predict_meanreversion(zero), E.DOWN)  # strict: tie -> DOWN

    def test_build_samples_excludes_flats_and_gates_contiguity(self):
        # Two contiguous bars then a gap, then more: cross-gap samples excluded.
        samples = E.build_samples(_TRAIN)
        self.assertGreater(len(samples), 0)
        for s in samples:
            self.assertNotEqual(s.next_return, 0.0)  # flats excluded
            self.assertEqual(len(s.features), E.FROZEN["K_lagged_returns"])


class TestLeakageGuards(unittest.TestCase):
    def test_shuffle_breaks_time_order_is_rejected(self):
        shuffled = list(_TEST_PASS)
        shuffled[10], shuffled[2000] = shuffled[2000], shuffled[10]
        with self.assertRaises(E.LeakageError):
            E.build_samples(shuffled)
        with self.assertRaises(E.LeakageError):
            E.evaluate_forward(_TRAIN, shuffled, training_digest="s", test_digest="s")

    def test_embargo_violation_is_rejected(self):
        # A test surface that begins one bar after the fit window end violates the
        # 5-bar embargo (overlap/leakage) and must be rejected before scoring.
        fit_end = max(b.ts for b in _TRAIN)
        near = [E.Bar(ts=fit_end + 60 * (i + 1), close=1.10 + i * 1e-05)
                for i in range(50)]
        with self.assertRaises(E.LeakageError):
            E.evaluate_forward(_TRAIN, near, training_digest="s", test_digest="s")

    def test_no_look_ahead_truncation_yields_prefix(self):
        # Removing future bars never changes an already-formed sample: the samples
        # of a truncated series are a byte-prefix of the full series' samples.
        full = E.build_samples(_TEST_PASS)
        truncated = E.build_samples(_TEST_PASS[:3000])
        self.assertGreater(len(truncated), 10)
        self.assertEqual(truncated, full[:len(truncated)])

    def test_fitting_is_independent_of_the_test_surface(self):
        # Same training slice, two different test surfaces -> identical fit-window
        # parameters. Proves the fit never touches (or is tuned on) the test data.
        a = E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s")
        b = E.evaluate_forward(_TRAIN, _TEST_REJECT, training_digest="s", test_digest="s")
        for key in ("majority_class", "model_linear_weights",
                    "model_linear_intercept", "n_fit_samples_used"):
            self.assertEqual(a["fit_window"][key], b["fit_window"][key])

    def test_frozen_config_rejects_tuning(self):
        for bad in ({"edge_margin_pp": 0.1}, {"K_lagged_returns": 3},
                    {"ridge": 1e-03}, {"round_trip_cost_price": 0.0},
                    {"embargo_bars": 0}):
            with self.assertRaises(E.FrozenConfigError):
                E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s",
                                   test_digest="s", config=bad)


class TestTrainingSlicePinning(unittest.TestCase):
    def test_authoritative_accepts_99d9912f(self):
        E.assert_authoritative_training_digest(
            E.AUTHORITATIVE_TRAINING_PARQUET_SHA256)  # no raise

    def test_superseded_2644eb08_is_rejected(self):
        with self.assertRaises(E.SupersededDatasetError):
            E.assert_authoritative_training_digest(
                E.SUPERSEDED_TRAINING_PARQUET_SHA256)

    def test_unknown_digest_is_rejected(self):
        with self.assertRaises(E.UnknownDatasetError):
            E.assert_authoritative_training_digest("00" * 32)

    def test_enforced_forward_run_rejects_superseded_slice(self):
        with self.assertRaises(E.SupersededDatasetError):
            E.evaluate_forward(
                _TRAIN, _TEST_PASS,
                training_digest=E.SUPERSEDED_TRAINING_PARQUET_SHA256,
                test_digest="s", enforce_authoritative_training=True)


class TestInsufficientSample(unittest.TestCase):
    def test_below_floor_aborts(self):
        # 5 trading days / ~5000 usable samples: below both floors -> abort.
        small = _build_series(5, 1000, _date_ts(2025, 6, 2), _gen_meanrev)
        with self.assertRaises(E.InsufficientSampleError):
            E.evaluate_forward(_TRAIN, small, training_digest="s", test_digest="s")


class TestOutcomes(unittest.TestCase):
    def test_pass_promotes_to_further_research(self):
        res = E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s")
        self.assertEqual(res["decision"]["verdict"], E.VERDICT_PROMOTE)
        self.assertGreaterEqual(res["decision"]["edge_pp"], E.FROZEN["edge_margin_pp"])
        self.assertGreater(res["decision"]["candidate_cost_aware_pnl_total"], 0.0)
        self.assertGreaterEqual(res["sample_summary"]["n_usable_samples"], 15000)
        self.assertGreaterEqual(res["sample_summary"]["trading_days_ge_min_bars"], 10)
        self.assertIn("MORE research only", res["decision"]["promotion_means"])

    def test_reject_retains_h0(self):
        res = E.evaluate_forward(_TRAIN, _TEST_REJECT, training_digest="s", test_digest="s")
        self.assertEqual(res["decision"]["verdict"], E.VERDICT_H0)
        self.assertLess(res["decision"]["edge_pp"], E.FROZEN["edge_margin_pp"])


class TestDeterminism(unittest.TestCase):
    def test_byte_identical_replay(self):
        r1 = E.canonical_json(
            E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s"))
        r2 = E.canonical_json(
            E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s"))
        self.assertEqual(r1, r2)

    def test_r2_style_replay_is_deterministic(self):
        bars = _build_series(14, 800, _date_ts(2025, 2, 3), _gen_meanrev)
        a = E.canonical_json(E.evaluate_r2_style(bars, dataset_digest="s"))
        b = E.canonical_json(E.evaluate_r2_style(bars, dataset_digest="s"))
        self.assertEqual(a, b)

    def test_r2_style_excludes_holdout_and_scores_days(self):
        bars = _build_series(14, 800, _date_ts(2025, 2, 3), _gen_meanrev)
        res = E.evaluate_r2_style(bars, dataset_digest="s")
        wf = res["walk_forward"]
        self.assertEqual(wf["final_holdout_days_excluded"], E.FROZEN["final_holdout_days"])
        self.assertEqual(wf["eligible_trading_days"], 14)
        self.assertGreater(wf["test_days_scored"], 0)
        # holdout + train warm-up are both excluded from scored days.
        self.assertLessEqual(
            wf["test_days_scored"],
            14 - E.FROZEN["final_holdout_days"] - E.FROZEN["train_days"])


class TestProvenanceAndSerialisation(unittest.TestCase):
    def test_result_records_authorities_and_no_execution_path(self):
        res = E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s")
        auth = res["authorities"]
        self.assertEqual(auth["preregistration_sha256"], E.PREREG_SHA256)
        self.assertEqual(auth["addendum_sha256"], E.ADDENDUM_SHA256)
        self.assertTrue(auth["no_execution_path"])
        self.assertTrue(auth["internal_research_only"])
        self.assertEqual(
            res["datasets"]["training_slice"]["authoritative_sha256"],
            E.AUTHORITATIVE_TRAINING_PARQUET_SHA256)

    def test_canonical_json_is_sorted(self):
        res = E.evaluate_forward(_TRAIN, _TEST_PASS, training_digest="s", test_digest="s")
        blob = E.canonical_json(res)
        self.assertTrue(blob.startswith('{"authorities":'))


# --------------------------------------------------------------------------- #
# Opt-in reproduction on the REAL corrected slice (99d9912f).                   #
# Skipped unless duckdb is importable AND TIM_IS6_CORRECTED_PARQUET points at a #
# readable file — the parquet is bulk data and never committed to Git.          #
# --------------------------------------------------------------------------- #

_PARQUET = os.environ.get("TIM_IS6_CORRECTED_PARQUET", "")
try:
    import duckdb  # noqa: F401
    _HAVE_DUCKDB = True
except Exception:
    _HAVE_DUCKDB = False
_CAN_REPRO = bool(_PARQUET) and os.path.isfile(_PARQUET) and _HAVE_DUCKDB


@unittest.skipUnless(_CAN_REPRO, "corrected parquet + duckdb required (bulk data; not in CI)")
class TestCorrectedSliceReproduction(unittest.TestCase):
    def test_r2_style_on_corrected_slice_is_deterministic(self):
        import hashlib

        with open(_PARQUET, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        bars = E.load_bars_from_parquet(_PARQUET)
        a = E.canonical_json(E.evaluate_r2_style(bars, dataset_digest=digest))
        b = E.canonical_json(E.evaluate_r2_style(bars, dataset_digest=digest))
        self.assertEqual(a, b)
        self.assertGreater(len(bars), 15000)


class TestGovernedDigestEnforcement(unittest.TestCase):
    """The governed forward path COMPUTES the training digest and ENFORCES the
    authoritative 99d9912f pin (not opt-in). Synthetic byte fixtures only — no
    historical slice is read here (that reproduction is separate + UNVERIFIED)."""

    def _tmpfile(self, data: bytes) -> str:
        import tempfile
        fd, p = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        with open(p, "wb") as fh:
            fh.write(data)
        self.addCleanup(lambda: os.path.exists(p) and os.remove(p))
        return p

    def test_missing_path_rejected(self):
        with self.assertRaises(E.MissingDatasetDigestError):
            E.evaluate_forward_governed("", _TEST_PASS, test_digest="s")

    def test_missing_or_blank_digest_rejected(self):
        for bad in (None, "", "   "):
            with self.assertRaises(E.MissingDatasetDigestError):
                E.assert_authoritative_training_digest(bad)

    def test_incorrect_digest_rejected(self):
        p = self._tmpfile(b"NOT the approved 99d9912f slice\n")
        with self.assertRaises(E.UnknownDatasetError):
            E.evaluate_forward_governed(
                p, _TEST_PASS, test_digest="s", bytes_loader=lambda _raw: _TRAIN)

    def test_computed_digest_matches_streaming_sha256(self):
        import hashlib
        data = b"deterministic-bytes-for-digest\n"
        p = self._tmpfile(data)
        self.assertEqual(
            E.compute_training_slice_digest(p), hashlib.sha256(data).hexdigest())

    def test_governed_accepts_matching_digest_and_enforces(self):
        import unittest.mock as mock
        p = self._tmpfile(b"synthetic-approved-slice-stand-in\n")
        digest = E.compute_training_slice_digest(p)
        with mock.patch.object(E, "AUTHORITATIVE_TRAINING_PARQUET_SHA256", digest):
            res = E.evaluate_forward_governed(
                p, _TEST_PASS, test_digest="s", bytes_loader=lambda _raw: _TRAIN)
        self.assertTrue(res["governed"]["authoritative_enforced"])
        self.assertEqual(res["governed"]["training_digest_computed"], digest)
        self.assertEqual(res["datasets"]["training_slice"]["sha256"], digest)
        self.assertTrue(res["datasets"]["training_slice"]["authoritative_enforced"])


class TestEvidenceManifest(unittest.TestCase):
    """The evidence manifest must identify the tested commit (fail closed)."""

    def test_null_or_blank_head_commit_rejected(self):
        for bad in ({"head_commit": None}, {"head_commit": ""}, {}):
            with self.assertRaises(E.EvidenceManifestError):
                E.validate_evidence_manifest(bad)

    def test_non_hex_head_commit_rejected(self):
        with self.assertRaises(E.EvidenceManifestError):
            E.validate_evidence_manifest({"head_commit": "not-a-real-sha"})

    def test_valid_head_commit_accepted(self):
        m = E.validate_evidence_manifest(
            {"head_commit": "e129a30375d421d3948bf7e8d5b6e004522207dc"})
        self.assertTrue(m["head_commit"].startswith("e129a30"))

    def test_committed_manifest_identifies_tested_commit(self):
        import json as _json
        p = os.path.join(
            REPO_ROOT, "evidence", "manifests",
            "GFX-EVD-TIM-IS6-50-FORWARD-EVALUATOR.json")
        with open(p) as fh:
            manifest = _json.load(fh)
        validated = E.validate_evidence_manifest(manifest)
        self.assertTrue(validated["head_commit"])


class TestDigestSemantics(unittest.TestCase):
    """99d9912f is the canonical-parquet FILE-BYTES sha256 == the manifest's
    files[canonical_parquet].digest.value. Byte-exact, not encoding-independent."""

    def _tmp(self, data: bytes) -> str:
        import tempfile
        fd, p = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        with open(p, "wb") as fh:
            fh.write(data)
        self.addCleanup(lambda: os.path.exists(p) and os.remove(p))
        return p

    def _manifest(self, digest: str, role: str = "canonical_parquet") -> dict:
        return {"files": [{"logical_role": role,
                           "digest": {"algorithm": "sha256", "value": digest}}]}

    def test_digest_equals_manifest_canonical_parquet_field(self):
        import hashlib
        data = b"CANONICAL-PARQUET-BYTES-v1\n"
        p = self._tmp(data)
        d = E.compute_training_slice_digest(p)
        self.assertEqual(d, hashlib.sha256(data).hexdigest())
        self.assertEqual(
            E.canonical_parquet_digest_from_manifest(self._manifest(d)), d)
        self.assertEqual(
            E.verify_training_slice_against_manifest(p, self._manifest(d)), d)

    def test_reencoded_bytes_do_not_match_manifest(self):
        # Same logical intent, different file bytes -> different digest -> rejected.
        p_a = self._tmp(b"rows...encoding-A")
        p_b = self._tmp(b"rows...encoding-B")
        d_a = E.compute_training_slice_digest(p_a)
        self.assertNotEqual(d_a, E.compute_training_slice_digest(p_b))
        with self.assertRaises(E.ManifestDigestMismatchError):
            E.verify_training_slice_against_manifest(p_b, self._manifest(d_a))

    def test_manifest_requires_exactly_one_sha256_canonical_parquet(self):
        with self.assertRaises(E.ManifestDigestMismatchError):
            E.canonical_parquet_digest_from_manifest({"files": []})
        with self.assertRaises(E.ManifestDigestMismatchError):
            E.canonical_parquet_digest_from_manifest(self._manifest("a" * 64, role="raw_ndjson"))
        with self.assertRaises(E.ManifestDigestMismatchError):
            E.canonical_parquet_digest_from_manifest(self._manifest("nothex"))


class TestGovernedOnlyOperationalRoute(unittest.TestCase):
    """The operational runner invokes ONLY the governed route: it computes +
    enforces the digest, can bind to the manifest, records the tested revision,
    and exposes no flag to disable enforcement."""

    def _tmp(self, data: bytes) -> str:
        import tempfile
        fd, p = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        with open(p, "wb") as fh:
            fh.write(data)
        self.addCleanup(lambda: os.path.exists(p) and os.remove(p))
        return p

    def setUp(self):
        import importlib.util
        path = os.path.join(REPO_ROOT, "tools", "tim_forward_run.py")
        spec = importlib.util.spec_from_file_location("tim_forward_run", path)
        self.cli = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.cli)

    def test_cli_has_no_enforcement_bypass(self):
        import inspect
        src = inspect.getsource(self.cli)
        # The operational runner never references the opt-in flag -> cannot pass False.
        self.assertNotIn("enforce_authoritative_training", src)
        self.assertIn("evaluate_forward_governed", inspect.getsource(self.cli.run))

    def test_operational_run_enforces_and_ties_revision(self):
        import unittest.mock as mock
        train = self._tmp(b"approved-slice-stand-in\n")
        test = self._tmp(b"test-surface-stand-in\n")
        digest = E.compute_training_slice_digest(train)
        with mock.patch.object(E, "AUTHORITATIVE_TRAINING_PARQUET_SHA256", digest):
            res = self.cli.run(
                train, test, release_manifest=None, code_revision="deadbeef1234",
                test_bars_loader=lambda _p: _TEST_PASS,
                training_bytes_loader=lambda _raw: _TRAIN)
        self.assertTrue(res["governed"]["authoritative_enforced"])
        self.assertEqual(
            res["governed"]["training_digest_semantics"], "canonical_parquet_file_sha256")
        self.assertEqual(res["governed"]["code_revision"], "deadbeef1234")

    def test_operational_run_manifest_bound_and_records_binding(self):
        import unittest.mock as mock
        train = self._tmp(b"approved-slice-manifest-bound\n")
        test = self._tmp(b"test-surface\n")
        digest = E.compute_training_slice_digest(train)
        manifest = {"files": [{"logical_role": "canonical_parquet",
                               "digest": {"algorithm": "sha256", "value": digest}}]}
        with mock.patch.object(E, "AUTHORITATIVE_TRAINING_PARQUET_SHA256", digest):
            res = self.cli.run(
                train, test, release_manifest=manifest, code_revision="c0ffee00",
                test_bars_loader=lambda _p: _TEST_PASS,
                training_bytes_loader=lambda _raw: _TRAIN)
        self.assertTrue(res["governed"]["manifest_bound"])

    def test_operational_run_rejects_wrong_slice(self):
        train = self._tmp(b"WRONG-not-the-approved-slice\n")
        test = self._tmp(b"test-surface\n")
        with self.assertRaises(E.UnknownDatasetError):
            self.cli.run(train, test, test_bars_loader=lambda _p: _TEST_PASS,
                         training_bytes_loader=lambda _raw: _TRAIN)


class TestNoToctou(unittest.TestCase):
    """The bytes loaded are the bytes verified against 99d9912f: the governed path
    reads the slice once and parses bars from that in-memory copy, so a swap of the
    on-disk file between verification and loading cannot change what is evaluated."""

    def _tmp(self, data: bytes) -> str:
        import tempfile
        fd, p = tempfile.mkstemp(suffix=".parquet")
        os.close(fd)
        with open(p, "wb") as fh:
            fh.write(data)
        self.addCleanup(lambda: os.path.exists(p) and os.remove(p))
        return p

    def test_loader_gets_verified_bytes_and_midload_file_swap_is_ignored(self):
        import hashlib
        import unittest.mock as mock
        good = b"GOOD-APPROVED-SLICE-BYTES\n"
        p = self._tmp(good)
        digest = E.compute_training_slice_digest(p)
        captured = {}

        def loader(raw):
            captured["raw"] = raw
            # An attacker replaces the on-disk file AFTER verification, mid-load.
            with open(p, "wb") as fh:
                fh.write(b"EVIL-SWAPPED-DIFFERENT-BYTES")
            return _TRAIN

        with mock.patch.object(E, "AUTHORITATIVE_TRAINING_PARQUET_SHA256", digest):
            res = E.evaluate_forward_governed(
                p, _TEST_PASS, test_digest="s", bytes_loader=loader)
        # The loader received the VERIFIED bytes, not the swapped file.
        self.assertEqual(captured["raw"], good)
        self.assertEqual(res["governed"]["training_digest_computed"], digest)
        self.assertTrue(res["governed"]["bytes_verified_equals_loaded"])
        self.assertTrue(res["governed"]["single_read"])
        # The on-disk file is now different — a path re-read WOULD have differed.
        self.assertEqual(
            E.compute_training_slice_digest(p),
            hashlib.sha256(b"EVIL-SWAPPED-DIFFERENT-BYTES").hexdigest())

    def test_governed_reads_path_once_and_loads_from_bytes(self):
        import inspect
        src = inspect.getsource(E.evaluate_forward_governed)
        self.assertIn("_read_training_slice(training_parquet_path)", src)
        self.assertIn("loader(raw)", src)
        # the old verify-then-load-by-path line must be gone
        self.assertNotIn("bars_loader(training_parquet_path)", src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
