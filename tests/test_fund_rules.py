"""The fund rules: the right answer on small cases, and never a look at the future."""

from dataclasses import replace
from typing import Any

import numpy as np
import pytest

from portfolio_optimization import fund_rules, rules
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import FundPanel
from tests.test_rules import PAPER

TREND = {"signal_days": [63, 126, 252], "risk_target": 8, "patience": 2.0}
SETTINGS: dict[str, dict[str, Any]] = {
    "mix": {},
    "equal": {},
    "equal_risk": {"days": 250},
    "lowest_risk": {"days": 250},
    "trend": TREND,
    "trend_no_signal": TREND,
    "trend_all_at_once": TREND,
}


@pytest.mark.parametrize("rule", fund_rules.NAMES)
def test_changing_the_future_does_not_change_past_weights(funds: FundPanel, rule: str) -> None:
    rng = np.random.default_rng(5)
    held = np.full(len(funds.names), 0.05)
    for t in (300, 420, 560):
        returns, cash = funds.returns.copy(), funds.cash.copy()
        returns[t + 1 :] = rng.normal(0.01, 0.05, returns[t + 1 :].shape)
        cash[t + 1 :] = 0.1
        changed = replace(funds, returns=returns, cash=cash, memo={})
        before = fund_rules.weights(rule, SETTINGS[rule], funds, t, held)
        np.testing.assert_array_equal(
            before, fund_rules.weights(rule, SETTINGS[rule], changed, t, held)
        )


@pytest.mark.parametrize("rule", fund_rules.NAMES)
def test_weights_never_borrow_or_sell_short(funds: FundPanel, rule: str) -> None:
    for t in range(300, 590, 50):
        w = fund_rules.weights(rule, SETTINGS[rule], funds, t)
        assert (w >= 0).all() and w.sum() <= 1 + 1e-9
        if not rule.startswith("trend"):
            assert w.sum() == pytest.approx(1)
        if rule.startswith(("trend", "lowest")):
            assert np.max(w) <= fs.MOST_IN_ONE_FUND + 1e-9


def test_the_equal_split_gives_each_class_a_quarter(funds: FundPanel) -> None:
    w = dict(zip(funds.names, fund_rules.weights("equal", {}, funds, 0), strict=True))
    assert w["XLK"] == pytest.approx(0.25 / 9)
    assert w["VWO"] == pytest.approx(0.25 / 3)
    assert w["TLT"] == w["GLD"] == pytest.approx(0.125)
    assert w["SPY"] == 0


def test_risk_parity_gives_the_shares_it_is_asked_for() -> None:
    share = np.array([0.4, 0.3, 0.2, 0.1])
    w = rules.risk_parity(PAPER, share)
    np.testing.assert_allclose(w * (PAPER @ w) / (w @ PAPER @ w), share, atol=1e-8)


def test_each_class_adds_a_quarter_of_the_risk(funds: FundPanel) -> None:
    inside = np.array([bool(c) for c in funds.classes])
    w, cov = fund_rules.equal_risk(funds, inside, 250, 400)
    share = w * (cov @ w) / (w @ cov @ w)
    groups = np.array(funds.classes)[inside]
    for c in fs.CLASSES:
        assert share[groups == c].sum() == pytest.approx(0.25)


def test_lowest_risk_cannot_be_improved() -> None:
    """Moving money between two funds helps only if the slopes differ. At the answer they don't."""
    np.testing.assert_allclose(
        fund_rules.lowest_risk(PAPER, 1.0), rules.min_variance(PAPER), atol=1e-5
    )
    w = fund_rules.lowest_risk(PAPER, 0.5)
    slope = PAPER @ w
    assert np.max(w) == pytest.approx(0.5) and w.sum() == pytest.approx(1)
    free = (w > 1e-5) & (w < 0.5 - 1e-5)
    level = slope[free].mean()
    np.testing.assert_allclose(slope[free], level, atol=1e-6)
    assert (slope[w <= 1e-5] >= level - 1e-6).all()  # nothing better was left out
    assert (slope[w >= 0.5 - 1e-5] <= level + 1e-6).all()  # the full fund would like more


def test_the_trend_signal_counts_the_periods_that_beat_cash() -> None:
    # Up over the last two days, down over four. The second fund earns less than cash throughout.
    returns = np.array([[-0.5, 0.0], [0.0, 0.0], [0.1, 0.0001], [0.1, 0.0001]])
    cash = np.full(4, 0.001)
    np.testing.assert_array_equal(fund_rules.trend_signal(returns, cash, [2, 4]), [0.5, 0])
    np.testing.assert_array_equal(fund_rules.trend_signal(returns, cash, [1, 2]), [1, 0])


def test_scaling_stops_at_the_risk_target_the_limit_or_all_the_money() -> None:
    def risk(w: np.ndarray, cov: np.ndarray) -> float:
        return float(100 * np.sqrt(w @ cov @ w * 252))

    start = np.array([0.4, 0.3, 0.2, 0.1])
    wild = PAPER / 252
    w = fund_rules.scale_to_risk(start, wild, 5, 1.0)
    assert risk(w, wild) == pytest.approx(5)
    np.testing.assert_allclose(w / w.sum(), start)  # far from every limit, the mix is unchanged
    calm = wild / 100
    w = fund_rules.scale_to_risk(start, calm, 5, 0.3)
    assert w.sum() == pytest.approx(1)
    np.testing.assert_allclose(w, [0.3, 0.3, 4 / 15, 2 / 15], atol=1e-9)
    w = fund_rules.scale_to_risk(start, calm, 5, 0.2)
    np.testing.assert_allclose(w, 0.2)  # every fund is full, the rest is cash
    assert not fund_rules.scale_to_risk(np.zeros(4), calm, 5, 0.2).any()


def test_trading_slows_down_when_it_costs_more(funds: FundPanel) -> None:
    speeds = [fund_rules.trading_speed(p, 10) for p in fs.PATIENCE]
    np.testing.assert_allclose(speeds, [2 / 3, 1 / 2, 1 / 3])
    assert fund_rules.trading_speed(2.0, 0) == 1
    assert fund_rules.trading_speed(2.0, 50) < fund_rules.trading_speed(2.0, 25) < 1 / 2

    held = np.zeros(len(funds.names))
    aim = fund_rules.weights("trend", TREND, funds, 400)
    np.testing.assert_allclose(fund_rules.weights("trend", TREND, funds, 400, held), aim / 2)
    whole = fund_rules.weights("trend_all_at_once", TREND, funds, 400, held)
    np.testing.assert_allclose(whole, aim)


def test_no_trend_means_no_money(funds: FundPanel) -> None:
    returns = funds.returns.copy()
    returns[:, funds.names.index("GLD")] -= 0.02
    sinking = replace(funds, returns=returns, memo={})
    gold = sinking.names.index("GLD")
    assert fund_rules.weights("trend", TREND, sinking, 400)[gold] == 0
    assert fund_rules.weights("trend_no_signal", TREND, sinking, 400)[gold] > 0


def test_choices_match_the_plan() -> None:
    counts = {r: len(fund_rules.choices(r)) for r in fund_rules.PLAYED}
    assert counts == {"mix": 1, "equal": 1, "equal_risk": 2, "lowest_risk": 2, "trend": 27}


def test_too_little_history_is_refused(funds: FundPanel) -> None:
    with pytest.raises(ValueError, match="not enough history"):
        fund_rules.weights("trend", TREND, funds, 251)
