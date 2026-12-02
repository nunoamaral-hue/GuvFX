# TIM release lifecycle workflow (operator-invoked)

Automates one eligible historical TIM release end to end — validate -> sign -> verify -> publish -> independent
NAS consumer acceptance — with no Windows password prompt and no manual file handoff, by orchestrating the
deployed Ubuntu validator, the on-demand Windows task `GuvFX_TimBatchSigner`, and the approved
`tim_release_cli` publication path.

## Components
- `tim_release_workflow.py` — the Mac orchestrator (operator entry point). Stages + robustness below.
- `wf_issue.py` — stage-1 helper (runs on the Ubuntu validator node; imports the deployed, un-committed
  `tim_validator_signer_provider.py` custody provider). Validates the unsigned candidate and issues an
  authenticated Ed25519 receipt bound to `release_id` + `manifest_digest`.
- `wf_sign.ps1` — stage-2 helper (runs on the Windows signer host). Stages candidate + receipt, triggers the
  on-demand task, retrieves the signature; clears the single-slot output first so stale output is never reused.
- `wf_verify.sh` — stage-3 helper (runs on the node). Verifies the signature vs the pinned release key,
  assembles (READY last), and requires full validation `accepted:true`.
- `wf_offline_tests.py` — offline robustness tests (no real side effects; ssh/scp/run + NAS root mocked).

## Robustness contract (all offline-tested)
Serialized Windows signing slot (flock); resumable state (skips only completed stages whose recorded
`manifest_digest` still matches); stale/mismatched-output rejection (signature `manifest_digest` + `release_id`
must match the candidate); NAS conflict (same id, different digest) -> STOP; identical release already on NAS ->
verify in place. Value-blind throughout: logs carry result codes, digests and verdicts only — never private
keys, credentials or raw prices.

## Configuration
Host/paths are deployment config constants at the top of `tim_release_workflow.py` (Tailscale node/Windows
addresses, the authenticated NAS producer mount, the approved calendar pin store). No secrets are stored here;
both private keys stay in their existing out-of-band custody. The signing policy and task permissions are left
in force; the operator never supplies a password after the one-time task registration.
