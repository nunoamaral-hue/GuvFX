"""Signed-release -> admitted-release adapter for the scoped XAUUSD native pilot (GuvFX-TIM, ADR-0149).
DARK / review-only.

The missing bridge between the two existing contracts. The signed v0.4 release pipeline
(``tim_session_release_builder`` / ``tim_release_cli``) terminates at a signed, published *release* whose
Ed25519 signature is never carried into an admitted directory; the only writer of the admitted
``guvfx.nas_admission.v1`` format (``tim_htf_fixture_writer``) goes raw-candles -> admitted UNSIGNED and
verifies no signature. This adapter closes the gap: it consumes a SIGNED v0.4 release
(``manifest.json`` + ``manifest.sig.json`` + the canonical parquet), VERIFIES the operational signature
against the pinned trust store, re-hashes the canonical parquet against the signed digest, and only then
writes the admitted release the governed reader (``htf_pullback_dataset_api.load_approved_bundle``)
consumes — making the release-to-admission binding explicit and verifiable.

It reuses the REAL verifier (``tim_release_signing_v3.verify_operational_release_signature_v3``) and the
ONE admitted-format definition (constants + manifest shape from ``tim_htf_fixture_writer``); it holds no
signing authority and writes nothing but the admitted release. Scope: the signed manifest's symbol must
resolve to ``XAUUSD`` and its timeframe must be D1/H4/M15; the destination root must be absolute and
repo-external. Fail-closed and value-blind throughout.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import config as _cfg
from . import contracts as _c
from . import tim_htf_fixture_writer as _fw
from . import tim_instrument_registry as _reg
from . import tim_release_signing_v3 as _sig

SIGNATURE_NAME = "manifest.sig.json"
MANIFEST_NAME = "manifest.json"
CANONICAL_PARQUET_ROLE = "canonical_parquet"
ALLOWED_TIMEFRAMES = ("D1", "H4", "M15")


class NativeAdmissionError(RuntimeError):
    """A signed native release failed verification or admission. Fail-closed and value-blind: the
    message names the defect class / field only, never key bytes, signature bytes or a raw price."""


def _read_json(path: Path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise NativeAdmissionError("signed release is missing %s" % path.name) from None
    except (ValueError, OSError):
        raise NativeAdmissionError("signed release %s is unreadable or not JSON" % path.name) from None


def _canonical_parquet_entry(manifest: dict) -> dict:
    files = manifest.get("files")
    if not isinstance(files, list):
        raise NativeAdmissionError("signed manifest has no files list")
    entries = [f for f in files if isinstance(f, dict) and f.get("logical_role") == CANONICAL_PARQUET_ROLE]
    if len(entries) != 1:
        raise NativeAdmissionError(
            "signed manifest must carry exactly one canonical_parquet file (found %d)" % len(entries))
    entry = entries[0]
    rel = entry.get("relative_path")
    if not (isinstance(rel, str) and rel and not rel.startswith("/") and ".." not in rel.split("/")):
        raise NativeAdmissionError("canonical_parquet relative_path is absent or escapes the release dir")
    digest = entry.get("digest")
    if not (isinstance(digest, dict) and digest.get("algorithm") == "sha256"
            and isinstance(digest.get("value"), str) and len(digest["value"]) == 64):
        raise NativeAdmissionError("canonical_parquet digest must be a sha256 value")
    return entry


def admit_signed_native_release(signed_dir, dest_root, *, name: str, trust_store) -> dict:
    """Verify a SIGNED v0.4 native release under ``signed_dir`` and, only if it verifies, write the
    admitted ``guvfx.nas_admission.v1`` release ``<dest_root>/admitted/<name>/`` the governed reader
    consumes. ``trust_store`` is a :class:`tim_trust_store.TrustStore` (the pinned PUBLIC verification
    keys). Returns a value-blind summary. Writes nothing on any failure.

    Steps: read ``manifest.json`` RAW bytes + ``manifest.sig.json``; verify with the REAL operational
    verifier (fail-closed on malformed envelope, manifest-digest tamper, K-7 identity mismatch, unknown /
    revoked / out-of-window key, synthetic signature, or invalid Ed25519 signature — the public key coming
    only from ``trust_store``); re-hash the canonical parquet against the signed digest; enforce the output
    scope (symbol resolves to XAUUSD, timeframe in D1/H4/M15, repo-external dest); write the admitted
    parquet (verified bytes) + admission manifest.
    """
    signed = Path(signed_dir)
    manifest_path = signed / MANIFEST_NAME
    try:
        manifest_bytes = manifest_path.read_bytes()  # the EXACT bytes the producer signed
    except (FileNotFoundError, OSError):
        raise NativeAdmissionError("signed release is missing %s" % MANIFEST_NAME) from None
    try:
        manifest = json.loads(manifest_bytes)
    except ValueError:
        raise NativeAdmissionError("signed manifest is not JSON") from None
    if not isinstance(manifest, dict):
        raise NativeAdmissionError("signed manifest must be an object")
    signature = _read_json(signed / SIGNATURE_NAME)

    # 1) Verify the OPERATIONAL signature against the PINNED trust store (fail-closed, value-blind).
    result = _sig.verify_operational_release_signature_v3(
        signature, manifest_bytes, trust_store=trust_store, manifest=manifest)
    if not result.ok:
        raise NativeAdmissionError("signature verification failed: %s" % result.reason)

    # 2) Output scope: canonical symbol resolves to XAUUSD; timeframe is a native higher timeframe.
    canonical_symbol = manifest.get("canonical_symbol")
    try:
        spec = _reg.resolve_instrument(canonical_symbol)
    except _reg.InstrumentError:
        raise NativeAdmissionError("signed manifest canonical_symbol is not an approved instrument") from None
    if spec.canonical_symbol != "XAUUSD":
        raise NativeAdmissionError("this adapter admits only XAUUSD native releases")
    timeframe = manifest.get("timeframe")
    if timeframe not in ALLOWED_TIMEFRAMES:
        raise NativeAdmissionError("timeframe %r is not an admissible native timeframe" % (timeframe,))

    # 3) Re-hash the signed canonical parquet (the release-to-admission binding).
    entry = _canonical_parquet_entry(manifest)
    pq_src = signed / entry["relative_path"]
    try:
        parquet_bytes = pq_src.read_bytes()
    except (FileNotFoundError, OSError):
        raise NativeAdmissionError("signed release is missing its canonical parquet") from None
    actual_sha = hashlib.sha256(parquet_bytes).hexdigest()
    if actual_sha != entry["digest"]["value"]:
        raise NativeAdmissionError("canonical parquet digest does not match the signed manifest")

    # 4) Write the admitted release (repo-external dest) — ONE admitted-format definition (reused).
    try:
        root = _cfg._validate_root_path(dest_root)
    except _cfg.DataRootError:
        # Present a single, value-blind adapter error type (the dest-scope check fails closed before any
        # filesystem mutation either way).
        raise NativeAdmissionError("admitted destination root is not an allowed repo-external path") from None
    if not (isinstance(name, str) and name and "/" not in name and ".." not in name):
        raise NativeAdmissionError("admitted release name is absent or unsafe")
    rel_dir = Path(root) / "admitted" / name
    rel_dir.mkdir(parents=True, exist_ok=True)
    pq_dst = rel_dir / _fw.ADMITTED_PARQUET_NAME
    pq_dst.write_bytes(parquet_bytes)
    admitted_sha = hashlib.sha256(pq_dst.read_bytes()).hexdigest()  # hash the bytes actually on disk

    admission_manifest = {
        "schema_id": _fw.NAS_ADMISSION_SCHEMA_ID,
        "access": _fw.ACCESS_READ_ONLY,
        "canonical_symbol": spec.canonical_symbol,
        "timeframe": timeframe,
        "canonical_parquet": {"relative_path": _fw.ADMITTED_PARQUET_NAME, "sha256": admitted_sha},
    }
    manifest_out_bytes = _c.canonical_json_bytes(admission_manifest)
    (rel_dir / _fw.ADMISSION_MANIFEST_NAME).write_bytes(manifest_out_bytes)

    return {
        "name": name,
        "admitted_dir": "admitted/%s" % name,
        "canonical_symbol": spec.canonical_symbol,
        "timeframe": timeframe,
        "parquet_sha256": admitted_sha,
        "admission_manifest_digest": _c.sha256_hex(manifest_out_bytes),
        "signature_verified": True,
        "signature_algorithm": signature.get("algorithm"),
    }
