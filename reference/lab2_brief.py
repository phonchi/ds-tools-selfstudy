"""Lab 2, Part 1, reference: the row ledger.

In the course repository, from starter/:   uv run python ../reference/lab2_brief.py
From a student's bridge-lab:               uv run python ../course-download/reference/lab2_brief.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from src.bridge import daily_totals, load_hourly, load_weather


def ledger(hourly, weather):
    daily = daily_totals(hourly)
    joined = daily.merge(weather, on="date", how="left", validate="one_to_one", indicator=True)
    return {
        "hourly rows": len(hourly),
        "hourly rows with a NULL count": int(hourly["total"].isna().sum()),
        "dates after daily_totals": len(daily),
        "dates with missing hours": int((daily["hours_missing"] > 0).sum()),
        "dates with a total of 0": int((daily["total"] == 0).sum()),
        "rows after the join": len(joined),
        "dates without weather": int((joined["_merge"] != "both").sum()),
    }


if __name__ == "__main__":
    for name, value in ledger(load_hourly(), load_weather()).items():
        print(f"{name:32s} {value}")
