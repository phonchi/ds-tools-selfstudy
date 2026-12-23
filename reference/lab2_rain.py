"""Lab 2: recorded daily counts on wet and dry days.

Run from the project root:  uv run python labs/lab2_rain.py
This file is correct. labs/lab2_patch.diff is a patch against it with five planted mistakes.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.bridge import daily_totals, load_hourly, load_weather

WET_MM = 1.0  # a day is wet when precip_mm >= WET_MM


def construct(hourly, weather):
    """One row per calendar date: total, hours_missing and the weather of that date."""
    daily = daily_totals(hourly)
    result = daily.merge(weather, on="date", how="left", validate="one_to_one")
    return result


def gap(result):
    """Mean daily total on wet days minus mean daily total on dry days."""
    wet = result.loc[result["precip_mm"] >= WET_MM, "total"]
    dry = result.loc[result["precip_mm"] < WET_MM, "total"]
    return wet.mean() - dry.mean()


def plot(result):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(result["precip_mm"], result["total"], s=6, alpha=0.25)
    ax.set(xlabel="Precipitation on the same date (mm)", ylabel="Recorded daily count")
    fig.savefig("figs/lab2_rain.png", dpi=120)
    plt.close(fig)


def main():
    result = construct(load_hourly(), load_weather())
    print("dates:", len(result))
    print("hours missing:", int(result["hours_missing"].sum()))
    print("wet minus dry:", round(gap(result), 1))
    plot(result)


if __name__ == "__main__":
    main()
