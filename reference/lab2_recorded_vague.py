# Recorded run, December 2026: written by OpenCode 2.6.7 with opencode/big-pickle from the
# one-sentence brief of Lab 2 ("Make a plot of rain and cycling. Write the code in
# labs/rain_experiment.py."), in a clean clone. Unchanged below this comment. It is a record
# to review, not a model answer. To run it, copy it to labs/rain_experiment.py in a clone.
"""Rain and cycling. Run from the project root."""

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bridge import daily_totals, load_hourly, load_weather


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    figs = root / "figs"
    clean = root / "data" / "clean"
    figs.mkdir(exist_ok=True)
    clean.mkdir(exist_ok=True)

    hourly = load_hourly()
    weather = load_weather()
    daily = daily_totals(hourly)

    # Merge daily cycling totals with daily weather (one row per date).
    merged = daily.merge(weather, on="date", how="inner")

    n_merged = len(merged)
    missing_total = int(merged["total"].isna().sum())
    missing_precip = int(merged["precip_mm"].isna().sum())
    missing_either = int((merged["total"].isna() | merged["precip_mm"].isna()).sum())

    # Drop rows missing the values needed for the plot; no filling/imputation.
    plot_df = merged.dropna(subset=["total", "precip_mm"]).copy()
    n_dropped = n_merged - len(plot_df)

    # Save the merged daily dataset for reuse.
    out_csv = clean / "daily_rain_cycling.csv"
    merged.to_csv(out_csv, index=False)

    # Simple rain categories for comparison.
    plot_df["rain"] = plot_df["precip_mm"] > 0
    dry = plot_df.loc[~plot_df["rain"], "total"]
    wet = plot_df.loc[plot_df["rain"], "total"]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)

    # Left: relationship between precipitation and daily ridership.
    ax = axes[0]
    ax.scatter(plot_df["precip_mm"], plot_df["total"], s=10, alpha=0.25, color="tab:blue", label="Days")
    # Binned mean to show trend without fitting a model.
    bins = [0, 0.1, 1, 5, 10, 20, 50, plot_df["precip_mm"].max() + 0.1]
    plot_df["precip_bin"] = pd.cut(plot_df["precip_mm"], bins=bins, include_lowest=True)
    binned = plot_df.groupby("precip_bin", observed=True).agg(
        precip_mean=("precip_mm", "mean"),
        total_mean=("total", "mean"),
        n=("total", "size"),
    )
    binned = binned[binned["n"] >= 10]  # show bins with enough support
    ax.plot(binned["precip_mean"], binned["total_mean"], color="tab:red", marker="o", linewidth=1.5, label="Binned mean (n>=10)")
    ax.set_xlabel("Precipitation (mm)")
    ax.set_ylabel("Daily bicycle crossings")
    ax.set_title("Rain vs. cycling (daily)")
    ax.legend(frameon=False, fontsize=8)

    # Right: distribution on dry vs rainy days.
    ax = axes[1]
    ax.boxplot([dry, wet], tick_labels=["Dry (0 mm)", "Rain (>0 mm)"], showfliers=False)
    ax.set_ylabel("Daily bicycle crossings")
    ax.set_title("Ridership by rain condition")
    ax.text(0.98, 0.02, f"Dry n={len(dry):,}\nRain n={len(wet):,}", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=8)

    fig.suptitle("Fremont Bridge cycling and precipitation", fontsize=11)
    out_fig = figs / "rain_cycling.png"
    fig.savefig(out_fig, dpi=150)
    plt.close(fig)

    print(f"Merged rows (daily): {n_merged}")
    print(f"Missing total: {missing_total} (days with no usable hourly total; kept in CSV, excluded from plot)")
    print(f"Missing precip_mm: {missing_precip} (kept in CSV, excluded from plot)")
    print(f"Dropped from plot (missing total or precip_mm): {n_dropped}")
    print(f"No values filled or changed; drop reason: missing data cannot be plotted reliably.")
    print(f"Wrote {out_csv.relative_to(root)}")
    print(f"Wrote {out_fig.relative_to(root)}")


if __name__ == "__main__":
    main()
