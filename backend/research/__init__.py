# Research package — offline backtest harness and data loading utilities.
# No Django dependency required (can run standalone outside Django).
#
# Namespace bridge: the canonical TIM market-data / ledger code lives ONCE at the
# repository root in ``research/market_data`` (shared by the research-venv tools,
# the replay CLI, and CI). The backend ships this ``research`` package too, which
# would otherwise shadow the repo-root ``research`` and make ``research.market_data``
# unimportable from Django (a regular package wins over a namespace one, so no
# sys.path ordering fixes it). We extend THIS package's search path to include the
# repo-root ``research`` directory, so ``import research.market_data`` resolves to
# the single canonical location in every runtime (Django, replay tools, CI) with no
# per-call sys.path / sys.modules shim. The backend's own ``research`` submodules
# (``data_loader``, ``backtest_harness``) are found first and are unaffected.
import os as _os

_repo_research = _os.path.normpath(
    _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), _os.pardir, _os.pardir, "research")
)
if (
    _os.path.isdir(_os.path.join(_repo_research, "market_data"))
    and _repo_research not in __path__
):
    __path__.append(_repo_research)
