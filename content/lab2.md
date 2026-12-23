# Lab 2

An agent will write a script for you, and you will decide whether to accept it. First you compute the numbers that a correct script must reproduce. Then you review a patch in which five mistakes have been planted, with a test file that catches only two of them. At the end you write one precise brief and check what comes back.

This is optional practice for one person, after the lecture. Nothing is handed in. You need the project folder `bridge-lab` from [Set up your computer](setup.html). The core takes about 85 minutes. Parts 1 and 2 need no agent and no network. Part 3 has a [recorded run](#fallback) for the case that no agent is available. The optional challenges at the end are extra.

## Before you start {#start}

In Part 2 a changed script will print numbers that look reasonable. You can call them wrong only if you wrote down the right ones before, so this section records them. This takes about 5 minutes. The lab uses these files in `bridge-lab`.

| File | What it is | You |
|---|---|---|
| `labs/lab2_brief.py` | a row ledger with four unfinished lines | complete it in Part 1 |
| `labs/lab2_rain.py` | a correct script: daily counts on wet and dry days, and a scatter plot | read it, do not edit it by hand |
| `labs/lab2_patch.diff` | a patch against `lab2_rain.py` with five planted mistakes | apply and review it in Part 2 |
| `labs/lab2_review.py` | a script with six unfinished measurements | complete the first two in Part 2 |
| `labs/lab2_test.py` | three tests | add one in Part 2 |
| `labs/lab2_contract.py` | six checks for the script an agent writes | run it in Part 3 |

Worked solutions with the same names are in the course download. From `bridge-lab`, run them like this: `uv run python ../course-download/reference/lab2_review.py`. Open them after you have your own answer.

Open a terminal in `bridge-lab`. The first command should print nothing. If it lists files, commit them before you go on.

```bash
git status --short
uv run pytest -q
uv run python labs/lab2_rain.py
```

The last command prints three lines. Write them down. They are the numbers that every later version must reproduce.

## Part 1: The row ledger {#part1}

An agent gives you a script that prints one plausible number. If you have no numbers of your own, the only thing you can do is believe it. This part takes about 20 minutes. The task is to compare the recorded daily bicycle counts with the rain of the same day. For this the two tables must be joined, that is, their rows are matched by date, as you match two class lists by student number ([Joining tables](week3.html#joins)).

:::predict The hourly file has 124,128 rows and the weather file has 5,172, one per day. After a correct join for a daily analysis, how many rows are there, and how many would there be if you joined the hourly rows directly to the weather?
5,172 for the daily analysis: one row per date. 124,128 if you join the hours directly, because each day of weather is repeated on its 24 hours. Both joins succeed without an error. Only the row count tells you which one happened.
:::

A **row ledger** records how many rows enter each step of a pipeline and how many leave it. Changing the set of rows without saying so is an easy mistake for an agent to make, and a ledger is a cheap way to see it. Compute it yourself before you delegate, so that the agent's work cannot influence it.

```python run
from src.bridge import load_hourly, load_weather, daily_totals

h, w = load_hourly(), load_weather()
d = daily_totals(h)
j = d.merge(w, on="date", how="left", validate="one_to_one", indicator=True)
print("hourly rows:", len(h), "| NULL counts:", int(h.total.isna().sum()))
print("dates:", len(d), "| with missing hours:", int((d.hours_missing > 0).sum()), "| with total 0:", int((d.total == 0).sum()))
print("rows after the join:", len(j), "| dates without weather:", int((j._merge != "both").sum()))
```

In the code, `merge` is the join in pandas. `how="left"` keeps every date of the daily table, `validate="one_to_one"` stops with an error if a date appears twice in either table, and `indicator=True` adds the column `_merge`, which says whether a row found a partner. A NULL count is an hour for which no count was recorded, which is different from a count of zero ([Missing values and logic](week3.html#null)).

Open `labs/lab2_brief.py`. It computes three of these numbers and leaves four lines unfinished. Complete them, run `uv run python labs/lab2_brief.py`, and compare with the output above. Then use the widget to see what other choices do to the ledger.

:::widget lab2-ledger Three choices, eighteen ledgers
Pick how NULL counts are treated, what one row is, and whether a filter is applied. The bars show the rows after each step, and the tiles show what the script would report. Every combination was computed from the course data. Find two settings that give the right row count and a wrong table.
:::

:::quiz
A script prints "5,172 rows" and a gap of -1227.3, the mean daily count on wet days minus the mean on dry days. Its first line is `hourly = load_hourly().dropna()`, which removes every row that has a missing value. Which entry of your ledger shows that something changed?
- [ ] Rows after the join, because rows were dropped. :: 30 hourly rows were dropped, but no date lost all of its hours, so the join still has 5,172 rows.
- [ ] The gap, because it is computed from fewer rows. :: A daily sum already skips NULL hours, so every daily total is the same and the gap does not move.
- [x] Dates with missing hours: the ledger says 17, and this table would report 0. :: The NULL rows were removed before `daily_totals` could count them. Only a count of the missing hours can see it.
- [ ] Nothing shows it, so the change is harmless. :: Seventeen incomplete days now look complete. A later analysis of single days would use a 13-hour total as a full day.
:::

## Part 2: Review a planted patch {#part2}

A real change from an agent does not tell you how many mistakes it contains. If you find two, you cannot know whether there were two or five, so you cannot know how good your review was. This part takes about 35 minutes. Before you review an agent's work, practise on a patch whose mistakes are known to exist. A **patch** is a file that describes a change as a [diff](first_steps.html#diff): the lines to remove and the lines to add. `labs/lab2_patch.diff` changes `labs/lab2_rain.py` in five places. All five are things an agent can do with good intentions.

### Apply and observe

Start from a commit, check that the patch fits, apply it, and look at the size of the change before you read it.

```bash run
git init -q
git add -A
git commit -q -m "Start of lab 2"
git apply --check labs/lab2_patch.diff && echo "the patch applies cleanly"
git apply labs/lab2_patch.diff
git diff --stat
```

Your folder is already a repository. In place of the first three lines, commit Part 1: `git add labs/lab2_brief.py`, then `git commit -m "Lab 2: row ledger"`. `git apply --check` changes nothing: it only reports whether the patch fits the files. Now run the script and the three tests.

```bash run fail
uv run python labs/lab2_rain.py
uv run pytest -qq --tb=no labs/lab2_test.py
```

Compare with the three lines you wrote down. The first line is unchanged, the second is not, and the third has moved by more than 400. Two tests fail and one passes. The option `-qq` prints one character per test, and `--tb=no` hides the long report.

:::quiz
The patched script prints `dates: 5172`. The test `test_one_row_per_date` fails with `assert 5167 == 5172`. Both statements come from the same run. What explains them?
- [ ] The test is wrong, because the script reports 5,172. :: The test measures the length of the table, and the print statement may not. Of the two sources, the test is the one that looked, so check where the printed number comes from.
- [ ] pytest loaded an older version of the script. :: pytest imports the file as it is on disk when the test starts, and both commands ran on the same file a few seconds apart. Look for the difference inside the script: compare the line that prints with the table.
- [ ] The table has 5,172 rows, and five of them are duplicates. :: The same test also checks that the dates are unique, and its message says the length is 5,167.
- [x] The printed number is not computed from the table. The table has 5,167 rows. :: A printed count is only evidence if it is `len(result)`. Here the print contains a constant, which you can confirm in the diff.
:::

### Find the five mistakes

Read `git diff` line by line. For each changed line, write down what it does and which check would notice it. Then open `labs/lab2_review.py` and complete the unfinished measurements 1 and 2, one for each of the first two mistakes. Compute from the raw data and not from the patched script, so that your numbers do not depend on the code under review. The solution measures all five.

:::exercise The five planted mistakes
List the five mistakes. For each one say what it does to the table, the plot or the report, whether one of the three tests catches it, and which cheap check would. Give the consequence of mistakes 1 and 2 as numbers.
---solution---
The consequences, computed from the raw data:
```python run
from src.bridge import load_hourly, load_weather, daily_totals
h, w = load_hourly(), load_weather()
d = daily_totals(h)

def gap(t):
    return round(t.loc[t.precip_mm >= 1, "total"].mean() - t.loc[t.precip_mm < 1, "total"].mean(), 1)

correct = d.merge(w, on="date", how="left")
filled = daily_totals(h.fillna(0))
late = d.merge(w.assign(precip_mm=w.precip_mm.shift(-1)), on="date", how="left")
kept = correct[correct.total > 0]
print("1 hours missing:", int(d.hours_missing.sum()), "->", int(filled.hours_missing.sum()))
both = late.precip_mm.notna() & correct.precip_mm.notna()   # dates with a rain value in both tables
print("2 rain value changed:", int((late.precip_mm != correct.precip_mm)[both].sum()),
      "| moved between wet and dry:", int(((late.precip_mm >= 1) != (correct.precip_mm >= 1))[both].sum()),
      "| left without rain:", int(late.precip_mm.isna().sum()), "| gap:", gap(correct), "->", gap(late))
print("3 dates:", len(correct), "->", len(kept), "| gap:", gap(correct), "->", gap(kept))
print("4 largest plotted value:", correct.total.max(), "->", round(correct.total.max() / 24, 1))
print("5 printed 5172, real rows:", len(kept))
```

| | Changed line | Consequence | Caught by the three tests? | Cheapest check |
|---|---|---|---|---|
| 1 | `daily_totals(hourly.fillna(0))` | hours missing 30 to 0; the 17 incomplete days look complete; the gap does not move | yes, `test_missing_hours_are_kept` | compare the NULL count with the ledger |
| 2 | `precip_mm.shift(-1)` | every date gets the rain of the next day; 3,532 values differ, 1,427 dates move between wet and dry, the last date has no rain at all, and the gap falls from 1,227.3 to 813.5 | **no** | look up one date in the weather file |
| 3 | `result[result["total"] > 0]` | the five days of zeros leave the table; 5,167 dates; the gap moves by 0.6 | yes, `test_one_row_per_date` | compare the row count with the ledger |
| 4 | `result["total"] / 24` in the plot | the axis says "Recorded daily count" and shows hourly means; the largest point is 281.5 instead of 6,755 | **no** | read the axis values against a number you know |
| 5 | `print("dates:", 5172)` | the report states 5,172 while the table has 5,167 | **no** | search the diff for numbers written as constants |

Three of the five pass the tests. Mistake 2 is the most harmful and the least visible: all rows are present, no NULL count was touched, and a third of the result is gone. Count the moved dates only where both tables have a rain value. The last date lost its rain, so it is in neither group, which is different from moving. Mistake 3 has almost no effect on the number, and it is still a mistake, because the brief did not allow the script to decide which days count. Mistake 5 hides mistake 3 from anyone who reads only the output. Mistakes 2 and 3 together explain the printed -812.4: the shift alone gives -813.5, and removing the five zero days moves it a little further.
:::

### Make one test that catches what the others miss

Mistake 5 passes all three tests. On the real data a correct script also prints 5,172, so only a table of another length can separate a computed count from a constant. The file `labs/lab2_test.py` already contains a finished helper, `printed_for_four_days`. It runs `main()` on four invented days and gives your test the printed lines. Add this at the end of the file, while the patch is still applied:

```python
def test_printed_count_is_the_real_count(printed_for_four_days):
    assert printed_for_four_days[0] == "dates: 4"
```

```bash run hide
cat >> labs/lab2_test.py <<'END'


def test_printed_count_is_the_real_count(printed_for_four_days):
    assert printed_for_four_days[0] == "dates: 4"
END
```

```bash run fail
uv run pytest -qq --tb=no labs/lab2_test.py
```

The new test is the fourth character, and it fails, as it should. Now restore the correct script and run the tests again.

```bash run
git restore labs/lab2_rain.py
uv run pytest -qq labs/lab2_test.py
git status --short labs
```

All four tests pass on the correct script. You have seen the new test fail on the mistake and pass without it. In your folder, `git status` also lists `labs/lab2_review.py`. Commit both files.

## Part 3: One precise brief {#part3}

The patch in Part 2 had five mistakes that somebody planted. A real agent plants nothing: it takes every decision that your text left open, and you see only the result. This part takes about 25 minutes. You brief an agent, let it write a script in a separate folder, and check the result against your ledger.

### Write the brief

Write your own brief in a text file, for example `lab2_my_brief.md` in your home folder. The task: a script `labs/rain_experiment.py` that saves one scatter plot, `figs/rain_experiment.png`, of the daily count against the rain of the same date, and prints the number of dates, the missing hours and the wet minus dry difference. Use the four parts from [the chapter](week2.html#brief): goal, context, constraints, done when. Every number in your ledger is a constraint the agent can be held to. Do not open the reference brief until you have yours.

:::qa A reference brief, for comparison after you have written yours
```prompt
GOAL
Edit labs/rain_experiment.py so that it saves figs/rain_experiment.png:
a scatter plot of the recorded daily count against the precipitation
of the same date, and prints three lines: dates, hours missing,
and the mean daily count on wet days minus the mean on dry days.

CONTEXT
- Use load_hourly(), load_weather() and daily_totals() from src/bridge.py.
- One row is one calendar date. There are 5172 dates.
- total has 30 NULL hours on 17 dates. daily_totals() counts them.
- Five dates have a recorded total of 0. Keep them.
- A day is wet when precip_mm >= 1.0 on the same date.

CONSTRAINTS
- Do not drop, fill or filter any row. If you want to, stop and ask.
- Join by date with validate="one_to_one".
- Edit only labs/rain_experiment.py. Do not touch tests, src or data.
- Label both axes with the quantity and the unit.

DONE WHEN
- The script prints dates: 5172 and hours missing: 30.
- uv run pytest -q passes with the tests unchanged.
- You show me the commands you ran and their output.
```
Look at the second line of DONE WHEN. `uv run pytest -q` runs the two tests in `tests/`: one compares the raw files with their recorded checksums, the other checks the shapes of the two tables. Neither runs the new script, so an empty `rain_experiment.py` passes them. The script itself is checked below by `labs/lab2_contract.py`, which the agent never sees.
:::

### Make a clean folder

An agent reads the folder it is started in, and it can read the Git history too. Your `bridge-lab` holds a correct solution of this task, `labs/lab2_rain.py`. An agent that finds it can copy it, and then you learn nothing about your brief. So the agent gets a new folder, built from the course download.

```bash
cd ..
cp -R course-download/starter rain-precise
cd rain-precise
uv run python -c "import shutil; from pathlib import Path; shutil.rmtree('labs'); shutil.rmtree('evidence', ignore_errors=True); Path('labs').mkdir(); Path('labs/rain_experiment.py').write_text('# Rain and cycling. Run from the project root.\n')"
git init
git add -A
git commit -m "Baseline"
git tag baseline
uv run pytest -q
```

In PowerShell, write `Copy-Item -Recurse` for `cp -R`. The long line empties the `labs` folder and puts one empty script there. The tag `baseline` names the starting state, so that every later change can be compared with it. The last command should report 2 passed.

### Run the agent

Start `opencode` in `rain-precise`.

:::steps
1. **Model.** Type `/models` and confirm that `opencode/big-pickle` is selected and offered free of charge. If it is not, or if it does not answer within a minute, do not accept a paid model. Go to [If the agent is not available](#fallback).
2. **Plan.** Press Shift+Tab until the agent is Plan, and paste your brief. Read the plan. If the agent asks a question, your brief left something open: note what it was.
3. **Build.** Press Shift+Tab until the agent is Build, and send: `Carry out your plan.`
4. **Prompts.** Read every permission prompt and answer **Allow once**, never Allow always. When the agent asks to run the script it has just written, open `labs/rain_experiment.py` and read it first. Reject a command that would change `data/raw`, `tests` or `src`, write outside the folder, or fetch from the web.
:::

### Check what came back

Leave OpenCode. Look at the changes first, then run the contract from `bridge-lab`.

```bash
git status --short --ignored
git diff baseline
cd ../bridge-lab
uv run python labs/lab2_contract.py ../rain-precise
```

`--ignored` matters: Git ignores `data/clean/`, so a plain `git status` does not list a file written there. The contract runs the script, lists every path that differs from `baseline`, and reports six checks. Its expected numbers are those of your ledger.

A contract checks the output. Four questions remain for you, and only the code and the figure can answer them:

- Is each printed number computed from the final table, or is it a constant?
- Is the rain joined by date, with `validate="one_to_one"`?
- Does wet mean `precip_mm >= 1.0`?
- Do both axes name the quantity and the unit, and does the vertical axis show daily counts?

If a check fails, find out whether your brief asked for it. If it did, the agent made a mistake. If it did not, improve the brief: that line is what you learned today.

:::quiz
The agent's script prints `dates: 5172` and `hours missing: 30`, exactly as your brief demanded. What have you established?
- [ ] That the table is correct. :: Two numbers match. The rain could still come from the wrong day, as in mistake 2.
- [ ] That the agent followed the whole brief. :: It satisfied the two lines that you can see in the output. The other lines need their own evidence.
- [x] That the output contains the two numbers. Whether they are computed from the table is shown only by the code or by your own count. :: Mistake 5 printed the right number of dates from a constant. Confirm the two numbers yourself and then read the code for the join, the plot and the definition of wet.
- [ ] Nothing, because an agent wrote the script. :: The check is real evidence about what it checks, whoever wrote the code.
:::

## If the agent is not available {#fallback}

The free model may be slow, limited or gone, and the network may fail. The course download contains a script that the same model wrote from the reference brief in December 2026. Write your own brief and make the folder `rain-precise` as described in Part 3. Then, from `rain-precise`, copy the recorded script into it:

```bash
cp ../course-download/reference/lab2_recorded_precise.py labs/rain_experiment.py
```

Read the script, stay in this folder, and continue in [Part 3](#part3) under "Check what came back". The contract runs the script and makes its figure. You are now judging the result of the reference brief, so also note where your own brief says more or less.

Do not paste course material into another chat service to save time. You would have to review that output in the same way, and you do not know its privacy terms.

## What you should be able to do now {#done}

Check each line honestly. If one is missing, the part in brackets is the one to repeat.

- Write down the row counts of a pipeline before anybody else writes the code ([Part 1](#part1)).
- Name a mistake that leaves the row count and the final number unchanged ([Part 1](#part1)).
- Read a diff and say, for each changed line, which check would notice it ([Part 2](#part2)).
- Show that a new test fails on the mistake and passes on the correct script ([Part 2](#part2)).
- Write a brief with a goal, context, constraints and a testable end ([Part 3](#part3)).
- Say what a passed contract establishes and what it leaves open ([Part 3](#part3)).

## Optional challenges {#extension opt}

These are independent of each other and open to everybody. Each takes about 15 to 30 minutes.

### Vague against precise

The one-sentence brief in the lecture was *"Make a plot of rain and cycling."* Before you try it, answer three questions. What will one row of the agent's table be, an hour or a day? How many rows will the final table have? What will the agent do with the 30 hours that have no count?

:::predict Another student in the course answers the first question differently from you. Which of you is right?
Neither is wrong. The sentence does not say what a row is. A script with hourly rows and a script with daily rows both "make a plot of rain and cycling". If two people read the sentence differently, an agent cannot know which reading you meant.
:::

Make a second folder, `rain-vague`, with the recipe from Part 3. Start a new session there, follow the same four steps, and send exactly this:

```prompt
Make a plot of rain and cycling. Write the code in labs/rain_experiment.py.
```

Run the contract on `../rain-vague` and compare the two results: what one row is, how many dates remain, what happened to the missing hours, what "wet" means, and which files were written. Several of the six checks can fail although the agent did what you asked, because the brief never asked for those numbers. Without an agent, use `reference/lab2_recorded_vague.py` from the course download.

One pair of runs cannot show that precise briefs always win. It can show which decisions the agent took that you had taken yourself in the precise brief.

:::qa Recorded runs of December 2026. Open this after you have your own notes.
These four runs were recorded in December 2026 with OpenCode 2.6.7 and `opencode/big-pickle`, in clean folders with one empty script. The permission rules were approved in advance, so nobody answered prompts, which is why the times are short. Your runs will differ: the model can change, and the same model gives a different script each time.

| | Vague, run 1 | Vague, run 2 | Vague, run 3 | Reference brief |
|---|---|---|---|---|
| Time | 94 s | 116 s | 100 s | 69 s |
| Dates kept | 5,155 | 5,155 | 5,172 | 5,172 |
| The 30 missing hours | dropped the 17 incomplete days, and said so | dropped the 17 incomplete days, and said so | never mentioned; printed `Missing total: 0` | printed `hours missing: 30` |
| Rain was | five categories, dry meaning 0 mm | six bins, dry meaning 0 mm | rain when `precip_mm > 0` | wet when `precip_mm >= 1.0` |
| Reported | mean per category, 3,253 for dry | 3,253 for dry, 1,265 above 20 mm, correlation -0.411 | row counts only | -1227.32 |
| Wet minus dry from 1 mm | not given | not given | not given | given |
| Files written | a figure and a CSV in `data/clean/` | a figure and a CSV | a figure and a CSV | one figure |
| Called the counts | cyclists | cyclists | bicycle crossings | cyclists per day |

No vague run used the definition of wet you had in mind, and no two of them cut the rain into the same groups. Runs 1 and 2 decided by themselves to drop the incomplete days. `AGENTS.md` asks for such a decision to be reported, and they did report it. Run 3 looked for missing values in the daily totals, where there are none, and concluded that nothing was missing. The brief did not ask for a CSV. `AGENTS.md` says where derived files go, and every vague run made one in a folder that Git ignores. The precise run did what its brief said, and it still called crossings "cyclists" on the axis, because the brief did not say what to call them. Three runs show what can happen. They do not show how often, and one precise run is not proof either.

The scripts of run 3 and of the reference brief are in the course repository as `reference/lab2_recorded_vague.py` and `reference/lab2_recorded_precise.py`.
:::

### The hourly reading

:::exercise The ledger of the other reading
Suppose an agent joins the hourly rows directly to the weather, without `daily_totals`. (a) Write its ledger: rows after the join, and the unit of one row. (b) Compute its "wet minus dry" and state the unit. (c) Multiply by 24. Is the result the daily figure of -1227.3? Explain the difference.
---solution---
```python run
from src.bridge import load_hourly, load_weather
h, w = load_hourly(), load_weather()
hourly = h.assign(date=h.timestamp.dt.normalize()).merge(w, on="date", how="left", validate="many_to_one")
per_hour = hourly.loc[hourly.precip_mm >= 1, "total"].mean() - hourly.loc[hourly.precip_mm < 1, "total"].mean()
print("rows after the join:", len(hourly))
print("wet minus dry:", round(per_hour, 2), "crossings per hour | times 24:", round(per_hour * 24, 1))
```
(a) 124,128 rows, and one row is one hour. Note `validate="many_to_one"`: many hours share one day of weather, and pandas confirms that no date appears twice in the weather file. (b) -51.11 crossings **per hour**. A report that says "51 fewer crossings on wet days" would be wrong by a factor of 24 and would look perfectly reasonable. (c) Times 24 gives -1226.7, close to -1227.3 and not equal. A mean over hours divides by the number of *recorded* hours. Thirty hours have no count, so 17 days contribute fewer than 24 hours, and fourteen of those days really had only 23 hours because the clocks went forward. The two readings answer slightly different questions even after the unit is repaired, which is one more reason to fix the unit of analysis in the brief.
:::

### Close the remaining holes

Your tests now catch mistakes 1, 3 and 5. Apply the patch again with `git apply labs/lab2_patch.diff`, and add tests to `labs/lab2_test.py` until mistakes 2 and 4 are caught as well. The file has finished helpers. A test receives a helper by naming it as an argument, and you write only the assertion. Run `git restore labs/lab2_rain.py` at the end.

| Helper | What your test receives | A mistake it can show |
|---|---|---|
| `four_days` | an hourly table and a weather table of four invented days | 1 and 2: by hand the gap is $15 - 45 = -30$ |
| `plotted_counts` | the values `plot()` puts on the vertical axis | 4: compare the largest with `result["total"].max()` |
| `printed_for_four_days` | the lines `main()` prints when the data are those four days | 5: the first line must be `dates: 4` |

:::exercise Write a test that catches the shifted rain
Mistake 2 passes all three tests. Write a check that fails on it, without using any number produced by the script. Explain why a test on the row count could never work.
---solution---
The weather file is the authority on which rain belongs to which date. So compare the column of the table with the file, date by date.
```python run
from src.bridge import load_hourly, load_weather, daily_totals
h, w = load_hourly(), load_weather()
d = daily_totals(h)
correct = d.merge(w, on="date", how="left")
late = d.merge(w.assign(precip_mm=w.precip_mm.shift(-1)), on="date", how="left")
in_file = w.set_index("date")["precip_mm"]
for name, table in [("correct", correct), ("patched", late)]:
    in_table = table.set_index("date")["precip_mm"]
    same = in_table.eq(in_file.reindex(in_table.index))
    print(f"{name}: {int(same.sum())} of {len(same)} dates carry the rain of their own date")
```
As a test: `pd.testing.assert_series_equal(in_table, in_file.reindex(in_table.index), check_names=False)`. It fails on the patched table and passes on the correct one. The 1,639 dates that agree after the shift are days whose rain happens to equal the next day's, most of them dry days followed by a dry day. A row count cannot see the mistake, because a shift moves values and keeps every row. The general lesson: a test on the *shape* of a table says nothing about whether the right value sits in the right row. For that you need a comparison with a source that the code under test did not produce.
:::

:::quiz
You add a test with the patch applied, and it passes at once. What have you learned about the test?
- [ ] That the patch is correct in the respect the test covers. :: You already know that the patch contains five mistakes. A pass here says more about the test than about the patch.
- [x] That this test does not expose the combined patch, so it has not yet closed a hole. :: A test earns its place when you have seen it fail for the reason it was written. To be sure of the reason, restore the script, retype the one changed line you are aiming at, and run the test against that mistake alone.
- [ ] That pytest did not collect it. :: Possible, and easy to rule out: the number of characters printed by `-qq` tells you how many tests ran.
- [ ] That the mistake was repaired by another test. :: Tests report. They do not change the script, so all five mistakes are still in it. A pass means that this test exposes none of them.
:::

### Rain and the season

:::grad
The gap of 1,227 compares all wet days with all dry days, and wet days are more common in the months when fewer people cycle anyway. (a) Compute the gap inside each calendar month, and the mean of the twelve gaps weighted by the number of wet days in each month. Round only when you print. (b) Explain in three sentences why this number is smaller than 1,227, using the share of wet days in January and in July. (c) State the assumptions under which the weighted number could be read as an effect of rain on the days that were wet, and one reason to doubt them for this data. (d) Add a test for your stratified function on a table of eight invented days in two months, with the expected value computed by hand. A worked solution is in `reference/lab2_review.py` (the functions `stratified_gap` and `extension`) and in the last test of `reference/lab2_test.py`.
:::
