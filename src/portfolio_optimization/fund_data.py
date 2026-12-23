"""Daily fund prices from Yahoo Finance, checked before anything uses them.

The prices are fetched when a step needs them and are never committed. Adjusted closes include
dividends and fund fees.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import fund_settings as fs

Array = NDArray[np.float64]
Fetcher = Callable[[Sequence[str], str, str], pd.DataFrame]

FILE = "fund_prices.csv"
FIRST_DAY = "1994-10-01"  # a year of look-back before practice, and a little more
TEST_FIRST_DAY = "2008-12-01"
AFTER_LAST_DAY = "2026-12-01"  # not included
# A larger move in one day stops the run until a person has looked at it.
BIGGEST_MOVE = 0.30
# The bond market has a few holidays of its own. The last bill rate is used on those days.
RATE_DAYS_CARRIED = 3


class PriceError(RuntimeError):
    """A price is late, missing or not believable."""


@dataclass(frozen=True)
class FundPanel:
    """One row per trading day and one column per fund. Returns are fractions."""

    dates: pd.DatetimeIndex
    names: list[str]
    classes: list[str]  # empty for the two funds that only 60/40 holds
    mix: Array  # the 60/40 weights over all columns
    returns: Array
    cash: Array
    memo: dict[tuple[int, int], Array] = field(default_factory=dict, compare=False)


def fetch_yahoo(tickers: Sequence[str], start: str, end: str) -> pd.DataFrame:
    """Adjusted closes, one column per ticker. `end` is not included."""
    import yfinance as yf  # imported here so the tests and the demo never need it

    columns = {}
    for ticker in tickers:
        raw = yf.Ticker(ticker).history(start=start, end=end, auto_adjust=False)
        if raw.empty:
            raise PriceError(f"Yahoo sent no prices for {ticker}")
        days = pd.DatetimeIndex(raw.index).tz_localize(None).normalize()
        columns[ticker] = pd.Series(raw["Adj Close"].to_numpy(float), index=days)
    return pd.DataFrame(columns).sort_index()


def check(prices: pd.DataFrame) -> None:
    """Stop on a gap, a repeated day, a price at or below zero, or a move too big to believe."""
    if prices.index.has_duplicates or not prices.index.is_monotonic_increasing:
        raise PriceError("the days are repeated or out of order")
    gaps = prices.isna()
    if gaps.to_numpy().any():
        day = prices.index[gaps.any(axis=1)][0]
        names = ", ".join(gaps.columns[gaps.loc[day]])
        raise PriceError(f"no price for {names} on {day.date()}")
    if (prices <= 0).to_numpy().any():
        raise PriceError("a price is zero or negative")
    moves = prices.pct_change().abs()
    if (moves > BIGGEST_MOVE).to_numpy().any():
        name = str(moves.max().idxmax())
        day = moves[name].idxmax()
        raise PriceError(
            f"{name} moved {moves.max().max():.0%} on {day:%Y-%m-%d}. Check it by hand"
        )


def cash_returns(rate: pd.Series, dates: pd.DatetimeIndex) -> Array:
    """Daily cash return from the 13-week bill rate of the day before, for each calendar day.

    The rate is quoted as a discount: a bill that pays 100 in 91 days costs 100 - rate * 91 / 360.
    """
    known = rate.reindex(rate.index.union(dates)).ffill(limit=RATE_DAYS_CARRIED).loc[dates]
    if known.isna().any():
        raise PriceError(f"no Treasury bill rate near {known.index[known.isna()][0].date()}")
    price = 1 - known.to_numpy(float) / 100 * 91 / 360
    days = np.diff(dates.to_numpy()).astype("timedelta64[D]").astype(float)
    return np.concatenate([[0.0], (1 / price[:-1]) ** (days / 91) - 1])


def panel(
    prices: pd.DataFrame, funds: Mapping[str, str], mix: Mapping[str, float], start: str, end: str
) -> FundPanel:
    """Returns between two dates. Later days are dropped before anything is computed."""
    prices = prices.loc[start:end]
    names = [*funds, *mix]
    table = prices[names].dropna(how="all")
    if table.empty:
        raise PriceError(f"no prices at all between {start} and {end}")
    check(table)
    dates = pd.DatetimeIndex(table.index)
    returns = table.pct_change().to_numpy(float).copy()
    returns[0] = 0.0
    return FundPanel(
        dates=dates,
        names=names,
        classes=[funds.get(n, "") for n in names],
        mix=np.array([mix.get(n, 0.0) for n in names]),
        returns=returns,
        cash=cash_returns(prices[fs.BILL].dropna(), dates),
    )


def download(folder: Path, fetch: Fetcher = fetch_yahoo) -> None:
    """Save every price the study needs, unless the file is there already."""
    if (folder / FILE).exists():
        return
    folder.mkdir(parents=True, exist_ok=True)
    groups = (fs.PRACTICE_FUNDS, fs.PRACTICE_MIX, fs.TEST_FUNDS, fs.TEST_MIX)
    tickers = [name for group in groups for name in group]
    fetch([*tickers, fs.BILL], FIRST_DAY, AFTER_LAST_DAY).to_csv(folder / FILE)


def sha256(folder: Path) -> str:
    return hashlib.sha256((folder / FILE).read_bytes()).hexdigest()


def load(folder: Path) -> pd.DataFrame:
    return pd.read_csv(folder / FILE, index_col=0, parse_dates=True)


def practice_panel(folder: Path) -> FundPanel:
    """The older funds, up to the last practice day. A year of look-back comes before it."""
    return panel(load(folder), fs.PRACTICE_FUNDS, fs.PRACTICE_MIX, FIRST_DAY, fs.PRACTICE[1])


def test_years_panel(folder: Path) -> FundPanel:
    """The funds that people buy today, up to the last test day."""
    return panel(load(folder), fs.TEST_FUNDS, fs.TEST_MIX, TEST_FIRST_DAY, fs.TEST[1])
