"""The whole study from practice to charts, on made-up returns in an empty folder."""

from pathlib import Path

import pandas as pd
import pytest

from portfolio_optimization import data, demo, plots, risk, rules, settings, study, verify


def test_the_whole_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    panel = demo.fake_panel(n=17, start="2015-06-01", days=1420)
    last_day_asked_for = []

    def load(_: Path, end: str) -> data.Panel:
        last_day_asked_for.append(end)
        kept = panel.dates <= pd.Timestamp(end)
        return data.Panel(
            panel.dates[kept],
            panel.names,
            panel.returns[kept],
            panel.cash[kept],
            panel.market[kept],
        )

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(settings, "PRACTICE", ("2016-09-01", "2017-12-31"))
    monkeypatch.setattr(settings, "TEST", ("2018-01-01", "2020-10-31"))
    monkeypatch.setattr(settings, "LOOKBACKS", (250,))
    monkeypatch.setattr(settings, "RESAMPLES", 200)
    monkeypatch.setattr(data, "load", load)
    monkeypatch.setattr(data, "hashes", lambda _: {"made up": "0"})
    monkeypatch.setattr(study, "git", lambda *args: "" if args[0] == "status" else "abc")
    check = study.check_method
    monkeypatch.setattr(
        study, "check_method", lambda x, days, **k: check(x, days, histories=4, resamples=50, **k)
    )

    study.main(["practice"])
    study.main(["method"])
    assert set(last_day_asked_for) == {"2017-12-31"}  # no step before the test sees a test day

    study.main(["test"])
    results = study.read(study.REPORTS / study.RESULTS)
    assert results["settings_commit"] == "abc"
    assert set(results["main_test"]) == set(rules.CHALLENGERS)
    with pytest.raises(SystemExit, match="scored once"):
        study.main(["test"])

    monkeypatch.setattr(verify, "rebuild_funds", lambda: [])  # it has a test of its own
    risk.main()
    with pytest.raises(SystemExit) as done:
        verify.main()
    assert done.value.code == 0
    assert "0 difference(s)" in capsys.readouterr().out

    plots.main()
    for name in ("leads.png", "growth.png", "risk_by_year.png"):
        assert (plots.FIGURES / name).stat().st_size > 10_000


def test_the_demo_prints_every_rule(capsys: pytest.CaptureFixture[str]) -> None:
    demo.main()
    out = capsys.readouterr().out
    assert all(rules.NAMES[r] in out for r in demo.SETTINGS)
