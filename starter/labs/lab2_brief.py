"""Lab 2, Part 1: the row ledger. Fill in the four unfinished lines.

Run from the project root:  uv run python labs/lab2_brief.py
A ledger says how many rows enter each step and how many leave it.
You will compare the agent's output with these numbers in Part 3.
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
        "hourly rows with a NULL count": None,   # TODO: count the NULLs in hourly["total"]
        "dates after daily_totals": len(daily),
        "dates with missing hours": None,        # TODO: how many rows of daily have hours_missing > 0?
        "dates with a total of 0": None,         # TODO: how many rows of daily have total == 0?
        "rows after the join": len(joined),
        "dates without weather": None,           # TODO: use the _merge column of joined
    }


if __name__ == "__main__":
    for name, value in ledger(load_hourly(), load_weather()).items():
        print(f"{name:32s} {'not filled in yet' if value is None else value}")
