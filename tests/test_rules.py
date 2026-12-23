"""The weights: do they add up, are they the right answer, and can they see the future?"""

import numpy as np
import pytest

from portfolio_optimization import covariance, rules, simulate
from portfolio_optimization.data import Array, Panel

SETTINGS: dict[str, dict[str, int]] = {
    "equal": {},
    "minvar_plain": {"days": 250},
    "minvar_shrunk": {"days": 250},
    "risk_parity": {"days": 250},
    "vol_target": {"days": 21, "target": 12},
    "momentum": {"days": 126, "skip": 21, "hold": 3},
    "short_plain": {"days": 250},
    "short_shrunk": {"days": 250},
}

# The four assets in section 4.1 of Maillard, Roncalli and Teiletche (2010).
VOLS = np.array([0.1, 0.2, 0.3, 0.4])
CORR = np.array([[1, 0.8, 0, 0], [0.8, 1, 0, 0], [0, 0, 1, -0.5], [0, 0, -0.5, 1]])
PAPER = np.outer(VOLS, VOLS) * CORR


@pytest.mark.parametrize("rule", rules.NAMES)
def test_changing_the_future_does_not_change_past_weights(panel: Panel, rule: str) -> None:
    ends = [t for t in simulate.month_ends(panel.dates) if t >= 300]
    rng = np.random.default_rng(5)
    for t in ends[::4]:
        changed = panel.returns.copy()
        changed[t + 1 :] = rng.normal(0.01, 0.05, changed[t + 1 :].shape)
        before = rules.weights(rule, SETTINGS[rule], panel.returns, int(t))
        after = rules.weights(rule, SETTINGS[rule], changed, int(t))
        np.testing.assert_array_equal(before, after)


@pytest.mark.parametrize("rule", [r for r in rules.NAMES if r not in ("equal",)])
def test_changing_the_past_does_change_the_weights(panel: Panel, rule: str) -> None:
    """The test above would also pass for a rule that ignores the data. This one would not."""
    changed = panel.returns[::-1].copy() * np.linspace(3, 0.5, panel.returns.shape[1])
    before = rules.weights(rule, SETTINGS[rule], panel.returns, 400)
    assert not np.allclose(before, rules.weights(rule, SETTINGS[rule], changed, 400))


@pytest.mark.parametrize("rule", rules.NAMES)
def test_weights_add_up(panel: Panel, rule: str) -> None:
    for t in range(300, 690, 40):
        w = rules.weights(rule, SETTINGS[rule], panel.returns, t)
        if rule == "vol_target":
            assert 0 < w.sum() <= 1 + 1e-12
        else:
            assert w.sum() == pytest.approx(1)
        if rule not in rules.SIDE_TESTS:
            assert (w >= 0).all()


def test_risk_parity_matches_the_example_in_the_paper() -> None:
    w = rules.risk_parity(PAPER)
    np.testing.assert_allclose(100 * w, [38.4, 19.2, 24.3, 18.2], atol=0.06)
    share = w * (PAPER @ w) / (w @ PAPER @ w)
    np.testing.assert_allclose(share, 0.25, atol=1e-8)


def test_minimum_variance_matches_the_example_in_the_paper() -> None:
    w = rules.min_variance(PAPER)
    np.testing.assert_allclose(100 * w, [74.5, 0.0, 15.2, 10.3], atol=0.06)


def test_minimum_variance_cannot_be_improved(panel: Panel) -> None:
    """At the best mix every held industry adds the same risk, and the others would add more."""
    cov = covariance.plain(panel.returns[:300])
    w = rules.min_variance(cov)
    slope = cov @ w / (w @ cov @ w)
    np.testing.assert_allclose(slope[w > 1e-9], 1, atol=1e-6)
    assert (slope[w <= 1e-9] >= 1 - 1e-6).all()


def test_short_selling_lowers_the_forecast_variance(panel: Panel) -> None:
    cov = covariance.plain(panel.returns[:300])
    free, limited = rules.min_variance_short(cov), rules.min_variance(cov)
    assert free @ cov @ free <= limited @ cov @ limited + 1e-15


def loop_shrinkage(x: Array) -> float:
    """The shrinkage share written term by term from appendix B of Ledoit and Wolf (2004)."""
    days, n = x.shape
    y = x - x.mean(axis=0)
    s = np.array([[(y[:, i] * y[:, j]).mean() for j in range(n)] for i in range(n)])
    r = np.array([[s[i, j] / np.sqrt(s[i, i] * s[j, j]) for j in range(n)] for i in range(n)])
    r_bar = 2 / ((n - 1) * n) * sum(r[i, j] for i in range(n - 1) for j in range(i + 1, n))
    pi = rho = gamma = 0.0
    for i in range(n):
        for j in range(n):
            miss = y[:, i] * y[:, j] - s[i, j]
            f = s[i, i] if i == j else r_bar * np.sqrt(s[i, i] * s[j, j])
            pi += (miss**2).mean()
            gamma += (f - s[i, j]) ** 2
            if i == j:
                rho += (miss**2).mean()
            else:
                own = ((y[:, i] ** 2 - s[i, i]) * miss).mean()
                other = ((y[:, j] ** 2 - s[j, j]) * miss).mean()
                rho += r_bar / 2 * np.sqrt(s[j, j] / s[i, i]) * own
                rho += r_bar / 2 * np.sqrt(s[i, i] / s[j, j]) * other
    return float(max(0.0, min((pi - rho) / gamma / days, 1.0)))


def test_shrinkage_matches_the_formula_written_out(panel: Panel) -> None:
    x = panel.returns[:60]
    cov, share = covariance.shrunk(x)
    assert 0 < share < 1
    assert share == pytest.approx(loop_shrinkage(x), rel=1e-9)
    np.testing.assert_allclose(np.diag(cov), np.diag(covariance.plain(x)))


def test_shrinkage_fades_with_more_data(panel: Panel) -> None:
    assert covariance.shrunk(panel.returns[:60])[1] > covariance.shrunk(panel.returns)[1]


def test_volatility_target_never_borrows() -> None:
    calm = np.random.default_rng(1).normal(0, 0.001, (21, 4))
    assert rules.vol_target(calm, 10).sum() == pytest.approx(1)
    assert rules.vol_target(calm * 30, 10).sum() < 0.6


def test_momentum_skips_the_last_days() -> None:
    returns = np.zeros((300, 3))
    returns[100, 0] = 0.5  # rose early, inside the window
    returns[295, 1] = 0.9  # rose in the days that are skipped
    w = rules.weights("momentum", {"days": 252, "skip": 21, "hold": 1}, returns, 299)
    np.testing.assert_array_equal(w, [1, 0, 0])


def test_too_little_history_is_an_error(panel: Panel) -> None:
    with pytest.raises(ValueError, match="history"):
        rules.weights("minvar_plain", {"days": 1000}, panel.returns, 400)


def test_practice_can_choose_from_23_settings() -> None:
    assert sum(len(rules.choices(r)) for r in rules.CHALLENGERS) == 23
