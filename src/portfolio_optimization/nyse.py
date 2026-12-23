"""Trading days of the New York Stock Exchange, worked out ahead of time."""

from __future__ import annotations

import pandas as pd
from dateutil.relativedelta import MO, TH
from pandas.tseries.holiday import (
    AbstractHolidayCalendar,
    GoodFriday,
    Holiday,
    nearest_workday,
    sunday_to_monday,
)

# Days when the exchange closed without a yearly rule: a storm and two days of mourning. When it
# happens again, the live job stops because a day has no prices. Add the day here to go on.
CLOSED = ("2012-10-29", "2012-10-30", "2018-12-05", "2025-01-09")


class _Holidays(AbstractHolidayCalendar):
    rules = [
        # New Year's Day on a Saturday is not moved to the Friday before.
        Holiday("New Year", month=1, day=1, observance=sunday_to_monday),
        Holiday("Martin Luther King", month=1, day=1, offset=pd.DateOffset(weekday=MO(3))),
        Holiday("Presidents", month=2, day=1, offset=pd.DateOffset(weekday=MO(3))),
        GoodFriday,
        Holiday("Memorial", month=5, day=31, offset=pd.DateOffset(weekday=MO(-1))),
        Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
        Holiday("Independence", month=7, day=4, observance=nearest_workday),
        Holiday("Labor", month=9, day=1, offset=pd.DateOffset(weekday=MO(1))),
        Holiday("Thanksgiving", month=11, day=1, offset=pd.DateOffset(weekday=TH(4))),
        Holiday("Christmas", month=12, day=25, observance=nearest_workday),
    ]


def trading_days(start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
    """Every trading day from `start` to `end`."""
    closed = _Holidays().holidays(start, end).union(pd.DatetimeIndex(CLOSED))
    return pd.bdate_range(start, end).difference(closed)


def last_two(month: pd.Period) -> tuple[pd.Timestamp, pd.Timestamp]:
    """The second to last and the last trading day of a month."""
    days = trading_days(month.start_time.normalize(), month.end_time.normalize())
    return days[-2], days[-1]
