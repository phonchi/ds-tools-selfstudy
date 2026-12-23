"""Lab 1: mean recorded counts by hour, weekdays against weekends."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.bridge import load_hourly

YEAR = 2025  # TODO: choose a complete calendar year.

def make_summary():
    d = load_hourly()
    d = d[d["timestamp"].dt.year == YEAR]
    # TODO: choose weekday/weekend or the season grouping described in the lab.
    weekend = d["timestamp"].dt.day_of_week >= 5
    return d.groupby(
        [d["timestamp"].dt.hour, weekend]
    )["total"].agg(["sum", "count"]).sort_index()


def make_profile():
    summary = make_summary()
    return (summary["sum"] / summary["count"]).unstack().rename(
        columns={False: "weekday", True: "weekend"}
    )


def main():
    profile = make_profile()
    ax = profile.plot(figsize=(8, 4), marker="o")
    ax.set(title=f"Fremont Bridge, {YEAR}", xlabel="hour of day",
           ylabel="mean recorded count per hour", ylim=(0, None))
    plt.tight_layout()
    plt.savefig("figs/lab1.png", dpi=150)
    plt.close()
    # TODO: print the numerical claim used in your README.
    print(profile.loc[[8, 17]].round(1))


if __name__ == "__main__":
    main()
