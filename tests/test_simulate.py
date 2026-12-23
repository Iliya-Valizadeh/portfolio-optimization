"""The bookkeeping: costs, drift, trading days, and one example worked out by hand."""

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import demo, simulate
from portfolio_optimization.data import Panel


def test_the_example_worked_out_by_hand() -> None:
    """docs/worked_example.md has the same numbers in words: $1,000, two industries, cost of 1%."""
    returns = np.array([[0.0, 0.0], [0.10, -0.10], [0.0, 0.0], [0.02, 0.04]])
    half = np.array([0.5, 0.5])
    gross, traded = simulate.hold(returns, np.zeros(4), {0: half, 2: half})
    np.testing.assert_allclose(traded, [1.0, 0.0, 0.10, 0.0], atol=1e-12)
    path = simulate.Path(pd.bdate_range("2020-01-01", periods=4), gross, traded, np.zeros(4), half)
    value = 1000 * np.cumprod(1 + path.net(100))
    np.testing.assert_allclose(value, [990.0, 990.0, 989.01, 1018.6803], atol=1e-9)


def test_cash_earns_the_bill_return() -> None:
    gross, _ = simulate.hold(np.zeros((3, 2)), np.full(3, 0.001), {0: np.array([0.25, 0.25])})
    np.testing.assert_allclose(gross, [0.001, 0.0005, 0.0005], rtol=1e-2)


@pytest.mark.parametrize("rule", demo.SETTINGS)
def test_costs_are_charged(panel: Panel, rule: str) -> None:
    start, end = str(panel.dates[300].date()), str(panel.dates[-1].date())
    path = simulate.run(panel, rule, demo.SETTINGS[rule], start, end)
    np.testing.assert_array_equal(path.net(0), path.gross)
    paid = np.log1p(path.gross).sum() - np.log1p(path.net(50)).sum()
    assert paid == pytest.approx(-np.log1p(-0.005 * path.traded).sum())
    assert paid > 0.005 * path.traded[np.flatnonzero(path.traded)[0]] > 0
    quiet = path.traded == 0
    np.testing.assert_array_equal(path.net(50)[quiet], path.gross[quiet])


def test_it_trades_one_day_after_it_decides(panel: Panel) -> None:
    start, end = str(panel.dates[300].date()), str(panel.dates[-1].date())
    path = simulate.run(panel, "momentum", demo.SETTINGS["momentum"], start, end)
    days = path.dates[path.traded > 0]
    assert len(days) > 10
    for day in days:
        row = panel.dates.get_loc(day)
        assert isinstance(row, int)
        assert panel.dates[row - 1].month != day.month


def test_a_later_shock_leaves_earlier_results_alone(panel: Panel) -> None:
    start, end = str(panel.dates[300].date()), str(panel.dates[-1].date())
    changed = Panel(panel.dates, panel.names, panel.returns.copy(), panel.cash.copy(), panel.market)
    changed.returns[500:] = -changed.returns[500:]
    for rule, setting in demo.SETTINGS.items():
        a = simulate.run(panel, rule, setting, start, end)
        b = simulate.run(changed, rule, setting, start, end)
        np.testing.assert_array_equal(a.gross[:200], b.gross[:200])
        np.testing.assert_array_equal(a.traded[:200], b.traded[:200])
        assert not np.allclose(a.gross[200:], b.gross[200:])


def test_month_ends_leave_out_a_month_that_may_not_be_over() -> None:
    dates = pd.bdate_range("2020-01-01", "2020-03-10")
    ends = dates[simulate.month_ends(dates)]
    assert [str(d.date()) for d in ends] == ["2020-01-31", "2020-02-28"]
