"""Offline robustness tests for the TIM release workflow orchestrator. No real node/Windows/NAS side effects:
ssh/scp/run and the NAS root are mocked. Exercises: resume/safe-retry, interrupted-run resume, Windows-slot
serialization, stale/mismatched-output rejection, NAS conflict -> stop, identical-on-NAS -> verify in place."""
import json, os, sys, tempfile, hashlib, fcntl, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tim_release_workflow as wf

RESULTS = []
def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)

EXP = "a" * 64
WRONG = "b" * 64


def main():
    tmp = tempfile.mkdtemp()
    log = wf.Log(os.path.join(tmp, "l.jsonl"))

    # 1. resume / safe-retry
    st = {"stages": {"sign": {"status": "done", "manifest_digest": EXP}}}
    check("resume_done_matching_skipped", wf.stage_done(st, "sign", EXP) is True)
    check("resume_mismatched_digest_reruns", wf.stage_done(st, "sign", WRONG) is False)
    check("resume_absent_stage_reruns", wf.stage_done(st, "publish_nas_validate", EXP) is False)
    sp = os.path.join(tmp, "s.json")
    wf.save_state(sp, {"release_id": "r", "expected_manifest_digest": EXP,
                       "stages": {"validate_issue": {"status": "done", "manifest_digest": EXP},
                                  "sign": {"status": "done", "manifest_digest": EXP}}})
    st2 = wf.load_state(sp)
    resumable = [n for n, _ in wf.STAGES if wf.stage_done(st2, n, EXP)]
    check("interrupted_resume_skips_1_2_only", resumable == ["validate_issue", "sign"])

    # 2. Windows signing-slot serialization (real flock; a subprocess holds it)
    lockpath = os.path.join(tmp, ".winslot.lock")
    holder = subprocess.Popen([sys.executable, "-c",
        "import fcntl,time,sys; fh=open(sys.argv[1],'w'); fcntl.flock(fh,fcntl.LOCK_EX); "
        "open(sys.argv[2],'w').write('held'); time.sleep(3)", lockpath, lockpath + ".ready"])
    while not os.path.exists(lockpath + ".ready"):
        time.sleep(0.05)
    fh2 = open(lockpath, "w"); blocked = False
    try:
        fcntl.flock(fh2, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (BlockingIOError, OSError):
        blocked = True
    fh2.close()
    check("winslot_serialized_second_blocked", blocked)
    holder.wait()
    fh3 = open(lockpath, "w"); reacq = False
    try:
        fcntl.flock(fh3, fcntl.LOCK_EX | fcntl.LOCK_NB); reacq = True
    except OSError:
        pass
    fh3.close()
    check("winslot_reacquirable_after_release", reacq)

    # 3. stale / mismatched output rejection (mock the Windows sign helper output)
    orig = (wf.ssh, wf.scp, wf.run)
    wf.scp = lambda *a, **k: (0, "")
    wf.run = lambda *a, **k: (0, "")
    ctx = {"release_id": "rel_x", "expected_manifest_digest": EXP, "node_candidate": "/x",
           "node_receipt": "/r", "workdir": tmp}
    def mock_ssh(sign_out):
        def _s(host, cmd, timeout=180, check=False):
            return (0, sign_out) if "wf_sign.ps1" in cmd else (0, "")
        return _s
    stale = ("WFSIGN|out_present=True\nWFSIGN|sig_release_id=rel_x\nWFSIGN|sig_manifest_digest=%s\n"
             "WFSIGN|sig_matches_expected=False\nWFSIGN|out_sha256=dead\nWFSIGN|last_task_result=0\n"
             'WFSIGN|audit_last={"result":"signed"}\nWFSIGN_DONE' % WRONG)
    wf.ssh = mock_ssh(stale)
    rej = False
    try:
        wf.stage2_sign(ctx, log, tmp)
    except RuntimeError as e:
        rej = "stale_or_mismatched" in str(e)
    check("stale_mismatched_output_rejected", rej)
    good = ("WFSIGN|out_present=True\nWFSIGN|sig_release_id=rel_x\nWFSIGN|sig_manifest_digest=%s\n"
            "WFSIGN|sig_matches_expected=True\nWFSIGN|out_sha256=cafe\nWFSIGN|last_task_result=0\n"
            'WFSIGN|audit_last={"result":"signed"}\nWFSIGN_DONE' % EXP)
    wf.ssh = mock_ssh(good)
    acc = False
    try:
        acc = wf.stage2_sign(ctx, log, tmp)["status"] == "done"
    except RuntimeError:
        acc = False
    check("matching_output_accepted", acc)
    wf.ssh = mock_ssh("WFSIGN|out_present=False\nWFSIGN|last_task_result=2\nWFSIGN_DONE")
    noout = False
    try:
        wf.stage2_sign(ctx, log, tmp)
    except RuntimeError as e:
        noout = "no_signature" in str(e)
    check("no_signature_fail_closed", noout)
    wf.ssh, wf.scp, wf.run = orig

    # 4. NAS conflict / identical / absent (mock NAS root)
    nasroot = tempfile.mkdtemp(); scope = "exchange/releases"
    wf.NAS, wf.NAS_SCOPE = nasroot, scope
    ctx2 = {"release_id": "rel_nas", "expected_manifest_digest": EXP}
    check("nas_absent", wf.nas_conflict_check(ctx2, log) == "absent")
    reldir = os.path.join(nasroot, scope, "rel_nas"); os.makedirs(reldir)
    open(os.path.join(reldir, "manifest.json"), "wb").write(b'{"release_id":"rel_nas"}')
    real = hashlib.sha256(open(os.path.join(reldir, "manifest.json"), "rb").read()).hexdigest()
    ctx2["expected_manifest_digest"] = real
    check("nas_identical_verify_in_place", wf.nas_conflict_check(ctx2, log) == "identical")
    ctx2["expected_manifest_digest"] = WRONG
    check("nas_conflict_stop", wf.nas_conflict_check(ctx2, log) == "conflict")
    os.makedirs(os.path.join(nasroot, scope, "rel_partial"))
    check("nas_partial_foreign_state_conflict",
          wf.nas_conflict_check({"release_id": "rel_partial", "expected_manifest_digest": EXP}, log) == "conflict")

    print("\nSUMMARY: %d / %d passed" % (sum(1 for _, p in RESULTS if p), len(RESULTS)))
    return 0 if all(p for _, p in RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
