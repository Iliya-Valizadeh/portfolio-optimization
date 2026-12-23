"""Prices that are late, missing or not believable must stop the run."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import fund_data
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import PriceError
from tests.conftest import fake_prices

DAYS = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-06"])


def two(a: list[float], b: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"A": a, "B": b}, index=DAYS)


def test_good_prices_pass() -> None:
    fund_data.check(two([10, 11, 10], [5, 5, 5]))


def test_a_gap_names_the_fund_and_the_day() -> None:
    with pytest.raises(PriceError, match="no price for B on 2020-01-03"):
        fund_data.check(two([10, 11, 10], [5, np.nan, 5]))


def test_a_move_too_big_to_believe_stops() -> None:
    with pytest.raises(PriceError, match="A moved 50% on 2020-01-06"):
        fund_data.check(two([10, 10, 15], [5, 5, 5]))


def test_a_zero_price_and_a_repeated_day_stop() -> None:
    with pytest.raises(PriceError, match="zero"):
        fund_data.check(two([10, 0, 10], [5, 5, 5]))
    doubled = two([10, 11, 10], [5, 5, 5]).set_axis(DAYS[[0, 0, 1]])
    with pytest.raises(PriceError, match="repeated"):
        fund_data.check(doubled)


def test_cash_uses_the_rate_of_the_day_before() -> None:
    # At a 3.6% discount a 91-day bill costs 100 - 3.6 * 91 / 360 = 99.09.
    rate = pd.Series([3.6, 50.0, 50.0], index=DAYS)
    cash = fund_data.cash_returns(rate, DAYS[:2])
    np.testing.assert_allclose(cash, [0, (100 / 99.09) ** (1 / 91) - 1], rtol=1e-12)
    # From Friday to Monday it earns three days.
    weekend = fund_data.cash_returns(rate[:2], DAYS)[2]
    assert weekend == pytest.approx((1 / (1 - 0.5 * 91 / 360)) ** (3 / 91) - 1)


def test_an_old_bill_rate_is_not_carried_for_long() -> None:
    days = pd.bdate_range("2020-01-01", periods=8)
    with pytest.raises(PriceError, match="no Treasury bill rate near 2020-01-07"):
        fund_data.cash_returns(pd.Series([2.0], index=days[:1]), days)


def test_the_panel_never_holds_a_day_after_its_end() -> None:
    prices = fake_prices("2015-06-01", 100)
    end = str(prices.index[59].date())
    short = fund_data.panel(prices, fs.TEST_FUNDS, fs.TEST_MIX, "2015-06-01", end)
    assert len(short.dates) == 60 and short.dates[-1] == prices.index[59]
    assert short.mix.sum() == 1 and short.classes[-1] == ""
    np.testing.assert_allclose(
        short.returns[5, 0], prices["XLB"].iloc[5] / prices["XLB"].iloc[4] - 1
    )


def test_the_number_of_funds_is_the_one_in_the_docs() -> None:
    assert len(fs.TEST_FUNDS) == 16
    groups = (fs.TEST_FUNDS, fs.TEST_MIX, fs.PRACTICE_FUNDS, fs.PRACTICE_MIX)
    assert len({name for g in groups for name in g}) == 35


def test_download_asks_for_every_fund_once(tmp_path: Path) -> None:
    asked = []

    def fetch(tickers: object, start: str, end: str) -> pd.DataFrame:
        asked.append((list(tickers), start, end))  # type: ignore[call-overload]
        return fake_prices("2015-06-01", 5)

    fund_data.download(tmp_path, fetch)
    fund_data.download(tmp_path, fetch)
    assert len(asked) == 1
    names, _, end = asked[0]
    assert len(names) == len(set(names)) == 36 and end == "2026-12-01"
    assert fund_data.load(tmp_path).shape == (5, 36)
    assert len(fund_data.sha256(tmp_path)) == 64
