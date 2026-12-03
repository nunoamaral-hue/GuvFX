"""Deterministic offline HTF-pullback fixture writer (GuvFX-TIM, ADR-0147) — regression evidence.

Pure, no-DB, no-network proof that
:func:`research.market_data.tim_htf_fixture_writer.write_fixture_release_set`:

  1. stages, per timeframe, the flat ``guvfx.nas_admission.v1`` admitted release the governed reader
     consumes (manifest + DuckDB OHLC parquet), under an isolated, repo-external root ONLY;
  2. enforces the six admission validations — canonical symbol, timeframe (label + bar duration),
     session alignment (timeframe grid), calendar digest, coverage, file hashes — fail-closed;
  3. binds the pinned gold-calendar digest and records honest coverage (in-session vs closure);
  4. emits UNSIGNED signing + admission inputs (per-release ``manifest_digest`` + a CANDIDATE, not
     approved, calendar pin) and NO signature, receipt, or publication;
  5. is value-blind (no raw price in any emitted record) and deterministic (identical content ->
     identical manifest_digest / content_digest).

The Django round-trip proof that the governed reader reproduces the SAME study from these staged
releases lives in ``backend/backtests/tests_htf_pullback_dataset.py`` (needs the ORM).
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import config as CFG  # noqa: E402
from research.market_data import tim_htf_fixture_writer as W  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402

_GOLD = REG.load_candidate_calendar("is6_xauusd_std_v1")


class _Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="guvfx-htf-writer-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _fixture(self):
        f = W.native_xauusd_study_fixture()
        return {"D": f["D"], "H4": f["H4"], "M15": f["M15"]}

    def _write(self, **over):
        kw = {"calendar": _GOLD, "candles_by_tf": self._fixture(), "symbol": "XAUUSD"}
        kw.update(over)
        return W.write_fixture_release_set(self.root, **kw)


class WriterHappyPath(_Base):
    def test_stages_three_admitted_releases_the_reader_can_consume(self):
        out = self._write()
        self.assertEqual(set(out["dataset_ref"]), {"D", "H4", "M15"})
        for slot, timeframe in W.TF_LABELS.items():
            name = out["dataset_ref"][slot]
            rel = Path(self.root, "admitted", name)
            self.assertTrue(rel.is_dir())
            manifest = json.loads((rel / W.ADMISSION_MANIFEST_NAME).read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_id"], "guvfx.nas_admission.v1")
            self.assertEqual(manifest["access"], "read_only")
            self.assertEqual(manifest["canonical_symbol"], "XAUUSD")
            self.assertEqual(manifest["timeframe"], timeframe)
            # Validation #6 — the manifest digest binds the bytes actually on disk.
            pq = rel / manifest["canonical_parquet"]["relative_path"]
            self.assertEqual(
                hashlib.sha256(pq.read_bytes()).hexdigest(),
                manifest["canonical_parquet"]["sha256"],
            )

    def test_manifest_digest_is_sha256_of_the_exact_manifest_bytes(self):
        out = self._write()
        for slot in W.TF_LABELS:
            name = out["dataset_ref"][slot]
            raw = Path(self.root, "admitted", name, W.ADMISSION_MANIFEST_NAME).read_bytes()
            self.assertEqual(out["releases"][slot]["manifest_digest"], sha256_hex(raw))

    def test_calendar_digest_bound(self):
        out = self._write()
        self.assertEqual(out["calendar_id"], "is6_xauusd_std_v1")
        self.assertEqual(out["calendar_digest"], CAL.calendar_digest(_GOLD))

    def test_coverage_counts_in_session_and_closure_bars(self):
        out = self._write()
        # The Wed H4 at 20:00Z is the gold daily break (out of session); every other fixture bar is
        # in session. So the H4 release reports exactly one scheduled-closure bar.
        h4 = out["releases"]["H4"]["coverage"]
        self.assertEqual(h4["bars"], 4)
        self.assertEqual(h4["in_session_bars"], 3)
        self.assertEqual(h4["scheduled_closure_bars"], 1)
        self.assertEqual(out["releases"]["M15"]["coverage"]["in_session_bars"], 3)

    def test_signing_inputs_are_unsigned_and_carry_a_candidate_pin(self):
        out = self._write()
        si = json.loads(Path(out["signing_inputs_path"]).read_text(encoding="utf-8"))
        self.assertEqual(si["status"], "unsigned_signing_inputs")
        self.assertIs(si["signed"], False)
        self.assertNotIn("signature", si)
        self.assertNotIn("signature_value", json.dumps(si))
        self.assertEqual(si["calendar"]["candidate_pin"]["status"], "candidate")
        self.assertEqual(si["dataset_ref"], out["dataset_ref"])

    def test_value_blind_no_raw_price_leaks(self):
        out = self._write()
        blob = json.dumps(out["signing_inputs"])
        blob += Path(out["signing_inputs_path"]).read_text(encoding="utf-8")
        for slot in W.TF_LABELS:
            name = out["dataset_ref"][slot]
            blob += Path(self.root, "admitted", name, W.ADMISSION_MANIFEST_NAME).read_text(encoding="utf-8")
        for c in self._fixture()["H4"]:
            self.assertNotIn(str(c["high"]), blob)
            self.assertNotIn(str(c["open"]), blob)

    def test_deterministic_content_and_manifest_digests(self):
        out1 = self._write()
        other = tempfile.mkdtemp(prefix="guvfx-htf-writer-2-")
        self.addCleanup(shutil.rmtree, other, ignore_errors=True)
        out2 = W.write_fixture_release_set(other, calendar=_GOLD, candles_by_tf=self._fixture())
        for slot in W.TF_LABELS:
            self.assertEqual(
                out1["releases"][slot]["content_digest"], out2["releases"][slot]["content_digest"]
            )
            self.assertEqual(
                out1["releases"][slot]["manifest_digest"], out2["releases"][slot]["manifest_digest"]
            )


class WriterFailClosed(_Base):
    def test_unapproved_symbol_refused(self):
        with self.assertRaises(W.FixtureWriterError):
            self._write(symbol="GBPJPY")

    def test_non_canonical_symbol_refused(self):
        with self.assertRaises(W.FixtureWriterError):
            self._write(symbol="XAUUSD.std")  # broker-native, not canonical

    def test_root_inside_repo_refused(self):
        with self.assertRaises(CFG.DataRootError):
            W.write_fixture_release_set(
                str(CFG.REPO_ROOT), calendar=_GOLD, candles_by_tf=self._fixture()
            )

    def test_relative_root_refused(self):
        with self.assertRaises(CFG.DataRootError):
            W.write_fixture_release_set(
                "relative/dir", calendar=_GOLD, candles_by_tf=self._fixture()
            )

    def test_wrong_bar_duration_refused(self):
        f = self._fixture()
        # An H4 bar whose close is only 15 minutes after its open: label/duration disagreement.
        bad = dict(f["H4"][0])
        bad["close_time"] = "2026-11-11T08:15:00Z"
        f["H4"] = [bad] + f["H4"][1:]
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)

    def test_misaligned_open_refused(self):
        f = self._fixture()
        # An H4 bar opening at 08:10Z is off the 4-hour grid (session/timeframe alignment).
        bad = dict(f["H4"][0], open_time="2026-11-11T08:10:00Z", close_time="2026-11-11T12:10:00Z")
        f["H4"] = [bad] + f["H4"][1:]
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)

    def test_inconsistent_ohlc_refused(self):
        f = self._fixture()
        bad = dict(f["D"][0], high=1.0)  # high below open/low
        f["D"] = [bad] + f["D"][1:]
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)

    def test_later_slot_failure_leaves_nothing_written(self):
        # Validation atomicity: D is valid but H4 (a LATER slot, iterated after D) is invalid. Every
        # slot is validated before any write, so the whole call must leave NO admitted release — not
        # even the earlier, valid D slot. Guards the module's fail-closed guarantee.
        f = self._fixture()
        f["H4"] = [dict(f["H4"][0], high=1.0)] + f["H4"][1:]  # inconsistent OHLC on H4
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)
        # Nothing staged: no admitted/ tree (and certainly no D release) was created.
        admitted = Path(self.root, "admitted")
        leftover = sorted(str(p.relative_to(self.root)) for p in admitted.rglob("*")) if admitted.exists() else []
        self.assertEqual(leftover, [], "a later-slot validation failure left files on disk: %r" % leftover)

    def test_missing_slot_refused(self):
        f = self._fixture()
        del f["M15"]
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)

    def test_entirely_out_of_session_release_refused(self):
        # A single D1 release whose only bars open on a weekend (gold session closed) -> coverage 0.
        f = self._fixture()
        f["D"] = [
            W._c6("2026-11-07T00:00:00Z", 1440, 1900, 1910, 1895, 1905),  # Sat
            W._c6("2026-11-08T00:00:00Z", 1440, 1905, 1915, 1900, 1910),  # Sun
        ]
        with self.assertRaises(W.FixtureWriterError):
            W.write_fixture_release_set(self.root, calendar=_GOLD, candles_by_tf=f)

    def test_malformed_calendar_refused(self):
        with self.assertRaises(CAL.CalendarError):
            W.write_fixture_release_set(
                self.root, calendar={"calendar_id": "x"}, candles_by_tf=self._fixture()
            )


if __name__ == "__main__":
    unittest.main()
