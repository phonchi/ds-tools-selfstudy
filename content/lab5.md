# Lab 5

### What you will find out

A classifier reaches 98% accuracy on data that contain nothing to learn. You will find the one line that causes this, repair it with a pipeline, and test the repair on new people and on data with a real signal. Then you will judge fourteen features for a forecast by asking when each value becomes known.

This lab is optional practice for one person, after the lecture. Nothing is handed in. The core takes about 80 minutes, and you can stop after any section. You need the project folder `bridge-lab` from [Set up your computer](setup.html). If you want to review first, read [Pipelines](week5.html#pipeline) in week 5.

## Start {#start}

This takes about 5 minutes. Open a terminal in `bridge-lab` and check that the files and the libraries are there. **Do not run the lab scripts yet.** The first of them prints the result that you are going to predict.

```bash
ls labs/lab5_*.py
uv run python -c "import sklearn, numpy, pandas; print('ready')"
```

You should see four files and the word `ready`. If a file is missing, get the newest version of the course project. If scikit-learn cannot be imported, run `uv sync`.

The scripts have gaps, which are marked in the code. They run before you fill them in. To try a code block from this page, save it as `try5.py` directly in `bridge-lab`, not in `labs/`, and run `uv run python try5.py`.

## Find the leaking line {#celebrate}

A score of 98% is the kind of result that is reported without a second look, because every step of the method sounds careful. If you cannot find where such a score comes from in somebody else's script, you are unlikely to find it in your own.

This takes about 25 minutes. The story: a colleague measured 5000 features on 50 people, chose the 20 best, and checked a logistic regression with 5-fold cross-validation. A feature is one measured column. A logistic regression is one kind of classifier, a rule that puts each person into one of two classes, and its accuracy is the share of people it puts into the right class. Cross-validation tests the rule on people it was not fitted to: each fifth of the people takes a turn as the exam ([week 5](week5.html#cv)). She repeated the study with ten different groups of people.

:::steps
1. **Predict.** Read `make_data` in `labs/lab5_noise.py`. Do not run anything. Write down three numbers: (a) the accuracy that *any* classifier should reach on new people from this world, (b) the average that the colleague's script will report, (c) that average if each study had 500 people and not 50. If you remember (a) and (b) from the lecture, (c) is your real prediction.
2. **Run.** `uv run python labs/lab5_noise.py`. Compare with (a) and (b). Keep (c) for the experiments below.
3. **Search.** Read the function `brilliant` and find the single line that is responsible. You may add `print` lines. Try it for ten minutes without an agent or a search engine.
4. **Explain.** Write down in two sentences how the leak works, without the word "leakage".
:::

:::predict What does the script print? Open this after you have written down your numbers.
```bash run title="What the script prints at the start"
uv run python labs/lab5_noise.py
```

A classifier should reach one half on new people. The features are random numbers, and half of the labels belong to each class, so no rule can do better on average. The script reports 0.95 on average, and up to 1.00. One of the ten groups gives the 98% of this lab's title.
:::

### Two experiments that narrow it down

If you are stuck after ten minutes, do not stare at the code. Change one thing at a time and predict the effect. The first line of the output repeats the original study.

```python run hide
import sklearn.ensemble, scipy.linalg, scipy.stats
from threadpoolctl import threadpool_limits
threadpool_limits(1)
```

:::predict What happens to the average score with 20 columns, and what with 500 people?
```python run title="What does the score depend on?"
import numpy as np
from labs.lab5_noise import SEEDS, brilliant

print("p = 5000:", np.mean([brilliant(s) for s in SEEDS]).round(2))
print("p =   20:", np.mean([brilliant(s, p=20) for s in SEEDS]).round(2))
print("n =  500:", np.mean([brilliant(s, n=500) for s in SEEDS]).round(2))
```

With `p=20` there is nothing to choose, since all 20 columns are kept. The miracle disappears. So the classifier and the folds are innocent, and the *choice* is the suspect. With 500 people the false correlations are smaller and the score falls, but it stays far above one half. **More data reduces this leak and does not remove it.**
:::

:::quiz
Which line contains the leak?
- [ ] `rng = np.random.default_rng(seed)` :: Without the seed, the numbers would change from run to run. The high score would remain.
- [x] `X20 = SelectKBest(f_classif, k=20).fit_transform(X, y)` :: It uses all labels, including those of the people who are tested later.
- [ ] `return StratifiedKFold(5, shuffle=True, random_state=seed)` :: The folds are fine. Shuffling is right here: the rows have no order in time and no groups, and each test fold gets five people of each class.
- [ ] `return cross_val_score(LogisticRegression(), X20, y, ...)` :: This call is correct for the data it receives. The damage is already in `X20`.
:::

:::exercise See the leak in one person
Take the first person of seed 2031 as the only test person. Choose the 20 best columns twice: with all 50 labels, and without this person. How many columns do the two lists share?
---solution---
```python run
from sklearn.feature_selection import SelectKBest, f_classif
from labs.lab5_noise import make_data

X, y = make_data(2031)
everybody = SelectKBest(f_classif, k=20).fit(X, y).get_support(indices=True)
without = SelectKBest(f_classif, k=20).fit(X[1:], y[1:]).get_support(indices=True)
print("columns in both lists:", len(set(everybody) & set(without)), "of 20")
```
Removing one person of fifty already changes the list. The columns that enter because of this person tend to be columns in which this person happens to agree with their class. That is exactly the information which a test must not contain.
:::

## Repair it, and test the repair {#repair}

You know which line leaks. Changing it is not yet a repair that you can trust: a lower score could come from an honest method or from a new mistake, and the score alone does not say which. This takes about 25 minutes. Work in `labs/lab5_noise.py`. All imports that you need are already at the top of the file.

**Task A.** Fill the gap in `repaired`. The column choice and the classifier must become one object, and `cross_val_score` must receive that object together with the *original* `X`. The help is in [week 5, Pipelines](week5.html#pipeline).

**Task B.** Fill the gap in `on_new_people`. This is the check that needs no theory: ask 2000 people who were not in the study.

Then run `uv run python labs/lab5_noise.py` again. All four lines should now show numbers.

:::predict The repaired score will be near 0.5. How would you notice if your repair were simply broken and always gave 0.5?
Give it a world in which there *is* something to find. The last line of the script sets `effect=1.5`: ten of the 5000 columns now differ between the classes by 1.5 [standard deviations](chance.html#spread), the usual measure of how far values lie from their mean. A working pipeline should now be clearly better than chance. (It need not find all ten columns in every fold.) A test that can only say "nothing here" is not a test. In medicine this is called a positive control.
:::

:::exercise Fill both gaps
Write both functions and run the script. Try for at least 15 minutes before you open the solution. Then compare line by line.
---solution---
```python run title="The two functions, with a short check"
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from labs.lab5_noise import SEEDS, folds, make_data

def repaired(seed, **kw):
    X, y = make_data(seed, **kw)
    pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
    return cross_val_score(pipe, X, y, cv=folds(seed)).mean()

def on_new_people(seed, n_new=2000):
    X, y = make_data(seed)
    pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression()).fit(X, y)
    X_new, y_new = make_data(seed + 1000, n=n_new)
    return pipe.score(X_new, y_new)

print(f"repaired on noise:         {np.mean([repaired(s) for s in SEEDS]):.2f}")
print(f"new people:                {np.mean([on_new_people(s) for s in SEEDS]):.2f}")
print(f"repaired with real signal: {np.mean([repaired(s, effect=1.5) for s in SEEDS]):.2f}")
```
Copy only the two functions into `labs/lab5_noise.py`. On noise the repaired score is 0.45 on average, and the new people give 0.50. Both agree with "nothing to learn", because an average over ten studies of 50 people still moves by a few hundredths. With a real signal the same pipeline reaches 0.94. The repair removes the false success and keeps the true one.
:::

:::quiz
Your repaired pipeline gives 0.34 on one seed. It is below 0.5. Is the pipeline still broken?
- [ ] Yes. A correct pipeline gives exactly 0.5. :: With 50 test answers, the score moves. The value 0.5 is an average over many studies.
- [ ] Yes, and I should turn all predictions around and reach 0.66. :: On new people the turned model would also be right half of the time. The 0.34 is chance.
- [x] Not necessarily. One study with 50 people is noisy, so I look at the average over many seeds and at the 2000 new people. :: Both are close to one half. This is also a warning about single impressive scores.
- [ ] No, but I should choose a seed that gives 0.5. :: Choosing the seed by its result is the same error as choosing the best column by its result.
:::

## Which features may a forecast use? {#forecast}

A forecast that was tested with values from the future gets a good score in the test and fails on the first real morning, when those values do not exist yet. This takes about 25 minutes. It is a reading exercise: you mark a list, and the code is already complete.

In the noise study, information leaked from the test people. In a forecast, it leaks from the future. The task is to predict the total of a day on the Fremont Bridge. The forecast is issued at **00:05 on that day**. We assume that the complete total of the day before has arrived by then. In the tables, "yesterday" means the day before the target day.

### First, the baselines

A baseline is a forecast that needs no learning. It is scored on the *same* five test periods as the model, or the comparison is not fair. The error is the mean absolute error (MAE), in bicycles per day: the average distance between forecast and count, where 100 too many and 100 too few both count as 100. The five test periods are five blocks of 365 days, and for each block the model is fitted only to the days before it ([Predicting the next day](week5.html#time)).

```python run title="Two baselines and a very small model"
import numpy as np
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import TimeSeriesSplit
from labs.lab5_forecast import load_table, rolling_score

def baseline_score(table, column):
    return np.mean([mae(table["y"].iloc[test], table[column].iloc[test])
                    for _, test in TimeSeriesSplit(5, test_size=365).split(table)])

table = load_table()
develop = table[:"2024"]
print("yesterday:          ", round(baseline_score(develop, "yesterday")))
print("same day last week: ", round(baseline_score(develop, "last_week")))
print("model on `yesterday`:", round(rolling_score(develop, ["yesterday"])))
```

"Yesterday" is the stronger baseline in the development years: 584 against 609 bicycles. A model that only knows yesterday's count reaches 571, hardly better than repeating it. More features could help, if they are allowed.

### Mark the features

Warm up with six features that are not in the file.

:::widget lab5-audit Would I know this at the moment of prediction?
Judge each feature before you look at the answer. The bar shows which days the value is about. The question is when the value becomes *known*, and those are different things.
:::

Now open `labs/lab5_proposal.py`. It contains fourteen features in the form that a coding agent might propose. On paper, write for each one: the latest data it uses, and allowed or not. Read the *code*, not the name. Two words decide most cases. `rolling(7).mean()` is the mean of a window of seven rows that ends with the row itself, and `shift(1)` moves a column down by one row, so that each day sees the value of the day before. Do not run a model.

:::predict Which features are not allowed? Open this only when you have marked all fourteen.
Seven of the fourteen have to go.

| Feature | Why it is not allowed at 00:05 |
|---|---|
| `mean_7` | `rolling(7)` without `shift(1)`: the window contains the target day |
| `change` | Target minus yesterday. Together with `yesterday` it gives the answer exactly |
| `month_level` | The mean of the whole month includes the target day and later days |
| `weekday_level` | The mean over all years, including the test years |
| `rain` | Observed rain of the target day |
| `early_riders` | Counted on the morning of the target day |
| `rain_yesterday` | The day is over, but the value comes from an archive that was compiled later. Nothing in our files shows that it was available at 00:05 |

The last one is the hardest. The [documentation of the archive](https://open-meteo.com/en/docs/historical-weather-api) lists a delay of five days for ERA5, one of its main sources. An archive value is no proof that the value was available then. If you find a source with the time of publication, you may put the feature back.

`holiday` and `weekend` describe the target day, but the calendar is known in advance. `change_yesterday` uses the two days before the target day.
:::

:::predict How much would each illegal feature have "helped"? Guess the three largest effects, then open.
```python run title="The price of honesty"
from labs.lab5_forecast import load_table, rolling_score

table = load_table()
develop = table[:"2024"]
ALLOWED = ["yesterday", "last_week", "mean_28", "change_yesterday", "weekend", "holiday", "season_cos"]
rejected = [c for c in table.columns if c not in ALLOWED + ["y"]]
print("ALLOWED only:", round(rolling_score(develop, ALLOWED)))
print("all fourteen:", round(rolling_score(develop, ALLOWED + rejected)))
for bad in rejected:
    print(f"  ALLOWED + {bad:14}", round(rolling_score(develop, ALLOWED + [bad])))
```

Look at four of them. With `change`, the error is almost zero, and most people would notice. With `early_riders` the model looks excellent, and it would be easy to believe. With `weekday_level` the score does not improve at all, so the score gives no warning. `rain_yesterday` even makes the error a little larger, so leaving it out costs nothing here. **The score does not tell you whether a feature is legal. Only the question about time does.**
:::

:::quiz
You ask a coding agent for features. Its comment above one of them says "uses data up to yesterday". The code is `day["total"].rolling(3).mean()`. What do you do?
- [ ] Accept it, because the comment states the time. :: The comment is a claim. The code averages the target day and the two days before it.
- [ ] Reject every feature of the agent. :: One error does not make the others wrong. Audit each of them.
- [ ] Keep it if the score improves. :: The score improves *because* of the leak.
- [x] Correct it to `shift(1).rolling(3).mean()` and check when these values were published. :: The window now ends on the day before the target day, which you can read in the code. The time of publication is a separate question, and the code does not answer it.
:::

:::quiz
A friend removes `holiday` from the list, because "it describes the target day". Is that right?
- [ ] Yes, features about the target day are never allowed. :: The rule is about when a value is *known*. Public holidays are fixed in advance.
- [ ] Yes, because it has low importance. :: Low importance is not a reason of legality, and the audit comes before the model.
- [x] No. The date of a public holiday is known long before the forecast is made. :: The same holds for weekday and season.
- [ ] No, because every feature that helps is allowed. :: `early_riders` helps a lot and is not allowed.
:::

## If something goes wrong {#trouble ref}

| Problem | What to do |
|---|---|
| `ModuleNotFoundError: labs` or `src` | Run from the project folder, and save your own test file there, not in `labs/` |
| The repaired score is still 0.95 | You passed `X20`, not `X`, to `cross_val_score` |
| `on_new_people` gives 0.95 | You chose the columns again with the new labels. Use the fitted pipeline |
| A line still says `not done yet` | The function still returns `None`. Save the file and run again |

## What you should be able to do now {#done}

- Point at the line in `brilliant` that leaks, and say how the labels of the test people got into the training.
- Put a selection step and a classifier into one pipeline, and give the pipeline the original data.
- Test a repair in two directions: noise must give about one half, and a real signal must be found.
- Judge a feature by the moment when its value is known, not by its name or by the score.

**The lab in one sentence**: a score is evidence only if the procedure that produced it could also have told you that there was nothing to find.

## Optional challenges {#extension opt}

These four challenges are independent of each other. Choose one that interests you, or none.

### Forecast 2025, once

This takes about 20 minutes. In `labs/lab5_forecast.py`, put the allowed names into `ALLOWED`, copy `baseline_score` from above into its gap, and fill the last gap, `evaluate_2025`. The steps are written there. Decide on your list *before* you run the script, because the script then opens the year 2025.

:::exercise Score the final model on 2025
Write `evaluate_2025` and run `uv run python labs/lab5_forecast.py`. Does the model beat both baselines? Which columns does it use most?
---solution---
```python run title="The function, with everything it needs"
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error as mae
from labs.lab5_forecast import load_table, model, show

ALLOWED = ["yesterday", "last_week", "mean_28", "change_yesterday", "weekend", "holiday", "season_cos"]

def evaluate_2025(develop, final):
    fitted = model().fit(develop[ALLOWED], develop["y"])
    show("model", mae(final["y"], fitted.predict(final[ALLOWED])))
    show("same day last week", mae(final["y"], final["last_week"]))
    show("yesterday", mae(final["y"], final["yesterday"]))
    r = permutation_importance(fitted, final[ALLOWED], final["y"], n_repeats=30,
                               scoring="neg_mean_absolute_error", random_state=2027)
    for i in r.importances_mean.argsort()[::-1]:
        print(f"  shuffle {ALLOWED[i]:17} MAE +{r.importances_mean[i]:.0f}")

table = load_table()
evaluate_2025(table[:"2024"], table["2025":"2025"])
```
Copy only the function into the lab file. The model beats both baselines: it is wrong by 489 bicycles per day on average, compared with 651 and 714. It leans mostly on last week's count, the weekend flag and yesterday's count. Several columns describe recent traffic, so they share the credit, and the single numbers should not be ranked too strictly. They tell you what the forecast uses. They do not tell you what would bring more cyclists to the bridge. [Week 5](week5.html#importance) explains why.

If your list differs from this one, your numbers differ too. If you change the list after seeing the result, 2025 is no longer a fresh test. The chapter has already shown results for 2025, so even now the year is not completely fresh.
:::

### Let the computer look for features from the future

This takes about 20 minutes. One part of the audit can be automated. Take a day, change the data of that day and of all later days, and compute the features again. If a feature *of that day* changes, it used data that did not exist when the forecast was issued.

```python run title="A test that catches features from the future"
import numpy as np
import pandas as pd
from labs.lab5_proposal import proposals
from src.bridge import daily_totals, load_hourly, load_weather

hourly = load_hourly()
day = daily_totals(hourly).merge(load_weather(), on="date").set_index("date")
CUTS = pd.to_datetime(["2015-02-11", "2018-07-04", "2021-10-31", "2024-06-05", "2024-12-30"])

def shake(table, later, columns, rng):
    """A copy in which every later value gets its own random change (or all get +1000 if rng is None)."""
    table, shape = table.copy(), (int(later.sum()), len(columns))
    table.loc[later, columns] += 1000 if rng is None else rng.integers(1, 1000, shape)
    return table

def late_features(make, rng):
    found = set()
    for cut in CUTS:
        day2 = shake(day, day.index >= cut, ["total", "tmax_c", "tmin_c", "precip_mm", "wind_kmh"], rng)
        hourly2 = shake(hourly, hourly["timestamp"] >= cut, ["total", "nb", "sb"], rng)
        before, after = make(day, hourly).loc[cut], make(day2, hourly2).loc[cut]
        found |= set(before.index[~np.isclose(before, after)])
    return found

late = late_features(proposals, np.random.default_rng(2027))
print("changed:    ", [c for c in proposals(day, hourly) if c in late])
```

The test catches six of the seven features that are not allowed. It misses `rain_yesterday`, because it asks which *rows of the table* were used. It cannot ask when a value in the table was published.

:::exercise Can you trust the test?
Here is an illegal feature: the change from the target day to the day after it, `day["total"].shift(-1) - day["total"]`. Run the check on it twice: once with the same 1000 added to every later value (`rng=None`), and once with random changes. Explain the difference.
---solution---
Add these lines to the block above.

```python run title="An illegal feature that a careless test misses"
def sneaky(day, hourly):
    return pd.DataFrame({"sneaky": day["total"].shift(-1) - day["total"]})

print("same change everywhere:", late_features(sneaky, None) or "nothing found")
print("random changes:        ", late_features(sneaky, np.random.default_rng(2027)) or "nothing found")
```
With equal changes, the difference between two later days stays the same, and the illegal feature passes. Random changes on several dates catch it. **Failing the test is proof of a problem. Passing it is not proof of innocence.**
:::

### Audit the features of an agent

This takes about 20 minutes and needs a network connection. Start `opencode` in the project folder and give it this brief. As in [week 2](week2.html#brief), it contains the goal, the limits and the check.

```prompt
Read src/bridge.py and labs/lab5_forecast.py.

Goal: propose 10 features to predict the total bicycle count of one day.
The forecast for a day is issued at 00:05 on that day.
The complete total of the day before is known by then. Nothing later is known.

Write one function proposals_agent(day, hourly) in a new file labs/lab5_agent.py.
It returns a DataFrame with one column per feature, indexed by date.
Above each feature write a comment: the latest moment whose data it uses.
Do not change any other file. Do not run a model. Do not add packages.
Then list the features in a table: name, idea, latest data used.
```

Read the diff before you accept it. The comments are the agent's **claims**. Mark each feature as you did above, from the code and not from the comment. Look for at least one window that contains the target day. If the agent changed other files, look at `git status`, restore them with `git restore <file>`, and give the brief again with the limits first.

### How fast does the leak grow?

This is the mathematical challenge, about 60 minutes. Work in `labs/lab5_extension.py`, which has a gap for each of the first two tasks.

1. Simulate the distribution of the *leaky* accuracy for $p=20,100,500,5000$ noise columns, with $n=50$ and 20 kept columns. Report the mean and the middle 90%.
2. On noise with $p=200$, search over the number of kept columns with `GridSearchCV` and a clean pipeline. Compare the best score of the search with the nested score.
3. Explain the growth in task 1. For independent normal noise and large $n$, a sample correlation is approximately normal with standard deviation $1/\sqrt n$. If $\ln p$ is also small compared with $n$, the largest of $p$ independent absolute values is roughly $\sqrt{2\ln(p)/n}$. Compare this with a simulation (20 seeds for each $p$), and say where the approximation must fail.

:::exercise Growth of the leak, and nested cross-validation
Run your own version before you compare.
---solution---
```python run
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.pipeline import make_pipeline
from labs.lab5_noise import brilliant, folds, make_data

for p in (20, 100, 500, 5000):
    a = np.array([brilliant(s, p=p) for s in range(100)])
    print(f"p = {p:5}: mean {a.mean():.2f}, middle 90% from {np.quantile(a, .05):.2f} to {np.quantile(a, .95):.2f}")

flat, nested = [], []
for s in range(20):
    X, y = make_data(s, p=200)
    search = GridSearchCV(make_pipeline(SelectKBest(f_classif), LogisticRegression()),
                          {"selectkbest__k": [1, 2, 5, 10, 20, 50, 100, 200]}, cv=folds(s))
    flat.append(search.fit(X, y).best_score_)
    nested.append(cross_val_score(search, X, y, cv=folds(s + 500)).mean())
print(f"best of the search {np.mean(flat):.2f}, nested {np.mean(nested):.2f}")
```
The leak grows quickly at first and then slowly. The search over eight settings lifts the score to 0.57 although the pipeline is clean, because the best of eight noisy scores is reported. The nested score is close to one half.

For the third task, compare the largest correlation with the rough formula. For normal noise and any fixed balanced labels there is also an exact law: $r^2$ has a beta distribution with parameters $\tfrac12$ and $\tfrac{n-2}{2}$. With $p$ independent columns, the median of the largest $|r|$ is the square root of the quantile of that law at $0.5^{1/p}$.

```python run
import numpy as np
from scipy.stats import beta
from labs.lab5_noise import make_data

for p in (20, 100, 500, 5000):
    top = []
    for s in range(20):
        X, y = make_data(s, p=p)
        Z = (X - X.mean(0)) / X.std(0)
        top.append(np.abs(Z.T @ (y - 0.5) / 0.5 / 50).max())
    print(f"p = {p:5}: largest |correlation| {np.mean(top):.2f}   exact median {np.sqrt(beta.ppf(0.5**(1 / p), 0.5, 24)):.2f}   rough formula {np.sqrt(2 * np.log(p) / 50):.2f}")
```
The simulation agrees with the exact law. The rough formula has the right shape in this range and is somewhat too large. It cannot be right for every $p$: with $n=50$ fixed, it passes 1 when $p$ is about $e^{25}$, while a correlation never exceeds 1 and the true maximum approaches 1. The approximation needs $\ln p$ to be small compared with $n$. The growth in this range is slow, and yet it is enough: twenty such columns together separate 50 people almost perfectly.
:::
