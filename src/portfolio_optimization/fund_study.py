"""The second study: practice, check the method, and score the test years once."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import fund_data, fund_rules, stats, study
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import FundPanel
from portfolio_optimization.fund_rules import BENCHMARK, COST_AWARE, MAIN, OTHERS, PLAYED
from portfolio_optimization.simulate import Path as Result

Array = NDArray[np.float64]
Results = dict[str, dict[int, Result]]  # one result for each rule and cost

RAW = Path("data/raw")
REPORTS = Path("reports/funds")
YARDSTICK = "same_risk.json"
WEIGHTS = "test_trend_weights.csv"
EVERY = [*PLAYED, *fund_rules.SIDE_TESTS]
HALF = pd.Timestamp("2018-05-31")


def last_days(dates: pd.DatetimeIndex) -> NDArray[np.int64]:
    """The row of each month's last trading day. The final row counts only if a month follows."""
    month = np.asarray(dates.year * 12 + dates.month)
    return np.flatnonzero(month[1:] != month[:-1]).astype(np.int64)


def grow(w: Array, returns: Array, cash: float) -> tuple[float, Array]:
    """One day of the portfolio: its return, and the weights that prices leave behind."""
    grown = w * (1 + returns)
    total = float(grown.sum() + (1 - w.sum()) * (1 + cash))
    return total - 1, grown / total


def follow(
    panel: FundPanel, rule: str, setting: fund_rules.Setting, start: str, end: str, cost: int
) -> Result:
    """Run one rule. It decides one day before each month's last close and trades at that close.

    The first row is the last trading day before `start`. It holds only the first purchase.
    """
    after, before = pd.Timestamp(start), pd.Timestamp(end)
    ends = [int(t) for t in last_days(panel.dates)]
    trades = {t for t in ends if after <= panel.dates[t + 1] <= before}
    first = min(trades)
    last = int(np.flatnonzero(panel.dates <= before)[-1])
    days = last - first + 1
    gross, traded, targets = np.zeros(days), np.zeros(days), []
    w = np.zeros(len(panel.names))
    plan = fund_rules.weights(rule, setting, panel, first - 1, None, cost)
    for i in range(days):
        d = first + i
        if i > 0:
            gross[i], w = grow(w, panel.returns[d], float(panel.cash[d]))
        if d in trades:
            traded[i] = np.abs(plan - w).sum()
            w = plan
            targets.append(plan)
        if d + 1 in trades:
            plan = fund_rules.weights(rule, setting, panel, d, w, cost)
    cash = panel.cash[first : last + 1].copy()
    cash[0] = 0.0
    return Result(panel.dates[first : last + 1], gross, traded, cash, np.array(targets))


def practice(panel: FundPanel) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """Score every setting on the practice years and pick the best one for each rule."""
    scores: dict[str, Any] = {}
    locked: dict[str, dict[str, Any]] = {}
    for rule in PLAYED:
        rows: list[dict[str, Any]] = []
        for setting in fund_rules.choices(rule):
            r = follow(panel, rule, setting, *fs.PRACTICE, fs.MAIN_COST)
            excess = r.excess(fs.MAIN_COST)
            rows.append(
                {
                    "setting": setting,
                    "sharpe": stats.sharpe(excess),
                    "volatility_pct": stats.volatility(excess),
                    "turnover_pct": study.yearly_turnover(r.traded),
                }
            )
        best = max(rows, key=lambda x: float(x["sharpe"]))
        scores[rule] = {"tried": rows, "best": best}
        locked[rule] = dict(best["setting"])
    tried = sum(len(s["tried"]) for s in scores.values())
    return {"years": fs.PRACTICE, "settings_tried": tried, "rules": scores}, locked


def setting_of(rule: str, locked: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """The side tests use the trend rule's settings."""
    return locked[MAIN if rule in fund_rules.SIDE_TESTS else rule]


def run_all(panel: FundPanel, locked: dict[str, dict[str, Any]], years: tuple[str, str]) -> Results:
    """Every rule at every cost. Most rules take the same path at each cost."""
    out: Results = {}
    for rule in EVERY:
        setting = setting_of(rule, locked)
        if rule in COST_AWARE:
            out[rule] = {c: follow(panel, rule, setting, *years, c) for c in fs.COSTS}
        else:
            same = follow(panel, rule, setting, *years, fs.MAIN_COST)
            out[rule] = {c: same for c in fs.COSTS}
    return out


def compare(results: Results, names: list[str], cost: int, block: int, base: str) -> dict[str, Any]:
    """Each named rule against `base`, tested together."""
    columns = [results[r][cost].excess(cost) for r in [base, *names]]
    c = stats.compare(np.column_stack(columns), block=block)
    return {
        rule: {
            "change_in_sharpe": float(c.change[i]),
            "low": float(c.low[i]),
            "high": float(c.high[i]),
            "p": float(c.p[i]),
            "verdict": "beats" if c.low[i] > 0 else "loses to" if c.high[i] < 0 else "can't tell",
        }
        for i, rule in enumerate(names)
    }


def same_risk_with_cash(results: Results) -> dict[str, float]:
    """60/40 with enough cash to have the trend rule's risk. Added after the test, as a yardstick.

    It is not a new rule. It says what the lower risk of the trend rule costs.
    """
    main = fs.MAIN_COST
    mix, trend = results[BENCHMARK][main], results[MAIN][main]
    share = stats.volatility(trend.excess(main)) / stats.volatility(mix.excess(main))
    return {
        "share_in_60_40_pct": 100 * share,
        "yearly_return_pct": stats.yearly_return(share * mix.excess(main) + mix.cash),
        "trend_yearly_return_pct": stats.yearly_return(trend.net(main)),
    }


def monthly(p: Result, cost: float) -> pd.Series:
    """Return of each calendar month. A month pays for the trades that set it up."""
    after_cost = (1 + p.gross[1:]) * (1 - cost / 1e4 * p.traded[:-1])
    return pd.Series(after_cost).groupby(p.dates[1:].to_period("M").to_numpy()).prod() - 1


def summarize(results: Results) -> dict[str, Any]:
    """Every number of the test, from the daily results alone."""
    main = fs.MAIN_COST
    now = {r: results[r][main] for r in EVERY}
    dates = now[BENCHMARK].dates
    net = {r: p.net(main) for r, p in now.items()}
    excess = {r: p.excess(main) for r, p in now.items()}
    months = pd.DataFrame({r: monthly(now[r], main) for r in EVERY})
    worst = months.nsmallest(fs.WORST_MONTHS, BENCHMARK)
    each: dict[str, Any] = {}
    for rule, p in now.items():
        later = p.traded[np.flatnonzero(p.traded)[1:]]
        each[rule] = stats.describe(net[rule], excess[rule], excess[BENCHMARK]) | {
            "turnover_pct": study.yearly_turnover(p.traded),
            "turnover_range": stats.turnover_range(later),
            "value_of_1000": float(1000 * np.prod(1 + net[rule])),
            "average_in_worst_months_pct": float(100 * worst[rule].mean()),
            "months_ahead_of_benchmark": int((months[rule] > months[BENCHMARK]).sum()),
        }
    first, second = np.asarray(dates <= HALF), np.asarray(dates > HALF)

    def against(names: list[str], cost: int = main, block: int = fs.BLOCK) -> dict[str, Any]:
        return compare(results, names, cost, block, BENCHMARK)

    years = [y for y in sorted(set(dates.year)) if y >= int(fs.TEST[0][:4])]
    year = np.array([m.year for m in months.index])
    return {
        "years": fs.TEST,
        "days": len(dates) - 1,
        "months": len(months),
        "main_cost_bp": main,
        "main_test": against([MAIN]),
        "other_rules": against(OTHERS),
        "rules": each,
        "cash_yearly_return_pct": stats.yearly_return(now[BENCHMARK].cash),
        "main_test_at_other_costs": {str(c): against([MAIN], cost=c) for c in fs.COSTS},
        "other_rules_at_other_costs": {str(c): against(OTHERS, cost=c) for c in fs.COSTS},
        "main_test_with_other_blocks": {str(b): against([MAIN], block=b) for b in fs.OTHER_BLOCKS},
        # What the signal and the slow trading add: the trend rule against itself without them.
        "side_tests": {
            r: compare(results, [MAIN], main, fs.BLOCK, r)[MAIN] for r in fund_rules.SIDE_TESTS
        },
        "halves_sharpe": {
            "2010 to May 2018": {r: stats.sharpe(excess[r][first]) for r in EVERY},
            "June 2018 to 2026": {r: stats.sharpe(excess[r][second]) for r in EVERY},
        },
        "yearly_return_by_year_pct": {
            str(y): {
                r: float(100 * (np.prod(1 + months[r].to_numpy()[year == y]) - 1)) for r in EVERY
            }
            for y in years
        },
    }


def column(rule: str, cost: int) -> str:
    return f"{rule}_{cost}bp" if rule in COST_AWARE else rule


def save(folder: Path, results: Results) -> None:
    """Daily results before costs and the traded shares. Every number follows from them."""
    parts = {column(r, c): p for r, by_cost in results.items() for c, p in by_cost.items()}
    any_path = results[BENCHMARK][fs.MAIN_COST]
    index = pd.Index(any_path.dates.strftime("%Y-%m-%d"), name="date")
    daily = pd.DataFrame({k: p.gross for k, p in parts.items()} | {"cash": any_path.cash}, index)
    daily.to_csv(folder / study.DAILY, float_format="%.9f", lineterminator="\n")
    traded = pd.DataFrame({k: p.traded for k, p in parts.items()}, index)
    traded[(traded > 0).any(axis=1)].to_csv(
        folder / study.TRADED, float_format="%.9f", lineterminator="\n"
    )


def load(folder: Path) -> Results:
    daily = pd.read_csv(folder / study.DAILY, index_col=0, parse_dates=True)
    traded = pd.read_csv(folder / study.TRADED, index_col=0, parse_dates=True)
    traded = traded.reindex(daily.index).fillna(0.0)
    dates, cash = pd.DatetimeIndex(daily.index), daily["cash"].to_numpy(float)

    def one(name: str) -> Result:
        gross, moved = daily[name].to_numpy(float), traded[name].to_numpy(float)
        return Result(dates, gross, moved, cash, np.empty((0, 0)))

    return {r: {c: one(column(r, c)) for c in fs.COSTS} for r in EVERY}


def holdings(panel: FundPanel, results: Results) -> dict[str, Any]:
    """The average share of money in each class and in cash."""
    out = {}
    for rule in (r for r in EVERY if r != BENCHMARK):
        average = results[rule][fs.MAIN_COST].targets.mean(axis=0)
        by_class = {c: 0.0 for c in fs.CLASSES}
        for group, w in zip(panel.classes, average, strict=True):
            if group:  # the two funds of the 60/40 portfolio have no class of their own
                by_class[group] += float(100 * w)
        out[rule] = by_class | {"Cash": float(100 * (1 - average.sum()))}
    return out


def save_weights(folder: Path, panel: FundPanel, p: Result) -> None:
    """The weights the trend rule asked for at each trade."""
    index = pd.Index(p.dates[p.traded > 0].strftime("%Y-%m-%d"), name="traded_at_close_of")
    table = pd.DataFrame(p.targets, index, columns=panel.names).drop(columns=list(fs.TEST_MIX))
    table.to_csv(folder / WEIGHTS, float_format="%.6f", lineterminator="\n")


def step_practice(folder: Path) -> None:
    scores, locked = practice(fund_data.practice_panel(RAW))
    study.write(folder / study.PRACTICE, scores)
    study.write(folder / study.LOCKED, locked)
    for rule, s in scores["rules"].items():
        print(f"{fund_rules.NAMES[rule]:14s}{s['best']['sharpe']:6.3f}  {s['best']['setting']}")


def step_method(folder: Path) -> None:
    """How often is the main test wrong, and how big a gain can it find? Practice years only."""
    panel, locked = fund_data.practice_panel(RAW), study.read(folder / study.LOCKED)
    two = [follow(panel, r, locked[r], *fs.PRACTICE, fs.MAIN_COST) for r in (BENCHMARK, MAIN)]
    excess = np.column_stack([p.excess(fs.MAIN_COST) for p in two])
    found = study.check_method(excess, study.trading_days(*fs.TEST), names=[MAIN])
    study.write(folder / study.METHOD, found)


def step_test(folder: Path) -> None:
    commit = study.guard(folder)
    locked = study.read(folder / study.LOCKED)
    panel = fund_data.test_years_panel(RAW)
    results = run_all(panel, locked, fs.TEST)
    save(folder, results)
    save_weights(folder, panel, results[MAIN][fs.MAIN_COST])
    about = {
        "settings_commit": commit,
        "prices_sha256": fund_data.sha256(RAW),
        "average_holdings_pct": holdings(panel, results),
    }
    study.write(folder / study.RESULTS, about | summarize(load(folder)))


def step_yardstick(folder: Path) -> None:
    study.write(folder / YARDSTICK, same_risk_with_cash(load(folder)))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["download", "practice", "method", "test", "yardstick"])
    step = parser.parse_args(argv).step
    REPORTS.mkdir(parents=True, exist_ok=True)
    if step == "download":
        fund_data.download(RAW)
    else:
        steps = {
            "practice": step_practice,
            "method": step_method,
            "test": step_test,
            "yardstick": step_yardstick,
        }
        steps[step](REPORTS)


if __name__ == "__main__":
    main()
