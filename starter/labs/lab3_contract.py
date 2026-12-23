"""Build a contract and report its failures by defect class."""
import argparse
from pathlib import Path

import pandas as pd
import pandera.pandas as pa

RAW = Path("data/raw/fremont_hourly.csv")
COUNTS = ["total", "nb", "sb"]


def load(path):
    return pd.read_csv(path, parse_dates=["timestamp"])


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


def checks(original):
    return {
        "duplicate": pa.Check(lambda d: d.timestamp.is_unique, name="duplicate"),
        # TODO: absent keys, negative counts, imbalance, zero run, partial NULL.
        # Use ignore_na=False for checks that must inspect missing values.
    }


def validate(d, original):
    failed = []
    for name, check in checks(original).items():
        try:
            pa.DataFrameSchema(checks=check).validate(d, lazy=True)
        except pa.errors.SchemaErrors as error:
            print(error.failure_cases.to_string(index=False))
            failed.append(name)
    return failed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default=str(RAW))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    original = load(RAW)
    if args.self_test:
        print("baseline:", validate(original, original))
        for name, fixture in fixtures(original):
            print("expected:", name, "detected:", validate(fixture, original))
        return
    for path in [RAW, Path(args.path)]:
        data = load(path)
        print(path, "failed:", validate(data, original))
        print("conflicting duplicate keys:", int(zero_trace(data).conflict.sum()))


if __name__ == "__main__":
    main()
