"""Lab 5: a brilliant classifier, and its repair.

Run from the project folder:  uv run python labs/lab5_noise.py
Gaps are marked TODO. The script runs before you fill them in.
"""
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

SEEDS = range(2027, 2037)


def make_data(seed, n=50, p=5000, effect=0.0):
    """n people, p measurements, half of the people in each class.

    effect: how far the class means of the first 10 columns are apart (in standard deviations).
    """
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, p))
    y = rng.permutation(np.repeat([0, 1], n // 2))
    X[:, :10] += effect * y[:, None]
    return X, y


def folds(seed):
    return StratifiedKFold(5, shuffle=True, random_state=seed)


def brilliant(seed, **kw):
    """The classifier your colleague is proud of."""
    X, y = make_data(seed, **kw)
    X20 = SelectKBest(f_classif, k=20).fit_transform(X, y)
    return cross_val_score(LogisticRegression(), X20, y, cv=folds(seed)).mean()


def repaired(seed, **kw):
    """TODO: the same steps in one pipeline, given to cross_val_score as a whole."""
    return None


def on_new_people(seed, n_new=2000):
    """TODO: choose columns and fit on make_data(seed), then return the accuracy
    on make_data(seed + 1000, n=n_new). Use the SAME columns for the new people."""
    return None


def report(name, scores):
    if any(s is None for s in scores):
        print(f"{name:32} not done yet")
    else:
        print(f"{name:32} mean {np.mean(scores):.2f}   lowest {min(scores):.2f}   highest {max(scores):.2f}")


if __name__ == "__main__":
    report("brilliant, cross-validated", [brilliant(s) for s in SEEDS])
    report("repaired, cross-validated", [repaired(s) for s in SEEDS])
    report("brilliant model on new people", [on_new_people(s) for s in SEEDS])
    report("repaired, with a real signal", [repaired(s, effect=1.5) for s in SEEDS])
