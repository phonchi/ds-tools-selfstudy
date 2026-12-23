"""Lab 5: forecast the total of a day, honestly.

The forecast for a day is issued at 00:05 on that day. We assume that the complete total
of the day before has arrived by then.

Reference solution. Run from starter/:  uv run python ../reference/lab5_forecast.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))                       # run from starter/, which holds src/ and labs/
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from labs.lab5_proposal import proposals
from src.bridge import daily_totals, load_hourly, load_weather

# Not allowed: mean_7, change, month_level, weekday_level, rain, early_riders (use the day itself or later),
# and rain_yesterday (archived value, no proof that it was available at 00:05). Reasons: lab page.
ALLOWED = ["yesterday", "last_week", "mean_28", "change_yesterday", "weekend", "holiday", "season_cos"]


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
    """The error of using `column` itself as the forecast, on the same five test periods."""
    return np.mean([mae(table["y"].iloc[test], table[column].iloc[test])
                    for _, test in TimeSeriesSplit(5, test_size=365).split(table)])


def evaluate_2025(develop, final):
    """Fit once on everything up to 2024, then compare with both baselines on 2025."""
    fitted = model().fit(develop[ALLOWED], develop["y"])
    show("model", mae(final["y"], fitted.predict(final[ALLOWED])))
    show("same day last week", mae(final["y"], final["last_week"]))
    show("yesterday", mae(final["y"], final["yesterday"]))
    r = permutation_importance(fitted, final[ALLOWED], final["y"], n_repeats=30,
                               scoring="neg_mean_absolute_error", random_state=2027)
    for i in r.importances_mean.argsort()[::-1]:
        print(f"  shuffle {ALLOWED[i]:17} MAE +{r.importances_mean[i]:.0f}")

def show(name, value):
    print(f"{name:34}", "not done yet" if value is None else f"MAE {value:.0f}")


if __name__ == "__main__":
    table = load_table()
    develop, final = table[:"2024"], table["2025":"2025"]
    show("baseline: yesterday", baseline_score(develop, "yesterday"))
    show("baseline: same day last week", baseline_score(develop, "last_week"))
    show("model with ALLOWED", rolling_score(develop, ALLOWED))
    show("all 14 proposals (leaky)", rolling_score(develop, [c for c in table if c != "y"]))
    for bad in ["mean_7", "change", "month_level", "weekday_level", "rain", "early_riders", "rain_yesterday"]:
        show(f"  ALLOWED + {bad}", rolling_score(develop, ALLOWED + [bad]))
    print("\n2025")
    evaluate_2025(develop, final)
