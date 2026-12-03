"""
Deterministic multi-timeframe candle fixtures for the HTF pullback study.

Pure-stdlib builders for daily / 4H / 15M XAUUSD candles with explicit UTC
open/close times and a ``complete`` flag, plus a canonical "up-trend pullback
with a 15-minute trigger" scenario. Small, deterministic, in-code fixtures only
(data.md: small fixtures may live in Git; no large/raw data). Times are canonical
UTC 'Z', minute-aligned; all fixture weekdays fall inside the gold session.
"""
from __future__ import annotations

import datetime as dt


def _iso(d: dt.datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def candle(open_time: str, dur_min: int, o, h, l, c, complete: bool = True) -> dict:
    start = dt.datetime.strptime(open_time[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    close = start + dt.timedelta(minutes=dur_min)
    return {
        "open_time": _iso(start),
        "close_time": _iso(close),
        "open": float(o),
        "high": float(h),
        "low": float(l),
        "close": float(c),
        "complete": bool(complete),
    }


def d1(date: str, o, h, l, c, complete: bool = True) -> dict:
    """A daily candle opening at ``date`` 00:00Z (1440 minutes)."""
    return candle(f"{date}T00:00:00Z", 1440, o, h, l, c, complete)


def h4(open_time: str, o, h, l, c, complete: bool = True) -> dict:
    return candle(open_time, 240, o, h, l, c, complete)


def m15(open_time: str, o, h, l, c, complete: bool = True) -> dict:
    return candle(open_time, 15, o, h, l, c, complete)


def bundle(D, H4, M15, symbol: str = "XAUUSD") -> dict:
    return {"symbol": symbol, "D": list(D), "H4": list(H4), "M15": list(M15)}


def uptrend_pullback_with_trigger() -> dict:
    """One clean UP-trend 4H pullback on Wed 2026-11-11 with a 15M trigger and
    exit candles for BOTH variants. All entry candles sit inside the gold session
    (UTC 08:00-16:30 -> Athens +2 local 10:00-18:30)."""
    D = [
        d1("2026-11-09", 1900, 1910, 1895, 1905),  # Mon  (T-2)
        d1("2026-11-10", 1905, 1925, 1902, 1920),  # Tue  (T-1): close 1920 > 1905 -> UP; daily open 1905
        # Wed daily is INCOMPLETE during the Wed session (not visible point-in-time).
        d1("2026-11-11", 1918, 1940, 1908, 1935, complete=False),
    ]
    H4 = [
        h4("2026-11-11T08:00:00Z", 1922, 1924, 1915, 1916),  # down-close #1
        h4("2026-11-11T12:00:00Z", 1917, 1919, 1910, 1912),  # down-close #2 = setup bar; R=9; close 1912>1905
        h4("2026-11-11T16:00:00Z", 1913, 1928, 1912, 1927),  # A entry bar (open 1913) + A exit candle: high 1928 >= A target
        h4("2026-11-11T20:00:00Z", 1927, 1936, 1925, 1934),  # B exit candle (open>B entry): high 1936 >= B target
    ]
    M15 = [
        m15("2026-11-11T16:00:00Z", 1913, 1916, 1912, 1915),  # no trigger (close 1915 !> 1919)
        m15("2026-11-11T16:15:00Z", 1915, 1921, 1914, 1920),  # TRIGGER: close 1920 > setup high 1919
        m15("2026-11-11T16:30:00Z", 1920, 1922, 1919, 1921),  # B entry bar (open 1920)
    ]
    return bundle(D, H4, M15)


def b_sidesteps_a_loser_via_invalidation() -> dict:
    """A takes a 4H-confirmed trade that STOPS; B's 15-minute invalidation keeps it
    out (disposition ``invalidated``), so B beats A on the same opportunity and the
    per-opportunity edge is positive. A second scenario for demonstrating a non-zero
    disposition and a real entry-timing difference. Still one opportunity -> the
    verdict stays ``insufficient_evidence``. (Mirrors the EdgeMechanism test.)"""
    D = [
        d1("2026-11-09", 1900, 1910, 1895, 1905),  # Mon (T-2)
        d1("2026-11-10", 1905, 1925, 1902, 1920),  # Tue (T-1): UP; daily open 1905
        d1("2026-11-11", 1918, 1940, 1908, 1935, complete=False),  # Wed incomplete
    ]
    H4 = [
        h4("2026-11-11T08:00:00Z", 1922, 1924, 1915, 1916),  # down-close #1
        h4("2026-11-11T12:00:00Z", 1917, 1920, 1910, 1912),  # setup bar: R=10, low 1910
        h4("2026-11-11T16:00:00Z", 1912, 1915, 1900, 1904),  # A entry bar: low 1900 -> A stops
        h4("2026-11-11T20:00:00Z", 1904, 1908, 1902, 1906),  # trails lower
    ]
    M15 = [
        m15("2026-11-11T16:00:00Z", 1912, 1914, 1900, 1903),  # low 1900 < setup low 1910 -> B invalidated
    ]
    return bundle(D, H4, M15)
