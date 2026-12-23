"""Two estimates of how industries move together: the plain one and a shrunk one."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]


def plain(x: Array) -> Array:
    """The sample covariance of daily returns (rows are days), divided by the number of days."""
    y = x - x.mean(axis=0)
    return np.asarray(y.T @ y / len(y), dtype=float)


def shrunk(x: Array) -> tuple[Array, float]:
    """Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix".

    The target keeps every variance and gives all pairs the average correlation. The second value
    is the share of the target in the mix, from 0 to 1. The names follow the paper's appendix.
    """
    days, n = x.shape
    y = x - x.mean(axis=0)
    s = y.T @ y / days
    sd = np.sqrt(np.diag(s))
    corr = s / np.outer(sd, sd)
    r_bar = (corr.sum() - n) / (n * (n - 1))
    target = r_bar * np.outer(sd, sd)
    np.fill_diagonal(target, sd**2)

    y2 = y**2
    pi = y2.T @ y2 / days - s**2
    # theta[i, j] is the covariance between the errors of variance i and of the pair (i, j).
    theta = (y**3).T @ y / days - np.diag(s)[:, None] * s
    ratio = sd[None, :] / sd[:, None]
    off = ratio * theta
    np.fill_diagonal(off, 0.0)
    # The paper's two sums over (i, j) and (j, i) are equal, so one of them counts twice.
    rho = np.trace(pi) + r_bar * off.sum()
    gamma = ((target - s) ** 2).sum()
    if gamma == 0:
        return s, 0.0
    delta = float(np.clip((pi.sum() - rho) / gamma / days, 0.0, 1.0))
    return delta * target + (1 - delta) * s, delta
