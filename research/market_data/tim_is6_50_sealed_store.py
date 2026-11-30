"""Sealed one-time capture store for the TIM IS6FX #50 forward-window OPENING portion (GFX-TIM-IS6-50-SEAL).

This store is deliberately SEPARATE from the post-close acquisition landing (``tim_is6_50_acquisition`` /
``storage.py``) and from anything the forward-test evaluator reads. Its one job is to SEAL a prospective-window
payload so the evaluator and researchers cannot read bar ROWS before the registered window closes, while still
letting an operator verify that a complete, correct write happened.

Guarantees (demonstrated by the fixture suite, enforced logically here; a production deployment adds OS/ACL
enforcement on top — see ``docs/TIM_IS6_50_SEALED_CAPTURE.md``):

  * WRITE-ONCE, ATOMIC, CAPTURE-IDENTITY-ONLY.  Only the single capture writer identity may ``put``; a second
    write to the same key is idempotent when byte-identical (``ALREADY_PRESENT``) and FAILS CLOSED otherwise
    (``SealedWriteConflict``) — a prior artifact is never overwritten.
  * EVALUATOR/RESEARCHER CANNOT READ ROWS BEFORE CLOSE.  ``read_payload`` denies a blocked reader role until
    ``now_utc >= WINDOW_CLOSE_UTC`` (the registered forward-window close). The leakage barrier of the normal
    acquisition path is preserved and mirrored here.
  * VERIFY WITHOUT EXPOSING ROWS.  ``verify`` re-hashes the sealed payload internally and returns METADATA ONLY
    (match flag, byte length, row count, content hash) — never bar rows or prices.
  * METADATA-ONLY RECEIPTS.  Receipts carry bounds, counts, coverage verdict, hashes and reason codes only.
    No prices, no bar rows. ``read_receipt`` is always available (it exposes no rows).
  * QUARANTINE PRESERVES PRIOR ARTIFACTS.  Incomplete output is quarantined as metadata only, next to (never
    over) any accepted artifact.

Nothing here connects to a broker, a terminal, MT5, the network, or the evaluator.
"""
from __future__ import annotations

import os
import shutil
import tempfile
from abc import ABC, abstractmethod
from pathlib import Path

from .contracts import ContractError, canonical_json_bytes, parse_canonical_utc_instant, sha256_hex

# The ONE writer identity permitted to seal a capture. Anything else is denied.
CAPTURE_WRITER_IDENTITY = "tim_is6_50_sealed_capture"

# Registered prospective forward-window CLOSE. Blocked reader roles cannot read payload rows before this instant.
WINDOW_CLOSE_UTC = "2026-12-19T00:00:00Z"

# Reader roles that must NEVER read sealed payload rows before the window closes.
PRE_CLOSE_BLOCKED_ROLES = frozenset({"evaluator", "researcher", "release_builder"})

# The reader roles the store recognises at all. A principal that resolves to no role in this set is an UNKNOWN
# identity and is denied outright (deny-unknown). Only ``capture`` (the writer's own reader role) may read rows
# before the window closes; the blocked roles may not. Read authorization is DERIVED from the authenticated
# principal via an injected resolver (see ``tim_is6_50_sealed_read_authority``) -- a caller cannot assert a role.
CAPTURE_READER_ROLE = "capture"
READER_ROLES = frozenset({CAPTURE_READER_ROLE}) | PRE_CLOSE_BLOCKED_ROLES

# Bar rows and prices are NEVER written to a receipt. These keys are rejected fail-closed if a caller tries.
_RECEIPT_FORBIDDEN_KEYS = frozenset({"bars", "rows", "open", "high", "low", "close", "price", "prices", "ndjson",
                                     "payload", "ohlc"})

_PAYLOAD_NAME = "eurusd_m1.sealed.ndjson"
_RECEIPT_NAME = "receipt.json"
_QUARANTINE_NAME = "quarantine.json"

# Owner-only at the filesystem layer, from the first write: sealed directories are 0700 (no group/other
# traversal) and sealed files are 0600 (owner read/write only). This is defence-in-depth BELOW the logical
# access policy; a production deployment still restricts the sealed root with OS ACLs for the service identities.
_DIR_MODE = 0o700
_FILE_MODE = 0o600


def _harden_dir(path: Path) -> None:
    """Make a sealed directory owner-only (0700). Best-effort: a platform without POSIX modes is a no-op."""
    try:
        os.chmod(path, _DIR_MODE)
    except OSError:
        pass


def _write_once_owner_only(path: Path, data: bytes) -> None:
    """Create ``path`` EXCLUSIVELY (write-once at the FS layer) with owner-only 0600 from the first write,
    independent of the process umask. Fails if the path already exists."""
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, _FILE_MODE)
    try:
        try:
            os.fchmod(fd, _FILE_MODE)  # force 0600 regardless of umask (no-op where unsupported)
        except OSError:
            pass
        os.write(fd, data)
    finally:
        os.close(fd)


class SealedStoreError(RuntimeError):
    """Base class for a fail-closed sealed-store refusal."""


class SealedAccessDenied(SealedStoreError):
    """A write by a non-capture identity, or a pre-close payload read by a blocked role."""


class SealedWriteConflict(SealedStoreError):
    """A second, differing write to an existing sealed key (write-once violated)."""


class SealedVerifyError(SealedStoreError):
    """A sealed payload failed re-hash verification against its receipt."""


class SealedReceiptError(SealedStoreError):
    """A receipt carried a forbidden row/price key, or was otherwise malformed."""


def _assert_metadata_only(receipt_meta: dict) -> None:
    """Fail closed if a receipt tries to carry bar rows / prices (defence in depth around the whole store)."""
    if not isinstance(receipt_meta, dict):
        raise SealedReceiptError("receipt must be an object")

    def _walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(k, str) and k.strip().lower() in _RECEIPT_FORBIDDEN_KEYS:
                    raise SealedReceiptError(f"receipt may not carry row/price key {k!r}")
                _walk(v)
        elif isinstance(obj, (list, tuple)):
            for item in obj:
                _walk(item)

    _walk(receipt_meta)


def _window_closed(now_utc: str) -> bool:
    try:
        now = parse_canonical_utc_instant(now_utc)
        close = parse_canonical_utc_instant(WINDOW_CLOSE_UTC)
    except ContractError as exc:
        raise SealedStoreError(f"invalid now_utc: {exc}") from exc
    return not (now < close)


class SealedStore(ABC):
    """Abstract sealed store. Concrete stores implement the four primitives; the access/verify POLICY lives
    here so every backend enforces it identically."""

    # -- policy (shared) ---------------------------------------------------------------------------
    def put(self, *, writer_identity: str, artifact_key: str, payload: bytes, receipt_meta: dict) -> dict:
        """Seal a payload write-once. Only the capture identity may write. Returns a metadata status dict."""
        if writer_identity != CAPTURE_WRITER_IDENTITY:
            raise SealedAccessDenied("only the capture identity may write the sealed store")
        if not isinstance(payload, (bytes, bytearray)):
            raise SealedStoreError("payload must be bytes")
        if not (isinstance(artifact_key, str) and artifact_key and "/" not in artifact_key
                and "\\" not in artifact_key and artifact_key not in (".", "..")):
            raise SealedStoreError("artifact_key must be a non-empty single path segment")
        _assert_metadata_only(receipt_meta)
        content_sha = sha256_hex(bytes(payload))
        stamped = dict(receipt_meta)
        stamped["content_sha256"] = content_sha
        stamped["byte_len"] = len(payload)
        return self._put_once(artifact_key, bytes(payload), canonical_json_bytes(stamped), content_sha)

    def quarantine(self, *, writer_identity: str, artifact_key: str, reason_meta: dict) -> dict:
        """Record an incomplete-capture quarantine (METADATA ONLY — never a payload), preserving any prior
        accepted artifact. Idempotent per (key, reason)."""
        if writer_identity != CAPTURE_WRITER_IDENTITY:
            raise SealedAccessDenied("only the capture identity may quarantine")
        _assert_metadata_only(reason_meta)
        return self._quarantine(artifact_key, canonical_json_bytes(reason_meta))

    def verify(self, *, artifact_key: str, expected_sha256: str) -> dict:
        """Re-hash the sealed payload and compare to ``expected_sha256`` WITHOUT returning any rows. Metadata
        only. Raises :class:`SealedVerifyError` on mismatch (fail closed)."""
        raw = self._read_payload_bytes(artifact_key)
        actual = sha256_hex(raw)
        if actual != expected_sha256:
            raise SealedVerifyError("sealed payload hash does not match the expected receipt hash")
        receipt = self.read_receipt(artifact_key=artifact_key)
        return {"artifact_key": artifact_key, "verified": True, "content_sha256": actual,
                "byte_len": len(raw), "row_count": receipt.get("row_count"),
                "range_start_utc": receipt.get("range_start_utc"), "cutoff_utc": receipt.get("cutoff_utc"),
                "coverage_verdict": receipt.get("coverage_verdict")}

    def read_payload(self, *, reader_principal: str, role_resolver, artifact_key: str, now_utc: str) -> bytes:
        """Return sealed payload BYTES only when the role DERIVED from the authenticated principal permits it.

        The effective reader role is resolved from ``reader_principal`` via ``role_resolver`` (an authenticated
        identity->role map, e.g. ``tim_is6_50_sealed_read_authority.IdentityRoleRegistry.role_for``). There is
        NO role parameter, so the CALLER CANNOT ASSERT A ROLE: a blocked principal cannot read by supplying an
        alternate role. A principal that resolves to no known reader role (``role_resolver`` returns a non-role
        or raises) is an UNKNOWN identity and is denied (deny-unknown). A blocked reader role
        (evaluator/researcher/release_builder) is denied until the registered window closes. Fail closed."""
        try:
            role = role_resolver(reader_principal)
        except Exception as exc:  # an unresolvable / unknown identity is denied, never leaked
            raise SealedAccessDenied("reader identity could not be authorized") from exc
        if not isinstance(role, str) or role not in READER_ROLES:
            raise SealedAccessDenied("reader identity is not bound to a known reader role")
        if role in PRE_CLOSE_BLOCKED_ROLES and not _window_closed(now_utc):
            raise SealedAccessDenied(
                f"role {role!r} cannot read sealed payload rows before the forward window closes "
                f"({WINDOW_CLOSE_UTC})")
        return self._read_payload_bytes(artifact_key)

    def read_receipt(self, *, artifact_key: str) -> dict:
        """Metadata receipt (bounds/counts/coverage/hashes/reason codes). Always available — exposes no rows."""
        from .contracts import strict_json_loads
        return strict_json_loads(self._read_receipt_bytes(artifact_key))

    # -- backend primitives ------------------------------------------------------------------------
    @abstractmethod
    def _put_once(self, artifact_key: str, payload: bytes, receipt_bytes: bytes, content_sha: str) -> dict: ...

    @abstractmethod
    def _quarantine(self, artifact_key: str, reason_bytes: bytes) -> dict: ...

    @abstractmethod
    def _read_payload_bytes(self, artifact_key: str) -> bytes: ...

    @abstractmethod
    def _read_receipt_bytes(self, artifact_key: str) -> bytes: ...


class InMemorySealedStore(SealedStore):
    """Isolated in-memory fixture store. Demonstrates the access/verify/write-once policy with no filesystem."""

    def __init__(self) -> None:
        self._payloads: dict[str, bytes] = {}
        self._receipts: dict[str, bytes] = {}
        self._quarantines: dict[str, bytes] = {}

    def _put_once(self, artifact_key, payload, receipt_bytes, content_sha):
        if artifact_key in self._payloads:
            if self._payloads[artifact_key] == payload:
                return {"status": "ALREADY_PRESENT", "artifact_key": artifact_key, "content_sha256": content_sha}
            raise SealedWriteConflict("a differing sealed payload already exists for this key (write-once)")
        self._payloads[artifact_key] = payload
        self._receipts[artifact_key] = receipt_bytes
        return {"status": "SEALED", "artifact_key": artifact_key, "content_sha256": content_sha}

    def _quarantine(self, artifact_key, reason_bytes):
        self._quarantines.setdefault(artifact_key, reason_bytes)
        # Prior accepted artifact (if any) is preserved; quarantine is recorded alongside.
        return {"status": "QUARANTINED", "artifact_key": artifact_key,
                "prior_artifact_preserved": artifact_key in self._payloads}

    def _read_payload_bytes(self, artifact_key):
        if artifact_key not in self._payloads:
            raise SealedStoreError("no sealed payload for this key")
        return self._payloads[artifact_key]

    def _read_receipt_bytes(self, artifact_key):
        if artifact_key not in self._receipts:
            raise SealedStoreError("no receipt for this key")
        return self._receipts[artifact_key]


class FilesystemSealedStore(SealedStore):
    """Write-once, atomic filesystem sealed store under a repo-external sealed ROOT. The real deployment
    additionally restricts the root with OS ACLs so only the capture identity can write and blocked roles
    cannot read; this class enforces the same POLICY logically so it is testable offline."""

    def __init__(self, root: str | os.PathLike) -> None:
        self._root = Path(root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)
        _harden_dir(self._root)  # owner-only sealed root (0700)

    def _dir(self, artifact_key: str) -> Path:
        return self._root / artifact_key

    def _put_once(self, artifact_key, payload, receipt_bytes, content_sha):
        final_dir = self._dir(artifact_key)
        if final_dir.exists():
            existing = final_dir / _PAYLOAD_NAME
            if existing.is_file() and existing.read_bytes() == payload:
                return {"status": "ALREADY_PRESENT", "artifact_key": artifact_key, "content_sha256": content_sha}
            raise SealedWriteConflict("a differing sealed payload already exists for this key (write-once)")
        staging_parent = self._root / ".staging"
        staging_parent.mkdir(parents=True, exist_ok=True)
        _harden_dir(staging_parent)
        staging = Path(tempfile.mkdtemp(dir=staging_parent, prefix="seal-"))  # mkdtemp is already 0700
        _harden_dir(staging)
        try:
            _write_once_owner_only(staging / _PAYLOAD_NAME, payload)       # 0600 from the first write
            _write_once_owner_only(staging / _RECEIPT_NAME, receipt_bytes)  # 0600 from the first write
            os.replace(staging, final_dir)  # atomic; the promoted dir keeps 0700; raises if final_dir exists
        except OSError:
            if final_dir.exists():
                existing = final_dir / _PAYLOAD_NAME
                if existing.is_file() and existing.read_bytes() == payload:
                    return {"status": "ALREADY_PRESENT", "artifact_key": artifact_key,
                            "content_sha256": content_sha}
                raise SealedWriteConflict("a differing sealed payload already exists for this key (write-once)")
            raise
        finally:
            if staging.exists():
                shutil.rmtree(staging, ignore_errors=True)
        return {"status": "SEALED", "artifact_key": artifact_key, "content_sha256": content_sha}

    def _quarantine(self, artifact_key, reason_bytes):
        qdir = self._root / ".quarantine" / artifact_key
        prior = self._dir(artifact_key).exists()
        if not qdir.exists():
            staging_parent = self._root / ".staging"
            staging_parent.mkdir(parents=True, exist_ok=True)
            _harden_dir(staging_parent)
            staging = Path(tempfile.mkdtemp(dir=staging_parent, prefix="seal-q-"))
            _harden_dir(staging)
            try:
                _write_once_owner_only(staging / _QUARANTINE_NAME, reason_bytes)  # 0600 from the first write
                qdir.parent.mkdir(parents=True, exist_ok=True)
                _harden_dir(qdir.parent)
                os.replace(staging, qdir)
            except OSError:
                pass  # a prior identical quarantine won the race; evidence is already retained
            finally:
                if staging.exists():
                    shutil.rmtree(staging, ignore_errors=True)
        return {"status": "QUARANTINED", "artifact_key": artifact_key, "prior_artifact_preserved": prior}

    def _read_payload_bytes(self, artifact_key):
        path = self._dir(artifact_key) / _PAYLOAD_NAME
        if not path.is_file():
            raise SealedStoreError("no sealed payload for this key")
        return path.read_bytes()

    def _read_receipt_bytes(self, artifact_key):
        path = self._dir(artifact_key) / _RECEIPT_NAME
        if not path.is_file():
            raise SealedStoreError("no receipt for this key")
        return path.read_bytes()
