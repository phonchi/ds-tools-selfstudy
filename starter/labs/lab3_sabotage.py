"""Plant three defects in a copy of the snapshot and store the answer separately.

  uv run python labs/lab3_sabotage.py --mystery 3                   the program chooses
  uv run python labs/lab3_sabotage.py duplicate absent negative     you choose
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/fremont_hourly.csv")
COUNTS = ["total", "nb", "sb"]
MENU = ("duplicate", "absent", "negative", "imbalance", "zero_run", "partial_null")
# Hours used when you choose the classes yourself: disjoint, so no defect hides another.
FIXED = {
    "duplicate": ["2025-01-10 12:00"],
    "absent": ["2025-02-10 12:00"],
    "negative": ["2025-03-10 12:00"],
    "imbalance": ["2025-04-10 12:00"],
    "zero_run": [str(h) for h in pd.date_range("2025-05-10", "2025-05-11 23:00", freq="h")],
    "partial_null": ["2025-06-10 12:00"],
}


def plant(frame, defect, hours):
    """Return a copy of frame with one class of defect at the given hours."""
    d = frame.copy()
    rows = pd.to_datetime(d.timestamp).isin(pd.to_datetime(hours))
    if defect == "duplicate":
        return pd.concat([d, d[rows]]).sort_values("timestamp", kind="stable")
    if defect == "absent":
        return d[~rows].copy()
    if defect == "negative":
        d.loc[rows, COUNTS] = -d.loc[rows, COUNTS]
    if defect == "imbalance":
        d.loc[rows, "total"] += 7
    if defect == "zero_run":
        d.loc[rows, COUNTS] = 0
    if defect == "partial_null":
        d.loc[rows, "nb"] = float("nan")
    return d


def mystery_plan(raw, seed):
    """Choose three classes, each with its own year, hours and size."""
    rng = random.Random(seed)
    classes = rng.sample(MENU, 3)
    years = rng.sample(range(2013, 2026), 3)  # different years: the defects cannot meet
    times = pd.to_datetime(raw.timestamp)
    positive = raw[COUNTS].gt(0).all(axis=1)
    observed = raw[COUNTS].notna().all(axis=1)
    plan = {}
    for defect, year in zip(classes, years):
        rows = raw.index[times.dt.year.eq(year)]
        if defect == "zero_run":
            while True:
                size = rng.randint(30, 90)
                first = rng.randrange(rows[0] + 1, rows[-1] - size)
                last = first + size - 1
                # Traffic just before and after, and no unavailable hour inside.
                if positive[first - 1] and positive[last + 1] and observed[first:last + 1].all():
                    break
            chosen = range(first, last + 1)
        else:
            chosen = sorted(rng.sample(list(rows[positive[rows]]), rng.randint(1, 5)))
        plan[defect] = [str(times[i]) for i in chosen]
    return plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("defects", nargs="*", help="three classes from: " + ", ".join(MENU))
    parser.add_argument("--mystery", type=int, metavar="N", help="let seed N choose the defects")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    raw = pd.read_csv(RAW)
    if args.mystery is not None:
        if args.defects:
            parser.error("give either --mystery N or three classes, not both")
        plan = mystery_plan(raw, args.mystery)
        folder = args.output_dir or Path(f"data/clean/mystery_{args.mystery}")
    else:
        if len(set(args.defects) & set(MENU)) != 3 or len(args.defects) != 3:
            parser.error("choose three distinct classes from: " + ", ".join(MENU))
        plan = {defect: FIXED[defect] for defect in args.defects}
        folder = args.output_dir or Path("data/clean/my_choice")
    changed = raw
    for defect, hours in plan.items():
        changed = plant(changed, defect, hours)
    folder.mkdir(parents=True, exist_ok=True)
    csv, answer = folder / "sabotaged.csv", folder / "lab3_answer.json"
    changed.to_csv(csv, index=False)
    answer.write_text(json.dumps({
        "sha256": hashlib.sha256(csv.read_bytes()).hexdigest(),
        "defects": {defect: {"hours": len(hours), "first": hours[0], "last": hours[-1]}
                    for defect, hours in plan.items()},
    }, indent=2))
    print("challenge:", csv.as_posix())
    print("answer (open it last):", answer.as_posix())


if __name__ == "__main__":
    main()
