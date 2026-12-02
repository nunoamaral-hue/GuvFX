"""Adversarial tests for the TIM operator-invoked VALIDATION-RECEIPT ISSUANCE entry point
(GFX-TIM-GO2E-RECEIPT-ISSUE).

Stdlib-only, disposable keys, synthetic candidates. The entry point (``tim_receipt_issuance``) is Packet CC
(part 7)'s remaining-wiring item: an operator-invoked caller that independently validates an unsigned
candidate and issues an authenticated Ed25519 receipt ONLY if that validation passes, by reusing
``issue_validation_receipt`` and the shared cross-repo receipt contract.

Required proofs (all exercise the ACTUAL entry point — ``issue_receipt_for_candidate`` and the CLI ``main``
— and verify issued receipts with the PRODUCER verifier ``verify_receipt_detailed``):
  * a VALID candidate produces an accepted receipt the producer verifier accepts;
  * a FAILED validation produces no receipt (and the signer is never invoked);
  * a CHANGED candidate cannot produce one (content-exact manifest-digest binding);
  * a CALLER-SUPPLIED acceptance claim cannot produce one (the verdict is the validator's own, never input).
Plus: the validator credential is isolated from requesters (issuance needs an injected signer; the committed
operational path is dark/fail-closed); signature-inclusive release validation is kept separate.

The disposable test signer reuses the PRODUCTION verifier's own verified curve arithmetic
(research/market_data/tim_ed25519) and adds ONLY key-derivation + signing, which the shipped package omits.
No key here is ever persistent or committed.
"""
import contextlib
import hashlib
import inspect
import io
import json
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_receipt_issuance as I  # noqa: E402
from research.market_data import tim_validation_receipt as R  # noqa: E402
from research.market_data import tim_trust_store as TS  # noqa: E402
from research.market_data import tim_fixtures_v0_3 as FX  # noqa: E402
from research.market_data.contracts import sha256_hex  # noqa: E402
from research.market_data.tim_ed25519 import (  # noqa: E402  (curve internals reused by the test signer)
    _B, _L, _scalarmult, _encodepoint, ed25519_verify, is_acceptable_public_key,
)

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
    a ``sign`` callable holding the private seed, and a signer-provider the CLI can inject."""

    def __init__(self, seed, identity="guvfx_tim_validator", status="active"):
        self.seed = seed
        self.identity = identity
        self.public_key = _ed25519_public_key(seed)
        self.fingerprint = sha256_hex(self.public_key)
        self.signing_key_id = "ed25519-" + self.fingerprint[:32]
        self.sign_calls = 0
        self._entry = {
            "signing_key_id": self.signing_key_id, "algorithm": "ed25519-v1",
            "public_key": self.public_key.hex(), "public_key_fingerprint": self.fingerprint,
            "not_before_utc": KV["not_before_utc"], "not_after_utc": KV["not_after_utc"], "status": status}

    def sign(self, material):
        self.sign_calls += 1
        return _ed25519_sign(self.seed, material)

    def store(self):
        return TS.from_dict({"schema_version": "1.0", "keys": [self._entry]})

    def signing_config(self, custody_ref="validator-signing"):
        return {
            "validator_identity": self.identity, "signing_key_id": self.signing_key_id,
            "public_key_fingerprint": self.fingerprint, "key_validity": dict(KV),
            "custody": {"mechanism": "out_of_band_host_custody", "reference": custody_ref}}

    def provider(self):
        """A test signer provider: in production this would load the private key from custody."""
        def _provider(_config):
            return self.sign
        return _provider


def _valid_manifest_bytes(release_id=None, *, indent=None, **overrides):
    """Synthetic UNSIGNED candidate manifest bytes that pass the frozen release-manifest contract."""
    manifest = FX._native_manifest_v3(**overrides)
    if release_id is not None:
        manifest["release_id"] = release_id
    return manifest, json.dumps(manifest, sort_keys=True, indent=indent).encode("utf-8")


def _issue(validator, manifest_bytes, release_id, created=CREATED):
    return I.issue_receipt_for_candidate(
        candidate_manifest_bytes=manifest_bytes, release_id=release_id,
        validator_identity=validator.identity, signing_key_id=validator.signing_key_id,
        public_key_fingerprint=validator.fingerprint, key_validity=dict(KV),
        created_at_utc=created, sign=validator.sign)


class TestTestSignerIsReal(unittest.TestCase):
    """Guard against a decorative harness: the disposable signer must produce signatures the PRODUCTION
    verify-only path accepts, over a full-order key the trust store will pin."""

    def test_signer_roundtrips_with_production_verifier(self):
        v = _Validator(b"seed-roundtrip-" + b"0" * 18)
        self.assertTrue(is_acceptable_public_key(v.public_key))
        msg = b"GUVFX-TIM-VALIDATION-RECEIPT-v1\x00payload"
        self.assertTrue(ed25519_verify(v.public_key, msg, v.sign(msg)))
        self.assertFalse(ed25519_verify(v.public_key, msg + b"x", v.sign(msg)))


class TestValidCandidateProducesAcceptedReceipt(unittest.TestCase):
    """Proof 1: a valid candidate produces an accepted receipt the producer verifier accepts."""

    def test_issue_then_producer_accepts(self):
        v = _Validator(b"seed-validator-1" + b"0" * 16)
        manifest, mb = _valid_manifest_bytes()
        rel = manifest["release_id"]
        receipt = _issue(v, mb, rel)
        # The entry point emits the locked format.
        self.assertEqual(receipt["domain_separator"], R.DOMAIN_SEPARATOR_V1)
        self.assertEqual(receipt["domain_separator"], I.DOMAIN_SEPARATOR_V1)
        self.assertEqual(receipt["receipt_type"], R.RECEIPT_TYPE)
        self.assertEqual(receipt["verdict"], R.ACCEPTED_VERDICT)
        self.assertEqual(receipt["signing_key_id"], v.signing_key_id)
        self.assertEqual(receipt["manifest_digest"], sha256_hex(mb))
        # The PRODUCER verifier (the check the producer gate mirrors) accepts it.
        res = R.verify_receipt_detailed(receipt, mb, validator_trust_store=v.store(), expected_release_id=rel)
        self.assertTrue(res.ok, res.reason)

    def test_cli_end_to_end_issues_and_producer_accepts(self):
        v = _Validator(b"seed-validator-cli" + b"0" * 14)
        manifest, mb = _valid_manifest_bytes()
        rel = manifest["release_id"]
        with tempfile.TemporaryDirectory() as d:
            cand = os.path.join(d, "manifest.json")
            cfg = os.path.join(d, "signing_config.json")
            out = os.path.join(d, "receipt.json")
            with open(cand, "wb") as fh:
                fh.write(mb)
            with open(cfg, "wb") as fh:
                fh.write(json.dumps(v.signing_config()).encode("utf-8"))
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                rc = I.main(["--candidate", cand, "--release-id", rel, "--signing-config", cfg,
                             "--out", out, "--created-at", CREATED],
                            signer_provider=v.provider())
            self.assertEqual(rc, 0, stderr.getvalue())
            self.assertTrue(os.path.exists(out))
            with open(out, "rb") as fh:
                receipt = json.loads(fh.read())
            res = R.verify_receipt_detailed(receipt, mb, validator_trust_store=v.store(),
                                            expected_release_id=rel)
            self.assertTrue(res.ok, res.reason)
            # Value-blind stdout: public identifiers only, never candidate bytes or key material.
            self.assertIn("issued:", stdout.getvalue())
            self.assertNotIn(v.seed.decode("latin-1"), stdout.getvalue())


class TestFailedValidationProducesNoReceipt(unittest.TestCase):
    """Proof 2: a failed validation cannot produce a receipt — and the signer is never invoked."""

    def test_structurally_invalid_candidate_refused_signer_not_called(self):
        v = _Validator(b"seed-validator-2" + b"0" * 16)
        bad = json.dumps({"release_id": "rel_test_m1", "synthetic": True, "bars": 42},
                         sort_keys=True).encode("utf-8")
        with self.assertRaises(I.IssuanceRefused) as cm:
            _issue(v, bad, "rel_test_m1")
        self.assertEqual(cm.exception.reason, I.IR_INVALID)
        self.assertEqual(v.sign_calls, 0)  # no signature is produced for a candidate that fails validation

    def test_unparseable_candidate_refused_signer_not_called(self):
        v = _Validator(b"seed-validator-3" + b"0" * 16)
        with self.assertRaises(I.IssuanceRefused) as cm:
            _issue(v, b"not json{", "rel_test_m1")
        self.assertEqual(cm.exception.reason, I.IR_UNPARSEABLE)
        self.assertEqual(v.sign_calls, 0)

    def test_cli_refuses_invalid_candidate_and_writes_no_output(self):
        v = _Validator(b"seed-validator-4" + b"0" * 16)
        with tempfile.TemporaryDirectory() as d:
            cand = os.path.join(d, "manifest.json")
            cfg = os.path.join(d, "signing_config.json")
            out = os.path.join(d, "receipt.json")
            with open(cand, "wb") as fh:
                fh.write(json.dumps({"release_id": "rel_x", "bars": 1}, sort_keys=True).encode("utf-8"))
            with open(cfg, "wb") as fh:
                fh.write(json.dumps(v.signing_config()).encode("utf-8"))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rc = I.main(["--candidate", cand, "--release-id", "rel_x", "--signing-config", cfg,
                             "--out", out], signer_provider=v.provider())
            self.assertEqual(rc, 2)
            self.assertFalse(os.path.exists(out))  # nothing written on refusal
            self.assertIn("issuance-refused:", stderr.getvalue())
            self.assertEqual(v.sign_calls, 0)


class TestChangedCandidateCannotProduceOne(unittest.TestCase):
    """Proof 3: a changed candidate cannot produce one — the receipt is bound to the exact candidate bytes."""

    def test_changed_candidate_rejected_by_producer(self):
        v = _Validator(b"seed-validator-5" + b"0" * 16)
        manifest, mb = _valid_manifest_bytes()
        rel = manifest["release_id"]
        receipt = _issue(v, mb, rel)
        res = R.verify_receipt_detailed(receipt, mb + b"x", validator_trust_store=v.store(),
                                        expected_release_id=rel)
        self.assertFalse(res.ok)
        self.assertEqual(res.reason, R.R_MANIFEST_DIGEST)

    def test_receipt_binds_exact_bytes_not_just_decoded_value(self):
        # Two byte-different encodings of the SAME manifest: a receipt over one does not verify against the
        # other. Issuance binds the candidate by content, not by its decoded value.
        v = _Validator(b"seed-validator-6" + b"0" * 16)
        manifest, mb_compact = _valid_manifest_bytes()
        _, mb_indented = _valid_manifest_bytes(indent=2)
        rel = manifest["release_id"]
        self.assertNotEqual(mb_compact, mb_indented)
        receipt = _issue(v, mb_compact, rel)
        res = R.verify_receipt_detailed(receipt, mb_indented, validator_trust_store=v.store(),
                                        expected_release_id=rel)
        self.assertFalse(res.ok)
        self.assertEqual(res.reason, R.R_MANIFEST_DIGEST)


class TestCallerCannotAssertAcceptance(unittest.TestCase):
    """Proof 4: a caller-supplied acceptance claim cannot produce a receipt. The verdict is the validator's
    own independent check over the candidate bytes — there is no input by which a caller asserts acceptance."""

    def test_embedded_acceptance_claim_on_invalid_candidate_does_not_help(self):
        v = _Validator(b"seed-validator-7" + b"0" * 16)
        claim = {"release_id": "rel_test_m1", "accepted": True, "verdict": "accepted",
                 "validation_passed": True, "bars": 42}
        mb = json.dumps(claim, sort_keys=True).encode("utf-8")
        with self.assertRaises(I.IssuanceRefused) as cm:
            _issue(v, mb, "rel_test_m1")
        self.assertEqual(cm.exception.reason, I.IR_INVALID)
        self.assertEqual(v.sign_calls, 0)

    def test_injecting_accept_field_into_valid_manifest_makes_it_invalid(self):
        # Adding a caller "accepted" claim to an otherwise-valid manifest does not upgrade it; the closed-world
        # contract rejects the extra field, so issuance still refuses.
        manifest, _ = _valid_manifest_bytes()
        manifest["accepted"] = True
        mb = json.dumps(manifest, sort_keys=True).encode("utf-8")
        ok, reason = I.default_candidate_verdict(mb, expected_release_id=manifest["release_id"])
        self.assertFalse(ok)
        self.assertEqual(reason, I.IR_INVALID)

    def test_cli_exposes_no_acceptance_override_flag(self):
        parser = I._build_parser()
        options = []
        for action in parser._actions:
            options.extend(action.option_strings)
        joined = " ".join(options).lower()
        for banned in ("accept", "force", "verdict", "override", "approve", "skip-valid"):
            self.assertNotIn(banned, joined)

    def test_verdict_governs_issuance_not_the_receipt_fields(self):
        # Even with perfectly valid bytes, an injected verdict of "not ok" blocks issuance: the receipt is a
        # function of the validator's verdict, never of any field a caller controls.
        v = _Validator(b"seed-validator-8" + b"0" * 16)
        _, mb = _valid_manifest_bytes()
        with self.assertRaises(I.IssuanceRefused) as cm:
            I.issue_receipt_for_candidate(
                candidate_manifest_bytes=mb, release_id="rel_fixture_m1",
                validator_identity=v.identity, signing_key_id=v.signing_key_id,
                public_key_fingerprint=v.fingerprint, key_validity=dict(KV), created_at_utc=CREATED,
                sign=v.sign, candidate_verdict=lambda _mb: (False, "operator_withheld"))
        self.assertEqual(cm.exception.reason, "operator_withheld")
        self.assertEqual(v.sign_calls, 0)


class TestCustodyIsolationDarkByDefault(unittest.TestCase):
    """The validator credential is isolated from requesters and the committed operational path is dark."""

    def test_default_provider_is_dark_fail_closed(self):
        with self.assertRaises(I.IssuanceRefused) as cm:
            I.custody_signer_unavailable({"custody": {"mechanism": "x", "reference": "y"}})
        self.assertEqual(cm.exception.reason, I.IR_CUSTODY_UNAVAILABLE)

    def test_cli_default_signer_provider_refuses_even_a_valid_candidate(self):
        # No signer_provider injected => the committed default (custody unavailable) => dark, nothing issued,
        # even though the candidate is valid.
        v = _Validator(b"seed-validator-9" + b"0" * 16)
        manifest, mb = _valid_manifest_bytes()
        rel = manifest["release_id"]
        with tempfile.TemporaryDirectory() as d:
            cand = os.path.join(d, "manifest.json")
            cfg = os.path.join(d, "signing_config.json")
            out = os.path.join(d, "receipt.json")
            with open(cand, "wb") as fh:
                fh.write(mb)
            with open(cfg, "wb") as fh:
                fh.write(json.dumps(v.signing_config()).encode("utf-8"))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rc = I.main(["--candidate", cand, "--release-id", rel, "--signing-config", cfg, "--out", out])
            self.assertEqual(rc, 2)
            self.assertFalse(os.path.exists(out))
            self.assertIn(I.IR_CUSTODY_UNAVAILABLE, stderr.getvalue())

    def test_issue_requires_an_injected_signer(self):
        # A requester holding only the entry point (no signer) cannot mint: sign=None fails closed.
        _, mb = _valid_manifest_bytes()
        with self.assertRaises(TypeError):
            I.issue_receipt_for_candidate(
                candidate_manifest_bytes=mb, release_id="rel_fixture_m1", validator_identity="guvfx_tim_validator",
                signing_key_id="ed25519-" + "5" * 32, public_key_fingerprint="5" * 64,
                key_validity=dict(KV), created_at_utc=CREATED, sign=None)

    def test_module_holds_no_key_material_or_signing_primitive(self):
        src = inspect.getsource(I)
        for marker in ("PRIVATE KEY", "_scalarmult", "def _ed25519_sign", "ed25519_sign(",
                       "signing_key_seed", "secret_key", "to_bytes(32, \"little\")"):
            self.assertNotIn(marker, src)


class TestSignatureInclusiveValidationIsSeparate(unittest.TestCase):
    """The receipt is a PRE-signing attestation; verifying a release signature is a separate downstream step
    and is deliberately not folded into issuance."""

    def test_unsigned_candidate_issues_without_any_release_signature(self):
        v = _Validator(b"seed-validator-10" + b"0" * 15)
        manifest, mb = _valid_manifest_bytes()
        # The candidate is UNSIGNED: there is no signature artefact anywhere and issuance still succeeds.
        receipt = _issue(v, mb, manifest["release_id"])
        self.assertEqual(receipt["verdict"], R.ACCEPTED_VERDICT)
        self.assertNotIn("release_signature", receipt)
        self.assertNotIn("signature_path", receipt)

    def test_module_does_not_import_release_signature_verification(self):
        # Precise, non-brittle proof (the module docstring names the downstream verifiers as prose): the
        # module IMPORTS no release-signature verifier and no consumer — so it cannot fold that step in.
        import ast
        tree = ast.parse(inspect.getsource(I))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                imported.add(node.module or "")
                imported.update(a.name for a in node.names)
            elif isinstance(node, ast.Import):
                imported.update(a.name for a in node.names)
        joined = " ".join(imported)
        for marker in ("verify_operational_release_signature", "verify_release_signature",
                       "consumer_validate", "tim_release_signing_v3", "tim_session_consumer"):
            self.assertNotIn(marker, joined)


class TestSigningConfigValidation(unittest.TestCase):
    """The signing config carries only public metadata + a non-secret custody locator."""

    def test_valid_config_accepted(self):
        v = _Validator(b"seed-validator-11" + b"0" * 15)
        self.assertEqual(I.validate_signing_config(v.signing_config()), v.signing_config())

    def test_extra_key_rejected(self):
        v = _Validator(b"seed-validator-12" + b"0" * 15)
        cfg = v.signing_config()
        cfg["private_key"] = "deadbeef"
        with self.assertRaises(I.IssuanceRefused) as cm:
            I.validate_signing_config(cfg)
        self.assertEqual(cm.exception.reason, I.IR_SIGNING_CONFIG)

    def test_bad_fingerprint_rejected(self):
        v = _Validator(b"seed-validator-13" + b"0" * 15)
        cfg = v.signing_config()
        cfg["public_key_fingerprint"] = "not-a-fingerprint"
        with self.assertRaises(I.IssuanceRefused) as cm:
            I.validate_signing_config(cfg)
        self.assertEqual(cm.exception.reason, I.IR_SIGNING_CONFIG)

    def test_cli_refuses_malformed_config(self):
        v = _Validator(b"seed-validator-14" + b"0" * 15)
        manifest, mb = _valid_manifest_bytes()
        rel = manifest["release_id"]
        with tempfile.TemporaryDirectory() as d:
            cand = os.path.join(d, "manifest.json")
            cfg = os.path.join(d, "signing_config.json")
            out = os.path.join(d, "receipt.json")
            with open(cand, "wb") as fh:
                fh.write(mb)
            with open(cfg, "wb") as fh:
                fh.write(b"{ not json")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                rc = I.main(["--candidate", cand, "--release-id", rel, "--signing-config", cfg, "--out", out],
                            signer_provider=v.provider())
            self.assertEqual(rc, 2)
            self.assertFalse(os.path.exists(out))
            self.assertIn(I.IR_SIGNING_CONFIG, stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
