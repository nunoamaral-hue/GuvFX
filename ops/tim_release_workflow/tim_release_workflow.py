#!/usr/bin/env python3
"""TIM release lifecycle workflow orchestrator (operator-invoked; no Windows password; no manual file handoff).

Reuses the deployed Ubuntu validator, the on-demand Windows task GuvFX_TimBatchSigner, and the approved
tim_release_cli publication path. Stages:
  1. validate_issue          (NODE)    independently validate the unsigned candidate; issue an authenticated
                                        Ed25519 receipt bound to its release_id + manifest_digest.
  2. sign                    (WINDOWS) stage candidate + receipt, trigger the signing task, retrieve the
                                        signature envelope; reject stale/mismatched output.
  3. verify_assemble_validate(NODE)    verify the signature vs the pinned release key, assemble (READY last),
                                        require full validation accepted:true.
  4. publish_nas_validate    (MAC)     publish to exchange/releases on the authenticated producer mount, then
                                        independently validate from the NAS consumer path; record publication
                                        and consumer acceptance SEPARATELY.

Robustness: serialized Windows signing slot (flock), resumable state (skip verified completed stages), stale/
mismatched-output rejection (manifest_digest + release_id must match), NAS conflict -> STOP, identical release
already on NAS -> verify in place. Value-blind: logs carry result codes, digests and verdicts only -- never
private keys, credentials or raw prices.
"""
import argparse, fcntl, hashlib, json, os, re, shutil, subprocess, sys, tempfile, datetime

NODE = "ubuntu@100.119.23.29"
WIN = "administrator@100.79.101.19"
NAS = "/Volumes/GuvFX-TIM-Releases"
NAS_SCOPE = "exchange/releases"
NODE_CAND_BASE = "/home/ubuntu/guvfx_wf_test/operational_base/staging"
NODE_CAL = "/home/ubuntu/guvfx_research_data/approved_calendars/is6_xauusd_std_scoped_20261124_v1.pinstore.json"
NODE_WF = "/home/ubuntu/tim-validator-main"
MAC_PY = "/Users/nunoamaral/Documents/Programming/Python/trading/guvfx/backend/.venv/bin/python"
MAC_CLI = "/Users/nunoamaral/Documents/Programming/Python/trading/guvfx/tools/tim_release_cli.py"
SSH = ["ssh", "-o", "ConnectTimeout=20", "-o", "StrictHostKeyChecking=accept-new"]
SCP = ["scp", "-o", "ConnectTimeout=20", "-o", "StrictHostKeyChecking=accept-new"]
_NOISE = re.compile(r"post-quantum|store now|may need|openssh\.com|WARNING: connection|This session may")


def now_z():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean(s):
    return "\n".join(l for l in (s or "").splitlines() if not _NOISE.search(l))


def run(cmd, timeout=180, check=False):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = _clean(p.stdout) + ("\n" + _clean(p.stderr) if p.stderr.strip() else "")
    if check and p.returncode != 0:
        raise RuntimeError("cmd_failed rc=%s: %s" % (p.returncode, out[-400:]))
    return p.returncode, out


def ssh(host, remote_cmd, timeout=180, check=False):
    return run(SSH + [host, remote_cmd], timeout=timeout, check=check)


def scp(src, dst, timeout=180, check=True):
    return run(SCP + [src, dst], timeout=timeout, check=check)


def parse_kv(out, prefix):
    d = {}
    for line in out.splitlines():
        if line.startswith(prefix + "|"):
            k, _, v = line[len(prefix) + 1:].partition("=")
            d[k.strip()] = v.strip()
    return d


class Log:
    def __init__(self, path):
        self.path = path

    def __call__(self, stage, **kv):
        rec = {"ts": now_z(), "stage": stage}
        rec.update(kv)
        line = json.dumps(rec, sort_keys=True)
        print(line)
        with open(self.path, "a") as fh:
            fh.write(line + "\n")


# ---- state (resumable) --------------------------------------------------------------------------
def load_state(path):
    if os.path.isfile(path):
        return json.load(open(path))
    return {"stages": {}}


def save_state(path, state):
    tmp = path + ".tmp"
    json.dump(state, open(tmp, "w"), indent=2, sort_keys=True)
    os.replace(tmp, path)


def stage_done(state, name, expected_digest):
    s = state["stages"].get(name)
    # A completed stage is trusted only if it recorded the SAME expected manifest_digest (resume-safety).
    return bool(s) and s.get("status") == "done" and s.get("manifest_digest") == expected_digest


# ---- Windows signing-slot serialization ---------------------------------------------------------
class SlotLock:
    def __init__(self, path):
        self.path = path
        self.fh = None

    def __enter__(self):
        self.fh = open(self.path, "w")
        fcntl.flock(self.fh, fcntl.LOCK_EX)
        self.fh.write("%s\n" % now_z())
        self.fh.flush()
        return self

    def __exit__(self, *a):
        fcntl.flock(self.fh, fcntl.LOCK_UN)
        self.fh.close()


# ---- stages ---------------------------------------------------------------------------------------
def preflight(ctx):
    rid = ctx["release_id"]
    cand = "%s/%s" % (NODE_CAND_BASE, rid)
    rc, out = ssh(NODE, "test -f %s/manifest.json && sha256sum %s/manifest.json | cut -d' ' -f1" % (cand, cand))
    md = out.strip().splitlines()[-1].strip() if rc == 0 and out.strip() else None
    if not md or not re.fullmatch(r"[0-9a-f]{64}", md):
        raise RuntimeError("preflight_candidate_absent_or_unreadable")
    ctx["expected_manifest_digest"] = md
    ctx["node_candidate"] = cand
    return md


def stage1_validate_issue(ctx, log):
    rid = ctx["release_id"]
    receipt = "/home/ubuntu/guvfx_wf_test/%s.validation.receipt.json" % rid
    rc, out = ssh(NODE, "cd %s && /home/ubuntu/tim-build-venv/bin/python wf_issue.py --candidate %s "
                  "--release-id %s --calendar-store %s --out %s --created-at %s"
                  % (NODE_WF, ctx["node_candidate"], rid, ctx["node_calendar"], receipt, now_z()), timeout=180)
    rec = {}
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                rec = json.loads(line)
            except Exception:
                pass
    ok = rec.get("rc") == 0 and rec.get("bound_ok") and rec.get("producer_verifier_accepts")
    log("validate_issue", rc=rc, verdict=rec.get("verdict"), bound_ok=rec.get("bound_ok"),
        producer_verifier_accepts=rec.get("producer_verifier_accepts"),
        manifest_digest=rec.get("manifest_digest"), receipt_sha256=rec.get("receipt_sha256"), ok=bool(ok))
    if not ok or rec.get("manifest_digest") != ctx["expected_manifest_digest"]:
        raise RuntimeError("stage1_failed")
    ctx["node_receipt"] = receipt
    return {"status": "done", "manifest_digest": rec["manifest_digest"], "receipt_sha256": rec.get("receipt_sha256"),
            "verdict": rec.get("verdict")}


def stage2_sign(ctx, log, lockdir, force_wrong_digest=None):
    rid = ctx["release_id"]
    exp = force_wrong_digest or ctx["expected_manifest_digest"]
    work = ctx["workdir"]
    # pull candidate + request + receipt to the Mac
    ssh(NODE, "cd %s && tar -cf /tmp/%s.cand.tar %s" % (NODE_CAND_BASE, rid, rid), check=True)
    scp("%s:/tmp/%s.cand.tar" % (NODE, rid), "%s/%s.cand.tar" % (work, rid))
    scp("%s:%s/%s/request.fields.json" % (NODE, NODE_CAND_BASE, rid), "%s/request.fields.json" % work)
    scp("%s:%s" % (NODE, ctx["node_receipt"]), "%s/validation.receipt.json" % work)
    # zip the candidate dir for Expand-Archive
    cdir = "%s/cand" % work
    shutil.rmtree(cdir, ignore_errors=True)
    os.makedirs(cdir)
    run(["tar", "-xf", "%s/%s.cand.tar" % (work, rid), "-C", cdir], check=True)
    zip_path = "%s/candidate.zip" % work
    if os.path.exists(zip_path):
        os.remove(zip_path)
    run(["bash", "-c", "cd %s && zip -q -r %s %s" % (cdir, zip_path, rid)], check=True)
    with SlotLock("%s/.winslot.lock" % lockdir):
        # push to Windows staging
        ssh(WIN, "powershell -NoProfile -Command \"New-Item -ItemType Directory -Force -Path C:\\Users\\administrator\\activation_stage\\wf | Out-Null\"", check=True)
        for f, dst in [(zip_path, "candidate.zip"), ("%s/request.fields.json" % work, "request.fields.json"),
                       ("%s/validation.receipt.json" % work, "validation.receipt.json")]:
            scp(f, "%s:C:/Users/administrator/activation_stage/wf/%s" % (WIN, dst))
        rc, out = ssh(WIN, "powershell -NoProfile -ExecutionPolicy Bypass -File C:\\Users\\administrator\\activation_stage\\wf_sign.ps1 -ReleaseId %s -ExpectedManifestDigest %s" % (rid, exp), timeout=180)
    kv = parse_kv(out, "WFSIGN")
    matches = kv.get("sig_matches_expected", "").lower() == "true"
    audit = kv.get("audit_last", "")
    log("sign", last_task_result=kv.get("last_task_result"), out_present=kv.get("out_present"),
        sig_release_id=kv.get("sig_release_id"), sig_manifest_digest=kv.get("sig_manifest_digest"),
        sig_matches_expected=matches, out_sha256=kv.get("out_sha256"),
        audit_result=(json.loads(audit).get("result") if audit.startswith("{") else None))
    if kv.get("out_present", "").lower() != "true":
        raise RuntimeError("stage2_no_signature (last_task_result=%s)" % kv.get("last_task_result"))
    if not matches:
        raise RuntimeError("stage2_stale_or_mismatched_output_rejected")
    # retrieve the signature to the Mac
    scp("%s:C:/ProgramData/GuvFX/TIM/batch/out/release.signature.json" % WIN, "%s/release.signature.json" % work)
    return {"status": "done", "manifest_digest": ctx["expected_manifest_digest"],
            "signature_sha256": kv.get("out_sha256"), "last_task_result": kv.get("last_task_result")}


def stage3_verify_assemble_validate(ctx, log):
    rid = ctx["release_id"]
    work = ctx["workdir"]
    scp("%s/release.signature.json" % work, "%s:/tmp/%s.signature.json" % (NODE, rid))
    sealed = "/home/ubuntu/guvfx_wf_test/sealed/%s" % rid
    rc, out = ssh(NODE, "bash /home/ubuntu/wf_verify.sh %s /tmp/%s.signature.json %s %s"
                  % (ctx["node_candidate"], rid, ctx["node_calendar"], sealed), timeout=180)
    assemble = validate = {}
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                o = json.loads(line)
                if o.get("stage") == "assemble":
                    assemble = o
                elif o.get("stage") == "validate":
                    validate = o
            except Exception:
                pass
    ready_last = "ready_last=true" in out
    ok = (assemble.get("verify_reason") == "ok" and assemble.get("state") == "SEALED"
          and validate.get("accepted") is True and ready_last)
    log("verify_assemble_validate", assemble_verify_reason=assemble.get("verify_reason"),
        assemble_state=assemble.get("state"), ready_written_last=ready_last,
        validate_accepted=validate.get("accepted"), quality_verdict=validate.get("quality_verdict"),
        files_verified=validate.get("files_verified"), ok=bool(ok))
    if not ok:
        raise RuntimeError("stage3_failed")
    ctx["node_sealed"] = sealed
    return {"status": "done", "manifest_digest": ctx["expected_manifest_digest"],
            "assemble_verify_reason": assemble.get("verify_reason"), "validate_accepted": True}


def nas_conflict_check(ctx, log):
    """Return 'absent' | 'identical' | 'conflict'. Identical => verify in place; conflict => STOP."""
    rid = ctx["release_id"]
    pub_manifest = os.path.join(NAS, NAS_SCOPE, rid, "manifest.json")
    if not os.path.exists(os.path.join(NAS, NAS_SCOPE, rid)):
        return "absent"
    if not os.path.exists(pub_manifest):
        return "conflict"  # a release dir with no manifest is an inconsistent/partial foreign state -> stop
    published_digest = hashlib.sha256(open(pub_manifest, "rb").read()).hexdigest()
    verdict = "identical" if published_digest == ctx["expected_manifest_digest"] else "conflict"
    log("nas_conflict_check", existing=True, published_manifest_digest=published_digest,
        expected=ctx["expected_manifest_digest"], verdict=verdict)
    return verdict


def nas_validate(ctx, log):
    rid = ctx["release_id"]
    rc, out = run([MAC_PY, MAC_CLI, "validate", "--mount-root", NAS, "--scope", NAS_SCOPE,
                   "--release-id", rid, "--calendar-store", ctx["mac_calendar"]], timeout=180)
    v = {}
    for line in out.splitlines():
        if line.strip().startswith("{"):
            try:
                v = json.loads(line)
            except Exception:
                pass
    log("nas_consumer_validate", accepted=v.get("accepted"), quality_verdict=v.get("quality_verdict"),
        files_verified=v.get("files_verified"), reason=v.get("reason"))
    return v


def stage4_publish_nas_validate(ctx, log):
    rid = ctx["release_id"]
    work = ctx["workdir"]
    # pull the sealed release to the Mac (publish source)
    ssh(NODE, "cd /home/ubuntu/guvfx_wf_test/sealed && tar -cf /tmp/%s.sealed.tar %s" % (rid, rid), check=True)
    scp("%s:/tmp/%s.sealed.tar" % (NODE, rid), "%s/%s.sealed.tar" % (work, rid))
    sealeddir = "%s/sealed" % work
    shutil.rmtree(sealeddir, ignore_errors=True)
    os.makedirs(sealeddir)
    run(["tar", "-xf", "%s/%s.sealed.tar" % (work, rid), "-C", sealeddir], check=True)
    mac_sealed = "%s/%s" % (sealeddir, rid)
    # conflict handling
    conflict = nas_conflict_check(ctx, log)
    if conflict == "conflict":
        log("publish", result="stopped", reason="nas_conflict_release_exists_with_different_digest")
        raise RuntimeError("stage4_conflict_stop")
    if conflict == "identical":
        v = nas_validate(ctx, log)
        log("publish", result="verified_in_place", reason="identical_release_already_on_nas")
        return {"status": "done", "manifest_digest": ctx["expected_manifest_digest"],
                "publish_result": "verified_in_place", "consumer_accepted": bool(v.get("accepted"))}
    # fresh publish
    rc, out = run([MAC_PY, MAC_CLI, "publish", "--candidate", mac_sealed, "--mount-root", NAS,
                   "--scope", NAS_SCOPE, "--expect-identity", "guvfx-tim-producer"], timeout=240)
    pub = {}
    for line in out.splitlines():
        if line.strip().startswith("{"):
            try:
                pub = json.loads(line)
            except Exception:
                pass
    log("publish", result=pub.get("result"), release_id=pub.get("release_id"),
        files=pub.get("file_count") or pub.get("files"), identity_verified=pub.get("identity_verified"),
        all_destination_hashes_ok=pub.get("all_destination_hashes_ok"))
    if pub.get("result") != "published":
        raise RuntimeError("stage4_publish_failed: %s" % pub.get("reason"))
    # independent NAS consumer validation (recorded SEPARATELY from publication)
    v = nas_validate(ctx, log)
    if not v.get("accepted"):
        raise RuntimeError("stage4_consumer_rejected: %s" % v.get("reason"))
    return {"status": "done", "manifest_digest": ctx["expected_manifest_digest"],
            "publish_result": "published", "consumer_accepted": True}


STAGES = [
    ("validate_issue", stage1_validate_issue),
    ("sign", stage2_sign),
    ("verify_assemble_validate", stage3_verify_assemble_validate),
    ("publish_nas_validate", stage4_publish_nas_validate),
]


def orchestrate(release_id, workdir, lockdir, calendar_store=None):
    workdir = os.path.abspath(workdir)
    lockdir = os.path.abspath(lockdir)
    os.makedirs(workdir, exist_ok=True)
    statepath = "%s/%s.state.json" % (workdir, release_id)
    log = Log("%s/%s.wflog.jsonl" % (workdir, release_id))
    ctx = {"release_id": release_id, "workdir": workdir,
           "node_calendar": calendar_store or NODE_CAL,
           "mac_calendar": "%s/calendar_store.json" % workdir}
    # ensure the approved calendar store is on the Mac for stage 4 validate
    if not os.path.isfile(ctx["mac_calendar"]):
        scp("%s:%s" % (NODE, ctx["node_calendar"]), ctx["mac_calendar"])
    md = preflight(ctx)
    log("preflight", expected_manifest_digest=md, release_id=release_id)
    state = load_state(statepath)
    state["release_id"] = release_id
    state["expected_manifest_digest"] = md
    for name, fn in STAGES:
        if stage_done(state, name, md):
            log(name, resumed=True, skipped=True)
            # re-wire ctx fields a resumed stage would have set
            if name == "validate_issue":
                ctx["node_receipt"] = "/home/ubuntu/guvfx_wf_test/%s.validation.receipt.json" % release_id
            if name == "verify_assemble_validate":
                ctx["node_sealed"] = "/home/ubuntu/guvfx_wf_test/sealed/%s" % release_id
            continue
        if name == "sign":
            out = fn(ctx, log, lockdir)
        else:
            out = fn(ctx, log)
        state["stages"][name] = out
        save_state(statepath, state)
    log("workflow_complete", release_id=release_id, expected_manifest_digest=md,
        password_prompts=0, manual_file_handoffs=0,
        validate=state["stages"]["validate_issue"].get("verdict"),
        signed=state["stages"]["sign"].get("last_task_result"),
        validate_accepted=state["stages"]["verify_assemble_validate"].get("validate_accepted"),
        publish=state["stages"]["publish_nas_validate"].get("publish_result"),
        consumer_accepted=state["stages"]["publish_nas_validate"].get("consumer_accepted"))
    return state


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--release-id", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--lockdir", default=None)
    ap.add_argument("--calendar-store", default=None,
                    help="approved calendar pin store (node path); defaults to the built-in XAUUSD pin")
    a = ap.parse_args()
    orchestrate(a.release_id, a.workdir, a.lockdir or a.workdir, calendar_store=a.calendar_store)
