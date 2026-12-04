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
no complete staged inputs already exist.

Two durable, fail-closed invariants protect that single read and the published release (Part 47):

  * **One-shot acquisition (Part 47 task 1).** Before the first broker call the pipeline atomically claims
    a durable per-root marker (``O_EXCL``). A rerun that finds the marker already claimed but staging
    incomplete -- an interrupted acquisition, or a concurrent start that lost the race -- fails closed with
    a value-blind recovery report and NEVER re-reads the broker; a rerun that finds complete staging skips
    the read and marker entirely (resume / idempotent). The broker is therefore read at most once per
    research root, ever.
  * **Verified admission reuse (Part 47 task 2).** A resume reuses an already-admitted release ONLY after
    re-establishing the full release->admission binding: the staged signed release re-verifies against the
    pinned OPERATIONAL public key, the staged canonical parquet matches its signed digest, and the admitted
    parquet on disk equals that same signed, trust-verified digest. A matching hash recorded inside a local
    admission manifest alone is NOT sufficient; a mismatch is rejected (never silently reused or
    overwritten). The Strategy Lab study stays idempotent on ``(owner, idempotency_key)`` upstream.

So a signing/admission retry resumes from the staged files with NO second broker read, NO duplicate
publication, and NO second study.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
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

# Durable one-shot acquisition marker (Part 47 task 1). A single file at the research root claims the one
# broker read for this pilot. It is value-blind (ids / counts / the signing time only) and, once written,
# never silently removed: a genuine re-acquire is a deliberate operator action (remove the marker + any
# partial staging), never an implicit second read.
ACQUISITION_MARKER_NAME = "acquisition.oneshot.json"
ACQUISITION_MARKER_SCHEMA_ID = "guvfx.tim.native_pilot.acquisition_marker.v1"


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


def _claim_single_acquisition(root: Path, staging_dirs: dict, *, created_at_utc,
                              server_utc_offset_seconds) -> None:
    """Atomically claim the one broker acquisition for this research root, BEFORE any broker call.

    Reached only on the fresh path (staging incomplete and not a resume). Writes
    ``ACQUISITION_MARKER_NAME`` with ``O_EXCL`` so exactly one caller can ever win. If the marker already
    exists, acquisition was already claimed -- an interrupted acquisition or a concurrent start that lost
    the race -- so this FAILS CLOSED with a value-blind recovery report and the broker is NOT read. Raising
    here, before :func:`tim_is6_50_xauusd_native_candles.acquire_pilot_native_range`, is what guarantees at
    most one broker read per root."""
    marker = root / ACQUISITION_MARKER_NAME
    try:
        root.mkdir(parents=True, exist_ok=True)
    except OSError:
        raise PilotPipelineError("acquire/one_shot: cannot prepare the research root for acquisition") from None
    payload = _c.canonical_json_bytes({
        "schema_id": ACQUISITION_MARKER_SCHEMA_ID,
        "pilot": _native.PILOT_NAME,
        "calendar_id": _native.PILOT_CALENDAR_ID,
        "release_ids": _release_ids(),
        "created_at_utc": created_at_utc,
        "server_utc_offset_seconds": int(server_utc_offset_seconds),
    })
    try:
        fd = os.open(str(marker), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        have = [_SLOT_TF[s] for s in _SLOT_TF if _slot_staged(staging_dirs[s], s)]
        missing = [_SLOT_TF[s] for s in _SLOT_TF if not _slot_staged(staging_dirs[s], s)]
        raise PilotPipelineError(
            "acquire/one_shot: this pilot's single acquisition is already claimed (marker present) but "
            "staged inputs are incomplete (%d of %d slots staged: have=%s missing=%s). Refusing a second "
            "broker read -- this is an interrupted acquisition or a concurrent start. Recovery: let a "
            "concurrent acquisition finish and then resume sign/admit, or deliberately remove the "
            "acquisition marker and any partial staging to re-acquire."
            % (len(have), len(_SLOT_TF), ",".join(have) or "none", ",".join(missing) or "none")) from None
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(payload)
    except OSError:
        raise PilotPipelineError("acquire/one_shot: could not persist the acquisition marker") from None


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


def _signed_canonical_parquet(manifest) -> tuple:
    """(relative_path, sha256) of the ONE ``canonical_parquet`` file the staged signed manifest authorises.
    The signed manifest is the authority for which parquet and what digest the admission must carry. Uses
    the adapter's public role constant so the two stay in lock-step. Raises (value-blind) on any defect."""
    files = manifest.get("files") if isinstance(manifest, dict) else None
    entries = ([f for f in files if isinstance(f, dict)
                and f.get("logical_role") == _adapter.CANONICAL_PARQUET_ROLE]
               if isinstance(files, list) else [])
    if len(entries) != 1:
        raise PilotPipelineError(
            "admit/reuse: signed manifest must carry exactly one canonical_parquet file")
    entry = entries[0]
    rel = entry.get("relative_path")
    digest = entry.get("digest")
    value = digest.get("value") if isinstance(digest, dict) else None
    if not (isinstance(rel, str) and rel and not rel.startswith("/") and ".." not in rel.split("/")):
        raise PilotPipelineError("admit/reuse: signed canonical_parquet path is absent or escapes the release dir")
    if not (isinstance(value, str) and len(value) == 64):
        raise PilotPipelineError("admit/reuse: signed canonical_parquet digest is not a sha256 value")
    return rel, value


def _verify_admission_binding(*, staging_dir: Path, admitted_dir: Path, trust_store) -> None:
    """Re-establish the full release->admission binding before an existing admission may be reused.

    A matching hash recorded inside the admitted manifest is NOT sufficient (it is self-consistent, not
    bound to a trusted release). This re-verifies, fail-closed and value-blind:
      1. the STAGED signed release verifies against the pinned OPERATIONAL public key (``trust_store``),
         including the K-7 manifest<->envelope identity bind -- the public key comes only from the store;
      2. the STAGED canonical parquet hashes to its signed digest (the release-to-admission binding the
         adapter asserted at admission time);
      3. the admitted manifest is a ``guvfx.nas_admission.v1`` record whose recorded digest the admitted
         parquet matches, AND that admitted parquet equals the SIGNED, trust-verified digest.
    Returns ``None`` iff the binding holds; otherwise raises :class:`PilotPipelineError`."""
    # 1. staged signed release must verify against the pinned operational trust store.
    man_path = staging_dir / "manifest.json"
    sig_path = staging_dir / "manifest.sig.json"
    try:
        manifest_bytes = man_path.read_bytes()
        manifest = json.loads(manifest_bytes)
        signature = json.loads(sig_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, ValueError):
        raise PilotPipelineError(
            "admit/reuse: staged signed release is missing or unreadable; cannot verify the existing "
            "admission") from None
    result = _sig.verify_operational_release_signature_v3(
        signature, manifest_bytes, trust_store=trust_store, manifest=manifest)
    if not result.ok:
        raise PilotPipelineError(
            "admit/reuse: the staged release does not verify against the pinned operational trust store "
            "(%s); refusing to reuse the admission" % result.reason)

    # 2. staged canonical parquet matches its signed digest (the release-to-admission binding).
    rel, signed_digest = _signed_canonical_parquet(manifest)
    try:
        staged_sha = hashlib.sha256((staging_dir / rel).read_bytes()).hexdigest()
    except (FileNotFoundError, OSError):
        raise PilotPipelineError("admit/reuse: the staged canonical parquet is missing") from None
    if not hmac.compare_digest(staged_sha, signed_digest):
        raise PilotPipelineError("admit/reuse: the staged canonical parquet does not match its signed digest")

    # 3. admitted record: nas_admission.v1, recorded digest matches the admitted bytes, AND the admitted
    #    bytes are the signed, trust-verified release (binding, not mere local self-consistency).
    try:
        adm = json.loads((admitted_dir / _fw.ADMISSION_MANIFEST_NAME).read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, ValueError):
        raise PilotPipelineError("admit/reuse: the admitted manifest is missing or unreadable") from None
    if not (isinstance(adm, dict) and adm.get("schema_id") == _fw.NAS_ADMISSION_SCHEMA_ID):
        raise PilotPipelineError("admit/reuse: the admitted manifest is not a guvfx.nas_admission.v1 record")
    cp = adm.get("canonical_parquet")
    recorded = cp.get("sha256") if isinstance(cp, dict) else None
    try:
        admitted_sha = hashlib.sha256((admitted_dir / _fw.ADMITTED_PARQUET_NAME).read_bytes()).hexdigest()
    except (FileNotFoundError, OSError):
        raise PilotPipelineError("admit/reuse: the admitted parquet is missing") from None
    if not (isinstance(recorded, str) and hmac.compare_digest(recorded, admitted_sha)):
        raise PilotPipelineError("admit/reuse: the admitted parquet does not match its admission manifest digest")
    if not hmac.compare_digest(admitted_sha, signed_digest):
        raise PilotPipelineError(
            "admit/reuse: the admitted parquet is not the signed, trust-verified release (binding mismatch)")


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
        # Durable one-shot claim BEFORE any broker call. An interrupted acquisition or a concurrent start
        # (marker already present, staging incomplete) fails closed here with a recovery report and NO
        # broker read. Winning the atomic claim is the sole gate to the single read below.
        _claim_single_acquisition(root, staging_dirs, created_at_utc=created_at_utc,
                                  server_utc_offset_seconds=server_utc_offset_seconds)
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
        admitted_dir = admitted_root / rid
        present = ((admitted_dir / _fw.ADMISSION_MANIFEST_NAME).is_file()
                   and (admitted_dir / _fw.ADMITTED_PARQUET_NAME).is_file())
        if present:
            # Reuse an existing admission ONLY after re-binding it to the staged, trust-verified release.
            # A self-consistent local hash is NOT enough; a mismatch is rejected (never silently reused or
            # overwritten) so a tampered or stale admission cannot pass as this release's.
            _verify_admission_binding(staging_dir=staging_dirs[slot], admitted_dir=admitted_dir,
                                      trust_store=trust_store)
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
