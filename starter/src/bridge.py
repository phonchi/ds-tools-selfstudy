"""Load the course snapshot. Used by the labs from week 1 on."""
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def load_hourly():
    """Hourly counts: timestamp, total, nb, sb. Missing counts stay missing."""
    return pd.read_csv(RAW / "fremont_hourly.csv", parse_dates=["timestamp"])


def load_weather():
    """Daily weather: date, tmax_c, tmin_c, precip_mm, wind_kmh."""
    return pd.read_csv(RAW / "weather_daily.csv", parse_dates=["date"])


def daily_totals(hourly):
    """One row per day: date, total, hours_missing."""
    g = hourly.groupby(hourly["timestamp"].dt.normalize())["total"]
    out = pd.DataFrame({"total": g.sum(min_count=1), "hours_missing": g.apply(lambda s: int(s.isna().sum()))})
    return out.rename_axis("date").reset_index()
