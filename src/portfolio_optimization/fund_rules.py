"""The five rules of the second study. Each turns past prices into the share of money per fund."""

from __future__ import annotations

from collections.abc import Mapping
from itertools import product
from typing import Any

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

from portfolio_optimization import covariance, rules, settings
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import FundPanel

Array = NDArray[np.float64]
Setting = Mapping[str, Any]

NAMES = {
    "mix": "60/40",
    "equal": "Equal split",
    "equal_risk": "Equal risk",
    "lowest_risk": "Lowest risk",
    "trend": "Trend",
    "trend_no_signal": "Side test: no trend signal",
    "trend_all_at_once": "Side test: trades the whole way",
}
BENCHMARK = "mix"
MAIN = "trend"
OTHERS = ["equal", "equal_risk", "lowest_risk"]
SIDE_TESTS = ["trend_no_signal", "trend_all_at_once"]
PLAYED = [BENCHMARK, *OTHERS, MAIN]
# These trade less when the cost is higher, so they take another path at each cost.
COST_AWARE = ["trend", "trend_no_signal"]


def choices(rule: str) -> list[dict[str, Any]]:
    """Every setting that practice may pick for a rule."""
    if rule in ("mix", "equal"):
        return [{}]
    if rule == MAIN:
        grid = product(fs.TREND_SIGNALS, fs.RISK_TARGETS, fs.PATIENCE)
        return [{"signal_days": list(s), "risk_target": r, "patience": p} for s, r, p in grid]
    return [{"days": d} for d in fs.RISK_DAYS]


def class_shares(classes: list[str]) -> Array:
    """A quarter for each class, split evenly inside it."""
    counts = {c: classes.count(c) for c in fs.CLASSES}
    return np.array([1 / len(fs.CLASSES) / counts[c] if c else 0.0 for c in classes])


def lowest_risk(cov: Array, most: float) -> Array:
    """The lowest-variance mix with no short selling and at most `most` in one fund."""
    n = len(cov)
    c = cov / np.trace(cov) * n
    done = minimize(
        lambda w: w @ c @ w,
        np.full(n, 1 / n),
        jac=lambda w: 2 * c @ w,
        bounds=[(0, most)] * n,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones(n)},
        method="SLSQP",
        options={"ftol": 1e-13, "maxiter": 500},
    )
    if not done.success:
        raise RuntimeError(f"lowest risk did not converge: {done.message}")
    w = np.clip(done.x, 0, most)
    return np.asarray(w / w.sum(), dtype=float)


def trend_signal(returns: Array, cash: Array, periods: list[int]) -> Array:
    """The share of look-back periods in which each fund beat cash. The last row is today."""
    beat = [np.log1p(returns[-d:]).sum(axis=0) > np.log1p(cash[-d:]).sum() for d in periods]
    return np.asarray(np.mean(beat, axis=0), dtype=float)


def scale_to_risk(w: Array, cov: Array, target: float, most: float) -> Array:
    """Scale weights until the forecast risk is `target` percent a year or the money is used up.

    A fund that reaches `most` stays there while the others go on growing.
    """
    if not w.any():
        return w

    def scaled(size: float) -> Array:
        return np.minimum(size * w, most)

    def fits(x: Array) -> bool:
        risk = 100 * np.sqrt(x @ cov @ x * settings.DAYS_A_YEAR)
        return bool(x.sum() <= 1 and risk <= target)

    low, high = 0.0, most / float(np.min(w[w > 0]))  # at `high` every fund is at its limit
    if fits(scaled(high)):
        return scaled(high)
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if fits(scaled(middle)) else (low, middle)
    return scaled(low)


def trading_speed(patience: float, cost: float) -> float:
    """How much of the gap to close: the trading rate of Garleanu and Pedersen (2013).

    With no cost it is all of it. It falls as the cost rises.
    """
    k = patience * cost / fs.MAIN_COST
    return float((np.sqrt(1 + 4 * k) - 1) / (2 * k)) if k > 0 else 1.0


def equal_risk(
    panel: FundPanel, inside: NDArray[np.bool_], days: int, today: int
) -> tuple[Array, Array]:
    """The equal risk weights and the covariance they come from, for the funds in a class."""
    cov = covariance.shrunk(panel.returns[today + 1 - days : today + 1][:, inside])[0]
    if (days, today) not in panel.memo:
        shares = class_shares(panel.classes)[inside]
        panel.memo[days, today] = rules.risk_parity(cov, shares)
    return panel.memo[days, today], cov


def weights(
    rule: str,
    setting: Setting,
    panel: FundPanel,
    today: int,
    held: Array | None = None,
    cost: float = fs.MAIN_COST,
) -> Array:
    """The shares a rule asks for after the close of day `today`. Later rows are never read.

    `held` is what the portfolio holds at that close, or None before the first purchase.
    """
    if rule == "mix":
        return panel.mix
    if rule == "equal":
        return class_shares(panel.classes)
    signal_days = list(setting.get("signal_days", [0]))
    days = int(setting.get("days", fs.TREND_RISK_DAYS))
    # Row 0 has no return, because there is no price before it.
    if today < max(days, *signal_days):
        raise ValueError("not enough history for this setting")
    inside = np.array([bool(c) for c in panel.classes])
    out = np.zeros(len(panel.names))
    base, cov = equal_risk(panel, inside, days, today)
    if rule == "equal_risk":
        out[inside] = base
        return out
    if rule == "lowest_risk":
        out[inside] = lowest_risk(cov, fs.MOST_IN_ONE_FUND)
        return out
    past = panel.returns[: today + 1][:, inside], panel.cash[: today + 1]
    signal = np.ones(len(base)) if rule == "trend_no_signal" else trend_signal(*past, signal_days)
    out[inside] = scale_to_risk(base * signal, cov, setting["risk_target"], fs.MOST_IN_ONE_FUND)
    if held is None or rule == "trend_all_at_once":
        return out
    return held + trading_speed(setting["patience"], cost) * (out - held)
