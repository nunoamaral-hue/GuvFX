"""v0.4 session-aware timezone-evidence successor (ADR-0131) — regression evidence.

The v0.3 timezone_evidence role names ONE real IANA zone; a broker whose server clock uses one offset
magnitude on a DIFFERENT DST transition calendar (e.g. EET/EEST +2/+3 on US-DST timing) has no such zone and
cannot be represented truthfully across an offset change. The v2 successor represents the source timezone as
EXPLICIT dated UTC-offset rules bound to the APPROVED calendar.

Proves: (a) the contract validates complete/unambiguous coverage and rejects overlapping, uncovered,
conflicting, non-VERIFIED and unapproved cases; (b) a COMPLETE release SPANNING an offset change builds with a
disposable key, signs, assembles, publishes to an isolated destination and validates; (c) a wrong transition,
conflicting evidence (different calendar) and a v0.3 IANA placeholder are rejected; (d) a production
(synthetic=False) build fails closed when real evidence is missing. No real snapshot or operational key.
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO_ROOT, os.path.join(REPO_ROOT, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from research.market_data import tim_contracts_v0_4 as V4  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402

try:
    import duckdb  # noqa: F401
    from research.market_data import tim_ed25519 as E  # noqa: E402
    import tim_session_release_builder as B  # noqa: E402
    import tim_release_v3_operational_proof as P  # noqa: E402
    import tim_release_cli as CLI  # noqa: E402
    _HAVE = True
except Exception:
    _HAVE = False

_SRC = "mt5_tz_v2_src"
_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-03-01T00:00:00Z"
# A calendar whose server offset CHANGES mid-range: +2 from 1 Feb, +3 from 10 Feb. 24/7 session so coverage is
# trivial and the test isolates the offset-change behaviour.
_RULES = [{"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 7200, "label": "winter +2"},
          {"effective_from_utc": "2026-02-10T00:00:00Z", "offset_seconds": 10800, "label": "summer +3"}]


def _cal(cal_id="tz_v2_2rule", rules=None):
    return {"schema_version": "1.0", "calendar_id": cal_id, "source_id": _SRC,
            "iana_timezone": "synthetic-us-dst-tracked", "timeframe_seconds": 60,
            "utc_offset_rules": [dict(r) for r in (rules if rules is not None else _RULES)],
            "weekly_sessions_local": {str(i): [["00:00", "24:00"]] for i in range(1, 8)},
            "holidays": [], "exceptional_sessions_local": {}}


class TestTimezoneV2Contract(unittest.TestCase):
    """Validator-level: no duckdb, no signing."""

    def _rec(self, **over):
        cal = _cal()
        rec = B.session_timezone_evidence_from_calendar(
            cal, "2026-02-09T00:00:00Z", "2026-02-11T00:00:00Z", _SRC,
            observed_at_utc=_CREATED, synthetic=True)
        rec.update(over)
        return rec, cal

    def test_valid_two_rule_record_passes_and_binds_calendar(self):
        rec, cal = self._rec()
        V4.validate_session_timezone_evidence_v2(rec)
        V4.validate_session_timezone_against_calendar(rec, cal, "2026-02-09T00:00:00Z", "2026-02-11T00:00:00Z")
        self.assertEqual(len(rec["utc_offset_rules"]), 2)
        self.assertEqual([r["offset_seconds"] for r in rec["utc_offset_rules"]], [7200, 10800])

    def test_overlapping_rules_rejected(self):
        rec, _ = self._rec(utc_offset_rules=[
            {"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 7200, "label": "a"},
            {"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 10800, "label": "b"}])
        with self.assertRaises(V4.ContractError):
            V4.validate_session_timezone_evidence_v2(rec)

    def test_uncovered_leading_period_rejected(self):
        # First rule starts AFTER the range start -> the start is uncovered.
        rec, _ = self._rec(utc_offset_rules=[
            {"effective_from_utc": "2026-02-10T00:00:00Z", "offset_seconds": 10800, "label": "late"}])
        with self.assertRaises(V4.ContractError):
            V4.validate_session_timezone_evidence_v2(rec)

    def test_mirrors_calendar_permissiveness_redundant_offset_and_empty_label(self):
        # The evidence is a verbatim restatement of the approved calendar, which itself permits a redundant
        # adjacent offset and an empty label; the evidence validator must therefore accept them too (so no
        # valid approved calendar is left without an acceptable evidence). It fails closed, never open.
        rec, _ = self._rec(utc_offset_rules=[
            {"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 7200, "label": ""},
            {"effective_from_utc": "2026-02-10T00:00:00Z", "offset_seconds": 7200, "label": "b"}])
        V4.validate_session_timezone_evidence_v2(rec)  # accepted, matching validate_calendar's rule constraints

    def test_non_verified_status_rejected(self):
        rec, _ = self._rec(timezone_status="INCONCLUSIVE")
        with self.assertRaises(V4.ContractError):
            V4.validate_session_timezone_evidence_v2(rec)

    def test_wrong_transition_fails_calendar_crosscheck(self):
        # Structurally valid, but the transition date differs from the approved calendar.
        rec, cal = self._rec(utc_offset_rules=[
            {"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 7200, "label": "winter +2"},
            {"effective_from_utc": "2026-02-05T00:00:00Z", "offset_seconds": 10800, "label": "early +3"}])
        V4.validate_session_timezone_evidence_v2(rec)  # passes structural
        with self.assertRaises(V4.ContractError):
            V4.validate_session_timezone_against_calendar(rec, cal, "2026-02-09T00:00:00Z", "2026-02-11T00:00:00Z")

    def test_unapproved_calendar_binding_rejected(self):
        rec, _ = self._rec()
        other = _cal(cal_id="some_other_calendar")
        with self.assertRaises(V4.ContractError):
            V4.validate_session_timezone_against_calendar(rec, other, "2026-02-09T00:00:00Z", "2026-02-11T00:00:00Z")


class _Prov:
    def __init__(self, seed=b"\x55" * 32):
        h = hashlib.sha512(seed).digest(); a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]; self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self): return self._A

    def sign(self, m):
        m = bytes(m); r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r)); k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        return rpt + ((r + k * self._a) % E._L).to_bytes(32, "little")


def _write_store(path, prov):
    pub = bytes(prov.public_key_raw()); fp = sha256_hex(pub)
    with open(path, "w") as fh:
        json.dump({"schema_version": "1.0", "keys": [{"signing_key_id": "ed25519-" + fp[:32], "algorithm": "ed25519-v1",
                  "public_key": pub.hex(), "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
                  "not_after_utc": _KV["not_after_utc"], "status": "active"}]}, fh)


def _write_calstore(path, cal):
    with open(path, "w") as fh:
        json.dump({"schema_version": "1.0", "calendars": [{"calendar_id": cal["calendar_id"],
                  "calendar_digest": CAL.calendar_digest(cal), "status": "approved", "calendar": cal}]}, fh)


def _run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = CLI.main(argv)
    return rc, json.loads(buf.getvalue().strip().splitlines()[-1])


def _rb(p):
    with open(p, "rb") as fh:
        return fh.read()


@unittest.skipUnless(_HAVE, "duckdb required")
class TestTimezoneV2FullPath(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tim-tzv2-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.cal = _cal()
        self.prov = _Prov()
        self.kid = "ed25519-" + sha256_hex(bytes(self.prov.public_key_raw()))[:32]
        self.store = os.path.join(self.tmp, "ks.json"); _write_store(self.store, self.prov)
        self.calstore = os.path.join(self.tmp, "cs.json"); _write_calstore(self.calstore, self.cal)

    def _build(self, rid):
        # 2 days from 2026-02-09 00:00Z -> crosses the 2026-02-10 offset change. 24/7 => all in-session.
        return B.build_session_release(self.tmp, calendar=self.cal, release_id=rid, source_id=_SRC,
            signing_key_id=self.kid, producer_identity="guvfx_tim_producer", created_at_utc=_CREATED,
            key_validity=_KV, start_utc="2026-02-09T00:00:00Z", count=2880, synthetic=True)

    def _publish_validate(self, built, rid, resign=None):
        cand = built["rel_dir"]
        sigout = os.path.join(self.tmp, rid + ".sig")
        env, _ = P.build_v3_envelope(self.prov, json.load(open(os.path.join(cand, "request.fields.json"))))
        fd = os.open(sigout, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, (json.dumps(env, sort_keys=True) + "\n").encode()); os.close(fd)
        rc, rec = _run(["assemble", "--candidate", cand, "--signature", sigout, "--trust-store", self.store])
        self.assertEqual((rc, rec["state"]), (0, "SEALED"), rec)
        mount = os.path.join(self.tmp, rid + "_m"); os.makedirs(mount)
        with open(os.path.join(mount, CLI.SCOPE_MARKER), "w") as fh:
            json.dump({"producer_identity": "guvfx-tim-producer", "scope": "exchange/releases"}, fh)
        rc, rec = _run(["publish", "--candidate", cand, "--mount-root", mount])
        self.assertEqual((rc, rec["result"]), (0, "published"), rec)
        pub = os.path.join(mount, "exchange", "releases", rid)
        if resign:
            resign(pub)
            man = json.loads(_rb(os.path.join(pub, "manifest.json")))
            parent = os.path.dirname(pub)
            for f in man["files"]:
                data = _rb(os.path.join(parent, f["relative_path"]))
                f["digest"]["value"] = sha256_hex(data); f["byte_size"] = len(data)
            for _role, ref in man["evidence"].items():
                ref["sha256"] = sha256_hex(_rb(os.path.join(parent, ref["relative_path"])))
            mb = canonical_json_bytes(man)
            with open(os.path.join(pub, "manifest.json"), "wb") as fh:
                fh.write(mb)
            flds = dict(built["fields"]); flds["manifest_digest"] = sha256_hex(mb)
            env2, _ = P.build_v3_envelope(self.prov, flds); sigb = canonical_json_bytes(env2)
            with open(os.path.join(pub, "manifest.sig.json"), "wb") as fh:
                fh.write(sigb)
            ready = json.loads(_rb(os.path.join(pub, "READY")))
            ready["manifest_digest"] = sha256_hex(mb); ready["signature_envelope_digest"] = sha256_hex(sigb)
            with open(os.path.join(pub, "READY"), "wb") as fh:
                fh.write(canonical_json_bytes(ready))
        return _run(["validate", "--release-dir", pub, "--trust-store", self.store, "--calendar-store", self.calstore])

    def test_release_spanning_offset_change_accepted(self):
        built = self._build("rel_tz_ok")
        tz = json.load(open(os.path.join(built["rel_dir"], "timezone.json")))
        self.assertEqual([r["offset_seconds"] for r in tz["utc_offset_rules"]], [7200, 10800])  # spans the change
        rc, rec = self._publish_validate(built, "rel_tz_ok")
        self.assertEqual((rc, rec["accepted"]), (0, True), rec)
        self.assertEqual(rec["quality_status"], "PASS")
        self.assertEqual(rec["out_of_session_bars"], 0)

    def test_wrong_transition_rejected(self):
        built = self._build("rel_tz_wrong")

        def resign(pub):
            tz = json.load(open(os.path.join(pub, "timezone.json")))
            tz["utc_offset_rules"] = [
                {"effective_from_utc": "2026-02-01T00:00:00Z", "offset_seconds": 7200, "label": "winter +2"},
                {"effective_from_utc": "2026-02-05T00:00:00Z", "offset_seconds": 10800, "label": "early +3"}]
            with open(os.path.join(pub, "timezone.json"), "wb") as fh:
                fh.write(canonical_json_bytes(tz))
        rc, rec = self._publish_validate(built, "rel_tz_wrong", resign=resign)
        self.assertEqual((rc, rec["accepted"]), (4, False), rec)
        self.assertEqual(rec["reason"], "timezone_not_approved")

    def test_conflicting_calendar_binding_rejected(self):
        built = self._build("rel_tz_conflict")

        def resign(pub):
            tz = json.load(open(os.path.join(pub, "timezone.json")))
            tz["calendar_id"] = "a_different_calendar"
            tz["calendar_digest"] = sha256_hex(b"different")
            with open(os.path.join(pub, "timezone.json"), "wb") as fh:
                fh.write(canonical_json_bytes(tz))
        rc, rec = self._publish_validate(built, "rel_tz_conflict", resign=resign)
        self.assertEqual((rc, rec["accepted"]), (4, False), rec)
        self.assertEqual(rec["reason"], "timezone_not_approved")

    def test_v0_3_iana_placeholder_rejected(self):
        built = self._build("rel_tz_placeholder")

        def resign(pub):
            # A legacy v0.3 single-IANA-zone record where the v2 successor is expected.
            placeholder = {"schema_version": "1.0", "source_id": _SRC, "issuer": "guvfx_producer",
                           "timezone_status": "VERIFIED", "source_timezone": "Etc/UTC",
                           "observed_at_utc": _CREATED, "valid_from_utc": "2026-02-01T00:00:00Z",
                           "valid_to_utc": None, "evidence_digest": sha256_hex(b"x"),
                           "synthetic": True, "non_operational": True, "limitations": ["placeholder"]}
            with open(os.path.join(pub, "timezone.json"), "wb") as fh:
                fh.write(canonical_json_bytes(placeholder))
        rc, rec = self._publish_validate(built, "rel_tz_placeholder", resign=resign)
        self.assertEqual((rc, rec["accepted"]), (4, False), rec)
        self.assertEqual(rec["reason"], "timezone_evidence_invalid")

    def test_production_build_fails_closed_without_real_evidence(self):
        # synthetic=False with no real broker evidence supplied -> fail closed at build.
        import tempfile as _t
        pq = os.path.join(self.tmp, "src.parquet")
        base = CAL._epoch_min("2026-02-09T00:00:00Z")
        con = duckdb.connect(":memory:")
        try:
            from decimal import Decimal
            import datetime as dt
            con.execute('CREATE TABLE c (event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, '
                        '"open" DECIMAL(38,18) NOT NULL, high DECIMAL(38,18) NOT NULL, low DECIMAL(38,18) NOT NULL, '
                        '"close" DECIMAL(38,18) NOT NULL, tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)')
            rows = []
            for i in range(10):
                m = base + i
                s = dt.datetime.fromtimestamp(m * 60, dt.timezone.utc).replace(tzinfo=None)
                e = dt.datetime.fromtimestamp((m + 1) * 60, dt.timezone.utc).replace(tzinfo=None)
                b = Decimal("1.10000")
                rows.append((s, e, b, b + Decimal("0.0001"), b - Decimal("0.0001"), b, 10, 0))
            con.executemany("INSERT INTO c VALUES (?,?,?,?,?,?,?,?)", rows)
            con.execute("COPY (SELECT * FROM c ORDER BY event_start_utc) TO '%s' (FORMAT PARQUET)" % pq)
        finally:
            con.close()
        with self.assertRaises(B.BuilderError):
            B.build_session_release_from_parquet(_t.mkdtemp(dir=self.tmp), parquet_path=pq, calendar=self.cal,
                release_id="rel_prod_missing", source_id=_SRC, signing_key_id=self.kid,
                producer_identity="guvfx_tim_producer", created_at_utc=_CREATED, key_validity=_KV,
                synthetic=False)


if __name__ == "__main__":
    unittest.main()
