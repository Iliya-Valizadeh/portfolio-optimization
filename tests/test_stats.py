"""The measures and the bootstrap."""

import numpy as np
import pytest

from portfolio_optimization import stats
from portfolio_optimization.data import Array


def fake(days: int = 1000, k: int = 4, seed: int = 0) -> Array:
    rng = np.random.default_rng(seed)
    return np.asarray(
        0.0003 + 0.01 * (rng.standard_normal((days, 1)) + 0.5 * rng.standard_normal((days, k)))
    )


def test_measures_on_small_examples() -> None:
    assert stats.worst_drawdown(np.array([0.10, -0.50, 0.20])) == pytest.approx(50)
    assert stats.worst_drawdown(np.array([-0.20, 0.10])) == pytest.approx(20)
    assert stats.worst_drawdown(np.array([0.01, 0.02])) == 0
    assert stats.yearly_return(np.full(252, 1.1 ** (1 / 252) - 1)) == pytest.approx(10)
    x = np.array([0.01, -0.01, 0.02, 0.0])
    assert stats.sharpe(x) == pytest.approx(0.005 / np.sqrt(1.25e-4) * np.sqrt(252))
    assert stats.volatility(x) == pytest.approx(100 * np.sqrt(1.25e-4 * 252))


def test_change_is_the_difference_of_two_sharpe_ratios() -> None:
    x = fake()
    c = stats.compare(x, block=21, resamples=200)
    want = [stats.sharpe(x[:, i]) - stats.sharpe(x[:, 0]) for i in range(1, 4)]
    np.testing.assert_allclose(c.change, want)


def test_error_matches_the_textbook_formula_for_independent_days() -> None:
    """With blocks of one day and normal returns it must agree with Memmel's (2003) formula."""
    rng = np.random.default_rng(3)
    x = rng.multivariate_normal([0.05, 0.02], [[1, 0.6], [0.6, 1]], 200_000)
    s, r = x.mean(axis=0) / x.std(axis=0), 0.6
    v = 2 - 2 * r + 0.5 * (s[0] ** 2 + s[1] ** 2 - 2 * s[0] * s[1] * r**2)
    c = stats.compare(x, block=1, resamples=2)
    assert c.error[0] == pytest.approx(np.sqrt(v / 200_000 * 252), rel=0.01)


def test_bootstrap_matches_a_slow_version() -> None:
    """Redraw whole days one history at a time and work out each step the long way."""
    x = fake(days=300, k=3)
    block, resamples = 20, 50
    c = stats.compare(x, block=block, resamples=resamples, seed=9)
    starts = np.random.default_rng(9).integers(0, 300, (resamples, 15))
    base = np.array([stats.sharpe(x[:, i]) - stats.sharpe(x[:, 0]) for i in (1, 2)])
    largest = []
    for row in starts:
        y = x[(row[:, None] + np.arange(block)) % 300]
        flat = y.reshape(-1, 3)
        t = []
        for i in (1, 2):
            pull = []
            for col, sign in ((i, 1), (0, -1)):
                m, v = flat[:, col].mean(), flat[:, col].var()
                g = (v + m**2, -m / 2)
                d = g[0] * (y[:, :, col].mean(1) - m)
                d = d + g[1] * ((y[:, :, col] ** 2).mean(1) - (flat[:, col] ** 2).mean())
                pull.append(sign * d / v**1.5)
            error = np.sqrt(((pull[0] + pull[1]) ** 2).mean() / 15 * 252)
            change = stats.sharpe(flat[:, i]) - stats.sharpe(flat[:, 0])
            t.append(abs(change - base[i - 1]) / error)
        largest.append(max(t))
    assert c.critical == pytest.approx(np.quantile(largest, 0.95), rel=1e-9)


def test_testing_more_rules_widens_the_intervals() -> None:
    x = fake(k=6)
    one = stats.compare(x[:, :2], block=21, resamples=2000)
    five = stats.compare(x, block=21, resamples=2000)
    assert five.critical > one.critical
    assert five.high[0] - five.low[0] > one.high[0] - one.low[0]
    assert five.p[0] >= one.p[0]


def test_a_real_gain_is_found_and_no_gain_is_not() -> None:
    x = fake(days=4000)
    x = x - x.mean(axis=0)
    x[:, 1] += 0.0015
    c = stats.compare(x, resamples=1000)
    assert c.low[0] > 0
    assert (c.low[1:] < 0).all() and (c.high[1:] > 0).all()


def test_ranges_hold_the_value_they_describe() -> None:
    x = fake()
    d = stats.describe(x[:, 1], x[:, 1], x[:, 0], block=21, resamples=300)
    for name in ("yearly_return", "volatility", "sharpe", "worst_drawdown", "volatility_change"):
        value = d["sharpe"] if name == "sharpe" else d[f"{name}_pct"]
        span = d[f"{name}_range"]
        assert isinstance(span, list) and isinstance(value, float)
        assert span[0] < value < span[1]
    low, high = stats.turnover_range(np.array([0.1, 0.2, 0.3, 0.2] * 20))
    assert low < 1200 * 0.2 < high
