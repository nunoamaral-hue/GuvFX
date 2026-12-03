"""Fixture tests for the signed-release -> admitted-release adapter (GuvFX-TIM, ADR-0149, Part 39).
Research venv.

A native release is STAGED by the production stager (tim_is6_50_xauusd_native_candles.stage_signing_inputs)
and SIGNED with a DISPOSABLE test Ed25519 key (a pure-python RFC-8032 signer reusing tim_ed25519's verified
arithmetic — the repo holds no signer, ADR-0070), then admitted by the adapter and verified against an
ISOLATED test trust store. Covers the happy path + the release-to-admission binding, and the fail-closed
matrix: tampered parquet, tampered manifest, unknown / mismatched / revoked / expired key, a synthetic
(non-operational) signature, a non-XAUUSD symbol, an unsupported timeframe, and an in-repo destination.
No real key / NAS / broker / publication. Value-blind.
"""
import copy
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (REPO, os.path.join(REPO, "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from research.market_data import tim_is6_50_xauusd_native_candles as N  # noqa: E402
from research.market_data import tim_native_release_adapter as AD  # noqa: E402
from research.market_data import tim_htf_fixture_writer as FW  # noqa: E402
from research.market_data import tim_instrument_registry as REG  # noqa: E402
from research.market_data import tim_trust_store as TS  # noqa: E402
from research.market_data import tim_release_signing_v3 as SIG  # noqa: E402
from research.market_data import tim_ed25519 as E  # noqa: E402
from research.market_data.contracts import canonical_json_bytes, sha256_hex  # noqa: E402
import tim_release_v3_operational_proof as P  # noqa: E402

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-06-01T00:00:00Z"

CANDIDATE = {
    "calendar_id": "is6_xauusd_std_pilot_20261104_20261124_v1", "source_id": "mt5_is6_live_50",
    "iana_timezone": "IS6-server US-DST-tracked (EEST+3 / EET+2)", "schema_version": "1.0",
    "timeframe_seconds": 60,
    "utc_offset_rules": [
        {"effective_from_utc": "2026-10-01T00:00:00Z", "label": "US-summer +3 (EDT)", "offset_seconds": 10800},
        {"effective_from_utc": "2026-11-01T06:00:00Z", "label": "US-winter +2 (EST; first Sun Nov)", "offset_seconds": 7200},
    ],
    "weekly_sessions_local": {str(d): [["01:05", "23:55"]] for d in range(1, 6)},
    "holidays": [], "exceptional_sessions_local": {},
}
NATIVE = {
    "D": [{"open_time": "2026-11-09T22:00:00Z", "open": 1900, "high": 1910, "low": 1895, "close": 1905},
          {"open_time": "2026-11-10T22:00:00Z", "open": 1905, "high": 1925, "low": 1902, "close": 1920}],
    "H4": [{"open_time": "2026-11-11T02:00:00Z", "open": 1917, "high": 1919, "low": 1910, "close": 1912},
           {"open_time": "2026-11-11T06:00:00Z", "open": 1913, "high": 1928, "low": 1912, "close": 1927}],
    "M15": [{"open_time": "2026-11-11T08:15:00Z", "open": 1915, "high": 1921, "low": 1914, "close": 1920}],
}


class _Signer:
    def __init__(self, seed):
        h = hashlib.sha512(seed).digest()
        a = bytearray(h[:32]); a[0] &= 248; a[31] &= 127; a[31] |= 64
        self._a = int.from_bytes(a, "little"); self._prefix = h[32:]
        self._A = E._encodepoint(E._scalarmult(E._B, self._a))

    def public_key_raw(self):
        return self._A

    def sign(self, message):
        m = bytes(message)
        r = int.from_bytes(hashlib.sha512(self._prefix + m).digest(), "little") % E._L
        rpt = E._encodepoint(E._scalarmult(E._B, r))
        k = int.from_bytes(hashlib.sha512(rpt + self._A + m).digest(), "little") % E._L
        s = (r + k * self._a) % E._L
        return rpt + s.to_bytes(32, "little")


def _key_id(provider):
    return "ed25519-" + sha256_hex(bytes(provider.public_key_raw()))[:32]


def _store(provider, *, kv=_KV, status="active"):
    pub = bytes(provider.public_key_raw()); fp = sha256_hex(pub)
    return TS.from_dict({"schema_version": "1.0", "keys": [{
        "signing_key_id": "ed25519-" + fp[:32], "algorithm": "ed25519-v1", "public_key": pub.hex(),
        "public_key_fingerprint": fp, "not_before_utc": kv["not_before_utc"],
        "not_after_utc": kv["not_after_utc"], "status": status}]})


def _probe():
    spec = REG.resolve_instrument("XAUUSD")
    p = {f: getattr(spec, f) for f in REG._IDENTITY_FIELDS}
    p.update({"connected": True, "symbol_present": True, "trade_mode": 2})
    return p


def _acceptance():
    return {"utc_axis_anchor": {"accepted": True, "evidence_ref": "op#50/utc"},
            "d1_server_day_boundary": {"accepted": True, "evidence_ref": "op#50/d1", "server_day_boundary_local_min": 0},
            "native_grid_alignment": {"accepted": True, "evidence_ref": "op#50/grid"}}


def _stage(root, provider, *, created=_CREATED, kv=_KV):
    prepared = N.prepare_pilot_native_candles(copy.deepcopy(NATIVE), calendar=CANDIDATE,
                                              acceptance_evidence=_acceptance(), identity_probe=_probe())
    return N.stage_signing_inputs(root, prepared, calendar=CANDIDATE, signing_key_id=_key_id(provider),
                                  contract_bundle_digest=sha256_hex(b"cb"),
                                  validator_bundle_digest=sha256_hex(b"vb"),
                                  created_at_utc=created, key_validity=kv)


def _sign_dir(rel_dir, provider):
    with open(os.path.join(rel_dir, "request.fields.json"), encoding="utf-8") as fh:
        fields = json.load(fh)
    env, _ = P.build_v3_envelope(provider, fields)
    with open(os.path.join(rel_dir, "manifest.sig.json"), "w", encoding="utf-8") as fh:
        json.dump(env, fh, sort_keys=True)
    return env


def _assemble_signed(rel_dir, *, canonical_symbol, timeframe, provider, kv=_KV, created=_CREATED):
    """Hand-assemble a VALIDLY-signed minimal v0.4 release with arbitrary symbol/timeframe (for the
    out-of-scope cases the production XAUUSD/D1-H4-M15 stager cannot produce). Signature is correct;
    the adapter must reject on the output scope, not on the signature."""
    os.makedirs(rel_dir, exist_ok=True)
    release_id = "rel-" + timeframe.lower()
    stem = "bars_src.parquet"
    candles = [{"open_time": "2026-11-10T22:00:00Z", "close_time": "2026-11-11T22:00:00Z",
                "open": 1, "high": 2, "low": 0, "close": 1, "complete": True}]
    FW._write_admitted_parquet(Path(rel_dir) / stem, candles)
    pb = (Path(rel_dir) / stem).read_bytes()
    manifest = {
        "schema_version": "3.1", "contract_version": "0.4", "release_id": release_id,
        "canonical_symbol": canonical_symbol, "timeframe": timeframe,
        "producer_identity": "guvfx-tim-is6-50-native", "signing_key_id": _key_id(provider),
        "contract_bundle_digest": sha256_hex(b"cb"), "validator_bundle_digest": sha256_hex(b"vb"),
        "files": [{"logical_role": "canonical_parquet", "relative_path": stem,
                   "digest": {"algorithm": "sha256", "value": hashlib.sha256(pb).hexdigest()}}],
    }
    mb = canonical_json_bytes(manifest)
    (Path(rel_dir) / "manifest.json").write_bytes(mb)
    fields = {"release_id": release_id, "manifest_digest": sha256_hex(mb),
              "contract_bundle_digest": sha256_hex(b"cb"), "validator_bundle_digest": sha256_hex(b"vb"),
              "producer_identity": "guvfx-tim-is6-50-native", "created_at_utc": created,
              "key_validity": dict(kv), "limitations": []}
    env, _ = P.build_v3_envelope(provider, fields)
    with open(os.path.join(rel_dir, "manifest.sig.json"), "w", encoding="utf-8") as fh:
        json.dump(env, fh, sort_keys=True)
    return release_id


class AdapterBase(unittest.TestCase):
    def setUp(self):
        self.provider = _Signer(b"\x11" * 32)
        self.store = _store(self.provider)
        self.stage_root = tempfile.mkdtemp(prefix="p39-adapt-stage-")
        self.dest_root = tempfile.mkdtemp(prefix="p39-adapt-dest-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.stage_root, ignore_errors=True))
        self.addCleanup(lambda: __import__("shutil").rmtree(self.dest_root, ignore_errors=True))

    def _one(self, provider=None, created=_CREATED, kv=_KV):
        staged = _stage(self.stage_root, provider or self.provider, created=created, kv=kv)
        rel = staged["releases"]["D"]
        return rel, _sign_dir(rel["staging_dir"], provider or self.provider)


class HappyPathTests(AdapterBase):
    def test_admits_all_three_timeframes(self):
        staged = _stage(self.stage_root, self.provider)
        for slot, rel in staged["releases"].items():
            _sign_dir(rel["staging_dir"], self.provider)
            res = AD.admit_signed_native_release(rel["staging_dir"], self.dest_root,
                                                 name=rel["release_id"], trust_store=self.store)
            self.assertTrue(res["signature_verified"])
            self.assertEqual(res["signature_algorithm"], "ed25519-v1")
            self.assertEqual(res["canonical_symbol"], "XAUUSD")
            self.assertEqual(res["timeframe"], rel["timeframe"])
            # Release-to-admission binding: admitted parquet sha256 == staged (signed) parquet sha256.
            adm = json.loads((Path(self.dest_root) / "admitted" / rel["release_id"]
                              / "admission_manifest.json").read_text())
            self.assertEqual(adm["schema_id"], "guvfx.nas_admission.v1")
            self.assertEqual(adm["access"], "read_only")
            self.assertEqual(adm["canonical_parquet"]["sha256"], rel["parquet_sha256"])
            self.assertEqual(res["parquet_sha256"], rel["parquet_sha256"])

    def test_value_blind_summary(self):
        rel, _ = self._one()
        res = AD.admit_signed_native_release(rel["staging_dir"], self.dest_root,
                                             name=rel["release_id"], trust_store=self.store)
        blob = json.dumps(res)
        for price in ("1900", "1905", "1920", "1928"):
            self.assertNotIn(price, blob)


class FailClosedTests(AdapterBase):
    def _expect(self, rel, *, store=None):
        with self.assertRaises(AD.NativeAdmissionError):
            AD.admit_signed_native_release(rel["staging_dir"], self.dest_root,
                                           name=rel["release_id"], trust_store=store or self.store)

    def test_tampered_parquet(self):
        rel, _ = self._one()
        pq = Path(rel["staging_dir"]) / rel["parquet_name"]
        pq.write_bytes(pq.read_bytes() + b"\x00")  # digest no longer matches the signed manifest
        self._expect(rel)

    def test_tampered_manifest(self):
        rel, _ = self._one()
        mf = Path(rel["staging_dir"]) / "manifest.json"
        mf.write_bytes(mf.read_bytes().replace(b'"XAUUSD"', b'"XAUUSX"'))  # manifest_digest mismatch
        self._expect(rel)

    def test_unknown_key(self):
        other = _Signer(b"\x22" * 32)
        staged = _stage(self.stage_root, other)          # staged + signed with 'other'
        rel = staged["releases"]["D"]; _sign_dir(rel["staging_dir"], other)
        self._expect(rel, store=self.store)              # store only pins the default key -> unknown

    def test_key_identity_mismatch(self):
        # Staged with the default key id, signed with a DIFFERENT key -> K-7 identity mismatch.
        rel, _ = self._one()
        _sign_dir(rel["staging_dir"], _Signer(b"\x33" * 32))
        self._expect(rel)

    def test_revoked_key(self):
        rel, _ = self._one()
        self._expect(rel, store=_store(self.provider, status="revoked"))

    def test_expired_key_window(self):
        kv = {"not_before_utc": "2020-01-01T00:00:00Z", "not_after_utc": "2020-02-01T00:00:00Z"}
        rel, _ = self._one(kv=kv)                        # created 2026 is outside the 2020 window
        self._expect(rel, store=_store(self.provider, kv=kv))

    def test_synthetic_signature_rejected(self):
        rel, _ = self._one()
        mb = (Path(rel["staging_dir"]) / "manifest.json").read_bytes()
        m = json.loads(mb)
        env = {
            "schema_version": SIG.SIGNATURE_V3_SCHEMA_VERSION, "domain_separator": SIG.DOMAIN_SEPARATOR_V3,
            "release_id": m["release_id"], "signed_manifest_path": m["release_id"] + "/manifest.json",
            "manifest_digest": sha256_hex(mb), "contract_bundle_digest": m["contract_bundle_digest"],
            "validator_bundle_digest": m["validator_bundle_digest"], "producer_identity": m["producer_identity"],
            "signing_key_id": m["signing_key_id"], "public_key_fingerprint": sha256_hex(b"fp"),
            "algorithm": SIG.SYNTHETIC_ALGORITHM, "signature_scheme": "detached",
            "signature_value": SIG.synthetic_sign_v3(
                release_id=m["release_id"], manifest_digest=sha256_hex(mb),
                contract_bundle_digest=m["contract_bundle_digest"],
                validator_bundle_digest=m["validator_bundle_digest"], producer_identity=m["producer_identity"],
                signing_key_id=m["signing_key_id"], public_key_fingerprint=sha256_hex(b"fp"),
                created_at_utc=_CREATED),
            "synthetic": True, "created_at_utc": _CREATED, "key_validity": None, "limitations": [],
        }
        with open(Path(rel["staging_dir"]) / "manifest.sig.json", "w", encoding="utf-8") as fh:
            json.dump(env, fh, sort_keys=True)
        self._expect(rel)

    def test_non_xauusd_symbol_rejected(self):
        d = os.path.join(self.stage_root, "eur")
        _assemble_signed(d, canonical_symbol="EURUSD", timeframe="D1", provider=self.provider)
        with self.assertRaises(AD.NativeAdmissionError):
            AD.admit_signed_native_release(d, self.dest_root, name="eur-d1", trust_store=self.store)

    def test_unsupported_timeframe_rejected(self):
        d = os.path.join(self.stage_root, "m1")
        _assemble_signed(d, canonical_symbol="XAUUSD", timeframe="M1", provider=self.provider)
        with self.assertRaises(AD.NativeAdmissionError):
            AD.admit_signed_native_release(d, self.dest_root, name="xau-m1", trust_store=self.store)

    def test_in_repo_destination_rejected(self):
        # The adapter presents a SINGLE value-blind error type on an unsafe dest root (the underlying
        # DataRootError is wrapped), and fails closed before any admitted file is written.
        rel, _ = self._one()
        with self.assertRaises(AD.NativeAdmissionError):
            AD.admit_signed_native_release(rel["staging_dir"], REPO, name=rel["release_id"],
                                           trust_store=self.store)
        self.assertFalse((Path(REPO) / "admitted").exists())

    def test_missing_signature_file(self):
        staged = _stage(self.stage_root, self.provider)
        rel = staged["releases"]["H4"]  # staged but NOT signed
        self._expect(rel)

    # ---- Fail-closed branch coverage: path-escape guards (adapter lines ~63, ~135) -------------------
    def test_unsafe_admitted_name_rejected(self):
        for bad in ("../escape", "a/b", "..", ""):
            rel, _ = self._one()
            with self.assertRaises(AD.NativeAdmissionError):
                AD.admit_signed_native_release(rel["staging_dir"], self.dest_root, name=bad,
                                               trust_store=self.store)

    def test_canonical_parquet_relative_path_escape_rejected(self):
        # A signed manifest whose canonical_parquet escapes the release dir must be refused (the digest
        # check never runs). Sign a hand-assembled release, then rewrite relative_path to a traversal and
        # re-sign so the signature still verifies and only the path guard can catch it.
        for bad in ("../outside.parquet", "/abs/outside.parquet", "a/../../x.parquet"):
            d = os.path.join(self.stage_root, "esc-" + hashlib.sha256(bad.encode()).hexdigest()[:8])
            _assemble_signed(d, canonical_symbol="XAUUSD", timeframe="D1", provider=self.provider)
            mf = Path(d) / "manifest.json"
            m = json.loads(mf.read_bytes())
            m["files"][0]["relative_path"] = bad
            mb = canonical_json_bytes(m)
            mf.write_bytes(mb)
            # Re-sign the edited manifest so verification passes and the path guard is the sole gate.
            fields = {"release_id": m["release_id"], "manifest_digest": sha256_hex(mb),
                      "contract_bundle_digest": m["contract_bundle_digest"],
                      "validator_bundle_digest": m["validator_bundle_digest"],
                      "producer_identity": m["producer_identity"], "created_at_utc": _CREATED,
                      "key_validity": dict(_KV), "limitations": []}
            env, _ = P.build_v3_envelope(self.provider, fields)
            with open(Path(d) / "manifest.sig.json", "w", encoding="utf-8") as fh:
                json.dump(env, fh, sort_keys=True)
            with self.assertRaises(AD.NativeAdmissionError):
                AD.admit_signed_native_release(d, self.dest_root, name="esc", trust_store=self.store)

    # ---- Fail-closed branch coverage: malformed signed release -------------------------------------
    def test_missing_manifest_file(self):
        rel, _ = self._one()
        (Path(rel["staging_dir"]) / "manifest.json").unlink()
        self._expect(rel)

    def test_manifest_not_json(self):
        rel, _ = self._one()
        (Path(rel["staging_dir"]) / "manifest.json").write_bytes(b"\xff not json \x00")
        self._expect(rel)

    def test_manifest_is_json_array(self):
        rel, _ = self._one()
        (Path(rel["staging_dir"]) / "manifest.json").write_bytes(b"[1, 2, 3]")
        self._expect(rel)

    def test_missing_canonical_parquet_file(self):
        # Sign a valid manifest, then delete the parquet it references -> the re-hash step fails closed.
        d = os.path.join(self.stage_root, "nopq")
        _assemble_signed(d, canonical_symbol="XAUUSD", timeframe="D1", provider=self.provider)
        m = json.loads((Path(d) / "manifest.json").read_bytes())
        (Path(d) / m["files"][0]["relative_path"]).unlink()
        with self.assertRaises(AD.NativeAdmissionError):
            AD.admit_signed_native_release(d, self.dest_root, name="nopq", trust_store=self.store)

    def test_malformed_files_list(self):
        # No canonical_parquet, two canonical_parquet, and a non-sha256 digest are each refused. Each
        # variant is re-signed so verification passes and only _canonical_parquet_entry can reject.
        base = os.path.join(self.stage_root, "mff")
        _assemble_signed(base, canonical_symbol="XAUUSD", timeframe="D1", provider=self.provider)
        m0 = json.loads((Path(base) / "manifest.json").read_bytes())
        good = m0["files"][0]
        variants = {
            "none": [],
            "two": [good, dict(good)],
            "baddigest": [{**good, "digest": {"algorithm": "md5", "value": "x" * 32}}],
            "nolist": None,
        }
        for tag, files in variants.items():
            d = os.path.join(self.stage_root, "mff-" + tag)
            _assemble_signed(d, canonical_symbol="XAUUSD", timeframe="D1", provider=self.provider)
            mf = Path(d) / "manifest.json"
            m = json.loads(mf.read_bytes())
            if files is None:
                m.pop("files")
            else:
                m["files"] = files
            mb = canonical_json_bytes(m)
            mf.write_bytes(mb)
            fields = {"release_id": m["release_id"], "manifest_digest": sha256_hex(mb),
                      "contract_bundle_digest": m["contract_bundle_digest"],
                      "validator_bundle_digest": m["validator_bundle_digest"],
                      "producer_identity": m["producer_identity"], "created_at_utc": _CREATED,
                      "key_validity": dict(_KV), "limitations": []}
            env, _ = P.build_v3_envelope(self.provider, fields)
            with open(Path(d) / "manifest.sig.json", "w", encoding="utf-8") as fh:
                json.dump(env, fh, sort_keys=True)
            with self.assertRaises(AD.NativeAdmissionError):
                AD.admit_signed_native_release(d, self.dest_root, name="mff-" + tag, trust_store=self.store)


if __name__ == "__main__":
    unittest.main()
