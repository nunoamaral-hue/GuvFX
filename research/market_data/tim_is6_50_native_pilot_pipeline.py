"""Operator-invoked native XAUUSD pilot pipeline (GuvFX-TIM, ADR-0149, Part 46). DARK / review-only.

The Django-free data/research half of the single operator command that automates the HTF-pullback
November XAUUSD pilot (the manual steps 2a-5 of
``docs/TIM_HTF_PULLBACK_PILOT_OPERATOR_CHECKLIST.md``):

    preflight  ->  bounded D1/H4/M15 native range read  ->  stage signing inputs
               ->  managed signing (injected seam)       ->  verified admission (x3)

It REUSES the existing, reviewed components unchanged and constructs none of the authority itself:

  * the governed, bounds-enforced read  (:func:`tim_is6_50_xauusd_native_candles.acquire_pilot_native_range`,
    which binds the full pilot scope BEFORE any broker call);
  * the single acquire->stage entry     (:func:`tim_is6_50_xauusd_native_candles.acquire_and_stage_pilot_native`);
  * the operational signature envelope assembler used for a native staged release
    (the injected ``sign_fields`` seam, in production the out-of-band managed host signer, in the fixture
    rehearsal a disposable Ed25519 key -- this module holds NO signing authority and never generates a key);
  * the signed->admitted adapter        (:func:`tim_native_release_adapter.admit_signed_native_release`);
  * the out-of-band calendar pin store   (:mod:`tim_calendar_pin_store`);
  * the pinned trust store               (:mod:`tim_trust_store`).

The Strategy Lab save + reproduce step (owner-scoped, Django-backed) is NOT here -- it lives in
``backtests.tim_is6_50_native_pilot_runner`` so this research module stays Django-free. The ``transport``
and ``sign_fields`` are INJECTED (never constructed here); importing or unit-testing this module performs
no live call and no signature.

Fail-closed and value-blind throughout: every emitted record carries ids, digests, timeframe labels and
counts only -- never a raw price, login, key, or signature byte. All pre-broker scope checks run in
:func:`preflight`; the only broker interaction is the one range read inside
:func:`acquire_stage_sign_admit`, and it is reached only after :func:`preflight` has passed and only when
no complete staged inputs already exist (so a signing/admission retry resumes from the staged files with
NO second broker read, NO duplicate publication, and NO second study).
"""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path

from . import config as _cfg
from . import contracts as _c
from . import tim_calendar_pin_store as _pin
from . import tim_htf_fixture_writer as _fw
from . import tim_is6_50_xauusd_native_candles as _native
from . import tim_native_release_adapter as _adapter
from . import tim_release_signing_v3 as _sig

# bundle slot -> admitted MT5 timeframe label. Mirrors tim_htf_fixture_writer.TF_LABELS and
# backtests.htf_pullback_dataset_api.TF_LABELS (asserted against the staged summary on the fresh path).
_SLOT_TF = {"D": "D1", "H4": "H4", "M15": "M15"}

ED25519_ALGORITHM = "ed25519-v1"


class PilotPipelineError(RuntimeError):
    """A native pilot pipeline step failed its fail-closed, value-blind gate. The message names the
    stage / check class only -- never a price, login, key byte, or signature byte."""


def _release_ids() -> dict:
    """The deterministic per-slot admitted release id -- the same value
    :func:`tim_is6_50_xauusd_native_candles._release_id` stages under. Suffix is the lowercased MT5 label."""
    return {slot: "%s-%s" % (_native.PILOT_NAME, tf.lower()) for slot, tf in _SLOT_TF.items()}


def _staging_dirs(dest_root) -> tuple:
    """(resolved repo-external root Path, {slot: staging_dir Path}). Raises DataRootError via config if
    ``dest_root`` is unset/blank/relative/in-repo (the same guard staging + admission apply)."""
    root = _cfg._validate_root_path(dest_root)
    staging_root = root / "staging"
    rids = _release_ids()
    return root, {slot: staging_root / rids[slot] for slot in _SLOT_TF}


def _slot_staged(staging_dir: Path, slot: str) -> bool:
    """True iff the UNSIGNED v0.4 signing inputs for one slot are all present on disk."""
    stem = "xauusd_%s.parquet" % _SLOT_TF[slot].lower()
    return ((staging_dir / "manifest.json").is_file()
            and (staging_dir / "request.fields.json").is_file()
            and (staging_dir / stem).is_file())


def preflight(*, calendar_pinstore_path, dest_root, signing_key_id, trust_store,
              identity_probe, acceptance_evidence, server_utc_offset_seconds, created_at_utc) -> dict:
    """Run EVERY pre-broker scope check and fail closed before any retrieval can occur. Reads nothing
    from the broker. Returns the approved pilot calendar, the proven-in-bounds per-timeframe range
    requests, and a value-blind checks map. Raises :class:`PilotPipelineError` (or a value-blind
    NativeCandleError / DataRootError) on the first failed gate, naming the check class only.

    Gates, in order (each fails closed before the next):
      1. the exact approved pilot pin -- the supplied out-of-band pin store must contain
         ``PILOT_CALENDAR_ID`` as ``approved`` AND its pinned digest must equal the pinned pilot digest;
      2. the pilot calendar binds by id AND digest (:func:`bind_pilot_calendar`);
      3. the operator-evidence acceptance record passes the same gate admission applies;
      4. the identity probe binds to the pinned #50 identity (offline registry check; no broker call);
      5. the destination root is absolute and repo-external (the staging/admission containment guard);
      6. the managed signing key id is pinned ``active`` in the trust store, ``ed25519-v1``, and valid at
         ``created_at_utc``;
      7. the bounded, date-anchored D1/H4/M15 range requests build and PROVE in-bounds (a wrong/zero
         offset or a span crossing the pinned DST change fails closed here, before any network call).
    """
    checks: dict = {}

    # 1. approved pilot pin (the out-of-band authority) + pinned digest.
    try:
        store = _pin.load(str(calendar_pinstore_path))
    except FileNotFoundError:
        raise PilotPipelineError("preflight/pin_store: approved calendar pin store not found") from None
    except _pin.CalendarPinError as exc:
        raise PilotPipelineError("preflight/pin_store: calendar pin store rejected (%s)" % exc) from None
    entry = store.approved(_native.PILOT_CALENDAR_ID)
    if entry is None:
        raise PilotPipelineError(
            "preflight/pin_not_approved: the pilot calendar is not an approved pin in the supplied store")
    if not hmac.compare_digest(str(entry.get("calendar_digest")), _native.PILOT_CALENDAR_DIGEST):
        raise PilotPipelineError(
            "preflight/pin_digest_mismatch: the approved pin digest is not the pinned pilot digest")
    calendar = entry["calendar"]
    checks["approved_pilot_pin"] = "pass"

    # 2. calendar binds by id + digest (defence in depth over the pin store's own digest check).
    _native.bind_pilot_calendar(calendar)
    checks["calendar_bind"] = "pass"

    # 3. operator-evidence acceptance (same fail-closed gate admission applies).
    _native.assert_native_acceptance(acceptance_evidence)
    checks["acceptance_evidence"] = "pass"

    # 4. identity probe binds to the pinned #50 identity -- offline (registry only), BEFORE any broker call.
    _native.bind_pilot_identity(identity_probe)
    checks["identity_probe"] = "pass"

    # 5. destination root absolute + repo-external.
    try:
        _cfg._validate_root_path(dest_root)
    except _cfg.DataRootError as exc:
        raise PilotPipelineError("preflight/dest_root: %s" % exc) from None
    checks["dest_root"] = "pass"

    # 6. managed signing key is pinned, active, ed25519, and valid at created_at_utc.
    ts_entry = trust_store.resolve(signing_key_id) if trust_store is not None else None
    if ts_entry is None:
        raise PilotPipelineError(
            "preflight/signing_key: signing_key_id is not pinned in the operational trust store")
    if not ts_entry.is_active:
        raise PilotPipelineError("preflight/signing_key: the pinned signing key is not active")
    if ts_entry.algorithm != ED25519_ALGORITHM:
        raise PilotPipelineError("preflight/signing_key: the pinned signing key algorithm is not ed25519-v1")
    if not ts_entry.is_valid_at(created_at_utc):
        raise PilotPipelineError("preflight/signing_key: the pinned signing key is not valid at created_at_utc")
    checks["signing_config"] = "pass"

    # 7. per-timeframe bounded range requests, proven in-bounds (reads nothing).
    requests = _native.build_bounded_native_range_requests(
        calendar=calendar, server_utc_offset_seconds=server_utc_offset_seconds)
    checks["per_timeframe_bounds"] = "pass"

    return {"ok": True, "calendar": calendar, "requests": requests, "checks": checks,
            "release_ids": _release_ids()}


def _sign_staged(staging_dir: Path, *, sign_fields) -> bool:
    """Produce ``manifest.sig.json`` for one staged release via the injected ``sign_fields`` seam, iff it
    is not already signed. Returns True iff this call wrote the signature. Fail-closed: a structurally
    invalid envelope is refused (nothing written). Resume-safe: an existing signature is left untouched."""
    sig_path = staging_dir / "manifest.sig.json"
    if sig_path.is_file():
        return False
    if sign_fields is None:
        raise PilotPipelineError(
            "sign: a release needs signing but no signer was provided (stage-only, or sign out-of-band "
            "then resume)")
    with open(staging_dir / "request.fields.json", encoding="utf-8") as fh:
        fields = json.load(fh)
    envelope = sign_fields(fields)
    if not isinstance(envelope, dict):
        raise PilotPipelineError("sign: the signer did not return a signature envelope object")
    # Structural, fail-closed: exact key set, operational ed25519 (128-hex), detached, key_validity window.
    _sig.validate_release_signature_v3(envelope)
    # Write atomically-ish (temp then replace) so a crash cannot leave a half-written signature that a
    # later resume would mistake for a complete one.
    tmp = staging_dir / "manifest.sig.json.tmp"
    tmp.write_bytes(_c.canonical_json_bytes(envelope))
    tmp.replace(sig_path)
    return True


def _already_admitted(admitted_dir: Path) -> bool:
    """True iff ``admitted_dir`` holds a complete admitted release whose on-disk parquet matches its
    admission manifest digest -- so a resume can skip re-admission without a duplicate publication."""
    man = admitted_dir / _fw.ADMISSION_MANIFEST_NAME
    pq = admitted_dir / _fw.ADMITTED_PARQUET_NAME
    if not (man.is_file() and pq.is_file()):
        return False
    try:
        m = json.loads(man.read_text(encoding="utf-8"))
        cp = m.get("canonical_parquet") if isinstance(m, dict) else None
        want = cp.get("sha256") if isinstance(cp, dict) else None
        return isinstance(want, str) and hashlib.sha256(pq.read_bytes()).hexdigest() == want
    except (ValueError, OSError):
        return False


def acquire_stage_sign_admit(*, calendar, transport, identity_probe, acceptance_evidence, dest_root,
                             signing_key_id, contract_bundle_digest, validator_bundle_digest,
                             created_at_utc, key_validity, server_utc_offset_seconds, timeout_s,
                             sign_fields=None, trust_store=None, resume=False,
                             do_sign=True, do_admit=True) -> dict:
    """Run read -> stage -> sign -> admit under one fail-closed boundary, with resume.

    THE single broker interaction is the one bounded range read inside
    :func:`tim_is6_50_xauusd_native_candles.acquire_pilot_native_range`, and it happens ONLY when no
    complete staged inputs already exist. So:
      * a fresh run (no staging) reads once, then stages, signs and admits;
      * a resume (``resume=True``) REQUIRES complete staged inputs and NEVER touches the broker -- it
        signs any unsigned releases and admits any un-admitted ones from the files on disk;
      * an incidental rerun that finds complete staging also skips the read (idempotent).

    ``sign_fields`` is the injected managed-signer seam: ``fields(dict) -> envelope(dict)``. In production
    it invokes the out-of-band audited host signer; in the fixture rehearsal it wraps a disposable key.
    ``do_sign`` / ``do_admit`` let the operator stage only (then sign out-of-band) and resume to admit.

    Returns a value-blind summary: the ``dataset_ref`` (slot -> admitted release id) the Strategy Lab
    runner consumes, whether the broker read ran, per-release signed/admitted booleans, and the read's
    value-blind provenance (or ``None`` on a resume)."""
    root, staging_dirs = _staging_dirs(dest_root)
    release_ids = _release_ids()
    staging_complete = all(_slot_staged(staging_dirs[s], s) for s in _SLOT_TF)

    read_performed = False
    read_provenance = None
    if not staging_complete:
        if resume:
            raise PilotPipelineError(
                "resume: complete staged inputs are required to resume (refusing to read the broker)")
        # ---- THE single broker interaction (bounds + identity enforced before any page is accepted) ----
        read = _native.acquire_pilot_native_range(
            calendar=calendar, server_utc_offset_seconds=server_utc_offset_seconds,
            identity_probe=identity_probe, transport=transport, timeout_s=timeout_s)
        read_performed = True
        read_provenance = read["provenance"]
        staged = _native.acquire_and_stage_pilot_native(
            read["native_by_tf"], dest_root, calendar=calendar, acceptance_evidence=acceptance_evidence,
            identity_probe=identity_probe, signing_key_id=signing_key_id,
            contract_bundle_digest=contract_bundle_digest, validator_bundle_digest=validator_bundle_digest,
            created_at_utc=created_at_utc, key_validity=key_validity)
        # Defensive: the staged release ids must equal the deterministic ones we resume against.
        for slot in _SLOT_TF:
            if staged["releases"][slot]["release_id"] != release_ids[slot]:
                raise PilotPipelineError("stage: staged release id does not match the deterministic id")

    signed_this_run: dict = {}
    if do_sign:
        for slot in _SLOT_TF:
            signed_this_run[slot] = _sign_staged(staging_dirs[slot], sign_fields=sign_fields)
    else:
        signed_this_run = {slot: False for slot in _SLOT_TF}

    admitted_this_run: dict = {}
    dataset_ref: dict = {}
    admitted_root = root / "admitted"
    for slot in _SLOT_TF:
        rid = release_ids[slot]
        dataset_ref[slot] = rid
        if not do_admit:
            admitted_this_run[slot] = False
            continue
        if _already_admitted(admitted_root / rid):
            admitted_this_run[slot] = False
            continue
        # Verified admission: signature verified vs the pinned trust store, parquet re-hashed, scope +
        # repo-external dest enforced. Writes nothing on failure.
        _adapter.admit_signed_native_release(
            str(staging_dirs[slot]), str(dest_root), name=rid, trust_store=trust_store)
        admitted_this_run[slot] = True

    return {
        "dataset_ref": dataset_ref,
        "dest_root": str(dest_root),
        "read_performed": read_performed,
        "read_provenance": read_provenance,
        "releases": {slot: {"release_id": release_ids[slot],
                            "staging_dir": str(staging_dirs[slot]),
                            "signed_this_run": signed_this_run[slot],
                            "admitted_this_run": admitted_this_run[slot]}
                     for slot in _SLOT_TF},
    }
