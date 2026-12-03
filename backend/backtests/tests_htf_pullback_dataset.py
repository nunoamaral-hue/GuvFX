"""Fixture tests for the approved-dataset-reference HTF run path (GuvFX-TIM, ADR-0146).

No real market data: a SYNTHETIC approved dataset (three admitted OHLC parquet releases + an
approved calendar pin) is built in a temporary, repo-external data root. The tests prove the
governed path runs end-to-end and persists the same immutable study as the inline fixture path,
and that every trust boundary fails closed.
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

import pyarrow as pa
import pyarrow.parquet as pq

from backtests import htf_pullback_dataset_api as ds
from backtests import htf_pullback_study as s
from backtests import htf_pullback_study_api as api
from backtests.htf_pullback_fixtures import uptrend_pullback_with_trigger
from backtests.models import HtfPullbackStudy
from backtests.strategy_lab import SealedWindowError
from research.market_data import config as cfg
from research.market_data import tim_session_calendar as CAL

User = get_user_model()

_DEC18 = Decimal("1E-18")


def _ts(iso: str) -> dt.datetime:
    return dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)


def _write_parquet(path: Path, candles: list[dict], *, ohlc_cols=("open", "high", "low", "close")) -> None:
    """Write candles as an admitted-style OHLC parquet (timestamp times, decimal128 OHLC)."""
    fields = [
        pa.field("event_start_utc", pa.timestamp("us", tz="UTC")),
        pa.field("event_end_utc", pa.timestamp("us", tz="UTC")),
    ]
    for col in ohlc_cols:
        fields.append(pa.field(col, pa.decimal128(38, 18)))
    arrays = [
        pa.array([_ts(c["open_time"]) for c in candles], pa.timestamp("us", tz="UTC")),
        pa.array([_ts(c["close_time"]) for c in candles], pa.timestamp("us", tz="UTC")),
    ]
    key_for = dict(zip(ohlc_cols, ("open", "high", "low", "close")))
    for col in ohlc_cols:
        arrays.append(
            pa.array([Decimal(str(c[key_for[col]])).quantize(_DEC18) for c in candles], pa.decimal128(38, 18))
        )
    pq.write_table(pa.table(arrays, schema=pa.schema(fields)), str(path))


def _write_release(
    root: Path,
    name: str,
    *,
    symbol: str,
    timeframe: str,
    candles: list[dict],
    access: str = "read_only",
    corrupt_digest: bool = False,
    ohlc_cols=("open", "high", "low", "close"),
) -> str:
    rel_dir = root / "admitted" / name
    rel_dir.mkdir(parents=True, exist_ok=True)
    pq_path = rel_dir / "bars.parquet"
    _write_parquet(pq_path, candles, ohlc_cols=ohlc_cols)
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
        # float64 OHLC release reads identically to the decimal128 default.
        self._seed_releases()
        # Re-seed D as float64 to exercise the non-decimal branch of _num.
        shutil.rmtree(self.root / "admitted" / "xau-d1")
        rel_dir = self.root / "admitted" / "xau-d1"
        rel_dir.mkdir(parents=True)
        pqp = rel_dir / "bars.parquet"
        fields = [
            pa.field("event_start_utc", pa.timestamp("us", tz="UTC")),
            pa.field("event_end_utc", pa.timestamp("us", tz="UTC")),
            pa.field("open", pa.float64()), pa.field("high", pa.float64()),
            pa.field("low", pa.float64()), pa.field("close", pa.float64()),
        ]
        cd = self.bundle["D"]
        arrs = [
            pa.array([_ts(c["open_time"]) for c in cd], pa.timestamp("us", tz="UTC")),
            pa.array([_ts(c["close_time"]) for c in cd], pa.timestamp("us", tz="UTC")),
            pa.array([float(c["open"]) for c in cd], pa.float64()),
            pa.array([float(c["high"]) for c in cd], pa.float64()),
            pa.array([float(c["low"]) for c in cd], pa.float64()),
            pa.array([float(c["close"]) for c in cd], pa.float64()),
        ]
        pq.write_table(pa.table(arrs, schema=pa.schema(fields)), str(pqp))
        sha = hashlib.sha256(pqp.read_bytes()).hexdigest()
        (rel_dir / "admission_manifest.json").write_text(json.dumps({
            "schema_id": "guvfx.nas_admission.v1", "access": "read_only",
            "canonical_symbol": "XAUUSD", "timeframe": "D1",
            "canonical_parquet": {"relative_path": "bars.parquet", "sha256": sha},
        }), encoding="utf-8")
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
