"""Lab 2, Part 2: measure what each planted mistake does. Fill in the unfinished lines.

Run from the project root:  uv run python labs/lab2_review.py
Compute everything from the raw data, not from the patched script, so that your
numbers do not depend on the code you are reviewing.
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

    # TODO 1: the patch fills NULL with 0. How many missing hours does the table report then?
    # TODO 2: the patch shifts precip_mm by one row. On how many dates does the rain change,
    #         how many dates move between wet and dry, and how many are left without rain?
    #         What is the gap with the shifted rain?
    # TODO 3: the patch keeps only total > 0. Which dates leave the table?
    # TODO 4: the patch plots total / 24. What is the largest plotted value, and what should it be?
    # TODO 5: the patch prints a fixed number of dates. What is the real number of rows?
    # TODO 6: apply all five changes together. What does the patched script print?


if __name__ == "__main__":
    review(load_hourly(), load_weather())
