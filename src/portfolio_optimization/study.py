"""The three steps of the study: practice, check the method, and score the test years once."""

from __future__ import annotations

import argparse
import json
import subprocess
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import data, rules, settings, simulate, stats

Array = NDArray[np.float64]

RAW = Path("data/raw")
REPORTS = Path("reports")
PRACTICE = "practice.json"
LOCKED = "locked_settings.json"
METHOD = "method_check.json"
RESULTS = "test.json"
DAILY = "test_daily.csv"
TRADED = "test_traded.csv"
MIX = "test_average_mix.csv"
PLAYED = [rules.BENCHMARK, *rules.CHALLENGERS]
EVERY = [*PLAYED, *rules.SIDE_TESTS]


def write(path: Path, content: Any) -> None:
    def tidy(v: Any) -> Any:
        if isinstance(v, dict):
            return {str(k): tidy(x) for k, x in v.items()}
        if isinstance(v, list | tuple):
            return [tidy(x) for x in v]
        return round(float(v), 6) if isinstance(v, float | np.floating) else v

    path.write_text(json.dumps(tidy(content), indent=1) + "\n", encoding="utf-8", newline="\n")


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def practice(panel: data.Panel) -> tuple[dict[str, Any], dict[str, dict[str, int]]]:
    """Score every setting on the practice years and pick the best one for each rule."""
    scores: dict[str, Any] = {}
    locked: dict[str, dict[str, int]] = {}
    for rule in EVERY:
        rows = []
        for setting in rules.choices(rule):
            path = simulate.run(panel, rule, setting, *settings.PRACTICE)
            rows.append(
                {
                    "setting": setting,
                    "sharpe": stats.sharpe(path.excess(settings.MAIN_COST)),
                    "volatility_pct": stats.volatility(path.excess(settings.MAIN_COST)),
                    "turnover_pct": yearly_turnover(path.traded),
                }
            )
        best = max(rows, key=lambda r: float(r["sharpe"]))  # type: ignore[arg-type]
        scores[rule] = {"tried": rows, "best": best}
        locked[rule] = dict(best["setting"])  # type: ignore[call-overload]
    tried = sum(len(scores[r]["tried"]) for r in rules.CHALLENGERS)
    return {"years": settings.PRACTICE, "settings_tried": tried, "rules": scores}, locked


def yearly_turnover(traded: Array) -> float:
    """Percent of the portfolio traded in a year, leaving out the first purchase."""
    later = traded.copy()
    later[np.flatnonzero(traded)[0]] = 0
    return float(100 * later.mean() * settings.DAYS_A_YEAR)


def table(paths: dict[str, simulate.Path], cost: float) -> Array:
    """Daily returns above cash after costs. The equal split is the first column."""
    return np.column_stack([p.excess(cost) for p in paths.values()])


def trading_days(start: str, end: str) -> int:
    """About how many trading days lie between two dates, without opening the data."""
    return round(len(pd.bdate_range(start, end)) * settings.DAYS_A_YEAR / 260.9)


def check_method(
    excess: Array,
    days: int,
    histories: int = 400,
    resamples: int = 400,
    steps: tuple[float, ...] = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6),
    names: Sequence[str] = tuple(rules.CHALLENGERS),
) -> dict[str, Any]:
    """How often does the test name a winner when there is none, and how big a gain does it find?

    Histories as long as the test are redrawn from the practice years in blocks of 126 days. That
    is twice the block the test uses, so the test does not get to see its own assumption. Each
    rule's average is moved so that its true Sharpe ratio is a set step above the equal split's.
    """
    base = stats.sharpe(excess[:, 0])
    unit = excess.std(axis=0)
    level = excess - excess.mean(axis=0)
    rng = np.random.default_rng(settings.SEED)
    block = 126
    starts = rng.integers(0, len(level), (histories, -(-days // block), 1))

    def score(step: float) -> tuple[NDArray[np.bool_], NDArray[np.bool_]]:
        """For one true gain: in which histories is each rule above, and below, the equal split?"""
        target = np.full(excess.shape[1], base + step)
        target[0] = base
        drift = target * unit / np.sqrt(settings.DAYS_A_YEAR)
        above, below = [], []
        for h in range(histories):
            i = ((starts[h] + np.arange(block)) % len(level)).ravel()[:days]
            c = stats.compare(level[i] + drift, resamples=resamples, seed=h)
            above.append(c.low > 0)
            below.append(c.high < 0)
        return np.array(above), np.array(below)

    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(score, steps))
    share = np.array([above.mean(axis=0) for above, _ in found])
    above, below = found[0]
    any_wrong = (above | below).any(axis=1).mean()
    any_false_winner = above.any(axis=1).mean()
    needed = [
        float(np.interp(0.8, share[:, k], steps)) if share[-1, k] >= 0.8 else None
        for k in range(share.shape[1])
    ]
    return {
        "histories": histories,
        "days_each": days,
        "block": block,
        "any_interval_wrong_pct": 100 * any_wrong,
        "any_false_winner_pct": 100 * any_false_winner,
        "false_winner_pct": dict(zip(names, 100 * above.mean(axis=0), strict=True)),
        "false_loser_pct": dict(zip(names, 100 * below.mean(axis=0), strict=True)),
        "found_pct_by_true_gain": {
            f"{s:.1f}": dict(zip(names, (100 * share[j]).tolist(), strict=True))
            for j, s in enumerate(steps)
        },
        "gain_found_80_pct_of_the_time": dict(zip(names, needed, strict=True)),
    }


def break_even(path: simulate.Path, equal: simulate.Path, top: float = 500.0) -> float | None:
    """The cost in basis points at which a rule's lead in Sharpe ratio is gone.

    None means that it has no lead at zero cost, or still leads at `top`.
    """

    def lead(cost: float) -> float:
        return stats.sharpe(path.excess(cost)) - stats.sharpe(equal.excess(cost))

    if lead(0) <= 0 or lead(top) > 0:
        return None
    low, high = 0.0, top
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if lead(mid) > 0 else (low, mid)
    return low


def comparison(paths: dict[str, simulate.Path], cost: float, block: int) -> dict[str, Any]:
    """The five challengers against the equal split, tested together."""
    c = stats.compare(table({r: paths[r] for r in PLAYED}, cost), block=block)
    out = {}
    for i, rule in enumerate(rules.CHALLENGERS):
        verdict = "beats" if c.low[i] > 0 else "loses to" if c.high[i] < 0 else "can't tell"
        out[rule] = {
            "change_in_sharpe": float(c.change[i]),
            "low": float(c.low[i]),
            "high": float(c.high[i]),
            "p": float(c.p[i]),
            "verdict": verdict,
        }
    return out


def summarize(paths: dict[str, simulate.Path], market: Array) -> dict[str, Any]:
    """Every number of the test, from the daily results alone."""
    main = settings.MAIN_COST
    equal = paths[rules.BENCHMARK]
    dates = equal.dates
    benchmark = equal.excess(main)
    each: dict[str, Any] = {}
    for rule, p in paths.items():
        months = p.traded[np.flatnonzero(p.traded)[1:]]
        each[rule] = stats.describe(p.net(main), p.excess(main), benchmark) | {
            "turnover_pct": yearly_turnover(p.traded),
            "turnover_range": stats.turnover_range(months),
            "break_even_cost_bp": None if rule == rules.BENCHMARK else break_even(p, equal),
            "value_of_1000": float(1000 * np.prod(1 + p.net(main))),
        }
    middle = pd.Timestamp("2018-05-31")
    spring = pd.Timestamp("2020-02-20"), pd.Timestamp("2020-04-30")
    calm = np.asarray((dates < spring[0]) | (dates > spring[1]))
    halves = {"2010 to May 2018": dates <= middle, "June 2018 to 2026": dates > middle}

    def sharpes(mask: Array | NDArray[np.bool_]) -> dict[str, float]:
        return {r: stats.sharpe(paths[r].excess(main)[np.asarray(mask)]) for r in paths}

    years = sorted(set(dates.year))
    side = {
        r: stats.sharpe(paths[r].excess(main)) - stats.sharpe(benchmark) for r in rules.SIDE_TESTS
    }
    return {
        "years": settings.TEST,
        "days": len(dates),
        "months": int((equal.traded > 0).sum()),
        "main_cost_bp": main,
        "main_test": comparison(paths, main, settings.BLOCK),
        "rules": each,
        "market": {
            "sharpe": stats.sharpe(market - equal.cash),
            "volatility_pct": stats.volatility(market - equal.cash),
            "yearly_return_pct": stats.yearly_return(market),
            "worst_drawdown_pct": stats.worst_drawdown(market),
        },
        "cash_yearly_return_pct": stats.yearly_return(equal.cash),
        "other_costs": {str(c): comparison(paths, c, settings.BLOCK) for c in settings.COSTS},
        "other_blocks": {str(b): comparison(paths, main, b) for b in settings.OTHER_BLOCKS},
        "side_tests_change_in_sharpe": side,
        "halves_sharpe": {k: sharpes(v) for k, v in halves.items()},
        "without_spring_2020_sharpe": sharpes(calm),
        "yearly_return_by_year_pct": {
            str(y): {
                r: float(100 * (np.prod(1 + paths[r].net(main)[dates.year == y]) - 1))
                for r in paths
            }
            for y in years
        },
    }


def save_paths(folder: Path, paths: dict[str, simulate.Path], market: Array) -> None:
    """Daily results before costs and the traded shares. Every number follows from them."""
    dates = pd.Index(paths[rules.BENCHMARK].dates.strftime("%Y-%m-%d"), name="date")
    daily = {r: p.gross for r, p in paths.items()}
    daily |= {"cash": paths[rules.BENCHMARK].cash, "market": market}
    frame = pd.DataFrame(daily, index=dates)
    frame.to_csv(folder / DAILY, float_format="%.9f", lineterminator="\n")
    traded = pd.DataFrame({r: p.traded for r, p in paths.items()}, index=dates)
    traded = traded[(traded > 0).any(axis=1)]
    traded.to_csv(folder / TRADED, float_format="%.9f", lineterminator="\n")


def load_paths(folder: Path) -> tuple[dict[str, simulate.Path], Array]:
    daily = pd.read_csv(folder / DAILY, index_col=0, parse_dates=True)
    traded = pd.read_csv(folder / TRADED, index_col=0, parse_dates=True)
    traded = traded.reindex(daily.index).fillna(0.0)
    dates = pd.DatetimeIndex(daily.index)
    cash = daily["cash"].to_numpy(float)
    paths = {
        r: simulate.Path(
            dates, daily[r].to_numpy(float), traded[r].to_numpy(float), cash, np.empty((0, 0))
        )
        for r in EVERY
    }
    return paths, daily["market"].to_numpy(float)


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], capture_output=True, text=True, check=True)
    return done.stdout.strip()


def guard(folder: Path) -> str:
    """Refuse a second run, and refuse code or settings that are not committed yet."""
    if (folder / RESULTS).exists() or (folder / DAILY).exists():
        raise SystemExit("The test years were already scored. They are scored once.")
    watched = ["src", (folder / LOCKED).as_posix()]
    if not git("ls-files", watched[1]) or git("status", "--porcelain", "--", *watched):
        raise SystemExit("Commit the code and the locked settings before the test.")
    return git("rev-parse", "HEAD")


def step_practice(folder: Path) -> None:
    panel = data.load(RAW, settings.PRACTICE[1])
    scores, locked = practice(panel)
    write(folder / PRACTICE, scores)
    write(folder / LOCKED, locked)
    for rule, s in scores["rules"].items():
        print(f"{rules.NAMES[rule]:34s}{s['best']['sharpe']:6.3f}  {s['best']['setting']}")


def step_method(folder: Path) -> None:
    panel = data.load(RAW, settings.PRACTICE[1])
    locked = read(folder / LOCKED)
    paths = {r: simulate.run(panel, r, locked[r], *settings.PRACTICE) for r in PLAYED}
    days = trading_days(*settings.TEST)
    excess = table(paths, settings.MAIN_COST)
    # The same check on made-up normal days with the same risks. It shows if the code is right.
    rng = np.random.default_rng(settings.SEED)
    normal = rng.multivariate_normal(excess.mean(axis=0), np.cov(excess.T), len(excess))
    with ThreadPoolExecutor(2) as pool:
        practice_days = pool.submit(check_method, excess, days)
        normal_days = pool.submit(check_method, normal, days, steps=(0.0, 0.6))
    simple = normal_days.result()
    kept = ["any_interval_wrong_pct", "any_false_winner_pct"]
    result = practice_days.result() | {"on_normal_days": {k: simple[k] for k in kept}}
    write(folder / METHOD, result)


def step_test(folder: Path) -> None:
    commit = guard(folder)
    locked = read(folder / LOCKED)
    panel = data.load(RAW, settings.TEST[1])
    paths = {r: simulate.run(panel, r, locked[r], *settings.TEST) for r in EVERY}
    market = panel.market[-len(paths[rules.BENCHMARK].dates) :]
    save_paths(folder, paths, market)
    mix = pd.DataFrame({r: p.targets.mean(axis=0) for r, p in paths.items()}, index=panel.names)
    mix.index.name = "industry"
    mix.to_csv(folder / MIX, float_format="%.6f", lineterminator="\n")
    held = {
        r: {
            "industries_held": float((np.abs(p.targets) > 1e-6).sum(axis=1).mean()),
            "biggest_holding_pct": float(100 * p.targets.max(axis=1).mean()),
            "money_in_industries_pct": float(100 * p.targets.sum(axis=1).mean()),
        }
        for r, p in paths.items()
    }
    about = {"settings_commit": commit, "raw_files": data.hashes(RAW), "holdings": held}
    paths, market = load_paths(folder)
    write(folder / RESULTS, about | summarize(paths, market))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["download", "practice", "method", "test"])
    step = parser.parse_args(argv).step
    REPORTS.mkdir(exist_ok=True)
    if step == "download":
        data.download(RAW)
    else:
        {"practice": step_practice, "method": step_method, "test": step_test}[step](REPORTS)


if __name__ == "__main__":
    main()
