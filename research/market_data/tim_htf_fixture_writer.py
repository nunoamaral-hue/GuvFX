"""Deterministic offline writer for native XAUUSD D1/H4/M15 study fixtures (GuvFX-TIM, ADR-0147).

Stages UNSIGNED, admitted-style single-timeframe releases into an isolated, caller-supplied test
directory so the governed reader
(:func:`backtests.htf_pullback_dataset_api.load_approved_bundle`) can reproduce the SAME frozen
HTF-pullback study from them once they are admitted through the fixture workflow. It REUSES the
existing contracts rather than inventing new ones:

  * the on-disk ``guvfx.nas_admission.v1`` admission manifest + the admitted DuckDB OHLC parquet
    schema (``event_start_utc``/``event_end_utc`` TIMESTAMP, OHLC ``DECIMAL(38,18)``,
    ``tick_volume`` BIGINT, ``quality_flags`` UINTEGER) that the reader already consumes;
  * the pinned session-calendar contract (:mod:`research.market_data.tim_session_calendar`) for
    session membership and the calendar digest;
  * the approved-instrument registry (:mod:`research.market_data.tim_instrument_registry`) for the
    canonical symbol;
  * the deterministic digest primitives (:func:`research.market_data.contracts.canonical_json_bytes`
    / :func:`~research.market_data.contracts.sha256_hex`) the operational signer binds.

Scope boundaries (packet Part 28, Task 2 — review-only, additive, DARK):
  * writes ONLY under :func:`research.market_data.config.synthetic_data_root` (absolute,
    repo-external, never the environment, never the repo);
  * produces, per timeframe, the flat admitted release the reader consumes AND an UNSIGNED
    signing-inputs document (per-release ``manifest_digest`` + the file/calendar bindings and a
    CANDIDATE — not approved — calendar pin) that the existing human-gated signing and admission
    workflow consumes;
  * it NEVER produces a signature (synthetic or operational), an admission receipt, or a NAS
    publication, and it never advances a lifecycle status — those stay human/PM-gated and outside
    this module;
  * value-blind: every emitted manifest/evidence record carries ids, digests, timeframe labels and
    counts only, never a raw price.

The six validations the admission workflow requires: canonical symbol, timeframe (label + bar
duration), session alignment (timeframe-grid + session membership), calendar digest, coverage, and
file hashes. The first five are enforced for EVERY timeframe BEFORE any byte is written, so a
validation failure on any slot raises :class:`FixtureWriterError` and leaves no admitted release
behind; the sixth (file hash) necessarily binds the bytes once written. This is validation
atomicity, not I/O atomicity — it does not guard a mid-write OS error (bounded by the isolated,
repo-external root and the governed reader's requirement that all three slots be present).
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
from pathlib import Path

from . import config as _cfg
from . import contracts as _c
from . import tim_instrument_registry as _reg
from . import tim_session_calendar as _cal

# Admitted-release conventions — identical to the reader's and to the admitted schema used in
# ``tests/test_tim_xauusd_enablement.py`` and ``backtests/tests_htf_pullback_dataset.py``.
NAS_ADMISSION_SCHEMA_ID = "guvfx.nas_admission.v1"
ADMISSION_MANIFEST_NAME = "admission_manifest.json"
ADMITTED_PARQUET_NAME = "bars.parquet"
ACCESS_READ_ONLY = "read_only"
SIGNING_INPUTS_NAME = "signing_inputs.unsigned.json"

# Bundle slot -> admitted ``timeframe`` label and bar duration in minutes. Mirrors
# ``htf_pullback_dataset_api.TF_LABELS`` (the reader's slot->label map) plus the native grid.
TF_LABELS = {"D": "D1", "H4": "H4", "M15": "M15"}
TF_MINUTES = {"D": 1440, "H4": 240, "M15": 15}
_OHLC = ("open", "high", "low", "close")


class FixtureWriterError(RuntimeError):
    """A fixture release failed validation. Fail-closed: raised before any slot is written (every
    slot is validated first), so a validation failure leaves no admitted release on disk."""


# ---------------------------------------------------------------------------
# Time helpers (canonical UTC 'Z', minute-aligned — same convention as the study core).
# ---------------------------------------------------------------------------
def _epoch_min(iso: str) -> int:
    if not (isinstance(iso, str) and iso.endswith("Z") and len(iso) >= 20):
        raise FixtureWriterError("timestamp must be canonical UTC 'Z': %r" % (iso,))
    try:
        d = _dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=_dt.timezone.utc)
    except Exception:
        raise FixtureWriterError("unparseable UTC instant: %r" % (iso,)) from None
    if d.second != 0:
        raise FixtureWriterError("timestamp must be minute-aligned: %r" % (iso,))
    return int(d.timestamp()) // 60


def _naive_utc(iso: str) -> _dt.datetime:
    """Naive UTC wall-clock datetime, matching the admitted canonical-parquet TIMESTAMP convention."""
    return _dt.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S")


def _iso_from_min(epoch_min: int) -> str:
    """Canonical UTC 'Z', minute-aligned ISO for an epoch-minutes instant (inverse of _epoch_min)."""
    d = _dt.datetime.fromtimestamp(epoch_min * 60, tz=_dt.timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Validation (the six admission checks) — pure, run before any write.
# ---------------------------------------------------------------------------
def _validate_symbol(symbol: str) -> str:
    """Validation #1 — canonical symbol: resolve against the approved instrument registry."""
    try:
        spec = _reg.resolve_instrument(symbol)
    except _reg.InstrumentError as exc:
        raise FixtureWriterError("symbol is not an approved instrument: %s" % exc) from None
    if spec.canonical_symbol != symbol:
        raise FixtureWriterError(
            "symbol %r is not canonical (canonical is %r)" % (symbol, spec.canonical_symbol)
        )
    return spec.canonical_symbol


def _validate_timeframe_candles(slot: str, candles) -> list[int]:
    """Validations #2 and #3 — timeframe (label + per-bar duration) and session alignment
    (timeframe-grid alignment + strict ordering + OHLC consistency). Returns the open epoch
    minutes in order. Does NOT touch the calendar (that is coverage, validation #5)."""
    if slot not in TF_LABELS:
        raise FixtureWriterError("unknown bundle slot %r (expected one of %r)" % (slot, list(TF_LABELS)))
    tf_min = TF_MINUTES[slot]
    if not isinstance(candles, list) or not candles:
        raise FixtureWriterError("%s: at least one candle is required" % slot)
    opens: list[int] = []
    prev_open = None
    for c in candles:
        if not isinstance(c, dict):
            raise FixtureWriterError("%s: candle must be an object" % slot)
        for k in ("open_time", "close_time", *_OHLC):
            if k not in c:
                raise FixtureWriterError("%s: candle missing %r" % (slot, k))
        om = _epoch_min(c["open_time"])
        cm = _epoch_min(c["close_time"])
        # Bar duration must equal the timeframe (label<->duration agreement).
        if cm - om != tf_min:
            raise FixtureWriterError(
                "%s: bar at %s spans %d min, not the %d-min timeframe"
                % (slot, c["open_time"], cm - om, tf_min)
            )
        # Session/timeframe-grid alignment: the open sits on the timeframe grid from the UTC epoch
        # (D1 at UTC midnight, H4 at 4-hour boundaries, M15 at quarter-hours).
        if om % tf_min != 0:
            raise FixtureWriterError(
                "%s: bar at %s is not aligned to the %d-min grid" % (slot, c["open_time"], tf_min)
            )
        try:
            o, h, lo, cl = (float(c["open"]), float(c["high"]), float(c["low"]), float(c["close"]))
        except (TypeError, ValueError):
            raise FixtureWriterError("%s: non-numeric OHLC at %s" % (slot, c["open_time"])) from None
        if h < max(o, cl) or lo > min(o, cl) or h < lo:
            raise FixtureWriterError("%s: inconsistent OHLC at %s" % (slot, c["open_time"]))
        if prev_open is not None and om <= prev_open:
            raise FixtureWriterError("%s: candles must be strictly time-ordered at %s" % (slot, c["open_time"]))
        prev_open = om
        opens.append(om)
    return opens


def _coverage(slot: str, opens: list[int], cal: dict) -> dict:
    """Validation #5 — coverage: in-session vs scheduled-closure bar counts, from the pinned
    calendar's session schedule. At least one bar MUST fall in session (a release that is entirely
    out of session is not a usable study fixture)."""
    in_session = sum(1 for m in opens if _cal.is_in_session(cal, m))
    report = {
        "timeframe": TF_LABELS[slot],
        "bars": len(opens),
        "in_session_bars": in_session,
        "scheduled_closure_bars": len(opens) - in_session,
        "first_open_epoch_min": opens[0],
        "last_open_epoch_min": opens[-1],
    }
    if in_session == 0:
        raise FixtureWriterError("%s: no bar falls inside the pinned session calendar" % slot)
    return report


# ---------------------------------------------------------------------------
# Parquet writer (DuckDB — the repository's Parquet tool; no pyarrow).
# ---------------------------------------------------------------------------
def _write_admitted_parquet(path: Path, candles: list[dict]) -> None:
    """Write candles as an admitted-style OHLC parquet. Schema is byte-for-byte the canonical
    admitted release: TIMESTAMP event columns, OHLC ``DECIMAL(38,18)``, ``tick_volume`` BIGINT,
    ``quality_flags`` UINTEGER (0 = no quality concern). Deterministic tick volumes so the writer
    is reproducible without any clock/entropy source."""
    from decimal import Decimal  # noqa: WPS433 - local, only on the write path

    import duckdb  # noqa: WPS433

    con = duckdb.connect(":memory:")
    try:
        con.execute(
            "CREATE TABLE c ("
            "event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, "
            '"open" DECIMAL(38,18) NOT NULL, high DECIMAL(38,18) NOT NULL, '
            'low DECIMAL(38,18) NOT NULL, "close" DECIMAL(38,18) NOT NULL, '
            "tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)"
        )
        rows = [
            (
                _naive_utc(c["open_time"]), _naive_utc(c["close_time"]),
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


def _content_digest(candles: list[dict]) -> str:
    """Environment-independent digest over the canonical candle content (not the parquet bytes).
    This is the writer's reproducibility anchor: identical candles -> identical content digest on
    any host, independent of the DuckDB/Parquet encoder version."""
    rows = [
        {
            "open_time": c["open_time"],
            "close_time": c["close_time"],
            "open": str(c["open"]),
            "high": str(c["high"]),
            "low": str(c["low"]),
            "close": str(c["close"]),
        }
        for c in candles
    ]
    return _c.sha256_hex(_c.canonical_json_bytes(rows))


# ---------------------------------------------------------------------------
# Native-candle data path: prepare D1/H4/M15 SOURCE candles for the release workflow.
#
# The release workflow (write_fixture_release_set) consumes ``candles_by_tf`` candle dicts that
# carry BOTH open_time and close_time. Native broker candles are keyed by their OPEN (start) instant
# only; the close is implied by the timeframe. This is the smallest preparation step: normalise
# native per-timeframe source rows (canonical UTC 'Z' open_time + OHLC) into the writer's shape by
# deriving close_time = open + the timeframe duration, then re-run the SAME admission validators
# (#2 timeframe, #3 alignment/ordering/OHLC) so a malformed source fails closed before any write.
#
# NATIVE candles are the PRIMARY input. M1 aggregation is the FALLBACK, used only when suitable
# native candles for a timeframe are unavailable -- and it is limited to H4/M15, whose bars are
# exact UTC-grid multiples (the same grid the admission validator enforces). D1 is REFUSED from M1:
# a gold "daily" bar is a broker SERVER-DAY boundary, not a UTC midnight, and that boundary (with the
# daily break, holidays and the historical clock) is exactly what remains pending broker evidence in
# docs/TIM_HTF_PULLBACK_CALENDAR_EVIDENCE_HANDOFF.md -- so D1 must be supplied as native candles and
# the corrected XAUUSD calendar stays pending. No broker read, signing or publication happens here.
# ---------------------------------------------------------------------------
def _native_row_to_candle(slot: str, row: dict) -> dict:
    """One native source row (canonical UTC 'Z' ``open_time`` + OHLC [+ ignored tick_volume]) ->
    a writer candle dict, deriving ``close_time`` from the timeframe duration. If the row already
    carries a ``close_time`` it MUST equal the derived one (fail-closed on disagreement)."""
    if not isinstance(row, dict):
        raise FixtureWriterError("%s: native source candle must be an object" % slot)
    for k in ("open_time", *_OHLC):
        if k not in row:
            raise FixtureWriterError("%s: native source candle missing %r" % (slot, k))
    om = _epoch_min(row["open_time"])
    close_min = om + TF_MINUTES[slot]
    close_iso = _iso_from_min(close_min)
    if "close_time" in row and _epoch_min(row["close_time"]) != close_min:
        raise FixtureWriterError(
            "%s: native source close_time %r disagrees with the %d-min timeframe (expected %s)"
            % (slot, row["close_time"], TF_MINUTES[slot], close_iso)
        )
    try:
        o, h, lo, c = float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"])
    except (TypeError, ValueError):
        raise FixtureWriterError("%s: non-numeric OHLC at %s" % (slot, row["open_time"])) from None
    return {
        "open_time": _iso_from_min(om),  # normalise to canonical 'Z'
        "close_time": close_iso,
        "open": o, "high": h, "low": lo, "close": c,
        "complete": True,
    }


def prepare_native_candles(native_by_tf: dict) -> dict:
    """Prepare native D1/H4/M15 SOURCE candles into the ``candles_by_tf`` the release workflow
    (:func:`write_fixture_release_set`) consumes. PRIMARY data path.

    ``native_by_tf`` maps ``"D"``/``"H4"``/``"M15"`` to a list of native source rows, each a dict
    with a canonical UTC 'Z' ``open_time`` and ``open``/``high``/``low``/``close`` (an optional
    ``close_time`` is cross-checked; ``tick_volume`` is ignored -- the writer sets a deterministic
    one). Returns ``{"D": [...], "H4": [...], "M15": [...]}`` of writer candle dicts, re-validated
    through the admission timeframe/alignment checks so a malformed source fails closed here, before
    the release workflow runs.
    """
    if set(native_by_tf) != set(TF_LABELS):
        raise FixtureWriterError(
            "native_by_tf must have exactly the slots %r" % (sorted(TF_LABELS),)
        )
    prepared: dict = {}
    for slot in TF_LABELS:
        rows = native_by_tf[slot]
        if not isinstance(rows, list) or not rows:
            raise FixtureWriterError("%s: at least one native source candle is required" % slot)
        candles = [_native_row_to_candle(slot, r) for r in rows]
        _validate_timeframe_candles(slot, candles)  # #2 timeframe, #3 alignment/ordering/OHLC
        prepared[slot] = candles
    return prepared


def aggregate_m1_to_timeframe(m1_rows, slot: str) -> list[dict]:
    """FALLBACK: aggregate native M1 source candles onto the UTC timeframe grid, for H4/M15 ONLY.

    Each M1 row is a dict with a canonical UTC 'Z' ``open_time`` and OHLC (``close_time`` optional;
    if present it must span one minute). Bars are grouped by UTC-grid floor to the timeframe; only
    FULL, contiguous buckets (``TF_MINUTES[slot]`` consecutive minutes) are emitted (open = first
    minute's open, high/low = bucket extremes, close = last minute's close). Returns native-shaped
    source rows (``open_time`` + OHLC) ready for :func:`prepare_native_candles`.

    ``D`` is REFUSED: a gold daily bar is a SERVER-DAY boundary (not a UTC midnight), pending the
    corrected calendar's session/break/holiday/clock evidence -- supply native D1 candles instead.
    """
    if slot not in ("H4", "M15"):
        raise FixtureWriterError(
            "M1 aggregation fallback supports H4/M15 only; %r must be supplied as native candles "
            "(the server-day boundary is pending broker evidence -- see the operator handoff)" % (slot,)
        )
    if not isinstance(m1_rows, list) or not m1_rows:
        raise FixtureWriterError("%s: at least one M1 source candle is required" % slot)
    dur = TF_MINUTES[slot]
    buckets: dict = {}
    prev_open = None
    for r in m1_rows:
        if not isinstance(r, dict):
            raise FixtureWriterError("%s: M1 source candle must be an object" % slot)
        for k in ("open_time", *_OHLC):
            if k not in r:
                raise FixtureWriterError("%s: M1 source candle missing %r" % (slot, k))
        om = _epoch_min(r["open_time"])
        if "close_time" in r and _epoch_min(r["close_time"]) - om != 1:
            raise FixtureWriterError("%s: M1 source bar at %s does not span one minute" % (slot, r["open_time"]))
        if prev_open is not None and om <= prev_open:
            raise FixtureWriterError("%s: M1 source candles must be strictly time-ordered at %s" % (slot, r["open_time"]))
        prev_open = om
        try:
            o, h, lo, c = float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])
        except (TypeError, ValueError):
            raise FixtureWriterError("%s: non-numeric OHLC at %s" % (slot, r["open_time"])) from None
        # Per-M1-bar OHLC consistency, symmetric with the native path's _validate_timeframe_candles:
        # reject a malformed source bar at the minute rather than let a mislabelled interior extreme
        # fold into an aggregate that looks consistent. Value-blind (open_time only, no raw price).
        if h < max(o, c) or lo > min(o, c) or h < lo:
            raise FixtureWriterError("%s: inconsistent M1 source OHLC at %s" % (slot, r["open_time"]))
        buckets.setdefault((om // dur) * dur, []).append((om, o, h, lo, c))
    out: list[dict] = []
    for b in sorted(buckets):
        mins = buckets[b]
        if [m[0] for m in mins] != list(range(b, b + dur)):
            raise FixtureWriterError(
                "%s: M1 bucket starting %s is incomplete or non-contiguous (have %d of %d minutes); "
                "the fallback never fabricates a partial bar" % (slot, _iso_from_min(b), len(mins), dur)
            )
        out.append({
            "open_time": _iso_from_min(b),
            "open": mins[0][1],
            "high": max(m[2] for m in mins),
            "low": min(m[3] for m in mins),
            "close": mins[-1][4],
        })
    return out


# ---------------------------------------------------------------------------
# Public entry point.
# ---------------------------------------------------------------------------
def write_fixture_release_set(
    tmp_root,
    *,
    calendar: dict,
    candles_by_tf: dict,
    symbol: str = "XAUUSD",
    release_prefix: str = "xauusd-htf-fixture",
    producer_identity: str = "guvfx-tim-fixture",
) -> dict:
    """Validate and stage one admitted-style release per timeframe under an isolated root.

    ``tmp_root`` is resolved via :func:`config.synthetic_data_root` (absolute, repo-external).
    ``calendar`` is the pinned session calendar the study's frozen spec pins (its digest is bound).
    ``candles_by_tf`` maps ``"D"``/``"H4"``/``"M15"`` to native OHLC candle dicts.

    Returns a value-blind summary dict with the ``dataset_ref`` (ready for the governed reader), the
    per-slot release names, parquet hashes, coverage and ``manifest_digest``, plus the path of the
    UNSIGNED signing-inputs document. Signing, admission receipts and NAS publication are OUT of
    scope and never performed.
    """
    root = _cfg.synthetic_data_root(tmp_root).path
    canonical_symbol = _validate_symbol(symbol)

    # Validation #4 — calendar digest: the calendar must be structurally valid; bind its id + digest.
    _cal.validate_calendar(calendar)
    calendar_id = calendar["calendar_id"]
    calendar_digest = _cal.calendar_digest(calendar)

    if set(candles_by_tf) != set(TF_LABELS):
        raise FixtureWriterError(
            "candles_by_tf must have exactly the slots %r" % (sorted(TF_LABELS),)
        )

    # Pass 1 — validate EVERY slot BEFORE writing any byte. All six validations (symbol + calendar
    # above; timeframe, alignment and coverage here for every slot) therefore complete before the
    # first filesystem write, so a validation failure on ANY timeframe raises and leaves no admitted
    # release behind. (This is validation atomicity, not I/O atomicity: it does not guard a mid-write
    # OS error, which the isolated, repo-external root and the three-slots-required reader bound.)
    validated: dict = {}
    for slot in TF_LABELS:
        candles = candles_by_tf[slot]
        opens = _validate_timeframe_candles(slot, candles)          # #2 timeframe, #3 alignment
        coverage = _coverage(slot, opens, calendar)                 # #5 coverage
        validated[slot] = (candles, coverage)

    # Pass 2 — every slot is valid: stage the admitted releases.
    admitted_dir = root / "admitted"
    admitted_dir.mkdir(parents=True, exist_ok=True)

    dataset_ref: dict = {}
    releases: dict = {}
    for slot, timeframe in TF_LABELS.items():
        candles, coverage = validated[slot]

        name = "%s-%s" % (release_prefix, timeframe.lower())
        rel_dir = admitted_dir / name
        rel_dir.mkdir(parents=True, exist_ok=True)
        pq_path = rel_dir / ADMITTED_PARQUET_NAME
        _write_admitted_parquet(pq_path, candles)

        # Validation #6 — file hash: hash the bytes actually on disk (what the reader verifies).
        parquet_sha = hashlib.sha256(pq_path.read_bytes()).hexdigest()

        # The flat admission manifest the governed reader consumes. Written with canonical bytes so
        # the manifest_digest the signer binds is deterministic; the reader parses it order-blind.
        manifest = {
            "schema_id": NAS_ADMISSION_SCHEMA_ID,
            "access": ACCESS_READ_ONLY,
            "canonical_symbol": canonical_symbol,
            "timeframe": timeframe,
            "canonical_parquet": {"relative_path": ADMITTED_PARQUET_NAME, "sha256": parquet_sha},
        }
        manifest_bytes = _c.canonical_json_bytes(manifest)
        (rel_dir / ADMISSION_MANIFEST_NAME).write_bytes(manifest_bytes)
        manifest_digest = _c.sha256_hex(manifest_bytes)

        dataset_ref[slot] = name
        releases[slot] = {
            "release_id": name,
            "timeframe": timeframe,
            "relative_dir": "admitted/%s" % name,
            "signed_manifest_path": "admitted/%s/%s" % (name, ADMISSION_MANIFEST_NAME),
            "parquet_sha256": parquet_sha,
            "manifest_digest": manifest_digest,
            "content_digest": _content_digest(candles),
            "coverage": coverage,
        }

    # UNSIGNED signing + admission inputs: everything the human-gated signer needs to bind, with NO
    # signature and a CANDIDATE (not approved) calendar pin. Written at the root, outside ``admitted/``.
    signing_inputs = {
        "schema_id": "guvfx.tim_htf_fixture_signing_inputs.v1",
        "status": "unsigned_signing_inputs",
        "signed": False,
        "canonical_symbol": canonical_symbol,
        "producer_identity": producer_identity,
        "calendar": {
            "calendar_id": calendar_id,
            "calendar_digest": calendar_digest,
            "candidate_pin": {
                # A CANDIDATE pin (status candidate) — approval is a PM/admission step, not done here.
                "calendar_id": calendar_id,
                "calendar_digest": calendar_digest,
                "status": "candidate",
            },
        },
        "releases": releases,
        "dataset_ref": dataset_ref,
        "limitations": [
            "UNSIGNED: no release signature (synthetic or operational) is produced by this writer",
            "the calendar pin is a CANDIDATE; approval, admission receipts and NAS publication are "
            "out of scope and remain human/PM-gated",
            "fixtures are synthetic native candles staged in an isolated test root, not broker data",
        ],
    }
    signing_path = root / SIGNING_INPUTS_NAME
    signing_path.write_bytes(_c.canonical_json_bytes(signing_inputs))

    return {
        "root": str(root),
        "symbol": canonical_symbol,
        "dataset_ref": dataset_ref,
        "releases": releases,
        "calendar_id": calendar_id,
        "calendar_digest": calendar_digest,
        "signing_inputs_path": str(signing_path),
        "signing_inputs": signing_inputs,
    }


# ---------------------------------------------------------------------------
# A deterministic NATIVE XAUUSD study fixture (no backend import; pure candle dicts).
#
# One clean UP-trend 4H pullback with a 15M trigger on Wed 2026-11-11 (inside the study's default
# admissible interval [2026-11-02, 2026-11-28) and inside the gold session), plus the warm-up daily
# and exit candles both variants need. Same geometry as the shipped
# ``backtests.htf_pullback_fixtures.uptrend_pullback_with_trigger`` but ALL-complete (admitted bars
# are closed by construction) and defined here so the research layer never imports the backend.
# ---------------------------------------------------------------------------
def _c6(open_time: str, dur_min: int, o, h, lo, c) -> dict:
    start = _dt.datetime.strptime(open_time[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=_dt.timezone.utc)
    close = start + _dt.timedelta(minutes=dur_min)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    return {
        "open_time": start.strftime(fmt),
        "close_time": close.strftime(fmt),
        "open": float(o),
        "high": float(h),
        "low": float(lo),
        "close": float(c),
        "complete": True,
    }


def native_xauusd_study_fixture() -> dict:
    """A deterministic, all-complete native XAUUSD {D, H4, M15} fixture that yields exactly one
    in-window opportunity under the gold calendar and the default study spec."""
    D = [
        _c6("2026-11-09T00:00:00Z", 1440, 1900, 1910, 1895, 1905),  # Mon (T-2)
        _c6("2026-11-10T00:00:00Z", 1440, 1905, 1925, 1902, 1920),  # Tue (T-1): close 1920 > 1905 -> UP
        _c6("2026-11-11T00:00:00Z", 1440, 1918, 1940, 1908, 1935),  # Wed (closes 11-12T00:00Z)
    ]
    H4 = [
        _c6("2026-11-11T08:00:00Z", 240, 1922, 1924, 1915, 1916),  # down-close #1
        _c6("2026-11-11T12:00:00Z", 240, 1917, 1919, 1910, 1912),  # down-close #2 = setup bar; R=9; close 1912>1905
        _c6("2026-11-11T16:00:00Z", 240, 1913, 1928, 1912, 1927),  # A entry + A exit (high 1928 >= A target)
        _c6("2026-11-11T20:00:00Z", 240, 1927, 1936, 1925, 1934),  # B exit (high 1936 >= B target)
    ]
    M15 = [
        _c6("2026-11-11T16:00:00Z", 15, 1913, 1916, 1912, 1915),  # no trigger (1915 !> 1919)
        _c6("2026-11-11T16:15:00Z", 15, 1915, 1921, 1914, 1920),  # TRIGGER: close 1920 > setup high 1919
        _c6("2026-11-11T16:30:00Z", 15, 1920, 1922, 1919, 1921),  # B entry bar (open 1920)
    ]
    return {"symbol": "XAUUSD", "D": D, "H4": H4, "M15": M15}
