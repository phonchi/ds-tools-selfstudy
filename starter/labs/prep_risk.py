"""Optional practice on risk. Run from the starter project root."""
import numpy as np

for seed in (2027, 2028):
    print("seed", seed)
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(100, 12))
    y = X[:, 0] + rng.normal(size=len(X))
    folds = np.array_split(rng.permutation(len(X)), 5)
    penalties = np.array([.01, .1, 1, 10, 100])
    scores = []
    for lam in penalties:
        errors = []
        for val in folds:
            tr = np.setdiff1d(np.arange(len(X)), val)
            # TODO: fit the ridge coefficients only on tr.
            beta = np.linalg.solve(X.T @ X + lam*np.eye(X.shape[1]), X.T @ y)
            errors.append(np.mean((y[val] - X[val] @ beta)**2))
        scores.append(errors)
    scores = np.array(scores)
    avg = scores.mean(axis=1)
    se = scores.std(axis=1, ddof=1) / np.sqrt(len(folds))
    best = avg.argmin()
    # TODO: choose largest penalty within one standard error of minimum.
    chosen = penalties[best]
    print(np.round(np.column_stack([penalties, avg, se]), 3))
    print("minimum", penalties[best], "chosen", chosen)
