"""Lab 2, reference: the three first checks plus the tests that close the holes.

In the course repository, from starter/:   uv run python ../reference/lab2_test.py
From a student's bridge-lab:               uv run python ../course-download/reference/lab2_test.py
Run it where it is. The last test imports reference/lab2_review.py from its own folder.

Each planted mistake, applied alone, makes at least one of these tests fail:
1 fillna(0): missing hours, hours by date, four days   2 shift(-1): rain by date, four days
3 total > 0: row count, exact dates                    4 total / 24: plot
5 constant in the print: printed count
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pytest

from labs import lab2_rain
from labs.lab2_rain import construct, gap
from src.bridge import load_hourly, load_weather


@pytest.fixture(scope="module")
def result():
    return construct(load_hourly(), load_weather())


def test_one_row_per_date(result):
    assert result["date"].is_unique
    assert len(result) == 5172


def test_missing_hours_are_kept(result):
    assert result["hours_missing"].sum() == 30


def test_columns(result):
    assert {"date", "total", "hours_missing", "precip_mm"} <= set(result.columns)


@pytest.fixture
def four_days():
    stamps = ["2030-01-01 08:00", "2030-01-01 17:00", "2030-01-02 08:00",
              "2030-01-03 08:00", "2030-01-04 08:00", "2030-01-04 17:00"]
    hourly = pd.DataFrame({"timestamp": pd.to_datetime(stamps), "total": [4, 6, 20, 40, 50, None]})
    days = pd.to_datetime(["2030-01-01", "2030-01-02", "2030-01-03", "2030-01-04"])
    weather = pd.DataFrame({"date": days, "precip_mm": [5.0, 1.0, 0.9, 0.0]})
    return hourly, weather


@pytest.fixture
def plotted_counts(result, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "figs").mkdir()
    monkeypatch.setattr(plt, "close", lambda *a, **k: None)
    lab2_rain.plot(result)
    points = plt.gcf().axes[0].collections[0].get_offsets()
    plt.close("all")
    return [float(y) for y in points[:, 1]]


@pytest.fixture
def printed_for_four_days(four_days, monkeypatch, capsys):
    hourly, weather = four_days
    monkeypatch.setattr(lab2_rain, "load_hourly", lambda: hourly)
    monkeypatch.setattr(lab2_rain, "load_weather", lambda: weather)
    monkeypatch.setattr(lab2_rain, "plot", lambda table: None)
    lab2_rain.main()
    return capsys.readouterr().out.splitlines()


def test_dates_are_exactly_the_dates_of_the_file(result):
    """Mistake 3. Stronger than a row count: the same dates, not only the same number of them."""
    expected = load_hourly()["timestamp"].dt.normalize().drop_duplicates()
    assert sorted(result["date"]) == sorted(expected)


def test_missing_hours_sit_on_the_right_dates(result):
    """Mistake 1. Stronger than the sum of 30: every date carries its own number of NULL hours."""
    hourly = load_hourly()
    expected = hourly["total"].isna().groupby(hourly["timestamp"].dt.normalize()).sum()
    in_table = result.set_index("date")["hours_missing"]
    assert in_table.eq(expected.reindex(in_table.index)).all()


def test_rain_is_the_rain_of_the_same_date(result):
    """Mistake 2: compare the whole column with the weather file, date by date."""
    in_file = load_weather().set_index("date")["precip_mm"]
    in_table = result.set_index("date")["precip_mm"]
    pd.testing.assert_series_equal(in_table, in_file.reindex(in_table.index), check_names=False)


def test_four_days_by_hand(four_days):
    """Mistakes 1 and 2 on a table small enough to compute by hand: 15 - 45 = -30."""
    table = construct(*four_days)
    assert table["total"].tolist() == [10, 20, 40, 50]
    assert table["hours_missing"].tolist() == [0, 0, 0, 1]
    assert gap(table) == (10 + 20) / 2 - (40 + 50) / 2


def test_plot_shows_the_daily_count(result, plotted_counts):
    """Mistake 4: the largest plotted value must be the largest daily total."""
    assert max(plotted_counts) == result["total"].max()


def test_printed_count_is_the_real_count(printed_for_four_days):
    """Mistake 5: with four invented days the script must print 4, whatever the real data hold."""
    assert printed_for_four_days[0] == "dates: 4"
    assert printed_for_four_days[1] == "hours missing: 1"


def test_stratified_gap_on_eight_days():
    """Optional challenge: two months, eight days. Month 1 gap 10 - 30 = -20 with 3 wet days,
    month 2 gap 100 - 200 = -100 with 1 wet day. Weighted: (3 * -20 + 1 * -100) / 4 = -40."""
    sys.path.insert(0, str(Path(__file__).parent))
    from lab2_review import stratified_gap

    days = pd.to_datetime(["2030-01-01", "2030-01-02", "2030-01-03", "2030-01-04",
                           "2030-02-01", "2030-02-02", "2030-02-03", "2030-02-04"])
    table = pd.DataFrame({"date": days,
                          "precip_mm": [2.0, 3.0, 4.0, 0.0, 5.0, 0.0, 0.5, 0.0],
                          "total": [10, 10, 10, 30, 100, 200, 200, 200]})
    by_month, weighted = stratified_gap(table)
    assert by_month["gap"].tolist() == [-20.0, -100.0]
    assert by_month["wet_days"].tolist() == [3, 1]
    assert weighted == -40.0


if __name__ == "__main__":
    raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", __file__]))
