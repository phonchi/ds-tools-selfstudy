"""Lab 5, optional challenge: how the leak grows with p, and nested cross-validation.

Reference solution. Run from starter/:  uv run python ../reference/lab5_extension.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))                       # run from starter/, which holds src/ and labs/
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.pipeline import make_pipeline

from labs.lab5_noise import brilliant, folds, make_data

N_LEAK = 100         # simulated studies per value of p in task 1
N_NESTED = 20        # simulated studies in task 2


def leak_by_p(ps=(20, 100, 500, 5000)):
    """For each p, the leaky accuracy of every simulated study."""
    return {p: np.array([brilliant(s, p=p) for s in range(N_LEAK)]) for p in ps}


def flat_and_nested(seed):
    """On noise with p=200: the best score of a search, and the nested score of the same search."""
    X, y = make_data(seed, p=200)
    search = GridSearchCV(make_pipeline(SelectKBest(f_classif), LogisticRegression()),
                          {"selectkbest__k": [1, 2, 5, 10, 20, 50, 100, 200]}, cv=folds(seed))
    flat = search.fit(X, y).best_score_
    return flat, cross_val_score(search, X, y, cv=folds(seed + 500)).mean()


if __name__ == "__main__":
    for p, a in leak_by_p().items():
        print(f"p = {p:5}: mean {a.mean():.2f}, middle 90% from {np.quantile(a, .05):.2f} to {np.quantile(a, .95):.2f}")
    r = [flat_and_nested(s) for s in range(N_NESTED)]
    print("nested part: not done yet" if r[0] is None else f"best of the search {np.mean(r, 0)[0]:.2f}, nested {np.mean(r, 0)[1]:.2f}")
