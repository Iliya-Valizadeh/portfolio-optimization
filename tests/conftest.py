import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import fund_data
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.data import Panel
from portfolio_optimization.demo import fake_panel
from portfolio_optimization.fund_data import FundPanel


@pytest.fixture(scope="session")
def panel() -> Panel:
    return fake_panel(n=8, days=700)


def fake_prices(start: str, days: int, seed: int = 3) -> pd.DataFrame:
    """Made-up prices for every fund and a bill rate, with four classes that move apart."""
    rng = np.random.default_rng(seed)
    groups = [*fs.CLASSES, ""]
    common = dict(zip(groups, rng.normal(0.0003, 0.008, (len(groups), days)), strict=True))
    funds = fs.TEST_FUNDS | fs.PRACTICE_FUNDS
    kinds = funds | dict.fromkeys([*fs.TEST_MIX, *fs.PRACTICE_MIX], "")
    moves = {n: common[k] + rng.normal(0, 0.005, days) for n, k in kinds.items()}
    index = pd.bdate_range(start, periods=days)
    prices = 100 * (1 + pd.DataFrame(moves, index=index)).cumprod()
    return prices.assign(**{fs.BILL: 3 + 0.5 * np.sin(np.arange(days) / 60)})


@pytest.fixture(scope="session")
def funds() -> FundPanel:
    prices = fake_prices("2015-06-01", 600)
    return fund_data.panel(prices, fs.TEST_FUNDS, fs.TEST_MIX, "2015-06-01", "2020-12-31")
