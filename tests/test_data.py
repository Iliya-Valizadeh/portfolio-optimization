"""Reading the French library's files."""

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from portfolio_optimization import data, settings


def make_files(folder: Path, missing: bool = False) -> None:
    names = [f"I{i}" for i in range(settings.INDUSTRIES)]
    days = pd.bdate_range("1969-12-29", "1970-03-31")
    rows = [f"{d:%Y%m%d}," + ",".join("  1.00" for _ in names) for d in days]
    if missing:
        rows[10] = rows[10].replace("1.00", "-99.99", 1)
    top = ["Made up", "", "  Average Value Weighted Returns -- Daily", "," + ",".join(names)]
    end = ["", "  Average Equal Weighted Returns -- Daily", "," + ",".join(names), rows[0]]
    factors = [f"{d:%Y%m%d},  0.50,  0.00,  0.00,  0.02" for d in days]
    months = ["196912,1,0,0,  0.60", "197001,1,0,0,  0.42", "197002,1,0,0,  0.40"]
    months += ["197003,1,0,0,  0.44", "", " Annual Factors", ",Mkt-RF,SMB,HML,RF", "1970,1,0,0,6"]
    head = ["Made up", "", ",Mkt-RF,SMB,HML,RF"]
    for name, lines in {
        "ff49.zip": top + rows + end,
        "ff3_daily.zip": head + factors,
        "ff3_monthly.zip": head + months,
    }.items():
        with zipfile.ZipFile(folder / name, "w") as z:
            z.writestr("table.csv", "\n".join(lines))


def test_load_reads_the_first_table_and_cuts_the_years(tmp_path: Path) -> None:
    make_files(tmp_path)
    p = data.load(tmp_path, "1970-02-27")
    assert str(p.dates[0].date()) == "1970-01-01" and str(p.dates[-1].date()) == "1970-02-27"
    assert p.returns.shape == (len(p.dates), settings.INDUSTRIES)
    np.testing.assert_allclose(p.returns, 0.01)
    np.testing.assert_allclose(p.market, 0.005 + p.cash)


def test_bills_compound_to_the_monthly_return(tmp_path: Path) -> None:
    make_files(tmp_path)
    p = data.load(tmp_path, "1970-03-31")
    january = p.dates.month == 1
    assert np.prod(1 + p.cash[january]) == pytest.approx(1.0042)


def test_a_missing_day_stops_the_run(tmp_path: Path) -> None:
    make_files(tmp_path, missing=True)
    with pytest.raises(ValueError, match="missing"):
        data.load(tmp_path, "1970-03-31")


def test_the_one_known_gap_gets_the_average_of_the_others(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_files(tmp_path, missing=True)
    raw = data.read_table(tmp_path / "ff49.zip", 8, "Average Value Weighted Returns -- Daily")
    day = raw.index[raw["I0"].isna()][0]
    monkeypatch.setattr(data, "KNOWN_GAPS", [(day, "I0")])
    p = data.load(tmp_path, "1970-03-31")
    assert p.returns[p.dates.get_loc(day), 0] == pytest.approx(0.01)


def test_hashes_name_every_file(tmp_path: Path) -> None:
    make_files(tmp_path)
    data.download(tmp_path)  # the files are there, so nothing is fetched
    assert set(data.hashes(tmp_path)) == set(data.FILES)
