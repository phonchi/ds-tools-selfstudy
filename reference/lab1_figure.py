"""Compare weekday and weekend counts by hour for 2019."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Run from the student's project root or copy into labs/.
sys.path.insert(0, str(Path.cwd()))
from src.bridge import load_hourly

YEAR = 2019


def make_summary():
    hourly = load_hourly()
    hourly = hourly[hourly["timestamp"].dt.year == YEAR]
    weekend = hourly["timestamp"].dt.day_of_week >= 5
    return hourly.groupby(
        [hourly["timestamp"].dt.hour, weekend]
    )["total"].agg(["sum", "count"]).sort_index()


def make_profile():
    summary = make_summary()
    profile = summary["sum"] / summary["count"]
    return profile.unstack().rename(columns={False: "weekday", True: "weekend"})


def summary_checksum():
    import hashlib

    summary = make_summary()
    payload = "\n".join(
        f"{hour},{int(flag)},{int(row['sum'])},{int(row['count'])}"
        for (hour, flag), row in summary.iterrows()
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main():
    profile = make_profile()
    ax = profile.plot(figsize=(8, 4), marker="o")
    ax.set(
        title=f"Fremont Bridge, {YEAR}",
        xlabel="hour of day",
        ylabel="mean recorded count per hour",
        ylim=(0, None),
    )
    plt.tight_layout()
    plt.savefig("figs/lab1.png", dpi=150)
    plt.close()
    print(profile.loc[[8, 17]].round(1))


if __name__ == "__main__":
    main()
