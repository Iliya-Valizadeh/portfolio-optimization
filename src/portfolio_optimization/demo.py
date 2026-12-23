"""Run every rule on made-up returns. It needs no download and shows how the study works."""

from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_optimization import rules, simulate, stats
from portfolio_optimization.data import Panel

SETTINGS: dict[str, dict[str, int]] = {
    "equal": {},
    "minvar_plain": {"days": 250},
    "minvar_shrunk": {"days": 250},
    "risk_parity": {"days": 250},
    "vol_target": {"days": 21, "target": 12},
    "momentum": {"days": 126, "skip": 21, "hold": 4},
}


def fake_panel(n: int = 12, start: str = "2000-01-03", days: int = 1500, seed: int = 1) -> Panel:
    """Industries that share one market with changing volatility. All have the same Sharpe ratio."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, periods=days)
    rough = np.exp(0.5 * np.sin(np.arange(days) / 90))
    beta = np.linspace(0.5, 1.5, n)
    market = 0.008 * rough * rng.standard_normal(days)
    own = 0.007 * rough[:, None] * rng.standard_normal((days, n))
    returns = 0.0003 * beta + market[:, None] * beta + own
    names = [f"I{i + 1}" for i in range(n)]
    return Panel(dates, names, returns, np.full(days, 0.0001), returns.mean(axis=1))


def main() -> None:
    panel = fake_panel()
    start, end = str(panel.dates[300].date()), str(panel.dates[-1].date())
    paths = {r: simulate.run(panel, r, s, start, end) for r, s in SETTINGS.items()}
    test = stats.compare(np.column_stack([p.excess(10) for p in paths.values()]), resamples=2_000)
    print("Made-up returns of 12 industries, after a cost of 10 basis points\n")
    print(f"{'Rule':28s}{'Sharpe':>8s}{'Volatility':>12s}   Change in Sharpe, 95% interval")
    for i, (rule, p) in enumerate(paths.items()):
        x = p.excess(10)
        line = f"{rules.NAMES[rule]:28s}{stats.sharpe(x):8.2f}{stats.volatility(x):11.1f}%"
        if i:
            line += (
                f"   {test.change[i - 1]:+.2f} ({test.low[i - 1]:+.2f} to {test.high[i - 1]:+.2f})"
            )
        print(line)


if __name__ == "__main__":
    main()
