"""Reproduce a monthly change-point analysis from the project root."""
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
    y = np.asarray(values, dtype=float)
    y = y - y.mean()
    k = np.arange(minimum, len(y) - minimum + 1)
    s = np.r_[0, np.cumsum(y)]
    gain = s[k]**2/k + (s[-1]-s[k])**2/(len(y)-k)
    return int(k[gain.argmax()]), float(gain.max())


def calendar_residual(day):
    idx = day.index
    phase = 2*np.pi*(idx.day_of_year.to_numpy()-1)/365.2425
    weekday = idx.day_of_week.to_numpy()
    design = np.column_stack(
        [np.ones(len(day))]
        + [(weekday == j).astype(float) for j in range(1, 7)]
        + [f(k*phase) for k in (1, 2, 3) for f in (np.sin, np.cos)]
    )
    coef = np.linalg.lstsq(design, day.to_numpy(), rcond=None)[0]
    return pd.Series(day.to_numpy()-design@coef, index=idx)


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
    complete = calendar_residual(day.loc[day.hours_missing.eq(0), "total"])
    print("November residual, complete days:", round(complete.resample("MS").mean().iloc[-1], 1))
    print("November residual, outage excluded:", round(monthly.iloc[-1], 1))
    assert monthly.notna().all()
    y = monthly.to_numpy()
    k, gain = best_split(y)
    direct = [
        ((y[:j]-y[:j].mean())**2).sum() + ((y[j:]-y[j:].mean())**2).sum()
        for j in range(6, len(y)-5)
    ]
    assert k == 6 + int(np.argmin(direct))
    print("Single split:", monthly.index[k].date(), "gain:", round(gain))
    print("Segment means:", round(y[:k].mean()), round(y[k:].mean()))
    model = rpt.Pelt(model="l2", min_size=6, jump=1).fit(y/y.std())
    for penalty in (5, 10, 20):
        ends = model.predict(pen=penalty)
        print("Penalty", penalty, "dates", [str(monthly.index[j].date()) for j in ends[:-1]])
    false_alarm_experiment()
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(monthly.index, y, label="Monthly residual")
    ax.axvline(monthly.index[k], color="#D55E00", linestyle="--", label="Single split")
    ax.set(xlabel="Month", ylabel="Mean daily residual")
    ax.legend()
    fig.tight_layout()
    Path("figs").mkdir(exist_ok=True)
    fig.savefig("figs/lab7_changes.png", dpi=150)


if __name__ == "__main__":
    main()
