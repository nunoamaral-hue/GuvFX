"""Governed runner: the ONE operator command for the native XAUUSD pilot (GuvFX-TIM, ADR-0149, Part 46).

DARK / review-only. Takes the authorised IS6 Live #50 operator through the whole pilot in one invocation
(or stage-only + resume for out-of-band signing):

    preflight -> bounded D1/H4/M15 native range read -> stage -> managed signing -> verified admission (x3)
              -> SAVE the governed Strategy Lab study -> REPRODUCE it.

It is a thin CLI over :func:`backtests.tim_is6_50_native_pilot_runner.run_native_pilot`; the same code path
is fixture-rehearsed end to end (disposable key, in-process transport) in
``backtests/tests_tim_is6_50_native_pilot_runner.py``. Nothing here reads a live broker, signs, writes a
pin store, or changes a gate on its own: the bridge transport reads only when run against the deployed,
#50-enabled range gate, and the managed signer is invoked OUT-OF-BAND.

Secrets are never passed on the command line: the bridge agent token is read from an environment variable
(name via ``--agent-token-env``, default ``GUVFX_AGENT_TOKEN``) and fails closed if unset. Output is
VALUE-BLIND -- ids, digests, counts, a verdict and booleans only, never a price, login, key, or signature.

Modes
-----
* Full run (inline managed signing available on-host)::

      python manage.py run_tim_is6_50_native_pilot \
          --owner research@example.com --idempotency-key xauusd-pilot-2026-11-run1 \
          --dest-root /srv/guvfx/research_data \
          --calendar-pinstore /srv/guvfx/approved_calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json \
          --bridge-base-url https://<#50-bridge>:8807 \
          --trust-store /srv/guvfx/trust_store/operational_public_keys.json \
          --signing-key-id ed25519-<fingerprint32> \
          --created-at-utc 2026-11-25T12:00:00Z \
          --key-not-before-utc 2026-11-01T00:00:00Z --key-not-after-utc 2027-01-01T00:00:00Z \
          --contract-bundle-digest <sha256> --validator-bundle-digest <sha256> \
          --utc-axis-anchor-ref <ref> --d1-boundary-ref <ref> --d1-boundary-local-min 0 \
          --native-grid-alignment-ref <ref> \
          --signer-cmd 'powershell -File C:/GuvFX/signer/wf_sign_fields.ps1 -FieldsFile {fields} -OutFile {out}'

  ``--signer-cmd`` wraps the APPROVED managed-signer handoff, it is NOT a direct signing command. The
  existing managed signer is the on-demand Windows task ``GuvFX_TimBatchSigner`` on ``WIN-RD8VDS93DK7``
  under ``guvfx_tim_producer``; its Ed25519 PRIVATE key stays in ``C:\\ProgramData\\GuvFX\\TIM\\signing``
  and is never exported, never passed here, and never seen by this process. The wrapper named by
  ``--signer-cmd`` stages ``{fields}`` into the signer's batch inbox, triggers ``GuvFX_TimBatchSigner``
  (the approved ``ops/tim_release_workflow/wf_sign.ps1`` invocation: ``Start-ScheduledTask`` then retrieve
  the single-slot ``release.signature.json``), and writes that returned envelope to ``{out}``. This process
  only ever reads the resulting value-blind signature envelope back.

* Stage-only, then sign out-of-band, then resume (the usual shape -- the managed signer runs out-of-band)::

      python manage.py run_tim_is6_50_native_pilot ... --stage-only      # reads + stages, then stops
      # operator hands each staging/<release>/{manifest.json,request.fields.json} to GuvFX_TimBatchSigner
      # (via wf_sign.ps1); the task writes staging/<release>/manifest.sig.json using the in-place key
      python manage.py run_tim_is6_50_native_pilot ... --resume           # no broker read; admit + study + reproduce
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import tempfile

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.management.base import BaseCommand, CommandError

from research.market_data import tim_instrument_registry as _reg
from research.market_data import tim_is6_50_xauusd_native_candles as _native
from research.market_data import tim_trust_store as _ts
from research.market_data.tim_is6_50_live_bridge_transport import LiveBridgeError, LiveBridgeTransport

from backtests import htf_pullback_dataset_api as _ds
from backtests import htf_pullback_study_api as _api
from backtests import tim_is6_50_native_pilot_runner as _runner

DEFAULT_OFFSET_SECONDS = 7200  # +2 (the pilot window's only in-force pinned-calendar offset; see ADR-0149)


def _subprocess_signer(template: str):
    """A managed-signer seam that drives the OUT-OF-BAND audited host signer per release. ``template`` is a
    thin wrapper around the approved ``GuvFX_TimBatchSigner`` handoff (``ops/tim_release_workflow/wf_sign.ps1``):
    it reads ``{fields}`` (the staged request.fields.json), triggers the on-demand signer task whose
    private key stays in ``C:\\ProgramData\\GuvFX\\TIM\\signing``, and writes the returned envelope to
    ``{out}``. This process never sees, holds, or passes the signing key -- only the value-blind signature
    envelope comes back. Returns the parsed envelope dict."""
    def sign_fields(fields: dict) -> dict:
        with tempfile.TemporaryDirectory() as td:
            fpath = os.path.join(td, "request.fields.json")
            opath = os.path.join(td, "manifest.sig.json")
            with open(fpath, "w", encoding="utf-8") as fh:
                json.dump(fields, fh, sort_keys=True)
            cmd = [part.format(fields=fpath, out=opath) for part in shlex.split(template)]
            subprocess.run(cmd, check=True)  # noqa: S603 - operator-supplied audited host signer
            with open(opath, encoding="utf-8") as fh:
                return json.load(fh)
    return sign_fields


class Command(BaseCommand):
    help = "Run the native XAUUSD pilot (preflight -> read -> stage -> sign -> admit -> study -> reproduce)."

    def add_arguments(self, parser):
        parser.add_argument("--owner", required=True, help="Owning user email or numeric pk.")
        parser.add_argument("--idempotency-key", required=True)
        parser.add_argument("--dest-root", required=True,
                            help="Absolute, repo-external research-storage root (staging + admitted live here).")
        parser.add_argument("--calendar-pinstore", required=True,
                            help="Absolute path to the approved pin store with the pilot calendar approved.")
        parser.add_argument("--trust-store", required=True,
                            help="Absolute path to the operational trust store (pinned public keys).")
        parser.add_argument("--signing-key-id", required=True,
                            help="The managed signer's published ed25519 key id (must be pinned active).")
        # Transport (live bridge). The agent token is NEVER passed on the CLI.
        parser.add_argument("--bridge-base-url", help="Base URL of the deployed, #50-enabled range gate.")
        parser.add_argument("--agent-token-env", default="GUVFX_AGENT_TOKEN",
                            help="Name of the env var holding the bridge agent token (value never on CLI).")
        parser.add_argument("--timeout-s", type=float, default=30.0)
        parser.add_argument("--server-utc-offset-seconds", type=int, default=DEFAULT_OFFSET_SECONDS)
        parser.add_argument("--expected-login", default=None,
                            help="Optional #50 login to pin the per-page identity echo against.")
        # Signing + staging binding.
        parser.add_argument("--created-at-utc", help="Signing-material created_at_utc (within the key window).")
        parser.add_argument("--key-not-before-utc")
        parser.add_argument("--key-not-after-utc")
        parser.add_argument("--contract-bundle-digest", help="sha256 of the operator's contract bundle.")
        parser.add_argument("--validator-bundle-digest", help="sha256 of the operator's validator bundle.")
        parser.add_argument("--producer-identity", default="guvfx-tim-is6-50-native")
        parser.add_argument("--signer-cmd", default=None,
                            help="Template wrapping the approved GuvFX_TimBatchSigner handoff (wf_sign.ps1), "
                                 "with {fields} and {out} placeholders; the signer's private key stays in "
                                 "place and is never passed. Omit to stage-only or to resume over "
                                 "already-written signatures.")
        # Operator-evidence acceptance (step 1).
        parser.add_argument("--utc-axis-anchor-ref")
        parser.add_argument("--d1-boundary-ref")
        parser.add_argument("--d1-boundary-local-min", type=int)
        parser.add_argument("--native-grid-alignment-ref")
        # Control.
        parser.add_argument("--resume", action="store_true",
                            help="Resume from staged files: never read the broker; sign/admit what remains.")
        parser.add_argument("--stage-only", action="store_true",
                            help="Read + stage only, then stop for out-of-band managed signing.")

    def _resolve_owner(self, owner: str):
        User = get_user_model()
        try:
            if owner.isdigit():
                return User.objects.get(pk=int(owner))
            return User.objects.get(email=owner)
        except User.DoesNotExist:
            raise CommandError("owner user not found") from None

    def _build_identity_probe(self, expected_login):
        spec = _reg.resolve_instrument("XAUUSD")
        probe = {
            "source_id": spec.source_id,
            "account_scope": spec.account_scope,
            "server_identity": spec.server_identity,
            "broker_native_symbol": spec.broker_native_symbol,
            "canonical_symbol": spec.canonical_symbol,
            "connected": True,
            "symbol_present": True,
            "trade_mode": 2,
        }
        if expected_login:
            probe["account_login"] = expected_login
        return probe

    def _build_acceptance(self, opts):
        missing = [k for k in ("utc_axis_anchor_ref", "d1_boundary_ref", "native_grid_alignment_ref")
                   if not opts.get(k)]
        if missing or opts.get("d1_boundary_local_min") is None:
            raise CommandError("the operator-evidence acceptance refs/boundary are required for a read "
                               "(--utc-axis-anchor-ref, --d1-boundary-ref, --d1-boundary-local-min, "
                               "--native-grid-alignment-ref)")
        return _native.build_native_acceptance_record(
            utc_axis_anchor_ref=opts["utc_axis_anchor_ref"],
            d1_server_day_boundary_ref=opts["d1_boundary_ref"],
            server_day_boundary_local_min=opts["d1_boundary_local_min"],
            native_grid_alignment_ref=opts["native_grid_alignment_ref"])

    def handle(self, *args, **opts):
        if opts["resume"] and opts["stage_only"]:
            raise CommandError("--resume and --stage-only are mutually exclusive")
        user = self._resolve_owner(opts["owner"])

        # Trust store (pinned public keys only; no secret).
        try:
            trust_store = _ts.load(opts["trust_store"])
        except FileNotFoundError:
            raise CommandError("trust store not found") from None
        except _ts.TrustStoreIntegrityError as exc:
            raise CommandError(f"trust store rejected: {exc}") from None

        # Transport: built only when a broker read may occur (not on resume). Token from env, never CLI.
        transport = None
        if not opts["resume"]:
            if not opts.get("bridge_base_url"):
                raise CommandError("--bridge-base-url is required unless --resume")
            token = os.environ.get(opts["agent_token_env"], "")
            if not token:
                raise CommandError(
                    "the bridge agent token env var %r is unset (authentication fails closed)"
                    % opts["agent_token_env"])
            try:
                transport = LiveBridgeTransport(
                    base_url=opts["bridge_base_url"], agent_token=token, timeout_s=opts["timeout_s"])
            except LiveBridgeError as exc:
                raise CommandError(f"bridge transport refused: {exc}") from None

        # Managed-signer seam (out-of-band). None => stage-only / resume over existing signatures.
        sign_fields = _subprocess_signer(opts["signer_cmd"]) if opts["signer_cmd"] else None

        # Acceptance + key validity are needed only when a fresh read/stage will run.
        acceptance = None
        key_validity = None
        if not opts["resume"]:
            acceptance = self._build_acceptance(opts)
            for k in ("created_at_utc", "key_not_before_utc", "key_not_after_utc",
                      "contract_bundle_digest", "validator_bundle_digest"):
                if not opts.get(k):
                    raise CommandError("--%s is required for a read/stage run" % k.replace("_", "-"))
            key_validity = {"not_before_utc": opts["key_not_before_utc"],
                            "not_after_utc": opts["key_not_after_utc"]}

        identity_probe = self._build_identity_probe(opts["expected_login"])
        do_admit = not opts["stage_only"]
        do_sign = not opts["stage_only"]

        try:
            report = _runner.run_native_pilot(
                user=user,
                calendar_pinstore_path=opts["calendar_pinstore"],
                dest_root=opts["dest_root"],
                transport=transport,
                trust_store=trust_store,
                identity_probe=identity_probe,
                acceptance_evidence=acceptance,
                signing_key_id=opts["signing_key_id"],
                contract_bundle_digest=opts.get("contract_bundle_digest"),
                validator_bundle_digest=opts.get("validator_bundle_digest"),
                created_at_utc=opts.get("created_at_utc"),
                key_validity=key_validity,
                server_utc_offset_seconds=opts["server_utc_offset_seconds"],
                timeout_s=opts["timeout_s"],
                idempotency_key=opts["idempotency_key"],
                sign_fields=sign_fields,
                resume=opts["resume"],
                do_sign=do_sign,
                do_admit=do_admit,
            )
        except PermissionDenied as exc:
            raise CommandError(f"authorisation refused: {exc}") from None
        except _api.StudyConflict as exc:
            raise CommandError(f"idempotency conflict: {exc}") from None
        except _runner.PilotPipelineError as exc:
            raise CommandError(f"refused: {exc}") from None
        except _native.NativeCandleError as exc:
            raise CommandError(f"refused: {exc}") from None
        except _reg.InstrumentError as exc:
            # Identity-bind failures (wrong #50 server/symbol/scope) stop before any broker call; the
            # message names a field only (value-blind).
            raise CommandError(f"refused: {exc}") from None
        except (_ds.DatasetError, _api.StudyValidationError, ValueError) as exc:
            raise CommandError(f"refused: {exc}") from None
        except subprocess.CalledProcessError:
            raise CommandError("refused: the managed signer invocation failed") from None

        self._print_report(report)

    def _print_report(self, report):
        if report.get("stage_only"):
            self.stdout.write(self.style.SUCCESS(
                "Native pilot STAGED (unsigned). Sign out-of-band, then re-run with --resume."))
        else:
            self.stdout.write(self.style.SUCCESS("Native pilot study persisted and reproduced."))
        rel = report["releases"]
        signed = {s: rel[s]["signed_this_run"] for s in rel}
        admitted = {s: rel[s]["admitted_this_run"] for s in rel}
        lines = [
            f"  pilot_name          {report['pilot_name']}",
            f"  preflight           {report['preflight']}",
            f"  read_performed      {report['read_performed']}",
            f"  dataset_ref         {report['dataset_ref']}",
            f"  releases_signed     {signed}",
            f"  releases_admitted   {admitted}",
        ]
        if not report.get("stage_only"):
            lines += [
                f"  study_id            {report['study_id']}",
                f"  owner_id            {report['owner_id']}",
                f"  verdict             {report['verdict']}",
                f"  symbol              {report['symbol']}",
                f"  opportunities       {report['opportunities']}",
                f"  sessions_covered    {report['sessions_covered']}",
                f"  result_digest       {report['result_digest']}",
                f"  reproducible        {report['reproducible']}",
                f"  calendar_id         {report['calendar_id']}",
                f"  calendar_digest     {report['calendar_digest']}",
                f"  evaluator_revision  {report['evaluator_revision']}",
                f"  coverage            {report['coverage']}",
            ]
        for line in lines:
            self.stdout.write(line)
