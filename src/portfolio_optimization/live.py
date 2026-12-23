"""The live paper portfolio. It publishes next month's weights before the month and scores it after.

A month is published once, between the close of the second to last trading day of the month before
and noon of the last one, New York time. After that the month stays empty for good. Old lines are
never touched. A late, missing or strange price stops the run with a message.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import (
    covariance,
    fund_data,
    fund_plots,
    fund_rules,
    nyse,
    settings,
    study,
)
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import Fetcher, FundPanel, PriceError
from portfolio_optimization.fund_rules import BENCHMARK, MAIN, PLAYED
from portfolio_optimization.fund_study import REPORTS, grow

Array = NDArray[np.float64]

FOLDER = Path("reports/live")
WEIGHTS, SCORES, DAILY, PAGE = "weights.csv", "scores.csv", "daily_returns.csv", "README.md"
NEW_YORK = ZoneInfo("America/New_York")
FIRST_MONTH = pd.Period("2027-01", "M")
CLOSED_BY = 17  # New York hour at which the day's close is out
TOO_LATE = 12  # New York hour on the trading day. Some days the exchange closes at 13:00
HISTORY = 430  # calendar days of prices before a decision. The rules need 252 trading days
FUNDS = [*fs.TEST_FUNDS, *fs.TEST_MIX]
ABOUT = {
    "XLB": "US materials companies",
    "XLE": "US energy companies",
    "XLF": "US banks and insurers",
    "XLI": "US industrial companies",
    "XLK": "US technology companies",
    "XLP": "US everyday goods",
    "XLU": "US power and water",
    "XLV": "US health care",
    "XLY": "US shops, cars and travel",
    "VGK": "European stocks",
    "VPL": "Pacific stocks",
    "VWO": "Emerging market stocks",
    "IEF": "US government bonds, 7 to 10 years",
    "TLT": "US government bonds, 20 years and more",
    "GLD": "Gold",
    "DBC": "Commodities",
}


def month_to_publish(now: datetime) -> pd.Period | None:
    """The month whose weights may be published right now, if there is one."""
    here = now.astimezone(NEW_YORK)
    month = pd.Period(here.date(), "M")
    decide, trade = nyse.last_two(month)
    after_close = here.date() > decide.date() or here.hour >= CLOSED_BY
    before_trade = here.date() < trade.date() or here.hour < TOO_LATE
    open_now = decide.date() <= here.date() <= trade.date() and after_close and before_trade
    return month + 1 if open_now else None


def month_is_over(month: pd.Period, now: datetime) -> bool:
    """True from the day after the month's last trading day."""
    return now.astimezone(NEW_YORK).date() > nyse.last_two(month)[1].date()


def prices_for(fetch: Fetcher, start: pd.Timestamp, end: pd.Timestamp) -> FundPanel:
    """Checked returns up to `end`. Every trading day must be there."""
    after = end + pd.Timedelta(days=1)
    raw = fetch([*FUNDS, fs.BILL], str(start.date()), str(after.date()))
    panel = fund_data.panel(raw, fs.TEST_FUNDS, fs.TEST_MIX, str(start.date()), str(end.date()))
    missing = nyse.trading_days(start, end).difference(panel.dates)
    if len(missing):
        raise PriceError(f"no prices for {missing[-1].date()}")
    return panel


def read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame({"month": [], "rule": []})


def add(path: Path, rows: pd.DataFrame) -> None:
    """Add lines at the end of a file. The old lines are not read, changed or written again."""
    new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        rows.to_csv(f, index=False, header=new, float_format="%.6f", lineterminator="\n")


def weights_of(published: pd.DataFrame, month: pd.Period) -> dict[str, Array] | None:
    """The published weights of a month for each rule, or None if there are none."""
    rows = published[published["month"] == str(month)].set_index("rule")
    if rows.empty:
        return None
    return {r: rows.loc[r, FUNDS].to_numpy(float) for r in PLAYED}


def hold(w: Array, panel: FundPanel, start: pd.Timestamp, end: pd.Timestamp) -> tuple[Array, Array]:
    """Daily returns after the close of `start` up to `end`, and the weights at the end."""
    daily = []
    for d in np.flatnonzero((panel.dates > start) & (panel.dates <= end)):
        gross, w = grow(w, panel.returns[d], float(panel.cash[d]))
        daily.append(gross)
    return np.array(daily), w


def publish(folder: Path, month: pd.Period, now: datetime, fetch: Fetcher) -> None:
    """Write the weights of all five rules for `month`, from prices up to the decision day."""
    decide, trade = nyse.last_two(month - 1)
    panel = prices_for(fetch, decide - pd.Timedelta(days=HISTORY), decide)
    today = len(panel.dates) - 1
    cov = covariance.shrunk(panel.returns[-fs.TREND_RISK_DAYS :])[0]
    locked = study.read(REPORTS / study.LOCKED)
    before = weights_of(read(folder / WEIGHTS), month - 1)
    rows = []
    for rule in PLAYED:
        held = None
        if before is not None:
            held = hold(before[rule], panel, nyse.last_two(month - 2)[1], decide)[1]
        w = fund_rules.weights(rule, locked[rule], panel, today, held, fs.MAIN_COST)
        rows.append(
            {
                "month": str(month),
                "rule": rule,
                "published_at_utc": now.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "prices_through": str(decide.date()),
                "trades_at_close_of": str(trade.date()),
                "expected_risk_pct": 100 * np.sqrt(w @ cov @ w * settings.DAYS_A_YEAR),
                "cash": 1 - w.sum(),
            }
            | dict(zip(FUNDS, w, strict=True))
        )
    add(folder / WEIGHTS, pd.DataFrame(rows))
    print(f"published the weights for {month}")


def score(folder: Path, month: pd.Period, fetch: Fetcher) -> None:
    """Score one finished month after costs. The month pays for the trades that set it up."""
    published = read(folder / WEIGHTS)
    now, before = weights_of(published, month), weights_of(published, month - 1)
    assert now is not None
    bought, end = nyse.last_two(month - 1)[1], nyse.last_two(month)[1]
    earlier = nyse.last_two(month - 2)[1]
    panel = prices_for(fetch, earlier, end)
    rows, days = [], {}
    for rule in PLAYED:
        # Without weights for the month before, everything is bought from cash.
        held = (
            np.zeros(len(FUNDS))
            if before is None
            else hold(before[rule], panel, earlier, bought)[1]
        )
        traded = float(np.abs(now[rule] - held).sum())
        daily, _ = hold(now[rule], panel, bought, end)
        after_cost = (1 - fs.MAIN_COST / 1e4 * traded) * np.prod(1 + daily) - 1
        rows.append(
            {
                "month": str(month),
                "rule": rule,
                "traded_pct": 100 * traded,
                "return_before_cost_pct": 100 * (np.prod(1 + daily) - 1),
                "return_pct": 100 * after_cost,
            }
        )
        days[rule] = daily
    inside = (panel.dates > bought) & (panel.dates <= end)
    index = pd.Series(panel.dates[inside].strftime("%Y-%m-%d"), name="date")
    add(folder / DAILY, pd.DataFrame({"date": index} | days | {"cash": panel.cash[inside]}))
    add(folder / SCORES, pd.DataFrame(rows))
    print(f"scored {month}")


def scoreboard(folder: Path) -> list[dict[str, Any]]:
    """What each rule has done so far, from the published files alone."""
    weights, scores = read(folder / WEIGHTS), read(folder / SCORES)
    board = []
    for rule in PLAYED:
        mine = scores[scores["rule"] == rule]
        months = set(mine["month"])
        row: dict[str, Any] = {"rule": rule, "months": len(mine)}
        if months:
            excess = read(folder / DAILY)
            risk = (excess[rule] - excess["cash"]).std(ddof=0) * np.sqrt(settings.DAYS_A_YEAR)
            asked = weights[(weights["rule"] == rule) & weights["month"].isin(months)]
            row |= {
                "value_of_1000": float(1000 * np.prod(1 + mine["return_pct"] / 100)),
                "expected_risk_pct": float(np.sqrt((asked["expected_risk_pct"] ** 2).mean())),
                "actual_risk_pct": float(100 * risk),
            }
        board.append(row)
    return board


def name(month: pd.Period) -> str:
    return month.strftime("%B %Y")


def missed(published: pd.DataFrame, now: datetime) -> list[pd.Period]:
    """Months that have no weights and can't get them any more."""
    here = pd.Period(now.astimezone(NEW_YORK).date(), "M")
    due = pd.period_range(FIRST_MONTH, here, freq="M")
    return [m for m in due if str(m) not in set(published["month"])]


def page(folder: Path, now: datetime) -> str:
    """The page that people read. It holds no time of its own, so it changes only with the data."""
    published, scores = read(folder / WEIGHTS), read(folder / SCORES)
    out = [
        "# Live paper portfolio",
        "",
        "Before each month starts, this page says what five portfolios will hold. After the",
        "month it says how they did, with trading costs taken off. No money is in it.",
        "",
    ]
    scored = sorted(set(scores["month"]))
    if not scored:
        first = FIRST_MONTH if published.empty else pd.Period(published["month"].iloc[0], "M")
        out += [
            f"**First score in early {name(first + 1)}.** Until then there is no result here.",
            "",
        ]
    else:
        latest = scores[scores["month"] == scored[-1]].set_index("rule")["return_pct"]
        out += [
            f"**In {name(pd.Period(scored[-1], 'M'))} the trend portfolio returned "
            f"{latest[MAIN]:+.1f}% and 60/40 returned {latest[BENCHMARK]:+.1f}%, after costs.**",
            "",
            f"Months scored so far: {len(scored)}. That is too few to say which one is better.",
            "",
            "![What $1,000 became under each portfolio since the start](live.png)",
            "",
            "| Portfolio | $1,000 became | Expected risk a year | Actual risk a year |",
            "|---|---|---|---|",
        ]
        for row in scoreboard(folder):
            out.append(
                f"| {fund_rules.NAMES[row['rule']]} | ${row['value_of_1000']:,.0f} "
                f"| {row['expected_risk_pct']:.1f}% | {row['actual_risk_pct']:.1f}% |"
            )
        out += ["", "Risk is how much the return swings in a year, above cash (volatility).", ""]
    if published.empty:
        out += [f"The first weights will be for {name(FIRST_MONTH)}.", ""]
    else:
        rows = published[published["month"] == published["month"].iloc[-1]].set_index("rule")
        trend = rows.loc[MAIN]
        out += [
            f"## What the trend portfolio holds in {name(pd.Period(str(trend['month']), 'M'))}",
            "",
            f"Published on {str(trend['published_at_utc']).replace('T', ' at ').rstrip('Z')} UTC, "
            f"from prices up to {trend['prices_through']}. It trades at the close of "
            f"{trend['trades_at_close_of']}.",
            "",
            "| Fund | What it is | Share of the money |",
            "|---|---|---|",
        ]
        held = [(float(trend[f]), f) for f in ABOUT]
        for share, fund in sorted(held, reverse=True):
            if share >= 0.0005:
                out.append(f"| {fund} | {ABOUT[fund]} | {share:.1%} |")
        out += [f"| Cash | Treasury bills | {float(trend['cash']):.1%} |", ""]
    gaps = missed(published, now)
    if gaps:
        out += ["No weights were published in time for " + ", ".join(map(name, gaps)) + ".", ""]
    out += [
        "## How to check it",
        "",
        f"- [{WEIGHTS}]({WEIGHTS}) has the weights of all five portfolios and the time of writing."
        if not published.empty
        else "- The weights of all five portfolios will be in one file, with the time of writing.",
        "- GitHub shows when each line arrived. It has to be before the month starts.",
        "- Lines are added and never changed. A month that is missed stays empty.",
        "- The rules and their settings are in the [plan](../../docs/funds_plan.md). They don't",
        "  change because of a live result.",
        "",
        "A few months can't show which portfolio is better. They can show if the risk is near what",
        "was expected. This is a study project and not investment advice.",
        "",
    ]
    return "\n".join(out)


def update(folder: Path, now: datetime, fetch: Fetcher) -> list[str]:
    """One run: publish what is due, score what is finished, then rewrite the page.

    Publishing comes first because it has a deadline. It gives back the problems it met.
    """
    folder.mkdir(parents=True, exist_ok=True)
    published = sorted(set(read(folder / WEIGHTS)["month"]))
    problems = []
    due = month_to_publish(now)
    if due is None:
        print("no month can be published right now")
    elif str(due) in published:
        print(f"the weights for {due} are already published")
    elif due < FIRST_MONTH and folder == FOLDER:
        print(f"the live portfolio starts with {FIRST_MONTH}")
    else:
        try:
            publish(folder, due, now, fetch)
        except PriceError as problem:
            problems.append(f"no weights for {due}: {problem}")
    for text in published:
        month = pd.Period(text, "M")
        if text not in set(read(folder / SCORES)["month"]) and month_is_over(month, now):
            try:
                score(folder, month, fetch)
            except PriceError as problem:
                problems.append(f"no score for {month}: {problem}")
    if (folder / SCORES).exists():
        fund_plots.live(read(folder / SCORES), folder / "live.png")
    (folder / PAGE).write_text(page(folder, now), encoding="utf-8", newline="\n")
    return problems


def rehearse(folder: Path, today: datetime, fetch: Fetcher) -> list[str]:
    """Replay the last two finished months in another folder, at the times the job would run."""
    done = pd.Period(today.astimezone(NEW_YORK).date(), "M") - 1
    problems = []
    for month in (done - 1, done):
        decide = nyse.last_two(month - 1)[0]
        evening = datetime(decide.year, decide.month, decide.day, 18, 47, tzinfo=NEW_YORK)
        problems += update(folder, evening, fetch)
    after = nyse.last_two(done)[1] + pd.Timedelta(days=1)
    morning = datetime(after.year, after.month, after.day, 9, tzinfo=NEW_YORK)
    return problems + update(folder, morning, fetch)


def main(argv: list[str] | None = None, fetch: Fetcher = fund_data.fetch_yahoo) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="replay the last two finished months in a temporary folder and change nothing here",
    )
    args = parser.parse_args(argv)
    now = datetime.now(UTC)
    if args.dry_run:
        folder = Path(tempfile.mkdtemp(prefix="paper-portfolio-"))
        problems = rehearse(folder, now, fetch)
        print(f"\nDry run in {folder}. Nothing in {FOLDER} changed.\n")
        print((folder / PAGE).read_text(encoding="utf-8"))
    else:
        problems = update(FOLDER, now, fetch)
    if problems:
        sys.exit("Stopped: " + "\n".join(problems))


if __name__ == "__main__":
    main()
