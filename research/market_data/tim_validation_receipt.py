"""TIM authenticated VALIDATION RECEIPT v1 — the trusted validator attests an unsigned candidate.

Why this exists. The producer batch-signer gate (producer repo
``nunoamaral-hue/guvfx-windows-history-agent`` PR #28, ``feat/tim-batch-signer-policy-gate``) signs a
routine historical batch only if "a validation receipt bound to this release reports ``accepted:true``".
That gate re-verifies the candidate, but the receipt itself was only *bound* (by manifest digest), not
*authenticated*: anyone who can place a file next to the candidate could write ``{"accepted": true, ...}``
with the correct manifest digest and clear the gate. That is the receipt's own adversarial review's HIGH
"unbound validation-receipt bypass" — closed on the binding axis there, still open on the authenticity
axis. This module closes the authenticity axis: a receipt is a **detached Ed25519 signature by the trusted
validator** over the candidate's identity, so only the validator — never a requester — can issue one.

Trust direction (the key point). For a *release signature* the **producer signs** and **TIM verifies**
(``tim_release_signing_v3``, ADR-0070). For a *validation receipt* the direction is **reversed**: the
**trusted validator (TIM) signs** the receipt and the **producer verifies** it before signing. The two
credentials are distinct and point in opposite directions, so neither party can perform the other's step:
the validator attests validation but cannot sign releases; the producer signs releases but only once the
validator has attested. A requester holds neither private key.

What this module ships (and deliberately does NOT):
  * ``receipt_signing_material_v1`` — the exact, domain-separated, NUL-joined bytes the validator signs
    and the producer verifies. A distinct domain separator (``GUVFX-TIM-VALIDATION-RECEIPT-v1``) makes a
    release signature and a receipt non-interchangeable. Never contains secret material.
  * ``validate_receipt_envelope`` — strict, closed-world, value-blind structural validation.
  * ``verify_receipt`` / ``verify_receipt_detailed`` — fail-closed verification against a PINNED validator
    trust store (``tim_trust_store.TrustStore`` of the validator's PUBLIC key), binding the receipt to the
    candidate's manifest digest and release id. This is the logic the producer gate mirrors.
  * ``issue_validation_receipt`` — the validator side. It independently validates the candidate, then
    signs the receipt via an **injected** ``sign`` callable. There is NO key generation and NO signing
    primitive here (same hard boundary as ``tim_ed25519``): the validator's private key lives in
    out-of-band custody and is injected; in tests a disposable key is injected. No private key, seed,
    password or token is ever stored, loaded or accepted in this repository.

Operational issuance is a separate, Sponsor-gated provisioning step: until the producer pins the
validator's public key out-of-band, the authenticated-receipt path is dark (a producer verify fails closed
with ``unknown_validator_key``). No real/operational validator key is selected or held in the repository.
"""
from __future__ import annotations

import hmac
import re

from .contracts import ContractError, ProhibitedKeyError, SHA256_RE, SLUG_RE, sha256_hex
from .tim_contracts_v0_3 import (
    _const,
    _exact_keys,
    _instant,
    _no_prohibited,
    _reject_control_strings,
    _str,
    _str_array,
)
from .tim_ed25519 import ed25519_verify

# ---- protocol constants -------------------------------------------------------------------------
DOMAIN_SEPARATOR_V1 = "GUVFX-TIM-VALIDATION-RECEIPT-v1"
RECEIPT_SCHEMA_VERSION = "1.0"
RECEIPT_TYPE = "validation"
ACCEPTED_VERDICT = "accepted"

ED25519_ALGORITHM = "ed25519-v1"
KNOWN_ALGORITHMS = (ED25519_ALGORITHM,)
_SIG_VALUE_HEXLEN = {ED25519_ALGORITHM: 128}  # Ed25519 = 64 bytes = 128 lowercase hex
_HEX_RE = re.compile(r"^[0-9a-f]+$")

RECEIPT_FIELDS = ("schema_version", "domain_separator", "receipt_type", "release_id", "manifest_digest",
                  "verdict", "validator_identity", "algorithm", "signing_key_id", "public_key_fingerprint",
                  "signature_scheme", "signature_value", "created_at_utc", "key_validity", "limitations")

# The field order the signed material binds (also pinned in the cross-repo receipt lock).
MATERIAL_FIELD_ORDER = ("domain_separator", "algorithm", "receipt_type", "release_id", "manifest_digest",
                        "verdict", "validator_identity", "signing_key_id", "public_key_fingerprint",
                        "created_at_utc")

# ---- value-blind verification reason codes ------------------------------------------------------
R_OK = "ok"
R_ENVELOPE = "invalid_receipt_envelope"
R_MANIFEST_DIGEST = "manifest_digest_mismatch"
R_RELEASE_MISMATCH = "release_id_mismatch"
R_NOT_ACCEPTED = "verdict_not_accepted"
R_UNKNOWN_ALGORITHM = "unknown_algorithm"
R_TRUST_STORE_UNAVAILABLE = "validator_trust_store_unavailable"
R_UNKNOWN_KEY = "unknown_validator_key"
R_KEY_ALGORITHM = "key_algorithm_mismatch"
R_KEY_REVOKED = "validator_key_revoked"
R_FINGERPRINT = "validator_fingerprint_mismatch"
R_KEY_WINDOW = "validator_key_not_valid_at_created_at"
R_SIGNATURE = "receipt_signature_invalid"

VALUE_BLIND_REASONS = (
    R_OK, R_ENVELOPE, R_MANIFEST_DIGEST, R_RELEASE_MISMATCH, R_NOT_ACCEPTED, R_UNKNOWN_ALGORITHM,
    R_TRUST_STORE_UNAVAILABLE, R_UNKNOWN_KEY, R_KEY_ALGORITHM, R_KEY_REVOKED, R_FINGERPRINT,
    R_KEY_WINDOW, R_SIGNATURE,
)


class ReceiptRefused(Exception):
    """The validator refuses to issue a receipt for a candidate. Value-blind: carries a fixed ``reason``
    label (never candidate bytes, key bytes, paths or secrets)."""
    __slots__ = ("reason",)

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class VerifyResult(object):
    """A value-blind verification outcome: ``ok`` (bool) and a fixed ``reason`` label."""
    __slots__ = ("ok", "reason")

    def __init__(self, ok, reason):
        self.ok = bool(ok)
        self.reason = reason

    def __bool__(self):
        return self.ok

    def __repr__(self):
        return "VerifyResult(ok=%r, reason=%r)" % (self.ok, self.reason)


def receipt_signing_material_v1(*, algorithm, release_id, manifest_digest, verdict, validator_identity,
                                signing_key_id, public_key_fingerprint, created_at_utc) -> bytes:
    """The exact bytes the validator signs (and the producer verifies). Domain-separated, NUL-joined, and
    binding the protocol version via the domain separator, the algorithm, the receipt type, the full
    candidate identity (release id + manifest digest), the verdict, the validator identity/key, and the
    issue time. A distinct domain separator makes a release signature and a receipt non-interchangeable.
    Never contains secret material. The field order is pinned in ``tim_receipt_cross_repo_lock.json``."""
    parts = {
        "domain_separator": DOMAIN_SEPARATOR_V1, "algorithm": algorithm, "receipt_type": RECEIPT_TYPE,
        "release_id": release_id, "manifest_digest": manifest_digest, "verdict": verdict,
        "validator_identity": validator_identity, "signing_key_id": signing_key_id,
        "public_key_fingerprint": public_key_fingerprint, "created_at_utc": created_at_utc}
    return b"\x00".join(parts[name].encode("utf-8") for name in MATERIAL_FIELD_ORDER)


def _material_from_envelope(receipt) -> bytes:
    return receipt_signing_material_v1(
        algorithm=receipt["algorithm"], release_id=receipt["release_id"],
        manifest_digest=receipt["manifest_digest"], verdict=receipt["verdict"],
        validator_identity=receipt["validator_identity"], signing_key_id=receipt["signing_key_id"],
        public_key_fingerprint=receipt["public_key_fingerprint"], created_at_utc=receipt["created_at_utc"])


def validate_receipt_envelope(obj) -> None:
    """Structurally validate a v1 receipt envelope. Raises ContractError/ProhibitedKeyError on any defect.
    Closed-world: an unknown algorithm, a wrong-length ``signature_value`` for the algorithm, a non-accepted
    verdict, or a missing key-validity window for the operational algorithm is rejected."""
    _no_prohibited(obj, "validation_receipt")
    _reject_control_strings(obj, "validation_receipt")
    _exact_keys(obj, RECEIPT_FIELDS, "validation_receipt")
    _const(obj, "schema_version", "validation_receipt", RECEIPT_SCHEMA_VERSION)
    _const(obj, "domain_separator", "validation_receipt", DOMAIN_SEPARATOR_V1)
    _const(obj, "receipt_type", "validation_receipt", RECEIPT_TYPE)
    _str(obj, "release_id", "validation_receipt", regex=SLUG_RE, max_len=64)
    _str(obj, "manifest_digest", "validation_receipt", regex=SHA256_RE, min_len=64, max_len=64)
    # Only accepted receipts exist: the validator issues no receipt for a rejected candidate, so a
    # "rejected" verdict is not a valid receipt (a verdict downgrade cannot be laundered into a receipt).
    _const(obj, "verdict", "validation_receipt", ACCEPTED_VERDICT)
    _str(obj, "validator_identity", "validation_receipt", regex=SLUG_RE, max_len=64)
    algorithm = _str(obj, "algorithm", "validation_receipt", max_len=64)
    if algorithm not in KNOWN_ALGORITHMS:
        raise ContractError("validation_receipt: unknown algorithm %r (unknown_algorithm)" % algorithm)
    _str(obj, "signing_key_id", "validation_receipt", regex=SLUG_RE, max_len=64)
    _str(obj, "public_key_fingerprint", "validation_receipt", regex=SHA256_RE, min_len=64, max_len=64)
    _const(obj, "signature_scheme", "validation_receipt", "detached")
    sig_value = _str(obj, "signature_value", "validation_receipt", max_len=256)
    expect_len = _SIG_VALUE_HEXLEN[algorithm]
    if len(sig_value) != expect_len or not _HEX_RE.match(sig_value):
        raise ContractError(
            "validation_receipt: signature_value must be %d lowercase hex for algorithm %r"
            % (expect_len, algorithm))
    _instant(obj["created_at_utc"], "created_at_utc", "validation_receipt")
    kv = obj["key_validity"]
    if kv is None:
        raise ContractError("validation_receipt: an operational algorithm requires a key_validity window")
    _exact_keys(kv, ("not_before_utc", "not_after_utc"), "validation_receipt.key_validity")
    nb = _instant(kv["not_before_utc"], "not_before_utc", "validation_receipt.key_validity")
    na = _instant(kv["not_after_utc"], "not_after_utc", "validation_receipt.key_validity")
    if na < nb:
        raise ContractError("validation_receipt.key_validity: not_after_utc must be >= not_before_utc")
    _str_array(obj, "limitations", "validation_receipt")


def verify_receipt_detailed(receipt, candidate_manifest_bytes, *, validator_trust_store,
                            expected_release_id=None) -> VerifyResult:
    """Fail-closed verification returning a value-blind ``VerifyResult`` — the check the producer gate runs.

    ``validator_trust_store`` is a ``tim_trust_store.TrustStore`` of the validator's PUBLIC key and is
    REQUIRED: the public key is resolved from it, never from the receipt. ``candidate_manifest_bytes`` is the
    bytes of the candidate's unsigned manifest the producer is about to sign — the receipt's ``manifest_digest``
    must equal its sha256 (so a changed candidate is rejected). ``expected_release_id``, when given, must equal
    the receipt's ``release_id`` (so a receipt cannot be reused against a different release)."""
    if validator_trust_store is None:
        return VerifyResult(False, R_TRUST_STORE_UNAVAILABLE)
    try:
        validate_receipt_envelope(receipt)
    except (ContractError, ProhibitedKeyError):
        return VerifyResult(False, R_ENVELOPE)

    # Candidate binding: the receipt must attest THIS candidate's manifest, by content.
    if sha256_hex(bytes(candidate_manifest_bytes)) != receipt["manifest_digest"]:
        return VerifyResult(False, R_MANIFEST_DIGEST)
    # Reuse guard: a receipt is bound to one release id; it cannot be presented for another.
    if expected_release_id is not None and receipt["release_id"] != expected_release_id:
        return VerifyResult(False, R_RELEASE_MISMATCH)
    # Defense in depth (the envelope already pins verdict == accepted).
    if receipt["verdict"] != ACCEPTED_VERDICT:
        return VerifyResult(False, R_NOT_ACCEPTED)

    algorithm = receipt["algorithm"]
    if algorithm not in KNOWN_ALGORITHMS:
        return VerifyResult(False, R_UNKNOWN_ALGORITHM)

    entry = validator_trust_store.resolve(receipt["signing_key_id"])
    if entry is None:
        return VerifyResult(False, R_UNKNOWN_KEY)
    if entry.algorithm != algorithm:
        return VerifyResult(False, R_KEY_ALGORITHM)
    if not entry.is_active:
        return VerifyResult(False, R_KEY_REVOKED)
    # The public key used for verification comes from the PINNED store. Its fingerprint must match the
    # receipt's (the fingerprint is also bound into the signed material, so a mismatch cannot produce a
    # valid signature anyway — this is an explicit, early, value-blind rejection).
    if not hmac.compare_digest(entry.public_key_fingerprint, receipt["public_key_fingerprint"]):
        return VerifyResult(False, R_FINGERPRINT)
    if not entry.is_valid_at(receipt["created_at_utc"]):
        return VerifyResult(False, R_KEY_WINDOW)
    try:
        sig_bytes = bytes.fromhex(receipt["signature_value"])
    except ValueError:
        return VerifyResult(False, R_SIGNATURE)
    material = _material_from_envelope(receipt)
    ok = ed25519_verify(entry.public_key_bytes, material, sig_bytes)
    return VerifyResult(ok, R_OK if ok else R_SIGNATURE)


def verify_receipt(receipt, candidate_manifest_bytes, *, validator_trust_store,
                   expected_release_id=None) -> bool:
    """Boolean fail-closed verify. See ``verify_receipt_detailed`` for the value-blind reason code."""
    return verify_receipt_detailed(
        receipt, candidate_manifest_bytes, validator_trust_store=validator_trust_store,
        expected_release_id=expected_release_id).ok


def issue_validation_receipt(*, release_id, manifest_bytes, validator_identity, signing_key_id,
                             public_key_fingerprint, created_at_utc, key_validity, sign,
                             validate_candidate=None, limitations=()) -> dict:
    """The VALIDATOR side: independently validate the candidate, then issue a signed, accepted receipt.

    ``sign`` is a REQUIRED injected callable ``(material: bytes) -> signature_bytes`` holding the validator's
    private key out-of-band (a disposable key in tests). This module never holds or generates a key: a
    requester who lacks ``sign`` cannot mint a receipt that verifies.

    ``validate_candidate``, when given, is the validator's independent check ``(manifest_bytes) -> (ok, reason)``;
    a non-accepting result raises ``ReceiptRefused`` and NO receipt is issued (so a receipt exists only after
    the validator independently accepted the candidate). ``manifest_bytes`` is the candidate's unsigned
    manifest, whose sha256 is bound as ``manifest_digest``.
    """
    if sign is None:
        raise TypeError("issue_validation_receipt requires an injected 'sign' callable (no key is held here)")
    manifest_bytes = bytes(manifest_bytes)
    manifest_digest = sha256_hex(manifest_bytes)

    if validate_candidate is not None:
        ok, reason = validate_candidate(manifest_bytes)
        if not ok:
            raise ReceiptRefused(reason)

    material = receipt_signing_material_v1(
        algorithm=ED25519_ALGORITHM, release_id=release_id, manifest_digest=manifest_digest,
        verdict=ACCEPTED_VERDICT, validator_identity=validator_identity, signing_key_id=signing_key_id,
        public_key_fingerprint=public_key_fingerprint, created_at_utc=created_at_utc)
    signature = sign(material)
    if not isinstance(signature, (bytes, bytearray)) or len(signature) != 64:
        raise ReceiptRefused("signer_produced_invalid_signature")

    receipt = {
        "schema_version": RECEIPT_SCHEMA_VERSION, "domain_separator": DOMAIN_SEPARATOR_V1,
        "receipt_type": RECEIPT_TYPE, "release_id": release_id, "manifest_digest": manifest_digest,
        "verdict": ACCEPTED_VERDICT, "validator_identity": validator_identity, "algorithm": ED25519_ALGORITHM,
        "signing_key_id": signing_key_id, "public_key_fingerprint": public_key_fingerprint,
        "signature_scheme": "detached", "signature_value": bytes(signature).hex(),
        "created_at_utc": created_at_utc,
        "key_validity": {"not_before_utc": key_validity["not_before_utc"],
                         "not_after_utc": key_validity["not_after_utc"]},
        "limitations": list(limitations)}
    # Self-check before returning: a malformed envelope (e.g. a bad instant) fails closed here, not at the
    # producer. This never masks a forgery — the signature still binds the material.
    validate_receipt_envelope(receipt)
    return receipt
