"""Measures of a portfolio and block bootstrap intervals for them."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from portfolio_optimization import settings

Array = NDArray[np.float64]
YEAR = settings.DAYS_A_YEAR


def sharpe(excess: Array) -> float:
    """Yearly Sharpe ratio of daily returns above cash."""
    return float(excess.mean() / excess.std() * np.sqrt(YEAR))


def volatility(excess: Array) -> float:
    """Percent a year."""
    return float(100 * excess.std() * np.sqrt(YEAR))


def yearly_return(net: Array) -> float:
    """Compound growth in percent a year."""
    return float(100 * np.expm1(np.log1p(net).mean() * YEAR))


def worst_drawdown(net: Array) -> float:
    """The biggest fall from an earlier high, in percent. The starting value counts as a high."""
    value = np.concatenate([[0.0], np.cumsum(np.log1p(net))])
    return float(-100 * np.expm1((value - np.maximum.accumulate(value)).min()))


@dataclass(frozen=True)
class Comparison:
    """Change in yearly Sharpe ratio against the benchmark for each rule."""

    change: Array
    error: Array
    low: Array
    high: Array
    p: Array
    critical: float


def _block_means(z: Array, block: int) -> Array:
    """The mean of each run of `block` rows. It wraps around at the end (circular blocks)."""
    long = np.concatenate([z, z[: block - 1]]) if block > 1 else z
    total = np.concatenate([np.zeros((1, z.shape[1])), np.cumsum(long, axis=0)])
    return np.asarray((total[block:] - total[:-block]) / block, dtype=float)


def _sharpe_and_slope(m1: Array, m2: Array) -> tuple[Array, Array, Array]:
    """Daily Sharpe ratio from the first two moments, with its slope in each of them."""
    var = m2 - m1**2
    return m1 / np.sqrt(var), m2 / var**1.5, -0.5 * m1 / var**1.5


def compare(
    excess: Array,
    block: int = settings.BLOCK,
    resamples: int = settings.RESAMPLES,
    seed: int = settings.SEED,
) -> Comparison:
    """Test every column of `excess` against column 0 at the same time.

    This is the studentized circular block bootstrap of Ledoit and Wolf (2008). The intervals use
    the largest |t| over all rules in each redraw, as in the first step of Romano and Wolf (2005),
    so together they hold with 95% confidence.
    """
    days, k = excess.shape
    unit = excess.std(axis=0)
    x = excess / unit
    means = _block_means(np.hstack([x, x**2]), block)
    m = np.hstack([x, x**2]).mean(axis=0)

    s, a, b = _sharpe_and_slope(m[:k], m[k:])
    change = s[1:] - s[0]
    pull = (means[:, :k] - m[:k]) * a + (means[:, k:] - m[k:]) * b
    spread = pull[:, 1:] - pull[:, :1]
    error = np.sqrt((spread**2).mean(axis=0) * block / days)

    rng = np.random.default_rng(seed)
    count = days // block
    largest = np.empty(resamples)
    for i in range(0, resamples, 500):
        size = min(500, resamples - i)
        pick = means[rng.integers(0, days, (size, count))]
        centre = pick.mean(axis=1)
        s2, a2, b2 = _sharpe_and_slope(centre[:, :k], centre[:, k:])
        gap = pick - centre[:, None, :]
        pull2 = gap[:, :, :k] * a2[:, None, :] + gap[:, :, k:] * b2[:, None, :]
        spread2 = pull2[:, :, 1:] - pull2[:, :, :1]
        error2 = np.sqrt((spread2**2).mean(axis=1) / count)
        t = np.abs((s2[:, 1:] - s2[:, :1]) - change) / error2
        largest[i : i + size] = t.max(axis=1)

    critical = float(np.quantile(largest, settings.CONFIDENCE / 100))
    p = np.array([((largest >= t).sum() + 1) / (resamples + 1) for t in np.abs(change) / error])
    scale = np.sqrt(YEAR)
    return Comparison(
        change * scale,
        error * scale,
        (change - critical * error) * scale,
        (change + critical * error) * scale,
        p,
        critical,
    )


def _range(draws: Array) -> list[float]:
    tail = (100 - settings.CONFIDENCE) / 2
    return [float(v) for v in np.percentile(draws, [tail, 100 - tail])]


def describe(
    net: Array,
    excess: Array,
    benchmark: Array,
    block: int = settings.BLOCK,
    resamples: int = 2_000,
    seed: int = settings.SEED,
) -> dict[str, object]:
    """Return, volatility, Sharpe ratio, drawdown and change in volatility, each with a 95% range.

    The ranges are percentiles of the same block redraws. They are for one rule at a time.
    """
    days = len(net)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, days, (resamples, -(-days // block)))
    out: dict[str, list[float]] = {k: [] for k in ("return", "vol", "sharpe", "fall", "change")}
    for row in starts:
        i = ((row[:, None] + np.arange(block)) % days).ravel()[:days]
        out["return"].append(yearly_return(net[i]))
        out["vol"].append(volatility(excess[i]))
        out["sharpe"].append(sharpe(excess[i]))
        out["fall"].append(worst_drawdown(net[i]))
        out["change"].append(100 * (volatility(excess[i]) / volatility(benchmark[i]) - 1))
    r = {k: _range(np.array(v)) for k, v in out.items()}
    return {
        "yearly_return_pct": yearly_return(net),
        "yearly_return_range": r["return"],
        "volatility_pct": volatility(excess),
        "volatility_range": r["vol"],
        "sharpe": sharpe(excess),
        "sharpe_range": r["sharpe"],
        "worst_drawdown_pct": worst_drawdown(net),
        "worst_drawdown_range": r["fall"],
        "volatility_change_pct": 100 * (volatility(excess) / volatility(benchmark) - 1),
        "volatility_change_range": r["change"],
    }


def turnover_range(
    monthly: Array, block: int = 3, resamples: int = 2_000, seed: int = settings.SEED
) -> list[float]:
    """A 95% range for yearly turnover in percent, from blocks of three months."""
    rng = np.random.default_rng(seed)
    n = len(monthly)
    starts = rng.integers(0, n, (resamples, -(-n // block)))
    i = ((starts[:, :, None] + np.arange(block)) % n).reshape(resamples, -1)[:, :n]
    return _range(1200 * monthly[i].mean(axis=1))
