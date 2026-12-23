"""Compare sampling and optimisation stability of daily bridge profiles."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits


def profiles():
    hourly = pd.read_csv(Path("data/raw/fremont_hourly.csv"), parse_dates=["timestamp"])
    hourly = hourly[hourly.timestamp.dt.year == 2025]
    daily = hourly.assign(date=hourly.timestamp.dt.normalize(),
                          hour=hourly.timestamp.dt.hour).pivot(
                              index="date", columns="hour", values="total")
    valid = daily.notna().all(axis=1) & (daily.sum(axis=1) > 0)
    print("Excluded days:", int((~valid).sum()))
    daily = daily.loc[valid]
    return daily.div(daily.sum(axis=1), axis=0)


def fit(data, seed=2027):
    return KMeans(n_clusters=2, n_init=20, random_state=seed).fit(data)


def main():
    rng = np.random.default_rng(2027)
    data = profiles()
    assert np.allclose(data.sum(axis=1), 1)
    base = fit(data)
    print(pd.crosstab(base.labels_, data.index.day_of_week >= 5))
    # TODO: refit on the fixed data using different seeds.
    fixed = [adjusted_rand_score(base.labels_, base.labels_)]
    bootstrap = []
    for _ in range(20):
        # TODO: replace the unchanged data with a bootstrap sample of rows.
        sample = data
        bootstrap.append(adjusted_rand_score(base.labels_, fit(sample).predict(data)))
    print("Fixed-sample agreement:", np.round(np.quantile(fixed, [0, .5, 1]), 3))
    print("Bootstrap agreement:", np.round(np.quantile(bootstrap, [0, .5, 1]), 3))


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
