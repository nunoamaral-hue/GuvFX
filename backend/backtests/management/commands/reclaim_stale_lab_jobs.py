"""
Strategy Lab — stale-run reclaim (restart recovery).

Requeues RUNNING jobs whose lease has expired (worker died mid-run), mirroring
execution.execution_health.reclaim_orphaned_*.  Intended to be invoked
periodically; it is NOT wired into any live scheduler by this change.

Usage:
    python manage.py reclaim_stale_lab_jobs            # apply
    python manage.py reclaim_stale_lab_jobs --dry-run  # report only
"""
import json

from django.core.management.base import BaseCommand

from backtests.strategy_lab_services import reclaim_stale_lab_jobs


class Command(BaseCommand):
    help = "Requeue Strategy Lab jobs whose worker lease has expired (restart recovery)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", default=False,
                            help="Report reclaimable jobs without changing them.")

    def handle(self, *args, **options):
        apply = not options["dry_run"]
        actions = reclaim_stale_lab_jobs(apply=apply)
        self.stdout.write(json.dumps({
            "applied": apply,
            "reclaimed": len(actions),
            "actions": actions,
        }, default=str))
