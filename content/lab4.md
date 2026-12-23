# Lab 4: The coverage wall

### What you will find out

A correct 95% confidence interval sometimes misses the true value. You will build one, simulate thousands, and see how often. Then you will search for "significant" results in pure noise, and write a permutation test that compares dry and wet weekdays on the Fremont Bridge.

This lab is optional practice for one person, after the lecture. Nothing is handed in. The core takes about 75 minutes, and you can stop after any section. You need the project folder `bridge-lab` from [Set up your computer](setup.html). If you want to review first, read [Confidence intervals](week4.html#coverage) and [Permutation tests](week4.html#permutation) in week 4.

## A wall of intervals {#wall}

You compute an interval, and it does not contain the value that you expected. Is your code wrong, or is this one of the misses that a correct method must have? You can answer only if you know how many misses to expect.

This takes about 30 minutes. Imagine 18 separate experiments. Each draws a fresh sample of 8 values from a [standard normal distribution](chance.html#normal), the bell curve with mean 0 and standard deviation 1, and computes a 95% confidence interval for the mean. Such an interval is a range computed from the sample, like a net that catches the true value in about 95 of 100 replays; the one net in your hands either caught it or did not. The true mean is 0. How many of the 18 intervals miss it? Write down one number, and a range that would not surprise you.

:::predict If the code is correct, do exactly 5% of the intervals miss?
No. Each interval misses with probability 0.05, before the sample is drawn. The number of misses among independent intervals is random and has a binomial distribution, the distribution of the number of successes in a fixed number of independent tries with the same probability. With 18 intervals, no miss at all and three misses are both ordinary results.
:::

Put the Python code of each section in a new file, for example `labs/my_wall.py`, and run it from `bridge-lab` with `uv run python labs/my_wall.py`. You can also paste it into the prompt that `uv run python` opens.

```python run
import numpy as np
from scipy.stats import binom
n_intervals = 18
k = np.arange(4)
print("expected misses", round(n_intervals*.05, 2))
print("probabilities of 0, 1, 2, 3 misses", np.round(binom.pmf(k, n_intervals, .05), 3))
print("central quantile range", binom.ppf([.025,.975], n_intervals, .05))
```

### Build one interval

Open `labs/lab4_coverage.py`. It draws one sample of 8 values and prints an interval, but the half-width is 0. Replace it with the half-width of a Student t interval, using the [formula in the chapter](week4.html#coverage). The half-width is a multiplier times the standard error, and the standard error says how much a sample mean moves from sample to sample ([An average is random too](chance.html#average)). The multiplier is called the critical value. It depends on the degrees of freedom, here $n-1$, and is larger for small samples. Assume that you do not know the population standard deviation, so estimate it from the sample. Then run the file.

```bash
uv run python labs/lab4_coverage.py --seed 2027
```

Compare your two endpoints with this calculation of the same sample.

```python run
import numpy as np
from scipy.stats import t
x = np.random.default_rng(2027).normal(size=8)
half = t.ppf(.975, len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
print("mean", round(x.mean(),4), "half width", round(half,4))
print("interval", np.round([x.mean()-half, x.mean()+half], 4))
```

If your interval is different, check two details. The sample standard deviation divides by $n-1$, which is `ddof=1` in NumPy. The critical value uses $n-1=7$ degrees of freedom.

:::exercise Check the interval with another tool
SciPy's one-sample t-test can also return a confidence interval. Compute it for the same sample and compare. What does agreement show, and what does it not show?
---solution---
```python run
import numpy as np
from scipy.stats import t, ttest_1samp
x = np.random.default_rng(2027).normal(size=8)
half = t.ppf(.975, len(x)-1)*x.std(ddof=1)/np.sqrt(len(x))
ci = ttest_1samp(x, 0).confidence_interval(.95)
print("SciPy", np.round([ci.low, ci.high], 4))
print("same:", np.allclose([ci.low, ci.high], [x.mean()-half, x.mean()+half]))
```
Agreement shows that you programmed the formula correctly. It does not show that such intervals cover the true mean 95% of the time. That depends on the population, and you need many samples to see it.
:::

### Watch the wall grow

:::widget lab4-wall Forty simulated intervals
Before you press anything, guess how many of the 40 intervals will miss the true mean. Step through the wall and count the dashed segments. Then press New samples several times and notice how much the number of misses changes.
:::

:::quiz
You run your script with one seed, and the interval misses 0. What should you do?
- [ ] Try other seeds until the interval covers 0. :: Then you choose the sample by its result. The intervals you keep would cover more often than the procedure really does.
- [x] Check the calculation, then keep the interval as it is. :: A correct procedure misses in about 5% of samples. A miss is a reason to check the code once, not to replace the sample.
- [ ] Make the interval wider until it covers 0. :: You can do this only because you know the true mean here. With real data you would not know when to stop.
- [ ] Conclude that the t interval is wrong for this population. :: The population is normal, which is what the t interval assumes. A single miss is expected now and then.
:::

### Simulate your own wall

One wall of 18 intervals says little about the procedure. A thousand walls say much more.

:::exercise A thousand walls
Draw 18,000 samples of 8 values with `rng.normal(size=(18000, 8))` and compute all intervals without a loop over the samples. Print the fraction that miss. Then count the misses in each group of 18, and compare with the binomial probabilities. Finally replace the t critical value by 1.96, the value for a normal distribution. Predict what happens to the fraction before you run it.
---solution---
```python run
import numpy as np
from scipy.stats import binom, t
rng = np.random.default_rng(2027)
x = rng.normal(size=(18000, 8))
mean = x.mean(axis=1)
se = x.std(axis=1, ddof=1)/np.sqrt(8)
for name, critical in [("t   ", t.ppf(.975, 7)), ("1.96", 1.96)]:
    miss = np.abs(mean) > critical*se
    print(name, "fraction that miss", round(miss.mean(), 4))
    walls = miss.reshape(1000, 18).sum(axis=1)
    print("     walls with 0, 1, 2, 3 misses", np.bincount(walls)[:4])
print("binomial, per 1000 walls         ", np.round(1000*binom.pmf(range(4), 18, .05)))
print("simulation error of the fraction ", round(np.sqrt(.05*.95/18000), 4))
```
An interval misses 0 exactly when the distance from the mean to 0 is larger than the half-width. With the t value, the fraction is close to 0.05: the difference is smaller than the simulation error. The walls follow the binomial prediction, and more than a third of them have no miss.

With 1.96 about 9% of the intervals miss. The sample standard deviation from 8 values is itself uncertain, and 1.96 ignores this. One such interval looks completely normal. Only the repeated simulation shows the mistake.
:::

## Significant results from noise {#tests}

A study compares twenty things and reports the one that "worked". Suppose that none of the twenty has any effect. How often would such a study still have something to report? If you do not know this number, you cannot judge a single reported result.

This takes about 15 minutes. Now test 20 hypotheses that are all true. Each hypothesis is a null hypothesis: the statement that nothing is going on, here that the true mean is 0. A test gives a [p-value](week4.html#multiple): how often luck alone would give a result at least this extreme. The test rejects the hypothesis when the p-value is at most a threshold, usually 0.05. Each row of a simulated table is one experiment with 30 values, and the true mean is 0 in every row. A test with threshold 0.05 should reject only by chance.

Open `labs/lab4_tests.py` and find the line where every p-value is set to 1. Replace it with a two-sided one-sample t-test for each row; `stats` is already imported. Then run the file. The bridge part below it is not finished yet, so ignore the last lines of the output for now.

```bash
uv run python labs/lab4_tests.py --seed 2028
```

You should get the same p-values as here.

```python run
import numpy as np
from scipy.stats import ttest_1samp
rng = np.random.default_rng(2028)
noise = rng.normal(size=(20,30))
p = ttest_1samp(noise, 0, axis=1).pvalue
print(np.round(p,4))
print("raw", np.sum(p<=.05), "Bonferroni", np.sum(p<=.05/len(p)))
print("chance of any raw rejection", round(1-.95**len(p),4))
```

This seed gives no rejection. The last line says that at least one false rejection is expected in about 64% of such experiments. The Bonferroni correction compares each p-value with 0.05 divided by the number of tests, here 0.0025.

:::predict If you use the Bonferroni threshold, do all false rejections disappear?
No. It limits the probability of one or more false rejections in the whole group of tests to at most 0.05. In a few experiments a false rejection remains.
:::

:::exercise Is the 64% real?
Do not pick one seed that supports the claim. Repeat the experiment with 20 tests 2,000 times, and print the fraction of repetitions with at least one rejection, for both thresholds.
---solution---
```python run
import numpy as np
from scipy.stats import ttest_1samp
rng = np.random.default_rng(2028)
p = ttest_1samp(rng.normal(size=(2000,20,30)), 0, axis=2).pvalue
print("p-values:", p.shape)
print("any raw rejection       ", round((p<=.05).any(axis=1).mean(), 3))
print("any Bonferroni rejection", round((p<=.05/20).any(axis=1).mean(), 3))
```
The values lie along the last axis, so the test uses `axis=2` and returns one p-value for each repetition and each test. About 62% of the repetitions contain a "discovery" although nothing is there. The theory gives 64%, and the simulation error is about 1 percentage point. With the correction the fraction is close to 5%, as designed. If you report only the smallest of 20 p-values, your reader cannot know which of these situations applies.
:::

:::quiz
A report says: "We found an effect, p = 0.03." You learn that the authors tested 20 variables and mentioned only this one. What is wrong?
- [ ] The p-value was computed with the wrong formula. :: The single test may be computed correctly. The problem is how this test was chosen, not its arithmetic.
- [ ] Nothing, because 0.03 is below 0.05. :: The threshold 0.05 is for one test fixed in advance. Among 20 true null hypotheses, a p-value this small is common.
- [x] The smallest of 20 p-values is presented as if it were the only one. :: Selection makes a small value likely by chance. With the Bonferroni threshold 0.0025, this result would not be a rejection.
- [ ] The effect is certainly false. :: The selection makes the evidence weaker, but it does not prove that there is no effect. Fresh data could test it.
:::

## Dry and wet weekdays {#bridge}

This takes about 30 minutes. "People cycle less when it rains" sounds obvious, and a table of two means seems to confirm it. Two groups of days almost never have exactly equal means, so first ask how large a difference chance alone would produce. In 2019, the counter recorded more crossings per day on dry weekdays than on wet ones. Could the difference appear if the labels "dry" and "wet" had nothing to do with the counts? A permutation test answers this by shuffling the labels many times.

The second half of `labs/lab4_tests.py` prepares the data: it joins daily totals with the weather, keeps the weekdays of 2019, and removes days with missing hours. A day is dry if the measured precipitation is 0. The statistic is the mean on dry days minus the mean on wet days.

### Test the method on six numbers first

Start where you can compute the exact answer. With six values and three "dry" labels there are only 20 ways to place the labels.

:::exercise Exact and random permutations
Use the values 1, 2, 3, 6, 7, 9, with the first three labelled dry. Compute the difference of means for all 20 placements, and the fraction that is at least as far from 0 as the observed one. Then estimate the same fraction with 4,999 random shuffles.
---solution---
```python run
import numpy as np
from itertools import combinations
v = np.array([1,2,3,6,7,9])
dry = np.arange(6) < 3
def contrast(v, m):
    return v[m].mean() - v[~m].mean()
observed = abs(contrast(v, dry))
exact = np.array([abs(contrast(v, np.isin(np.arange(6), group)))
                  for group in combinations(range(6), 3)])
rng = np.random.default_rng(404)
shuffled = np.array([abs(contrast(v, rng.permutation(dry))) for _ in range(4999)])
print("placements", len(exact), "exact p", np.mean(exact >= observed))
print("random p", round((1+np.sum(shuffled >= observed))/(1+len(shuffled)), 4))
```
Two placements are as extreme as the observed one: the three smallest values labelled dry, or the three largest. So the exact value is 2/20 = 0.1. The random version is close to it. The `1+` counts the observed placement itself, so the p-value can never be 0.
:::

### Complete the bridge test

Now finish the function `permutation` in `labs/lab4_tests.py`. For each repetition:

:::steps
1. Shuffle the Boolean array `dry` with `rng.permutation(dry)`. Leave the traffic values where they are.
2. Compute `contrast` with the shuffled labels, and store it in `null`.
3. After the loop, count how many values of `abs(null)` are at least `abs(observed)`. Include ties.
4. Return the observed difference and the p-value $(1+b)/(1+B)$, where $b$ is your count and $B$ is the number of repetitions.
:::

Run the file again with the same command. Then compare with the solution.

:::exercise Compare your function with a solution
Before you open the solution, answer this: with 4,999 repetitions, what is the smallest p-value that the test can return?
---solution---
```python run
import numpy as np
from src.bridge import load_hourly, load_weather, daily_totals

def contrast(y, dry):
    return y[dry].mean() - y[~dry].mean()

def permutation(y, dry, rng, reps=4999):
    observed = contrast(y, dry)
    null = np.array([contrast(y, rng.permutation(dry)) for _ in range(reps)])
    b = np.count_nonzero(abs(null) >= abs(observed))
    return observed, (1+b)/(1+reps), null

d = daily_totals(load_hourly()).merge(load_weather(), on="date", validate="one_to_one")
d = d[(d.date.dt.year==2019) & (d.date.dt.day_of_week<5) & (d.hours_missing==0)]
dry = d.precip_mm.eq(0).to_numpy()
observed, p, null = permutation(d.total.to_numpy(), dry, np.random.default_rng(2028))
print("dry", dry.sum(), "wet", (~dry).sum())
print("difference", round(observed, 2), "p", round(p, 4))
print("largest shuffled difference", round(abs(null).max(), 1))
```
The smallest possible value is 1/5000 = 0.0002, and that is the result here: no shuffled difference was as large as the observed one. So report "p = 0.0002, the smallest value possible with 4,999 shuffles", not "p = 0". This code starts its generator anew, while the script uses the same generator for the noise first. The shuffles therefore differ, but the group sizes and the observed difference must agree exactly.

To run this code from a file in `labs/`, first copy the lines `import sys`, `from pathlib import Path` and `sys.path.insert(...)` from the top of `labs/lab4_tests.py`, so that Python can find `src`.
:::

### Say what the result means

The test asks whether the labels could be exchanged between days without changing the joint distribution of the data, that is, how likely each possible set of values for all days together is. This assumption is called **exchangeability**, and here it is doubtful. Weather often stays the same for several days, and so does traffic, so neighbouring days are not independent. Season is a second reason. If dry days were more common in the busy months, season alone would produce a difference. This is **confounding**.

You can check how much the months matter. Give every day the mean count of its month, and compute the same difference with these means. The result is the part of the difference that comes only from which months the dry days are in.

```python run
import numpy as np
import pandas as pd
day = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
day = day.groupby(day.timestamp.dt.normalize().rename("date")).total.sum().reset_index()
weather = pd.read_csv("data/raw/weather_daily.csv", parse_dates=["date"])
d = day.merge(weather, on="date", validate="one_to_one")
d = d[(d.date.dt.year==2019) & (d.date.dt.day_of_week<5)]
d["dry"] = d.precip_mm.eq(0)
d["month_mean"] = d.groupby(d.date.dt.month).total.transform("mean")
for column in ["total", "month_mean"]:
    m = d.groupby("dry")[column].mean()
    print(column, "dry minus wet:", round(m[True] - m[False], 1))
table = d.groupby(d.date.dt.month).agg(days=("dry", "size"), dry_days=("dry", "sum"), mean_total=("total", "mean"))
print(table.round(0).astype(int).T.to_string())
```

The months account for a difference of about 168 of the 913. The mean count changes a lot over the year, but the dry days of 2019 are not concentrated in summer: July has 7 dry weekdays and November has 13. So the season explains only a small part here. This calculation says nothing about differences inside a month, such as temperature or holidays.

Write two sentences for yourself. The first names the statistic, the comparison and the p-value. The second names one reason why the result does not show that rain reduces cycling. Then compare:

:::qa One possible answer
On the 261 complete weekdays of 2019, the mean count was about 913 higher on dry days than on wet days, and none of 4,999 random relabellings gave a difference that large (p = 0.0002). The days were observed, not assigned at random, so other things that differ between dry and wet days, such as temperature within a month or holidays, can explain part of the difference.
:::

To build the months into the test itself, shuffle the labels only inside each month. The chapter shows [how to do it](week4.html#permutation). It still assumes that days within a month are exchangeable.

:::quiz
The p-value is 0.0002. Which sentence is supported by the analysis?
- [ ] The probability that rain has no effect is 0.0002. :: The p-value is computed under the assumption that the labels are exchangeable. It does not give the probability of that assumption.
- [ ] Rain causes about 913 fewer crossings per day. :: The days were not assigned to rain at random. Temperature, holidays or season can differ between the two groups and explain part of the difference.
- [ ] The difference is large enough to matter for city planning. :: The p-value does not measure importance. Judge that from the size of the difference compared with the usual daily count.
- [x] A difference this large would be rare if the dry and wet labels were exchangeable across these days. :: This names the reference distribution and claims nothing about the cause or the size of an effect.
:::

## What you should be able to do now {#done}

- Compute a t interval and check it with a second tool.
- Explain why a correct 95% procedure misses sometimes, and why you must keep the misses.
- Use a repeated simulation to find a mistake that one result cannot show, such as 1.96 in place of the t value.
- Say how likely a false rejection is among 20 tests, and what the Bonferroni threshold limits.
- Write a permutation test, and name the assumption behind the shuffling.

## Optional challenges {#extension opt}

### Review a discovery from an AI

You ask an AI to find something interesting in the daily counts of 2024. It answers: "On the **27th** of the month, 644 fewer bicycles cross than on other days. A permutation test gives p = 0.057, which is almost significant. People avoid the bridge shortly before the end of the month."

:::exercise What do you ask first?
Nobody would think of the 27th without a reason. Write down the question that you would ask the AI. Then run the program and read its three lines.

```python run
import sys
sys.path.insert(0, ".")
import numpy as np
from src.bridge import daily_totals, load_hourly
d = daily_totals(load_hourly())
d = d[(d.hours_missing == 0) & (d.date.dt.year == 2024)]
x, day = d.total.to_numpy(float), d.date.dt.day.to_numpy()
rng = np.random.default_rng(2027)
result = []
for k in range(1, 32):
    label = day == k
    gap = x[label].mean() - x[~label].mean()
    null = []
    for _ in range(1000):
        s = rng.permutation(label)
        null.append(x[s].mean() - x[~s].mean())
    p = (1 + (np.abs(null) >= abs(gap)).sum()) / 1001
    result.append((round(float(p), 3), k, round(float(gap))))
for p, k, gap in sorted(result)[:3]:
    print("day", k, " gap", gap, " p =", p)
```
---solution---
Ask: "How many days of the month did you try?" The AI tried all 31 and reported the smallest p-value. If the day of the month has no influence at all and each test is valid, 31 tests still give on average about $31\times0.057\approx1.8$ p-values of this size or smaller. The Bonferroni threshold for 31 tests is $0.05/31\approx0.0016$, and the 27th is far from it.

The sentence about people who avoid the bridge is a story that was added after the number. The shuffle also ignores weekday and season, so it is only a rough test. An honest report says: "We compared all 31 days of the month. None stands out."
:::

### Distances in high dimensions

Open `labs/lab4_distance.py`. For 2, 10, 100 and 1000 dimensions it draws 500 random points in a unit cube and measures their distances from the centre. It prints the smallest distance, the largest distance, and the ratio of the largest to the smallest. Predict how the ratio changes with the dimension, then run it.

```bash
uv run python labs/lab4_distance.py
```

The chapter explains the result in [Distance concentration](week4.html#distance). The function `fast_distances` only calls the slow loop. Rewrite it with NumPy, without a loop over points or coordinates. The file compares the two versions each time it runs, so you will see at once if they differ.

:::exercise A test you can compute by hand
Somebody forgets the square root in `fast_distances`. The nearest point is still correct. Design a tiny test that finds the mistake.
---solution---
```python run
import numpy as np
points = np.array([[3.,4.],[0.,2.],[6.,8.]])
query = np.zeros(2)
squared = ((points-query)**2).sum(axis=1)
print("correct      ", np.sqrt(squared))
print("no square root", squared)
print("same nearest point:", np.sqrt(squared).argmin() == squared.argmin())
```
The distances 5, 2 and 10 follow from the Pythagorean theorem. Squaring keeps the order, so a test of the nearest point passes, but the values differ. Three points in two dimensions also show a sum over the wrong axis, because the result would have two values and not three.
:::

### Coverage when the data are skewed

The t interval assumes normal data. `labs/lab4_extension.py` draws lognormal samples, which have a few very large values, and compares the t interval with a percentile [bootstrap](week4.html#bootstrap) interval. The bootstrap draws new samples from your own sample, like drawing cards from your own data and putting each back, so it cannot show values that the data never contained. Fill in the bootstrap endpoints: draw indices with replacement, compute the mean of each resample, and take the 2.5% and 97.5% quantiles of these means. The script prints the coverage for three sample sizes and saves a figure in `figs/lab4_extension.png`.

```bash
uv run python labs/lab4_extension.py
```

Compare each coverage with 0.95, and use the printed standard errors to decide which differences are larger than the simulation error.

:::quiz
Both intervals are computed from the same 1,500 samples. How do you get the standard error of the difference between their coverages?
- [ ] Add the two separate standard errors. :: This ignores that both methods see the same samples and usually hit or miss together. The result would be too large.
- [x] For each sample, subtract one hit indicator (0 or 1) from the other, and use the standard deviation of these 1,500 differences. :: Each difference uses one sample, so it includes the dependence between the methods. Divide by the square root of 1,500.
- [ ] Use the standard deviation of all resampled means. :: These describe the variation inside one sample. They are not repeated trials of whether an interval covers.
- [ ] Use only the samples that both intervals cover. :: You would remove exactly the samples in which the methods can differ.
:::

### Compare with the solutions

The course download contains complete versions of all four files. Run them from `bridge-lab`.

```bash
uv run python ../course-download/reference/lab4_coverage.py --seed 2027
uv run python ../course-download/reference/lab4_tests.py --seed 2028
uv run python ../course-download/reference/lab4_distance.py
uv run python ../course-download/reference/lab4_extension.py
```
