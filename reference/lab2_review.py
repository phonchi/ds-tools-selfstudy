"""Lab 2, Part 2, reference: what each of the five planted mistakes does, in numbers.

In the course repository, from starter/:   uv run python ../reference/lab2_review.py
From a student's bridge-lab:               uv run python ../course-download/reference/lab2_review.py
Everything is computed from the raw data, not from the patched script.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from src.bridge import daily_totals, load_hourly, load_weather

WET_MM = 1.0


def gap(table):
    wet = table.loc[table["precip_mm"] >= WET_MM, "total"]
    dry = table.loc[table["precip_mm"] < WET_MM, "total"]
    return round(wet.mean() - dry.mean(), 1)


def review(hourly, weather):
    correct = daily_totals(hourly).merge(weather, on="date", how="left", validate="one_to_one")
    print("correct table:", len(correct), "dates,", int(correct["hours_missing"].sum()),
          "hours missing, wet minus dry", gap(correct))

    filled = daily_totals(hourly.fillna(0)).merge(weather, on="date", how="left")
    print("\n1 NULL filled with 0")
    print("  hours missing:", int(correct["hours_missing"].sum()), "->", int(filled["hours_missing"].sum()))
    print("  dates flagged as incomplete:", int((correct["hours_missing"] > 0).sum()), "->",
          int((filled["hours_missing"] > 0).sum()))
    print("  wet minus dry:", gap(filled), "(unchanged, so the gap cannot reveal this mistake)")

    late = weather.assign(precip_mm=weather["precip_mm"].shift(-1))
    shifted = daily_totals(hourly).merge(late, on="date", how="left")
    # Compare only dates that have a rain value in both tables. After the shift the
    # last date has none: it belongs to neither group, so it has not "moved".
    valid = shifted["precip_mm"].notna() & correct["precip_mm"].notna()
    changed = int((shifted["precip_mm"] != correct["precip_mm"])[valid].sum())
    moved = int(((shifted["precip_mm"] >= WET_MM) != (correct["precip_mm"] >= WET_MM))[valid].sum())
    print("\n2 rain taken from the next day")
    print("  dates whose rain value changed:", changed, "of", int(valid.sum()), "with rain in both tables")
    print("  dates that moved between wet and dry:", moved)
    print("  dates left without any rain value:", int(shifted["precip_mm"].isna().sum()))
    print("  wet minus dry:", gap(correct), "->", gap(shifted))

    kept = correct[correct["total"] > 0]
    gone = correct[~(correct["total"] > 0)]
    print("\n3 only total > 0 kept")
    print("  dates:", len(correct), "->", len(kept))
    print("  removed:", ", ".join(gone["date"].dt.strftime("%Y-%m-%d")))
    print("  wet minus dry:", gap(correct), "->", gap(kept))

    print("\n4 total / 24 on an axis labelled 'Recorded daily count'")
    print("  largest plotted value:", correct["total"].max(), "->", round(correct["total"].max() / 24, 1))

    print("\n5 the number of dates is a constant in the print")
    print("  printed: 5172   real rows after mistake 3:", len(kept))

    both = daily_totals(hourly.fillna(0)).merge(late, on="date", how="left")
    both = both[both["total"] > 0]
    print("\nall five together, as the patched script prints it")
    print("  dates: 5172 (real:", str(len(both)) + ")")
    print("  hours missing:", int(both["hours_missing"].sum()))
    print("  wet minus dry:", gap(both))


def stratified_gap(table):
    """Optional challenge: wet minus dry inside each calendar month, and the mean of the monthly
    gaps weighted by the number of wet days. Nothing is rounded here."""
    import pandas as pd

    rows = []
    for month, part in table.groupby(table["date"].dt.month):
        wet = part["precip_mm"] >= WET_MM
        rows.append({"month": month, "days": len(part), "wet_days": int(wet.sum()),
                     "gap": part.loc[wet, "total"].mean() - part.loc[~wet, "total"].mean()})
    by_month = pd.DataFrame(rows)
    weighted = (by_month["gap"] * by_month["wet_days"]).sum() / by_month["wet_days"].sum()
    return by_month, weighted


def extension(hourly, weather):
    """Optional challenge, parts (a) to (c). Part (d), the eight-day test, is in reference/lab2_test.py.

    (b) Rain is unevenly spread over the year: 240 of the 434 January days are wet, and
    47 of the 434 July days. Winter is therefore overrepresented among the wet days and summer
    among the dry days, and summer days are busier whatever the weather. Inside a month both
    groups share the season, so that part of the difference disappears.

    (c) The weighted number can be read as an effect of rain on the days that were wet if,
    inside a month, the dry days show what the wet days would have counted without rain.
    That needs a defined exposure (1 mm over the whole day, whenever it fell), dry days that
    are comparable with the wet days of the same month, and enough dry days in every month.
    Reasons for doubt: temperature, daylight and calendar effects such as weekdays and
    holidays may still differ between wet and dry days of the same month, and the level
    of cycling changed over fourteen years.
    """
    table = daily_totals(hourly).merge(weather, on="date", how="left", validate="one_to_one")
    by_month, weighted = stratified_gap(table)
    print("\nOptional challenge: wet minus dry inside each month")
    for row in by_month.itertuples():
        print(f"  month {row.month:2d}: {row.wet_days:3d} wet days of {row.days}, gap {row.gap:8.1f}")
    print("  all days together:", gap(table))
    print("  mean of the monthly gaps, weighted by the number of wet days:", round(weighted, 4))
    return by_month, weighted


if __name__ == "__main__":
    h, w = load_hourly(), load_weather()
    review(h, w)
    extension(h, w)
