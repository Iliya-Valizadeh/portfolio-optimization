"""The yearly risk summary, on returns small enough to check by hand."""

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import risk, rules


def test_counts_calmer_years_and_averages_the_worst_months(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(risk, "WORST", 1)
    days = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-02-03", "2021-01-04", "2021-01-05"])
    equal = np.array([-0.20, 0.10, 0.02, 0.01, 0.01])
    calm = np.array([-0.10, 0.10, 0.01, 0.03, -0.03])
    out = risk.summary(pd.DataFrame({rules.BENCHMARK: equal, risk.CALM: calm}, index=days))

    assert out["years"] == 2
    assert out["calmer_years"] == {risk.CALM: 1}  # calmer in 2020, not in 2021
    # The worst month is January 2020. 0.8 times 1.1 is 0.88, and 0.9 times 1.1 is 0.99.
    assert out["average_return_in_worst_months_pct"] == {rules.BENCHMARK: -12.0, risk.CALM: -1.0}
