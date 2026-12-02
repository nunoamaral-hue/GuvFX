# TIM Authenticated Validation Receipt v1 — design + proofs (GFX-TIM-GO2E-RECEIPT-AUTH)

**Status:** Amber — design + OFFLINE prototype on the GuvFX validator side; auto-merge OFF; **do not merge,
provision a production validator credential, change production policy, or sign operationally without Sponsor
authorisation.** Disposable test keys + synthetic releases only. Scheduling + trading off; prospective
evaluator idle; EURUSD forward window sealed; PM owns lifecycle status.

## 1. Why this exists (the gap it closes)

The producer batch-signer gate (producer repo `nunoamaral-hue/guvfx-windows-history-agent`, PR #28,
`feat/tim-batch-signer-policy-gate` @ `682f7ec`) signs a routine historical batch only if, among other
conditions, *"a validation receipt bound to this release reports `accepted:true`."*

PR #28's own adversarial review found and then closed the **HIGH "unbound validation-receipt bypass"** on the
*binding* axis (the receipt must carry the correct `release_id` + `manifest_digest`), and a follow-up fix
added a **symmetric HMAC-SHA256** authentication tag (`HMAC(validator_key, domain | release_id |
manifest_digest | accepted | validator_identity)`), verified constant-time against a pinned validator key.
That same entry explicitly names the remaining hardening:

> *"An asymmetric variant (validator signs, signer verifies with the validator's public key) is noted as the
> future hardening."*

This document **is** that asymmetric variant, built on the GuvFX validator side.

**Why asymmetric is stronger.** With the symmetric HMAC, the *same secret* `validator_key` is held by **both**
the validator (to MAC) **and** the producer host (to verify). A compromise of the producer host — the machine
that already holds the release signing key — would let an attacker **mint** receipts as well as sign releases,
collapsing the separation of duties. In the asymmetric scheme the validator holds a **private** key and signs;
the producer pins only the validator's **public** key and verifies. The producer cannot mint receipts, and
neither can a requester. The two credentials are distinct and point in **opposite directions**.

## 2. Trust direction (the core idea)

| Artifact | Signer | Verifier | Credential held by signer |
|---|---|---|---|
| Release signature (`tim_release_signing_v3`, ADR-0070) | **Producer** (`guvfx_tim_producer`, off-repo) | **TIM** (pinned public key, in-repo) | release private key |
| **Validation receipt** (this work) | **TIM trusted validator** (`guvfx_tim_validator`, off-repo) | **Producer** (pins validator public key) | validator private key |

The directions are reversed, so **neither party can perform the other's step**: the validator attests
validation but cannot sign releases; the producer signs releases but only once the validator has attested. A
requester holds neither private key.

## 3. The receipt contract

Module: `research/market_data/tim_validation_receipt.py` (verify-only + issuer-with-injected-signer; **no
private key, no signing primitive in this repository** — same hard boundary as `tim_ed25519`).

**Signed material** (`receipt_signing_material_v1`) — domain-separated, NUL-joined, binding:

```
GUVFX-TIM-VALIDATION-RECEIPT-v1 \0 algorithm \0 receipt_type \0 release_id \0 manifest_digest \0
verdict \0 validator_identity \0 signing_key_id \0 public_key_fingerprint \0 created_at_utc
```

A distinct domain separator makes a release signature and a receipt non-interchangeable (no cross-protocol
reuse). The envelope is an algorithm-agile (`ed25519-v1`), closed-world, value-blind JSON object (fields in
`RECEIPT_FIELDS`); the detached signature is 128 lowercase hex (Ed25519, 64 bytes).

**Verification** (`verify_receipt_detailed` — the check the producer gate mirrors) fails closed, value-blind:

1. envelope structurally valid (else `invalid_receipt_envelope`);
2. `manifest_digest == sha256(candidate manifest bytes)` — the candidate binding (else `manifest_digest_mismatch`);
3. `release_id == expected_release_id` when the producer supplies it (else `release_id_mismatch`);
4. verdict is `accepted` (the envelope pins it; defense-in-depth `verdict_not_accepted`);
5. the `signing_key_id` resolves in the **pinned validator trust store** (else `unknown_validator_key`), with
   algorithm / active-status / fingerprint / validity-window checks;
6. the Ed25519 signature verifies against the **pinned** validator public key (else `receipt_signature_invalid`).

**Issuance** (`issue_validation_receipt`) is the validator side: it **independently validates** the candidate
(injected `validate_candidate`; a non-accepting result raises `ReceiptRefused` and issues nothing), then signs
the material via an **injected** `sign` callable that holds the validator private key out-of-band (a disposable
key in tests). The signer is a required argument — the module cannot sign on its own.

## 4. The five proofs (all in `tests/test_tim_validation_receipt.py`, disposable keys + synthetic releases)

| # | Claim | Test | Rejected with |
|---|---|---|---|
| 1 | A valid TIM receipt is **accepted** by the producer verifier | `test_valid_receipt_accepted_by_producer` | — (`ok`) |
| 2 | A requester-crafted `accepted:true` receipt with the **correct manifest digest** is **rejected** | `test_requester_forged_accepted_receipt_with_correct_digest_rejected` | `unknown_validator_key` (own key) / `receipt_signature_invalid` (impersonates the validator's key id + fingerprint but cannot produce the signature) |
| 3 | A **changed candidate** is **rejected** | `test_changed_candidate_rejected` | `manifest_digest_mismatch` |
| 4 | A **wrong validator key** is **rejected** | `test_wrong_validator_key_rejected` | `unknown_validator_key` (unpinned) / `validator_key_revoked` (pinned, revoked) |
| 5 | **Reuse** of a receipt against **another release** is **rejected** | `test_receipt_reuse_against_another_release_rejected` | `release_id_mismatch` / `manifest_digest_mismatch` |

Proof 2 is the crux: even with the correct digest *and* the validator's advertised key id + fingerprint, a
party without the validator **private** key cannot produce a signature that verifies against the pinned public
key. The disposable test signer reuses the production verifier's own curve arithmetic
(`research/market_data/tim_ed25519`) so these are **real** Ed25519 signatures the shipped verify-only path
accepts (`test_signer_roundtrips_with_production_verifier` guards against a decorative harness).

## 5. Credential isolation + cross-repo format agreement

**Isolation from requesters** (`TestCredentialIsolationAndIssuance`): issuance requires an injected `sign`
callable (`test_issue_requires_injected_signer_no_key_in_module`, which also asserts no key/seed/PEM at module
scope); a requester holding only the verifier + the **public** trust store cannot mint a receipt that verifies
(`test_requester_with_only_verifier_and_public_store_cannot_mint`); and a receipt is issued **only after** the
validator independently accepts the candidate (`test_issue_refuses_invalid_candidate`).

**Both repos agree on the receipt format** via the cross-repo lock
`research/market_data/trust_store/tim_receipt_cross_repo_lock.json` (mirrors
`tim_signing_cross_repo_lock.json`): it pins the byte-exact material (`shared_material_sha256`), field order,
envelope fields, key-id derivation, and names **both** repositories with the **reversed** trust direction.
`TestCrossRepoReceiptLock` asserts the GuvFX builder over the shared vector hashes to the pinned value; the
producer repo adds the mirrored assertion when it adopts the format. The lock holds no secret material.

## 6. Rollout (each step Sponsor-gated; nothing below is performed by this PR)

1. Merge this review PR (GuvFX validator-side format + verifier + issuer + lock + tests + CI). **Dark** — no key,
   no provisioning.
2. **Generate the validator key pair off-repo** in validator custody (analogous to `guvfx_tim_producer`
   custody, ADR-0124): private key ACL-protected on the validator host, never in Git.
3. **Pin the validator public key** on the producer side (a validator trust store of exactly the public key),
   and switch the producer gate's receipt verification from the symmetric HMAC to this asymmetric contract
   (adopt `tim_receipt_cross_repo_lock.json` on the producer side; add the mirrored lock assertion). Until both
   the validator-side issuance and the producer-side pin + verify are in place, the authenticated-receipt path
   is **dark** and the producer verify fails closed with `unknown_validator_key`.
4. Wire `issue_validation_receipt` into the validator-side release-request preparation so a signed receipt
   travels with each candidate (injecting the validator signer from custody).

## 7. Rollback

- Pre-provisioning (steps 1–2): remove the pinned validator public key (back to `unknown_validator_key`
  fail-closed) and/or revert the producer-side verify switch — reverts to the PR #28 symmetric HMAC gate, which
  is unchanged by this work. No release key is touched.
- Post-provisioning: flip the validator trust-store entry to `revoked` (positively rejected as
  `validator_key_revoked`) and rotate. The release signing key and the human-only one-shot signing flow are
  never touched by any step.

## 8. Scope / stops

Design + offline prototype on the GuvFX validator side only. **No merge, no production validator-credential
provisioning, no production policy change, no operational signing.** The committed state pins no validator key
(`authenticated_receipt_path_dark: true`). Disposable keys + synthetic releases throughout. Scheduling +
trading off; prospective evaluator idle; EURUSD forward window sealed; PM-owned lifecycle status unchanged.
