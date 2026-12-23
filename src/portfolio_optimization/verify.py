"""Rebuild every published test number from the committed daily results. No download, no rerun."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

from portfolio_optimization import risk, study


def differences(old: Any, new: Any, where: str = "") -> list[str]:
    """Every place where two results differ by more than rounding."""
    if isinstance(old, dict) and isinstance(new, dict):
        if old.keys() != new.keys():
            return [f"{where}: different entries"]
        return [d for k in old for d in differences(old[k], new[k], f"{where}/{k}")]
    if isinstance(old, list | tuple) and isinstance(new, list | tuple):
        if len(old) != len(new):
            return [f"{where}: different length"]
        pairs = enumerate(zip(old, new, strict=True))
        return [d for i, (a, b) in pairs for d in differences(a, b, f"{where}/{i}")]
    if isinstance(old, float) or isinstance(new, float):
        same = None not in (old, new) and math.isclose(old, new, rel_tol=1e-4, abs_tol=2e-5)
        return [] if same else [f"{where}: {old} is now {new}"]
    return [] if old == new else [f"{where}: {old} is now {new}"]


def rebuild(folder: Path = study.REPORTS) -> list[str]:
    paths, market = study.load_paths(folder)
    fresh = study.summarize(paths, market)
    published = study.read(folder / study.RESULTS)
    found = differences({k: published[k] for k in fresh}, fresh)
    return found + differences(study.read(folder / risk.RISK), risk.from_reports(folder), "risk")


def main() -> None:
    found = rebuild()
    for line in found:
        print(line)
    print(f"verify: {len(found)} difference(s) from {study.RESULTS} and {risk.RISK}")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
