# Lab 1: The stranger test

You will make one small claim about the Fremont Bridge data, publish it, and then find out whether your repository can prove it to a person who has nothing else. That person is you: you will clone your own repository into an empty folder and follow your own README word by word. At the end you plant one fault on purpose and see which check notices it.

This is optional practice for one person, after the lecture. Nothing is handed in. You need the project folder `bridge-lab` from [Set up your computer](setup.html), already pushed to your own GitHub repository. The core takes about 85 minutes, and every section can be done on another day. The optional challenges at the end are extra.

## Look before you change anything {#predict}

Suppose you send the address of your repository to a classmate tonight, and they open it while you are asleep. If something is missing, they cannot ask you. So first find out what they would receive. This section takes about 15 minutes.

:::predict You can see a figure in your project folder, and your GitHub page shows a README. Is that enough for another person to rebuild the figure?
No. The figure may have been made by code that was never committed. The README may rely on a file on your Desktop. Another person needs the committed code, the data, a description of the environment and the command that rebuilds the figure. The existence of an image is compatible with all of these failures.
:::

:::widget lab1-stranger A simulated handover
Follow the links from the author to GitHub to a clean clone. Select the Saturday fault and step through to compare the computed 461.8 with the promised 539.3; then try the personal path fault.
:::

### Your project today

Open a terminal in `bridge-lab`, the folder where you can see `uv.lock`, and run four commands.

```bash
pwd
git status --short
uv run pytest -q
uv run python labs/lab1_figure.py
```

`uv run pytest -q` runs the project's tests, small programs that check one fact each and report pass or fail. The tests establish that the data files match their recorded checksums and shapes. The last command saves `figs/lab1.png` and prints means for two hours of the day. Open `labs/lab1_figure.py` and find four places: where the year is chosen, where a day is called a weekend, where the counts are averaged, and where the figure is saved.

```python run
from src.bridge import load_hourly
d = load_hourly()
print(d.head())
```

One row is one hour, and `total` is the recorded count for that hour. The city counter may include scooters. A missing count stays missing and is left out of a mean. A zero is a number and does enter the mean. If tables in Python are new to you, [Tables from zero](numpy_pandas.html#tables-zero) explains how to choose rows and columns.

### What would a clone receive?

A **commit** is a recorded snapshot of your files, identified by a hash, a code of letters and digits that Git computes from the content. A **push** sends commits to GitHub. A **clone** copies the repository from GitHub into a new folder. Your working folder can differ from all of these. The chapter explains [the three places for every file](week1.html#git).

```bash
git status
git diff
git log -1 --oneline
```

:::quiz
Your plot ran successfully after an edit, but you have never committed the edit. What does a clone of your GitHub repository contain?
- [ ] The edited script, because the plot ran. :: Running Python never stages or commits a changed file, so the remote continues to hold the old calculation.
- [ ] All the files in your folder. :: A clone copies published repository content; untracked data and uncommitted edits stay on your computer only.
- [x] The last version you committed and pushed. :: Your working folder can differ from the remote commit, so the clone may print a different number from the one on your screen.
- [ ] Your Python environment. :: The environment is rebuilt by uv from the committed requirements and lock file. The interpreter and libraries are not copied.
:::

:::exercise Is this repository clean?
You created a new file `labs/helper.py` and your figure script imports it. `git diff` prints nothing. Does the last commit contain everything the script needs? Which command answers the question?
---solution---
No. `git diff` compares only files that Git already tracks, so a new file does not appear in it. Run these instead:

```bash
git status --short
git diff --staged
```

The first command prints `?? labs/helper.py`. The two question marks mean untracked: the file exists on your computer and in no commit. The second shows what is staged for the next commit, which here is nothing. In a clone, the script would stop with `ModuleNotFoundError`, although it runs without a problem in your own folder. The repair is to add the file, read the staged diff, commit and push.
:::

## Build your own small analysis {#build}

A script prints 539.3, and a figure appears. If this script is the only thing that has ever computed the number, a wrong rule for the groups would give another number that looks just as reasonable, and nothing would warn you. This section takes about 25 minutes. You choose a year, change the script, and check its number by a second route.

### Choose a precise question

Use this pattern: in the year Y, how do the mean recorded counts at hour H compare between weekdays and weekends? Choose a complete calendar year from 2013 to 2025, and one hour. The example below uses 2019 and hour 8. Predict the direction of the difference before you compute it.

```python run
from src.bridge import load_hourly
d = load_hourly()
year = 2019
sample = d[d["timestamp"].dt.year == year]
weekend = sample["timestamp"].dt.day_of_week >= 5
print(sample.groupby(weekend)["total"].agg(["size", "count"]))
```

`groupby(weekend)` splits the rows into two groups, one where `weekend` is `False` and one where it is `True`, and computes the summary for each group ([Groups and time](numpy_pandas.html#groups)). `day_of_week` runs from 0 for Monday to 6 for Sunday, so `>= 5` selects Saturday and Sunday. `size` counts all rows. `count` leaves out rows whose total is missing.

:::predict What happens if you change the weekend rule from >= 5 to > 5?
The plot still has two lines, but Saturday is now part of the group called weekday. The new answer can look perfectly reasonable. Compare it directly with the correct rule in the next output.
:::

```python run
for rule in [sample["timestamp"].dt.day_of_week >= 5,
             sample["timestamp"].dt.day_of_week > 5]:
    print(sample[sample["timestamp"].dt.hour == 8]
          .groupby(rule)["total"].mean().round(1))
```

The weekday mean falls from 539.3 to 461.8, with no error message. A test that only checks whether the figure exists would miss this. A direct test looks at the group of some days that you know are Saturdays.

```python run
sat = sample.loc[sample["timestamp"].dt.day_of_week == 5,
                 ["timestamp", "total"]].head()
print(sat.assign(correct_weekend=weekend.loc[sat.index],
                 changed_weekend=sat["timestamp"].dt.day_of_week > 5))
```

### Edit the script and check its number

Open `labs/lab1_figure.py`. Change `YEAR`, and change the last `print` so that it shows the hour you chose. Run the script again and open the figure. The title should show your year.

Then compute the same number without `groupby`. Select the rows, add them up and divide.

```python run
morning = sample[(sample["timestamp"].dt.hour == 8) &
                 (sample["timestamp"].dt.day_of_week < 5)]["total"]
print(morning.sum(), morning.count())
print(round(morning.sum() / morning.count(), 1))
```

The first line holds the numerator and the denominator. If your script and this selection agree, the aggregation in the script is probably right. Both routes still depend on the same data file and on the same reading of its timestamps.

:::exercise Check the weekend mean
Do the same for the weekend at hour 8 in 2019. Before you run it, say roughly how many hours the denominator should contain.
---solution---
A year has 52 weekends and therefore about 104 weekend days, each with one hour that starts at 08:00.

```python run
weekend_morning = sample[(sample["timestamp"].dt.hour == 8) &
                         (sample["timestamp"].dt.day_of_week >= 5)]["total"]
print(weekend_morning.sum(), weekend_morning.count())
print(round(weekend_morning.sum() / weekend_morning.count(), 1))
```

The denominator is 104, as expected. With the wrong rule `> 5` it would be 52, because only Sundays remain. A wrong group shows itself in the denominator before anybody looks at the mean. The mean of 73.5 is far below the weekday value of 539.3. This describes 2019 at this bridge. It does not show that commuting causes the difference: holidays, weather and other travel patterns are not controlled.
:::

## Write a README that is true, and publish it {#publish}

A classmate runs your script and it prints 428.9. Is that right or wrong? Without a written expected number they cannot tell, and in a month you cannot tell either. This section takes about 15 minutes. A README is a promise that can be executed. Add a short section to `README.md` with the question, the input, the exact commands, the output file and the expected number. Here is a model for the example question.

```markdown
Question: In 2019, how do weekday and weekend mean recorded
counts at hour 08 compare?
Input: data/raw/fremont_hourly.csv; missing totals excluded.
From the project root:
    uv sync --locked
    uv run pytest -q
    uv run python labs/lab1_figure.py
Expected: figs/lab1.png; at hour 8, weekday 539.3 and weekend
73.5, rounded to one decimal place.
```

Do not write "run the Python file": a stranger cannot know which file or which Python you mean. Do not write a path that exists only on your computer. Then publish, and read the staged change before you commit. Staged means chosen with `git add` for the next commit, like packing the box before you close it; [Your first save](first_steps.html#save) shows each step.

```bash
git add labs/lab1_figure.py README.md
git diff --staged
git commit -m "Compare bridge counts at the selected hours"
git push
git log -1 --oneline
```

Open your repository in the browser and check that the README there shows the new section.

:::quiz
Your README says the mean is 539.3. The script runs, but it prints 428.9. What do you do?
- [x] Compare the year and the group rule in the committed script with the claim. :: 428.9 is the weekday value of 2025, the year in the original script. The edit to 2019 was probably never saved or committed.
- [ ] Round both numbers until they agree. :: Rounding hides a difference that comes from another year or another group, so the claim remains unchecked.
- [ ] Put the expected image into the repository. :: An image can be opened without running the script, so it cannot show that the figure was rebuilt.
- [ ] Change the data so that the claim is true. :: Changing raw data invalidates the snapshot and changes the question. Diagnose the analysis against the same input.
:::

## The stranger test {#swap}

You wrote the README with your own folder open. So you cannot tell which steps are written down and which steps you only remember, and a stranger has only the written ones. This section takes about 15 minutes. Close your editor, so that you cannot look at your own folder. Go to the parent folder of `bridge-lab` and clone from GitHub into a folder that does not exist yet. Replace the address with your own.

```bash
cd ..
git clone https://github.com/YOUR-NAME/bridge-lab.git stranger-test
cd stranger-test
git log -1 --oneline
```

The hash should be the one you just pushed. Now open the README on GitHub and follow it literally:

- Type only what the README says. If you need a command that is not written there, stop and write it down. That is a defect in the README, even if you know the command.
- Do not copy anything from `bridge-lab`.
- If `figs/lab1.png` is already there before you run anything, delete it, so that only a new run can produce it.
- Allow yourself ten minutes. The test is passed when a new figure exists and the printed number equals the promised number.

If something fails, note three things: the command, the first relevant line of the error, and one possible cause. Then find a check that could rule this cause out. A `FileNotFoundError`, for example, can mean a wrong path or a file that was never committed. `git ls-files` lists what the commit really contains and separates the two.

Repair the problem in `bridge-lab` and never in the clone. Commit, push, and clone again into another new folder. The second clone is the evidence that the repair reached GitHub.

If you have no network, clone from the local folder: `git clone bridge-lab stranger-test`. This tests what you committed. It does not test what you pushed.

:::warn What this test cannot see
The clone lies on your own computer. It shares your operating system, your fonts, your installed programs and all your other files. A path such as `/home/mei/bridge-lab/data/raw` works in the clone and fails everywhere else. A second computer or a GitHub Codespace is a stronger test.
:::

:::quiz
Which record best supports the sentence "My result can be reproduced"?
- [ ] A screenshot of the figure in your editor. :: It does not say which version of the code made the figure, and nobody can repeat a screenshot.
- [x] The commit hash, the exact command, and the matching number printed in a clean clone. :: The hash and the command identify the inputs and the procedure. The number is the observed outcome of running them somewhere else.
- [ ] The sentence "it runs on my computer". :: Your own folder may hold uncommitted edits and untracked files, which are exactly what the claim is about.
- [ ] A public repository that contains the script. :: Publishing makes a test possible. It does not say that the script runs, or which number to expect.
:::

## Plant one fault and catch it {#sabotage}

This section takes about 15 minutes. You know now that your checks pass. You do not yet know what they can detect. Plant one fault on a separate [branch](week1.html#branches), a second route that starts from the same save point, so that `main` stays correct.

```bash
cd ../bridge-lab
git switch -c planted-fault
```

Choose **one** fault from the table and make the edit.

| Fault | Edit |
|---|---|
| A | In `src/bridge.py`, set `RAW` to the full path of your own data folder, for example `RAW = Path("/home/mei/bridge-lab/data/raw")` |
| B | In `labs/lab1_figure.py`, save to `figures/lab1.png`, a folder that does not exist |
| C | In `labs/lab1_figure.py`, change the weekend rule from `>= 5` to `> 5` |
| D | In `labs/lab1_figure.py`, change `YEAR` and leave the README as it is |

Commit the fault on the branch and clone that branch from your local folder. Nothing goes to GitHub.

```bash
git commit -am "Plant one fault"
cd ..
git clone --branch planted-fault bridge-lab fault-test
cd fault-test
uv run pytest -q
uv run python labs/lab1_figure.py
```

Before you read the output, predict which of three checks will notice the fault: the two tests, the script itself by stopping with an error, or the comparison of the printed number with the README.

:::exercise Which check notices which fault?
Fill in a table for all four faults: do the tests fail, does the script stop, does the number differ from the README? You need to run only one of them. Reason about the other three from the code.
---solution---
| Fault | Tests | Script | Number against the README |
|---|---|---|---|
| A: personal path | pass | runs | agrees |
| B: missing folder | pass | stops with `FileNotFoundError` | no number, because the script saves before it prints |
| C: Saturday | pass | runs | differs: 461.8 instead of 539.3 in the example |
| D: other year | pass | runs | differs: 428.9 instead of 539.3 if the year is 2025 |

The tests never notice, because they check only the data files. Faults C and D are caught by one thing: a number that you wrote down in the README. Without it, a reader sees a figure that looks fine.

Fault A passes everything, since the clone is on the computer where that path exists. On any other computer the script and the tests stop. Two checks can find it here. `git grep -n -E '/home/|/Users/|C:[/\\]'` searches the tracked files for personal paths. Or rename `bridge-lab` for a moment and run the clone again.
:::

Clean up when you are done. The option `-D` deletes the branch although it was never merged, which is what you want here. You can delete the folders `fault-test` and `stranger-test` in your file browser.

```bash
cd ../bridge-lab
git switch main
git branch -D planted-fault
git status --short
```

:::quiz
Which fault passes a check that only asks "was a new PNG file written"?
- [ ] A save path whose folder does not exist. :: Matplotlib does not create the folder. Saving raises an error, so there is no new PNG.
- [ ] A path to a data file that is not on this computer. :: Reading the file fails before anything is averaged, and the script never reaches the line that saves the figure.
- [ ] A missing bracket in the script. :: Python refuses to start a file with a syntax error, so nothing is computed or saved.
- [x] A weekend rule that leaves out Saturday. :: The wrong rule moves Saturday into the weekday group. Both means change, and the PNG is still a valid picture.
:::

## What you should be able to do now {#done}

Check each line honestly. If one is missing, the section in brackets is the one to repeat.

- Say what a clone of your repository contains, and why it can differ from your folder ([look before you change](#predict)).
- Confirm a grouped mean by selecting the rows and dividing a sum by a count ([your analysis](#build)).
- Write a README with exact commands and one expected number ([README](#publish)).
- Rebuild your own figure from a clean clone, and name something this test cannot detect ([stranger test](#swap)).
- Name a fault that produces a fine-looking figure, and the check that catches it ([one fault](#sabotage)).

## Optional challenges {#extension opt}

These are independent of each other and open to everybody. The first takes about 15 minutes, the second about 40.

### Compare seasons instead of weekdays

Compare December to February with June to August inside one calendar year. December belongs to the same calendar year as the other months, so this compares groups of months and not one continuous winter.

```python run
from src.bridge import load_hourly
d = load_hourly()
sample = d[d["timestamp"].dt.year == 2019]
month = sample["timestamp"].dt.month
season = sample[month.isin([12, 1, 2, 6, 7, 8])].copy()
season["season"] = season["timestamp"].dt.month.map({
    12: "Dec-Feb", 1: "Dec-Feb", 2: "Dec-Feb",
    6: "Jun-Aug", 7: "Jun-Aug", 8: "Jun-Aug",
})
print(season.groupby("season")["total"].agg(["size", "count"]))
season_profile = season.groupby(
    [season["timestamp"].dt.hour, "season"]
)["total"].mean().unstack()
print(season_profile.loc[8].round(1))
```

The mask keeps the named months, and the mapping gives each remaining row exactly one group. `unstack` moves the group names into columns, so the legend of a plot follows the labels. To plot this, replace the two functions in `labs/lab1_figure.py`:

```python
def make_summary():
    d = load_hourly()
    d = d[d["timestamp"].dt.year == YEAR]
    names = {12: "Dec-Feb", 1: "Dec-Feb", 2: "Dec-Feb",
             6: "Jun-Aug", 7: "Jun-Aug", 8: "Jun-Aug"}
    season = d["timestamp"].dt.month.map(names).rename("season")
    return d.groupby(                      # months without a name are left out
        [d["timestamp"].dt.hour, season]
    )["total"].agg(["sum", "count"]).sort_index()


def make_profile():
    summary = make_summary()
    return (summary["sum"] / summary["count"]).unstack()
```

### Let GitHub check the numbers

A checksum is a short digest computed from a sequence of bytes. A checksum of the numerical summary changes when any sum or count changes, which catches many grouping errors. Do not hash the PNG: fonts and rendering can change its bytes while the numbers stay the same. Instead, write the integer sums and counts as text in a fixed order, and hash that text.

```python run
import hashlib
from src.bridge import load_hourly
d = load_hourly()
sample = d[d["timestamp"].dt.year == 2019]
weekend = sample["timestamp"].dt.day_of_week >= 5
summary = sample.groupby([sample["timestamp"].dt.hour, weekend])["total"]
rows = summary.agg(["sum", "count"]).sort_index()
payload = "\n".join(f"{hour},{int(flag)},{int(row['sum'])},{int(row['count'])}"
                    for (hour, flag), row in rows.iterrows())
print(hashlib.sha256(payload.encode("utf-8")).hexdigest())
```

For another year the digest differs. Record it only after you have checked some sums and counts by a second route. Add this function to `labs/lab1_figure.py`, beside `make_profile`:

```python
def summary_checksum():
    import hashlib
    rows = make_summary().sort_index()
    payload = "\n".join(
        f"{hour},{int(flag)},{int(row['sum'])},{int(row['count'])}"
        for (hour, flag), row in rows.iterrows()
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
```

Save the following test as `tests/test_lab1_summary.py`. The numbers belong to 2019 with the weekday rule; replace them with yours.

```python
from labs.lab1_figure import make_profile, summary_checksum

def test_selected_cell():
    assert abs(make_profile().loc[8, "weekday"] - 140765 / 261) < 1e-9

def test_summary_checksum():
    assert summary_checksum() == (
        "2322c8db3bb0902913e573bb6f3a7df9ff842ef1ad394edf4c578691dfbe176b"
    )
```

The two tests complement each other. The digest reacts to any change and does not say which value changed. The selected cell names one value.

Continuous integration (CI) runs checks automatically on a fresh computer each time you push. Put the following in `.github/workflows/check.yml`. It uses the action revisions listed in the [uv GitHub Actions guide](https://docs.astral.sh/uv/guides/integration/github/) and the syntax of the [GitHub workflow reference](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

```yaml
name: Check bridge analysis
on: [push, pull_request]
jobs:
  reproduce:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      - uses: astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d
        with:
          version: latest-known
          require-checksums: true
      - run: uv sync --locked
      - run: uv run pytest -q
      - run: uv run python labs/lab1_figure.py
```

Commit the three files, push, and open the Actions tab of your repository. Then plant fault A or C on a branch and push the branch. This computer is not yours, so it also catches the personal path that your own clone could not see.
