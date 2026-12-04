"""Operator-invoked native XAUUSD pilot runner (GuvFX-TIM, ADR-0149, Part 46). DARK / review-only.

The single, owner-scoped composition that takes the authorised #50 operator through the WHOLE pilot in
one call -- the Django-aware half that wraps the Django-free research pipeline:

    preflight -> bounded D1/H4/M15 native range read -> stage -> managed signing (injected seam)
              -> verified admission (x3) -> SAVE the governed Strategy Lab study -> REPRODUCE it.

Read -> stage -> sign -> admit is delegated unchanged to
:mod:`research.market_data.tim_is6_50_native_pilot_pipeline`; the save + reproduce reuse the existing
owner-scoped, fail-closed governed runner (:func:`backtests.htf_pullback_dataset_api.submit_study_from_dataset`)
and the cold-reproduction entry (:func:`backtests.htf_pullback_study_api.reproduce`) UNCHANGED. The study is
pinned to the frozen pilot spec (:data:`backtests.htf_pullback_pilots.PILOT_XAUUSD_2026_11_SPEC`), so the
release can never supply its own calendar and the sealed EURUSD forward window + frozen holdout stay sealed.

Nothing here reads a live broker, signs, writes a pin store, or changes a gate: the ``transport`` and the
``sign_fields`` managed-signer seam are INJECTED. In the fixture rehearsal they are an in-process fake and a
disposable Ed25519 key; in production they are the live #50 bridge transport and the out-of-band audited
host signer. The report is VALUE-BLIND -- ids, digests, counts, a verdict and booleans only, never a price,
login, key, or signature byte.
"""
from __future__ import annotations

from research.market_data import config as _cfg
from research.market_data import tim_is6_50_native_pilot_pipeline as _pipeline

from backtests import htf_pullback_dataset_api as _ds
from backtests import htf_pullback_pilots as _pilots
from backtests import htf_pullback_study_api as _api

# Re-export so callers can catch the pipeline's fail-closed error without importing the research module.
PilotPipelineError = _pipeline.PilotPipelineError


def run_native_pilot(*, user, calendar_pinstore_path, dest_root, transport, trust_store, identity_probe,
                     acceptance_evidence, signing_key_id, contract_bundle_digest, validator_bundle_digest,
                     created_at_utc, key_validity, server_utc_offset_seconds, timeout_s, idempotency_key,
                     sign_fields=None, resume=False, do_sign=True, do_admit=True, environ=None) -> dict:
    """Run the one authorised native pilot batch end to end and return a value-blind report.

    Sequence (each stage fails closed before the next):
      1. :func:`_pipeline.preflight` -- all pre-broker scope gates (pin/digest, calendar, acceptance,
         identity, dest, signing key, per-timeframe bounds). The broker is never touched if this raises.
      2. :func:`_pipeline.acquire_stage_sign_admit` -- the single bounded range read (skipped on a resume),
         staging, injected managed signing, and verified admission. ``do_sign``/``do_admit`` support a
         stage-only run that an operator then signs out-of-band and resumes.
      3. :func:`submit_study_from_dataset` -- the owner-scoped governed Strategy Lab study over the admitted
         dataset, pinned to the frozen pilot spec. Idempotent on ``idempotency_key`` (no second study).
      4. :func:`reproduce` -- a cold reproduce; the report records whether its digest is byte-identical.

    Raises the underlying fail-closed error (``PilotPipelineError`` / ``NativeCandleError`` /
    ``DatasetError`` / ``StudyValidationError`` / ``StudyConflict`` / ``PermissionDenied`` /
    ``SealedWindowError``) -- none is swallowed. When ``do_admit`` is False (stage-only), no study is run and
    the report's study fields are ``None``."""
    spec = _pilots.PILOT_XAUUSD_2026_11_SPEC

    pre = _pipeline.preflight(
        calendar_pinstore_path=calendar_pinstore_path, dest_root=dest_root, signing_key_id=signing_key_id,
        trust_store=trust_store, identity_probe=identity_probe, acceptance_evidence=acceptance_evidence,
        server_utc_offset_seconds=server_utc_offset_seconds, created_at_utc=created_at_utc)

    staged = _pipeline.acquire_stage_sign_admit(
        calendar=pre["calendar"], transport=transport, identity_probe=identity_probe,
        acceptance_evidence=acceptance_evidence, dest_root=dest_root, signing_key_id=signing_key_id,
        contract_bundle_digest=contract_bundle_digest, validator_bundle_digest=validator_bundle_digest,
        created_at_utc=created_at_utc, key_validity=key_validity,
        server_utc_offset_seconds=server_utc_offset_seconds, timeout_s=timeout_s,
        sign_fields=sign_fields, trust_store=trust_store, resume=resume, do_sign=do_sign, do_admit=do_admit)

    report = {
        "ok": True,
        "pilot_name": _pilots.PILOT_XAUUSD_2026_11_NAME,
        "preflight": pre["checks"],
        "read_performed": staged["read_performed"],
        "read_provenance": staged["read_provenance"],
        "releases": staged["releases"],
        "dataset_ref": staged["dataset_ref"],
        "study_id": None,
        "reproducible": None,
    }
    if not do_admit:
        # Stage-only (operator signs out-of-band, then resumes): no study is run yet.
        report["stage_only"] = True
        return report

    env = environ if environ is not None else {_cfg.ENV_DATA_ROOT: str(dest_root)}
    study, provenance = _ds.submit_study_from_dataset(
        user, dataset_ref=staged["dataset_ref"], calendar_pinstore_path=calendar_pinstore_path,
        idempotency_key=idempotency_key, spec=spec, environ=env)

    rep = _api.reproduce(study)
    reproducible = (rep.result_digest == study.result_digest
                    and rep.spec_digest == study.spec_digest
                    and rep.input_digest == study.input_digest)

    report.update({
        "study_id": study.pk,
        "owner_id": study.owner_id,
        "verdict": study.verdict,
        "symbol": study.symbol,
        "opportunities": study.opportunities,
        "sessions_covered": study.sessions_covered,
        "result_digest": study.result_digest,
        "reproduce_result_digest": rep.result_digest,
        "reproducible": bool(reproducible),
        "calendar_id": study.calendar_id,
        "calendar_digest": study.calendar_digest,
        "evaluator_revision": study.evaluator_revision,
        "provenance": provenance,
        "coverage": provenance.get("candles"),
    })
    return report
