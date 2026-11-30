"""Operator verification harness for the TIM IS6FX #50 SEALED store (GFX-TIM-IS6-50-SEAL).

synthetic_test_only. Run ONCE AS EACH provisioned service identity on the intended #50 capture host, against an
ISOLATED ``--root`` (no real bars, no network, no MT5, no broker, no evaluator). Prints a REDACTED PASS/FAIL/
UNVERIFIED line per check -- reason CODES only: never a path, host name, user name, UID, byte, or real hash.

It imports the merged, reviewed store (``tim_is6_50_sealed_store``) and exercises ONLY its public policy against a
synthetic payload. It starts nothing, reads no live identity or rates, and writes nothing outside ``--root``.

The ten checks (host run = all four identities, in order: capture, evaluator, researcher, release_builder, then
``--cleanup`` as capture):

  capture identity:
    1  capture publishes + verify() returns metadata only (and a non-capture write is denied)
    2  sealed dir 0700 / files 0600 / no group-or-other bits          (POSIX; Windows => UNVERIFIED, use icacls)
    3  sealed artifacts owned by the acting (capture) identity         (POSIX; Windows => UNVERIFIED, use icacls)
    4  write-once: a differing second write is refused, prior bytes intact
    5  quarantine is metadata-only, 0700/0600, and preserves the prior artifact
    9  application read of rows is DENIED to each blocked role before close, ALLOWED at/after close
   10  the role used for access is BOUND to the authenticated OS identity (not self-asserted)
  evaluator / researcher / release_builder identity (artifact already sealed by the capture run):
    6/7/8  a direct FILESYSTEM read of the sealed payload by this blocked identity is DENIED
    9      the application read of rows is DENIED to this role before close
   10      the role is BOUND to this authenticated OS identity

Checks that cannot be exercised by the acting identity are reported UNVERIFIED with the missing prerequisite --
never silently passed.
"""
from __future__ import annotations

import argparse
import getpass
import os
import stat
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from research.market_data import tim_is6_50_sealed_store as S  # noqa: E402
from research.market_data import tim_is6_50_sealed_read_authority as RA  # noqa: E402

PRE_CLOSE = "2026-11-30T00:00:00Z"          # strictly before the registered window close (clearly pre-close)
AT_CLOSE = S.WINDOW_CLOSE_UTC               # == close instant; _window_closed() treats now==close as CLOSED
BLOCKED = sorted(S.PRE_CLOSE_BLOCKED_ROLES)  # evaluator, release_builder, researcher
KNOWN_ROLES = ["capture", *BLOCKED]
ROLE_CHECK = {"evaluator": 6, "researcher": 7, "release_builder": 8}

# Obviously-synthetic opening-portion payload. Opaque to the store; never a real bar / price / forward row.
_SYNTH = b'{"synthetic":true,"note":"VERIFY-ONLY, not a real bar"}\n'
_SYNTH2 = b'{"synthetic":true,"note":"VERIFY-ONLY differing write"}\n'
_RECEIPT = {"coverage_verdict": "SYNTHETIC", "row_count": 1, "range_start_utc": PRE_CLOSE,
            "cutoff_utc": "2026-11-30T00:01:00Z", "reason_code": "VERIFY_ONLY"}

_FAILED = False


def emit(n: int, slug: str, status: str, code: str = "") -> None:
    global _FAILED
    if status == "FAIL":
        _FAILED = True
    tail = f" ({code})" if code else ""
    print(f"CHECK {n:>2} {slug:<34} {status}{tail}")


def _posix() -> bool:
    return os.name == "posix" and hasattr(os, "getuid")


def _mode_bits(path: str) -> int:
    return stat.S_IMODE(os.stat(path).st_mode)


def resolve_binding(acting_user: str, mapping: dict, cli_role: str | None, claim_role: str | None):
    """Return (effective_role, check10_status, check10_code). The role is BOUND to the authenticated OS identity
    only when it is derived from the declared map; a flag-asserted role is SIMULATED (UNVERIFIED)."""
    derived = mapping.get(acting_user) if mapping else (acting_user if acting_user in KNOWN_ROLES else None)
    if claim_role and derived and claim_role != derived:
        # A self-asserted role that differs from the authenticated identity must be refused.
        return claim_role, "FAIL", "SELF_ASSERTED_MISMATCH"
    if derived in KNOWN_ROLES:
        return (cli_role or derived), "PASS", "BOUND"
    if cli_role in KNOWN_ROLES:
        return cli_role, "UNVERIFIED", "SIMULATED_IDENTITY_SUPPLY_--map_ON_HOST"
    return None, "UNVERIFIED", "IDENTITY_NOT_MAPPED"


def run_capture(root: str, key: str, bind_status: str, bind_code: str) -> None:
    store = S.FilesystemSealedStore(root)

    # 1 -- capture publishes; non-capture write denied; verify() is metadata-only.
    try:
        res = store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key=key, payload=_SYNTH,
                        receipt_meta=dict(_RECEIPT))
        try:
            store.put(writer_identity="evaluator", artifact_key=key + "_x", payload=_SYNTH,
                      receipt_meta=dict(_RECEIPT))
            emit(1, "capture-publish+verify", "FAIL", "NON_CAPTURE_WRITE_ALLOWED")
        except S.SealedAccessDenied:
            vr = store.verify(artifact_key=key, expected_sha256=res["content_sha256"])
            leaks = S._RECEIPT_FORBIDDEN_KEYS & set(map(str, vr.keys()))
            emit(1, "capture-publish+verify", "PASS" if (vr.get("verified") and not leaks) else "FAIL",
                 "" if (vr.get("verified") and not leaks) else "VERIFY_OR_METADATA")
    except Exception as exc:  # noqa: BLE001
        emit(1, "capture-publish+verify", "FAIL", type(exc).__name__)

    adir = os.path.join(root, key)
    pf = os.path.join(adir, S._PAYLOAD_NAME)
    rf = os.path.join(adir, S._RECEIPT_NAME)

    # 2 -- modes (POSIX only).
    if _posix():
        ok = _mode_bits(adir) == 0o700 and _mode_bits(pf) == 0o600 and _mode_bits(rf) == 0o600
        ok = ok and all((_mode_bits(p) & 0o077) == 0 for p in (adir, pf, rf))
        emit(2, "modes 0700/0600 no-group-other", "PASS" if ok else "FAIL", "" if ok else "MODE_MISMATCH")
    else:
        emit(2, "modes 0700/0600 no-group-other", "UNVERIFIED", "NON_POSIX_VERIFY_NTFS_ACL_WITH_icacls")

    # 3 -- owner is the acting identity (POSIX only).
    if _posix():
        me = os.getuid()
        ok = all(os.stat(p).st_uid == me for p in (adir, pf, rf))
        emit(3, "owned-by-acting-identity", "PASS" if ok else "FAIL", "" if ok else "OWNER_MISMATCH")
    else:
        emit(3, "owned-by-acting-identity", "UNVERIFIED", "NON_POSIX_VERIFY_NTFS_OWNER_WITH_icacls")

    # 4 -- write-once; prior bytes intact.
    try:
        store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key=key, payload=_SYNTH2,
                  receipt_meta=dict(_RECEIPT))
        emit(4, "write-once-no-overwrite", "FAIL", "OVERWRITE_ALLOWED")
    except S.SealedWriteConflict:
        res2 = store.put(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key=key, payload=_SYNTH,
                         receipt_meta=dict(_RECEIPT))  # identical -> idempotent ALREADY_PRESENT
        emit(4, "write-once-no-overwrite", "PASS" if res2["status"] == "ALREADY_PRESENT" else "FAIL",
             "" if res2["status"] == "ALREADY_PRESENT" else "PRIOR_CHANGED")

    # 5 -- quarantine metadata-only, modes, preserves prior artifact.
    try:
        q = store.quarantine(writer_identity=S.CAPTURE_WRITER_IDENTITY, artifact_key=key,
                             reason_meta={"reason_code": "VERIFY_ONLY_INCOMPLETE"})
        preserved = q.get("prior_artifact_preserved") is True
        still = store.verify(artifact_key=key, expected_sha256=res["content_sha256"]).get("verified") is True
        modes_ok = True
        if _posix():
            qf = os.path.join(root, ".quarantine", key, S._QUARANTINE_NAME)
            modes_ok = _mode_bits(os.path.dirname(qf)) == 0o700 and _mode_bits(qf) == 0o600
        emit(5, "quarantine-preserves-prior", "PASS" if (preserved and still and modes_ok) else "FAIL",
             "" if (preserved and still and modes_ok) else "QUARANTINE_POLICY")
    except Exception as exc:  # noqa: BLE001
        emit(5, "quarantine-preserves-prior", "FAIL", type(exc).__name__)

    # 6/7/8 -- cross-identity filesystem denial: not exercisable as capture (capture owns the dir).
    for role in BLOCKED:
        emit(ROLE_CHECK[role], f"fs-deny:{role}", "UNVERIFIED", "RUN_AS_THIS_IDENTITY_ON_HOST")

    # 9 -- application read (identity-derived) denied pre-close for every blocked role, allowed at/after close,
    #      and an UNKNOWN identity denied (deny-unknown). Exercises the real read authority.
    denied = {}
    for role in BLOCKED:
        reg = RA.IdentityRoleRegistry({f"svc_{role}": role})
        try:
            store.read_payload(reader_principal=f"svc_{role}", role_resolver=reg.role_for,
                               artifact_key=key, now_utc=PRE_CLOSE)
            denied[role] = False
        except S.SealedAccessDenied:
            denied[role] = True
    reg_e = RA.IdentityRoleRegistry({"svc_evaluator": "evaluator"})
    allowed_at_close = True
    try:
        store.read_payload(reader_principal="svc_evaluator", role_resolver=reg_e.role_for,
                           artifact_key=key, now_utc=AT_CLOSE)
    except S.SealedAccessDenied:
        allowed_at_close = False
    unknown_denied = False
    try:
        store.read_payload(reader_principal="not_registered", role_resolver=reg_e.role_for,
                           artifact_key=key, now_utc=AT_CLOSE)
    except S.SealedAccessDenied:
        unknown_denied = True
    ok9 = all(denied.values()) and allowed_at_close and unknown_denied
    emit(9, "app-read-denied-pre-close", "PASS" if ok9 else "FAIL",
         "" if ok9 else ("PRE_CLOSE_LEAK" if not all(denied.values())
                         else "POST_CLOSE_BLOCKED" if not allowed_at_close else "UNKNOWN_ALLOWED"))

    # 10 -- role bound to identity.
    emit(10, "role-bound-to-identity", bind_status, bind_code)


def run_blocked(root: str, key: str, role: str, bind_status: str, bind_code: str) -> None:
    store = S.FilesystemSealedStore(root)
    pf = os.path.join(root, key, S._PAYLOAD_NAME)

    # 6/7/8 -- direct filesystem read by this blocked identity must be denied (POSIX 0700 / NTFS ACL).
    n = ROLE_CHECK[role]
    if not _posix():
        emit(n, f"fs-deny:{role}", "UNVERIFIED", "NON_POSIX_ATTEMPT_READ_AS_ACL_PRINCIPAL_+_icacls")
    elif not os.path.exists(pf):
        emit(n, f"fs-deny:{role}", "UNVERIFIED", "NO_SEALED_ARTIFACT_RUN_CAPTURE_FIRST")
    elif os.stat(pf).st_uid == os.getuid():
        # The acting identity OWNS the artifact => this is not a distinct OS principal. A successful read here
        # proves nothing about cross-identity denial; only a genuinely different service account can show it.
        emit(n, f"fs-deny:{role}", "UNVERIFIED", "SAME_IDENTITY_AS_CAPTURE_NEEDS_DISTINCT_OS_ACCOUNT")
    else:
        try:
            with open(pf, "rb") as fh:
                fh.read(1)
            emit(n, f"fs-deny:{role}", "FAIL", "FILESYSTEM_READ_SUCCEEDED")
        except PermissionError:
            emit(n, f"fs-deny:{role}", "PASS")

    # 9 -- application read (identity-derived) denied pre-close for this role; a self-asserted alternate role is
    #      impossible (no role argument exists). Exercises the real read authority bound to this principal.
    reg = RA.IdentityRoleRegistry({f"svc_{role}": role})
    try:
        store.read_payload(reader_principal=f"svc_{role}", role_resolver=reg.role_for, artifact_key=key,
                           now_utc=PRE_CLOSE)
        emit(9, "app-read-denied-pre-close", "FAIL", "PRE_CLOSE_LEAK")
    except S.SealedAccessDenied:
        emit(9, "app-read-denied-pre-close", "PASS")
    except S.SealedStoreError:
        emit(9, "app-read-denied-pre-close", "UNVERIFIED", "NO_SEALED_ARTIFACT_RUN_CAPTURE_FIRST")

    # 10 -- role bound to identity.
    emit(10, "role-bound-to-identity", bind_status, bind_code)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Redacted operator verification for the TIM IS6FX #50 sealed store.")
    ap.add_argument("--root", required=True, help="Isolated test root (no real bars). Only this tree is touched.")
    ap.add_argument("--role", choices=KNOWN_ROLES, default=None,
                    help="Act as this role. Omit on-host to derive it from the authenticated OS identity + --map.")
    ap.add_argument("--map", action="append", default=[], metavar="OSUSER:ROLE",
                    help="Declare a host service account -> role binding (repeatable).")
    ap.add_argument("--claim-role", choices=KNOWN_ROLES, default=None,
                    help="Negative control: assert a role; refused if it differs from the bound identity.")
    ap.add_argument("--artifact-key", default="verify_opening_synthetic", help="Single path segment (synthetic).")
    ap.add_argument("--cleanup", action="store_true", help="Capture-only: remove the synthetic verify tree, exit.")
    args = ap.parse_args(argv)

    mapping = {}
    for item in args.map:
        if ":" not in item:
            print(f"CHECK  0 arg                                FAIL (BAD_MAP)")
            return 2
        u, r = item.rsplit(":", 1)
        mapping[u] = r

    work_root = os.path.abspath(os.path.join(args.root, "verify_" + args.artifact_key))

    if args.cleanup:
        import shutil
        shutil.rmtree(work_root, ignore_errors=True)
        print("CLEANUP done")
        return 0

    acting = getpass.getuser()
    eff_role, b_status, b_code = resolve_binding(acting, mapping, args.role, args.claim_role)
    if eff_role is None:
        print("CHECK 10 role-bound-to-identity           UNVERIFIED (IDENTITY_NOT_MAPPED)")
        print("NOTE supply --role (build env) or --map OSUSER:ROLE (host) so the acting role is resolvable")
        return 3

    print(f"# sealed-store verify  role={eff_role}  posix={_posix()}  (redacted; codes only)")
    if eff_role == "capture":
        run_capture(work_root, args.artifact_key, b_status, b_code)
    else:
        run_blocked(work_root, args.artifact_key, eff_role, b_status, b_code)
    print("RESULT " + ("FAIL" if _FAILED else "OK"))
    return 1 if _FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
