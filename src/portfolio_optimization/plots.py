"""The three charts, drawn from the committed result files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from portfolio_optimization import risk, rules, settings, simulate, study  # noqa: E402

FIGURES = Path("reports/figures")
SURFACE, INK, INK_2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#b5b5b5"


def _style(ax: Axes, grid: str) -> None:
    ax.set_facecolor(SURFACE)
    ax.set_axisbelow(True)
    ax.grid(axis=grid, color=GRID, linewidth=0.6)  # type: ignore[arg-type]
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=9, length=0)


def _save(fig: Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def leads(results: dict[str, Any], practice: dict[str, Any], path: Path) -> None:
    """Each rule's lead over the equal split: the test with its interval, and practice."""
    fig, ax = plt.subplots(figsize=(8, 3.7))
    fig.subplots_adjust(left=0.27, right=0.97, top=0.76, bottom=0.17)
    _style(ax, "x")
    base = practice["rules"][rules.BENCHMARK]["best"]["sharpe"]
    ax.axvline(0, color=INK, linewidth=1.2, zorder=2)
    for row, rule in enumerate(rules.CHALLENGERS):
        r = results["main_test"][rule]
        ax.plot([r["low"], r["high"]], [row, row], color=BLUE, linewidth=2, zorder=3)
        ax.plot(r["change_in_sharpe"], row, "o", color=BLUE, markersize=9, zorder=5)
        before = practice["rules"][rule]["best"]["sharpe"] - base
        ax.plot(before, row, "o", markersize=9, markerfacecolor=SURFACE, zorder=4,
                markeredgecolor=INK_2, markeredgewidth=1.5)  # fmt: skip
    ax.plot(
        [],
        [],
        "o-",
        color=BLUE,
        linewidth=2,
        markersize=9,
        label="Test, 2010 to 2026, with 95% interval",
    )
    ax.plot([], [], "o", markersize=9, markerfacecolor=SURFACE, markeredgecolor=INK_2,
            markeredgewidth=1.5, label="Practice, 1975 to 2009")  # fmt: skip
    ax.set_yticks(range(len(rules.CHALLENGERS)), [rules.NAMES[r] for r in rules.CHALLENGERS])
    ax.tick_params(axis="y", labelcolor=INK, labelsize=10)
    ax.set_ylim(len(rules.CHALLENGERS) - 0.5, -0.5)
    ax.set_xlim(-0.45, 0.45)
    ax.set_xlabel("Change in yearly Sharpe ratio against the equal split, after costs", color=INK_2)
    fig.text(
        0.02,
        0.93,
        "Return for each unit of risk, in practice and in the test",
        color=INK,
        fontsize=13,
        weight="bold",
    )
    fig.legend(loc="upper left", bbox_to_anchor=(0.012, 0.905), ncols=2, frameon=False, fontsize=9,
               labelcolor=INK_2, handletextpad=0.6)  # fmt: skip
    _save(fig, path)


def growth(paths: dict[str, simulate.Path], path: Path) -> None:
    """What $1,000 became under each rule, after costs."""
    fig, ax = plt.subplots(figsize=(8, 4.4))
    fig.subplots_adjust(left=0.08, right=0.91, top=0.84, bottom=0.08)
    _style(ax, "y")
    shown = {
        "momentum": (ORANGE, "Momentum", 6),
        rules.BENCHMARK: (INK, "Equal split", -4),
        "minvar_shrunk": (BLUE, "Minimum variance, shrunk", 0),
    }
    others = [r for r in study.PLAYED if r not in shown]
    for rule in [*others, *shown]:
        p = paths[rule]
        value = 1000 * np.cumprod(1 + p.net(settings.MAIN_COST))
        color, name, nudge = shown.get(rule, (GRAY, "", 0))
        wide = 1.6 if name else 1.0
        ax.plot(p.dates.to_numpy(), value, color=color, linewidth=wide)
        if name:
            ax.plot([], [], color=color, linewidth=2, label=name)
            ax.annotate(
                f"${value[-1]:,.0f}",
                (p.dates[-1], value[-1]),
                xytext=(6, nudge),
                textcoords="offset points",
                va="center",
                fontsize=9,
                color=INK,
            )
    ax.plot([], [], color=GRAY, linewidth=2, label="The other three rules")
    ax.set_yscale("log")
    ax.set_yticks([1000, 2000, 4000, 8000], ["$1,000", "$2,000", "$4,000", "$8,000"])
    ax.minorticks_off()
    ax.margins(x=0)
    title = "What $1,000 became, 2010 to 2026, after costs"
    fig.text(0.02, 0.93, title, color=INK, fontsize=13, weight="bold")
    fig.legend(
        loc="upper left",
        bbox_to_anchor=(0.012, 0.92),
        ncols=4,
        frameon=False,
        fontsize=9,
        labelcolor=INK_2,
    )
    _save(fig, path)


def risk_by_year(summary: dict[str, Any], path: Path) -> None:
    """Volatility in each year: the equal split and the lowest-risk mix."""
    fig, ax = plt.subplots(figsize=(8, 3.9))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.78, bottom=0.09)
    _style(ax, "y")
    equal, calm = (summary["volatility_pct"][r] for r in (rules.BENCHMARK, risk.CALM))
    x = np.arange(len(equal))
    ax.bar(x - 0.21, list(equal.values()), 0.38, color=GRAY, label="Equal split")
    ax.bar(x + 0.21, list(calm.values()), 0.38, color=BLUE, label="Lowest-risk mix")
    ax.set_xticks(x, list(equal))
    ax.set_yticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    ax.set_xlim(-0.6, len(x) - 0.4)
    wins, years = summary["calmer_years"][risk.CALM], summary["years"]
    title = f"The lowest-risk mix had less risk in {wins} of {years} years"
    fig.text(0.02, 0.93, title, color=INK, fontsize=13, weight="bold")
    note = "Volatility in each year of the test, after costs. 2026 runs to October"
    fig.text(0.02, 0.87, note, color=INK_2, fontsize=9)
    fig.legend(loc="upper right", bbox_to_anchor=(0.99, 0.93), ncols=2, frameon=False, fontsize=9,
               labelcolor=INK_2)  # fmt: skip
    _save(fig, path)


def main() -> None:
    results = study.read(study.REPORTS / study.RESULTS)
    leads(results, study.read(study.REPORTS / study.PRACTICE), FIGURES / "leads.png")
    growth(study.load_paths(study.REPORTS)[0], FIGURES / "growth.png")
    risk_by_year(study.read(study.REPORTS / risk.RISK), FIGURES / "risk_by_year.png")


if __name__ == "__main__":
    main()
