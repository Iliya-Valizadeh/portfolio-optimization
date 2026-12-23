"""Walk a rule through time: decide at a month's last close, trade one day later, then drift."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import rules
from portfolio_optimization.data import Panel

Array = NDArray[np.float64]


@dataclass(frozen=True)
class Path:
    """A rule's daily result before costs, and the share of its value traded on each day."""

    dates: pd.DatetimeIndex
    gross: Array
    traded: Array
    cash: Array
    targets: Array  # one row per trade

    def net(self, cost: float) -> Array:
        """Daily return after paying `cost` basis points for each dollar bought or sold."""
        return np.asarray((1 + self.gross) * (1 - cost / 10_000 * self.traded) - 1, dtype=float)

    def excess(self, cost: float) -> Array:
        """Daily return after costs and above cash."""
        return self.net(cost) - self.cash


def month_ends(dates: pd.DatetimeIndex) -> NDArray[np.int64]:
    """The row of each month's last trading day, when a later month exists in the data."""
    month = np.asarray(dates.year * 12 + dates.month)
    return np.flatnonzero(month[1:] != month[:-1]).astype(np.int64)


def hold(returns: Array, cash: Array, trades: dict[int, Array]) -> tuple[Array, Array]:
    """Daily return before costs and share traded, for shares set at the close of given days.

    It starts in cash. Money that is not in an industry earns the cash return.
    """
    days, n = returns.shape
    gross, traded = np.zeros(days), np.zeros(days)
    w = np.zeros(n)
    for d in range(days):
        grown = w * (1 + returns[d])
        total = grown.sum() + (1 - w.sum()) * (1 + cash[d])
        gross[d] = total - 1
        w = grown / total
        if d in trades:
            traded[d] = np.abs(trades[d] - w).sum()
            w = trades[d]
    return gross, traded


def run(panel: Panel, rule: str, setting: rules.Setting, start: str, end: str) -> Path:
    """Run one rule from the first to the last trading day between two dates."""
    after, before = pd.Timestamp(start), pd.Timestamp(end)
    inside = np.flatnonzero((panel.dates >= after) & (panel.dates <= before))
    first, last = int(inside[0]), int(inside[-1])
    decide = [int(t) for t in month_ends(panel.dates) if first <= t + 1 <= last]
    targets = [rules.weights(rule, setting, panel.returns, t) for t in decide]
    trades = {t + 1 - first: w for t, w in zip(decide, targets, strict=True)}
    span = slice(first, last + 1)
    gross, traded = hold(panel.returns[span], panel.cash[span], trades)
    return Path(panel.dates[span], gross, traded, panel.cash[span], np.array(targets))
