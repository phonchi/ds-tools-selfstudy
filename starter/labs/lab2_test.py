"""Lab 2: the first three checks for labs/lab2_rain.py, and helpers for your own.

Run from the project root:  uv run pytest -q labs/lab2_test.py
The three tests catch some of the planted mistakes and miss others. In Part 2 you add your own.
"""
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


# ---------------------------------------------------------------------------
# Helpers for Part 2. They are finished: you only write the assertions.
# A test receives a helper by naming it as an argument, as the tests above
# name `result`. pytest calls such a helper a fixture.


@pytest.fixture
def four_days():
    """Four invented days whose answer you can compute by hand.

    date     hourly counts   total   hours missing   precip_mm   group
    1 Jan    4, 6            10      0               5.0         wet
    2 Jan    20              20      0               1.0         wet (on the threshold)
    3 Jan    40              40      0               0.9         dry
    4 Jan    50, NULL        50      1               0.0         dry
    """
    stamps = ["2030-01-01 08:00", "2030-01-01 17:00", "2030-01-02 08:00",
              "2030-01-03 08:00", "2030-01-04 08:00", "2030-01-04 17:00"]
    hourly = pd.DataFrame({"timestamp": pd.to_datetime(stamps), "total": [4, 6, 20, 40, 50, None]})
    days = pd.to_datetime(["2030-01-01", "2030-01-02", "2030-01-03", "2030-01-04"])
    weather = pd.DataFrame({"date": days, "precip_mm": [5.0, 1.0, 0.9, 0.0]})
    return hourly, weather


@pytest.fixture
def plotted_counts(result, monkeypatch, tmp_path):
    """The values that plot() puts on the vertical axis, as a list of numbers.

    The figure is saved in a temporary folder, so your figs/ is not touched.
    """
    monkeypatch.chdir(tmp_path)                              # work in an empty folder
    (tmp_path / "figs").mkdir()
    monkeypatch.setattr(plt, "close", lambda *a, **k: None)  # keep the figure open
    lab2_rain.plot(result)
    points = plt.gcf().axes[0].collections[0].get_offsets()
    plt.close("all")
    return [float(y) for y in points[:, 1]]


@pytest.fixture
def printed_for_four_days(four_days, monkeypatch, capsys):
    """The lines that main() prints when the data are the four invented days."""
    hourly, weather = four_days
    monkeypatch.setattr(lab2_rain, "load_hourly", lambda: hourly)    # replace the loaders
    monkeypatch.setattr(lab2_rain, "load_weather", lambda: weather)
    monkeypatch.setattr(lab2_rain, "plot", lambda table: None)      # no figure needed
    lab2_rain.main()
    return capsys.readouterr().out.splitlines()                      # what was printed


# Part 2: add your tests below this line. Each one should fail on the patched script
# for a reason you can state in one sentence. Ideas, one per helper:
#   def test_rain_is_the_rain_of_the_same_date(result): compare with load_weather()
#   def test_four_days_by_hand(four_days): construct(*four_days), then gap(...)
#   def test_plot_shows_the_daily_count(result, plotted_counts): compare the largest values
#   def test_printed_count_is_the_real_count(printed_for_four_days): the table has 4 dates
