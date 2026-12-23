"""Daily returns of 49 US industries, the whole market and Treasury bills. All free and public."""

from __future__ import annotations

import hashlib
import re
import subprocess
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from portfolio_optimization import settings

Array = NDArray[np.float64]

LIBRARY = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "ff49.zip": LIBRARY + "49_Industry_Portfolios_daily_CSV.zip",
    "ff3_daily.zip": LIBRARY + "F-F_Research_Data_Factors_daily_CSV.zip",
    "ff3_monthly.zip": LIBRARY + "F-F_Research_Data_Factors_CSV.zip",
}
# The only missing cell since 1970. It gets the average of the other 48 industries that day.
KNOWN_GAPS = [(pd.Timestamp("1971-03-11"), "Softw")]


@dataclass(frozen=True)
class Panel:
    """One row per trading day. Returns are fractions, so 0.01 is 1%."""

    dates: pd.DatetimeIndex
    names: list[str]
    returns: Array
    cash: Array
    market: Array


def download(folder: Path) -> None:
    """Fetch the raw files that are not there yet."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        if not (folder / name).exists():
            subprocess.run(
                ["curl", "-sL", "-m", "60", "--retry", "3", "-A", "Mozilla/5.0"]
                + ["-o", str(folder / name), url],
                check=True,
            )


def hashes(folder: Path) -> dict[str, str]:
    """The SHA-256 of each raw file, so a rerun can tell if the library changed."""
    return {n: hashlib.sha256((folder / n).read_bytes()).hexdigest() for n in FILES}


def read_table(path: Path, digits: int, after: str = "") -> pd.DataFrame:
    """The first table in a French file whose dates have `digits` digits.

    Files hold several tables. `after` is the heading to look for first.
    """
    with zipfile.ZipFile(path) as z:
        lines = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    top = next(i for i, line in enumerate(lines) if after in line)
    head = next(i for i in range(top, len(lines)) if lines[i].startswith(","))
    names = [x.strip() for x in lines[head].split(",")[1:]]
    row = re.compile(rf"\s*\d{{{digits}}},")
    rows: list[list[str]] = []
    for line in lines[head + 1 :]:
        if not row.match(line):
            break
        rows.append(line.split(","))
    fmt = "%Y%m%d" if digits == 8 else "%Y%m"
    index = pd.to_datetime([r[0].strip() for r in rows], format=fmt)
    table = pd.DataFrame([[float(x) for x in r[1:]] for r in rows], index=index, columns=names)
    return table.where(table > -99)


def daily_cash(monthly: pd.Series, dates: pd.DatetimeIndex) -> Array:
    """Spread each month's bill return evenly over that month's trading days."""
    month = pd.Series(dates.to_period("M"), index=dates)
    days = month.map(month.value_counts()).to_numpy(float)
    rate = month.map(
        pd.Series(monthly.to_numpy(float), index=pd.DatetimeIndex(monthly.index).to_period("M"))
    )
    if rate.isna().any():
        raise ValueError("a month has no Treasury bill return")
    return np.asarray((1 + rate.to_numpy(float) / 100) ** (1 / days) - 1, dtype=float)


def load(folder: Path, end: str) -> Panel:
    """Everything from DATA_START to `end`. Later days are dropped before anything is computed."""
    r = read_table(folder / "ff49.zip", 8, "Average Value Weighted Returns -- Daily")
    r = r.loc[settings.DATA_START : end]
    f = read_table(folder / "ff3_daily.zip", 8).loc[settings.DATA_START : end]
    if r.shape[1] != settings.INDUSTRIES:
        raise ValueError(f"expected {settings.INDUSTRIES} industries, found {r.shape[1]}")
    for day, name in KNOWN_GAPS:
        if day in r.index and name in r.columns:
            r.loc[day, name] = r.loc[day].drop(name).mean()
    if r.isna().to_numpy().any():
        raise ValueError("an industry has a missing day")
    if not r.index.equals(f.index) or not r.index.is_monotonic_increasing or r.index.has_duplicates:
        raise ValueError("the dates of the two files do not match")
    dates = pd.DatetimeIndex(r.index)
    bills = read_table(folder / "ff3_monthly.zip", 6)["RF"]
    cash = daily_cash(bills, dates)
    market = f["Mkt-RF"].to_numpy(float) / 100 + cash
    return Panel(dates, list(r.columns), r.to_numpy(float) / 100, cash, market)
