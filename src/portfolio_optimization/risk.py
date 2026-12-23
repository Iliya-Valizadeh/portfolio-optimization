"""How steady was the lower risk? A look at the one test run, year by year and in bad months.

This describes results that were already scored. It chooses nothing and runs no rule again.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from portfolio_optimization import rules, settings, study

RISK = "risk_by_year.json"
CALM = "minvar_shrunk"
WORST = 10


def summary(net: pd.DataFrame) -> dict[str, Any]:
    """Volatility in each year, and the average return in the equal split's worst months."""
    dates = pd.DatetimeIndex(net.index)
    yearly = net.groupby(dates.year).std() * np.sqrt(settings.DAYS_A_YEAR) * 100
    months = ((1 + net).groupby([dates.year, dates.month]).prod() - 1) * 100
    worst = months.nsmallest(WORST, rules.BENCHMARK)
    return {
        "years": len(yearly),
        "calmer_years": {
            str(c): int((yearly[c] < yearly[rules.BENCHMARK]).sum())
            for c in net.columns
            if c != rules.BENCHMARK
        },
        "volatility_pct": {
            str(c): {str(y): round(float(v), 1) for y, v in yearly[c].items()}
            for c in (rules.BENCHMARK, CALM)
        },
        "worst_months": WORST,
        "average_return_in_worst_months_pct": {
            str(c): round(float(worst[c].mean()), 1) for c in net.columns
        },
    }


def from_reports(folder: Path = study.REPORTS) -> dict[str, Any]:
    paths = study.load_paths(folder)[0]
    net = {r: pd.Series(paths[r].net(settings.MAIN_COST), paths[r].dates) for r in study.PLAYED}
    return summary(pd.DataFrame(net))


def main() -> None:
    study.write(study.REPORTS / RISK, from_reports())


if __name__ == "__main__":
    main()
