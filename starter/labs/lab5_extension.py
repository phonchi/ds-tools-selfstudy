"""Lab 5, optional challenge: how the leak grows with p, and nested cross-validation.

Run from the project folder:  uv run python labs/lab5_extension.py
Gaps are marked TODO. The script runs before you fill them in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np

from labs.lab5_noise import brilliant

N_LEAK = 100         # simulated studies per value of p in task 1 (use 10 while you test your code)
N_NESTED = 20        # simulated studies in task 2


def leak_by_p(ps=(20, 100, 500, 5000)):
    """TODO: for each p, the N_LEAK leaky accuracies. Return {p: array}. Hint: brilliant(seed, p=p)."""
    return {20: np.array([brilliant(s, p=20) for s in range(N_LEAK)])}


def flat_and_nested(seed):
    """TODO: on noise with p=200, return (best_score_ of a GridSearchCV, nested score of the same search)."""
    return None


if __name__ == "__main__":
    for p, a in leak_by_p().items():
        print(f"p = {p:5}: mean {a.mean():.2f}, middle 90% from {np.quantile(a, .05):.2f} to {np.quantile(a, .95):.2f}")
    r = [flat_and_nested(s) for s in range(N_NESTED)]
    print("nested part: not done yet" if r[0] is None else f"best of the search {np.mean(r, 0)[0]:.2f}, nested {np.mean(r, 0)[1]:.2f}")
