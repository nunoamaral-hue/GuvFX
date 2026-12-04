"""Scoped, read-only NATIVE D1/H4/M15 candle path for the November XAUUSD pipeline pilot
(GuvFX-TIM, ADR-0149). DARK / review-only.

This is the narrowly-scoped acquisition + normalisation + signing-input staging boundary that lets a
*real* IS6 Live #50 XAUUSD pilot feed the existing release -> signature-verification -> admission ->
Strategy Lab runner path with NATIVE higher-timeframe candles — WITHOUT relaxing the M1-only instrument
registry, the M1 bridge reader, or any of their callers. The native timeframe is a concept of THIS module
only; it reuses the approved XAUUSD registry entry's *identity* fields (source_id / account_scope /
server_identity / broker_native_symbol / canonical_symbol), never its M1 timeframe.

Why a native path is needed (the correctness fact ADR-0148 left for a real run). The offline writer's
alignment validator (``tim_htf_fixture_writer._validate_timeframe_candles``) checks ``om % tf_min == 0`` on
the TRUE-UTC open — i.e. D1 at UTC-midnight, H4 at UTC 4-hour boundaries. That holds only for a UTC /
offset-0 server or the synthetic UTC-aligned fixtures. The IS6 #50 server runs two hours ahead of UTC for
the whole pilot window (the pinned pilot calendar's only in-force rule), so its native DAILY bar opens at
server-00:00 =
``22:00Z`` (``1320 % 1440 != 0``) and its H4 bars at server 00/04/08/12/16/20 = 22/02/06/10/14/18Z
(``% 240 != 0``) — both would be refused by the UTC-grid check, and re-stamping them onto the UTC grid would
move the broker-day boundary two hours. (M15 is unaffected: a whole-hour offset leaves quarter-hours on the
grid.) So this module validates NATIVE (server-grid) alignment — "aligned iff, projected to the broker's
server-local clock via the pinned offset, the open sits on the broker's native grid" — which admits native
H4/D1 with their boundaries intact. The governed reader and the evaluator impose no grid at all
(``is_in_session``: ``local = UTC + offset``), so these off-UTC-grid opens flow through them correctly.

Scope boundaries (packet Part 39 — review-only, additive, DARK):
  * reachable ONLY for the named pilot ``xauusd-pilot-2026-11-04-24``, ``XAUUSD`` / ``XAUUSD.std``, source
    ``mt5_is6_live_50``, the pilot calendar (id AND pinned digest), and the pilot's bounded dates;
  * every read must be strictly before the hard cap ``2026-11-26T00:00:00Z`` and not before the
    acquisition floor ``2026-11-01T00:00:00Z``;
  * NO live broker read, NO signing, NO admission, NO approved-pin write, NO NAS publication, NO
    deployment happen here. ``stage_signing_inputs`` stages UNSIGNED v0.4 signing inputs the managed
    signer consumes, into an isolated, caller-supplied, repo-external root;
  * value-blind: every emitted record carries ids, digests, timeframe labels, minute offsets and counts
    only — never a raw price.
"""
from __future__ import annotations

import hmac

from . import config as _cfg
from . import contracts as _c
from . import tim_htf_fixture_writer as _fw
from . import tim_instrument_registry as _reg
from . import tim_session_calendar as _cal

# ---- the pilot scope (fail-closed constants) ----------------------------------------------------
PILOT_NAME = "xauusd-pilot-2026-11-04-24"
PILOT_CALENDAR_ID = "is6_xauusd_std_pilot_20261104_20261124_v1"
# sha256 of tim_session_calendar.canonical_bytes(PILOT_XAUUSD_2026_11_CALENDAR_CANDIDATE); pinned so the
# bound calendar cannot drift from the reviewed Part-36 candidate (mirrors htf_pullback_pilots).
PILOT_CALENDAR_DIGEST = "e04bb1d7ef622ab8ef4b46fa172cbb1eec18fadb74189f5d54fe7784f7926e7a"

CANONICAL_SYMBOL = "XAUUSD"
BROKER_NATIVE_SYMBOL = "XAUUSD.std"
SOURCE_ID = _reg.SOURCE_ID  # "mt5_is6_live_50"

# Admitted timeframe labels this scoped path may produce (D1/H4/M15 — never M1 here).
ALLOWED_TIMEFRAMES = ("D1", "H4", "M15")

# Hard read window: open strictly before the cap, close at or before it; and not before the floor.
HARD_READ_CAP_UTC = "2026-11-26T00:00:00Z"
ACQUISITION_FLOOR_UTC = "2026-11-01T00:00:00Z"

# The operator-evidence acceptance checks that MUST be positively asserted before admission.
NATIVE_ACCEPTANCE_CHECKS = ("utc_axis_anchor", "d1_server_day_boundary", "native_grid_alignment")


class NativeCandleError(RuntimeError):
    """A native pilot candle (or its gating context) failed validation. Fail-closed and value-blind:
    the message names the defect class / field / timeframe / minute only, never a raw price."""


# ---- the single UTC mapping (defined in exactly one place) --------------------------------------
def map_source_open_to_event_start_utc(source_open_iso: str) -> str:
    """THE one definition of how a native source bar's open timestamp maps to the canonical
    ``event_start_utc`` axis. It is the IDENTITY map (canonical 'Z' normalisation only): the IS6 #50
    bridge reports each bar's open on its reported time axis and — exactly as the existing M1 reader
    (:mod:`tim_is6_50_bridge_reader`) already does — that reported instant IS our ``event_start_utc``.
    Applied here and only here; every downstream instant derives from it.

    The claim that the reported axis is TRUE UTC (not server-local-as-epoch) is NOT proven in code: it is
    the ``utc_axis_anchor`` acceptance check. The mapping is identity either way; the acceptance check
    governs whether that identity is correct for this source.
    """
    return _fw._iso_from_min(_fw._epoch_min(source_open_iso))


# ---- the pilot identity / calendar / acceptance gates -------------------------------------------
def pilot_instrument() -> _reg.InstrumentSpec:
    """The approved XAUUSD registry entry. Its M1 timeframe is irrelevant here — only its IDENTITY
    fields are reused; the native timeframe never enters ``InstrumentSpec`` (the M1-only invariant and
    every existing caller are preserved)."""
    return _reg.resolve_instrument(CANONICAL_SYMBOL)


def bind_pilot_identity(probe: dict) -> None:
    """Bind a live-account identity/health probe to the pinned XAUUSD #50 identity (fail-closed,
    value-blind), delegating to the registry's own ``verify_identity_probe`` (so a native read binds
    exactly as the M1 engine does: source/account/server/symbol match + connected + ``trade_mode == 2``)."""
    _reg.verify_identity_probe(probe, pilot_instrument(), phase="read")


def bind_pilot_calendar(calendar: dict) -> None:
    """Fail-closed: the calendar must be the NAMED pilot calendar by id AND pinned digest."""
    _cal.validate_calendar(calendar)
    if calendar.get("calendar_id") != PILOT_CALENDAR_ID:
        raise NativeCandleError("calendar is not the named pilot calendar")
    dg = _cal.calendar_digest(calendar)
    if not hmac.compare_digest(dg, PILOT_CALENDAR_DIGEST):
        raise NativeCandleError("pilot calendar digest does not match the pinned candidate")


def assert_native_acceptance(evidence: dict) -> dict:
    """Operator-evidence gate: native alignment facts that code cannot prove must be positively asserted
    by the authorised #50 operator BEFORE admission. Fail-closed — every check in
    :data:`NATIVE_ACCEPTANCE_CHECKS` must be present, ``accepted: true`` and carry a non-empty
    ``evidence_ref``; ``d1_server_day_boundary`` must additionally carry a
    ``server_day_boundary_local_min`` in ``[0, 1440)``. Returns the normalised accepted evidence
    (including the D1 boundary minute). Value-blind."""
    if not isinstance(evidence, dict):
        raise NativeCandleError("acceptance evidence must be an object")
    if set(evidence) != set(NATIVE_ACCEPTANCE_CHECKS):
        raise NativeCandleError(
            "acceptance evidence must have exactly the checks %r" % (sorted(NATIVE_ACCEPTANCE_CHECKS),))
    out: dict = {}
    for name in NATIVE_ACCEPTANCE_CHECKS:
        rec = evidence[name]
        if not isinstance(rec, dict):
            raise NativeCandleError("acceptance check %r must be an object" % name)
        if rec.get("accepted") is not True:
            raise NativeCandleError("acceptance check %r is not accepted" % name)
        ref = rec.get("evidence_ref")
        if not (isinstance(ref, str) and ref.strip()):
            raise NativeCandleError("acceptance check %r is missing an evidence reference" % name)
        out[name] = {"accepted": True, "evidence_ref": ref}
    boundary = evidence["d1_server_day_boundary"].get("server_day_boundary_local_min")
    if not (isinstance(boundary, int) and not isinstance(boundary, bool) and 0 <= boundary < 1440):
        raise NativeCandleError(
            "d1_server_day_boundary.server_day_boundary_local_min must be an int in [0, 1440)")
    out["d1_server_day_boundary"]["server_day_boundary_local_min"] = boundary
    return out


def build_native_acceptance_record(*, utc_axis_anchor_ref: str, d1_server_day_boundary_ref: str,
                                   server_day_boundary_local_min: int,
                                   native_grid_alignment_ref: str) -> dict:
    """Assemble the operator-evidence acceptance record from the four facts the authorised #50 operator
    records by hand (three evidence references plus the evidenced D1 server-day boundary minute), and
    round-trip it through :func:`assert_native_acceptance` so the returned record is guaranteed to pass the
    same fail-closed gate that admission applies. This is a convenience for the operator entry point — it
    does NOT weaken the gate (any missing/blank ref or out-of-range boundary still raises here). The
    operator supplies flat positional evidence; code never invents an acceptance. Value-blind: carries
    evidence references and the boundary minute only."""
    return assert_native_acceptance({
        "utc_axis_anchor": {"accepted": True, "evidence_ref": utc_axis_anchor_ref},
        "d1_server_day_boundary": {
            "accepted": True,
            "evidence_ref": d1_server_day_boundary_ref,
            "server_day_boundary_local_min": server_day_boundary_local_min,
        },
        "native_grid_alignment": {"accepted": True, "evidence_ref": native_grid_alignment_ref},
    })


# ---- native (server-grid) alignment + read-window gates -----------------------------------------
def _offset_min_at(calendar: dict, open_min: int) -> int:
    """The pinned calendar's UTC offset (whole minutes) in force at ``open_min`` epoch-minutes."""
    return _cal._offset_at(calendar["utc_offset_rules"], open_min) // 60


def assert_read_window(slot: str, open_min: int) -> None:
    """Fail-closed on any read before the acquisition floor or at/after the hard cap. The bar's open must
    be strictly before the cap AND its close must not extend past it."""
    floor = _fw._epoch_min(ACQUISITION_FLOOR_UTC)
    cap = _fw._epoch_min(HARD_READ_CAP_UTC)
    close_min = open_min + _fw.TF_MINUTES[slot]
    if open_min < floor:
        raise NativeCandleError(
            "%s: bar at %s precedes the pilot acquisition floor %s"
            % (slot, _fw._iso_from_min(open_min), ACQUISITION_FLOOR_UTC))
    if open_min >= cap or close_min > cap:
        raise NativeCandleError(
            "%s: bar at %s reads at/after the %s hard cap"
            % (slot, _fw._iso_from_min(open_min), HARD_READ_CAP_UTC))


def assert_ohlc_consistent(slot: str, candle: dict) -> None:
    """Data-integrity invariant (same rule the offline writer's ``_validate_timeframe_candles`` enforces):
    ``high >= max(open, close)``, ``low <= min(open, close)``, ``high >= low``. The native path reuses
    ``_native_row_to_candle`` (which only coerces the OHLC to float) and deliberately does NOT call the
    writer's UTC-grid alignment validator, so this check is applied here explicitly rather than lost as a
    side effect. Value-blind: the message names the slot and open_time only, never a price."""
    o, h, lo, cl = float(candle["open"]), float(candle["high"]), float(candle["low"]), float(candle["close"])
    if h < max(o, cl) or lo > min(o, cl) or h < lo:
        raise NativeCandleError("%s: inconsistent OHLC at %s" % (slot, candle["open_time"]))


def assert_native_alignment(slot: str, open_min: int, calendar: dict,
                            *, d1_server_day_boundary_local_min: int) -> None:
    """Preserve the NATIVE broker-grid alignment. Projected to server-local time via the pinned offset,
    the open must sit on the broker's native grid for its timeframe:

      * H4 / M15 — ``(open_min + offset) % tf_min == 0`` (the server grid from server-midnight);
      * D1       — the server-local open-minute-of-day must equal the OPERATOR-EVIDENCED server-day
                   boundary (never assumed server-midnight).

    This is the general check of which the writer's UTC-grid check is the offset-0 special case; it
    accepts a broker-midnight daily candle under the pinned two-hour-ahead offset (open 22:00Z -> local
    00:00) and rejects a UTC-midnight daily candle (00:00Z -> local 02:00) as not natively aligned.
    """
    if slot not in _fw.TF_LABELS:
        raise NativeCandleError("unknown bundle slot %r" % (slot,))
    off = _offset_min_at(calendar, open_min)
    local_min_of_day = (open_min + off) % 1440
    if slot == "D":
        if local_min_of_day != d1_server_day_boundary_local_min:
            raise NativeCandleError(
                "D: daily bar at %s opens at server-local minute-of-day %d, not the evidenced server-day "
                "boundary %d" % (_fw._iso_from_min(open_min), local_min_of_day,
                                 d1_server_day_boundary_local_min))
        return
    tf_min = _fw.TF_MINUTES[slot]
    if (open_min + off) % tf_min != 0:
        raise NativeCandleError(
            "%s: bar at %s is not on the native server grid (server-local minute-of-day %d not a multiple "
            "of %d)" % (slot, _fw._iso_from_min(open_min), local_min_of_day, tf_min))


# ---- the gated native preparation ---------------------------------------------------------------
def prepare_pilot_native_candles(native_by_tf: dict, *, calendar: dict, acceptance_evidence: dict,
                                 identity_probe: dict, pilot_name: str = PILOT_NAME) -> dict:
    """Gate and normalise native D1/H4/M15 source rows into the ``candles_by_tf`` the release workflow
    consumes, for the named pilot only. Fail-closed on every scope / identity / calendar / acceptance /
    alignment / read-window check. ``native_by_tf`` maps ``"D"``/``"H4"``/``"M15"`` to native source rows
    (canonical UTC 'Z' ``open_time`` + OHLC; an optional ``close_time`` is cross-checked). Returns
    ``{"D": [...], "H4": [...], "M15": [...]}`` of writer candle dicts.
    """
    if pilot_name != PILOT_NAME:
        raise NativeCandleError("only the named pilot %r is supported (got %r)" % (PILOT_NAME, pilot_name))
    bind_pilot_identity(identity_probe)
    bind_pilot_calendar(calendar)
    accepted = assert_native_acceptance(acceptance_evidence)
    d1_boundary = accepted["d1_server_day_boundary"]["server_day_boundary_local_min"]

    if set(native_by_tf) != set(_fw.TF_LABELS):
        raise NativeCandleError("native_by_tf must have exactly the slots %r" % (sorted(_fw.TF_LABELS),))

    prepared: dict = {}
    for slot in _fw.TF_LABELS:
        rows = native_by_tf[slot]
        if not isinstance(rows, list) or not rows:
            raise NativeCandleError("%s: at least one native source candle is required" % slot)
        candles: list[dict] = []
        prev_open = None
        for row in rows:
            if not isinstance(row, dict) or "open_time" not in row:
                raise NativeCandleError("%s: native source candle must be an object with open_time" % slot)
            # THE single mapping: source open -> event_start_utc.
            ev_open = map_source_open_to_event_start_utc(row["open_time"])
            # Normalise to the writer's candle shape (derive close_time, validate OHLC) via the shared
            # helper, then apply the native-path gates the shared UTC-grid validator does NOT do.
            candle = _fw._native_row_to_candle(slot, {**row, "open_time": ev_open})
            assert_ohlc_consistent(slot, candle)
            om = _fw._epoch_min(candle["open_time"])
            if prev_open is not None and om <= prev_open:
                raise NativeCandleError("%s: candles must be strictly time-ordered at %s"
                                        % (slot, candle["open_time"]))
            prev_open = om
            assert_read_window(slot, om)
            assert_native_alignment(slot, om, calendar,
                                    d1_server_day_boundary_local_min=d1_boundary)
            candles.append(candle)
        prepared[slot] = candles
    return prepared


# ---- UNSIGNED v0.4 signing-input staging (the managed signer consumes this) ----------------------
# Minimal v0.4-contract constants (mirror tim_contracts_v0_4: schema "3.1" / contract "0.4").
_MANIFEST_SCHEMA_V04 = "3.1"
_CONTRACT_VERSION_V04 = "0.4"
_CANONICAL_PARQUET_ROLE = "canonical_parquet"
_MANIFEST_NAME = "manifest.json"
_REQUEST_FIELDS_NAME = "request.fields.json"


def _release_id(timeframe: str) -> str:
    return "%s-%s" % (PILOT_NAME, timeframe.lower())


def _parquet_name(timeframe: str) -> str:
    return "xauusd_%s.parquet" % timeframe.lower()


def stage_signing_inputs(dest_root, prepared_by_tf: dict, *, calendar: dict,
                         signing_key_id: str, contract_bundle_digest: str, validator_bundle_digest: str,
                         created_at_utc: str, key_validity: dict, acceptance_evidence: dict | None = None,
                         producer_identity: str = "guvfx-tim-is6-50-native") -> dict:
    """Stage, per timeframe under an isolated repo-external root, the UNSIGNED v0.4-contract signing
    inputs the managed signer consumes: ``staging/<release_id>/{<stem>.parquet, manifest.json,
    request.fields.json}``. It binds ``files[canonical_parquet].digest``, the K-7 release context
    (release_id / contract+validator bundle digests / signing_key_id / producer_identity) and the pinned
    calendar id+digest, and computes ``manifest_digest = sha256(canonical_json_bytes(manifest))`` into
    ``request.fields.json``.

    It NEVER signs, admits, approves a pin, or publishes. The full evidence-bearing v0.4 manifest
    (eligibility / broker_server / timezone / licensing / watermark / mapping / gap / quality) is the
    operator's to assemble from real broker evidence; this scoped stager binds and carries the canonical
    parquet so the signature -> admission -> runner path can be proven.

    When ``acceptance_evidence`` is supplied (the same operator-evidence record
    :func:`prepare_pilot_native_candles` gates on), its normalised, value-blind form and its digest are
    bound into every manifest and request so the operator's three acceptance assertions travel through the
    signature into admission. When omitted, the staged bytes are byte-for-byte what they were before this
    field existed (the unsigned-staging callers are unaffected).
    """
    root = _cfg.synthetic_data_root(dest_root).path
    _cal.validate_calendar(calendar)
    if calendar.get("calendar_id") != PILOT_CALENDAR_ID:
        raise NativeCandleError("calendar is not the named pilot calendar")
    calendar_digest = _cal.calendar_digest(calendar)
    if not hmac.compare_digest(calendar_digest, PILOT_CALENDAR_DIGEST):
        raise NativeCandleError("pilot calendar digest does not match the pinned candidate")
    if set(prepared_by_tf) != set(_fw.TF_LABELS):
        raise NativeCandleError("prepared_by_tf must have exactly the slots %r" % (sorted(_fw.TF_LABELS),))
    # Re-gate the acceptance record here (idempotent, defensive) so the staged manifest can only ever carry
    # an acceptance that passes the admission gate; omit the binding entirely when none is supplied.
    accepted = assert_native_acceptance(acceptance_evidence) if acceptance_evidence is not None else None
    acceptance_digest = _c.sha256_hex(_c.canonical_json_bytes(accepted)) if accepted is not None else None

    import hashlib  # noqa: WPS433 - local, only on the stage path
    from pathlib import Path  # noqa: WPS433

    staging = Path(root) / "staging"
    staging.mkdir(parents=True, exist_ok=True)
    out: dict = {}
    for slot, timeframe in _fw.TF_LABELS.items():
        candles = prepared_by_tf[slot]
        if not isinstance(candles, list) or not candles:
            raise NativeCandleError("%s: at least one prepared candle is required" % slot)
        release_id = _release_id(timeframe)
        rel_dir = staging / release_id
        rel_dir.mkdir(parents=True, exist_ok=True)
        stem = _parquet_name(timeframe)
        pq_path = rel_dir / stem
        _fw._write_admitted_parquet(pq_path, candles)
        parquet_bytes = pq_path.read_bytes()
        parquet_sha = hashlib.sha256(parquet_bytes).hexdigest()

        manifest = {
            "schema_version": _MANIFEST_SCHEMA_V04,
            "contract_version": _CONTRACT_VERSION_V04,
            "release_id": release_id,
            "source_id": SOURCE_ID,
            "canonical_symbol": CANONICAL_SYMBOL,
            "broker_native_symbol": BROKER_NATIVE_SYMBOL,
            "timeframe": timeframe,
            "producer_identity": producer_identity,
            "signing_key_id": signing_key_id,
            "contract_bundle_digest": contract_bundle_digest,
            "validator_bundle_digest": validator_bundle_digest,
            "files": [{
                "logical_role": _CANONICAL_PARQUET_ROLE,
                "relative_path": stem,
                "media_type": "application/vnd.apache.parquet",
                "byte_size": len(parquet_bytes),
                "digest": {"algorithm": "sha256", "value": parquet_sha},
            }],
            "range_start_utc": candles[0]["open_time"],
            "range_end_utc": candles[-1]["close_time"],
            "range_semantics": "event_start_utc_half_open",
            "session_calendar": {"calendar_id": calendar["calendar_id"], "calendar_digest": calendar_digest},
            "synthetic": False,
            "limitations": [
                "SCOPED native signing-input manifest: binds the canonical parquet + release/calendar "
                "identity only; the full evidence-bearing v0.4 manifest is assembled by the operator",
                "UNSIGNED: the managed signer signs this out-of-band; no signature is produced here",
            ],
        }
        if accepted is not None:
            # Value-blind: the normalised acceptance record (evidence refs + boundary minute) and its
            # digest. Bound here so the signed manifest self-certifies the operator's three assertions;
            # a verifier recomputes sha256(canonical_json_bytes(operator_acceptance)) to check the digest.
            manifest["operator_acceptance"] = accepted
            manifest["operator_acceptance_digest"] = acceptance_digest
        manifest_bytes = _c.canonical_json_bytes(manifest)
        manifest_digest = _c.sha256_hex(manifest_bytes)
        (rel_dir / _MANIFEST_NAME).write_bytes(manifest_bytes)

        request_fields = {
            "release_id": release_id,
            "manifest_digest": manifest_digest,
            "contract_bundle_digest": contract_bundle_digest,
            "validator_bundle_digest": validator_bundle_digest,
            "producer_identity": producer_identity,
            "created_at_utc": created_at_utc,
            "key_validity": dict(key_validity),
            "limitations": list(manifest["limitations"]),
        }
        if acceptance_digest is not None:
            request_fields["operator_acceptance_digest"] = acceptance_digest
        (rel_dir / _REQUEST_FIELDS_NAME).write_bytes(_c.canonical_json_bytes(request_fields))

        slot_out = {
            "release_id": release_id,
            "timeframe": timeframe,
            "staging_dir": str(rel_dir),
            "parquet_name": stem,
            "parquet_sha256": parquet_sha,
            "manifest_digest": manifest_digest,
            "bars": len(candles),
        }
        if acceptance_digest is not None:
            slot_out["operator_acceptance_digest"] = acceptance_digest
        out[slot] = slot_out
    result = {
        "root": str(root),
        "symbol": CANONICAL_SYMBOL,
        "calendar_id": calendar["calendar_id"],
        "calendar_digest": calendar_digest,
        "releases": out,
        "signed": False,
    }
    if acceptance_digest is not None:
        result["operator_acceptance_digest"] = acceptance_digest
    return result


# ---- the single operator entry point (acquire -> stage) -----------------------------------------
def acquire_and_stage_pilot_native(native_by_tf: dict, dest_root, *, calendar: dict,
                                   acceptance_evidence: dict, identity_probe: dict,
                                   signing_key_id: str, contract_bundle_digest: str,
                                   validator_bundle_digest: str, created_at_utc: str, key_validity: dict,
                                   producer_identity: str = "guvfx-tim-is6-50-native",
                                   pilot_name: str = PILOT_NAME) -> dict:
    """THE operator entry point: the single call that takes native D1/H4/M15 source rows read at the
    authorised #50 terminal and produces the UNSIGNED v0.4 signing inputs the managed signer consumes.

    It runs the two gated steps in order under one fail-closed boundary:
      1. :func:`prepare_pilot_native_candles` — scope / identity / calendar / **acceptance** / native
         alignment / read-window gates, normalising the rows to the writer candle shape; then
      2. :func:`stage_signing_inputs` — stages the canonical parquet + UNSIGNED manifest + request per
         timeframe under the isolated, caller-supplied, repo-external ``dest_root``.

    The SAME ``acceptance_evidence`` the operator asserts gates step 1 and is bound (value-blind, with its
    digest) into every staged manifest in step 2, so the operator's three acceptance assertions travel
    through the signature into admission. This NEVER reads a live broker, signs, admits, writes a pin, or
    publishes — the managed signer and the admission adapter remain out-of-band, downstream steps. Returns
    the :func:`stage_signing_inputs` summary (adds ``prepared_bars`` per slot). Value-blind throughout."""
    prepared = prepare_pilot_native_candles(
        native_by_tf, calendar=calendar, acceptance_evidence=acceptance_evidence,
        identity_probe=identity_probe, pilot_name=pilot_name)
    staged = stage_signing_inputs(
        dest_root, prepared, calendar=calendar, signing_key_id=signing_key_id,
        contract_bundle_digest=contract_bundle_digest, validator_bundle_digest=validator_bundle_digest,
        created_at_utc=created_at_utc, key_validity=key_validity,
        acceptance_evidence=acceptance_evidence, producer_identity=producer_identity)
    for slot, candles in prepared.items():
        staged["releases"][slot]["prepared_bars"] = len(candles)
    return staged


# ---- the native server-time -> UTC transfer adapter (the operator handoff) ----------------------
def native_bridge_pages_to_utc_rows(pages_by_tf: dict, *, calendar: dict,
                                    server_utc_offset_seconds: int) -> dict:
    """Convert the ONLY timeframe-capable #50 export — the deployed :8807 bridge ``fetch_ohlc_rates`` native
    D1/H4/M15 pages — into the TRUE-UTC ``native_by_tf`` rows :func:`acquire_and_stage_pilot_native` consumes.
    This is the previously-absent handoff from the operator's native read to the staging function.

    Timestamp axis (Part 42 — direction now confirmed by DATED evidence). The bridge forwards each bar's
    ``time`` as the raw MT5 ``copy_rates_from_pos`` epoch. The dated, read-only broker-timezone probes
    (``docs/evidence/broker_timezone_evidence_v1.md`` summer, ``..._v2_winter.md`` winter) measured a real
    MT5 terminal's bar epoch AHEAD of an independent NTP UTC instant by exactly the server offset (summer
    usage rule literally "server - 3h"; winter implied offset two hours), proving MT5 ``copy_rates`` bar
    epochs are SERVER-LOCAL and that true UTC is reached by SUBTRACTING the offset. This is the same
    direction the approved tick adapter :mod:`tim_is6_50_mt5_tick_adapter` (ADR-0140) uses. The offset is
    the seasonal, operator-evidenced value, NEVER hard-coded. Scope honesty (RULE 11): those probes are on
    a TradersWay-Demo terminal, so they prove the MT5 ``copy_rates`` MECHANISM (server-local, subtract), not
    the #50 axis itself; the #50 offset is first-hand/pin-corroborated and the final #50-native axis anchor
    is the operator's ``utc_axis_anchor`` acceptance check, which gates this path before admission. The
    governed M1 candle readers (:mod:`tim_is6_50_bridge_reader`, :mod:`tim_is6_50_sealed_capture`) instead
    reinterpret the same MT5 epoch AS UTC with no offset — an inconsistency the dated evidence shows to be on
    the wrong side; it remains a recorded architectural finding for the PM and the shared M1 readers stay
    UNCHANGED on this packet (they are out of this path's scope).

    The offset is applied EXACTLY ONCE, here and only here (the downstream
    :func:`map_source_open_to_event_start_utc` stays the identity map): each bar's true-UTC open is
    ``server_epoch_seconds - server_utc_offset_seconds``. ``server_utc_offset_seconds`` is REQUIRED, explicit,
    and has NO default (mirroring the tick adapter). It is reconciled against the pinned pilot calendar: for
    every converted bar, the calendar's offset in force at the RESULTING UTC instant must equal it — so a wrong
    offset, a non-minute offset, or a span crossing a DST change fails closed (the conversion is single-regime
    and self-consistent). Fail-closed and value-blind. Input rows are the bridge's
    ``{"time": <epoch s>, "open","high","low","close"[, "tick_volume"]}``; output rows are the staging shape
    ``{"open_time": "<UTC Z>", "open","high","low","close"[, "tick_volume"]}`` keyed by ``D``/``H4``/``M15``.

    NOTE: this adapter does NOT read a live broker, page the bridge, sign, admit, or stage. It transforms rows
    the operator has already read. Retrieval stays HELD pending the Sponsor-gated live read.
    """
    bind_pilot_calendar(calendar)
    if isinstance(server_utc_offset_seconds, bool) or not isinstance(server_utc_offset_seconds, int):
        raise NativeCandleError(
            "server_utc_offset_seconds must be an explicit integer from approved broker timezone evidence "
            "(no default; see docs/evidence/broker_timezone_evidence_*.md)")
    if set(pages_by_tf) != set(_fw.TF_LABELS):
        raise NativeCandleError("pages_by_tf must have exactly the slots %r" % (sorted(_fw.TF_LABELS),))
    rules = calendar["utc_offset_rules"]
    out: dict = {}
    for slot in _fw.TF_LABELS:
        rows = pages_by_tf[slot]
        if not isinstance(rows, list) or not rows:
            raise NativeCandleError("%s: at least one native bridge bar is required" % slot)
        converted: list[dict] = []
        for bar in rows:
            if not isinstance(bar, dict) or "time" not in bar:
                raise NativeCandleError("%s: native bridge bar must be an object with an epoch 'time'" % slot)
            t = bar["time"]
            if isinstance(t, bool) or not isinstance(t, int) or t % 60 != 0:
                raise NativeCandleError("%s: bridge bar time is not a minute-aligned epoch second" % slot)
            utc_sec = t - server_utc_offset_seconds
            if utc_sec % 60 != 0:
                raise NativeCandleError("%s: server_utc_offset_seconds is not minute-aligned" % slot)
            utc_min = utc_sec // 60
            # Reconcile the operator-supplied offset against the pinned calendar AT the resulting UTC instant:
            # single-regime + self-consistent, else fail closed (wrong offset, or a span crossing a DST change).
            if _cal._offset_at(rules, utc_min) != server_utc_offset_seconds:
                raise NativeCandleError(
                    "%s: server_utc_offset_seconds does not equal the pinned calendar offset in force at the "
                    "converted instant (wrong offset, or a span crossing a DST change)" % slot)
            for k in ("open", "high", "low", "close"):
                if k not in bar:
                    raise NativeCandleError("%s: native bridge bar is missing an OHLC field" % slot)
            row = {"open_time": _fw._iso_from_min(utc_min), "open": bar["open"], "high": bar["high"],
                   "low": bar["low"], "close": bar["close"]}
            if "tick_volume" in bar:
                row["tick_volume"] = bar["tick_volume"]
            converted.append(row)
        out[slot] = converted
    return out


# ---- the bounded source-side historical-range REQUEST builder (the Part-42 Task-1 adapter) ------
def _regime_start_min(rules: list, utc_min: int) -> int:
    """Epoch-minute at which the offset rule IN FORCE at ``utc_min`` became effective — the start of that
    single offset regime. Mirrors :func:`tim_session_calendar._offset_at`'s selection (the last rule whose
    ``effective_from_utc`` is <= ``utc_min``)."""
    start = None
    for r in rules:
        e = _cal._epoch_min(r["effective_from_utc"])
        if e <= utc_min:
            start = e
        else:
            break
    if start is None:
        raise NativeCandleError("no calendar offset rule in force at the request window end")
    return start


def build_bounded_native_range_request(slot: str, *, calendar: dict,
                                       server_utc_offset_seconds: int) -> dict:
    """Build the bounded, DATE-ANCHORED historical-range request for ONE native timeframe and PROVE it
    stays strictly within the authorised pilot bounds, with the hard cap enforced. Reads NOTHING.

    WHY this exists (Part 42, Task 1). The only timeframe-capable #50 export, the deployed ``:8807`` bridge
    ``fetch_ohlc_rates``, is POSITION-anchored (``mt5.copy_rates_from_pos(start_pos, count)``; ``start_pos=0``
    = the MOST RECENT bars). A count-from-position-0 read returns the latest bars (≈ now), never the pilot
    window, and — carrying no dates — cannot *prove* it stays below the hard cap; newest→oldest position
    paging is worse, because it must walk across post-cap bars to reach the window. So the approved route
    CANNOT express a request that stays within the authorised bounds. This builder is the focused adapter
    Task 1 calls for: it expresses the request a bounded read needs — a date-anchored range
    ``[date_from, date_to]`` (``copy_rates_range`` semantics) covering the approved warm-up + window + exit
    tail — and proves fail-closed that it never strays outside
    ``[ACQUISITION_FLOOR_UTC, HARD_READ_CAP_UTC)``. Because the deployed route has no range path, the live
    read stays HELD until a range-capable, bounds-enforced read path is authorised.

    The per-timeframe window is the MAXIMAL in-bounds range, pinned to the floor, the hard cap, and the
    single pinned offset regime (never free-form):
      * ``date_to`` = the hard cap minus the timeframe duration — the latest bar-open whose close is still at
        or before the cap;
      * ``date_from`` = the LATER of the acquisition floor and the start of the offset regime in force at
        ``date_to``. The floor itself lies in the PRIOR regime for this pilot (the pinned calendar's
        in-force offset changes shortly after the floor), so clamping ``date_from`` to the regime start keeps
        the whole request single-regime — otherwise the offset reconciliation below would (correctly) fail
        closed. This clamp is derived from the calendar's own rules, not a hard-coded bar open, and it still
        contains the entire approved warm-up and exit tail (the earliest warm-up bar opens well after the
        regime start) while excluding the daily whose open precedes the floor.
    Both endpoints are proven through the SAME fail-closed :func:`assert_read_window` the per-bar gate uses,
    so by monotonicity every bar the range can return (open in the closed interval) is in-bounds:
    ``open >= floor`` and ``open < cap`` and ``open + tf <= cap``.

    Axis (Part 42, Task 2 — proven SUBTRACT on the response, the INVERSE here). The authorised bounds are
    TRUE UTC. Dated evidence (``docs/evidence/broker_timezone_evidence_v1.md`` /
    ``..._v2_winter.md``) proves MT5 ``copy_rates`` bar epochs are server-local (the server epoch is AHEAD of
    true UTC by the offset), so a ``copy_rates``-family range query consumes server-local bounds: the
    server-local request bound = ``true_utc + server_utc_offset_seconds`` — the inverse of the single
    subtraction :func:`native_bridge_pages_to_utc_rows` applies to the response, so the offset is applied once
    per direction and never twice in one. ``server_utc_offset_seconds`` is explicit, has NO default, must be
    minute-aligned, must equal the pinned calendar offset in force at the window, and is reconciled at both
    endpoints. The ``server_*_epoch`` echo is to be used only where the operator's ``utc_axis_anchor``
    acceptance evidence proves the source returns server-local epochs; nothing here hard-codes the #50 axis.
    Value-blind: the request carries ids, timeframe labels and UTC/epoch bounds only, never a price.
    """
    bind_pilot_calendar(calendar)
    if slot not in _fw.TF_LABELS:
        raise NativeCandleError("unknown timeframe slot %r (valid: %r)" % (slot, sorted(_fw.TF_LABELS)))
    if isinstance(server_utc_offset_seconds, bool) or not isinstance(server_utc_offset_seconds, int):
        raise NativeCandleError(
            "server_utc_offset_seconds must be an explicit integer from approved broker timezone evidence "
            "(no default; see docs/evidence/broker_timezone_evidence_*.md)")
    if server_utc_offset_seconds % 60 != 0:
        raise NativeCandleError("server_utc_offset_seconds must be minute-aligned")
    tf_min = _fw.TF_MINUTES[slot]
    floor_min = _fw._epoch_min(ACQUISITION_FLOOR_UTC)
    cap_min = _fw._epoch_min(HARD_READ_CAP_UTC)
    date_to_min = cap_min - tf_min  # latest bar-open whose close (== cap at the boundary) is still <= cap
    rules = calendar["utc_offset_rules"]
    # The passed offset must BE the pinned calendar offset in force at the window end (else wrong offset for
    # this pilot window) — the single-regime anchor.
    if _cal._offset_at(rules, date_to_min) != server_utc_offset_seconds:
        raise NativeCandleError(
            "%s: server_utc_offset_seconds is not the pinned calendar offset in force at the request window "
            "end (wrong offset for this pilot window)" % slot)
    # Clamp the start to the LATER of the floor and that regime's start, so the request is single-regime.
    date_from_min = max(floor_min, _regime_start_min(rules, date_to_min))
    if _cal._offset_at(rules, date_from_min) != server_utc_offset_seconds:
        raise NativeCandleError(
            "%s: the request window would cross an offset/DST change (not single-regime)" % slot)
    # Prove both endpoints pass the per-bar gate; monotonicity then covers every open in between.
    assert_read_window(slot, date_from_min)
    assert_read_window(slot, date_to_min)
    off_min = server_utc_offset_seconds // 60
    return {
        "canonical_symbol": CANONICAL_SYMBOL,
        "symbol": BROKER_NATIVE_SYMBOL,
        "timeframe": _fw.TF_LABELS[slot],
        "mode": "historical_range",  # copy_rates_range semantics — NOT copy_rates_from_pos / start_pos
        "date_from_utc": _fw._iso_from_min(date_from_min),
        "date_to_utc": _fw._iso_from_min(date_to_min),
        "date_from_server_epoch": (date_from_min + off_min) * 60,
        "date_to_server_epoch": (date_to_min + off_min) * 60,
        "server_utc_offset_seconds": server_utc_offset_seconds,
        "acquisition_floor_utc": ACQUISITION_FLOOR_UTC,
        "hard_cap_utc": HARD_READ_CAP_UTC,
    }


def build_bounded_native_range_requests(*, calendar: dict, server_utc_offset_seconds: int) -> dict:
    """Build the bounded, date-anchored range request for ALL THREE native slots (``D``/``H4``/``M15``),
    each proven in-bounds by :func:`build_bounded_native_range_request`. Convenience for the operator
    checklist; reads nothing; the live read stays HELD."""
    return {slot: build_bounded_native_range_request(
        slot, calendar=calendar, server_utc_offset_seconds=server_utc_offset_seconds)
        for slot in _fw.TF_LABELS}


# ---- the governed, bounds-enforced range READ (Part 43) -----------------------------------------
_PAGE_IDENTITY_FIELDS = ("account_login", "account_server", "trade_mode")


def _assert_native_page_identity(page: dict, *, probe: dict) -> str:
    """Bind ONE bridge range page to the verified #50 terminal (fail-closed, value-blind). Returns the
    page's observed login string for cross-page consistency — the caller never emits it.

    The bridge echoes ``account_login``/``account_server``/``trade_mode`` only when the request opted into
    ``bind_identity`` (the transport always does). An echo that is missing, a ``trade_mode`` that is not the
    live ``2``, an empty login, or a server that does not match the identity the probe already verified each
    fails closed — so a page from the wrong terminal, or an unbound page, can never be treated as bound. If
    the probe additionally pins an expected login, it is compared constant-time. Mirrors the M1 engine's
    per-page binding; adds nothing executable."""
    if not isinstance(page, dict):
        raise NativeCandleError("native range page must be an object")
    for f in _PAGE_IDENTITY_FIELDS:
        if f not in page:
            raise NativeCandleError(
                "native range page is missing the read-only identity echo (unbound page refused)")
    if page.get("trade_mode") != 2:
        raise NativeCandleError("native range page trade_mode is not the live account mode (2)")
    login = page.get("account_login")
    if not isinstance(login, str) or not login:
        raise NativeCandleError("native range page has no account_login in the identity echo")
    server = page.get("account_server")
    expected_server = probe.get("server_identity")
    if not isinstance(server, str) or not isinstance(expected_server, str) or not expected_server \
            or not hmac.compare_digest(server, expected_server):
        raise NativeCandleError("native range page account_server does not match the verified #50 server")
    want_login = probe.get("account_login")
    if isinstance(want_login, str) and want_login:
        if not hmac.compare_digest(login, want_login):
            raise NativeCandleError("native range page account_login does not match the pinned expected login")
    return login


def acquire_pilot_native_range(*, calendar: dict, server_utc_offset_seconds: int, identity_probe: dict,
                               transport, timeout_s, pilot_name: str = PILOT_NAME) -> dict:
    """Perform ONE governed, bounds-enforced, date-anchored native D1/H4/M15 range read for the pilot and
    return the TRUE-UTC ``native_by_tf`` rows plus value-blind provenance. Fail-closed throughout.

    This is the executable read path Part 43 qualifies: it binds the FULL pilot scope BEFORE any broker call,
    then transports each timeframe's bounded range through the injected ``transport`` (the live bridge's
    ``rates_range``), verifies identity and bounds on every page, and converts to true UTC exactly once via
    :func:`native_bridge_pages_to_utc_rows`. It NEVER signs, stages, admits, writes a pin, or publishes — the
    caller does those under the separate Sponsor-gated steps. ``transport`` is injected (never constructed
    here), there is no CLI wiring to it, and the test suite drives it with an in-process fake, so importing or
    unit-testing this module performs no live call.

    Order of enforcement (each step fails closed before the next; the transport is NEVER touched until all
    pre-call scope checks pass):
      1. the pilot name is the one named pilot;
      2. the identity probe binds to the pinned #50 identity (:func:`bind_pilot_identity`, delegating to the
         registry — same bind as the M1 engine);
      3. the bounded, in-bounds range requests for all three timeframes are built and PROVEN in-bounds
         (:func:`build_bounded_native_range_requests`, which also binds the pinned pilot calendar);
      4. only then is each range transported; every page is bound to the verified terminal
         (:func:`_assert_native_page_identity`), confirmed to echo the exact requested symbol/timeframe/mode
         and bounds, required to be non-empty, and every returned bar's epoch is proven within the authorised
         server-local ``[date_from, date_to]`` (the upper bound especially), and all pages are proven to come
         from the SAME login;
      5. the pages convert to true UTC once via the merged adapter.

    Value-blind: provenance carries ids, labels, UTC/epoch bounds and counts only — never a price or a raw
    login. ``server_utc_offset_seconds`` is explicit, has no default, and is reconciled by the builder and the
    adapter against the pinned calendar.
    """
    # 1. pilot name — scope before anything.
    if pilot_name != PILOT_NAME:
        raise NativeCandleError("pilot_name is not the named pilot %r" % PILOT_NAME)
    if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)) or timeout_s <= 0:
        raise NativeCandleError("an explicit positive timeout_s is required")
    if transport is None or not hasattr(transport, "rates_range"):
        raise NativeCandleError("a transport exposing rates_range(...) is required (none constructed here)")
    # 2. identity bind (fail-closed; delegates to the registry) — BEFORE any broker call.
    bind_pilot_identity(identity_probe)
    # 3. bounded, proven-in-bounds requests for all three timeframes (also binds the pinned calendar).
    requests = build_bounded_native_range_requests(
        calendar=calendar, server_utc_offset_seconds=server_utc_offset_seconds)

    # 4. transport each range and verify every page (identity, echo, bounds). Only now is the broker touched.
    pages_by_tf: dict = {}
    provenance: dict = {}
    seen_login = None
    for slot in _fw.TF_LABELS:
        req = requests[slot]
        lo = req["date_from_server_epoch"]
        hi = req["date_to_server_epoch"]
        resp = transport.rates_range(
            symbol=req["symbol"], timeframe=req["timeframe"],
            date_from=lo, date_to=hi, timeout_s=timeout_s)
        if not isinstance(resp, dict) or not resp.get("ok"):
            raise NativeCandleError("%s: native range read did not return ok" % slot)
        if resp.get("symbol") != req["symbol"]:
            raise NativeCandleError("%s: native range response symbol does not match the request" % slot)
        if resp.get("timeframe") != req["timeframe"]:
            raise NativeCandleError("%s: native range response timeframe does not match the request" % slot)
        if resp.get("mode") != "range":
            raise NativeCandleError("%s: native range response is not a range read (mode mismatch)" % slot)
        if resp.get("date_from") != lo or resp.get("date_to") != hi:
            raise NativeCandleError("%s: native range response bounds do not echo the requested bounds" % slot)
        login = _assert_native_page_identity(resp, probe=identity_probe)
        if seen_login is None:
            seen_login = login
        elif not hmac.compare_digest(login, seen_login):
            raise NativeCandleError("%s: native range page came from a different login than earlier pages" % slot)
        rows = resp.get("data")
        if not isinstance(rows, list) or not rows:
            raise NativeCandleError("%s: native range read returned no bars" % slot)
        for bar in rows:
            if not isinstance(bar, dict) or "time" not in bar:
                raise NativeCandleError("%s: native range bar must be an object with an epoch 'time'" % slot)
            t = bar["time"]
            if isinstance(t, bool) or not isinstance(t, int):
                raise NativeCandleError("%s: native range bar time is not an integer epoch second" % slot)
            if t < lo or t > hi:
                raise NativeCandleError(
                    "%s: native range bar epoch is outside the authorised [date_from, date_to] bounds" % slot)
        pages_by_tf[slot] = rows
        provenance[slot] = {
            "canonical_symbol": req["canonical_symbol"],
            "symbol": req["symbol"],
            "timeframe": req["timeframe"],
            "mode": req["mode"],
            "date_from_utc": req["date_from_utc"],
            "date_to_utc": req["date_to_utc"],
            "date_from_server_epoch": lo,
            "date_to_server_epoch": hi,
            "server_utc_offset_seconds": req["server_utc_offset_seconds"],
            "acquisition_floor_utc": req["acquisition_floor_utc"],
            "hard_cap_utc": req["hard_cap_utc"],
            "bar_count": len(rows),
        }

    # 5. convert to true UTC exactly once (the merged Part-41 adapter; offset subtracted here and only here).
    native_by_tf = native_bridge_pages_to_utc_rows(
        pages_by_tf, calendar=calendar, server_utc_offset_seconds=server_utc_offset_seconds)

    return {
        "native_by_tf": native_by_tf,
        "provenance": provenance,
        "identity": {
            "account_identity_bound": True,
            "server_identity": identity_probe.get("server_identity"),
            "trade_mode": 2,
            "login_consistent": True,
        },
    }
