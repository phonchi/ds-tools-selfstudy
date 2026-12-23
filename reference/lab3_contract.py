"""Report defect classes using separate Pandera contracts."""
import argparse
from pathlib import Path

import pandas as pd
import pandera.pandas as pa

COUNTS = ["total", "nb", "sb"]
RAW = Path("data/raw/fremont_hourly.csv")


def load(path):
    return pd.read_csv(path, parse_dates=["timestamp"]).astype(
        {"timestamp": "datetime64[ns]"}
    )


def zero_trace(d):
    """Collapse identical rows; conflicting measurements interrupt a run."""
    s = d[["timestamp", *COUNTS]].drop_duplicates()
    conflict = s.timestamp.duplicated(keep=False)
    s = s.assign(conflict=conflict).drop_duplicates("timestamp")
    s = s.sort_values("timestamp").copy()
    s["zero"] = s.total.eq(0) & ~s.conflict
    s["gap"] = s.timestamp.diff()
    s["boundary"] = ~s.zero | s.gap.ne(pd.Timedelta(hours=1))
    s["run"] = s.boundary.cumsum()
    return s


def zero_runs(d):
    s = zero_trace(d)
    return s[s.zero].groupby("run").timestamp.agg(["min", "max", "size"])


def fixtures(original):
    """One isolated mutation per menu class, plus overlapping duplicate/run."""
    timestamp = pd.Timestamp("2025-06-10 12:00")
    mask = original.timestamp.eq(timestamp)
    duplicate = pd.concat([original, original[mask]], ignore_index=True)
    yield "duplicate", duplicate
    yield "absent", original[~mask].copy()
    negative = original.copy()
    negative.loc[mask, COUNTS] = [-2, -1, -1]
    yield "negative", negative
    imbalance = original.copy()
    imbalance.loc[mask, "total"] += 1
    yield "imbalance", imbalance
    zero = original.copy()
    zero.loc[zero.timestamp.dt.normalize().eq(timestamp.normalize()), COUNTS] = 0
    yield "zero_run", zero
    partial = original.copy()
    partial.loc[mask, "nb"] = float("nan")
    yield "partial_null", partial
    yield "duplicate+zero_run", pd.concat([zero, zero[mask]], ignore_index=True)


def findings(d, original):
    expected = pd.DatetimeIndex(original.timestamp)
    runs = zero_runs(d)
    known_start = pd.Timestamp("2026-11-13")
    known_end = pd.Timestamp("2026-11-18 12:00")
    unexpected = runs[(runs["size"] >= 24) &
                      ~((runs["min"] == known_start) & (runs["max"] == known_end))]
    complete = d[COUNTS].notna().all(axis=1)
    return {
        "duplicate": int(d.timestamp.duplicated().sum()),
        "absent": len(expected.difference(d.timestamp)),
        "negative": int(d[COUNTS].lt(0).any(axis=1).sum()),
        "imbalance": int((complete & d.total.ne(d.nb + d.sb)).sum()),
        "zero_run": int(unexpected["size"].sum()),
        "partial_null": int((d[COUNTS].isna().any(axis=1) & complete.eq(False)
                             & d[COUNTS].notna().any(axis=1)).sum()),
    }


def validate(d, original):
    numbers = findings(d, original)
    failed = []
    for name in numbers:
        check = pa.Check(lambda frame, name=name: findings(frame, original)[name] == 0,
                         name=name, ignore_na=False)
        schema = pa.DataFrameSchema(checks=check)
        try:
            schema.validate(d, lazy=True)
        except pa.errors.SchemaErrors:
            failed.append(name)
    return numbers, failed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default="data/clean/sabotaged.csv")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    original = load(RAW)
    if args.self_test:
        assert not validate(original, original)[1]
        for name, fixture in fixtures(original):
            numbers, failed = validate(fixture, original)
            assert set(failed) == set(name.split("+")), (name, failed)
            print(name, numbers)
        return
    for path in [RAW, Path(args.path)]:
        numbers, failed = validate(load(path), original)
        print(path)
        print(numbers)
        print("conflicting duplicate keys:", int(zero_trace(load(path)).conflict.sum()))
        print("failed:", ", ".join(failed) or "none")


if __name__ == "__main__":
    main()
