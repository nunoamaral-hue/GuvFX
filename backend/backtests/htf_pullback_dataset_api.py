"""Approved-dataset-reference run path for the HTF-pullback study (GuvFX-TIM, ADR-0146).

This is the governed-runner entry point the fixture-only Strategy Lab UI deliberately
does NOT provide: given a reference to an APPROVED XAUUSD candle dataset and an APPROVED
out-of-band calendar pin store, it runs the SAME frozen deterministic study
(:func:`backtests.htf_pullback_study.evaluate_study`, via the owner-scoped
:func:`backtests.htf_pullback_study_api.submit_study`) over real history and persists the
same immutable, owner-scoped :class:`~backtests.models.HtfPullbackStudy` record.

It changes NOTHING in the evaluator, the Strategy Lab queue, or the fixture path. It only
adds a fail-closed adapter: approved dataset reference -> candle bundle, and approved pin
store -> calendar, both pinned to the study's FROZEN spec.

Governance (ADR-0146; additive; DARK):
  * Data root is resolved fail-closed via :func:`research.market_data.config.resolve_real_data_root`
    (no default, no repository fallback; refuses an unset / blank / relative / in-repo root).
  * Every referenced path is resolved UNDER the validated root and refused if it escapes.
  * The canonical parquet of each referenced admitted release is digest-verified (TOCTOU-safe:
    the bytes are hashed and parsed from the same in-memory copy).
  * The calendar is taken ONLY from the approved pin store (digest-verified by the store) and
    MUST match the study's frozen ``spec.calendar_id`` — the release cannot supply its own
    calendar.
  * The sealed EURUSD forward window, owner-scoping, idempotency, size bound and immutability
    are all inherited unchanged from :func:`submit_study`.
  * Value-blind: errors and the optional provenance carry ids / digests / counts only — never
    prices.

NOTE (data dependency, not a code gap): no approved XAUUSD D1/H4/M15 candle release and no
approved ``is6_xauusd_std_v1`` gold-calendar pin exist in the research environment yet, so the
real path FAILS CLOSED today. This module is proven on fixtures (a synthetic approved dataset
in a temporary data root). See ``docs/TIM_HTF_PULLBACK_GOLD_HISTORY_REQUIREMENTS.md``.
"""
from __future__ import annotations

import datetime as dt
import hashlib
from decimal import Decimal
from pathlib import Path
from typing import Any

from research.market_data import config as _cfg
from research.market_data import tim_calendar_pin_store as _pin

from backtests import htf_pullback_study as _s
from backtests.htf_pullback_study_api import MAX_CANDLES, submit_study

# Admitted-release conventions (the on-disk ``guvfx.nas_admission.v1`` admission manifest the
# NAS admission step writes). The HTF study needs three single-timeframe releases composed into
# one {D, H4, M15} bundle; MT5 timeframe labels are used (the admitted EURUSD M1 release uses
# the same ``timeframe`` field with value ``"M1"``).
ADMISSION_MANIFEST_NAME = "admission_manifest.json"
EXPECT_ACCESS = "read_only"
# bundle slot -> required admitted ``timeframe`` label
TF_LABELS = {"D": "D1", "H4": "H4", "M15": "M15"}
_OHLC = ("open", "high", "low", "close")
_T_OPEN = "event_start_utc"
_T_CLOSE = "event_end_utc"


class DatasetError(RuntimeError):
    """Base: an approved dataset reference could not be resolved/trusted. Fail-closed."""


class DatasetUnavailable(DatasetError):
    """A referenced release / manifest / parquet is missing, out of bounds, or too large."""


class DatasetIntegrityError(DatasetError):
    """A referenced release failed verification (digest / schema / symbol / timeframe / time)."""


class DatasetNotApproved(DatasetError):
    """The study's pinned calendar is not an approved pin in the supplied pin store."""


# ---------------------------------------------------------------------------
# Path containment + low-level readers.
# ---------------------------------------------------------------------------
def _resolve_under(root: Path, *parts: str) -> Path:
    """Resolve ``root/parts`` and refuse any path that escapes ``root`` (traversal guard)."""
    base = root.resolve()
    target = base.joinpath(*parts).resolve()
    if target != base and base not in target.parents:
        raise DatasetUnavailable("resolved path escapes the data root")
    return target


def _ts_to_iso_z(value: Any) -> str:
    """Canonical UTC 'Z', second-precision ISO for a parquet timestamp cell."""
    if not isinstance(value, dt.datetime):
        raise DatasetIntegrityError("time column is not a timestamp")
    d = value
    if d.tzinfo is not None:
        d = d.astimezone(dt.timezone.utc).replace(tzinfo=None)
    # Second precision; the study core rejects a non-minute-aligned instant downstream.
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def _num(value: Any) -> float:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (int, float)):
        return float(value)
    raise DatasetIntegrityError("OHLC column is not numeric")


def _read_admitted_ohlc(release_dir: Path, *, symbol: str, timeframe: str) -> list[dict]:
    """Read + verify ONE admitted single-timeframe OHLC release into candle dicts.

    Fail-closed on a missing manifest/parquet, a symbol/timeframe/access mismatch, a canonical
    parquet digest mismatch, or a non-OHLC schema. The parquet is hashed and parsed from the
    SAME in-memory bytes (no re-read between check and use).
    """
    # Local imports: these are only needed on the dataset path, not for the fixture study.
    # DuckDB is the repository's Parquet tool (research venv / market-data CI; pinned in
    # requirements-research.txt and backend/requirements.txt) — no pyarrow dependency.
    import json  # noqa: WPS433
    import os  # noqa: WPS433
    import tempfile  # noqa: WPS433

    import duckdb  # noqa: WPS433

    manifest_path = _resolve_under(release_dir, ADMISSION_MANIFEST_NAME)
    if not manifest_path.is_file():
        raise DatasetUnavailable(f"admitted release missing {ADMISSION_MANIFEST_NAME}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - value-blind: do not echo file bytes
        raise DatasetIntegrityError("admission manifest is not valid JSON") from None
    if not isinstance(manifest, dict):
        raise DatasetIntegrityError("admission manifest must be an object")

    if manifest.get("canonical_symbol") != symbol:
        raise DatasetIntegrityError("admitted release symbol does not match the study symbol")
    if manifest.get("timeframe") != timeframe:
        raise DatasetIntegrityError(
            f"admitted release timeframe does not match (need {timeframe!r})"
        )
    if manifest.get("access") != EXPECT_ACCESS:
        raise DatasetIntegrityError("admitted release access is not read_only")

    cp = manifest.get("canonical_parquet")
    if not isinstance(cp, dict) or not cp.get("relative_path") or not cp.get("sha256"):
        raise DatasetIntegrityError("admission manifest lacks a canonical_parquet{relative_path,sha256}")

    parquet_path = _resolve_under(release_dir, str(cp["relative_path"]))
    if not parquet_path.is_file():
        raise DatasetUnavailable("admitted canonical parquet is missing")

    data = parquet_path.read_bytes()
    if hashlib.sha256(data).hexdigest() != str(cp["sha256"]):
        raise DatasetIntegrityError("canonical parquet digest does not match the manifest")

    # Parse the VERIFIED bytes via DuckDB from a private temp file we write with exactly
    # those bytes (never the caller's path again) — the same TOCTOU-safe pattern as
    # research.market_data.tim_forward_evaluator._load_bars_from_bytes, so the parsed
    # candles derive from the digest-pinned bytes.
    fd, tmp = tempfile.mkstemp(suffix=".parquet")
    con = None
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        con = duckdb.connect(":memory:")
        try:
            described = con.execute("SELECT * FROM read_parquet(?) LIMIT 0", [tmp]).description
        except Exception:  # noqa: BLE001 - value-blind: never echo file bytes
            raise DatasetIntegrityError("admitted canonical parquet is not readable") from None
        names = {str(d[0]) for d in (described or [])}
        required = {_T_OPEN, _T_CLOSE, *_OHLC}
        if not required.issubset(names):
            raise DatasetIntegrityError("parquet is not an OHLC candle table")
        try:
            (count,) = con.execute("SELECT COUNT(*) FROM read_parquet(?)", [tmp]).fetchone()
        except Exception:  # noqa: BLE001 - value-blind: never echo file bytes
            raise DatasetIntegrityError("admitted canonical parquet is not readable") from None
        if count > MAX_CANDLES:
            raise DatasetUnavailable("admitted release exceeds the candle bound")
        try:
            rows = con.execute(
                'SELECT event_start_utc, event_end_utc, "open", high, low, "close" '
                "FROM read_parquet(?) ORDER BY event_start_utc",
                [tmp],
            ).fetchall()
        except Exception:  # noqa: BLE001 - value-blind
            raise DatasetIntegrityError("admitted canonical parquet is not readable") from None
    finally:
        if con is not None:
            con.close()
        try:
            os.unlink(tmp)
        except OSError:
            pass

    candles: list[dict] = []
    for start_v, end_v, o_v, h_v, low_v, c_v in rows:
        candles.append(
            {
                "open_time": _ts_to_iso_z(start_v),
                "close_time": _ts_to_iso_z(end_v),
                "open": _num(o_v),
                "high": _num(h_v),
                "low": _num(low_v),
                "close": _num(c_v),
                # Admitted bars are closed/complete by construction (admission requires it).
                "complete": True,
            }
        )
    return candles


# ---------------------------------------------------------------------------
# Approved-reference resolvers.
# ---------------------------------------------------------------------------
def load_approved_bundle(root: Path, dataset_ref: dict, *, symbol: str) -> dict:
    """Compose a {symbol, D, H4, M15} bundle from three approved admitted releases.

    ``dataset_ref`` maps each bundle slot to an admitted release directory NAME under
    ``<root>/admitted/`` — e.g. ``{"D": "...-xauusd-d1-...", "H4": "...", "M15": "..."}``.
    Every slot is required; the combined candle count is bounded by ``MAX_CANDLES``.
    """
    if not isinstance(dataset_ref, dict):
        raise DatasetUnavailable("dataset_ref must be an object")
    bundle: dict = {"symbol": symbol}
    total = 0
    for slot, timeframe in TF_LABELS.items():
        name = dataset_ref.get(slot)
        if not isinstance(name, str) or not name.strip():
            raise DatasetUnavailable(f"dataset_ref is missing the {slot!r} release")
        release_dir = _resolve_under(root, "admitted", name)
        if not release_dir.is_dir():
            raise DatasetUnavailable(f"admitted release not found for {slot!r}")
        candles = _read_admitted_ohlc(release_dir, symbol=symbol, timeframe=timeframe)
        total += len(candles)
        if total > MAX_CANDLES:
            raise DatasetUnavailable("dataset exceeds the candle bound")
        bundle[slot] = candles
    return bundle


def load_approved_calendar(pinstore_path: Path, calendar_id: str) -> dict:
    """Return the approved calendar dict for ``calendar_id`` from an out-of-band pin store.

    The pin store (:mod:`research.market_data.tim_calendar_pin_store`) fail-closed verifies each
    entry's digest and id on load. An unapproved / absent calendar id is refused.
    """
    try:
        store = _pin.load(str(pinstore_path))
    except FileNotFoundError:
        raise DatasetNotApproved("approved calendar pin store not found") from None
    except _pin.CalendarPinError as exc:
        raise DatasetNotApproved(f"calendar pin store rejected: {exc}") from None
    entry = store.approved(calendar_id)
    if entry is None:
        raise DatasetNotApproved(
            f"calendar {calendar_id!r} is not an approved pin in the supplied store"
        )
    return entry["calendar"]


# ---------------------------------------------------------------------------
# Governed-runner entry point.
# ---------------------------------------------------------------------------
def submit_study_from_dataset(
    user,
    *,
    dataset_ref: dict,
    calendar_pinstore_path,
    idempotency_key: str,
    spec=None,
    environ: dict | None = None,
) -> tuple:
    """Run the frozen HTF study over an APPROVED dataset reference and persist it.

    Returns ``(study, provenance)`` where ``provenance`` is a value-blind dict (release names,
    calendar id/digest, counts) safe to log. Reuses :func:`submit_study` unchanged, so owner
    auth, the sealed-window barrier, idempotency, the size bound and immutability all apply.
    """
    # Fail-closed data-root resolution (no default, no repo fallback).
    root = _cfg.resolve_real_data_root(environ).path

    spec_obj = spec if isinstance(spec, _s.HtfPullbackSpec) else _s.HtfPullbackSpec()
    # The release cannot supply its own calendar: it is pinned to the study's frozen spec.
    calendar = load_approved_calendar(Path(calendar_pinstore_path), spec_obj.calendar_id)
    bundle = load_approved_bundle(root, dataset_ref, symbol=spec_obj.symbol)

    study = submit_study(
        user,
        spec=spec_obj,
        bundle=bundle,
        idempotency_key=idempotency_key,
        calendar=calendar,
    )
    provenance = {
        "releases": {slot: dataset_ref.get(slot) for slot in TF_LABELS},
        "candles": {slot: len(bundle.get(slot, [])) for slot in TF_LABELS},
        "calendar_id": study.calendar_id,
        "calendar_digest": study.calendar_digest,
        "symbol": study.symbol,
    }
    return study, provenance
