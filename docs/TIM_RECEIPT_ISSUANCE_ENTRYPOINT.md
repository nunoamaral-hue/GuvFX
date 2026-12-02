# TIM operator-invoked validation-receipt issuance entry point (GFX-TIM-GO2E-RECEIPT-ISSUE)

**Status:** Amber — operator entry point on the GuvFX validator side; auto-merge OFF; **do not merge, provision
a production validator credential, deploy, or register a task without Sponsor authorisation.** The committed
operational path is **dark / fail-closed** (no custody signer wired). Disposable test keys + synthetic
candidates only. Scheduling + trading off; EURUSD forward window sealed; PM owns lifecycle status.

## 1. What this is (and where it sits)

The authenticated validation receipt primitive (`research/market_data/tim_validation_receipt.py`, merged dark
at `f5a8e0cb`) ships `issue_validation_receipt`: it signs a receipt via an **injected** signer, and the
producer verifies it against the validator's **pinned public key**. Packet CC (part 7) §3 named the remaining
wiring:

> *"(2) an operational issuance entry that injects that key into `issue_validation_receipt` for admitted
> candidates (no operational caller exists in the repo today)."*

This packet is that caller: `research/market_data/tim_receipt_issuance.py` — an **operator-invoked entry
point** (library function + CLI) that **independently validates an unsigned candidate** and issues an
authenticated Ed25519 receipt **only if that validation passes**, reusing the primitive and the shared
cross-repo receipt contract unchanged. It remains dark until a validator key is provisioned in custody and the
producer pins the public key (both Sponsor-gated, **not** performed here).

## 2. Independent validation — the verdict is the validator's, never the caller's

`default_candidate_verdict(manifest_bytes, *, expected_release_id) -> (ok, reason)` is the validator's own
check over the **candidate's own bytes**:

1. `strict_json_loads` the unsigned manifest (else `candidate_manifest_unparseable`);
2. run the **frozen release-manifest contract** `tim_contracts_v0_4.validate_release_manifest` (v0.4 / v3
   dispatch) (else `candidate_manifest_invalid`);
3. bind the candidate's own `release_id` to the one the operator declared (else `candidate_release_id_mismatch`).

The verdict is re-derived from the candidate against the contract. There is **no flag, field, or sidecar** by
which a caller asserts acceptance: the manifest contract is closed-world, so an injected `"accepted": true`
field is itself a validation failure (it does not help — it breaks an otherwise-valid candidate). Issuance
reuses `issue_validation_receipt`, whose `verdict` is always `accepted` and is emitted **only after** the
injected `validate_candidate` accepts — so the receipt is a function of the validator's verdict alone.

This is **pre-signing** validation. It performs **no** release-signature verification; the module imports no
release-signature verifier and no consumer. Verifying the producer's release signature after assembly
(`tim_session_consumer.consumer_validate_v0_4` / `verify_operational_release_signature_v3`) is a **separate,
downstream** step and is deliberately not folded in.

## 3. Credential isolation — dark by default, key never in repo

- **Injected signer only.** `issue_receipt_for_candidate(..., sign=...)` requires a `sign` callable; `sign=None`
  fails closed (`TypeError`, via the primitive). There is **no key generation and no signing primitive** in the
  module (a test asserts the module source holds none) — the same boundary as `tim_ed25519` /
  `tim_validation_receipt`.
- **Custody provider, unavailable by default.** The CLI resolves its signer from a `signer_provider`. The
  committed default, `custody_signer_unavailable`, raises `validator_signer_custody_unavailable`, so the
  operational path is **dark**: even a perfectly valid candidate yields no receipt.
- **Signing config carries only public metadata.** `validate_signing_config` enforces a closed-world object of
  `validator_identity`, `signing_key_id`, `public_key_fingerprint`, `key_validity`, and a **non-secret** custody
  locator (`{mechanism, reference}`) — a name of where the private key lives, never the key.
- **Value-blind.** Refusals and CLI output are fixed reason labels and public identifiers only — never
  candidate bytes, key material, or file paths.

## 4. Proofs (`tests/test_tim_receipt_issuance.py`; 22 stdlib-only tests; disposable keys + synthetic candidates)

All exercise the **actual** entry point (`issue_receipt_for_candidate` and the CLI `main`) and verify issued
receipts with the **producer verifier** `verify_receipt_detailed`.

| Claim | Test | Result |
|---|---|---|
| A valid candidate issues a receipt the producer verifier accepts (lib + CLI end-to-end) | `TestValidCandidateProducesAcceptedReceipt` | `ok` |
| A failed validation produces no receipt — and the signer is never invoked | `TestFailedValidationProducesNoReceipt` | `candidate_manifest_invalid` / `…_unparseable`; `sign_calls == 0` |
| A changed candidate cannot produce one (content-exact digest binding; byte-different re-encoding too) | `TestChangedCandidateCannotProduceOne` | `manifest_digest_mismatch` |
| A caller-supplied acceptance claim cannot produce one (no override flag; injected `accepted` breaks validity) | `TestCallerCannotAssertAcceptance` | refused |
| Validator credential isolated; committed operational path dark/fail-closed; no key/primitive in module | `TestCustodyIsolationDarkByDefault` | `validator_signer_custody_unavailable`; `TypeError` without a signer |
| Signature-inclusive validation is kept separate (unsigned candidate issues; no verifier imported) | `TestSignatureInclusiveValidationIsSeparate` | `ok` |
| Signing config is closed-world public metadata + non-secret custody locator | `TestSigningConfigValidation` | `invalid_signing_config` on any defect |

A `TestTestSignerIsReal` guard proves the disposable test signer produces signatures the shipped verify-only
path accepts (no decorative harness).

## 5. Production wiring — how the key is accessed, and what the producer receives

- **Validator key in existing custody.** In production the injected `signer_provider` loads the validator's
  Ed25519 **private** key from the same class of out-of-band custody as the release signer (`guvfx_tim_producer`,
  ADR-0124: ACL-protected host path, never in Git) but as a **distinct** key and identity (`guvfx_tim_validator`
  — reversed trust direction). The CLI's `--signing-config` **names** the custody mechanism + reference; it never
  holds the key. The provider returns a `sign(material) -> 64-byte signature` callable that the entry point
  injects into `issue_validation_receipt`. No key, seed, password or token ever enters this repository.
- **Producer receives only the public key.** The producer pins the validator's **public** key in its
  `validator_trust_store.json` and verifies each receipt against it. The receipt itself carries only public
  metadata (`signing_key_id`, `public_key_fingerprint`, detached `signature_value`) — no secret. Until the
  producer pins a key the gate fails closed `unknown_validator_key`.

## 6. Remaining provisioning steps (each Sponsor-gated; NONE performed here)

1. Merge this review PR (entry point + tests + CI). **Dark** — no key, no provisioning.
2. **Generate the validator key pair off-repo** in validator custody (`guvfx_tim_validator`, distinct from the
   release key); ACL-protect the private key on the validator host.
3. Supply a production `signer_provider` that loads that key from custody, plus the operator signing config
   (public metadata + custody locator). No secret is committed.
4. **Pin the validator public key** on the producer side and switch the PR #28 gate's receipt verify from the
   symmetric HMAC to this asymmetric contract (adopt `tim_receipt_cross_repo_lock.json`; add the mirrored
   assertion).
5. Register the operator invocation per the Packet CC part 7 activation checklist (the single Windows-password
   task-registration step is Sponsor-driven).

## 7. Rollback

- Pre-provisioning: nothing to undo — the path is already dark (`custody_signer_unavailable`,
  `unknown_validator_key`).
- Post-provisioning: remove the producer-side pinned public key (back to `unknown_validator_key` fail-closed),
  and/or flip the validator trust-store entry to `revoked`, then rotate. The release signing key and the
  human-only one-shot signing flow are never touched by any step.

## 8. Scope / stops

Operator entry point + proofs on the GuvFX validator side only. **No merge, no production validator-credential
provisioning, no deployment, no task registration, no production policy change, no operational signing.** The
committed state wires no custody signer (dark, fail-closed). Disposable keys + synthetic candidates throughout.
Scheduling + trading off; EURUSD forward window sealed; PM-owned lifecycle status unchanged.
