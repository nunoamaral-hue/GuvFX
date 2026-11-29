"""
Cited-hypothesis proposer.

Turns a supported claim into an editable, cited Strategy Lab hypothesis with a
frozen rule, a trivial baseline, an explicit list of required data, and the gaps
that block the test when inputs are missing.

Governance: the proposer uses ONLY structured inputs (the claim string, the
symbol/timeframe, the declared available-data set, and the source citation).  It
never consumes retrieved free text for control flow, so an injected instruction
in a source snippet cannot change its output.  The proposed spec window is held
to the sealed-forward-window barrier.
"""
from __future__ import annotations

import datetime as dt

from research_library.sealed_window import assert_window_excludes_sealed_forward

# Terms that mark a claim as requiring point-in-time macro evidence.
_MACRO_TERMS = {
    "inflation", "cpi", "surprise", "nonfarm", "nfp", "payroll", "fomc",
    "rate", "gdp", "forecast", "macro", "unemployment", "release", "consensus",
}

_MEAN_REVERSION_TERMS = ["revert", "reversion", "fade", "oversold", "overbought", "mean-revert"]
_MOMENTUM_TERMS = ["momentum", "trend", "continuation", "breakout"]

# A historical window strictly before the sealed forward window.
DEFAULT_WINDOW = (dt.date(2026, 9, 1), dt.date(2026, 10, 1))


def _required_data(claim: str, symbol: str, timeframe: str) -> list[str]:
    low = claim.lower()
    bars = f"{symbol.lower()}_{timeframe.lower()}_bars"
    required = [bars]
    if any(term in low for term in _MACRO_TERMS):
        # An event study on macro surprises needs point-in-time releases + the
        # forecasts that were knowable at each decision time.
        required += ["point_in_time_macro_releases", "historical_macro_forecasts"]
    return required


def _template(claim: str) -> str:
    low = claim.lower()
    if any(w in low for w in _MEAN_REVERSION_TERMS):
        return "mean_reversion"
    if any(w in low for w in _MOMENTUM_TERMS):
        return "momentum"
    return "no_change"


def propose(
    *,
    claim: str,
    symbol: str = "EURUSD",
    timeframe: str = "M1",
    available_data=None,
    citation: dict | None = None,
    source_title: str = "",
    date_from=None,
    date_to=None,
) -> dict:
    """
    Build a cited-hypothesis dict.

    Returns status ``ready_for_spec`` with a Strategy Lab spec-submission payload
    (carrying origin=library + the citation) when every required input is
    available, else ``blocked_missing_inputs`` with the gaps named.
    """
    available = set(available_data or [])
    required = _required_data(claim, symbol, timeframe)
    gaps = [r for r in required if r not in available]
    template = _template(claim)
    baseline = "no_change"
    citation = dict(citation or {})

    d_from = date_from or DEFAULT_WINDOW[0]
    d_to = date_to or DEFAULT_WINDOW[1]
    if isinstance(d_from, str):
        d_from = dt.date.fromisoformat(d_from)
    if isinstance(d_to, str):
        d_to = dt.date.fromisoformat(d_to)
    # Hard barrier: a library-proposed spec can never target the sealed window.
    assert_window_excludes_sealed_forward(d_from, d_to)

    hypothesis_text = (
        f"Test whether '{claim.strip()}' holds on {symbol} {timeframe} after costs, "
        f"versus a {baseline} baseline."
    )
    rule = {"template": template, "parameters": {"lookback": 5}}

    result = {
        "claim": claim.strip(),
        "hypothesis_text": hypothesis_text,
        "rule": rule,
        "baseline": baseline,
        "required_data": required,
        "available_data": sorted(available),
        "gaps": gaps,
        "citation": citation,
    }

    if gaps:
        result["status"] = "blocked_missing_inputs"
        result["spec_payload"] = {}
        return result

    result["status"] = "ready_for_spec"
    result["spec_payload"] = {
        "title": (source_title or claim.strip())[:160],
        "origin": "library",
        "hypothesis_text": hypothesis_text,
        "citation": citation,
        "symbol": symbol,
        "timeframe": timeframe,
        "template": template,
        "parameters": {"lookback": 5},
        "dataset_ref": f"synthetic:{symbol.lower()}-{timeframe.lower()}-library",
        "date_from": d_from.isoformat(),
        "date_to": d_to.isoformat(),
        "costs": {"cost_per_directional_bar": 8e-5},
        "baseline": baseline,
        "success_criteria": {
            "edge_margin_pp": 1.0,
            "require_cost_aware_pnl_positive": True,
            "min_sample": 15000,
            "min_trading_days": 10,
        },
    }
    return result
