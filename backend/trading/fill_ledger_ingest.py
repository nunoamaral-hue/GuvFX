"""Reconciled-fill ledger → Trade ingestion (GuvFX-TIM roadmap, ADR-0138).

An authenticated, owner-scoped application service that ingests a realised-P&L
fill ledger (the canonical ``research.market_data.fill_ledger`` contract) into
``Trade`` rows, so the EXISTING reporting path (``analytics.portfolio``) can be
driven from a reconciled fill stream through a supported application flow — not by
hand-seeding reporting rows in a test.

This is a SEPARATE, additive ingestion path from the broker-driven MT5 trade-ingest
worker (``mt5_trade_ingest_worker``); it carries no broker credentials and ingests
only an already-reconciled ledger. One ``Trade`` is written per realised event (a
closed/reduced round-trip): ``profit`` = gross P&L, ``commission`` = −fee (so the
reporting ``_net`` = realised net), ``close_time`` = the event time. Provenance from
the ledger event (its order/fill ids) is preserved on the ``Trade`` via a stable
ticket and the comment/correlation id. Idempotent by ``(account, ticket)``.

Scope: realised-only curve (open positions are already excluded upstream by the
ledger). No mark-to-market, no position flip, single currency — matching the v1
ledger contract (ADR-0137).
"""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from trading.models import Trade

LEDGER_SOURCE_STAGE = "TEST"   # realised-fill studies are research/test data, never LIVE


def _check_owner(user, account) -> None:
    if user is None or not getattr(user, "is_authenticated", False):
        raise PermissionDenied("authentication required")
    if account.user_id != user.id and not user.is_staff:
        raise PermissionDenied("account is not owned by this user")


@transaction.atomic
def ingest_realised_fill_ledger(user, account, ledger: dict, *, stage: str = LEDGER_SOURCE_STAGE) -> list[Trade]:
    """Ingest a realised-P&L fill ledger into owner-scoped ``Trade`` rows.

    ``ledger`` is a ``research.market_data.fill_ledger`` v1 document. Raises
    ``PermissionDenied`` if the account is not the user's. Idempotent: re-ingesting
    the same ledger returns the same trades (keyed on ``(account, ticket)``).
    """
    _check_owner(user, account)
    if ledger.get("ledger_version") != "1.0" or ledger.get("curve") != "realised_only":
        raise ValueError("unsupported ledger (expected realised_only v1)")

    base = timezone.now() - timedelta(days=1)
    out: list[Trade] = []
    for ev in ledger["events"]:
        prov = ev["provenance"]
        ticket = ev["event_id"]          # already "ledger:<fill id>" (stable, unique)
        gross = Decimal(ev["gross_pnl"])
        fee = Decimal(ev["fee"])
        trade, _created = Trade.objects.get_or_create(
            account=account,
            ticket=ticket,
            defaults=dict(
                symbol=ev["symbol"],
                side="BUY",
                volume=Decimal(prov["closed_qty"]) / Decimal(100000),  # lots (100k units)
                open_time=base,
                close_time=base + timedelta(seconds=int(ev["sequence"]) + 1),
                open_price=Decimal(prov["avg_cost"]),
                close_price=Decimal(prov["fill_price"]),
                profit=gross,
                commission=-fee,          # reporting _net = profit + commission + swap = gross - fee
                swap=0,
                source_stage=stage,
                comment=f"ledger {ev['event_id']} order {prov['order_id']} fill {prov['fill_event_id']}"[:255],
                correlation_id=str(ev["event_id"])[:64],
            ),
        )
        out.append(trade)
    return out
