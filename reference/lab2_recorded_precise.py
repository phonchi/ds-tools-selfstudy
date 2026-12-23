# Recorded run, December 2026: written by OpenCode 2.6.7 with opencode/big-pickle from the
# reference brief of Lab 2, in a clean clone. Unchanged below this comment. It is a record
# to review, not a model answer. To run it, copy it to labs/rain_experiment.py in a clone.
"""Rain and cycling. Run from the project root."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.bridge import daily_totals, load_hourly, load_weather

FIGS = ROOT / "figs"


def main():
    daily = daily_totals(load_hourly())
    weather = load_weather()[["date", "precip_mm"]]
    df = daily.merge(weather, on="date", validate="one_to_one")

    wet = df["precip_mm"] >= 1.0
    wet_minus_dry = df.loc[wet, "total"].mean() - df.loc[~wet, "total"].mean()

    print(f"dates: {len(df)}")
    print(f"hours missing: {int(df['hours_missing'].sum())}")
    print(f"wet - dry mean daily count: {wet_minus_dry:.2f} cyclists/day")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(df["precip_mm"], df["total"], s=10, alpha=0.4)
    ax.set_xlabel("Precipitation (mm)")
    ax.set_ylabel("Recorded daily count (cyclists/day)")
    ax.set_title("Fremont Bridge daily count vs. precipitation")
    fig.tight_layout()
    FIGS.mkdir(exist_ok=True)
    fig.savefig(FIGS / "rain_experiment.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
