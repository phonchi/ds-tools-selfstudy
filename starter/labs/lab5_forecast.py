"""Lab 5: forecast the total of a day, honestly.

The forecast for a day is issued at 00:05 on that day. We assume that the complete total
of the day before has arrived by then.

Run from the project folder:  uv run python labs/lab5_forecast.py
Gaps are marked TODO. The script runs before you fill them in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from labs.lab5_proposal import proposals
from src.bridge import daily_totals, load_hourly, load_weather

# TODO: after the audit, list only the features that are known at 00:05 on the day itself.
ALLOWED = ["yesterday"]


def load_table():
    """One row per day: y (the target) and all proposed features. Prints what was dropped."""
    hourly = load_hourly()
    day = daily_totals(hourly).merge(load_weather(), on="date", validate="one_to_one").set_index("date")
    broken = (day["total"] == 0) | (day["hours_missing"] >= 2)      # sensor failures
    day.loc[broken, "total"] = np.nan
    table = proposals(day, hourly).assign(y=day["total"]).dropna()
    print(f"{len(day)} days, {int(broken.sum())} counts treated as sensor failures, {len(table)} complete rows")
    return table


def model():
    return make_pipeline(StandardScaler(), Ridge())


def rolling_score(table, features):
    """Mean absolute error in five rounds: train on the past, test on the next 365 rows."""
    errors = []
    for train, test in TimeSeriesSplit(5, test_size=365).split(table):
        A, B = table.iloc[train], table.iloc[test]
        errors.append(mae(B["y"], model().fit(A[features], A["y"]).predict(B[features])))
    return np.mean(errors)


def baseline_score(table, column):
    """TODO: the error of using `column` itself as the forecast, on the SAME five test periods."""
    return None


def evaluate_2025(develop, final):
    """TODO, only when ALLOWED is final. Replace the last line by these steps:
      1. fitted = model().fit(develop[ALLOWED], develop["y"])
      2. show("model", ...) with the mae between final["y"] and fitted.predict(final[ALLOWED])
      3. show the mae of final["last_week"] and of final["yesterday"] in the same way
      4. r = permutation_importance(fitted, final[ALLOWED], final["y"], n_repeats=30,
                                    scoring="neg_mean_absolute_error", random_state=2027)
      5. print each name in ALLOWED with its value in r.importances_mean
    """
    print("2025: not opened yet")


def show(name, value):
    print(f"{name:34}", "not done yet" if value is None else f"MAE {value:.0f}")


if __name__ == "__main__":
    table = load_table()
    develop, final = table[:"2024"], table["2025":"2025"]
    show("baseline: yesterday", baseline_score(develop, "yesterday"))
    show("baseline: same day last week", baseline_score(develop, "last_week"))
    show("model with ALLOWED", rolling_score(develop, ALLOWED))
    evaluate_2025(develop, final)
