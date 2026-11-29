"""
Strategy Lab — bounded research worker.

Polls for queued StrategyLabJob rows and processes them one at a time using
the atomic DB-claim + lease pattern.  Single worker, explicit poll interval,
graceful SIGINT/SIGTERM shutdown (finishes the current run, then exits).

Usage:
    python manage.py run_strategy_lab_worker
    python manage.py run_strategy_lab_worker --once
    python manage.py run_strategy_lab_worker --poll-interval 5

Research only.  This worker has NO broker-order authority.
"""
import signal
import time

from django.core.management.base import BaseCommand

from backtests.strategy_lab_services import claim_next_lab_job, run_lab_job
from backtests.strategy_lab import EVALUATOR_REVISION


def _worker_hostname() -> str:
    import platform

    return platform.node() or "unknown-lab-worker"


class Command(BaseCommand):
    help = (
        "Run the Strategy Lab research worker: poll for queued StrategyLabJob "
        "rows and evaluate them using the atomic DB-claim + lease pattern."
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._shutdown_requested = False

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", default=False,
                            help="Process at most one job, then exit.")
        parser.add_argument("--poll-interval", type=int, default=10,
                            help="Seconds between poll cycles (default: 10).")

    def handle(self, *args, **options):
        once = options["once"]
        poll_interval = options["poll_interval"]
        worker = _worker_hostname()

        self.stdout.write(self.style.NOTICE(
            f"Strategy Lab worker starting (hostname={worker}, "
            f"evaluator={EVALUATOR_REVISION}, poll_interval={poll_interval}s, once={once})"
        ))

        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

        processed = 0
        while not self._shutdown_requested:
            job = claim_next_lab_job(worker)
            if job is None:
                if once:
                    self.stdout.write(self.style.WARNING("No queued jobs. Exiting (--once)."))
                    break
                time.sleep(poll_interval)
                continue

            self.stdout.write(f"Claimed StrategyLabJob {job.pk} (spec {job.specification_id})")
            try:
                run_lab_job(job)
                processed += 1
                self.stdout.write(self.style.SUCCESS(f"StrategyLabJob {job.pk} finished."))
            except Exception as exc:  # pragma: no cover - defensive
                self.stderr.write(self.style.ERROR(f"StrategyLabJob {job.pk} errored: {exc}"))

            if once:
                break

        self.stdout.write(self.style.SUCCESS(
            f"Strategy Lab worker shutting down. Processed {processed} job(s)."
        ))

    def _handle_signal(self, signum, frame):
        self.stdout.write(self.style.WARNING(
            f"Received signal {signum}, requesting shutdown after current job..."
        ))
        self._shutdown_requested = True
