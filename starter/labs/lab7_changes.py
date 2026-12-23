"""Complete the TODOs, then run from the project root."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import ruptures as rpt

sys.path.insert(0, str(Path.cwd()))
from src.bridge import daily_totals, load_hourly


def best_split(values, minimum=6):
    # TODO: search all legal splits using cumulative sums. Return index and gain.
    return len(values)//2, 0.0


def calendar_residual(day):
    # TODO: construct intercept, weekday contrasts and annual harmonics.
    # Fit least squares and subtract the fitted calendar prediction.
    return day - day.mean()


def false_alarm_experiment():
    """Compare fresh stable paths against independently calibrated thresholds."""
    rng = np.random.default_rng(2027)

    def ar1():
        innovations = rng.normal(size=120)
        path = innovations.copy()
        for i in range(1, len(path)):
            path[i] = .8*path[i-1] + .6*innovations[i]
        return path

    def scores(generate):
        return np.array([best_split(generate())[1] for _ in range(500)])

    def report(label, values, threshold):
        flags = values > threshold
        rate = flags.mean()
        se = np.sqrt(rate*(1-rate)/len(flags))
        print(f"{label}: {flags.sum()}/{len(flags)} alarms; rate={rate:.3f}; MC SE={se:.5f}")

    def independent():
        return rng.normal(size=120)

    threshold = np.quantile(scores(independent), .95)
    report("Independent", scores(independent), threshold)
    report("AR(1), independent threshold", scores(ar1), threshold)
    ar_threshold = np.quantile(scores(ar1), .95)
    report("AR(1), recalibrated", scores(ar1), ar_threshold)


def main():
    hourly = load_hourly()
    day = daily_totals(hourly).set_index("date").sort_index()
    suspect = hourly.timestamp.between("2026-11-13", "2026-11-18 12:00")
    assert hourly.loc[suspect, "total"].eq(0).all()
    bad_dates = hourly.loc[suspect, "timestamp"].dt.normalize().unique()
    eligible = day.hours_missing.eq(0) & ~day.index.isin(bad_dates)
    print("Excluded days:", int((~eligible).sum()))
    residual = calendar_residual(day.loc[eligible, "total"])
    monthly = residual.resample("MS").mean()
    assert monthly.notna().all()
    y = monthly.to_numpy()
    k, gain = best_split(y)
    print("Unfinished single split:", monthly.index[k].date(), "gain:", gain)
    # TODO: verify the split independently using direct squared deviations.
    # TODO: report means, fit PELT with several penalties, omit the final endpoint.
    # TODO: refit the calendar independently under both inclusion rules.
    # Run the supplied simulation after implementing best_split.
    if gain > 0:
        false_alarm_experiment()
    else:
        print("Complete best_split before interpreting the false-alarm experiment.")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(monthly.index, y)
    ax.axvline(monthly.index[k], color="#D55E00", linestyle="--")
    ax.set(xlabel="Month", ylabel="Provisional residual", title="Unfinished starter")
    fig.tight_layout()
    Path("figs").mkdir(exist_ok=True)
    fig.savefig("figs/lab7_changes.png", dpi=150)


if __name__ == "__main__":
    main()
