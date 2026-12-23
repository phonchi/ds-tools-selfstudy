"""Run from starter/: uv run pytest ../reference/lab1_test.py -q"""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from lab1_figure import make_profile, summary_checksum


def test_profile():
    sums = defaultdict(int)
    counts = defaultdict(int)
    with Path("data/raw/fremont_hourly.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            stamp = datetime.fromisoformat(row["timestamp"])
            if stamp.year == 2019 and row["total"]:
                key = stamp.hour, "weekend" if stamp.weekday() >= 5 else "weekday"
                sums[key] += int(row["total"])
                counts[key] += 1
    profile = make_profile()
    assert profile.shape == (24, 2)
    for (hour, group), total in sums.items():
        assert abs(profile.loc[hour, group] - total / counts[hour, group]) < 1e-9
    assert (sums[8, "weekday"], counts[8, "weekday"]) == (140765, 261)


def test_summary_checksum():
    assert summary_checksum() == (
        "2322c8db3bb0902913e573bb6f3a7df9ff842ef1ad394edf4c578691dfbe176b"
    )
