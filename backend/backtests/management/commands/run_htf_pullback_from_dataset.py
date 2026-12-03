"""Governed runner: run the HTF-pullback study over an APPROVED dataset reference.

Operator-invoked entry point (GuvFX-TIM, ADR-0146). It resolves the owning user, runs the
frozen HTF study over an approved XAUUSD D1/H4/M15 dataset (three admitted releases) with an
approved out-of-band calendar pin, and persists an immutable owner-scoped study record — all
through the fail-closed adapter in :mod:`backtests.htf_pullback_dataset_api`, reusing the frozen
evaluator and the owner-scoped :func:`submit_study` unchanged.

DARK / fail-closed: with no approved XAUUSD history and no approved gold-calendar pin in the
research environment, this refuses to run. Output is VALUE-BLIND — ids, digests, counts and the
verdict only, never prices.

Example (operator)::

    python manage.py run_htf_pullback_from_dataset \
        --owner research@example.com \
        --idempotency-key xauusd-gold-2026Q4-run1 \
        --dataset-d  rel_xauusd_d1_...  --dataset-h4 rel_xauusd_h4_...  --dataset-m15 rel_xauusd_m15_... \
        --calendar-pinstore /abs/path/approved_calendars/is6_xauusd_std_v1.pinstore.json

To run a named PILOT window instead of the frozen study, add ``--spec <name>`` and point
``--calendar-pinstore`` at a store where the pilot's calendar is an approved pin, e.g.::

    python manage.py run_htf_pullback_from_dataset ... --spec xauusd-pilot-2026-11-04-24 \
        --calendar-pinstore /abs/path/approved_calendars/is6_xauusd_std_pilot_20261104_20261124_v1.pinstore.json
"""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.management.base import BaseCommand, CommandError

from backtests import htf_pullback_dataset_api as _ds
from backtests import htf_pullback_pilots as _pilots
from backtests import htf_pullback_study_api as _api


class Command(BaseCommand):
    help = "Run the HTF-pullback study over an approved dataset reference (fail-closed)."

    def add_arguments(self, parser):
        parser.add_argument("--owner", required=True, help="Owning user email or numeric pk.")
        parser.add_argument("--idempotency-key", required=True)
        parser.add_argument("--dataset-d", required=True, help="Admitted D1 release directory name.")
        parser.add_argument("--dataset-h4", required=True, help="Admitted H4 release directory name.")
        parser.add_argument("--dataset-m15", required=True, help="Admitted M15 release directory name.")
        parser.add_argument(
            "--calendar-pinstore",
            required=True,
            help="Absolute path to the approved calendar pin store (JSON).",
        )
        parser.add_argument(
            "--spec",
            default=_pilots.FROZEN_SPEC_NAME,
            help=(
                "Named study specification to run. '%s' (default) runs the frozen study; a "
                "pilot name runs a separate frozen+window-only pilot. Choices: %s. The pilot's "
                "calendar must be an approved pin in --calendar-pinstore or the run fails closed."
                % (_pilots.FROZEN_SPEC_NAME, ", ".join(_pilots.spec_names()))
            ),
        )

    def _resolve_owner(self, owner: str):
        User = get_user_model()
        try:
            if owner.isdigit():
                return User.objects.get(pk=int(owner))
            return User.objects.get(email=owner)
        except User.DoesNotExist:
            raise CommandError("owner user not found") from None

    def handle(self, *args, **opts):
        user = self._resolve_owner(opts["owner"])
        try:
            spec = _pilots.resolve_spec(opts["spec"])
        except _pilots.UnknownPilotSpec:
            raise CommandError(
                "unknown --spec %r (choices: %s)" % (opts["spec"], ", ".join(_pilots.spec_names()))
            ) from None
        dataset_ref = {
            "D": opts["dataset_d"],
            "H4": opts["dataset_h4"],
            "M15": opts["dataset_m15"],
        }
        try:
            study, prov = _ds.submit_study_from_dataset(
                user,
                dataset_ref=dataset_ref,
                calendar_pinstore_path=opts["calendar_pinstore"],
                idempotency_key=opts["idempotency_key"],
                spec=spec,
            )
        except PermissionDenied as exc:
            raise CommandError(f"authorisation refused: {exc}") from None
        except _api.StudyConflict as exc:
            raise CommandError(f"idempotency conflict: {exc}") from None
        except (_ds.DatasetError, _api.StudyValidationError, ValueError) as exc:
            # DatasetError (incl. DataRootError via resolve), sealed-window (ValueError
            # subclass) and validation errors are all value-blind. Fail closed.
            raise CommandError(f"refused: {exc}") from None

        self.stdout.write(self.style.SUCCESS("HTF-pullback study persisted (approved dataset)."))
        for line in (
            f"  spec                {opts['spec']}",
            f"  study_id            {study.pk}",
            f"  owner_id            {study.owner_id}",
            f"  verdict             {study.verdict}",
            f"  symbol              {study.symbol}",
            f"  opportunities       {study.opportunities}",
            f"  sessions_covered    {study.sessions_covered}",
            f"  edge_per_opp_R      {study.edge_per_opportunity_R}",
            f"  result_digest       {study.result_digest}",
            f"  calendar_id         {study.calendar_id}",
            f"  calendar_digest     {study.calendar_digest}",
            f"  releases            {prov['releases']}",
            f"  candle_counts       {prov['candles']}",
        ):
            self.stdout.write(line)
