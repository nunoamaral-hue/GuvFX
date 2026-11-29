"""
Sealed forward-window barrier for the Research Library.

Mirrors the Strategy Lab barrier (backtests.strategy_lab) so a library-proposed
specification can never target the registered EURUSD prospective forward window.
Kept as an independent copy because this PR must not depend on the unreviewed
Strategy Lab branch; the two are unified once that lands.
"""
import datetime as dt

# [SEALED_FORWARD_START, SEALED_FORWARD_END) — end-exclusive UTC dates.
SEALED_FORWARD_START = dt.date(2026, 11, 30)
SEALED_FORWARD_END = dt.date(2026, 12, 19)


class SealedWindowError(ValueError):
    """Raised when a window overlaps the sealed forward window."""


def _as_date(value) -> dt.date:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def windows_overlap(a_start, a_end, b_start, b_end) -> bool:
    return a_start < b_end and a_end > b_start


def assert_window_excludes_sealed_forward(date_from, date_to) -> None:
    d_from = _as_date(date_from)
    d_to = _as_date(date_to)
    if d_to <= d_from:
        raise ValueError("date_to must be strictly after date_from")
    if windows_overlap(d_from, d_to, SEALED_FORWARD_START, SEALED_FORWARD_END):
        raise SealedWindowError(
            "window overlaps the sealed forward window "
            f"[{SEALED_FORWARD_START.isoformat()}, {SEALED_FORWARD_END.isoformat()}); refused"
        )
