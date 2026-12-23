"""The rules. Each one turns past daily returns into the share of money in each industry."""

from __future__ import annotations

from collections.abc import Mapping
from itertools import product

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import nnls

from portfolio_optimization import covariance, settings

Array = NDArray[np.float64]
Setting = Mapping[str, int]

NAMES = {
    "equal": "Equal split",
    "minvar_plain": "Minimum variance, plain",
    "minvar_shrunk": "Minimum variance, shrunk",
    "risk_parity": "Risk parity",
    "vol_target": "Volatility target",
    "momentum": "Momentum",
    "short_plain": "Side test: short selling, plain",
    "short_shrunk": "Side test: short selling, shrunk",
}
BENCHMARK = "equal"
CHALLENGERS = ["minvar_plain", "minvar_shrunk", "risk_parity", "vol_target", "momentum"]
SIDE_TESTS = ["short_plain", "short_shrunk"]


def choices(rule: str) -> list[dict[str, int]]:
    """Every setting that practice may pick for a rule."""
    if rule == "equal":
        return [{}]
    if rule == "vol_target":
        grid = product(settings.VOL_LOOKBACKS, settings.VOL_TARGETS)
        return [{"days": d, "target": v} for d, v in grid]
    if rule == "momentum":
        three = product(
            settings.MOMENTUM_LOOKBACKS, settings.MOMENTUM_SKIPS, settings.MOMENTUM_HOLD
        )
        return [{"days": d, "skip": s, "hold": h} for d, s, h in three]
    return [{"days": d} for d in settings.LOOKBACKS]


def min_variance(cov: Array) -> Array:
    """The lowest-variance mix with no short selling.

    Minimizing w'Cw with w >= 0 and a sum of 1 gives the same mix as minimizing x'Cx/2 - sum(x)
    with x >= 0 and scaling x. The second form is a non-negative least squares problem.
    """
    c = cov / np.trace(cov) * len(cov)
    root = np.linalg.cholesky(c)
    x, _ = nnls(root.T, np.linalg.solve(root, np.ones(len(c))))
    return np.asarray(x / x.sum(), dtype=float)


def min_variance_short(cov: Array) -> Array:
    """The lowest-variance mix when shares may be negative."""
    x = np.linalg.solve(cov, np.ones(len(cov)))
    return np.asarray(x / x.sum(), dtype=float)


def risk_parity(cov: Array, share: Array | None = None, tolerance: float = 1e-10) -> Array:
    """The mix where each holding adds a set share of the variance (Maillard and others, 2010).

    The shares are equal unless `share` says otherwise. It minimizes x'Cx/2 - sum(share * log(x))
    with Newton steps that are shortened far from the answer.
    """
    n = len(cov)
    b = np.full(n, 1 / n) if share is None else share
    c = cov / np.trace(cov) * n
    x = 1 / np.sqrt(np.diag(c) * c.sum() / n)
    for _ in range(200):
        gradient = c @ x - b / x
        step = np.linalg.solve(c + np.diag(b / x**2), gradient)
        size = float(np.sqrt(gradient @ step / float(np.min(b))))
        x = x - step / (1 + size) if size > 0.25 else x - step
        if size < tolerance:
            return np.asarray(x / x.sum(), dtype=float)
    raise RuntimeError("risk parity did not converge")


def vol_target(past: Array, target: int) -> Array:
    """The equal split, scaled down when its recent volatility is above the target."""
    n = past.shape[1]
    recent = past.mean(axis=1).std() * np.sqrt(settings.DAYS_A_YEAR)
    return np.full(n, min(1.0, target / 100 / recent) / n)


def momentum(past: Array, hold: int) -> Array:
    """An equal amount in the `hold` industries with the highest return over the window."""
    total = np.log1p(past).sum(axis=0)
    w = np.zeros(past.shape[1])
    w[np.argsort(-total, kind="stable")[:hold]] = 1 / hold
    return w


def weights(rule: str, setting: Setting, returns: Array, today: int) -> Array:
    """The shares a rule asks for after the close of day `today`. Later rows are never read."""
    n = returns.shape[1]
    if rule == "equal":
        return np.full(n, 1 / n)
    last = today + 1 - setting.get("skip", 0)
    first = last - setting["days"]
    if first < 0:
        raise ValueError("not enough history for this setting")
    past = returns[first:last]
    if rule == "vol_target":
        return vol_target(past, setting["target"])
    if rule == "momentum":
        return momentum(past, setting["hold"])
    if rule == "risk_parity":
        return risk_parity(covariance.shrunk(past)[0])
    cov = covariance.plain(past) if rule.endswith("plain") else covariance.shrunk(past)[0]
    return min_variance_short(cov) if rule in SIDE_TESTS else min_variance(cov)
