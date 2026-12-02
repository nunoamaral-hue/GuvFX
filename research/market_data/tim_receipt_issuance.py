"""TIM operator-invoked VALIDATION-RECEIPT ISSUANCE entry point (GFX-TIM-GO2E-RECEIPT-ISSUE).

Why this exists. The authenticated validation receipt (``tim_validation_receipt``, merged dark) ships the
*primitive* — ``issue_validation_receipt`` signs a receipt via an injected signer, and the producer gate
verifies it against the pinned validator PUBLIC key. Packet CC (part 7) named the remaining wiring: *"an
operational issuance entry that injects that key into ``issue_validation_receipt`` for admitted candidates
(no operational caller exists in the repo today)."* This module is that caller: an **operator-invoked entry
point** that **independently validates an unsigned candidate** and issues an authenticated Ed25519 receipt
**only if that validation passes**.

What it does (and deliberately does NOT):
  * The operator CLI runs the FULL pre-signing validation over the candidate release DIRECTORY
    (``pre_signing_candidate_verdict`` -> ``tim_session_consumer.validate_unsigned_candidate_v0_4``, the
    pre-signing subset shared with the consumer so the two paths cannot drift): manifest schema, the
    candidate's file AND evidence digests (every referenced file re-hashed), the APPROVED calendar, coverage
    recomputation and the quality report must all pass. An altered or removed referenced Parquet or evidence
    file refuses the candidate. The verdict is derived from the candidate, never from a caller-supplied
    acceptance claim: there is no flag, field or sidecar by which a caller can assert "accepted". A candidate
    that fails validation yields NO receipt and the signer is never invoked. (``default_candidate_verdict`` is
    a lighter manifest-only structural building block, the default of the library ``issue_receipt_for_candidate``
    for callers who hold only a manifest.)
  * It issues by REUSING ``issue_validation_receipt`` (the shared, locked receipt contract) with an
    **injected** ``sign`` callable. There is NO key generation and NO signing primitive here — the same hard
    boundary as ``tim_ed25519`` and ``tim_validation_receipt``. The operational signer is obtained from a
    custody ``signer_provider`` that is **unavailable by default**, so the committed operational path is dark
    and fails closed (``validator_signer_custody_unavailable``) until a validator key is provisioned in
    out-of-band custody and wired in.
  * It does NOT perform signature-inclusive release validation. The receipt is a *pre-signing* attestation of
    the unsigned candidate; verifying the producer's release signature after assembly is a separate,
    downstream step (``tim_session_consumer.consumer_validate_v0_4`` /
    ``tim_release_signing_v3.verify_operational_release_signature_v3``) and is intentionally not folded in
    here.

Value-blind throughout: refusals and CLI output carry fixed reason labels only — never candidate bytes, key
material, file paths or secrets. No private key, seed, password or token is stored, loaded or accepted in
this repository.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys

from . import tim_calendar_pin_store as PIN
from . import tim_session_consumer as CON
from .contracts import ContractError, ProhibitedKeyError, SHA256_RE, SLUG_RE, strict_json_loads
from .tim_contracts_v0_4 import validate_release_manifest
from .tim_contracts import _exact_keys, _instant, _str
from .tim_validation_receipt import (
    DOMAIN_SEPARATOR_V1,
    ReceiptRefused,
    issue_validation_receipt,
)

# ---- value-blind issuance reason codes ----------------------------------------------------------
IR_UNPARSEABLE = "candidate_manifest_unparseable"
IR_INVALID = "candidate_manifest_invalid"
IR_RELEASE_MISMATCH = "candidate_release_id_mismatch"
IR_SIGNING_CONFIG = "invalid_signing_config"
IR_CUSTODY_UNAVAILABLE = "validator_signer_custody_unavailable"
IR_CANDIDATE_UNREADABLE = "candidate_unreadable"
IR_CONFIG_UNREADABLE = "signing_config_unreadable"
IR_CALENDAR_STORE_UNREADABLE = "approved_calendar_store_unreadable"
IR_OUTPUT_UNWRITABLE = "receipt_output_unwritable"

SIGNING_CONFIG_FIELDS = ("validator_identity", "signing_key_id", "public_key_fingerprint",
                         "key_validity", "custody")
CUSTODY_FIELDS = ("mechanism", "reference")


class IssuanceRefused(Exception):
    """The entry point refuses to issue a receipt. Value-blind: carries a fixed ``reason`` label only
    (never candidate bytes, key bytes, paths or secrets)."""
    __slots__ = ("reason",)

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


# ---- independent candidate validation (the verdict the validator derives, not the caller) --------
#
# Two verdicts, both deriving acceptance from the candidate itself (never a caller claim):
#   * ``default_candidate_verdict`` — the manifest STRUCTURAL check (schema + release-id) over the manifest
#     bytes alone. A building block; the default of ``issue_receipt_for_candidate`` for callers who hold only a
#     manifest. It does NOT re-hash the referenced files or recompute coverage.
#   * ``pre_signing_candidate_verdict`` — the FULL pre-signing validation over the whole candidate release
#     DIRECTORY (file + evidence digests, approved calendar, coverage, quality, parquet/ndjson). This is what
#     the operator CLI runs before the signer is called; it reuses the single authority
#     ``tim_session_consumer.validate_unsigned_candidate_v0_4`` shared with the consumer.
# Neither verifies a producer release signature or the READY marker — those signature-inclusive steps run
# separately, downstream, after assembly.
def default_candidate_verdict(manifest_bytes, *, expected_release_id):
    """The manifest STRUCTURAL check over an unsigned candidate manifest's own bytes.

    Returns ``(ok: bool, reason: str)`` — the shape ``issue_validation_receipt`` expects for
    ``validate_candidate``. The verdict is re-derived from the candidate against the FROZEN release-manifest
    contract; it never reads a caller-supplied "accepted"/"verdict" field (the contract is closed-world, so
    such an injected field is itself a validation failure). ``expected_release_id`` is the release id the
    operator declared; the candidate's own ``release_id`` must match it.

    This validates the manifest SCHEMA and release id only — it does NOT re-hash the referenced files or
    recompute coverage/quality. For the operator path use ``pre_signing_candidate_verdict``.
    """
    try:
        manifest = strict_json_loads(bytes(manifest_bytes))
    except (ContractError, ProhibitedKeyError):
        return (False, IR_UNPARSEABLE)
    if not isinstance(manifest, dict):
        return (False, IR_INVALID)
    try:
        validate_release_manifest(manifest)
    except (ContractError, ProhibitedKeyError):
        return (False, IR_INVALID)
    if manifest.get("release_id") != expected_release_id:
        return (False, IR_RELEASE_MISMATCH)
    return (True, "ok")


def pre_signing_candidate_verdict(release_dir, *, calendar_store, expected_release_id):
    """The FULL pre-signing validation over an unsigned candidate release DIRECTORY — the authority the
    operator CLI runs before the receipt signer is called.

    Reuses ``tim_session_consumer.validate_unsigned_candidate_v0_4`` (the pre-signing subset shared with the
    consumer, so the two paths cannot drift): it requires the manifest schema, the candidate's file AND
    evidence digests (every referenced file re-hashed), the APPROVED calendar, coverage recomputation and the
    quality report to pass. An altered or removed referenced Parquet or evidence file refuses the candidate.
    It does NOT verify the producer release signature or the READY marker — those are post-assembly.

    Returns ``(ok, reason)``. ``calendar_store`` is a ``tim_calendar_pin_store.CalendarPinStore`` of APPROVED
    calendars. ``expected_release_id`` must equal the candidate manifest's own ``release_id``.
    """
    result = CON.validate_unsigned_candidate_v0_4(release_dir, calendar_store=calendar_store)
    if not result["accepted"]:
        return (False, result["reason"])
    if result.get("release_id") != expected_release_id:
        return (False, IR_RELEASE_MISMATCH)
    return (True, "ok")


# ---- issuance (reuses the shared receipt contract) ----------------------------------------------
def issue_receipt_for_candidate(*, candidate_manifest_bytes, release_id, validator_identity,
                                signing_key_id, public_key_fingerprint, key_validity, created_at_utc,
                                sign, candidate_verdict=None, limitations=()):
    """Independently validate the unsigned candidate, then — only if it passes — issue an authenticated
    receipt by reusing ``issue_validation_receipt`` with the injected ``sign`` callable.

    ``sign`` is REQUIRED and holds the validator private key out of band (a disposable key in tests); this
    module never holds or generates one. ``candidate_verdict`` defaults to ``default_candidate_verdict`` bound
    to ``release_id``; a non-accepting verdict raises ``IssuanceRefused`` and NO receipt is issued (the signer
    is not invoked). Returns the receipt dict on success.
    """
    if candidate_verdict is None:
        def candidate_verdict(mb):  # noqa: E306  (bound to the operator-declared release id)
            return default_candidate_verdict(mb, expected_release_id=release_id)
    try:
        return issue_validation_receipt(
            release_id=release_id, manifest_bytes=candidate_manifest_bytes,
            validator_identity=validator_identity, signing_key_id=signing_key_id,
            public_key_fingerprint=public_key_fingerprint, created_at_utc=created_at_utc,
            key_validity=key_validity, sign=sign, validate_candidate=candidate_verdict,
            limitations=limitations)
    except ReceiptRefused as exc:
        # The validator refused the candidate (independent check) or the injected signer misbehaved.
        raise IssuanceRefused(exc.reason)
    except (ContractError, ProhibitedKeyError):
        # A malformed signing identity (bad fingerprint/key id/instant) fails the receipt envelope.
        raise IssuanceRefused(IR_SIGNING_CONFIG)


# ---- operator signing configuration (public metadata + a non-secret custody locator) -------------
def validate_signing_config(obj):
    """Structurally validate an operator signing config. It carries only PUBLIC metadata and a non-secret
    custody locator — never a private key. Raises ``IssuanceRefused(IR_SIGNING_CONFIG)`` on any defect."""
    try:
        if not isinstance(obj, dict):
            raise ContractError("signing_config must be an object")
        _exact_keys(obj, SIGNING_CONFIG_FIELDS, "signing_config")
        _str(obj, "validator_identity", "signing_config", regex=SLUG_RE, max_len=64)
        _str(obj, "signing_key_id", "signing_config", regex=SLUG_RE, max_len=64)
        _str(obj, "public_key_fingerprint", "signing_config", regex=SHA256_RE, min_len=64, max_len=64)
        kv = obj["key_validity"]
        _exact_keys(kv, ("not_before_utc", "not_after_utc"), "signing_config.key_validity")
        _instant(kv["not_before_utc"], "not_before_utc", "signing_config.key_validity")
        _instant(kv["not_after_utc"], "not_after_utc", "signing_config.key_validity")
        custody = obj["custody"]
        # Closed-world: the config may carry ONLY public metadata + a non-secret custody locator. A private
        # key, seed, password or token cannot appear here — any extra key is rejected by _exact_keys above.
        _exact_keys(custody, CUSTODY_FIELDS, "signing_config.custody")
        _str(custody, "mechanism", "signing_config.custody", max_len=128)
        _str(custody, "reference", "signing_config.custody", max_len=256)
    except (ContractError, ProhibitedKeyError):
        raise IssuanceRefused(IR_SIGNING_CONFIG)
    return obj


def custody_signer_unavailable(signing_config):
    """The DEFAULT signer provider: no validator key is provisioned in this repository, so the operational
    path is dark and fails closed. A production deployment injects a provider that loads the validator's
    private key from existing out-of-band custody (named, not held, by ``signing_config['custody']``) and
    returns a ``sign(material) -> 64-byte signature`` callable. The producer only ever receives the matching
    PUBLIC key (pinned on its side); the private key never enters this repository."""
    raise IssuanceRefused(IR_CUSTODY_UNAVAILABLE)


def _utc_now_z():
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---- operator CLI --------------------------------------------------------------------------------
def _build_parser():
    p = argparse.ArgumentParser(
        prog="tim-receipt-issuance",
        description=("Operator-invoked: run the FULL pre-signing validation over an unsigned TIM candidate "
                     "release directory (manifest schema + file/evidence digests + approved calendar + "
                     "coverage + quality) and, only if it passes, issue an authenticated Ed25519 validation "
                     "receipt. Dark by default: needs a custody-provisioned validator key. Never verifies a "
                     "release signature or READY marker (those are separate post-assembly steps)."))
    p.add_argument("--candidate-dir", required=True,
                   help="path to the UNSIGNED candidate release directory (holds manifest.json + referenced "
                        "files + session artifacts; NO signature/READY required)")
    p.add_argument("--release-id", required=True, help="the release id the operator is attesting")
    p.add_argument("--signing-config", required=True,
                   help="path to the validator signing config (public metadata + non-secret custody locator)")
    p.add_argument("--calendar-store", required=True,
                   help="path to the APPROVED calendar pin store (the market-open authority; not the release's)")
    p.add_argument("--out", required=True, help="path to write the issued receipt JSON")
    p.add_argument("--created-at", default=None, help="receipt created_at_utc (ISO-8601 Z); default now")
    p.add_argument("--limitation", action="append", default=[], dest="limitations",
                   help="an optional limitation line to record on the receipt (repeatable)")
    # NOTE: there is deliberately NO flag by which a caller may assert acceptance. The verdict comes only
    # from the validator's independent pre-signing validation of the candidate directory.
    return p


def main(argv=None, *, signer_provider=custody_signer_unavailable, clock=_utc_now_z):
    """Operator entry point. Returns 0 on issuance, 2 on a value-blind refusal. Writes the receipt to
    ``--out`` only on success. Never prints candidate bytes, key material or file paths.

    Order: validate the signing config and resolve the custody signer FIRST (so a dark deployment fails closed
    before any candidate work), then run the full pre-signing validation of the candidate directory as the
    receipt's ``candidate_verdict`` (the signer is invoked only if it passes)."""
    args = _build_parser().parse_args(argv)
    try:
        try:
            with open(args.signing_config, "rb") as fh:
                config_bytes = fh.read()
        except OSError:
            raise IssuanceRefused(IR_CONFIG_UNREADABLE)
        try:
            config = strict_json_loads(config_bytes)
        except (ContractError, ProhibitedKeyError):
            raise IssuanceRefused(IR_SIGNING_CONFIG)
        config = validate_signing_config(config)

        # Resolve the custody signer before touching the candidate: a dark deployment stops here.
        sign = signer_provider(config)

        manifest_path = os.path.join(args.candidate_dir, "manifest.json")
        try:
            with open(manifest_path, "rb") as fh:
                manifest_bytes = fh.read()
        except OSError:
            raise IssuanceRefused(IR_CANDIDATE_UNREADABLE)
        try:
            calendar_store = PIN.load(args.calendar_store)
        except Exception:
            raise IssuanceRefused(IR_CALENDAR_STORE_UNREADABLE)

        def _verdict(_manifest_bytes):
            return pre_signing_candidate_verdict(
                args.candidate_dir, calendar_store=calendar_store, expected_release_id=args.release_id)

        created = args.created_at or clock()
        receipt = issue_receipt_for_candidate(
            candidate_manifest_bytes=manifest_bytes, release_id=args.release_id,
            validator_identity=config["validator_identity"], signing_key_id=config["signing_key_id"],
            public_key_fingerprint=config["public_key_fingerprint"], key_validity=config["key_validity"],
            created_at_utc=created, sign=sign, candidate_verdict=_verdict,
            limitations=tuple(args.limitations))

        payload = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
        try:
            with open(args.out, "wb") as fh:
                fh.write(payload)
        except OSError:
            raise IssuanceRefused(IR_OUTPUT_UNWRITABLE)
    except IssuanceRefused as exc:
        sys.stderr.write("issuance-refused: %s\n" % exc.reason)
        return 2
    # Value-blind success line: public identifiers only (no candidate bytes, no key material).
    sys.stdout.write("issued: release_id=%s signing_key_id=%s manifest_digest=%s\n"
                     % (receipt["release_id"], receipt["signing_key_id"], receipt["manifest_digest"]))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
