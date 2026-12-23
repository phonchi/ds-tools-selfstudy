"""Noise testing and a weekday bridge permutation test."""
import argparse
import sys
from pathlib import Path
import numpy as np
from scipy import stats
sys.path.insert(0, str(Path.cwd()))
from src.bridge import load_hourly, load_weather, daily_totals

def contrast(y, dry):
    return y[dry].mean()-y[~dry].mean()

def permutation(y, dry, rng, reps=4999):
    observed = contrast(y,dry)
    null = np.zeros(reps)  # TODO: shuffle labels and recompute contrast
    return observed, 1.0  # TODO: rank-based p-value with +1 correction

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=2028)
    args = parser.parse_args()
    print("seed", args.seed)
    rng = np.random.default_rng(args.seed)
    x = rng.normal(size=(20,30))
    p = np.ones(len(x))  # TODO: test each row against zero
    print("noise p-values", np.round(p,4))
    print("uncorrected", (p<=.05).sum(), "Bonferroni", (p<=.05/len(p)).sum())
    d = daily_totals(load_hourly()).merge(load_weather(),on="date",validate="one_to_one")
    d = d[(d.date.dt.year==2019)&(d.date.dt.day_of_week<5)]
    print("incomplete weekdays excluded", (d.hours_missing>0).sum())
    d = d[d.hours_missing==0]
    y = d.total.to_numpy()
    dry = d.precip_mm.eq(0).to_numpy()
    observed, pvalue = permutation(y,dry,rng)
    print("dry wet", dry.sum(), (~dry).sum())
    print("difference", round(observed,2), "p", round(pvalue,4))

if __name__ == "__main__":
    main()
