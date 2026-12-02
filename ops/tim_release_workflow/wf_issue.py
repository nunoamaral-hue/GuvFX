"""Workflow stage 1 helper (NODE): independently validate an unsigned candidate and issue an authenticated
Ed25519 validation receipt bound to its release_id + manifest_digest. Value-blind. Run on the ubuntu node."""
import argparse, contextlib, io, json, os, sys, hashlib
sys.path.insert(0, "/home/ubuntu/tim-validator-main")
from research.market_data import tim_receipt_issuance as I
from research.market_data import tim_validation_receipt as R
from research.market_data import tim_trust_store as TS
import tim_validator_signer_provider as VP

CUSTODY = "/home/ubuntu/guvfx_tim_validator_custody"
KV = {"not_before_utc": "2026-12-02T00:00:00Z", "not_after_utc": "2027-12-02T00:00:00Z"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--release-id", required=True)
    ap.add_argument("--calendar-store", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--created-at", required=True)
    a = ap.parse_args()
    pub = VP.validator_public_metadata(CUSTODY)
    cfg = "/tmp/wf_signing_config.json"
    open(cfg, "w").write(json.dumps({
        "validator_identity": "guvfx_tim_validator", "signing_key_id": pub["signing_key_id"],
        "public_key_fingerprint": pub["public_key_fingerprint"], "key_validity": dict(KV),
        "custody": {"mechanism": "out_of_band_host_custody", "reference": "guvfx_tim_validator"}}))
    provider = VP.make_signer_provider(CUSTODY)
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        rc = I.main(["--candidate-dir", a.candidate, "--release-id", a.release_id, "--signing-config", cfg,
                     "--calendar-store", a.calendar_store, "--out", a.out, "--created-at", a.created_at],
                    signer_provider=provider)
    out = {"stage": "validate_issue", "rc": rc}
    if rc != 0:
        out["reason"] = se.getvalue().strip().split(":")[-1].strip()
        print(json.dumps(out)); return 2
    receipt = json.loads(open(a.out, "rb").read())
    mb = open(os.path.join(a.candidate, "manifest.json"), "rb").read()
    md = hashlib.sha256(mb).hexdigest()
    # self-check: the receipt is bound to THIS release_id + manifest_digest, and the producer verifier accepts it
    tstore = TS.from_dict(VP.trust_store_entry(CUSTODY, not_before_utc=KV["not_before_utc"], not_after_utc=KV["not_after_utc"]))
    v = R.verify_receipt_detailed(receipt, mb, validator_trust_store=tstore, expected_release_id=a.release_id)
    out.update({
        "receipt_release_id": receipt.get("release_id"), "receipt_manifest_digest": receipt.get("manifest_digest"),
        "manifest_digest": md, "bound_ok": (receipt.get("release_id") == a.release_id and receipt.get("manifest_digest") == md),
        "producer_verifier_accepts": bool(v.ok), "verdict": receipt.get("verdict"),
        "receipt_sha256": hashlib.sha256(open(a.out, "rb").read()).hexdigest()})
    print(json.dumps(out)); return 0 if out["bound_ok"] and out["producer_verifier_accepts"] else 3

if __name__ == "__main__":
    sys.exit(main())
