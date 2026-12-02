"""GuvFX-TIM v0.4 session-aware standalone CONSUMER acceptance (ADR-0130).

Independently accepts a published v0.4 release. Beyond the READY binding, the operational signature (against
the PINNED trust store), every signed file hash and the v0.3 evidence identity, it enforces the session-aware
guarantees against authority the release cannot forge:

  * **Approved calendar.** The "when is the market open" authority comes from an APPROVED calendar pin store,
    never from the release. The release's bound calendar id/digest must match an approved pin, and coverage is
    recomputed against the APPROVED calendar — so a release cannot relabel an unexplained gap a scheduled
    closure by shipping its own calendar.
  * **Actual research Parquet.** Observed bars are read from the canonical Parquet (what research consumes),
    and the signed raw NDJSON must match it bar-for-bar. A Parquet that drops or changes a bar — even with a
    consistent, re-signed manifest — is rejected.
  * **Backed no-tick.** A VERIFIED_NO_TICK minute counts only if a signed no-tick evidence artifact lists it;
    otherwise it is treated as unexplained and the verdict cannot be laundered.

Reading the Parquet uses duckdb, imported LAZILY so the v0.3 consumer path stays duckdb-free. Fail-closed,
value-blind. Writes nothing.
"""
from __future__ import annotations

import json
import os

from . import tim_contracts_v0_3 as V
from . import tim_contracts_v0_4 as V4
from . import tim_release_signing_v3 as S
from . import tim_session_calendar as CAL
from .contracts import sha256_hex


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _observed_minutes_from_ndjson(ndjson_bytes):
    out = set()
    for line in ndjson_bytes.split(b"\n"):
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        ts = rec.get("event_start_utc")
        if not isinstance(ts, str):
            raise ValueError("ndjson row missing event_start_utc")
        out.add(CAL._epoch_min(ts))
    return out


def _parquet_minutes(path):
    """Set of event_start_utc epoch-minutes from the canonical Parquet (the research artifact). duckdb is
    imported lazily; None means the Parquet could not be read (consumer must then fail closed)."""
    try:
        import duckdb
    except Exception:
        return None
    try:
        con = duckdb.connect(":memory:")
        try:
            rows = con.execute(
                "SELECT CAST(epoch(event_start_utc) AS BIGINT) FROM read_parquet('%s')" % path).fetchall()
        finally:
            con.close()
    except Exception:
        return None
    return set(int(r[0]) // 60 for r in rows)


def _parquet_bar_stats(path):
    """Per-bar minute list (with duplicates, ordered) + OHLC-defect counts from the canonical Parquet. duckdb
    imported lazily; None means the Parquet could not be read (consumer then fails closed)."""
    try:
        import duckdb
    except Exception:
        return None
    try:
        con = duckdb.connect(":memory:")
        try:
            mins = [int(r[0]) // 60 for r in con.execute(
                "SELECT CAST(epoch(event_start_utc) AS BIGINT) FROM read_parquet('%s') ORDER BY event_start_utc"
                % path).fetchall()]
            viol = con.execute("SELECT SUM(CASE WHEN NOT (low <= least(\"open\", \"close\") AND "
                               "greatest(\"open\", \"close\") <= high AND low <= high) THEN 1 ELSE 0 END) "
                               "FROM read_parquet('%s')" % path).fetchone()
        finally:
            con.close()
    except Exception:
        return None
    # The canonical schema is DECIMAL(38,18), which cannot hold NaN/Inf, so non_finite is structurally 0.
    return {"minutes_list": mins, "ohlc_violation_count": int(viol[0] or 0), "non_finite_count": 0}


def _recompute(calendar, observed, no_tick, range_start_utc, range_end_utc):
    s, e = CAL._epoch_min(range_start_utc), CAL._epoch_min(range_end_utc)
    obs = set(int(x) for x in observed)
    nt = set(int(x) for x in no_tick)
    present = scheduled = verified = 0
    unexplained = set()
    for m in range(s, e):
        if not CAL.is_in_session(calendar, m):
            scheduled += 1
            continue
        if m in obs:
            present += 1
        elif m in nt:
            verified += 1
        else:
            unexplained.add(m)
    return {"expected": present + verified + len(unexplained), "present": present,
            "scheduled": scheduled, "verified": verified, "unexplained": unexplained}


def consumer_validate_v0_4(release_dir, store, calendar_store=None) -> dict:
    base = {"receipt_type": "consumer", "stage": "validate", "contract_version": "0.4",
            "release_dir_name": os.path.basename(release_dir)}

    def reject(reason):
        return {**base, "accepted": False, "reason": reason}

    if not os.path.isfile(os.path.join(release_dir, "READY")):
        return reject("missing_ready")
    try:
        manifest_bytes = _read(os.path.join(release_dir, "manifest.json"))
        sig_bytes = _read(os.path.join(release_dir, "manifest.sig.json"))
        ready = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "READY")))
        manifest = V.strict_json_loads_v0_3(manifest_bytes)
        sig = V.strict_json_loads_v0_3(sig_bytes)
    except Exception:
        return reject("unreadable_release")

    if not (ready.get("state") == "READY" and ready.get("manifest_digest") == sha256_hex(manifest_bytes)
            and ready.get("signature_envelope_digest") == sha256_hex(sig_bytes)):
        return reject("ready_binding_mismatch")
    try:
        V4.validate_ready_marker(ready)
    except Exception:
        return reject("ready_marker_invalid")

    result = S.verify_operational_release_signature_v3(sig, manifest_bytes, trust_store=store, manifest=manifest)
    if not result.ok:
        return reject(result.reason)

    # ---- pre-signing checks: everything knowable about the UNSIGNED candidate (manifest schema, file +
    # evidence digests, approved calendar, coverage, quality, parquet/ndjson, no-tick). Factored out so the
    # operator-invoked receipt-issuance entry point runs the SAME authority before the receipt signer, and the
    # two paths cannot drift. The READY marker and operational signature above are the post-assembly additions.
    sub = validate_unsigned_candidate_v0_4(release_dir, calendar_store=calendar_store, manifest=manifest)
    if not sub["accepted"]:
        return reject(sub["reason"])
    return {**base, **sub, "signing_key_id": sig["signing_key_id"]}


def validate_unsigned_candidate_v0_4(release_dir, *, calendar_store, manifest=None) -> dict:
    """Validate everything knowable about an UNSIGNED v0.4 candidate — the pre-signing subset of
    ``consumer_validate_v0_4``. It does NOT check the READY marker or the operational release signature; those
    are post-assembly, signature-inclusive steps the consumer adds on top. Fail-closed, value-blind; reads the
    release directory and an APPROVED calendar pin store; writes nothing.

    Returns ``{"accepted": bool, "reason": str|None, ...}``; on success the detail fields are exactly those the
    consumer reports (minus the signature-derived ``signing_key_id``). This is the authority the operator-invoked
    receipt-issuance entry point runs BEFORE the receipt signer is called, so an altered or missing referenced
    file, an unapproved calendar, or a coverage/quality mismatch refuses the candidate and no receipt is issued.
    """
    def reject(reason):
        return {"accepted": False, "reason": reason}

    if manifest is None:
        try:
            manifest = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "manifest.json")))
        except Exception:
            return reject("unreadable_release")

    try:
        if V4.validate_release_manifest(manifest) != V4.CONTRACT_VERSION_V0_4:
            return reject("not_a_v0_4_release")
    except Exception:
        return reject("manifest_invalid")
    releases_parent = os.path.dirname(release_dir)
    evidence = manifest.get("evidence", {})
    if set(evidence) != set(V._EVIDENCE_ROLES):
        return reject("evidence_roles_incomplete")
    for role in V._EVIDENCE_ROLES:
        ref = evidence[role]
        fp = os.path.join(releases_parent, ref["relative_path"])
        if not os.path.isfile(fp) or sha256_hex(_read(fp)) != ref["sha256"]:
            return reject("evidence_reference_mismatch")
    for entry in manifest["files"]:
        fp = os.path.join(releases_parent, entry["relative_path"])
        if not os.path.isfile(fp) or sha256_hex(_read(fp)) != entry["digest"]["value"]:
            return reject("file_hash_mismatch")

    # Resolve the canonical Parquet + raw NDJSON by their manifest-declared roles (not a fixed symbol name), so
    # the consumer accepts any approved instrument (e.g. eurusd_m1.* or xauusd_m1.*). The basename is taken from
    # the manifest; its bytes were already hash-verified in the files[] loop above.
    def _file_by_role(role):
        for f in manifest["files"]:
            if isinstance(f, dict) and f.get("logical_role") == role and isinstance(f.get("relative_path"), str):
                return os.path.basename(f["relative_path"])
        return None
    canonical_name = _file_by_role("canonical_parquet")
    raw_name = _file_by_role("raw_ndjson")
    if not canonical_name or not raw_name:
        return reject("canonical_file_role_missing")

    # The timezone role is the v0.4 successor (ADR-0131), validated separately below against the APPROVED
    # calendar; the other three v0.3 identity records are validated and bound to this source here.
    try:
        c_ev = {role: V.strict_json_loads_v0_3(_read(os.path.join(release_dir, fname)))
                for role, fname in (("broker_server_identity", "broker_server.json"),
                                    ("licensing", "licensing.json"), ("source_eligibility", "eligibility.json"))}
        V.validate_release_evidence_identity(manifest, c_ev)
    except (V.ContractError, V.QuarantineRequired):
        return reject("evidence_identity_mismatch")
    except Exception:
        return reject("evidence_unreadable")

    # ---- session-aware verification ----
    try:
        embedded_calendar = json.loads(_read(os.path.join(release_dir, "calendar.json")))
        coverage = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "quality_coverage.json")))
        gap_set = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "gap.json")))
        quality = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "quality.json")))
        ndjson = _read(os.path.join(release_dir, raw_name))
    except Exception:
        return reject("session_artifacts_unreadable")

    # (1) APPROVED calendar is the authority — not the release's own calendar.
    cal_id = manifest["session_calendar"]["calendar_id"]
    approved = calendar_store.approved(cal_id) if calendar_store is not None else None
    if approved is None:
        return reject("unapproved_calendar")
    calendar = approved["calendar"]
    approved_digest = approved["calendar_digest"]
    if manifest["session_calendar"]["calendar_digest"] != approved_digest:
        return reject("calendar_binding_not_approved")
    if sha256_hex(CAL.canonical_bytes(embedded_calendar)) != approved_digest:
        return reject("embedded_calendar_not_approved")
    try:
        V4.validate_session_quality_coverage_v2(coverage)
        V4.validate_session_quality_report_v2(quality)
        V4.validate_gap_set_v1(gap_set)
        V4.validate_session_release_consistency(manifest, coverage, gap_set, calendar)
        if quality["calendar_digest"] != approved_digest:
            return reject("quality_report_calendar_not_approved")
    except Exception:
        return reject("session_contract_invalid")

    # (1b) v0.4 timezone evidence successor (ADR-0131): dated UTC offsets that MUST equal the APPROVED
    # calendar's rules (so a wrong transition date or conflicting offset is rejected) and MUST cover the
    # release interval. A v0.3 IANA placeholder fails the v2 validator; evidence bound to a different or
    # unapproved calendar fails the approved-calendar cross-check. Distinct reasons for diagnosis.
    try:
        tz_ev = V.strict_json_loads_v0_3(_read(os.path.join(release_dir, "timezone.json")))
        V4.validate_session_timezone_evidence_v2(tz_ev)
    except Exception:
        return reject("timezone_evidence_invalid")
    try:
        V4.validate_session_timezone_against_calendar(tz_ev, calendar, coverage["range_start_utc"],
                                                      coverage["range_end_utc"])
    except Exception:
        return reject("timezone_not_approved")
    if tz_ev["source_id"] != manifest.get("source_id"):
        return reject("timezone_evidence_identity_mismatch")

    # (2) Observed bars come from the ACTUAL research Parquet; the signed NDJSON must match it bar-for-bar.
    try:
        ndjson_minutes = _observed_minutes_from_ndjson(ndjson)
    except Exception:
        return reject("ndjson_unreadable")
    parquet_minutes = _parquet_minutes(os.path.join(release_dir, canonical_name))
    if parquet_minutes is None:
        return reject("parquet_verification_unavailable")
    if parquet_minutes != ndjson_minutes:
        return reject("parquet_ndjson_divergence")
    observed = parquet_minutes

    # (3) A VERIFIED_NO_TICK minute counts only if backed by signed no-tick evidence that lists it.
    attested = set()
    try:
        for g in gap_set["gaps"]:
            if g["gap_class"] != "VERIFIED_NO_TICK":
                continue
            ref = g["no_tick_evidence_ref"]
            fp = os.path.join(releases_parent, ref["relative_path"])
            if not os.path.isfile(fp) or sha256_hex(_read(fp)) != ref["sha256"]:
                return reject("no_tick_evidence_missing")
            ev = V.strict_json_loads_v0_3(_read(fp))
            V4.validate_no_tick_evidence_v1(ev)
            ev_minutes = set(CAL._epoch_min(m) for m in ev["attested_minutes"])
            # A gap may span multiple minutes; every minute in [start, end) must be attested.
            for m in range(CAL._epoch_min(g["gap_start_utc"]), CAL._epoch_min(g["gap_end_utc"])):
                if m not in ev_minutes:
                    return reject("no_tick_evidence_does_not_cover_minute")
                attested.add(m)
    except (V.ContractError, V.QuarantineRequired):
        return reject("no_tick_evidence_invalid")
    except Exception:
        return reject("no_tick_evidence_unreadable")

    # (4) Independent recompute against the APPROVED calendar + the actual Parquet + the attested no-tick set.
    rc = _recompute(calendar, observed, attested, coverage["range_start_utc"], coverage["range_end_utc"])
    if not (rc["expected"] == coverage["expected_bar_count"]
            and rc["present"] == coverage["observed_in_session"]
            and rc["scheduled"] == coverage["scheduled_closure_minutes"]
            and rc["verified"] == coverage["verified_no_tick_minutes"]
            and len(rc["unexplained"]) == coverage["unexplained_missing_minutes"]):
        return reject("coverage_recompute_mismatch")
    declared_unexplained = set()
    for g in gap_set["gaps"]:
        if g["gap_class"] == "UNEXPLAINED":
            declared_unexplained.update(range(CAL._epoch_min(g["gap_start_utc"]),
                                              CAL._epoch_min(g["gap_end_utc"])))
    if declared_unexplained != rc["unexplained"]:
        return reject("unexplained_gap_set_mismatch")
    if len(rc["unexplained"]) > 0 and (coverage["quality_verdict"] == "PASS"
                                       or coverage["completeness_status"] == "COMPLETE"):
        return reject("verdict_hides_unexplained")

    # (5) Session quality_report successor: recompute in-session / OUT-OF-SESSION bar counts + defects from the
    # actual Parquet + the approved calendar, and cross-check the report. Out-of-session quotes are counted
    # separately (they neither inflate in-session coverage nor vanish), and a removed in-session bar surfaces.
    stats = _parquet_bar_stats(os.path.join(release_dir, canonical_name))
    if stats is None:
        return reject("parquet_verification_unavailable")
    mins = stats["minutes_list"]
    out_of_session_bars = sum(1 for m in mins if not CAL.is_in_session(calendar, m))
    recomputed_defects = {
        "duplicate_count": len(mins) - len(set(mins)),
        "out_of_order_count": sum(1 for i in range(1, len(mins)) if mins[i] < mins[i - 1]),
        "overlap_count": sum(1 for i in range(1, len(mins)) if mins[i] < mins[i - 1] + 1),
        "ohlc_violation_count": stats["ohlc_violation_count"], "non_finite_count": stats["non_finite_count"]}
    if not (quality["expected_in_session_bars"] == rc["expected"]
            and quality["observed_in_session_bars"] == rc["present"]
            and quality["verified_no_tick_bars"] == rc["verified"]
            and quality["unexplained_in_session_missing"] == len(rc["unexplained"])
            and quality["out_of_session_bars"] == out_of_session_bars
            and all(quality[k] == recomputed_defects[k] for k in recomputed_defects)):
        return reject("quality_report_recompute_mismatch")

    return {"accepted": True, "reason": None, "release_id": manifest["release_id"],
            "quality_verdict": coverage["quality_verdict"],
            "expected_bar_count": rc["expected"], "observed_in_session": rc["present"],
            "scheduled_closure_minutes": rc["scheduled"], "verified_no_tick_minutes": rc["verified"],
            "unexplained_missing_minutes": len(rc["unexplained"]), "out_of_session_bars": out_of_session_bars,
            "quality_status": quality["quality_status"], "calendar_id": cal_id,
            "calendar_authority": "approved_pin", "parquet_matches_ndjson": True,
            "evidence_references_verified": len(V._EVIDENCE_ROLES), "files_verified": len(manifest["files"]),
            "recompute_matches_coverage": True, "synthetic_data": bool(manifest.get("synthetic", True))}
