"""Lab 5: fourteen features proposed by an assistant for "predict the total of a day".

Each row belongs to the day that we want to predict. The forecast is issued at 00:05
on that day, just after the complete total of the day before has arrived.
Some of these features could not be known at that moment, or nobody can show that they
were. Find them.
"""
import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar


def proposals(day, hourly):
    """day: table indexed by date with total, tmax_c, tmin_c, precip_mm, wind_kmh."""
    t = day["total"]
    i = day.index
    f = pd.DataFrame(index=i)
    f["yesterday"] = t.shift(1)
    f["last_week"] = t.shift(7)
    f["mean_7"] = t.rolling(7).mean()
    f["mean_28"] = t.shift(1).rolling(28).mean()
    f["change"] = t.diff()
    f["change_yesterday"] = t.shift(1).diff()
    f["month_level"] = t.groupby([i.year, i.month]).transform("mean")
    f["weekday_level"] = t.groupby(i.day_of_week).transform("mean")
    f["weekend"] = (i.day_of_week >= 5).astype(int)
    f["holiday"] = i.isin(USFederalHolidayCalendar().holidays(i[0], i[-1])).astype(int)
    f["season_cos"] = np.cos(2 * np.pi * i.day_of_year / 365.25)
    f["rain"] = day["precip_mm"]
    f["rain_yesterday"] = day["precip_mm"].shift(1)
    h = hourly["timestamp"].dt.hour
    early = hourly[h.between(6, 8)]
    f["early_riders"] = early.groupby(early["timestamp"].dt.normalize())["total"].sum(min_count=1)
    return f
