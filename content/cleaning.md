# Cleaning and feature recipes

A clean table is a table whose meaning you can defend. You will diagnose missing records, compare ways to estimate missing counts, detect suspicious observations and turn categories and dates into useful model inputs. Keep the original observations and distinguish them from your estimates. Work through the examples with the course snapshot available in your project. Think about when each input would be available if your model were used tomorrow. The best recipe depends on whether you are reconstructing history or making a prediction in real time. Your final product should include evidence of every decision.

## Diagnose the gap {#diagnose}

This page is an optional toolbox for the day when a table has gaps or strange values and you must decide what to do with them; its code uses pandas tables, which [Tables from zero](numpy_pandas.html#tables-zero) explains. The bridge table has 30 hours without a count. If you fill all of them with a typical value, you invent traffic in 14 hours that never existed on the clock.

A missing value can represent a measurement that failed or an event that could never happen. Treating these situations alike changes the scientific question. Start with a report of the original data before you alter it.

```python run
from src.bridge import load_hourly
import numpy as np
import pandas as pd
d = load_hourly()
print(d.isna().sum())
print(d.loc[d.total.isna(), "timestamp"].to_string(index=False))
```

Look at the dates in March. In Seattle, the local clock jumps forward in spring. The absent hour does not represent an ordinary unobserved count. A gap on an ordinary working day needs a different interpretation. A naive daily sum may omit an unknown quantity. A reconstruction that inserts traffic into a nonexistent hour invents an event.

You also need to look at zeros. A sensor can return a numeric value when communication fails. A range check tests each value alone, for example that a count is not negative. A range check therefore has little power to detect a long outage.

```python run
zero = d.total.eq(0)
runs = zero.ne(zero.shift()).cumsum()
longest = d[zero].groupby(runs).timestamp.agg(["min","max","size"])
print(longest.nlargest(3,"size"))
```

The longest run is suspicious because commuter traffic normally varies with the hour. The cause is unknown. Keep a flag for this interval and examine results with and without it. A zero at night may be perfectly reasonable. Changing every zero into a missing value introduces a strong positive bias into quiet hours. The question below mentions a contract: a rule about permitted values that is checked automatically ([week 3](week3.html#contracts)).

:::predict Would a non-negative integer contract discover the long zero run?
No. Every value in that run satisfies the contract. A sequence-level check asks whether neighbouring records jointly look plausible.
:::

## Compare estimates with known answers {#impute}

You need daily totals, and on some days a few hours are missing. If you leave them out, the day looks quieter than it was, so you fill them with an estimate. Many ways to estimate sound reasonable, and without a test you cannot know which of them to trust.

An imputation replaces a missing entry with an estimate. To compare recipes you need a target that can actually be checked. Hide a sample of observed hours, retain their values separately and measure the absolute error in the reconstructed entries. Here we restrict the experiment to a historical window without the suspicious recent outage. We deliberately use information from both sides of a gap. This experiment evaluates historical reconstruction.

```python run
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.impute import IterativeImputer
rng = np.random.default_rng(2027)
s = d[d.timestamp.dt.year.eq(2019)].copy().reset_index(drop=True)
s = s.iloc[:1500].copy()
s["hour"] = s.timestamp.dt.hour
s["weekend"] = s.timestamp.dt.day_of_week.ge(5).astype(int)
idx = rng.choice(s.index[s.total.notna()], 80, replace=False)
truth = s.loc[idx,"total"].copy()
s.loc[idx,"total"] = np.nan
X = s[["total","hour","weekend"]]
pred = {}
pred["median"] = SimpleImputer(strategy="median").fit_transform(X)[:,0]
pred["time group"] = s.total.fillna(s.groupby(["hour","weekend"]).total.transform("median"))
pred["knn"] = KNNImputer(n_neighbors=5).fit_transform(X)[:,0]
pred["iterative"] = IterativeImputer(random_state=2027).fit_transform(X)[:,0]
for name, values in pred.items():
    print(name, round(np.abs(np.asarray(values)[idx]-truth).mean(),2))
```

The median is a constant estimate. It is the middle value when the observed counts are sorted. A time group uses the typical value of a similar hour on a similar kind of day. The nearest neighbour method finds observations close in the available coordinates. Its estimate is an average of neighbours that have the missing coordinate observed. The iterative method fits regression equations (formulas that predict one column from the others, see [What is a model?](week5.html#model)) for incomplete columns conditional on other columns, repeats the process, and returns the completed matrix. In this example only the response, the column to be predicted, has missing entries, so its flexibility is limited. None can recover an unexpected event that has left no trace in the available features.

Many neighbours tie at distance zero because only hour and weekend are available. Selecting a fixed number among them can depend on the order of the data. Test that sensitivity by permuting the rows and restoring the original order before comparing predictions.

```python run
for repeat in range(3):
    shuffled = X.iloc[rng.permutation(len(X))]
    estimates = pd.Series(KNNImputer(n_neighbors=5).fit_transform(shuffled)[:,0],
                          index=shuffled.index)
    print(round(abs(estimates.loc[idx]-truth).mean(),2))
```

These errors compare implementations under this mask, including how ties are resolved. Averaging all exactly matching neighbours is another defensible recipe.

Distance depends on the units of the coordinates. An hour index has a discontinuity at midnight. Weekend is a binary coordinate whose relative weight is a modelling choice. A fair comparison may use cyclic time and rescale the remaining coordinates. The table of errors is evidence for this particular artificial mask. It is not evidence about the actual sensor outage, which consists of neighbouring hours and may be related to equipment state.

:::widget clean-gap Interpolate a simulated gap
Change the width of the missing interval. Compare the straight line with the original curve and notice what happens when a peak disappears.
:::

:::exercise Compare a constant and a time-aware estimate
Compute the signed mean error as well as absolute error for the masked hours. Explain why both quantities matter.
---solution---
```python run
for name, values in pred.items():
    residual = np.asarray(values)[idx] - truth.to_numpy()
    print(name, round(residual.mean(),2), round(abs(residual).mean(),2))
```
Signed errors can cancel when a commuter peak is underestimated and a quiet hour is overestimated. Their average describes the direction of bias in the tested entries. Absolute error measures typical magnitude without allowing cancellation. Neither gives a guarantee for an entire day.
:::

A missingness indicator records whether the original entry was absent. Create it before filling. For prediction, only use indicators that would be observed at prediction time. An indicator may carry information if a device is more likely to fail under heavy load. That relationship may change when the device is replaced. You should test with a later period to see whether the relationship survives.

## Outliers and audit {#outliers}

Suppose one hour shows three times the usual count. It may be a broken sensor, or it may be an event that is the most interesting hour of the year. If you delete it without looking, you may delete the finding, and if you keep a broken value, it can pull an average far from the typical day.

An outlier is an observation that seems unusual under a specified comparison. A peak hour and a quiet hour have different expected ranges. The median absolute deviation (MAD) is the median distance from the median. It is resistant to a minority of very extreme observations. If it is zero, dividing by it is undefined.

```python run
peak = d.loc[d.timestamp.dt.hour.eq(8),"total"].dropna()
median = peak.median()
mad = (peak-median).abs().median()
print(median,mad,peak.max())
print((abs(peak-median)>4*mad).sum())
```

The threshold here is a heuristic, not a probability statement. Counts cannot be negative, but an upper physical limit requires information about the sensor and crossing capacity. A large MAD distance alone is insufficient reason to remove an observation. Look at nearby hours and both component columns. Record flags separately from corrections. An extreme real event is often the most important part of a data set.

:::exercise Record a reversible change
Flag the longest zero sequence, mask its counts in a derived table and record each changed cell with its old value and reason. Check that the raw table remains unchanged.
---solution---
```python run
group = longest["size"].idxmax()
mask = zero & runs.eq(group)
clean = d.copy()
audit = d.loc[mask,["timestamp","total","nb","sb"]].melt(id_vars="timestamp",var_name="column",value_name="old")
audit["new"] = np.nan
audit["reason"] = "suspected outage, cause unknown"
clean.loc[mask,["total","nb","sb"]] = np.nan
pd.testing.assert_frame_equal(d, load_hourly())
assert clean.loc[mask, ["total","nb","sb"]].isna().all().all()
assert len(audit) == 3 * mask.sum()
print(len(audit), mask.sum())
```
The audit identifies every cell by timestamp and column. Mask all components together because the total must agree with their sum whenever observed. Save a copy of the audit beside the derived file. The original remains available to test a different policy.
:::

## Categories and leakage {#categories}

A model works with numbers, and many columns are words: the day of the week, a weather condition, the name of a place. The way you turn words into numbers can add an order that does not exist, or it can pass the answer to the model without anyone noticing.

A category names a group, such as the weather condition or day of the week. Arbitrary integer codes imply an order and distances. One-hot encoding creates an indicator for each level. A linear model can assign separate effects to those indicators. An ordinal encoding is appropriate when the levels really are ordered, although equal steps may still be an inappropriate assumption.

A target encoding estimates the average response for each category. It can reduce a large set of indicators to a single numeric feature, but a category that appears once would receive its own outcome as a feature. This is **leakage**: information in training that you will not have when the model is used. It is like exam questions in the practice set, except that it is usually an accident ([week 5](week5.html#leakage)). A cross-fitted encoding computes each training row's feature using other rows. Validation and test categories must be encoded using training outcomes only. For future forecasts use earlier observations, since ordinary random folds (the parts into which [cross-validation](week5.html#cv) cuts the rows) can contain future outcomes.

```python run
from sklearn.model_selection import KFold
toy = pd.DataFrame({"place":["a","b","a","c","b","c"],"y":[10,20,40,60,30,90]})
encoded = np.zeros(len(toy))
for tr,va in KFold(3).split(toy):
    a,b = toy.iloc[tr],toy.iloc[va]
    encoded[va] = b.place.map(a.groupby("place").y.mean()).fillna(a.y.mean())
print(toy.assign(leaky=toy.groupby("place").y.transform("mean"), crossfit=encoded))
```

The invented example shows that a category mean can contain information about the very row whose outcome you want to predict. The cross-fitted column uses a separate sample. For a new category, use a prior mean computed in training. For rare categories consider smoothing towards that mean. Cross-fitting does not guarantee good estimates when categories are rare. It changes the information that the estimate is allowed to use.

## Scale, transform and represent time {#features}

Measure height in millimetres and weight in tonnes, then height in metres and weight in grams. The people are the same, but a method that uses distances can find different neighbours in the two cases. A few very large counts can also decide a whole fit.

With Euclidean distance, a coordinate measured in large units can dominate the calculation. Standardisation subtracts the training mean and divides by the training standard deviation (the typical distance from the mean, see [Chance from zero](chance.html#spread)). Fit it inside each training fold. Trees that split on individual ordered features (models that ask a sequence of yes or no questions, such as "is the temperature above 12?") may need no such transformation.

A logarithm compresses large positive values. The function log1p computes the logarithm of one plus its argument, so zero counts are allowed. Its real domain requires an input greater than minus one. A Yeo-Johnson transformation is a power transformation defined for positive and negative values. Its fitted power parameter can reduce skewness. Skewness measures how lopsided a distribution is: it is zero for a symmetric one, and a long tail on the right usually makes it positive. A transformed variable is not guaranteed to follow a normal distribution.

```python run
from sklearn.preprocessing import PowerTransformer
v = peak.to_numpy().reshape(-1,1)
print(pd.Series(v[:,0]).skew())
print(pd.Series(np.log1p(v[:,0])).skew())
print(pd.Series(PowerTransformer().fit_transform(v)[:,0]).skew())
```

A difference in log space corresponds to a ratio of shifted values in the original space. If you fit a regression for log1p of a count and apply `np.expm1` to the estimated conditional log mean, the result generally differs from the conditional arithmetic mean count. Here $E[Y\mid X]$ is the mean of $Y$ among cases with the same inputs $X$ ([Inference](inference.html#conditional)). Jensen's inequality gives $\exp(E[\log(1+Y)\mid X])-1\le E[Y\mid X]$ for non-negative counts with finite conditional mean, with equality for conditionally constant outcomes. Check model quality in the units of your intended decision.

Time of day wraps around. A cycle with period $P$ can be represented as $\sin(2\pi h/P)$ and $\cos(2\pi h/P)$. Both coordinates together distinguish phases and preserve circular neighbourhoods.

:::widget clean-cycle Distance on a clock
Move the hour and observe both the ordinary numeric distance and the chord distance from midnight.
:::

:::exercise Compare distances around midnight
Compare the ordinary distance and cyclic distance from midnight to the hour before midnight and to noon.
---solution---
```python run
hours = np.array([23,12])
angle = hours*2*np.pi/24
print(hours)
print(np.round(np.hypot(np.cos(angle)-1,np.sin(angle)),3))
```
The cyclic distance respects the wrap in local clock time. Both coordinates are needed, because sine alone maps different phases to the same value. Local time still needs care at daylight-saving transitions.
:::

Holiday features can be generated from an explicit calendar for the study period. Define the jurisdiction and decide whether observed closure dates matter. Here is an illustrative list of selected dates, not a comprehensive legal calendar.

```python run
holidays = pd.to_datetime(["2019-01-01","2019-12-25"])
print(d.loc[d.timestamp.dt.normalize().isin(holidays)].groupby(d.timestamp.dt.normalize()).total.sum())
```

## Parse deliberately {#parse}

The string 03/04/2025 means 3 April in Britain and 4 March in the United States. Both readings parse without an error, so a wrong guess moves a measurement by a month and nothing warns you.

A field can contain spaces, inconsistent case or ambiguous dates. Keep raw strings until you establish the intended convention. These invented examples demonstrate how to use an explicit format and expose failures.

```python run
raw = pd.Series(["  Rain","RAIN ","dry",None])
print(raw.str.strip().str.casefold())
dates = pd.Series(["03/04/2025","31/02/2025"])
print(pd.to_datetime(dates,format="%d/%m/%Y",errors="coerce"))
```

The invalid date becomes missing. Record that conversion as a parsing failure rather than silently deleting the row. If the source does not specify day-first or month-first, ask for clarification. A successfully parsed date can still be wrong. A category spelling correction also needs a dictionary that can be inspected. Case folding may combine distinct identifiers, so only apply it where case is semantically irrelevant.

## Key terms {#terms ref}

:::cards
- Imputation :: Estimating an unobserved entry.
- Missingness indicator :: A feature recording original absence.
- MAD :: Median absolute distance from the median.
- Outlier :: An unusual value relative to a comparison.
- Domain limit :: A bound implied by the measurement's meaning.
- One-hot encoding :: A binary feature for a category.
- Target encoding :: A feature estimated from category outcomes.
- Cross-fitting :: Computing training features using other training subsets.
- Standardisation :: Centring and scaling by training statistics.
- Yeo-Johnson :: A fitted power transformation for signed data.
- Cyclic encoding :: A sine and cosine representation of phase.
- Audit log :: A record of changes and their reasons.
:::

## Check your decisions {#checks}

A cleaning decision is part of your scientific method. If you remove a suspect record, consider how much of the final result depends on that removal. Compare a daily summary before and after flagging the longest zero run. In a report, distinguish the number of days with complete measurements from the number of days on the calendar. A mean of partial totals can be smaller than the mean of full totals even if the measurement process is unbiased at each observed hour. Rejecting every incomplete day can also introduce selection bias. For example, a sensor might fail more often under heavy load.

A useful audit contains the input file identity, the rule applied, the affected row key, the original value, the derived value and the reason. Save the code that generates it. If the cleaning rule changes, regenerate the derived table from the original. Applying a new rule to an already modified table can make the audit impossible to reconstruct. Separate the creation of model features from changes to the recorded values. The feature table can be regenerated for each fold, while the raw measurements stay fixed.

:::quiz
An hour is absent because the local clock skipped it. You want the total recorded traffic on that calendar day. What should you do?
- [x] Treat it as a nonexistent hour. :: Reconstructing a count would add traffic to a time interval that never occurred.
- [ ] Fill with the daily median. :: This estimates traffic in an interval that did not occur and increases the reconstructed total.
- [ ] Delete the whole month. :: This loses valid measurements without fixing the interpretation of the skipped hour.
- [ ] Treat it as a sensor failure. :: The local-time explanation is different from a failure to measure an existing interval.
:::

:::quiz
Your historical reconstruction uses tomorrow's observed counts to estimate today's missing hour. Can the same rule forecast that hour before tomorrow arrives?
- [ ] Yes, if the model is linear. :: A linear formula still cannot access future observations before they exist.
- [x] No, the future input is unavailable. :: The information set changes between retrospective reconstruction and a real-time forecast.
- [ ] Yes, if you standardise the input. :: Rescaling the input does not change when its value becomes available.
- [ ] Yes, if both days are weekdays. :: The shared category does not make tomorrow's actual measurements available today.
:::

:::quiz
A long sequence of zeros passes a non-negative check. What additional check can flag it?
- [ ] Check that the values are integers. :: Zero is also an integer, so this constraint will accept the sequence.
- [ ] Replace all zeros. :: This removes plausible quiet-hour observations as well as suspicious sequences.
- [x] Examine lengths of contiguous zero runs. :: A run check compares neighbouring measurements and can flag an extended outage candidate.
- [ ] Convert the counts to floats. :: Changing representation preserves every zero and supplies no new evidence.
:::

:::quiz
A category occurs only in a single training row. Its target encoding is computed from all training rows. What is wrong?
- [ ] It has too many indicator columns. :: A target encoding uses a numeric summary rather than a column for each category.
- [ ] Its value must be missing. :: The training category has an observed outcome, so its mean is defined.
- [ ] The category has a negative distance. :: A target mean is a statistic of outcomes, not a distance between categories.
- [x] The feature includes the row's own outcome. :: The mean equals the target in this case, providing an artificial training shortcut.
:::

:::quiz
You fit a scaler on training and held-out data before evaluating a prediction model. How should you repair it?
- [x] Fit using training only and transform both sets. :: The fitted mean and scale then depend only on permitted training observations.
- [ ] Fit a separate scaler on the test set. :: Test coordinates would then be expressed in a different system from the training coordinates.
- [ ] Delete all large test values. :: That changes the population whose prediction performance you want to estimate.
- [ ] Use the global mean but training variance. :: The centring statistic would still incorporate information from the held-out set.
:::

:::quiz
All observed counts in a small group equal the same value. What happens to the MAD?
- [ ] It equals the group mean. :: MAD measures absolute deviations from the median, not the level of the observations.
- [x] It is zero. :: Every absolute deviation vanishes and a standardised MAD score would divide by zero.
- [ ] It is negative. :: Absolute deviations are non-negative, and their median is also non-negative.
- [ ] It is infinite. :: The deviations are finite and equal to zero in this particular group.
:::

:::quiz
A date field contains an ambiguous day and month, and no format documentation is available. What is the defensible action?
- [ ] Parse using your computer's locale. :: Your local convention need not describe the system that created the source file.
- [ ] Assume every source uses ISO format. :: Ambiguous strings with slashes do not establish a year-month-day convention.
- [x] Retain the string and ask for the source convention. :: Both interpretations can parse successfully while producing different calendar features.
- [ ] Round the date to the year. :: That destroys useful information without resolving the underlying ambiguity.
:::

:::quiz
A model uses hour as a predictor and should treat nearby clock phases similarly. Which representation helps?
- [ ] Alphabetical names for hours. :: Ordering the names alphabetically provides no meaningful circular neighbourhood.
- [ ] Ordinary number alone. :: Midnight introduces a large numerical jump between neighbouring phases.
- [ ] Sine alone. :: Distinct phases can have equal sine values, so the representation loses information.
- [x] Sine and cosine together. :: Their coordinates locate phases on a circle and make neighbouring phases close even at midnight.
:::

When you hand over a cleaned table, provide its audit and the masking experiment. Then choose a different artificial gap pattern and repeat it. If the ranking of imputation methods changes, report that dependence. The choice of missingness mechanism is a scientific assumption that belongs in the discussion of results.
