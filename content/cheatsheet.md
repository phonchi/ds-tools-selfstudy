# Cheatsheet

Find the task on the left, copy the command, and follow the link when you need the reason. Python examples run from the project folder with `uv run python`.

## Every week {#always}

| Question | Smallest check |
|---|---|
| Could a stranger rerun this? | Clone into an empty folder, `uv sync --locked`, run the README command |
| Did I lose or gain rows? | Print `len()` before and after every filter and join |
| Is a missing value hiding? | `isna().sum()` before any mean |
| Would chance alone do this? | Shuffle the labels 1000 times |
| Did the model see the answer? | Shuffle `y`; the score should fall to the baseline |
| Is the claim stronger than the check? | Write the claim, then the input that would break it |

## Week 1: shell, Git, uv {#w1}

| I want to | Command |
|---|---|
| see where I am, and what is here | `pwd`, `ls -la` |
| look at the start of a file | `head -n 5 file` |
| count lines | `wc -l < file` |
| search inside files | `grep -rn "word" src/` |
| count each different value | `cut -d, -f2 file.csv \| sort \| uniq -c \| sort -rn` |
| save output, add to a file | `> out.txt`, `>> out.txt` |
| start recording | `git init -b main` |
| see what changed | `git status`, `git diff`, `git diff --staged` |
| record a change | `git add file`, `git commit -m "Why"` |
| undo a published commit | `git revert COMMIT` |
| take a file out of the draft | `git restore --staged file` |
| work on a branch | `git switch -c name`, then `git switch main`, `git merge name` |
| build the exact environment | `uv sync --locked` |
| add a package | `uv add name` |
| run in the environment | `uv run python script.py`, `uv run pytest -q` |

Reasons: [chapter 1](week1.html).

## Week 2: working with an agent {#w2}

A brief that can be checked has six parts:

```text
GOAL        one sentence, one result
INPUT       file, columns, units, what a missing value means
RULES       what must not change; which files may be edited
DONE WHEN   a command that passes, or a number with a tolerance
SHOW ME     the diff, the command you ran, its real output
STOP AND ASK if a rule and the goal disagree
```

Read a patch in this order: which files changed, did a test change, did the number of rows change, how are missing values handled, does the code use information from the future, can I reproduce the number in a second way? Reasons: [chapter 2](week2.html).

## Week 3: tables and SQL {#w3}

```python run
import duckdb
q = """
SELECT year(timestamp) AS year, count(*) AS hours, count(total) AS recorded, sum(total) AS total
FROM 'data/raw/fremont_hourly.csv'
WHERE timestamp >= '2024-01-01'
GROUP BY ALL ORDER BY year
"""
print(duckdb.sql(q).df().to_string(index=False))
```

| I want to | SQL | pandas |
|---|---|---|
| keep some rows | `WHERE total > 500` | `d[d["total"] > 500]` |
| find missing values | `WHERE total IS NULL` | `d[d["total"].isna()]` |
| filter after grouping | `HAVING count(*) > 23` | filter the grouped result |
| keep all left rows | `LEFT JOIN b USING (date)` | `a.merge(b, on="date", how="left")` |
| find rows with no partner | `ANTI JOIN b USING (date)` | `merge(..., indicator=True)` |
| find duplicate keys | `GROUP BY k HAVING count(*) > 1` | `d[d.duplicated("k", keep=False)]` |
| compare with the previous row | `lag(total) OVER (ORDER BY t)` | `d["total"].shift(1)` |

A join that cannot multiply rows without telling you:

```python run
from src.bridge import load_hourly, load_weather, daily_totals
day, w = daily_totals(load_hourly()), load_weather()
j = day.merge(w, on="date", how="left", validate="one_to_one", indicator=True)
print(len(day), len(j), j["_merge"].value_counts().to_dict())
```

Reasons: [chapter 3](week3.html).

## Week 4: chance {#w4}

```python run
import numpy as np
rng = np.random.default_rng(2027)
a, b = rng.normal(0.0, 1, 40), rng.normal(0.6, 1, 40)
# bootstrap: how much would the difference move with other samples?
boot = [rng.choice(b, 40).mean() - rng.choice(a, 40).mean() for _ in range(5000)]
print("difference:", round(b.mean() - a.mean(), 2), " 95% interval:", np.quantile(boot, [.025, .975]).round(2))
# permutation: how often does a random labelling give a difference this large?
obs, z, more = abs(b.mean() - a.mean()), np.concatenate([a, b]), 0
for _ in range(4999):
    p = rng.permutation(z)
    more += abs(p[40:].mean() - p[:40].mean()) >= obs
print("p-value:", (more + 1) / 5000)
```

| Quantity | Formula |
|---|---|
| standard error of a mean | $s/\sqrt n$ |
| interval for the mean of a normal sample | $\bar x \pm t_{n-1,\,0.975}\; s/\sqrt n$ |
| error of a simulated proportion from $R$ runs | $\sqrt{\hat p(1-\hat p)/R}$ |
| chance of at least one false alarm in $m$ independent tests | $1-(1-\alpha)^m$ |
| Bonferroni level | $\alpha/m$ |

The bootstrap above assumes independent observations. Hours of traffic are not independent: resample whole days or weeks. Reasons: [chapter 4](week4.html).

## Week 5: models {#w5}

```python run
from sklearn.pipeline import make_pipeline
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold
rng = np.random.default_rng(2027)
X, y = rng.normal(size=(60, 2000)), np.repeat([0, 1], 30)      # pure noise
cv = StratifiedKFold(5, shuffle=True, random_state=1)
leaky = cross_val_score(LogisticRegression(), SelectKBest(f_classif, k=20).fit_transform(X, y), y, cv=cv)
honest = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression()), X, y, cv=cv)
print("selection outside the folds:", leaky.mean().round(2), "  inside a pipeline:", honest.mean().round(2))
```

| The data have | Split with |
|---|---|
| independent rows | `KFold(shuffle=True, random_state=...)`, or `StratifiedKFold` for classes |
| several rows per person or site | `GroupKFold` |
| an order in time, and we predict the future | `TimeSeriesSplit`; to predict $h$ days ahead, add `gap=h-1` |

Everything that learns from data goes *inside* the pipeline: scaling, imputation, selection, encoding. Always report a baseline beside the model. Reasons: [chapter 5](week5.html).

## Week 6: counterexamples and proof {#w6}

```python run
import z3
x = z3.Int("x")
s = z3.Solver()
s.add((x >= 50) != (x > 50))          # ask for a case where the two filters differ
r = s.check()
print(r, s.model() if r == z3.sat else "")
```

| Answer about the *negated* claim | Meaning for the claim |
|---|---|
| `sat` | false: the model is a counterexample; check it by hand |
| `unsat` | true for every input in this model of the problem |
| `unknown` | the solver gave up; you know nothing new |

```lean run
theorem swap (p q : Prop) (h : p ∧ q) : q ∧ p := ⟨h.2, h.1⟩
#print axioms swap
```

Before you trust a proof, read the *statement*. Is it the claim you meant? Can its assumptions be true? Does `#print axioms` mention `sorryAx`? Reasons: [chapter 6](week6.html).

## Week 7: changes {#w7}

| Pattern in a series | First thing to check |
|---|---|
| a run of exact zeros | the instrument |
| a step in the level | a change of definition, place or device; then the world |
| one extreme day | weather, an event, a holiday |
| a slow drift | calibration, then a trend |

Compare each period with the same season of other years. A detector finds *when*. It does not find *why*. Reasons: [chapter 7](week7.html).

## Say it in English {#english}

| Instead of | Write |
|---|---|
| the result is significant | the difference was 0.6 (95% interval 0.2 to 1.0) |
| 95% probability the mean is in here | a method that covers the true mean in 95% of repeated samples produced this interval |
| X causes Y | days with more X had higher Y; we did not control for Z |
| there is no effect | our data do not rule out effects between -0.3 and 0.4 |
| the model is 98% accurate | accuracy 0.98 on held-out weeks; the baseline scores 0.95 |

More phrases for reading and asking questions: [statistical English](statistical_english.html).
