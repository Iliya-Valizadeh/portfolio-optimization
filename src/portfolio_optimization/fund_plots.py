"""Charts of the fund study and of the live portfolio, drawn from the committed files."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from portfolio_optimization import fund_settings as fs
from portfolio_optimization import fund_study
from portfolio_optimization.fund_rules import BENCHMARK, MAIN, OTHERS, PLAYED
from portfolio_optimization.plots import BLUE, FIGURES, GRAY, INK, INK_2, _save, _style

SHOWN = {BENCHMARK: (INK, "60/40"), MAIN: (BLUE, "Trend portfolio")}


def growth_and_falls(results: fund_study.Results, path: Path) -> None:
    """What $1,000 became, and how far each portfolio stood below its own high."""
    fig, (top, low) = plt.subplots(2, 1, figsize=(8, 6), height_ratios=[3, 2], sharex=True)
    fig.subplots_adjust(left=0.09, right=0.91, top=0.86, bottom=0.05, hspace=0.24)
    for ax in (top, low):
        _style(ax, "y")
        ax.margins(x=0)
    for rule in [*OTHERS, BENCHMARK, MAIN]:
        p = results[rule][fs.MAIN_COST]
        value = 1000 * np.cumprod(1 + p.net(fs.MAIN_COST))
        color, _ = SHOWN.get(rule, (GRAY, ""))
        wide = 1.6 if rule in SHOWN else 1.0
        top.plot(p.dates.to_numpy(), value, color=color, linewidth=wide)
        if rule in SHOWN:
            top.annotate(f"${value[-1]:,.0f}", (p.dates[-1], value[-1]), xytext=(6, 0),
                         textcoords="offset points", va="center", fontsize=9)  # fmt: skip
            fall = 100 * (value / np.maximum.accumulate(value) - 1)
            low.plot(p.dates.to_numpy(), fall, color=color, linewidth=1.3)
    for color, label in [*SHOWN.values(), (GRAY, "The other three")]:
        top.plot([], [], color=color, linewidth=2, label=label)
    top.set_yscale("log")
    top.set_yticks([1000, 2000, 4000], ["$1,000", "$2,000", "$4,000"])
    top.minorticks_off()
    low.set_yticks([0, -10, -20], ["0%", "-10%", "-20%"])
    low.set_title("How far below its own high", loc="left", fontsize=10, color=INK_2)
    fig.text(
        0.02, 0.95, "Less money made, and smaller falls", color=INK, fontsize=13, weight="bold"
    )
    note = "What $1,000 became, 2010 to November 2026, after costs"
    fig.text(0.02, 0.915, note, color=INK_2, fontsize=9)
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.91), ncols=3, frameon=False, fontsize=9,
               labelcolor=INK_2)  # fmt: skip
    _save(fig, path)


def live(scores: pd.DataFrame, path: Path) -> None:
    """What $1,000 became under each live portfolio, month by month."""
    table = scores.pivot(index="month", columns="rule", values="return_pct")
    value = 1000 * (1 + table / 100).cumprod()
    start = str(pd.Period(str(value.index[0]), "M") - 1)
    value = pd.concat([pd.DataFrame(1000.0, index=[start], columns=value.columns), value])
    fig, ax = plt.subplots(figsize=(8, 3.6))
    fig.subplots_adjust(left=0.09, right=0.91, top=0.8, bottom=0.1)
    _style(ax, "y")
    x = np.arange(len(value))
    for rule in [r for r in PLAYED if r not in SHOWN] + list(SHOWN):
        color, _ = SHOWN.get(rule, (GRAY, ""))
        ax.plot(x, value[rule], "o-", color=color, linewidth=1.6, markersize=5)
    for color, label in [*SHOWN.values(), (GRAY, "The other three")]:
        ax.plot([], [], "o-", color=color, linewidth=2, label=label)
    step = -(-len(x) // 12)
    ax.set_xticks(x[::step], [pd.Period(m, "M").strftime("%b %Y") for m in value.index[::step]])
    ax.yaxis.set_major_formatter("${x:,.0f}")
    fig.text(0.02, 0.92, "Live: what $1,000 became, after costs", color=INK, fontsize=13,
             weight="bold")  # fmt: skip
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.91), ncols=3, frameon=False, fontsize=9,
               labelcolor=INK_2)  # fmt: skip
    _save(fig, path)


def main() -> None:
    results = fund_study.load(fund_study.REPORTS)
    growth_and_falls(results, FIGURES / "funds_growth.png")


if __name__ == "__main__":
    main()
