"""The order of the study: practice, lock, one test, and numbers that can be rebuilt."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import demo, rules, settings, simulate, stats, study, verify
from portfolio_optimization.data import Panel

LOCKED: dict[str, dict[str, int]] = demo.SETTINGS | {
    "short_plain": {"days": 250},
    "short_shrunk": {"days": 250},
}


@pytest.fixture
def small(monkeypatch: pytest.MonkeyPatch) -> Panel:
    """A made-up history that covers a short practice and a short test."""
    panel = demo.fake_panel(n=8, start="2008-06-02", days=900)
    monkeypatch.setattr(settings, "PRACTICE", ("2009-09-01", "2009-12-31"))
    monkeypatch.setattr(settings, "TEST", ("2010-01-01", "2011-10-31"))
    monkeypatch.setattr(settings, "LOOKBACKS", (100, 250))
    monkeypatch.setattr(settings, "MOMENTUM_HOLD", (2, 3))
    return panel


def test_practice_picks_the_best_setting_and_ignores_later_years(small: Panel) -> None:
    scores, locked = study.practice(small)
    for rule, s in scores["rules"].items():
        assert s["best"]["sharpe"] == max(t["sharpe"] for t in s["tried"])
        assert locked[rule] == s["best"]["setting"]
    changed = small.returns.copy()
    changed[small.dates > pd.Timestamp("2009-12-31")] *= -2
    other = Panel(small.dates, small.names, changed, small.cash, small.market)
    assert study.practice(other) == (scores, locked)


def test_a_second_run_is_refused(tmp_path: Path) -> None:
    (tmp_path / study.RESULTS).write_text("{}")
    with pytest.raises(SystemExit, match="scored once"):
        study.guard(tmp_path)


@pytest.mark.parametrize("tracked, changes", [("", ""), ("locked", " M src/x.py")])
def test_uncommitted_settings_or_code_are_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, tracked: str, changes: str
) -> None:
    answers = {"ls-files": tracked, "status": changes, "rev-parse": "abc"}
    monkeypatch.setattr(study, "git", lambda *args: answers[args[0]])
    with pytest.raises(SystemExit, match="Commit"):
        study.guard(tmp_path)
    answers.update({"ls-files": "locked", "status": ""})
    assert study.guard(tmp_path) == "abc"


def test_every_number_rebuilds_from_the_saved_days(small: Panel, tmp_path: Path) -> None:
    paths = {r: simulate.run(small, r, LOCKED[r], *settings.TEST) for r in study.EVERY}
    market = small.market[-len(paths["equal"].dates) :]
    study.save_paths(tmp_path, paths, market)
    again, market_again = study.load_paths(tmp_path)
    for r in study.EVERY:
        np.testing.assert_allclose(again[r].net(25), paths[r].net(25), atol=2e-9)
    np.testing.assert_allclose(market_again, market, atol=1e-9)


def test_method_check_counts_wrong_calls() -> None:
    rng = np.random.default_rng(0)
    x = 0.01 * (rng.standard_normal((1500, 1)) + 0.3 * rng.standard_normal((1500, 6)))
    out = study.check_method(x, days=1000, histories=20, resamples=100)
    assert 0 <= out["any_false_winner_pct"] <= out["any_interval_wrong_pct"] <= 100
    assert set(out["gain_found_80_pct_of_the_time"]) == set(rules.CHALLENGERS)


def test_break_even_cost_is_where_the_lead_ends(small: Panel) -> None:
    equal = simulate.run(small, "equal", {}, *settings.TEST)
    lucky = simulate.Path(equal.dates, equal.gross + 1e-4, equal.traded * 20, equal.cash, np.eye(1))
    cost = study.break_even(lucky, equal)
    assert cost is not None and 0 < cost < 500
    gap = [stats.sharpe(p.excess(cost)) for p in (lucky, equal)]
    assert gap[0] == pytest.approx(gap[1], abs=1e-6)
    assert study.break_even(equal, equal) is None


def test_differences_are_named() -> None:
    old = {"a": 1.0, "b": [1.0, 2.0], "c": "x"}
    assert verify.differences(old, {"a": 1.0, "b": [1.0, 2.0], "c": "x"}) == []
    assert len(verify.differences(old, {"a": 1.1, "b": [1.0, 3.0], "c": "y"})) == 3
    assert verify.differences(old, {"a": 1.0}) == [": different entries"]
