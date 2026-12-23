# When did the world change?

You have spent the course checking claims about data. Now ask when the process that generated the data may have changed. You will inspect the long record of daily bridge counts, remove calendar patterns, compare candidate dates and fit a piecewise constant model, a model whose level stays constant between a few dates and jumps at those dates. You will also measure how often the same procedure reports a change in simulated data with no change. This chapter is optional reading for week 7. It uses the words of [week 4](week4.html): null hypothesis, permutation test, standard error. If you have thirty minutes, read [the time series](#inspect), [calendar patterns](#season) and [the best single split](#split). To try the methods yourself, open `labs/lab7_changes.py`.

## Inspect the time series {#inspect}

Before you ask when cycling on the bridge changed, look at the whole record. A run of zeros in November 2026 may be a broken counter and not a change in behaviour, and no later method can tell the difference for you.

A **time series** is a sequence of measurements indexed by time. Its order matters. If you shuffle the rows of an ordinary table, a mean stays the same. If you shuffle a time series, the sequence of its rises and falls disappears. The question of when something changed becomes impossible to answer. You need the order and the measurement definition as well as the values.

```python run fig
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.bridge import load_hourly,daily_totals
h=load_hourly()
d=daily_totals(h).set_index("date").sort_index()
print(len(d),d.index.min(),d.index.max())
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(d.index,d.total,lw=.5)
ax.set(ylabel="Recorded count per day",xlabel="Date",title="Daily bridge totals")
fig.tight_layout()
```

The visible variation has several sources, and each has a name. An **anomaly** is an unusual observation relative to a model of typical behaviour. A **change point** is a boundary at which a statistical property of the process changes. A **trend** is a sustained gradual evolution. **Seasonality** is a recurring pattern associated with a regular calendar period. They are distinctions about the model, rather than labels that can be attached to an observation without context. A drop in the middle of a long stable period could be a single unusual day, the beginning of a new level, or the start of a seasonal decline.

:::widget w7-patterns Compare possible mechanisms
Select a simulated pattern. Notice how the same low observation has a different meaning depending on its neighbours.
:::

A **level** is the expected value within a segment, the mean that the process has there. A **mean shift** changes that expectation. The same time series might also change its variance, its autocorrelation (how strongly a day resembles the days before it) or the relationship between rain and traffic. A mean-shift detector cannot automatically identify every kind of change. Choose the property that answers your scientific question, then examine how the proposed detector responds to that property.

Compare consecutive calendar years. The first and last years in this snapshot are incomplete, so interpret their annual averages with care. In Seattle the seasons differ in temperature, rain and the length of daylight. Including a different mixture of seasons can create a change in a yearly mean even if the traffic pattern within each season remains unchanged.

```python run
print(d.total.groupby(d.index.year).mean().round().to_string())
```

The drop around 2020 is visible in the annual summary. It coincides with the COVID-19 period, but the series alone cannot tell you which changes in travel, employment, recording or other factors caused the observed difference. A yearly average also obscures the date of a transition. If a shift happened in spring, the annual value mixes observations from before and after it. You need a method that keeps finer time resolution.

:::quiz
Which feature describes a persistent shift in expected count?
- [ ] An isolated unusually low day. :: A single point can be an anomaly without a persistent change in the underlying mean.
- [x] A new level sustained over subsequent days. :: Under a piecewise constant mean model this is the intended change point structure.
- [ ] A recurring weekend dip. :: That is a predictable calendar effect if the pattern repeats regularly.
- [ ] A continuous increase over years. :: A gradual increase is better described as a trend unless a step model is justified.
:::

:::quiz
Why preserve dates even after computing daily totals?
- [x] The order and calendar labels are essential to locating changes. :: A shuffled distribution has the same mean but loses information about transition dates.
- [ ] Dates guarantee the values are correct. :: A timestamp does not establish the accuracy of the recorded measurement.
- [ ] Sorting makes observations independent. :: Dependence can persist between neighbouring observations after sorting.
- [ ] Dates remove missingness. :: Coverage must still be checked using the hourly records.
:::

## Remove calendar patterns {#season}

A detector that assumes a constant mean can find a change at the end of every summer. It is responding to a real change in average traffic over a short interval, but the pattern may recur each year. If you want to locate a persistent change in traffic after allowing for calendar patterns, model the recurring variation first.

A simple additive seasonal model represents each observation as a baseline plus a weekday effect plus a smooth annual effect plus a residual. A **residual** is the value left after subtracting the fitted calendar prediction. The annual pattern can be represented by sine and cosine functions whose phase follows the date. Multiple harmonics, sine and cosine functions with one, two and three cycles per year, allow a seasonal curve that is not a simple sine wave. Using the actual dates keeps the phase connected to the calendar even when observations are excluded.

We estimate the calendar effects using **least squares**: choose the coefficients that make the sum of squared differences between observation and prediction as small as possible. In linear algebra this is the projection of the data vector onto the column space of a matrix $A$, and `np.linalg.lstsq` computes it. The columns of $A$ are an intercept, weekday indicators and seasonal harmonics. The intercept, a column of ones, is the common baseline. A weekday indicator is a column that is 1 on that weekday and 0 otherwise. Use one weekday as the reference category so that the weekday indicators and intercept are linearly independent. The coefficients of the other indicators express differences from that reference weekday conditional on the annual terms. The sine and cosine terms approximate a smooth annual cycle. This is a descriptive model fitted on the full snapshot. For an online detector, one that must decide while the data are still arriving, the calendar fit must be learned using only observations available before monitoring begins.

```python run
outage=(h.timestamp.ge("2026-11-13") & h.timestamp.le("2026-11-18 12:00"))
print("Consecutive suspected outage hours:",outage.sum())
print("All zero:",h.loc[outage,"total"].eq(0).all())
bad_dates=h.loc[outage,"timestamp"].dt.normalize().unique()
valid=d.hours_missing.eq(0)&~d.index.isin(bad_dates)
print("Excluded days:",(~valid).sum())
day=d.loc[valid,"total"]
def calendar_matrix(index):
    phase=2*np.pi*(index.day_of_year.to_numpy()-1)/365.2425
    dow=index.day_of_week.to_numpy()
    return np.column_stack([np.ones(len(index))]+
        [(dow==j).astype(float) for j in range(1,7)]+
        [f(k*phase) for k in (1,2,3) for f in (np.sin,np.cos)])
A=calendar_matrix(day.index)
coef=np.linalg.lstsq(A,day.to_numpy(),rcond=None)[0]
resid=pd.Series(day.to_numpy()-A@coef,index=day.index)
print("Mean residual by weekday:")
print(resid.groupby(resid.index.day_of_week).mean().round(6))
```

The outage interval contains consecutive zero counts and passes a nonnegative range check. Excluding affected dates is a sensitivity choice motivated by the implausibly long uninterrupted series of zeros. We keep the original values and record the excluded dates. The incomplete recorded days include missing local clock hours around daylight-saving transitions as well as sensor gaps. Excluding them avoids comparing a partial sum to a full sum. The cost is losing some valid information. A more detailed model could treat the amount of observation time explicitly.

```python run fig
fig,axs=plt.subplots(2,1,sharex=True,figsize=(8,4.4))
axs[0].plot(day.index,day,lw=.5)
axs[0].set_ylabel("Daily count")
axs[1].plot(resid.index,resid,lw=.5)
axs[1].set(ylabel="Residual count",xlabel="Date")
fig.tight_layout()
```

The residuals can be negative even though counts cannot. A negative residual means the observation fell below the fitted calendar prediction. The average residual for each weekday is approximately zero by construction, because the least squares fit includes a weekday indicator for every category through its intercept and contrasts. This is an algebraic check of the fit. It does not show that all weekly structure has disappeared. The weekend pattern may change across years; the yearly pattern may have a different amplitude before and after a change.

:::predict Will subtracting the overall calendar estimate remove every persistent level shift?
It can attenuate a shift if the calendar terms are correlated with the change period, but it does not generally remove it. A constant offset between long segments cannot usually be represented by repeating calendar functions. Inspect residuals and test sensitivity to the seasonal model. A joint segmentation and seasonal model may be needed if their effects interact.
:::

:::quiz
What does a negative residual mean here?
- [ ] The physical count is negative. :: A residual is a difference from a prediction, and can therefore be negative.
- [ ] A sensor outage definitely occurred. :: A low count relative to expectation has several possible explanations.
- [x] The recorded count is below the fitted calendar expectation. :: Its magnitude is the difference measured in counts per day.
- [ ] The observation should be converted to zero. :: That would destroy the magnitude and direction of the deviation.
:::

:::exercise Check the calendar fit
Compare the weekday mean of raw counts with the weekday mean of residuals.
---solution---
```python run
print(pd.DataFrame({"raw":day.groupby(day.index.day_of_week).mean(),
                    "residual":resid.groupby(resid.index.day_of_week).mean()}).round(3))
```
The fitted weekday effects account for the differences in the mean residuals across weekday categories. The check follows from least squares normal equations. It cannot establish that the residuals are independent, that seasonality is constant across years, or that every change in the residuals has a real-world explanation.
:::

## The best single split {#split}

You suspect that traffic changed at some point, and you do not know the date. Trying dates by eye invites choosing the one you expected. You need a rule that proposes the date from the data.

Suppose the residual series has a constant mean until an unknown boundary and another constant mean afterwards. We seek a date where the data are better described by two levels than by one. This is an **offline** problem because the whole observed series is available at the time we estimate the boundary.

For observations $y_0,\ldots,y_{n-1}$, define the within-segment squared error cost of a half-open interval $[a,b)$ where $0\leq a<b\leq n$, using Python indexing:

$$C(a,b)=\sum_{i=a}^{b-1}(y_i-\bar y_{a:b})^2.$$

The mean minimises the sum of squared deviations from a constant. To see why, write any candidate constant as the sample mean plus a difference. Expanding the squared deviations yields the sum of squares around the mean plus segment length times that squared difference. The cross term vanishes because the deviations from the mean sum to zero. Thus the cost represents the best constant fit for that segment.

A candidate split $k$ separates the observations before $k$ from those at and after $k$. We minimise $C(0,k)+C(k,n)$, requiring a minimum length on both sides. Without a restriction, a single extreme endpoint could form an entire segment. The minimum length expresses the shortest sustained regime you wish to consider.

Instead of recomputing every segment mean and deviation from scratch, use cumulative sums of values and squared values. If $S_j=\sum_{i<j}y_i$ and $Q_j=\sum_{i<j}y_i^2$, then

$$C(a,b)=Q_b-Q_a-\frac{(S_b-S_a)^2}{b-a}.$$

This formula follows by expanding the squared deviations around the sample mean. In floating point arithmetic the subtraction can lose precision for observations with very large common offsets. Centring the complete series first can improve numerical stability. The cost is invariant to adding or subtracting a common constant in exact arithmetic.

:::widget w7-split Search over candidate boundaries
Step across a simulated series. At each candidate, inspect the fitted levels and the resulting squared error.
:::

```python run
def best_split(y, minimum):
    y=np.asarray(y,dtype=float)
    y=y-y.mean()
    n=len(y)
    k=np.arange(minimum,n-minimum+1)
    s=np.r_[0,np.cumsum(y)]
    q=np.r_[0,np.cumsum(y*y)]
    costs=q[-1]-s[k]**2/k-(s[-1]-s[k])**2/(n-k)
    i=costs.argmin()
    return int(k[i]),float(q[-1]-costs[i])
monthly=resid.resample("MS").mean()
assert monthly.notna().all()
y=monthly.to_numpy()
k,gain=best_split(y,6)
print("First month of new segment:",monthly.index[k].date())
print("Means:",round(y[:k].mean()),round(y[k:].mean()))
print("Reduction in squared error:",round(gain))
```

`resample("MS").mean()` turns the daily residuals into one mean per calendar month, and `best_split` tries every allowed month as the first month of the second segment. Read the result with care. With one split allowed, the rule chooses the start of 2026, where the monthly residuals rise, and not the drop of 2020 that you saw in the yearly means. One boundary can describe only one event. [More than one change](#multiple) returns to this.

Each monthly value is a mean of valid daily residuals within that month. The model weights months equally. Months with fewer eligible days therefore contribute the same weight as months with full coverage. A weighted model could instead account for the number of days or the uncertainty of each monthly mean. Aggregation also changes the temporal resolution: the result identifies a boundary between months, even if the transition occurred during a particular month.

:::quiz
What does index k identify in the half-open interval convention?
- [ ] The final observation of the old segment. :: The old segment excludes position k and ends at the previous position.
- [ ] The number of changes. :: The model has a single split, and k names its location.
- [ ] The residual mean. :: The index is an integer position, while the mean is measured in counts.
- [x] The first observation of the new segment. :: The second segment includes observations starting at position k.
:::

:::quiz
Why impose a minimum segment length?
- [ ] To guarantee the correct date. :: A restriction narrows the candidate set but cannot guarantee the true boundary.
- [x] To require a shift to be sustained over several observations. :: This prevents the model from representing an isolated extreme as a very short regime.
- [ ] To make every observation independent. :: Length restrictions do not alter serial dependence in the data.
- [ ] To make squared error always zero. :: Residual variation remains even when a segment is allowed to have its own mean.
:::

:::exercise Verify the formula independently
Recompute the cost for every allowed candidate using direct segment deviations and compare the selected boundary.
---solution---
```python run
candidates=range(6,len(y)-6+1)
direct=[((y[:j]-y[:j].mean())**2).sum()+
        ((y[j:]-y[j:].mean())**2).sum() for j in candidates]
print(candidates[int(np.argmin(direct))],k)
assert candidates[int(np.argmin(direct))]==k
```
The direct implementation uses the definition of squared error and does not use cumulative sums. Agreement checks the index arithmetic and numerical calculation for this dataset. It does not validate the choice of one change, the calendar adjustment, or the assumption that a constant level describes each side.
:::

## Cumulative deviations {#cusum}

A small lasting shift is hard to see in a noisy series, because the noise of each single value is larger than the shift. If you add up how far each value lies from the overall mean, the small differences accumulate into a bend that the eye can see.

This running total is called a cumulative sum or **CUSUM** statistic. For a candidate boundary $k$, let $D_k=\sum_{i<k}(y_i-\bar y)$, the sum of the deviations of the first $k$ values from the overall mean $\bar y$. If the early values tend to be below the overall mean, this curve tends to slope downwards. If the later observations tend to be above it, the curve tends to slope upwards. The direction of slope describes deviation from the complete-series mean, not a direct observation of the instantaneous level.

The gain from splitting a constant model can be expressed in terms of the difference of segment means:

$$G(k)=\frac{k(n-k)}{n}(\bar y_{0:k}-\bar y_{k:n})^2
=\frac{nD_k^2}{k(n-k)}.$$

The scaled absolute cumulative deviation $\sqrt{G(k)}$ therefore gives the same maximiser as the squared error method. An unscaled cumulative deviation need not pick the same date because its magnitude depends on segment lengths. Near an endpoint there are fewer observations on one side, making estimates more variable. This is another reason for a minimum length.

```python run fig
cum=np.r_[0.,np.cumsum(y-y.mean())]
print("Cumulative deviation at boundary:",round(cum[k],2))
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(monthly.index,cum[:-1])
ax.axvline(monthly.index[k],color="#D55E00",ls="--")
ax.set(ylabel="Cumulative residual counts",xlabel="Month")
fig.tight_layout()
```

:::widget w7-cusum Follow cumulative deviations
Move through a simulated series with a mean shift. Observe how the cumulative curve responds to successive deviations, then vary the late mean increment.
:::

The gain has units of squared residual counts. It is useful for comparing candidates on the same series, where all costs refer to the same measurement scale and sample size. It is not a probability or a measure of causation. A large gain can result from a long gradual trend or autocorrelated noise. To assess whether the gain is unusual under a model with no change, you need a reference distribution: the gains that the same search produces on series without any change. [False alarms](#false) builds one.

:::quiz
Why scale the cumulative deviation before using it as a split criterion?
- [ ] To change the units into days. :: Scaling does not convert a count deviation to a duration.
- [ ] To eliminate rainfall effects. :: The transformation does not use weather information.
- [x] To account for the lengths of the two segments in the squared error gain. :: The factor gives the same ranking as the mean-shift cost.
- [ ] To guarantee independence of the increments. :: Serial dependence is a property of the underlying process.
:::

## More than one change {#multiple}

Traffic on the bridge fell in 2020 and recovered later. A method that allows one change must put it somewhere and describes neither event well. A method that allows any number of changes finds one in every month. You need a price for each extra change.

A single mean shift is restrictive when traffic drops and later recovers. You might want several boundaries. Adding more boundaries can only improve the fit or leave it unchanged, provided the original partition is still admissible, which means allowed by the constraints such as the minimum length. If you allowed every observation to form its own segment, the within-segment cost would be zero. Such a model would fit noise as well as genuine changes.

To balance fit and complexity, choose a penalty $\beta>0$ per interior boundary and minimise

$$\sum_{j=0}^{m} C(k_j,k_{j+1})+\beta m,$$

where $k_0=0$, $k_{m+1}=n$, and $m$ is the number of interior change points. A higher penalty usually favours fewer boundaries. More precisely, the number of boundaries in an optimal solution is nonincreasing with the penalty, though the selected dates do not have to be nested. To see this, compare the optimal costs of two partitions under two different penalties. Adding their optimality inequalities gives the direction of the inequality on the boundary counts. Ties can yield multiple optima.

Binary segmentation searches for the best split in a segment, then searches the resulting segments recursively. It is a **greedy** approach: it takes the best step now and never revises it, so each selected split constrains future ones. If two nearby changes largely cancel each other, the best first split can be far from either. It can miss the globally optimal partition. It is still useful as a computationally simple candidate generator.

PELT stands for pruned exact linear time. It uses dynamic programming, which solves a large problem by storing the best answers to its smaller parts (here the best segmentation of the first $b$ observations, for every $b$), to optimise a linearly penalised segmentation objective, while pruning candidate boundaries that cannot improve a future optimal solution. The pruning rule uses a condition on segment costs: there must be a constant $K$ such that for any admissible split $a<b<c$,

$$C(a,b)+C(b,c)+K\leq C(a,c).$$

For squared error around separate segment means, $K=0$ is sufficient, since fitting separate means cannot have higher error than using a common mean. Minimum-length and candidate-grid constraints must also be respected by the algorithm. The PELT algorithm has an exactness result under valid pruning conditions. Minimum-length restrictions require particular care in implementations. Verify short examples against unpruned dynamic programming, as in [the last section](#lab). The expected linear computational complexity associated with PELT requires additional assumptions on how changes occur and on the cost evaluation; it is not a universal worst-case bound. See the [ruptures PELT documentation](https://centre-borelli.github.io/ruptures-docs/user-guide/detection/pelt/).

```python run
import ruptures as rpt
scale=np.std(y)
z=y/scale
algo=rpt.Pelt(model="l2",min_size=6,jump=1).fit(z)
for penalty in (2,5,10,20):
    ends=algo.predict(pen=penalty)
    print(penalty,[str(monthly.index[j].date()) for j in ends[:-1]])
```

The library returns segment end positions, including the final endpoint equal to the length of the series. That last endpoint closes the final segment and is not an interior change. Each other endpoint is the position of the first month of the following segment. The input is divided by its standard deviation so the cost is expressed in squared standardised units. A penalty chosen for raw counts cannot be applied directly after scaling without transforming it accordingly.

:::widget w7-penalty Change the penalty
Move the penalty slider to fit an exact penalised partition of a small simulated series. Observe the fitted levels and the number of interior boundaries.
:::

Choosing a penalty by looking at the calendar and selecting the value that produces a desired date risks circular reasoning. Instead decide what size and duration of change matter in your setting, simulate data under plausible stable models, and look at how often a given penalty creates unwanted splits. Then compare several reasonable penalties on the actual data. A date that changes radically under small penalty changes should be reported with that sensitivity.

```python run fig
ends=algo.predict(pen=10)
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(monthly.index,y,color="#0072B2")
start=0
for end in ends:
    ax.hlines(y[start:end].mean(),monthly.index[start],monthly.index[end-1],
              color="#D55E00",lw=3)
    start=end
ax.set(xlabel="Month",ylabel="Mean daily residual",title="Penalised piecewise constant fit")
fig.tight_layout()
```

:::quiz
What distinguishes a greedy binary segmentation from global optimisation?
- [x] Its earlier splits constrain its later search. :: It can therefore miss a partition that requires moving an earlier boundary.
- [ ] It always fits fewer boundaries. :: The number depends on the stopping criterion and the objective.
- [ ] It assumes observations are all identical. :: It searches for differences in segment costs.
- [ ] It never uses a cost function. :: Its candidate choices can be based on reductions in squared error.
:::

:::quiz
What does the final endpoint returned by ruptures represent?
- [ ] Evidence of a change after the final observation. :: No later observations exist to support such a change.
- [x] The end of the last segment. :: Remove it when listing dates of interior boundaries.
- [ ] The index of the final observation. :: In half-open indexing it is one position beyond the last observation.
- [ ] A penalty estimate. :: It is a position in the fitted partition, not a cost.
:::

:::exercise Compare search strategies
Fit binary segmentation with the same number of boundaries as the penalised fit and compare dates.
---solution---
```python run
m=len(ends)-1
binary=rpt.Binseg(model="l2",min_size=6,jump=1).fit(z)
bends=binary.predict(n_bkps=m)
print("PELT",ends)
print("Binary",bends)
```
The procedures have the same requested number of interior boundaries in this comparison. Agreement would give evidence of robustness to search strategy for this choice of cost and segment length. Disagreement is possible because binary segmentation commits to earlier splits. Neither method establishes that the fitted constant levels are an adequate description of traffic.
:::

## False alarms and dependent observations {#false}

Every series has a best single split, even a sequence of independent observations with constant mean. Searching across many possibilities chooses an unusually good fit by construction. An ordinary test for the difference of means at a prespecified date does not account for that search. You must calibrate the statistic that includes the search itself. To calibrate is to choose the alarm threshold so that false alarms occur at a stated rate, for example in 5% of the series without any change.

Simulate independent standard normal observations, compute the maximum gain across the allowed dates, and use an empirical upper quantile as a threshold: the value that 95% of the simulated maximum gains stay below. Then generate a fresh simulation sample to measure the false alarm frequency. Independent calibration and evaluation avoid simply restating the fraction above the empirical quantile in the calibration data.

```python run
rng=np.random.default_rng(2027)
n=120
def score(x):
    return best_split(x,6)[1]
cal=np.array([score(rng.normal(size=n)) for _ in range(500)])
threshold=np.quantile(cal,.95)
iid=np.array([score(rng.normal(size=n)) for _ in range(500)])
print("Threshold:",round(threshold,2))
def report_alarms(scores, cutoff):
    flags = scores > cutoff
    rate = flags.mean()
    se = np.sqrt(rate*(1-rate)/len(flags))
    print(f"{flags.sum()}/{len(flags)} alarms; rate={rate:.3f}; MC SE={se:.5f}")
report_alarms(iid,threshold)
```

A time series can have autocorrelation, meaning that measurements at different lags are statistically associated. In a stationary autoregressive model of order one, each observation is a coefficient times the previous observation plus a new independent random part, called the innovation. Stationary means that the mean, the variance and the dependence between neighbours do not change over time. Positive coefficients make runs of similar values more common. A detector that interprets runs of low or high values as level shifts may then exceed the independent-data threshold too frequently.

To isolate dependence from variance, use a stationary Gaussian autoregressive series with coefficient $\rho$ satisfying $|\rho|<1$, initial value distributed as standard normal, and innovation variance $1-\rho^2$. Each marginal observation, that is each single observation looked at alone, is standard normal, but successive observations are correlated. There is no mean change in the model.

```python run
def ar1(rng,n,rho):
    e=rng.normal(size=n)
    x=e.copy()
    for i in range(1,n):
        x[i]=rho*x[i-1]+np.sqrt(1-rho*rho)*e[i]
    return x
dependent=np.array([score(ar1(rng,n,.8)) for _ in range(500)])
report_alarms(dependent,threshold)
```

:::widget w7-false Examine stable but correlated noise
Adjust the simulated dependence and choose another seeded series to inspect the apparent level changes even though the generating mean is constant.
:::

This experiment shows a consequence of using the independent threshold under a particular dependent model. It does not establish the exact false alarm rate of the bridge detector. That rate depends on the true residual process, which we do not know. Serial dependence can arise from weather persisting across days, changes in working routines, or other omitted variables. Monthly aggregation can reduce some short-term dependence, but does not guarantee independence.

A useful diagnostic is sample autocorrelation, the sample correlation between values separated by a given lag. When missing dates have been dropped, a lag in array positions may not correspond to a fixed time lag. Here the monthly sequence is checked to be complete before using positional lags.

```python run
print("Lag-one monthly residual correlation:",round(monthly.autocorr(lag=1),3))
```

:::predict If each observation has a standard normal marginal distribution, is the independent-data threshold valid?
Only if the joint distribution satisfies the calibration assumptions. Marginal normality leaves the dependence between observations unspecified. The autoregressive simulation has the same marginal mean and variance as the independent simulation but a different distribution of the maximum search statistic.
:::

:::quiz
What is the null hypothesis in the autoregressive simulation?
- [ ] Every observation equals zero. :: Random variation is allowed and the observations differ across time.
- [ ] Observations are independent. :: The simulation deliberately creates dependence across neighbouring observations.
- [x] The generating mean stays constant. :: The autoregressive process is stationary and has no imposed mean boundary.
- [ ] The detector always reports no change. :: A detector may produce false alarms under a stable model.
:::

:::quiz
Why simulate a separate evaluation sample?
- [ ] To make the data more normal. :: Splitting simulations does not change their specified distribution.
- [ ] To remove the need for a threshold. :: The evaluation still compares each maximum with the calibrated threshold.
- [ ] To guarantee the exact false alarm rate. :: Monte Carlo evaluation has sampling variation and depends on the simulated null.
- [x] To check the threshold on fresh null sequences. :: This estimates its behaviour beyond the sample used to select it.
:::

:::exercise Calibrate for dependence
Use the same autoregressive model to calibrate a new threshold and evaluate it on fresh correlated data.
---solution---
```python run
cal_ar=np.array([score(ar1(rng,n,.8)) for _ in range(500)])
ar_threshold=np.quantile(cal_ar,.95)
fresh=np.array([score(ar1(rng,n,.8)) for _ in range(500)])
print("Recalibrated threshold:",round(ar_threshold,2))
report_alarms(fresh,ar_threshold)
```
There were 12 alarms out of 500 fresh paths, giving an estimated conditional Monte Carlo standard error of about 0.00684. For independent evaluation paths and a fixed threshold, the plug-in standard error is $\sqrt{\hat p(1-\hat p)/B}$, where $B$ is the number of evaluation paths. Repeating the calibration introduces additional variation because the threshold was itself estimated from simulated paths. These simulations have 120 observations, whereas the bridge monthly series has 170. The new threshold is calibrated for the specified coefficient, marginal variance, length and candidate set. It is useful under that particular model. A real residual process could have a different dependence structure, and estimating the coefficient adds uncertainty. Calibration must account for the full detection procedure, including any estimation steps.
:::

## Permutation and online detection {#testing opt}

The method has given you a date. Would it also have reported one, with a gain this large, if the same values had arrived in a random order? If so, the date means little.

A [permutation test](week4.html#permutation) asks exactly this. It compares the observed maximum statistic with maxima after rearranging the observations. Under a null hypothesis of exchangeability, the joint distribution is invariant under permutations: every order of the values was equally likely. Independent identically distributed observations are exchangeable, but exchangeability does not require independence. Serially correlated observations, in which neighbours resemble each other, generally are not exchangeable because shuffling changes which observations are neighbours.

For the mean-shift question, define the statistic as the largest gain across all legal candidate dates. On every permutation, repeat the entire search. If you selected a date using the observed data and then used that same date on every shuffled sequence, the reference statistic would have a weaker search procedure. It would not account for looking at many dates.

```python run
sim=np.r_[rng.normal(size=60),rng.normal(loc=.7,size=60)]
obs=score(sim)
null=np.array([score(rng.permutation(sim)) for _ in range(499)])
p=(1+(null>=obs).sum())/(1+len(null))
print("Maximum gain:",round(obs,2),"permutation p:",round(p,3))
```

The addition of one in numerator and denominator includes the observed arrangement among the compared arrangements. With independent uniform random permutations under an exchangeable null, this Monte Carlo rank construction gives a valid conservative test when using the greater-than-or-equal comparison for ties. It measures how unusual the maximum statistic is under that null. It is not the probability that the chosen date is correct, and it does not measure uncertainty about the date itself.

Applying this test directly to bridge residuals would require exchangeability. Calendar fitting and persistent weather can induce dependence, and a whole-series fit makes the residuals jointly constrained. A naive shuffle destroys that temporal structure. A block permutation or a model-based simulation might be useful if its assumptions are justified, but blocks do not automatically establish exact exchangeability. State the null generating model, the fitting procedure and what is preserved by the resampling.

:::quiz
Which statistic should a permutation test use after searching over dates?
- [x] The maximum gain over the same allowed dates in every permutation. :: This preserves the original search and accounts for choosing the best date.
- [ ] The gain only at the observed best date. :: This omits the selection step in the shuffled data.
- [ ] The mean of all original counts. :: The mean is invariant under permutation and cannot locate a boundary.
- [ ] The observed date itself. :: A date has no extremeness ordering appropriate to the mean-shift hypothesis here.
:::

So far you had the whole record in front of you. A city that wants to notice a broken counter within days cannot wait for the months after it. This is a different task.

An offline detector uses data before and after a possible boundary. An **online** detector receives observations sequentially and must decide whether to raise an alarm with the information currently available. If the mean changes now, an online detector generally needs subsequent observations to accumulate evidence. **Detection delay** is the time from the true boundary to the alarm. The false alarm behaviour is the probability or frequency of alarms under a stable process, defined over a stated monitoring horizon or in terms of the expected time until a false alarm.

A simple one-sided online CUSUM starts at zero and accumulates positive deviations from a fixed baseline, with a reference allowance for ordinary fluctuation:

$$S_t=\max(0,S_{t-1}+y_t-\mu_0-\delta).$$

Raise an alarm when $S_t$ exceeds a threshold. Here $\mu_0$ is a baseline mean estimated or specified before monitoring, and $\delta$ is a positive allowance. This recursion is intended for upward changes. A separate lower-sided version monitors decreases. A higher threshold usually reduces false alarms but may delay detection. For fixed observations, the first crossing of a higher threshold cannot occur before the first crossing of a lower threshold.

```python run
def alarm(x,threshold,allowance=.3):
    state=0.
    for i,v in enumerate(x):
        state=max(0.,state+v-allowance)
        if state>threshold:
            return i
    return None
signal=np.r_[rng.normal(size=60),rng.normal(loc=1,size=60)]
print("Alarm positions:",[alarm(signal,b) for b in (4,8,12)])
```

An alarm before the imposed boundary is a false alarm in this simulation, not a negative detection delay. No alarm before the end of the series is a censored outcome: the delay is unknown beyond the observed monitoring horizon. When comparing methods, report false alarms and failures to detect as well as delays among the detected changes. Reporting only successful delays favours a detector that detects only the easiest changes.

:::quiz
What trade-off arises when raising the online threshold?
- [ ] Both delay and false alarms necessarily decrease. :: A higher threshold cannot be crossed earlier on the same path.
- [x] False alarms may decrease while detection delay increases. :: The detector requires stronger accumulated evidence before signalling.
- [ ] The baseline becomes known exactly. :: Threshold choice does not remove uncertainty in baseline estimation.
- [ ] Online detection becomes offline detection. :: The distinction concerns access to future observations.
:::

:::exercise Examine a missed alarm
Apply the online procedure to a stable path and a shifted path under the same threshold.
---solution---
```python run
stable=rng.normal(size=120)
changed=stable.copy()
changed[60:]+=1
print("Stable:",alarm(stable,8),"Shifted:",alarm(changed,8))
```
Using the same noise isolates the effect of adding a level change to the second part. The displayed alarms describe one paired simulation, not a reliable estimate of false alarm probability or delay. Repeat the paired design over independent simulated paths and report how often each path alarms within the specified observation horizon.
:::

## From a date to an explanation {#interpret}

A sensor outage can resemble a real decline. The recorded zeros from November are unusually persistent and run across both channels. Check their exact beginning and end by grouping consecutive equal zero indicators. The return of positive counts after a long zero interval is important evidence. A sensor problem is a plausible explanation, but the file does not document the cause.

```python run
zero=h.total.eq(0)
runs=zero.ne(zero.shift()).cumsum()
lengths=h.loc[zero].groupby(runs[zero]).timestamp.agg(["size","min","max"])
print(lengths.nlargest(3,"size").to_string())
```

A detector applied to daily or weekly data may report a boundary around an outage because the observed values are low. The statistical result concerns recorded counts. To distinguish a temporary measurement problem from a persistent change in actual traffic, inspect the hourly pattern, both channels, the duration and the return to ordinary values. Compare fits with and without the suspicious observations. A robust cost based on absolute deviations may reduce the influence of extreme measurements, but an extended block of incorrect measurements can still create a fitted regime.

```python run
def adjusted_monthly(values):
    design=calendar_matrix(values.index)
    fit=np.linalg.lstsq(design,values.to_numpy(),rcond=None)[0]
    residual=pd.Series(values.to_numpy()-design@fit,index=values.index)
    return residual.resample("MS").mean()
complete=d.loc[d.hours_missing.eq(0),"total"]
comparison=pd.DataFrame({"Complete days":adjusted_monthly(complete),
                         "Also exclude outage":adjusted_monthly(day)})
print(comparison.tail().round(1))
```

The November 2026 mean residual changes from approximately 196.9 to 616.2 when the suspected outage dates are excluded. Each column comes from a separate calendar fit: removing observations changes the estimated coefficients as well as the monthly average. Simply averaging the original residuals over fewer days would not reproduce this comparison.

The drop in annual means around 2020 differs from the short zero interval because it persists across a much longer period of recorded data and contains nonzero counts. That makes a sustained change in activity plausible. It is still possible for measurement practices to change. The dataset title now says bicycle and scooter; the date at which that definition changed is not documented here. The channel descriptions also disagree about direction. A change in definition could alter the distribution of counts even if underlying travel patterns stayed constant.

:::quiz
Which claim is supported by an estimated mean-shift date alone?
- [ ] A particular policy caused the change. :: Causation requires evidence about alternative explanations and a suitable comparison design.
- [ ] The sensor was repaired on that date. :: The recorded values do not provide a maintenance log.
- [x] A boundary at that date improves the chosen piecewise constant fit. :: This describes the model and data under the chosen settings.
- [ ] The measurement definition was constant. :: The statistical fit cannot verify the definition of what was counted.
:::

## An exact answer to check the library {#lab opt}

A library gives you the change dates. How do you know that they are the best ones for your objective, and not merely good ones? For a short series you can compute the best answer exactly and compare.

Derive a dynamic programming recursion for the globally optimal penalised segmentation using cumulative squared error costs. Let $F(b)$ be the smallest penalised cost of the first $b$ observations. The last segment of such a solution starts at some position $a$, and what comes before it must itself be an optimal segmentation of the first $a$ observations. So

$$F(b)=\min_{a}\,\bigl[F(a)+C(a,b)+\beta\bigr],\qquad F(0)=-\beta ,$$

where $a$ runs over the positions that leave at least the minimum length for the last segment. The starting value $-\beta$ cancels the penalty of the first segment, which has no boundary before it. The code fills $F$ from left to right and remembers the best $a$ for every $b$.

```python run
def exact_partition(values, minimum, beta):
    v=np.asarray(values,dtype=float)
    n=len(v)
    F=np.full(n+1,np.inf)
    F[0]=-beta
    prev=np.full(n+1,-1,dtype=int)
    for b in range(minimum,n+1):
        for a in range(b-minimum+1):
            segment=v[a:b]
            candidate=F[a]+((segment-segment.mean())**2).sum()+beta
            if candidate<F[b]:
                F[b],prev[b]=candidate,a
    ends=[]
    b=n
    while b:
        ends.append(b)
        b=prev[b]
    return ends[::-1],F[n]
counter=np.r_[np.zeros(6),np.full(6,2.),np.zeros(5)]
pelt=rpt.Pelt(model="l2",min_size=6,jump=1).fit(counter).predict(pen=5)
segments=np.split(counter,pelt[:-1])
objective=sum(((v-v.mean())**2).sum() for v in segments)+5*(len(segments)-1)
print("PELT:",pelt,round(objective,5))
optimal,optimal_cost=exact_partition(counter,6,5)
print("Unpruned:",optimal,round(optimal_cost,5))
for beta in (2,5,10,20):
    candidate=algo.predict(pen=beta)
    pieces=np.split(z,candidate[:-1])
    value=sum(((v-v.mean())**2).sum() for v in pieces)+beta*(len(pieces)-1)
    _,opt=exact_partition(z,6,beta)
    assert np.isclose(value,opt)
print("Bridge objectives agree")
```

In this short counterexample the library returns a higher objective than unpruned dynamic programming under the same minimum-length constraint. The recurrence checks every feasible previous endpoint; its initial value offsets the penalty on the first segment. Pruning must not discard a candidate before all relevant constrained extensions have been considered. The bridge objectives agree with the independent optimisation for the tested penalties.

Replace the direct segment cost with the cumulative-sum formula and check that the objective remains the same. Explain the pruning inequality for the squared error cost. Investigate how estimating the seasonal coefficients before segmentation affects the null distribution of the maximum gain by simulating and refitting the calendar model within each repetition.

:::predict If the penalty doubles, can an optimal solution have more interior boundaries?
No, for a fixed candidate set and cost. Comparing the two optimality inequalities shows that the number of boundaries cannot increase. The locations can change, however, even if the number decreases or stays constant.
:::

:::quiz
Why use an unchanged candidate grid when comparing penalties?
- [ ] It ensures the estimated dates are correct. :: The grid only defines which dates can be searched.
- [x] It isolates the effect of the penalty on the objective. :: Changing the grid too could alter the available partitions independently of the penalty.
- [ ] It makes every segment equal in length. :: The constraints allow different lengths above the minimum.
- [ ] It removes all noise from the series. :: The observed values and their variation remain unchanged.
:::

:::quiz
Why report the date resolution of a monthly analysis?
- [ ] Monthly values identify exact daily transitions. :: Aggregation loses information about individual days within a month.
- [ ] The calendar month establishes a causal mechanism. :: Month labels only describe the timing of the observations.
- [x] The selected boundary is between monthly observations. :: Its location cannot resolve a transition within a month without additional information.
- [ ] Monthly aggregation guarantees independence. :: Dependence may persist between neighbouring monthly values.
:::

:::exercise Check the penalty objective
Calculate the fitted objective directly for each of the tested penalties and contrast it with the fit using no boundaries.
---solution---
```python run
for beta in (5,10,20):
    boundaries=algo.predict(pen=beta)
    segments=np.split(z,boundaries[:-1])
    objective=sum(((v-v.mean())**2).sum() for v in segments)+beta*(len(segments)-1)
    print(beta,round(objective,2),round(((z-z.mean())**2).sum(),2))
```
The last column is the cost of fitting one constant level, with no interior boundary and therefore no penalty. Each chosen partition should have an objective no larger than that value because the unsplit series is an admissible candidate. The calculation evaluates the objective directly using the definitions of the segment means and the penalty.
:::

## Common mistakes {#mistakes}

A search for the best single split always returns a date, also for a series in which nothing changed, and a penalised fit returns dates whenever the penalty is low enough. Before you report a date, compare it with this list of ways in which a date can be an artefact.

| Symptom | Possible explanation | Check |
|---|---|---|
| A boundary every winter | Recurring calendar pattern | Plot fitted seasonal terms and residuals |
| A boundary near the end | Isolated extreme or incomplete month | Inspect coverage and minimum length |
| Many boundaries | Penalty is too weak for the noise | Compare penalties under a stable simulation |
| Date off by one | Segment endpoint convention | Examine observations on both sides |
| Small permutation p-value | Dependence invalidates exchangeability | Inspect null model and lag correlations |
| Strong causal wording | Statistical boundary mistaken for explanation | Identify independent evidence about cause |

:::quiz
Why retain the raw series after removing suspected outage dates?
- [ ] To ensure the fitted penalty is optimal. :: Retaining records does not determine the best penalty.
- [ ] To make the sample larger after exclusion. :: The fitted sample still contains only selected observations.
- [ ] To prove the cause of the outage. :: The original measurements cannot supply undocumented maintenance information.
- [x] To make the exclusion and its effect independently inspectable. :: A reader can compare the raw and adjusted data and question the selection.
:::

## Reference {#reference ref}

| Task | Operation |
|---|---|
| Daily coverage | `daily_totals(h)` |
| Calendar effects | weekday indicators and harmonics |
| Monthly means | `resample("MS").mean()` |
| One boundary | minimise sum of segment costs |
| Several boundaries | `rpt.Pelt(model="l2", min_size=6, jump=1)` |
| Greedy comparison | `rpt.Binseg(model="l2")` |
| Null calibration | simulate complete search procedure |
| Exchangeable null | permute observations and repeat search |

Read the [ruptures documentation](https://centre-borelli.github.io/ruptures-docs/user-guide/detection/pelt/) for the implementation of penalised segmentation and its candidate grid.

## Key terms {#terms ref}

:::cards
- Time series :: Measurements indexed in temporal order.
- Anomaly :: Observation unusual relative to a model.
- Change point :: Boundary at which a process property changes.
- Trend :: Sustained gradual evolution.
- Seasonality :: Recurring calendar pattern.
- Residual :: Observation minus fitted prediction.
- Mean shift :: Change in the expected level.
- Segment :: Contiguous interval of observations.
- Segment cost :: Error of a fitted model within an interval.
- Minimum segment length :: Shortest admissible regime.
- Cumulative sum :: Running sum of observations or deviations.
- Gain :: Reduction in cost from an additional split.
- Penalty :: Cost assigned to an extra boundary.
- Binary segmentation :: Recursive greedy splitting.
- PELT :: Dynamic programming with pruning for penalised segmentation.
- Autocorrelation :: Association across temporal lags.
- Exchangeability :: Invariance of a joint distribution under permutations.
- False alarm :: Detection reported under a stable null process.
- Offline detection :: Estimation using the observed series as a whole.
- Online detection :: Sequential monitoring using available observations.
- Detection delay :: Time between true change and subsequent alarm.
- Measurement definition :: Specification of what the recorded quantity counts.
:::
