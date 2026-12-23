"""Print one interval and its coverage indicator for a supplied seed."""
import argparse
import numpy as np
from scipy.stats import t

def interval(x):
    half = t.ppf(.975, len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
    return x.mean()-half, x.mean()+half

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()
    x = np.random.default_rng(args.seed).normal(size=8)
    lo, hi = interval(x)
    print(f"seed={args.seed} lo={lo:.4f} hi={hi:.4f} covers={lo <= 0 <= hi}")

if __name__ == "__main__":
    main()
