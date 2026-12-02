"""XAUUSD (gold, metal) enablement for the IS6FX #50 historical-M1 path (ADR-0141) — regression evidence.

Proves, with SYNTHETIC fixtures only (no network, NAS, MT5, broker, real key, or market-data retrieval), that
the additive XAUUSD.std -> XAUUSD / asset_class=metal enablement:

  1. binds the Live #50 account/server identity and the broker-native symbol (XAUUSD.std), fail-closed;
  2. rejects unapproved instruments and unapproved broker-native symbols;
  3. rejects a mismatched session calendar (an XAUUSD build cannot borrow the EURUSD/FX calendar; the consumer
     rejects an XAUUSD release whose gold calendar is not an approved pin);
  4. computes correct coverage ACROSS a gold session break (break minutes are scheduled closures, not gaps);
  5. still fails an unexplained missing in-session bar (honest -> DEGRADED/QUARANTINE; hidden -> consumer
     recompute rejects it);
  6. lets an XAUUSD candidate reach the SIGNING HANDOFF using synthetic artifacts and the existing release
     format (request.fields.json -> synthetic v3 envelope -> verify ok), and that the EURUSD default path is
     preserved.

XAUUSD timestamps are early-2026 fixtures; the EURUSD default-path fixture uses a late-November-2026 session
within the corrected is6_eurusd_std_v1 calendar's supported range (its first utc_offset_rule takes effect
2026-10-01T00:00:00Z), still before the sealed EURUSD forward window [2026-11-30Z, 2026-12-19Z). A separate
case asserts that an earlier, out-of-range EURUSD session fails closed. No scheduling, trading, evaluator, or
live read occurs.
"""
import contextlib
import datetime
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from decimal import Decimal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO_ROOT, os.path.join(REPO_ROOT, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from research.market_data import tim_ed25519 as E  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_release_signing_v3 as S  # noqa: E402
from research.market_data import tim_contracts as T  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402

try:
    import duckdb  # noqa: F401
    import tim_session_release_builder as B  # noqa: E402
    import tim_release_v3_operational_proof as P  # noqa: E402
    import tim_release_cli as CLI  # noqa: E402
    _HAVE = True
except Exception:
    _HAVE = False

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-06-01T00:00:00Z"
_SRC = REG.SOURCE_ID  # mt5_is6_live_50

_GOLD = REG.load_candidate_calendar("is6_xauusd_std_v1")
_FX = REG.load_candidate_calendar("is6_eurusd_std_v1")


def _good_probe(spec):
    return {"source_id": spec.source_id, "account_scope": spec.account_scope,
            "server_identity": spec.server_identity, "broker_native_symbol": spec.broker_native_symbol,
            "canonical_symbol": spec.canonical_symbol, "connected": True, "symbol_present": True,
            "trade_mode": 2}


class TestRegistry(unittest.TestCase):
    """Pure-registry evidence (no duckdb): the approved set, identity binding, calendar binding."""

    def test_xauusd_and_eurusd_approved(self):
        xau = REG.resolve_instrument("XAUUSD")
        self.assertEqual((xau.canonical_symbol, xau.broker_native_symbol, xau.asset_class, xau.file_stem),
                         ("XAUUSD", "XAUUSD.std", "metal", "xauusd_m1"))
        self.assertEqual(xau.required_calendar_id, "is6_xauusd_std_v1")
        self.assertEqual((xau.source_id, xau.server_identity), ("mt5_is6_live_50", "IS6Technologies-Live"))
        eur = REG.resolve_instrument("EURUSD")
        self.assertEqual((eur.canonical_symbol, eur.broker_native_symbol, eur.asset_class, eur.file_stem),
                         ("EURUSD", "EURUSD.std", "fx", "eurusd_m1"))
        self.assertIs(REG.resolve_instrument(REG.XAUUSD), REG.XAUUSD)

    def test_unapproved_instrument_rejected(self):
        for bad in ("GBPUSD", "BTCUSD", "XAUUSD.std", "xauusd", "", "DROP TABLE"):
            with self.assertRaises(REG.UnapprovedInstrumentError):
                REG.resolve_instrument(bad)

    def test_unapproved_broker_native_rejected(self):
        self.assertIs(REG.resolve_by_broker_native("XAUUSD.std"), REG.XAUUSD)
        for bad in ("GBPUSD.std", "XAUUSD", "XAGUSD.std"):
            with self.assertRaises(REG.UnapprovedInstrumentError):
                REG.resolve_by_broker_native(bad)

    def test_identity_probe_binds_live_50_xauusd(self):
        REG.verify_identity_probe(_good_probe(REG.XAUUSD), REG.XAUUSD)  # no raise

    def test_identity_probe_fail_closed(self):
        g = _good_probe(REG.XAUUSD)
        for mut in ({"server_identity": "IS6Technologies-Demo"}, {"account_scope": "guvfx_account_99"},
                    {"source_id": "mt5_is6_demo_50"}, {"broker_native_symbol": "EURUSD.std"},
                    {"canonical_symbol": "EURUSD"}, {"connected": False}, {"symbol_present": False},
                    {"trade_mode": 0}):
            with self.assertRaises(REG.IdentityBindingError):
                REG.verify_identity_probe({**g, **mut}, REG.XAUUSD)
        # A probe whose symbol is EURUSD.std must not verify against the XAUUSD pin (cross-instrument).
        with self.assertRaises(REG.IdentityBindingError):
            REG.verify_identity_probe(_good_probe(REG.EURUSD), REG.XAUUSD)

    def test_required_matching_calendar(self):
        REG.require_matching_calendar(REG.XAUUSD, _GOLD)      # no raise
        REG.require_matching_calendar(REG.EURUSD, _FX)        # no raise
        with self.assertRaises(REG.CalendarMismatchError):   # gold instrument, FX calendar
            REG.require_matching_calendar(REG.XAUUSD, _FX)
        with self.assertRaises(REG.CalendarMismatchError):   # FX instrument, gold calendar
            REG.require_matching_calendar(REG.EURUSD, _GOLD)

    def test_candidate_calendars_valid_and_gold_has_break(self):
        CAL.validate_calendar(_GOLD)
        CAL.validate_calendar(_FX)
        # The gold weekday schedule carries a daily break (two spans); FX is continuous (one span).
        self.assertEqual(len(_GOLD["weekly_sessions_local"]["1"]), 2)
        self.assertEqual(len(_FX["weekly_sessions_local"]["1"]), 1)
        store = REG.candidate_pin_store()
        ids = {e["calendar_id"] for e in store["calendars"]}
        self.assertEqual(ids, {"is6_eurusd_std_v1", "is6_xauusd_std_v1"})

    def test_registry_constants_agree_with_contracts(self):
        # The duplicated regex/enum MUST match the authoritative contracts.
        self.assertEqual(REG.ASSET_CLASSES, T.ASSET_CLASSES)
        self.assertEqual(REG.CANONICAL_SYMBOL_RE.pattern, T.CANONICAL_SYMBOL_RE.pattern)
        T.validate_source_instrument_mapping(
            REG.instrument_mapping_evidence(REG.XAUUSD, source_id=_SRC, limitations=["x"]))
        T.validate_canonical_instrument(REG.canonical_instrument_evidence(REG.XAUUSD, limitations=["x"]))


# --------------------------------------------------------------------------------------------------------
# duckdb-gated: full build / sign-handoff / consumer evidence
# --------------------------------------------------------------------------------------------------------
def _e(iso):
    return CAL._epoch_min(iso)


def _make_parquet(path, minutes):
    con = duckdb.connect(":memory:")
    rows = []
    for i, m in enumerate(sorted(minutes)):
        base = Decimal("2000.00") + Decimal(i % 10) * Decimal("0.01")
        s = datetime.datetime.fromtimestamp(m * 60, datetime.timezone.utc).replace(tzinfo=None)
        en = datetime.datetime.fromtimestamp((m + 1) * 60, datetime.timezone.utc).replace(tzinfo=None)
        rows.append((s, en, base, base + Decimal("0.08"), base - Decimal("0.06"), base + Decimal("0.02"),
                     10 + i % 7, 0))
    con.execute('CREATE TABLE c (event_start_utc TIMESTAMP NOT NULL, event_end_utc TIMESTAMP NOT NULL, '
                '"open" DECIMAL(38,18) NOT NULL, high DECIMAL(38,18) NOT NULL, low DECIMAL(38,18) NOT NULL, '
                '"close" DECIMAL(38,18) NOT NULL, tick_volume BIGINT NOT NULL, quality_flags UINTEGER NOT NULL)')
    con.executemany("INSERT INTO c VALUES (?,?,?,?,?,?,?,?)", rows)
    con.execute("COPY (SELECT * FROM c ORDER BY event_start_utc) TO '%s' (FORMAT PARQUET)" % path)
    con.close()


def _write_store(path, prov):
    pub = bytes(prov.public_key_raw()); fp = sha256_hex(pub)
    json.dump({"schema_version": "1.0", "keys": [{"signing_key_id": "ed25519-" + fp[:32], "algorithm": "ed25519-v1",
              "public_key": pub.hex(), "public_key_fingerprint": fp, "not_before_utc": _KV["not_before_utc"],
              "not_after_utc": _KV["not_after_utc"], "status": "active"}]}, open(path, "w"))


def _write_calstore(path, *calendar_ids):
    json.dump(REG.candidate_pin_store(list(calendar_ids)), open(path, "w"))


def _rb(p):
    with open(p, "rb") as fh:
        return fh.read()


def _run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = CLI.main(argv)
    return rc, json.loads(buf.getvalue().strip().splitlines()[-1])


class _Prov:
    """TEST-ONLY disposable Ed25519 (pure-python RFC-8032; reuses tim_ed25519). Never persisted. ADR-0070."""

    def __init__(self, seed=b"\x5a" * 32):
        h = hashlib.sha512(seed).digest(); a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]
        self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self):
        return self._A

    def sign(self, message):
        m = bytes(message)
        r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r))
        k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        return rpt + ((r + k * self._a) % E._L).to_bytes(32, "little")


@unittest.skipUnless(_HAVE, "duckdb required for the session-aware build path")
class TestSigningHandoff(unittest.TestCase):
    """A synthetic XAUUSD candidate reaches the signing handoff and verifies, using the existing release
    format and a SELF-CONTAINED synthetic signer (no operational key, no trust store)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tim-xau-sign-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))

    def _build_clean_xauusd(self, release_id):
        # UTC 18:00..19:39 on Mon 2026-02-09 == local (+2) 20:00..21:39, entirely inside the gold session
        # (before the 22:00-23:00 local daily break) -> every minute in-session.
        return B.build_session_release(
            self.tmp, calendar=_GOLD, release_id=release_id, source_id=_SRC, signing_key_id="synthkey1",
            producer_identity="guvfx_tim_producer", created_at_utc=_CREATED, key_validity=_KV,
            start_utc="2026-02-09T18:00:00Z", count=100, synthetic=True, instrument="XAUUSD")

    def test_xauusd_candidate_reaches_signing_handoff_and_verifies(self):
        built = self._build_clean_xauusd("rel_xau_sign")
        man = built["manifest"]
        self.assertEqual((man["canonical_symbol"], man["broker_native_symbol"], man["asset_class"]),
                         ("XAUUSD", "XAUUSD.std", "metal"))
        self.assertEqual(man["session_calendar"]["calendar_id"], "is6_xauusd_std_v1")
        self.assertEqual(built["quality_verdict"], "PASS")
        parquet_files = [f for f in man["files"] if f["logical_role"] == "canonical_parquet"]
        self.assertTrue(parquet_files[0]["relative_path"].endswith("/xauusd_m1.parquet"))

        # The signing-handoff artifact the external producer signer consumes.
        fields = json.load(open(os.path.join(built["rel_dir"], "request.fields.json")))
        self.assertEqual(set(fields), {"release_id", "manifest_digest", "contract_bundle_digest",
                                       "validator_bundle_digest", "producer_identity", "created_at_utc",
                                       "key_validity", "limitations"})
        self.assertEqual(fields["manifest_digest"], built["manifest_digest"])

        # Build the v3 envelope with the SELF-CONTAINED synthetic signer (CI placeholder; no real key).
        kid, pub_fp = "synthkey1", "1" * 64
        sigval = S.synthetic_sign_v3(
            release_id=fields["release_id"], manifest_digest=fields["manifest_digest"],
            contract_bundle_digest=fields["contract_bundle_digest"],
            validator_bundle_digest=fields["validator_bundle_digest"],
            producer_identity=fields["producer_identity"], signing_key_id=kid,
            public_key_fingerprint=pub_fp, created_at_utc=fields["created_at_utc"])
        env = {"schema_version": "3.0", "domain_separator": S.DOMAIN_SEPARATOR_V3,
               "release_id": fields["release_id"],
               "signed_manifest_path": man["signature_path"].replace("manifest.sig.json", "manifest.json"),
               "manifest_digest": fields["manifest_digest"],
               "contract_bundle_digest": fields["contract_bundle_digest"],
               "validator_bundle_digest": fields["validator_bundle_digest"],
               "producer_identity": fields["producer_identity"], "signing_key_id": kid,
               "public_key_fingerprint": pub_fp, "algorithm": S.SYNTHETIC_ALGORITHM,
               "signature_scheme": "detached", "signature_value": sigval, "synthetic": True,
               "created_at_utc": fields["created_at_utc"], "key_validity": None,
               "limitations": fields["limitations"]}
        # The envelope is structurally valid and verifies against the manifest bytes (bound to the manifest).
        self.assertIsNone(S.validate_release_signature_v3(env))
        r = S.verify_release_signature_v3_detailed(env, built["manifest_bytes"], manifest=man)
        self.assertTrue(r.ok, r.reason)
        self.assertEqual(r.reason, S.R_OK)
        # A tampered manifest is rejected (the handoff is genuinely bound to this XAUUSD release).
        bad = bytearray(built["manifest_bytes"]); bad[0] ^= 0x01
        self.assertFalse(S.verify_release_signature_v3_detailed(env, bytes(bad)).ok)


@unittest.skipUnless(_HAVE, "duckdb required for the session-aware build path")
class TestSessionConsumer(unittest.TestCase):
    """Full build -> sign (disposable key) -> assemble -> publish -> consumer-validate for XAUUSD, proving
    gold-session-break coverage, mismatched-calendar rejection, and unexplained-missing-bar failure."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tim-xau-cons-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.prov = _Prov()
        self.kid = "ed25519-" + sha256_hex(bytes(self.prov.public_key_raw()))[:32]
        self.store = os.path.join(self.tmp, "ks.json"); _write_store(self.store, self.prov)
        self.gold_store = os.path.join(self.tmp, "gold_cs.json"); _write_calstore(self.gold_store, "is6_xauusd_std_v1")
        self.fx_store = os.path.join(self.tmp, "fx_cs.json"); _write_calstore(self.fx_store, "is6_eurusd_std_v1")
        # UTC [18:00, 22:00) on Mon 2026-02-09 == local (+2) [20:00, 24:00): 180 in-session minutes either
        # side of the gold daily break (local 22:00-23:00 == UTC 20:00-20:59, 60 scheduled-closure minutes).
        self.s, self.e = _e("2026-02-09T18:00:00Z"), _e("2026-02-09T22:00:00Z")
        self.in_session = [m for m in range(self.s, self.e) if CAL.is_in_session(_GOLD, m)]
        self.break_min = [m for m in range(self.s, self.e) if not CAL.is_in_session(_GOLD, m)]

    def _build_from_minutes(self, release_id, minutes):
        pq = os.path.join(self.tmp, release_id + "_src.parquet")
        _make_parquet(pq, minutes)
        return B.build_session_release_from_parquet(
            self.tmp, parquet_path=pq, calendar=_GOLD, release_id=release_id, source_id=_SRC,
            signing_key_id=self.kid, producer_identity="guvfx_tim_producer", created_at_utc=_CREATED,
            key_validity=_KV, synthetic=True, instrument="XAUUSD")

    def _publish_validate(self, built, rid, calstore, resign=None):
        cand = built["rel_dir"]
        sigout = os.path.join(self.tmp, rid + ".sig")
        env, _ = P.build_v3_envelope(self.prov, json.load(open(os.path.join(cand, "request.fields.json"))))
        fd = os.open(sigout, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, (json.dumps(env, sort_keys=True) + "\n").encode()); os.close(fd)
        rc, rec = _run(["assemble", "--candidate", cand, "--signature", sigout, "--trust-store", self.store])
        self.assertEqual((rc, rec["state"]), (0, "SEALED"), rec)
        mount = os.path.join(self.tmp, rid + "_m"); os.makedirs(mount)
        json.dump({"producer_identity": "guvfx-tim-producer", "scope": "exchange/releases"},
                  open(os.path.join(mount, CLI.SCOPE_MARKER), "w"))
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
            mb = canonical_json_bytes(man); open(os.path.join(pub, "manifest.json"), "wb").write(mb)
            flds = dict(built["fields"]); flds["manifest_digest"] = sha256_hex(mb)
            env2, _ = P.build_v3_envelope(self.prov, flds); sigb = canonical_json_bytes(env2)
            open(os.path.join(pub, "manifest.sig.json"), "wb").write(sigb)
            ready = json.loads(_rb(os.path.join(pub, "READY")))
            ready["manifest_digest"] = sha256_hex(mb); ready["signature_envelope_digest"] = sha256_hex(sigb)
            open(os.path.join(pub, "READY"), "wb").write(canonical_json_bytes(ready))
        return _run(["validate", "--release-dir", pub, "--trust-store", self.store, "--calendar-store", calstore])

    def test_coverage_across_gold_session_break(self):
        self.assertEqual((len(self.in_session), len(self.break_min)), (180, 60))  # 60-min daily break present
        built = self._build_from_minutes("rel_xau_break", self.in_session)
        self.assertEqual(built["quality_verdict"], "PASS")
        rc, rec = self._publish_validate(built, "rel_xau_break", self.gold_store)
        self.assertEqual((rc, rec["accepted"]), (0, True), rec)
        self.assertEqual(rec["expected_bar_count"], 180)         # break minutes are NOT expected bars
        self.assertEqual(rec["observed_in_session"], 180)
        self.assertEqual(rec["scheduled_closure_minutes"], 60)   # the gold break, correctly classified
        self.assertEqual(rec["unexplained_missing_minutes"], 0)
        self.assertEqual(rec["calendar_id"], "is6_xauusd_std_v1")

    def test_unexplained_missing_in_session_bar_is_degraded(self):
        # Drop one IN-session minute (18:30Z) honestly: it is unexplained -> DEGRADED / QUARANTINE, never PASS.
        drop = _e("2026-02-09T18:30:00Z")
        built = self._build_from_minutes("rel_xau_drop", [m for m in self.in_session if m != drop])
        self.assertEqual(built["quality_verdict"], "DEGRADED")
        rc, rec = self._publish_validate(built, "rel_xau_drop", self.gold_store)
        self.assertEqual((rc, rec["accepted"]), (0, True), rec)   # honest DEGRADED release is accepted...
        self.assertEqual(rec["quality_verdict"], "DEGRADED")      # ...but never as a clean PASS
        self.assertEqual(rec["unexplained_missing_minutes"], 1)
        self.assertEqual(rec["quality_status"], "QUARANTINE")

    def test_hidden_missing_bar_rejected_by_recompute(self):
        # A complete release whose Parquet+NDJSON secretly drop an in-session bar while coverage/quality still
        # claim COMPLETE is rejected by the consumer's independent recompute (cannot be laundered).
        built = self._build_from_minutes("rel_xau_hidden", self.in_session)
        drop = _e("2026-02-09T18:40:00Z")

        def resign(pub):
            _make_parquet(os.path.join(pub, "xauusd_m1.parquet"), [m for m in self.in_session if m != drop])
            nd = [ln for ln in _rb(os.path.join(pub, "xauusd_m1.raw.ndjson")).split(b"\n") if ln.strip()]
            drop_key = b'"event_start_utc":"' + B._min_iso(drop).encode() + b'"'
            nd = [ln for ln in nd if drop_key not in ln]
            open(os.path.join(pub, "xauusd_m1.raw.ndjson"), "wb").write(b"\n".join(nd) + b"\n")
        rc, rec = self._publish_validate(built, "rel_xau_hidden", self.gold_store, resign=resign)
        self.assertEqual((rc, rec["accepted"]), (4, False), rec)
        self.assertIn(rec["reason"], ("coverage_recompute_mismatch", "quality_report_recompute_mismatch"))

    def test_xauusd_release_against_fx_calendar_store_rejected(self):
        # The XAUUSD release binds the gold calendar; validating it against a store that only approves the
        # EURUSD/FX calendar fails closed (an instrument cannot be validated under the wrong calendar).
        built = self._build_from_minutes("rel_xau_wrongstore", self.in_session)
        rc, rec = self._publish_validate(built, "rel_xau_wrongstore", self.fx_store)
        self.assertEqual((rc, rec["accepted"]), (4, False), rec)
        self.assertEqual(rec["reason"], "unapproved_calendar")

    def test_build_xauusd_with_eurusd_calendar_fails_closed(self):
        with self.assertRaises(REG.CalendarMismatchError):
            B.build_session_release_from_parquet(
                self.tmp, parquet_path=os.path.join(self.tmp, "unused.parquet"), calendar=_FX,
                release_id="rel_xau_mismatch", source_id=_SRC, signing_key_id=self.kid,
                producer_identity="guvfx_tim_producer", created_at_utc=_CREATED, key_validity=_KV,
                synthetic=True, instrument="XAUUSD")

    def test_eurusd_default_path_preserved(self):
        # The default (instrument=None) remains the EURUSD identity + file stem (behaviour-preserving).
        # UTC 10:00..12:00 on Wed 2026-11-25 == local (+2 EST) 12:00..14:00, inside the EURUSD weekly session
        # (00:10-23:55) and within the corrected is6_eurusd_std_v1 calendar's supported range.
        base = _e("2026-11-25T10:00:00Z")
        # created_at is after the session's event_end (point-in-time chain), still before the sealed window.
        built = self._build_eurusd_default("rel_eur_default", list(range(base, base + 120)),
                                           created_at="2026-11-26T00:00:00Z")
        man = built["manifest"]
        self.assertEqual((man["canonical_symbol"], man["broker_native_symbol"], man["asset_class"]),
                         ("EURUSD", "EURUSD.std", "fx"))
        self.assertTrue(any(f["relative_path"].endswith("/eurusd_m1.parquet")
                            and f["logical_role"] == "canonical_parquet" for f in man["files"]))

    def test_eurusd_before_calendar_support_fails_closed(self):
        # Separate guarantee: a EURUSD session that PRECEDES the corrected calendar's first utc_offset_rule
        # (2026-10-01T00:00:00Z) fails closed -- the builder raises rather than fabricating an offset. This
        # pins the fail-closed behaviour the corrected e20a3f6b calendar introduces for out-of-range dates.
        base = _e("2026-02-09T00:00:00Z")
        with self.assertRaises(CAL.CalendarError):
            self._build_eurusd_default("rel_eur_prerange", list(range(base, base + 120)))

    def _build_eurusd_default(self, release_id, minutes, created_at=_CREATED):
        pq = os.path.join(self.tmp, release_id + "_src.parquet")
        _make_parquet(pq, minutes)
        return B.build_session_release_from_parquet(
            self.tmp, parquet_path=pq, calendar=_FX, release_id=release_id, source_id=_SRC,
            signing_key_id=self.kid, producer_identity="guvfx_tim_producer", created_at_utc=created_at,
            key_validity=_KV, synthetic=True)  # instrument omitted -> legacy EURUSD default


if __name__ == "__main__":
    unittest.main()
