"""Adversarial tests for the TIM authenticated VALIDATION RECEIPT v1 (GFX-TIM-GO2E-RECEIPT-AUTH).

Stdlib-only, disposable keys, synthetic releases. Proves the authenticity axis the producer PR #28
(nunoamaral-hue/guvfx-windows-history-agent@682f7ec) left for "future hardening": a receipt is a detached
Ed25519 signature by the TRUSTED VALIDATOR, verified by the producer against the validator's PINNED PUBLIC
key, so only the validator — not a requester, not the producer host — can issue one.

The five required proofs:
  1. a valid TIM receipt is ACCEPTED by the producer verifier;
  2. a requester-crafted accepted:true receipt with the CORRECT manifest digest is REJECTED (no validator key);
  3. a CHANGED candidate is REJECTED (manifest-digest binding);
  4. a WRONG validator key is REJECTED (unpinned / revoked);
  5. REUSE of a receipt against ANOTHER release is REJECTED (release-id + content binding).
Plus: the validator credential is isolated from requesters; both repos agree on the receipt format (lock).

The disposable test signer reuses the PRODUCTION verifier's own verified curve arithmetic
(research/market_data/tim_ed25519) and adds ONLY key-derivation + signing — which the production package
deliberately omits (ADR-0070 keeps no signing primitive in-repo). No key here is ever persistent or committed.
"""
import copy
import hashlib
import json
import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_validation_receipt as R  # noqa: E402
from research.market_data import tim_trust_store as TS  # noqa: E402
from research.market_data.contracts import sha256_hex  # noqa: E402
from research.market_data.tim_ed25519 import (  # noqa: E402  (curve internals reused by the test signer)
    _B, _L, _scalarmult, _encodepoint, ed25519_verify, is_acceptable_public_key,
)

LOCK_PATH = os.path.join(REPO_ROOT, "research", "market_data", "trust_store", "tim_receipt_cross_repo_lock.json")

KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
CREATED = "2026-06-01T00:00:00Z"


# ---- disposable, TEST-ONLY Ed25519 signer (RFC 8032), reusing the production curve arithmetic ----
def _sha512(b):
    return hashlib.sha512(b).digest()


def _scalar_and_prefix(seed):
    h = _sha512(seed)
    a = int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    return a, h[32:]


def _ed25519_public_key(seed):
    a, _ = _scalar_and_prefix(seed)
    return _encodepoint(_scalarmult(_B, a))


def _ed25519_sign(seed, message):
    a, prefix = _scalar_and_prefix(seed)
    A = _encodepoint(_scalarmult(_B, a))
    r = int.from_bytes(_sha512(prefix + message), "little") % _L
    Rp = _encodepoint(_scalarmult(_B, r))
    k = int.from_bytes(_sha512(Rp + A + message), "little") % _L
    s = (r + k * a) % _L
    return Rp + s.to_bytes(32, "little")


class _Validator(object):
    """A disposable validator identity: an ephemeral Ed25519 key, a pinned-store entry for its PUBLIC key,
    and a ``sign`` callable that holds the private seed (the only place a secret exists — never in the
    shipped package)."""

    def __init__(self, seed, identity="guvfx_tim_validator", status="active",
                 not_before=KV["not_before_utc"], not_after=KV["not_after_utc"]):
        self.seed = seed
        self.identity = identity
        self.public_key = _ed25519_public_key(seed)
        self.fingerprint = sha256_hex(self.public_key)
        self.signing_key_id = "ed25519-" + self.fingerprint[:32]
        self._entry = {
            "signing_key_id": self.signing_key_id, "algorithm": "ed25519-v1",
            "public_key": self.public_key.hex(), "public_key_fingerprint": self.fingerprint,
            "not_before_utc": not_before, "not_after_utc": not_after, "status": status}

    def sign(self, material):
        return _ed25519_sign(self.seed, material)

    def store(self):
        """A producer-side validator trust store that pins THIS validator's public key."""
        return TS.from_dict({"schema_version": "1.0", "keys": [self._entry]})


def _candidate_manifest(release_id="rel_test_m1", extra=b""):
    """Synthetic unsigned candidate manifest bytes (content-addressed by sha256)."""
    return json.dumps({"release_id": release_id, "synthetic": True, "bars": 42},
                      sort_keys=True).encode("utf-8") + extra


def _accepts(_manifest_bytes):
    return True, "ok"


def _issue(validator, release_id="rel_test_m1", manifest_bytes=None, created=CREATED, validate=_accepts):
    if manifest_bytes is None:
        manifest_bytes = _candidate_manifest(release_id)
    return R.issue_validation_receipt(
        release_id=release_id, manifest_bytes=manifest_bytes, validator_identity=validator.identity,
        signing_key_id=validator.signing_key_id, public_key_fingerprint=validator.fingerprint,
        created_at_utc=created, key_validity=dict(KV), sign=validator.sign, validate_candidate=validate)


class TestTestSignerIsReal(unittest.TestCase):
    """Guard against a decorative harness: the disposable signer must produce signatures the PRODUCTION
    verify-only path accepts, over a full-order key the trust store will pin."""

    def test_signer_roundtrips_with_production_verifier(self):
        v = _Validator(b"seed-roundtrip-" + b"0" * 18)
        self.assertTrue(is_acceptable_public_key(v.public_key))
        msg = b"GUVFX-TIM-VALIDATION-RECEIPT-v1\x00payload"
        self.assertTrue(ed25519_verify(v.public_key, msg, v.sign(msg)))
        self.assertFalse(ed25519_verify(v.public_key, msg + b"x", v.sign(msg)))  # tamper rejected


class TestProofs(unittest.TestCase):
    # ---- Proof 1 ----
    def test_valid_receipt_accepted_by_producer(self):
        v = _Validator(b"seed-validator-1" + b"0" * 16)
        mb = _candidate_manifest("rel_test_m1")
        receipt = _issue(v, "rel_test_m1", mb)
        res = R.verify_receipt_detailed(receipt, mb, validator_trust_store=v.store(),
                                        expected_release_id="rel_test_m1")
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(res.reason, R.R_OK)

    # ---- Proof 2 ----
    def test_requester_forged_accepted_receipt_with_correct_digest_rejected(self):
        v = _Validator(b"seed-validator-2" + b"0" * 16)
        requester = _Validator(b"seed-requester-2" + b"0" * 16, identity="some_requester")
        mb = _candidate_manifest("rel_test_m1")
        digest = sha256_hex(mb)

        # (a) Requester mints a structurally valid, accepted:true receipt with the CORRECT manifest digest,
        #     signed with THEIR OWN key (they have no validator key). The producer pins only the validator.
        forged_own = _issue(requester, "rel_test_m1", mb)
        self.assertEqual(forged_own["manifest_digest"], digest)       # digest is correct...
        self.assertEqual(forged_own["verdict"], "accepted")           # ...and it says accepted...
        res_a = R.verify_receipt_detailed(forged_own, mb, validator_trust_store=v.store(),
                                          expected_release_id="rel_test_m1")
        self.assertFalse(res_a.ok)                                    # ...but it is rejected.
        self.assertEqual(res_a.reason, R.R_UNKNOWN_KEY)               # (reason label: "unknown_validator_key")

        # (b) Requester IMPERSONATES the validator: copies the validator's signing_key_id + fingerprint, keeps
        #     the correct digest + accepted, and forges the signature with their own key. The signature does
        #     not verify against the PINNED validator public key.
        forged_impersonation = copy.deepcopy(forged_own)
        forged_impersonation["signing_key_id"] = v.signing_key_id
        forged_impersonation["public_key_fingerprint"] = v.fingerprint
        material = R._material_from_envelope(forged_impersonation)
        forged_impersonation["signature_value"] = requester.sign(material).hex()
        res_b = R.verify_receipt_detailed(forged_impersonation, mb, validator_trust_store=v.store(),
                                          expected_release_id="rel_test_m1")
        self.assertFalse(res_b.ok)
        self.assertEqual(res_b.reason, R.R_SIGNATURE)

    # ---- Proof 3 ----
    def test_changed_candidate_rejected(self):
        v = _Validator(b"seed-validator-3" + b"0" * 16)
        mb = _candidate_manifest("rel_test_m1")
        receipt = _issue(v, "rel_test_m1", mb)
        changed = _candidate_manifest("rel_test_m1", extra=b"  ")  # one byte of difference -> new digest
        self.assertNotEqual(sha256_hex(mb), sha256_hex(changed))
        res = R.verify_receipt_detailed(receipt, changed, validator_trust_store=v.store(),
                                        expected_release_id="rel_test_m1")
        self.assertFalse(res.ok)
        self.assertEqual(res.reason, R.R_MANIFEST_DIGEST)

    # ---- Proof 4 ----
    def test_wrong_validator_key_rejected(self):
        signer = _Validator(b"seed-wrong-key-4" + b"0" * 16)   # signs correctly...
        pinned = _Validator(b"seed-pinned-4444" + b"0" * 16)   # ...but the producer pins a DIFFERENT key
        mb = _candidate_manifest("rel_test_m1")
        receipt = _issue(signer, "rel_test_m1", mb)
        res = R.verify_receipt_detailed(receipt, mb, validator_trust_store=pinned.store(),
                                        expected_release_id="rel_test_m1")
        self.assertFalse(res.ok)
        self.assertEqual(res.reason, R.R_UNKNOWN_KEY)

        # And a pinned-but-REVOKED validator key is positively rejected (not merely unknown).
        revoked = _Validator(b"seed-revoked-4444" + b"0" * 15, status="revoked")
        receipt2 = _issue(revoked, "rel_test_m1", mb)
        res2 = R.verify_receipt_detailed(receipt2, mb, validator_trust_store=revoked.store(),
                                         expected_release_id="rel_test_m1")
        self.assertFalse(res2.ok)
        self.assertEqual(res2.reason, R.R_KEY_REVOKED)

    # ---- Proof 5 ----
    def test_receipt_reuse_against_another_release_rejected(self):
        v = _Validator(b"seed-validator-5" + b"0" * 16)
        mb1 = _candidate_manifest("rel_r1")
        receipt_r1 = _issue(v, "rel_r1", mb1)
        # Valid for its own release...
        self.assertTrue(R.verify_receipt(receipt_r1, mb1, validator_trust_store=v.store(),
                                         expected_release_id="rel_r1"))
        # ...but replayed against a different release id -> rejected on the id binding.
        res_id = R.verify_receipt_detailed(receipt_r1, mb1, validator_trust_store=v.store(),
                                           expected_release_id="rel_r2")
        self.assertFalse(res_id.ok)
        self.assertEqual(res_id.reason, R.R_RELEASE_MISMATCH)
        # ...and replayed against a different CANDIDATE (different content) -> rejected on the digest binding.
        mb2 = _candidate_manifest("rel_r2")
        res_content = R.verify_receipt_detailed(receipt_r1, mb2, validator_trust_store=v.store(),
                                                expected_release_id="rel_r1")
        self.assertFalse(res_content.ok)
        self.assertEqual(res_content.reason, R.R_MANIFEST_DIGEST)


class TestCredentialIsolationAndIssuance(unittest.TestCase):
    def test_issue_requires_injected_signer_no_key_in_module(self):
        # The module cannot sign on its own: issuance requires an injected signer.
        with self.assertRaises(TypeError):
            R.issue_validation_receipt(
                release_id="rel_test_m1", manifest_bytes=_candidate_manifest(),
                validator_identity="guvfx_tim_validator", signing_key_id="ed25519-" + "a" * 32,
                public_key_fingerprint="a" * 64, created_at_utc=CREATED, key_validity=dict(KV),
                sign=None)
        # No private key / seed material is defined at module scope.
        import inspect
        src = inspect.getsource(R)
        for forbidden in ("PRIVATE KEY", "private_key =", "seed =", "-----BEGIN"):
            self.assertNotIn(forbidden, src)

    def test_requester_with_only_verifier_and_public_store_cannot_mint(self):
        # A "requester" context has the verifier + the public trust store but NOT the validator signer.
        v = _Validator(b"seed-isolation-6" + b"0" * 16)
        store = v.store()           # public key only
        mb = _candidate_manifest("rel_test_m1")
        # Any accepted receipt they assemble without the validator's private key fails to verify.
        requester = _Validator(b"seed-req-iso-6666" + b"0" * 15, identity="requester")
        crafted = _issue(requester, "rel_test_m1", mb)
        self.assertFalse(R.verify_receipt(crafted, mb, validator_trust_store=store,
                                          expected_release_id="rel_test_m1"))

    def test_issue_refuses_invalid_candidate(self):
        # Issued ONLY after the validator independently accepts: a rejecting check -> no receipt.
        v = _Validator(b"seed-refuse-7777" + b"0" * 15)
        with self.assertRaises(R.ReceiptRefused) as ctx:
            _issue(v, "rel_test_m1", _candidate_manifest(), validate=lambda mb: (False, "coverage_shortfall"))
        self.assertEqual(ctx.exception.reason, "coverage_shortfall")

    def test_issue_is_deterministic_for_safe_retry(self):
        v = _Validator(b"seed-idempot-8888" + b"0" * 15)
        mb = _candidate_manifest("rel_test_m1")
        self.assertEqual(_issue(v, "rel_test_m1", mb), _issue(v, "rel_test_m1", mb))


class TestTamperEvidence(unittest.TestCase):
    def test_tampering_a_bound_field_breaks_the_signature(self):
        v = _Validator(b"seed-tamper-9999" + b"0" * 15)
        mb = _candidate_manifest("rel_test_m1")
        base = _issue(v, "rel_test_m1", mb)
        # created_at_utc and validator_identity are bound into the signed material: changing either (while
        # keeping the envelope otherwise valid and in-window) invalidates the signature.
        t1 = copy.deepcopy(base)
        t1["created_at_utc"] = "2026-07-01T00:00:00Z"   # still within the key window
        r1 = R.verify_receipt_detailed(t1, mb, validator_trust_store=v.store())
        self.assertFalse(r1.ok)
        self.assertEqual(r1.reason, R.R_SIGNATURE)
        t2 = copy.deepcopy(base)
        t2["validator_identity"] = "guvfx_tim_validator_evil"
        r2 = R.verify_receipt_detailed(t2, mb, validator_trust_store=v.store())
        self.assertFalse(r2.ok)
        self.assertEqual(r2.reason, R.R_SIGNATURE)

    def test_domain_separated_from_release_signature(self):
        # A receipt binds a receipt-specific domain, distinct from the release-signature domain, so the two
        # signed materials can never coincide (no cross-protocol signature reuse).
        from research.market_data import tim_release_signing_v3 as SIG
        self.assertNotEqual(R.DOMAIN_SEPARATOR_V1, SIG.DOMAIN_SEPARATOR_V3)
        material = R.receipt_signing_material_v1(
            algorithm="ed25519-v1", release_id="rel_test_m1", manifest_digest="1" * 64, verdict="accepted",
            validator_identity="guvfx_tim_validator", signing_key_id="ed25519-" + "5" * 32,
            public_key_fingerprint="5" * 64, created_at_utc=CREATED)
        self.assertTrue(material.startswith(R.DOMAIN_SEPARATOR_V1.encode()))


class TestEnvelopeStructural(unittest.TestCase):
    def _valid(self):
        v = _Validator(b"seed-struct-aaaa" + b"0" * 16)
        return _issue(v, "rel_test_m1", _candidate_manifest("rel_test_m1")), v

    def test_unknown_algorithm_rejected(self):
        rec, v = self._valid()
        rec["algorithm"] = "rsa-v1"
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"),
                                        validator_trust_store=v.store())
        self.assertFalse(res.ok)
        self.assertEqual(res.reason, R.R_ENVELOPE)

    def test_short_signature_rejected(self):
        rec, v = self._valid()
        rec["signature_value"] = "ab" * 32  # 64 hex, not 128
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"),
                                        validator_trust_store=v.store())
        self.assertEqual(res.reason, R.R_ENVELOPE)

    def test_non_accepted_verdict_is_not_a_valid_receipt(self):
        rec, v = self._valid()
        rec["verdict"] = "rejected"
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"),
                                        validator_trust_store=v.store())
        self.assertEqual(res.reason, R.R_ENVELOPE)

    def test_missing_key_validity_rejected(self):
        rec, v = self._valid()
        rec["key_validity"] = None
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"),
                                        validator_trust_store=v.store())
        self.assertEqual(res.reason, R.R_ENVELOPE)

    def test_control_string_rejected(self):
        rec, v = self._valid()
        rec["release_id"] = "rel\ntest"
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"),
                                        validator_trust_store=v.store())
        self.assertEqual(res.reason, R.R_ENVELOPE)

    def test_missing_trust_store_fails_closed(self):
        rec, _ = self._valid()
        res = R.verify_receipt_detailed(rec, _candidate_manifest("rel_test_m1"), validator_trust_store=None)
        self.assertEqual(res.reason, R.R_TRUST_STORE_UNAVAILABLE)

    def test_all_reasons_are_value_blind(self):
        # Every reason the verifier can return is a fixed label in the value-blind set (no key/sig bytes).
        for reason in (R.R_OK, R.R_ENVELOPE, R.R_MANIFEST_DIGEST, R.R_RELEASE_MISMATCH, R.R_NOT_ACCEPTED,
                       R.R_UNKNOWN_ALGORITHM, R.R_TRUST_STORE_UNAVAILABLE, R.R_UNKNOWN_KEY,
                       R.R_KEY_ALGORITHM, R.R_KEY_REVOKED, R.R_FINGERPRINT, R.R_KEY_WINDOW, R.R_SIGNATURE):
            self.assertIn(reason, R.VALUE_BLIND_REASONS)


class TestCrossRepoReceiptLock(unittest.TestCase):
    def setUp(self):
        with open(LOCK_PATH, "r", encoding="utf-8") as fh:
            self.lock = json.load(fh)

    def test_shared_material_digest_matches_builder(self):
        v = self.lock["shared_test_vector"]
        material = R.receipt_signing_material_v1(
            algorithm=v["algorithm"], release_id=v["release_id"], manifest_digest=v["manifest_digest"],
            verdict=v["verdict"], validator_identity=v["validator_identity"],
            signing_key_id=v["signing_key_id"], public_key_fingerprint=v["public_key_fingerprint"],
            created_at_utc=v["created_at_utc"])
        self.assertEqual(hashlib.sha256(material).hexdigest(), self.lock["shared_material_sha256"])

    def test_constants_match_lock(self):
        self.assertEqual(self.lock["domain_separator"], R.DOMAIN_SEPARATOR_V1)
        self.assertEqual(self.lock["algorithm"], R.ED25519_ALGORITHM)
        self.assertEqual(self.lock["receipt_type"], R.RECEIPT_TYPE)
        self.assertEqual(self.lock["verdict"], R.ACCEPTED_VERDICT)
        self.assertEqual(tuple(self.lock["material_field_order"]), R.MATERIAL_FIELD_ORDER)
        self.assertEqual(tuple(self.lock["envelope_fields"]), R.RECEIPT_FIELDS)
        self.assertEqual(self.lock["signature_hex_length"], R._SIG_VALUE_HEXLEN[R.ED25519_ALGORITHM])

    def test_material_field_order_and_join(self):
        v = self.lock["shared_test_vector"]
        material = R.receipt_signing_material_v1(
            algorithm=v["algorithm"], release_id=v["release_id"], manifest_digest=v["manifest_digest"],
            verdict=v["verdict"], validator_identity=v["validator_identity"],
            signing_key_id=v["signing_key_id"], public_key_fingerprint=v["public_key_fingerprint"],
            created_at_utc=v["created_at_utc"])
        parts = material.split(b"\x00")
        self.assertEqual(self.lock["material_join"], "nul_byte")
        self.assertEqual(len(parts), len(self.lock["material_field_order"]))
        self.assertEqual(parts[0], self.lock["domain_separator"].encode())
        self.assertEqual(parts[2], R.RECEIPT_TYPE.encode())

    def test_key_id_derivation_matches_vector(self):
        v = self.lock["shared_test_vector"]
        derived = "ed25519-" + v["public_key_fingerprint"][:32]
        self.assertEqual(derived, v["signing_key_id"])

    def test_lock_names_both_repositories_reversed_direction(self):
        self.assertEqual(self.lock["validator_signer"]["repository"], "nunoamaral-hue/GuvFX")
        self.assertEqual(self.lock["producer_verifier"]["repository"],
                         "nunoamaral-hue/guvfx-windows-history-agent")
        self.assertEqual(self.lock["scheme"], "asymmetric_ed25519_validator_signs_producer_verifies")

    def test_lock_records_dark_path_no_key_provisioned(self):
        cb = self.lock["custody_binding"]
        self.assertIs(cb["validator_private_key_in_this_repository"], False)
        self.assertEqual(cb["producer_validator_trust_store_pinned_keys"], 0)
        self.assertIs(cb["authenticated_receipt_path_dark"], True)

    def test_lock_contains_no_private_or_secret_material(self):
        text = json.dumps(self.lock).lower()
        for forbidden in ("private key", "begin ", "-----", "password", "secret_key"):
            self.assertNotIn(forbidden, text)
        self.assertNotRegex(json.dumps(self.lock), r"[0-9a-f]{65,}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
