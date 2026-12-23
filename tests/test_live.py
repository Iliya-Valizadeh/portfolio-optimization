"""The live job: published in time, never filled in later, and the same math as the study."""

import tempfile
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import fund_data, fund_study, live, nyse, study
from portfolio_optimization import fund_settings as fs
from portfolio_optimization.fund_rules import PLAYED
from portfolio_optimization.live import NEW_YORK
from tests.conftest import fake_prices

DAILY = Path(__file__).parent.parent / "reports" / "funds" / study.DAILY


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=NEW_YORK)


class Yahoo:
    """Made-up prices on real trading days. It hands out only what was asked for."""

    def __init__(self) -> None:
        days = nyse.trading_days(pd.Timestamp("2025-06-02"), pd.Timestamp("2027-06-30"))
        self.prices = fake_prices("2025-06-02", len(days)).set_axis(days)

    def __call__(self, tickers: Sequence[str], start: str, end: str) -> pd.DataFrame:
        rows = (self.prices.index >= start) & (self.prices.index < end)
        return self.prices.loc[rows, list(tickers)]


@pytest.fixture
def yahoo() -> Yahoo:
    return Yahoo()


def test_the_calendar_matches_every_day_the_funds_traded() -> None:
    days = pd.DatetimeIndex(pd.read_csv(DAILY, usecols=["date"], parse_dates=True)["date"])
    assert len(days) > 4000
    pd.testing.assert_index_equal(
        nyse.trading_days(days[0], days[-1]), days, check_names=False, exact=False
    )


def test_the_first_window_is_open_only_before_the_last_close_of_december() -> None:
    january = pd.Period("2027-01", "M")
    for when, due in {
        "2026-12-30T16:30": None,  # the close is not out yet
        "2026-12-30T18:47": january,
        "2026-12-31T09:15": january,
        "2026-12-31T11:59": january,
        "2026-12-31T12:00": None,  # too late, and it stays too late
        "2027-01-04T18:47": None,
    }.items():
        assert live.month_to_publish(at(when)) == due, when


def test_live_gives_the_same_months_as_the_study(yahoo: Yahoo, tmp_path: Path) -> None:
    """Run the job month by month and compare with one run of the study's code."""
    months = pd.period_range("2026-09", "2027-02", freq="M")
    for month in months:
        assert live.update(tmp_path, at(f"{nyse.last_two(month - 1)[0].date()}T18:47"), yahoo) == []
    live.update(tmp_path, at("2027-03-01T09:00"), yahoo)
    scores = pd.read_csv(tmp_path / live.SCORES)
    assert len(scores) == len(months) * len(PLAYED)

    panel = fund_data.panel(yahoo.prices, fs.TEST_FUNDS, fs.TEST_MIX, "2025-06-02", "2027-02-28")
    locked = study.read(fund_study.REPORTS / study.LOCKED)
    for rule in PLAYED:
        path = fund_study.follow(panel, rule, locked[rule], "2026-09-01", "2027-02-28", 10)
        mine = scores[scores["rule"] == rule]["return_pct"].to_numpy()
        np.testing.assert_allclose(mine, 100 * fund_study.monthly(path, 10), atol=2e-3)

    board = {row["rule"]: row for row in live.scoreboard(tmp_path)}
    assert board["mix"]["months"] == 6 and 2 < board["trend"]["actual_risk_pct"] < 15
    text = (tmp_path / live.PAGE).read_text(encoding="utf-8")
    assert (
        "In February 2027 the trend portfolio returned" in text
        and "Months scored so far: 6" in text
    )
    assert (tmp_path / "live.png").stat().st_size > 10_000


def test_a_month_is_scored_once_it_is_over() -> None:
    january = pd.Period("2027-01", "M")
    assert not live.month_is_over(january, at("2027-01-31T23:00"))
    assert live.month_is_over(january, at("2027-02-01T00:30"))


def test_a_second_run_changes_nothing(yahoo: Yahoo, tmp_path: Path) -> None:
    live.update(tmp_path, at("2026-12-30T18:47"), yahoo)
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert "First score in early February 2027" in before[live.PAGE].decode()
    yahoo.prices *= np.linspace(1, 2, len(yahoo.prices))[:, None]
    live.update(tmp_path, at("2026-12-31T09:15"), yahoo)
    live.update(tmp_path, at("2027-01-04T09:15"), yahoo)
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}


def test_later_prices_cannot_change_the_weights(yahoo: Yahoo, tmp_path: Path) -> None:
    live.update(tmp_path / "a", at("2026-12-31T09:15"), yahoo)
    yahoo.prices.loc["2026-12-31":] *= 1.2
    live.update(tmp_path / "b", at("2026-12-31T09:15"), yahoo)
    assert (tmp_path / "a" / live.WEIGHTS).read_text() == (
        tmp_path / "b" / live.WEIGHTS
    ).read_text()


def test_a_missed_month_stays_empty(yahoo: Yahoo, tmp_path: Path) -> None:
    live.update(tmp_path, at("2026-12-30T18:47"), yahoo)
    live.update(tmp_path, at("2027-01-29T12:30"), yahoo)  # too late for February
    live.update(tmp_path, at("2027-02-25T18:47"), yahoo)  # in time for March
    live.update(tmp_path, at("2027-04-01T09:00"), yahoo)
    assert sorted(set(pd.read_csv(tmp_path / live.WEIGHTS)["month"])) == ["2027-01", "2027-03"]
    scores = pd.read_csv(tmp_path / live.SCORES).set_index(["month", "rule"])
    assert scores.loc[("2027-03", "mix"), "traded_pct"] == pytest.approx(100)  # bought again
    page = (tmp_path / live.PAGE).read_text(encoding="utf-8")
    assert "No weights were published in time for February 2027, April 2027." in page


@pytest.mark.parametrize(
    "spoil, message",
    [
        (lambda p: p.drop(pd.Timestamp("2026-12-30")), "no prices for 2026-12-30"),
        (lambda p: p.drop(pd.Timestamp("2026-11-12")), "no prices for 2026-11-12"),
        (lambda p: p.assign(TLT=p["TLT"].where(p.index != "2026-12-30")), "no price for TLT"),
        (lambda p: p.assign(GLD=p["GLD"].where(p.index < "2026-12-30", 1.0)), "GLD moved"),
    ],
)
def test_a_late_missing_or_strange_price_stops_it(  # type: ignore[no-untyped-def]
    yahoo: Yahoo, tmp_path: Path, spoil, message: str
) -> None:
    yahoo.prices = spoil(yahoo.prices)
    problems = live.update(tmp_path, at("2026-12-30T18:47"), yahoo)
    assert len(problems) == 1 and message in problems[0]
    assert not (tmp_path / live.WEIGHTS).exists()


def test_the_command_fails_loudly_and_a_dry_run_leaves_the_repo_alone(
    yahoo: Yahoo,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):  # type: ignore[no-untyped-def]
            return at("2027-01-29T09:15")

    monkeypatch.setattr(live, "datetime", Clock)
    monkeypatch.setattr(live, "REPORTS", fund_study.REPORTS.resolve())
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    repo = tmp_path / "repo"
    repo.mkdir()
    monkeypatch.chdir(repo)
    live.main(["--dry-run"], yahoo)
    shown = capsys.readouterr().out
    assert "scored 2026-12" in shown and "Months scored so far: 2" in shown
    assert not list(repo.iterdir())

    live.main([], yahoo)
    assert (repo / live.FOLDER / live.WEIGHTS).exists()
    yahoo.prices = yahoo.prices.iloc[:300]
    monkeypatch.setattr(Clock, "now", classmethod(lambda cls, tz=None: at("2027-03-01T09:00")))
    with pytest.raises(SystemExit, match="no score for 2027-02"):
        live.main([], yahoo)
