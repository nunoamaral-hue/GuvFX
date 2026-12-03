"""Fixture tests for the approved-dataset-reference HTF run path (GuvFX-TIM, ADR-0146).

No real market data: a SYNTHETIC approved dataset (three admitted OHLC parquet releases + an
approved calendar pin) is built in a temporary, repo-external data root. The tests prove the
governed path runs end-to-end and persists the same immutable study as the inline fixture path,
and that every trust boundary fails closed.

Parquet is written with DuckDB — the repository's Parquet tool (pinned in requirements-research.txt
and backend/requirements.txt), matching the admitted-release schema in
``tests/test_tim_xauusd_enablement.py``. No pyarrow dependency.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import io
import json
import os
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.test import TestCase

import duckdb

from backtests import htf_pullback_dataset_api as ds
from backtests import htf_pullback_study as s
from backtests import htf_pullback_study_api as api
from backtests.htf_pullback_fixtures import uptrend_pullback_with_trigger
from backtests.models import HtfPullbackStudy
from backtests.strategy_lab import SealedWindowError
from research.market_data import config as cfg
from research.market_data import tim_htf_fixture_writer as writer
from research.market_data import tim_session_calendar as CAL

User = get_user_model()


def _ts(iso: str) -> dt.datetime:
    # Naive UTC wall-clock, matching the admitted canonical-parquet TIMESTAMP convention
    # (see tests/test_tim_xauusd_enablement.py._make_parquet).
    return dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S")


def _write_parquet(path: Path, candles: list[dict], *, numeric_sql: str = "DECIMAL(38,18)") -> None:
    """Write candles as an admitted-style OHLC parquet via DuckDB (the repo's Parquet writer).

    Schema mirrors the canonical admitted release: event_start_utc / event_end_utc TIMESTAMP,
    OHLC ``numeric_sql`` (DECIMAL(38,18) by default; pass DOUBLE for the float path),
    tick_volume BIGINT, quality_flags UINTEGER.
    """
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            "CREATE TABLE c ("
            "event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, "
            f'"open" {numeric_sql} NOT NULL, high {numeric_sql} NOT NULL, '
            f'low {numeric_sql} NOT NULL, "close" {numeric_sql} NOT NULL, '
            "tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)"
        )
        rows = [
            (
                _ts(c["open_time"]), _ts(c["close_time"]),
                Decimal(str(c["open"])), Decimal(str(c["high"])),
                Decimal(str(c["low"])), Decimal(str(c["close"])),
                10 + i % 7, 0,
            )
            for i, c in enumerate(candles)
        ]
        con.executemany("INSERT INTO c VALUES (?,?,?,?,?,?,?,?)", rows)
        con.execute(
            "COPY (SELECT * FROM c ORDER BY event_start_utc) TO '%s' (FORMAT PARQUET)" % str(path)
        )
    finally:
        con.close()


def _write_release(
    root: Path,
    name: str,
    *,
    symbol: str,
    timeframe: str,
    candles: list[dict],
    access: str = "read_only",
    corrupt_digest: bool = False,
    numeric_sql: str = "DECIMAL(38,18)",
) -> str:
    rel_dir = root / "admitted" / name
    rel_dir.mkdir(parents=True, exist_ok=True)
    pq_path = rel_dir / "bars.parquet"
    _write_parquet(pq_path, candles, numeric_sql=numeric_sql)
    sha = hashlib.sha256(pq_path.read_bytes()).hexdigest()
    if corrupt_digest:
        sha = "0" * 64
    manifest = {
        "schema_id": "guvfx.nas_admission.v1",
        "access": access,
        "canonical_symbol": symbol,
        "timeframe": timeframe,
        "canonical_parquet": {"relative_path": "bars.parquet", "sha256": sha},
    }
    (rel_dir / "admission_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return name


def _write_pinstore(path: Path, calendar: dict, *, status: str = "approved") -> None:
    dg = CAL.calendar_digest(calendar)
    store = {
        "schema_version": "1.0",
        "calendars": [
            {
                "calendar_id": calendar["calendar_id"],
                "calendar_digest": dg,
                "status": status,
                "calendar": calendar,
            }
        ],
    }
    path.write_text(json.dumps(store), encoding="utf-8")


def _all_complete(candles: list[dict]) -> list[dict]:
    """Admitted history is all-complete; mirror that for an equivalence bundle."""
    return [dict(c, complete=True) for c in candles]


class HtfPullbackDatasetTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="ds-owner", email="ds-owner@localhost.test", password="x"
        )
        cls.other = User.objects.create_user(
            username="ds-other", email="ds-other@localhost.test", password="x"
        )
        # The gold calendar the FROZEN spec pins; wrapped as an approved out-of-band pin.
        cls.gold = s.load_gold_calendar(s.GOLD_CALENDAR_ID)

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-ds-root-"))
        self.pinstore = self.root / "approved.pinstore.json"
        _write_pinstore(self.pinstore, self.gold)
        # A realistic all-complete historical bundle (same geometry as the shipped fixture).
        b = uptrend_pullback_with_trigger()
        self.bundle = {
            "symbol": b["symbol"],
            "D": _all_complete(b["D"]),
            "H4": _all_complete(b["H4"]),
            "M15": _all_complete(b["M15"]),
        }
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _seed_releases(self, **over) -> dict:
        defaults = {
            "D": {"name": "xau-d1", "symbol": "XAUUSD", "timeframe": "D1", "candles": self.bundle["D"]},
            "H4": {"name": "xau-h4", "symbol": "XAUUSD", "timeframe": "H4", "candles": self.bundle["H4"]},
            "M15": {"name": "xau-m15", "symbol": "XAUUSD", "timeframe": "M15", "candles": self.bundle["M15"]},
        }
        out = {}
        for slot, kw in defaults.items():
            kw = {**kw, **over.get(slot, {})}  # override wins (symbol/timeframe/access/corrupt_digest)
            name = kw.pop("name")
            out[slot] = _write_release(self.root, name, **kw)
        return out

    def _env(self) -> dict:
        return {cfg.ENV_DATA_ROOT: str(self.root)}

    # ---- happy path ----------------------------------------------------
    def test_run_persists_and_matches_inline(self):
        ref = self._seed_releases()
        inline = api.submit_study(
            self.user, spec=s.HtfPullbackSpec(), bundle=self.bundle,
            idempotency_key="inline", calendar=self.gold,
        )
        study, prov = ds.submit_study_from_dataset(
            self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
            idempotency_key="dataset", environ=self._env(),
        )
        # Same candles + same calendar -> byte-identical bundle -> identical result.
        self.assertEqual(study.input_digest, inline.input_digest)
        self.assertEqual(study.result_digest, inline.result_digest)
        self.assertEqual(study.verdict, s.VERDICT_INSUFFICIENT)
        self.assertEqual(study.owner_id, self.user.id)
        self.assertEqual(study.calendar_id, s.GOLD_CALENDAR_ID)
        # Provenance is value-blind (ids/digests/counts only — no prices).
        self.assertEqual(prov["releases"], {"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"})
        self.assertEqual(set(prov["candles"]), {"D", "H4", "M15"})
        blob = json.dumps(prov)
        for c in self.bundle["H4"]:
            self.assertNotIn(str(c["open"]), blob)

    def test_reproduce_matches(self):
        ref = self._seed_releases()
        study, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
            idempotency_key="repro", environ=self._env(),
        )
        self.assertEqual(api.reproduce(study).result_digest, study.result_digest)

    def test_idempotent_same_reference(self):
        ref = self._seed_releases()
        a, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
            idempotency_key="k", environ=self._env(),
        )
        b, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
            idempotency_key="k", environ=self._env(),
        )
        self.assertEqual(a.pk, b.pk)
        self.assertEqual(HtfPullbackStudy.objects.filter(owner=self.user).count(), 1)

    def test_decimal_and_float_ohlc_both_read(self):
        # A DOUBLE (float) OHLC release reads identically to the DECIMAL(38,18) default,
        # exercising both numeric branches of _num. _write_release(exist_ok) overwrites D.
        self._seed_releases()
        _write_release(
            self.root, "xau-d1", symbol="XAUUSD", timeframe="D1",
            candles=self.bundle["D"], numeric_sql="DOUBLE",
        )
        study, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
            calendar_pinstore_path=self.pinstore, idempotency_key="mixed", environ=self._env(),
        )
        self.assertEqual(study.verdict, s.VERDICT_INSUFFICIENT)

    # ---- fail-closed: auth / idempotency ------------------------------
    def test_unauthenticated_refused(self):
        from django.contrib.auth.models import AnonymousUser
        ref = self._seed_releases()
        with self.assertRaises(PermissionDenied):
            ds.submit_study_from_dataset(
                AnonymousUser(), dataset_ref=ref, calendar_pinstore_path=self.pinstore,
                idempotency_key="k", environ=self._env(),
            )

    # ---- fail-closed: data root ---------------------------------------
    def test_data_root_unset_refused(self):
        ref = self._seed_releases()
        with self.assertRaises(cfg.DataRootError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
                idempotency_key="k", environ={},
            )

    def test_data_root_inside_repo_refused(self):
        ref = self._seed_releases()
        with self.assertRaises(cfg.DataRootError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
                idempotency_key="k", environ={cfg.ENV_DATA_ROOT: str(cfg.REPO_ROOT)},
            )

    # ---- fail-closed: dataset reference -------------------------------
    def test_missing_timeframe_release_refused(self):
        self._seed_releases()
        shutil.rmtree(self.root / "admitted" / "xau-m15")
        with self.assertRaises(ds.DatasetUnavailable):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    def test_wrong_symbol_refused(self):
        self._seed_releases(D={"symbol": "EURUSD"})  # D release labelled EURUSD
        with self.assertRaises(ds.DatasetIntegrityError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    def test_wrong_timeframe_refused(self):
        self._seed_releases(H4={"timeframe": "M5"})
        with self.assertRaises(ds.DatasetIntegrityError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    def test_access_not_read_only_refused(self):
        self._seed_releases(D={"access": "read_write"})
        with self.assertRaises(ds.DatasetIntegrityError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    def test_digest_mismatch_refused(self):
        self._seed_releases(M15={"corrupt_digest": True})
        with self.assertRaises(ds.DatasetIntegrityError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "xau-d1", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    def test_path_traversal_refused(self):
        self._seed_releases()
        with self.assertRaises(ds.DatasetUnavailable):
            ds.submit_study_from_dataset(
                self.user, dataset_ref={"D": "../../etc", "H4": "xau-h4", "M15": "xau-m15"},
                calendar_pinstore_path=self.pinstore, idempotency_key="k", environ=self._env(),
            )

    # ---- fail-closed: calendar ----------------------------------------
    def test_calendar_not_approved_refused(self):
        ref = self._seed_releases()
        # A pin store that approves a DIFFERENT calendar id -> the spec's gold pin is absent.
        other_cal = dict(self.gold, calendar_id="is6_xauusd_std_scoped_20261124_v1")
        bad_store = self.root / "bad.pinstore.json"
        _write_pinstore(bad_store, other_cal)
        with self.assertRaises(ds.DatasetNotApproved):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=ref, calendar_pinstore_path=bad_store,
                idempotency_key="k", environ=self._env(),
            )

    def test_calendar_pinstore_missing_refused(self):
        ref = self._seed_releases()
        with self.assertRaises(ds.DatasetNotApproved):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=ref, calendar_pinstore_path=self.root / "nope.json",
                idempotency_key="k", environ=self._env(),
            )

    # ---- fail-closed: sealed window -----------------------------------
    def test_sealed_window_refused(self):
        ref = self._seed_releases()
        sealed_spec = s.HtfPullbackSpec(date_from="2026-12-01", date_to="2026-12-10")
        with self.assertRaises(SealedWindowError):
            ds.submit_study_from_dataset(
                self.user, dataset_ref=ref, calendar_pinstore_path=self.pinstore,
                idempotency_key="k", spec=sealed_spec, environ=self._env(),
            )

    # ---- management command -------------------------------------------
    def test_management_command_runs(self):
        self._seed_releases()
        # The command resolves the live GUVFX_DATA_ROOT; point it at the temp root.
        prev = os.environ.get(cfg.ENV_DATA_ROOT)
        os.environ[cfg.ENV_DATA_ROOT] = str(self.root)
        try:
            out = io.StringIO()
            call_command(
                "run_htf_pullback_from_dataset",
                "--owner", self.user.email,
                "--idempotency-key", "cmd-run",
                "--dataset-d", "xau-d1",
                "--dataset-h4", "xau-h4",
                "--dataset-m15", "xau-m15",
                "--calendar-pinstore", str(self.pinstore),
                stdout=out,
            )
        finally:
            if prev is None:
                os.environ.pop(cfg.ENV_DATA_ROOT, None)
            else:
                os.environ[cfg.ENV_DATA_ROOT] = prev
        text = out.getvalue()
        self.assertIn("insufficient_evidence", text)
        study = HtfPullbackStudy.objects.get(owner=self.user, idempotency_key="cmd-run")
        self.assertIn(study.result_digest, text)
        # Value-blind: no raw price appears in operator output.
        for c in self.bundle["H4"]:
            self.assertNotIn(str(c["high"]), text)


class HtfPullbackFixtureWriterRoundTripTests(TestCase):
    """The deterministic offline writer (ADR-0147) stages admitted releases the GOVERNED reader
    reproduces the inline study from, once the (writer-staged) calendar pin is admitted. This is the
    Django half of the writer's proof; the pure writer validations live in
    ``tests/test_tim_htf_fixture_writer.py``. Review-only: the writer signs nothing, publishes
    nothing, and the pin it emits is a CANDIDATE — the APPROVED pin here is the admission step the
    test performs to prove reproduction."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="fw-owner", email="fw-owner@localhost.test", password="x"
        )
        cls.gold = s.load_gold_calendar(s.GOLD_CALENDAR_ID)

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="guvfx-fw-root-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        # Native XAUUSD fixture staged by the writer (all-complete, in the default window).
        self.fixture = writer.native_xauusd_study_fixture()
        self.candles_by_tf = {k: self.fixture[k] for k in ("D", "H4", "M15")}

    def _env(self) -> dict:
        return {cfg.ENV_DATA_ROOT: str(self.root)}

    def test_writer_releases_reproduce_the_inline_study(self):
        out = writer.write_fixture_release_set(
            self.root, calendar=self.gold, candles_by_tf=self.candles_by_tf, symbol="XAUUSD"
        )
        # Admission step (out of the writer's scope): approve the writer's candidate calendar pin.
        pinstore = self.root / "approved.pinstore.json"
        _write_pinstore(pinstore, self.gold)

        inline = api.submit_study(
            self.user, spec=s.HtfPullbackSpec(), bundle=self.fixture,
            idempotency_key="fw-inline", calendar=self.gold,
        )
        study, prov = ds.submit_study_from_dataset(
            self.user, dataset_ref=out["dataset_ref"], calendar_pinstore_path=pinstore,
            idempotency_key="fw-dataset", environ=self._env(),
        )
        # Same candles + same calendar, read back through the governed reader -> identical study.
        self.assertEqual(study.input_digest, inline.input_digest)
        self.assertEqual(study.result_digest, inline.result_digest)
        self.assertEqual(study.verdict, s.VERDICT_INSUFFICIENT)
        self.assertEqual(study.calendar_id, s.GOLD_CALENDAR_ID)
        self.assertEqual(study.calendar_digest, out["calendar_digest"])
        self.assertEqual(study.owner_id, self.user.id)
        # The reader consumed exactly the writer's dataset_ref.
        self.assertEqual(prov["releases"], out["dataset_ref"])
        # Value-blind end to end: no raw price in provenance.
        blob = json.dumps(prov)
        for c in self.candles_by_tf["H4"]:
            self.assertNotIn(str(c["open"]), blob)

    def test_writer_releases_reproduce_each_other(self):
        # Determinism across the full governed path: two independently staged release sets yield
        # the same study (same content -> same input_digest / result_digest).
        out1 = writer.write_fixture_release_set(
            self.root, calendar=self.gold, candles_by_tf=self.candles_by_tf
        )
        root2 = Path(tempfile.mkdtemp(prefix="guvfx-fw-root2-"))
        self.addCleanup(shutil.rmtree, root2, ignore_errors=True)
        out2 = writer.write_fixture_release_set(
            root2, calendar=self.gold, candles_by_tf=self.candles_by_tf
        )
        pin = self.root / "p.json"
        _write_pinstore(pin, self.gold)
        a, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=out1["dataset_ref"], calendar_pinstore_path=pin,
            idempotency_key="fw-det-a", environ={cfg.ENV_DATA_ROOT: str(self.root)},
        )
        b, _ = ds.submit_study_from_dataset(
            self.user, dataset_ref=out2["dataset_ref"], calendar_pinstore_path=pin,
            idempotency_key="fw-det-b", environ={cfg.ENV_DATA_ROOT: str(root2)},
        )
        self.assertEqual(a.input_digest, b.input_digest)
        self.assertEqual(a.result_digest, b.result_digest)

    def test_native_prepared_candles_reproduce_the_inline_study(self):
        # Part 29 native-candle data path: native SOURCE rows (open_time + OHLC, NO close_time) ->
        # prepare_native_candles -> the EXISTING release workflow -> governed reader -> the SAME
        # study as an inline submit of the fixture (byte-identical input + result digests).
        native = {
            slot: [{"open_time": c["open_time"], "open": c["open"], "high": c["high"],
                    "low": c["low"], "close": c["close"]} for c in self.fixture[slot]]
            for slot in ("D", "H4", "M15")
        }
        prepared = writer.prepare_native_candles(native)
        out = writer.write_fixture_release_set(
            self.root, calendar=self.gold, candles_by_tf=prepared, symbol="XAUUSD"
        )
        pinstore = self.root / "approved.pinstore.json"
        _write_pinstore(pinstore, self.gold)
        inline = api.submit_study(
            self.user, spec=s.HtfPullbackSpec(), bundle=self.fixture,
            idempotency_key="np-inline", calendar=self.gold,
        )
        study, _prov = ds.submit_study_from_dataset(
            self.user, dataset_ref=out["dataset_ref"], calendar_pinstore_path=pinstore,
            idempotency_key="np-dataset", environ=self._env(),
        )
        self.assertEqual(study.input_digest, inline.input_digest)
        self.assertEqual(study.result_digest, inline.result_digest)
