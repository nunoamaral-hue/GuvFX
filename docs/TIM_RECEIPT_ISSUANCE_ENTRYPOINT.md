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

## 2. Independent validation — the FULL pre-signing checks, derived from the candidate (part 9)

> **Part 9 hardening.** As first shipped, the default CLI path validated only the manifest **schema + release
> id**. A reviewer could then clear it with a schema-valid manifest whose referenced Parquet/evidence files had
> been altered or were missing. The CLI default is now the **full pre-signing validation** over the candidate
> **release directory**, wired to the single authority shared with the consumer.

The operator CLI's verdict is `pre_signing_candidate_verdict(release_dir, *, calendar_store, expected_release_id)`,
which delegates to **`tim_session_consumer.validate_unsigned_candidate_v0_4`** — the pre-signing subset
**factored out of `consumer_validate_v0_4`** so the issuance path and the consumer run the *same* authority and
cannot drift. It requires, over the candidate's own bytes and files:

1. the manifest schema (frozen `validate_release_manifest`, v0.4);
2. the candidate's **file and evidence digests** — every referenced file re-hashed against the manifest, so an
   **altered or removed Parquet or evidence file is rejected** (`file_hash_mismatch` / `evidence_reference_mismatch`);
3. the **APPROVED calendar** (from an out-of-band pin store, not the release's own) bound by id + digest;
4. **coverage** recomputed against the approved calendar + the actual Parquet, and the Parquet matching the raw
   NDJSON bar-for-bar;
5. the **quality** report recomputed; backed no-tick evidence; timezone evidence against the approved calendar;
6. the candidate's own `release_id` equals the one the operator declared.

The verdict is re-derived from the candidate; there is **no flag, field or sidecar** by which a caller asserts
acceptance (the closed-world manifest contract makes an injected `"accepted"` field a validation failure).
Issuance reuses `issue_validation_receipt`, whose `verdict` is emitted **only after** the verdict accepts — so
the receipt is a function of the validator's verdict alone, and the signer is never called on a refusal.

`default_candidate_verdict` (schema + release id over the manifest bytes alone) remains a lighter building
block — the default of the library `issue_receipt_for_candidate` for callers who hold only a manifest — but the
**operator CLI uses the full pre-signing verdict**.

This is **pre-signing** validation. It performs **no** release-signature verification and **no** READY check;
the module imports only the pre-signing subset (`validate_unsigned_candidate_v0_4`), never
`consumer_validate_v0_4` or a release-signature verifier. The post-assembly signature-inclusive step
(`consumer_validate_v0_4` / `verify_operational_release_signature_v3`, after the producer signs and writes
READY) stays **separate and downstream**.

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

## 4. Proofs

**Full pre-signing path, real candidate** (`tests/test_tim_receipt_issuance_presigning.py`; 5 tests; **needs
duckdb + the session release builder**, so it runs in the research CI lane with disposable keys + synthetic
candidates). Each drives the **actual CLI** over a real built candidate directory:

| Claim | Result |
|---|---|
| A valid candidate (manifest + all referenced files intact) issues a receipt the **producer verifier accepts** | `ok`; `sign_calls == 1` |
| Manifest unchanged, a referenced **Parquet altered** → refused, signer never called, no receipt | `file_hash_mismatch`; `sign_calls == 0` |
| Manifest unchanged, a referenced **evidence file removed** → refused, signer never called, no receipt | `evidence_reference_mismatch`; `sign_calls == 0` |
| Manifest unchanged, the **Parquet removed** → refused, signer never called, no receipt | `file_hash_mismatch`; `sign_calls == 0` |
| The operator-declared `release_id` must equal the candidate's own | `candidate_release_id_mismatch`; `sign_calls == 0` |

**Primitive + CLI edge behaviour** (`tests/test_tim_receipt_issuance.py`; 21 stdlib-only tests): the receipt
primitive and the structural building block, plus CLI edges that need no candidate build — a caller-supplied
acceptance claim cannot produce a receipt (no override flag; an injected `accepted` field breaks the
closed-world contract); the committed CLI is **dark/fail-closed** (`validator_signer_custody_unavailable`
before any candidate work); `sign=None` fails closed; the module holds no key/primitive and imports only the
pre-signing subset (never `consumer_validate_v0_4` or a release-signature verifier); the signing config is
closed-world public metadata + a non-secret custody locator. A `TestTestSignerIsReal` guard proves the
disposable signer's signatures verify under the shipped verify-only path (no decorative harness).

**Behaviour preservation of the extraction**: the consumer's own suites (`test_tim_session_aware`,
`test_tim_session_realdata`, `test_tim_release_cli`, `test_tim_timezone_v2`, `test_tim_is6_50_xauusd_pilot`, …)
pass unchanged, proving `consumer_validate_v0_4` is identical after delegating its pre-signing subset to the
shared `validate_unsigned_candidate_v0_4`.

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
