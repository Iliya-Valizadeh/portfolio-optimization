"""The fund study: timing and costs by hand, then the whole run on made-up prices."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import (
    fund_data,
    fund_plots,
    fund_rules,
    fund_study,
    plots,
    study,
    verify,
)
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_data import FundPanel
from tests.conftest import fake_prices

MIX = fund_rules.BENCHMARK


def tiny() -> FundPanel:
    """Two funds, half in each. January has two trading days, February has two."""
    dates = pd.DatetimeIndex(
        ["2020-01-30", "2020-01-31", "2020-02-27", "2020-02-28", "2020-03-02", "2020-03-31"]
    )
    returns = np.array([[0, 0], [0.5, 0.5], [0.2, 0.0], [0.0, 0.0], [0.1, -0.1], [0.0, 0.0]])
    return FundPanel(dates, ["A", "B"], ["", ""], np.array([0.5, 0.5]), returns, np.zeros(6))


def test_one_small_portfolio_by_hand() -> None:
    r = fund_study.follow(tiny(), MIX, {}, "2020-02-01", "2020-03-31", 10)
    assert r.dates[0] == pd.Timestamp("2020-01-31")
    # The first row is the purchase. The 50% rise of that day is not ours.
    np.testing.assert_allclose(r.gross, [0, 0.10, 0, 0, 0], atol=1e-15)
    # On February 28 the shares are 60 and 50 of 110. Going back to half moves 5 from A to B.
    np.testing.assert_allclose(r.traded, [1, 0, 10 / 110, 0, 0])
    np.testing.assert_allclose(fund_study.monthly(r, 10), [1.1 * 0.999 - 1, -1 / 11000])


def test_it_decides_one_day_before_it_trades(
    funds: FundPanel, monkeypatch: pytest.MonkeyPatch
) -> None:
    decided = []
    real = fund_rules.weights

    def watch(rule, setting, panel, today, held, cost):  # type: ignore[no-untyped-def]
        decided.append(panel.dates[today])
        return real(rule, setting, panel, today, held, cost)

    monkeypatch.setattr(fund_rules, "weights", watch)
    r = fund_study.follow(funds, "equal", {}, "2017-01-01", "2017-03-31", 10)
    traded = r.dates[r.traded > 0]
    assert [str(d.date()) for d in traded] == ["2016-12-30", "2017-01-31", "2017-02-28"]
    assert [str(d.date()) for d in decided] == ["2016-12-29", "2017-01-30", "2017-02-27"]


def test_a_rule_that_only_holds_cash_earns_nothing_above_cash(
    funds: FundPanel, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(fund_rules, "weights", lambda *a: np.zeros(len(funds.names)))
    r = fund_study.follow(funds, "trend", {}, "2017-01-01", "2017-03-31", 10)
    np.testing.assert_allclose(r.excess(10), 0, atol=1e-15)


def test_the_whole_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    prices = fake_prices("2016-06-01", 1100)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(fs, "PRACTICE", ("2017-09-01", "2018-08-31"))
    monkeypatch.setattr(fs, "TEST", ("2018-09-01", "2020-07-31"))
    monkeypatch.setattr(fund_study, "HALF", pd.Timestamp("2019-08-31"))
    monkeypatch.setattr(fs, "TREND_SIGNALS", ((63, 252),))
    monkeypatch.setattr(fs, "OTHER_BLOCKS", (21,))
    monkeypatch.setattr(fund_data, "FIRST_DAY", "2016-06-01")
    monkeypatch.setattr(fund_data, "TEST_FIRST_DAY", "2017-06-01")
    monkeypatch.setattr(fund_data.download, "__defaults__", (lambda *_: prices,))
    monkeypatch.setattr(study, "git", lambda *args: "" if args[0] == "status" else "abc")
    check = study.check_method
    monkeypatch.setattr(
        study, "check_method", lambda x, days, **k: check(x, days, histories=4, resamples=50, **k)
    )
    used = []
    build = fund_data.panel

    def watch(*args):  # type: ignore[no-untyped-def]
        used.append(args[-1])
        return build(*args)

    monkeypatch.setattr(fund_data, "panel", watch)

    for step in ("download", "practice", "method"):
        fund_study.main([step])
    assert set(used) == {"2018-08-31"}  # no step before the test sees a test day
    locked = study.read(fund_study.REPORTS / study.LOCKED)
    assert set(locked) == set(fund_rules.PLAYED)

    fund_study.main(["test"])
    found = study.read(fund_study.REPORTS / study.RESULTS)
    assert found["months"] == 23 and set(found["main_test"]) == {"trend"}
    assert set(found["other_rules"]) == set(fund_rules.OTHERS)
    assert sum(found["average_holdings_pct"]["equal"].values()) == pytest.approx(100)
    held = pd.read_csv(fund_study.REPORTS / fund_study.WEIGHTS, index_col=0)
    assert held.shape == (23, 16) and (held.sum(axis=1) <= 1 + 1e-6).all()
    with pytest.raises(SystemExit, match="scored once"):
        fund_study.main(["test"])

    again = fund_study.summarize(fund_study.load(fund_study.REPORTS))
    assert again["main_test"]["trend"]["low"] == pytest.approx(
        found["main_test"]["trend"]["low"], abs=1e-3
    )
    assert "Trend" in capsys.readouterr().out

    fund_study.main(["yardstick"])
    assert verify.rebuild_funds() == []
    fund_plots.main()
    assert (plots.FIGURES / "funds_growth.png").stat().st_size > 10_000
