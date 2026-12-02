"""Pre-signing-validation proofs for the TIM receipt-issuance entry point (GFX-TIM-GO2E-RECEIPT-ISSUE).

These exercise the ACTUAL operator CLI (``tim_receipt_issuance.main``) over a REAL unsigned candidate release
directory built by the session release builder, with a disposable validator key. They need duckdb + the
builder, so they live in the research/market-data CI lane (not the stdlib-only governance lane) and skip when
duckdb is unavailable.

Required proofs (Packet CC part 9):
  * a VALID candidate (manifest + all referenced files intact) issues a receipt the PRODUCER verifier accepts;
  * keeping the manifest unchanged but ALTERING a referenced Parquet file refuses the candidate — the signer is
    never called and no receipt is written;
  * keeping the manifest unchanged but REMOVING a referenced evidence file refuses the candidate — same.

The entry point's default CLI verdict is now the FULL pre-signing validation
(``tim_session_consumer.validate_unsigned_candidate_v0_4``): manifest schema + file/evidence digests + approved
calendar + coverage + quality. Final release-signature and READY checks remain post-assembly and are NOT run
here. The disposable receipt signer reuses the production verifier's curve arithmetic; no key is persisted.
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

from research.market_data import tim_receipt_issuance as I  # noqa: E402
from research.market_data import tim_validation_receipt as R  # noqa: E402
from research.market_data import tim_trust_store as TS  # noqa: E402
from research.market_data import tim_session_calendar as CAL  # noqa: E402
from research.market_data import tim_fixtures_v0_3 as F  # noqa: E402
from research.market_data.contracts import sha256_hex  # noqa: E402
from research.market_data.tim_ed25519 import _B, _L, _scalarmult, _encodepoint, ed25519_verify  # noqa: E402

try:
    import duckdb  # noqa: F401
    import tim_session_release_builder as B  # noqa: E402
    _HAVE_DUCKDB = True
except Exception:
    _HAVE_DUCKDB = False

_KV = {"not_before_utc": "2026-01-01T00:00:00Z", "not_after_utc": "2027-01-01T00:00:00Z"}
_CREATED = "2026-06-01T00:00:00Z"
_WEEKDAYS = {str(i): [["00:00", "24:00"]] for i in range(1, 6)}


def _cal(**over):
    base = {"schema_version": "1.0", "calendar_id": "fix_fx_v1", "source_id": F.SOURCE_ID,
            "iana_timezone": "Europe/Athens", "timeframe_seconds": 60,
            "utc_offset_rules": [{"effective_from_utc": "2026-01-01T00:00:00Z", "offset_seconds": 7200,
                                  "label": "winter+2"}],
            "weekly_sessions_local": dict(_WEEKDAYS), "holidays": [], "exceptional_sessions_local": {}}
    base.update(over)
    return base


# ---- disposable, TEST-ONLY Ed25519 receipt validator (RFC 8032), reusing the production curve arithmetic ----
def _sha512(b):
    return hashlib.sha512(b).digest()


def _scalar_and_prefix(seed):
    h = _sha512(seed)
    a = int.from_bytes(h[:32], "little") & ((1 << 254) - 8) | (1 << 254)
    return a, h[32:]


def _ed25519_public_key(seed):
    a, _ = _scalar_and_prefix(seed)
    return _encodepoint(_scalarmult(_B, a))


def _ed25519_sign(seed, message):
    a, prefix = _scalar_and_prefix(seed)
    A = _encodepoint(_scalarmult(_B, a))
    r = int.from_bytes(_sha512(prefix + message), "little") % _L
    Rp = _encodepoint(_scalarmult(_B, r))
    k = int.from_bytes(_sha512(Rp + A + message), "little") % _L
    s = (r + k * a) % _L
    return Rp + s.to_bytes(32, "little")


class _Validator(object):
    def __init__(self, seed):
        self.seed = seed
        self.public_key = _ed25519_public_key(seed)
        self.fingerprint = sha256_hex(self.public_key)
        self.signing_key_id = "ed25519-" + self.fingerprint[:32]
        self.identity = "guvfx_tim_validator"
        self.sign_calls = 0

    def sign(self, material):
        self.sign_calls += 1
        return _ed25519_sign(self.seed, material)

    def store(self):
        return TS.from_dict({"schema_version": "1.0", "keys": [{
            "signing_key_id": self.signing_key_id, "algorithm": "ed25519-v1",
            "public_key": self.public_key.hex(), "public_key_fingerprint": self.fingerprint,
            "not_before_utc": _KV["not_before_utc"], "not_after_utc": _KV["not_after_utc"], "status": "active"}]})

    def signing_config(self):
        return {"validator_identity": self.identity, "signing_key_id": self.signing_key_id,
                "public_key_fingerprint": self.fingerprint, "key_validity": dict(_KV),
                "custody": {"mechanism": "out_of_band_host_custody", "reference": "validator-signing"}}

    def provider(self):
        def _p(_config):
            return self.sign
        return _p


def _write_calendar_store(path, calendar, *, status="approved"):
    store = {"schema_version": "1.0", "calendars": [
        {"calendar_id": calendar["calendar_id"], "calendar_digest": CAL.calendar_digest(calendar),
         "status": status, "calendar": calendar}]}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(store, fh)


@unittest.skipUnless(_HAVE_DUCKDB, "duckdb + session release builder required for the pre-signing path")
class TestPreSigningIssuance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="tim-receipt-presign-")
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.v = _Validator(b"seed-receipt-validator-" + b"0" * 9)
        self.cal_store = os.path.join(self.tmp, "calstore.json")
        _write_calendar_store(self.cal_store, _cal())
        self.cfg = os.path.join(self.tmp, "signing_config.json")
        with open(self.cfg, "wb") as fh:
            fh.write(json.dumps(self.v.signing_config()).encode("utf-8"))

    def _build(self, release_id):
        built = B.build_session_release(
            self.tmp, calendar=_cal(), release_id=release_id, source_id=F.SOURCE_ID,
            signing_key_id="ed25519-" + "a" * 32, producer_identity="guvfx_tim_producer",
            created_at_utc=_CREATED, key_validity=_KV, start_utc="2026-02-09T00:00:00Z", count=600)
        return built["rel_dir"]

    def _run(self, rel_dir, release_id, out, *, signer=True):
        provider = self.v.provider() if signer else I.custody_signer_unavailable
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            rc = I.main(["--candidate-dir", rel_dir, "--release-id", release_id, "--signing-config", self.cfg,
                         "--calendar-store", self.cal_store, "--out", out, "--created-at", _CREATED],
                        signer_provider=provider)
        return rc, stdout.getvalue(), stderr.getvalue()

    def _parquet_in(self, rel_dir):
        for name in os.listdir(rel_dir):
            if name.endswith(".parquet"):
                return os.path.join(rel_dir, name)
        self.fail("no parquet file in candidate dir")

    def _an_evidence_file(self, rel_dir):
        with open(os.path.join(rel_dir, "manifest.json"), "rb") as fh:
            manifest = json.loads(fh.read())
        parent = os.path.dirname(rel_dir)
        for _role, ref in manifest["evidence"].items():
            fp = os.path.join(parent, ref["relative_path"])
            if os.path.isfile(fp):
                return fp
        self.fail("no evidence file resolved from the manifest")

    # ---- the valid control ----
    def test_valid_candidate_issues_receipt_accepted_by_producer(self):
        rel = "rel_presign_clean"
        rel_dir = self._build(rel)
        # The full pre-signing validation accepts the intact candidate (library-level check).
        self.assertEqual(I.pre_signing_candidate_verdict(
            rel_dir, calendar_store=I.PIN.load(self.cal_store), expected_release_id=rel), (True, "ok"))
        out = os.path.join(self.tmp, "receipt.json")
        rc, stdout, stderr = self._run(rel_dir, rel, out)
        self.assertEqual(rc, 0, stderr)
        self.assertTrue(os.path.exists(out))
        with open(out, "rb") as fh:
            receipt = json.loads(fh.read())
        with open(os.path.join(rel_dir, "manifest.json"), "rb") as fh:
            manifest_bytes = fh.read()
        res = R.verify_receipt_detailed(receipt, manifest_bytes, validator_trust_store=self.v.store(),
                                        expected_release_id=rel)
        self.assertTrue(res.ok, res.reason)
        self.assertEqual(receipt["manifest_digest"], sha256_hex(manifest_bytes))
        self.assertIn("issued:", stdout)
        self.assertEqual(self.v.sign_calls, 1)

    # ---- altered referenced Parquet: manifest unchanged, bytes diverge ----
    def test_altered_parquet_refused_signer_not_called(self):
        rel = "rel_presign_altered_pq"
        rel_dir = self._build(rel)
        pq = self._parquet_in(rel_dir)
        with open(pq, "ab") as fh:
            fh.write(b"\x00")  # the manifest's declared digest no longer matches the file on disk
        out = os.path.join(self.tmp, "receipt.json")
        rc, _stdout, stderr = self._run(rel_dir, rel, out)
        self.assertEqual(rc, 2)
        self.assertIn("file_hash_mismatch", stderr)
        self.assertFalse(os.path.exists(out))          # no receipt emitted
        self.assertEqual(self.v.sign_calls, 0)         # the signer is never called

    # ---- removed referenced evidence file: manifest unchanged ----
    def test_removed_evidence_file_refused_signer_not_called(self):
        rel = "rel_presign_removed_ev"
        rel_dir = self._build(rel)
        os.remove(self._an_evidence_file(rel_dir))
        out = os.path.join(self.tmp, "receipt.json")
        rc, _stdout, stderr = self._run(rel_dir, rel, out)
        self.assertEqual(rc, 2)
        self.assertIn("evidence_reference_mismatch", stderr)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(self.v.sign_calls, 0)

    # ---- removed referenced Parquet entirely ----
    def test_removed_parquet_refused_signer_not_called(self):
        rel = "rel_presign_removed_pq"
        rel_dir = self._build(rel)
        os.remove(self._parquet_in(rel_dir))
        out = os.path.join(self.tmp, "receipt.json")
        rc, _stdout, stderr = self._run(rel_dir, rel, out)
        self.assertEqual(rc, 2)
        self.assertIn("file_hash_mismatch", stderr)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(self.v.sign_calls, 0)

    # ---- release-id the operator declares must match the candidate's own ----
    def test_declared_release_id_must_match_candidate(self):
        rel = "rel_presign_relid"
        rel_dir = self._build(rel)
        out = os.path.join(self.tmp, "receipt.json")
        rc, _stdout, stderr = self._run(rel_dir, "rel_presign_other", out)
        self.assertEqual(rc, 2)
        self.assertIn(I.IR_RELEASE_MISMATCH, stderr)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(self.v.sign_calls, 0)


if __name__ == "__main__":
    unittest.main()
