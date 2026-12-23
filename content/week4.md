# Week 4

In this chapter you will learn to generate evidence about chance. You will construct a world in which a claim is false, repeat an experiment in that world, and compare your observation with the results. You will distinguish variation among observations from uncertainty in an estimate, check confidence intervals by simulation, and use resampling to investigate bridge traffic. You will also see why adding coordinates changes the geometry of a data set. Keep Python open and change the simulation recipe one assumption at a time.

**If you have thirty minutes after the lectures**, reread [confidence intervals](#coverage), [the bootstrap](#bootstrap) and [permutation tests](#permutation). The sections marked *Optional* go beyond the lecture. New to probability? [Chance from zero](chance.html) is an optional preparation of about 45 minutes. The terms of probability are also explained here where they first appear.

### What you still learn when an AI can do it

| Be able to do it yourself | Be able to read it | Give it to an AI |
|---|---|---|
| say what "only luck" would look like | the loop of a bootstrap | writing the loops |
| do one small shuffle by hand | the loop of a permutation test | the plots |
| count how many comparisons were tried | a p-value in a report | other sample sizes and seeds |

**Why learn this if an AI can run the test?** The code of a permutation test is about ten lines, and an AI writes it without trouble. It does not know how your data came about, whether neighbouring days depend on each other, or how many comparisons you tried before this one. A wrong choice there gives a clean p-value for the wrong question. So learn to say what was shuffled, and what the result does not show.

## The winners have the smallest samples {#chance mon}

Suppose you compare many groups by their average: school classes by their average score, clinics by their average recovery time, hours of the day by their average bicycle count. One group has an unusually high average. You might want to find out what makes that group special. Before you spend time or money on this, ask how much the averages differ when no group is special at all.

```python run
import numpy as np
from scipy import stats
rng = np.random.default_rng(2027)
sizes = np.repeat([5, 20, 100], 100)
means = np.array([rng.normal(size=n).mean() for n in sizes])
for n in np.unique(sizes):
    m = means[sizes == n]
    print(n, round(m.min(), 3), round(m.max(), 3), round(m.std(), 3))
print("winner size", sizes[means.argmax()])
```

`np.repeat([5, 20, 100], 100)` makes a list of 300 group sizes: 100 groups of 5, 100 groups of 20 and 100 groups of 100. For each group, `rng.normal(size=n)` draws `n` measurements and `.mean()` takes their average. Each printed row gives a group size, the smallest and the largest of its 100 group means, and the standard deviation of those 100 means. The last line is the size of the group with the highest mean of all 300.

You know the truth here because you generated the data. Four ideas describe that truth, and the rest of the chapter uses them.

- The **population** is the source that the measurements come from. Here it is the rule `rng.normal`, which could supply values for ever. A **sample** is the part of it that you have: the 5, 20 or 100 values of one group.
- The **population mean** is the long-run average of the source. The **sample mean** is the average of the values you have. The first is fixed and usually unknown. The second changes from sample to sample.
- Each measurement follows the [normal distribution](chance.html#normal), the bell-shaped curve, with population mean zero and variance one. The **variance** is the square of the [standard deviation](chance.html#spread). So the standard deviation, the typical distance from the mean, is also one.
- The observations are [independent](chance.html#independence): knowing one of them tells you nothing about any other.

No group receives any special treatment. Yet the group averages differ, and selecting the biggest average makes the difference look impressive. Compare the first and the last row of the output: the means of the groups of 5 reach several times as far from zero as the means of the groups of 100.

Imagine that you had received only a table of the means and the groups' names. You could rank them correctly and still make a mistake in your interpretation. Ranking is a calculation on the observed data. Ranking populations requires evidence about the uncertainty of those calculations. A small group has fewer opportunities for positive and negative deviations to cancel each other. Its average can more easily move away from the population mean in either direction. This mechanism matters when comparing performance across schools, patient outcomes across clinics, or traffic across hours with different amounts of recorded data.

:::predict If you repeat the experiment, will the same group win?
The winner changes with the simulated sample. The means of small groups spread more widely around the population mean. They are more likely to supply extreme means, although a large group can win too.
:::

:::widget w4-groups Group size and extreme means
Move the group size slider. The simulated observations come from the same population. Look at the spread of their means.
:::

The fact that a selected group is unusually high is compatible with a world in which nobody is special. To turn that statement into evidence you need a recipe that produces comparable experiments. Keep the selection rule as part of the recipe. If you selected the maximum from a table, compare maxima from simulated tables. Comparing your winning mean to the distribution of a single mean chosen in advance answers a different question.

:::quiz
Why do small groups often produce the most extreme averages?
- [x] Their sample means have larger variance. :: A mean of 5 independent values has variance $1/5$, and a mean of 100 has variance $1/100$. With fewer values, high and low ones cancel less, so the mean lands far from zero more often.
- [ ] Their population means are higher. :: The recipe gives every group the population mean zero. If you choose this, you explain by a real difference what the recipe produced by luck alone.
- [ ] Their observations have higher variance. :: Every single observation has variance one, in a group of 5 and in a group of 100. What differs is the variance of the group mean: the variance of one observation divided by the group size.
- [ ] Their means are always positive. :: The normal distribution is symmetric and extremes occur in both directions.
:::

## Probability as a recipe {#recipe mon}

You saw an unusual result once: the winning group above, or a week with very few bicycles on the bridge. Whether it is surprising depends on how much results vary when nothing special is going on. You cannot run the real world again to find out. You can write a program that plays the situation many times.

**Probability** describes uncertainty using a mathematical model. A probability is a number between 0 and 1 that says [what happens in the long run](chance.html#probability). In a repeatable experiment with independent trials and the same success probability, the observed fraction of successes approaches that probability as the number of trials grows. The probability belongs to the model. A fraction calculated from a run is an estimate of it.

A **simulation** is a recipe for generating outcomes under specified assumptions. It is like replaying a level of a game many times with different luck and writing down each score. The comparison breaks at one point: you wrote the rules of that world yourself, and real data are one replay under rules that you do not know. So you need to say what gets generated, what stays fixed, what is measured, and what counts as a success. If you change the recipe, you may change the question. For instance, drawing new people from a population and randomly assigning treatments to the same people represent distinct sources of variation.

Use a NumPy Generator, the object that produces the random numbers. Its **seed**, here 31, fixes the sequence of pseudorandom values, like the world seed of a generated game world: the same seed gives the same world. (The comparison has a limit: on another operating system or library version the numbers can still differ.) Draw a matrix with one experiment per row, and compute a **statistic**, a number calculated from a sample such as its mean, along each row.

```python run
rng = np.random.default_rng(31)
draws = rng.normal(size=(4000, 16))
sample_means = draws.mean(axis=1)
print(draws.shape, sample_means.shape)
print(round(np.mean(sample_means > .25), 4))
print(round(stats.norm.sf(1), 4))
```

Read the three important pieces of this code.

- `size=(4000, 16)` asks for a matrix with 4000 rows and 16 columns. Each row is one experiment: a sample of 16 independent measurements from the **standard normal** distribution, the normal distribution with mean 0 and standard deviation 1. So the same experiment is played 4000 times.
- `draws.mean(axis=1)` takes the mean **along each row**, across its 16 columns, and leaves one number per row. In linear algebra this is $\tfrac1{16}A\mathbf 1$: the matrix times a vector of ones, divided by 16. The result has 4000 entries, one sample mean per experiment.
- `sample_means > .25` is a vector of `True` and `False`, and Python counts `True` as 1. Its mean is the fraction of experiments whose sample mean was above 0.25.

Why 0.25, and what is the third number? The mean of 16 independent measurements with standard deviation 1 has standard deviation $1/\sqrt{16}=0.25$. This is the [standard error](chance.html#average) of the mean. So the threshold 0.25 lies exactly one standard error above the population mean 0. A mean of independent normal measurements is itself normal, so the exact probability is the area under the standard normal curve to the right of 1. `stats.norm.sf(1)` computes that area (`sf` stands for survival function: one minus the area to the left). The theory gives you an independent check. Simulation and formula differ only in the fourth decimal place.

Think about shapes before you run a calculation. Each row of `draws` is one repeated experiment. Each column is one position inside an experiment: the first observation, the second, and so on up to the sixteenth.

| Command | Direction | What remains | Meaning |
|---|---|---|---|
| `mean(axis=1)` | along each row, across the 16 columns | 4000 numbers, one per row | the sample mean of each experiment: this is what you want |
| `mean(axis=0)` | down each column, across the 4000 rows | 16 numbers, one per column | the mean of the first observations of all experiments, of the second ones, and so on |
| `mean()` | over everything | one number | the mean of all 64,000 values |

The second command mixes 4000 different experiments in every number. The third collapses the entire array and destroys your view of how the mean varies between experiments. Both are valid Python. Neither gives the distribution you want.

```python run
print(draws.mean(axis=0).shape)
print(draws.mean().shape)
```

The first result has 16 entries, one per column. The second has the empty shape `()`, which means a single number.

**Vectorisation** means using array operations to describe a collection of computations together, as `draws.mean(axis=1)` does for 4000 means. It avoids a Python loop over each observation. It still takes memory. If you want more repetitions than fit in memory, generate batches and add the counts of successful experiments. Keep one generator alive through the batches. Creating a fresh generator with the same seed inside every batch repeats the same experiments and gives a false impression of precision.

:::exercise Check a vectorised calculation
Use a loop on the existing draws to check that the row means are correct.
---solution---
```python run
loop = np.array([row.sum()/len(row) for row in draws])
print(np.allclose(loop, sample_means))
```
The loop computes the sum of each individual row and divides by its length. Agreement to floating point tolerance means that the axis argument selected the intended observations. The check uses the same input. It isolates the reduction operation from the generation of random numbers.
:::

:::quiz
`draws` has shape `(4000, 16)`, one experiment per row. Which result holds one statistic for each repeated experiment?
- [ ] The original matrix. :: `draws` has 4000 times 16 entries, and each one is a single observation. No statistic has been computed yet, so there is nothing to compare between experiments.
- [ ] A scalar. :: `draws.mean()` averages all 64,000 values into one number. You can no longer see how the mean differs from one experiment to the next, and that was the purpose.
- [x] A vector with one entry per row. :: `draws.mean(axis=1)` works along each row and leaves one mean per row: 4000 numbers, one for each experiment of 16 observations.
- [ ] A vector with one entry per column. :: `draws.mean(axis=0)` works down each column and gives 16 numbers. Each one mixes observations from 4000 different experiments, so it is the result of no single experiment.
:::

### How much noise is in a simulation?

The simulation printed 0.1585 and the formula 0.1587. With another seed the simulation gives a slightly different number. How many digits of a simulated probability can you trust?

Define an **indicator** $I_j$ equal to one when experiment $j$ succeeds and zero otherwise. Suppose the $R$ experiments are independent and each has probability $p$ of success. The estimate is the fraction of successes,

$$
\hat p=\frac{1}{R}\sum_{j=1}^R I_j.
$$

To see how much $\hat p$ moves, you need its variance. Write $E[X]$ for the **expectation** of a random quantity $X$: its population mean, the average over infinitely many replays. The variance of $X$ is $E[(X-E[X])^2]$, and expanding the square gives $E[X^2]-(E[X])^2$. An indicator has $E[I_j]=p$. Since $I_j^2=I_j$, its variance is $p-p^2=p(1-p)$. For independent quantities [the variances add](chance.html#independence), so the sum of the $R$ indicators has variance $Rp(1-p)$. Dividing the sum by $R$ divides the variance by $R^2$ and gives

$$
\operatorname{Var}(\hat p)=\frac{p(1-p)}R.
$$

The **Monte Carlo standard error** is the square root of this variance. Monte Carlo is the usual name for calculation by random simulation. It measures uncertainty due to the finite number of artificial experiments. Substituting the estimated probability for the unknown true probability gives an estimated standard error. For the 4000 experiments above:

```python run
p_hat = np.mean(sample_means > .25)
print(round(p_hat, 4), round(np.sqrt(p_hat*(1-p_hat)/len(sample_means)), 4))
```

The standard error is much larger than the difference between 0.1585 and 0.1587. Simulation and formula agree as well as 4000 experiments allow, and only the first two decimal places of the simulated value are reliable.

The substitution is less informative when you have observed no successes or no failures, because the formula then gives zero. In those cases an interval based on the binomial distribution, the distribution of the number of successes in $R$ independent trials, can express uncertainty even at the boundary.

```python run
rng = np.random.default_rng(88)
for reps in [100, 400, 1600, 6400]:
    estimates = rng.binomial(reps, .3, size=3000)/reps
    print(reps, round(estimates.std(ddof=1), 4),
          round(np.sqrt(.3*.7/reps), 4))
```

`rng.binomial(reps, .3, size=3000)` gives 3000 counts of successes, each from `reps` trials with success probability 0.3. Dividing by `reps` turns them into 3000 estimates $\hat p$, as if you had run the whole simulation 3000 times. Each row of the output gives the number of repetitions, the standard deviation of those 3000 estimates, and the formula. The square root in the denominator means that reducing the standard error substantially is expensive. Increasing the number of repetitions does not remove a bad model assumption. Your simulation may be precise about a probability in a world that bears little relation to the real data.

:::quiz
What happens to Monte Carlo standard error when you multiply repetitions by four?
- [ ] It becomes zero. :: A finite number of random experiments always leaves some variation. The error approaches zero only as the number of repetitions grows without bound.
- [x] It halves under independent repetitions. :: The variance $p(1-p)/R$ becomes a quarter. The standard error is its square root, so it becomes a half. This needs independent repetitions.
- [ ] It becomes a quarter. :: A quarter is what happens to the variance $p(1-p)/R$. The standard error is the square root of the variance, so it is only halved.
- [ ] The real sampling uncertainty halves too. :: Repeating simulations does not collect additional real observations.
:::

## Sampling distributions {#sampling mon}

You compute the mean daily count of the bridge from the days that you happen to have. With a different set of days the mean would be a little different. How much? Without an answer you cannot tell a real difference from an accident of the days you were given.

A statistic is any number computed from a sample: a mean, a median, a maximum. Its **sampling distribution** is the distribution of that number when the entire sample is drawn again and again under the same model. The 4000 values in `sample_means` above are draws from one. The single observations also have a distribution. Keep the two apart when you report variation.

Consider the sample mean $\bar X=\frac1n\sum_i X_i$ of $n$ observations that are **independent and identically distributed** (iid): independent of each other, and all from the same distribution, with population mean $\mu$ and finite variance $\sigma^2$. Two short calculations give its centre and its spread.

- Expectation is linear, $E[aX+bY]=aE[X]+bE[Y]$, like a sum or an integral. So $E[\bar X]=\frac1n\cdot n\mu=\mu$: on average the sample mean equals the population mean.
- By independence the variances add. The sum has variance $n\sigma^2$, and the mean has variance $n\sigma^2/n^2=\sigma^2/n$.

The standard deviation of the sample mean, $\sigma/\sqrt n$, is called the **standard error** of the mean. [Chance from zero](chance.html#average) finds the same formula with waiting times. The standard deviation of the observations measures how far individuals vary around their population mean. The standard error measures how far the estimate moves from one sample to the next of the same size. It is like how much your average score moves when you replay a level with different luck. The comparison breaks in practice: with real data you have one replay, so you must estimate the standard error from that single sample.

```python run
rng = np.random.default_rng(91)
for n in [4, 16, 64]:
    x = rng.normal(10, 3, size=(5000,n))
    print(n, round(x.std(), 2), round(x.mean(1).std(), 3),
          round(3/np.sqrt(n), 3))
```

`rng.normal(10, 3, size=(5000,n))` draws 5000 samples of size `n` with population mean 10 and standard deviation 3. The columns of the output are: $n$; the standard deviation of all single values, always near 3; the standard deviation of the 5000 sample means (`mean(1)` is short for `mean(axis=1)`); and the formula $3/\sqrt n$. Only the last two shrink as $n$ grows.

In practice you usually do not know the population standard deviation $\sigma$. You estimate it by the sample standard deviation $S$, which uses the denominator $n-1$ in the sample variance: `x.std(ddof=1)` in NumPy, see [the note on $n$ and $n-1$](chance.html#spread). The estimated standard error is then $S/\sqrt n$. An **estimator** is a statistic that is used to estimate an unknown number of the population, as the sample mean estimates $\mu$. It is **unbiased** if its expectation equals the target, so that over many samples it is neither too high nor too low on average. Under the iid model, the sample variance $S^2$ is unbiased for the population variance. Its square root $S$ is generally biased as an estimate of the standard deviation. This detail matters because unbiasedness does not survive nonlinear transformations in general.

:::quiz
Which quantity measures uncertainty in the mean of independent observations?
- [ ] The range. :: The range is the largest observation minus the smallest. It describes single values and tends to grow with more data, while the mean becomes more certain.
- [ ] The sample variance. :: The sample variance describes how single observations spread, in squared units, and it does not shrink as $n$ grows. Divide it by $n$ and take the root to get the standard error.
- [ ] The standard deviation of individuals. :: This says how different single observations are, and it stays near $\sigma$ however many you collect. The uncertainty of the mean is $\sigma/\sqrt n$, which shrinks.
- [x] The standard deviation of repeated sample means. :: This is the standard error: the spread of the mean across repeated samples of the same size. For independent observations it equals $\sigma/\sqrt n$.
:::

### Two different limiting results

Two facts about averages are used all the time and are often confused. The average settles near the population mean, and the small error that remains has a bell shape. You met both with boxes and dice: the [law of large numbers](chance.html#probability) and the [central limit theorem](chance.html#normal). Here are the exact statements, and then two cases in which they help less than you hope.

The law of large numbers says that for iid observations that are integrable, which means that their expectation exists and is finite, the sample mean converges almost surely to the expectation. Almost surely means that the set of infinite sequences for which convergence fails has probability zero. With finite variance you can also see a weaker form directly, convergence in probability: the probability of a deviation larger than any fixed tolerance goes to zero. Chebyshev's inequality says that a quantity $Y$ with variance $v$ satisfies $P(|Y-E[Y]|\ge a)\le v/a^2$. The sample mean has variance $\sigma^2/n$. So for any positive tolerance $a$, the probability of a deviation at least $a$ is bounded by $\sigma^2/(na^2)$, which goes to zero as $n$ grows.

The central limit theorem (CLT) says that for independent identically distributed observations with finite positive variance, the standardised mean

$$
Z_n=\frac{\sqrt n(\bar X-\mu)}{\sigma}
$$

converges in distribution to a standard normal random variable: for every $t$, the probability $P(Z_n\le t)$ approaches the area under the standard normal curve to the left of $t$. Subtracting $\mu$ and dividing by the standard error $\sigma/\sqrt n$ is called **standardising**. Here the scale changes with sample size, so the distribution can approach a non-degenerate shape, one that is not concentrated in a single point. The law of large numbers concerns where the original mean goes. The central limit theorem concerns the shape of its shrinking fluctuations. Neither says that your original observations become normal.

:::widget w4-limits Watch repeated means
Step through increasing sample sizes to compare the original and standardised distributions of simulated means. Switch from exponential to lognormal or Cauchy and inspect the quartiles as the sample grows.
:::

The runs below print three **quantiles** of the standardised means: the values below which 2.5%, 50% and 97.5% of them lie. For a standard normal distribution these three values are:

```python run
print(np.round(stats.norm.ppf([.025, .5, .975]), 2))
```

The closer a row of the next outputs is to these values, the better the normal approximation at that sample size.

```python run
rng = np.random.default_rng(111)
for n in [8, 30, 100, 1000]:
    z = (rng.exponential(size=(3000,n)).mean(1)-1)*np.sqrt(n)
    print(n, np.round(np.quantile(z,[.025,.5,.975]),2))
```

The **exponential distribution** has density $e^{-x}$ for $x\ge0$ and is a common model for waiting times. Its expectation and variance are both equal to one, so the code standardises with $\mu=1$ and $\sigma=1$. Its distribution is strongly asymmetric: many small values and a few large ones. Nevertheless, the distribution of standardised means approaches the symmetric normal shape. The central limit theorem gives a limit, without promising that a particular sample size gives a sufficiently accurate approximation for your purpose.

A lognormal observation is the exponential of a normal observation. If the underlying normal variable has mean zero and standard deviation $s$, the lognormal mean is $e^{s^2/2}$ and variance is $(e^{s^2}-1)e^{s^2}$. The mean and the variance are called the first two **moments** of a distribution, and here both are finite. Large values can be very rare and have a large effect on the mean. Convergence to a normal approximation can therefore be slow.

```python run
rng = np.random.default_rng(112)
s = 1.5
mu = np.exp(s*s/2)
sigma = np.sqrt(np.expm1(s*s)*np.exp(s*s))
for n in [8,30,100,1000]:
    z = (rng.lognormal(0,s,size=(3000,n)).mean(1)-mu)*np.sqrt(n)/sigma
    print(n, np.round(np.quantile(z,[.025,.5,.975]),2))
```

A Cauchy distribution is a different problem. Its density is proportional to $1/(1+x^2)$ on the real line. The positive and negative parts of its expectation are both infinite. It has no finite expectation or variance. Symmetry does not create an expectation by cancelling two divergent integrals. Independent standard Cauchy observations have a standard Cauchy mean for every sample size, because their characteristic function (the function $t\mapsto E[e^{itX}]$, a Fourier transform that determines the distribution) is $e^{-|t|}$ and the characteristic function of their average is the product of the characteristic functions evaluated at $t/n$.

The next run prints the **quartiles** of the sample means: the 25%, 50% and 75% quantiles. The middle half of the values lies between the first and the last of them.

```python run
rng = np.random.default_rng(113)
for n in [1,10,100,1000]:
    m = rng.standard_cauchy(size=(3000,n)).mean(1)
    print(n, np.round(np.quantile(m,[.25,.5,.75]),2))
```

:::predict Will the middle half of the Cauchy sample means get narrower as the sample size grows?
Its population quartiles stay fixed. The simulation estimates fluctuate around the same quartiles. A few huge observations can dominate an average.
:::

:::quiz
What does the ordinary independent finite variance CLT predict for lognormal observations?
- [x] Standardised means approach a normal distribution. :: The lognormal variance is finite, so the theorem applies. The run above shows that the approach is slow: even at $n=1000$ the two outer quantiles are not symmetric about zero.
- [ ] Individual observations approach a normal distribution. :: The theorem is about the mean of many observations. A single observation keeps its lognormal distribution, however many others you collect.
- [ ] All finite samples have normal means. :: The theorem describes the limit as $n$ grows. At $n=8$ the simulated quantiles of the standardised mean are far from those of the normal curve.
- [ ] The mean is undefined. :: That is the Cauchy case. The lognormal mean is $e^{s^2/2}$ and the variance is finite too, so the mean exists and the theorem applies.
:::

## Confidence intervals {#coverage wed}

Your report gives the mean daily total of the bridge in 2019 as a single number. The reader's next question is: plus or minus how much? An answer without a range claims more than you know.

A **confidence interval** is that range: an interval calculated from the sample by a specified procedure. The interval is random, because the sample is. The quantity it aims at is a **parameter**, a fixed and usually unknown number that describes the population, here the population mean $\mu$. The **coverage probability** is the probability that the interval includes the parameter when you repeat the sampling procedure. A 95% confidence interval is like a net that catches the true value in about 95 of 100 replays. The comparison breaks at the moment you have data: the one net in your hands either caught the value or did not, and you cannot see which.

The usual net for a mean is the sample mean plus and minus about two estimated standard errors. The exact multiplier comes from the following fact. Write $N(\mu,\sigma^2)$ for the normal distribution with mean $\mu$ and variance $\sigma^2$, $\bar X$ for the sample mean, and $S$ for the sample standard deviation with denominator $n-1$. For $n\ge2$ independent draws from the same $N(\mu,\sigma^2)$ distribution with unknown $0<\sigma^2<\infty$, the statistic $(\bar X-\mu)/(S/\sqrt n)$ has a **Student t distribution** with $n-1$ degrees of freedom. This is a bell-shaped distribution, a little wider than the standard normal because $S$ is itself only an estimate. The number $n-1$, the degrees of freedom, says how much wider: as $n$ grows, the t distribution approaches the standard normal. The result uses the independence of the normal sample mean and sample variance, and the chi-square distribution of the scaled sample variance (the distribution of a sum of squared independent standard normal values). A statistic like this one, whose distribution does not depend on the unknown $\mu$ and $\sigma$, is called a **pivot**. Rearranging the probability statement gives the usual t interval.

$$
\bar X\pm t_{n-1,1-\alpha/2}S/\sqrt n.
$$

Here $1-\alpha$ is the coverage you ask for, so $\alpha=0.05$ for 95%. The multiplier $t_{n-1,1-\alpha/2}$ is the value that a t variable with $n-1$ degrees of freedom stays below with probability $1-\alpha/2$. Work one interval through with eight simulated measurements, whose true mean is 50.

```python run
rng_one = np.random.default_rng(2027)
one = rng_one.normal(50, 10, size=8).round(1)
m_one, s_one = one.mean(), one.std(ddof=1)
t_one = stats.t.ppf(.975, len(one)-1)
half = t_one*s_one/np.sqrt(len(one))
print("sample        ", one)
print(f"mean {m_one:.2f}   sd {s_one:.2f}   standard error {s_one/np.sqrt(len(one)):.2f}")
print(f"t value {t_one:.3f}   half-width {half:.2f}")
print(f"interval from {m_one-half:.2f} to {m_one+half:.2f}")
print("contains the true mean 50:", bool(m_one-half <= 50 <= m_one+half))
print(f"In words: the sample mean is {m_one:.1f}. A procedure that catches the")
print(f"true mean in 95% of all samples gives the range {m_one-half:.1f} to {m_one+half:.1f}.")
```

The half-width is the t value times the standard error. The t value is larger than the 1.96 of the normal curve, because eight values estimate $\sigma$ only roughly. The last two output lines read the result in words, and this is the sentence to write in a report. Notice what it does not say: it does not say that the true mean lies in this range with probability 95%. In a simulation you know the true mean and can see whether this net caught it. With real data you cannot.

The central probability of the t pivot is $1-\alpha$. A 95% procedure therefore covers the fixed population mean with probability .95 under that model. After observing a particular interval, the fixed mean is either in it or outside it. The frequentist calculation, the one that counts long-run frequencies over repeated samples, has not supplied a probability that the parameter lies in the realised interval, the one interval that you actually computed. Such a probability is called a posterior probability. It needs a different kind of model, described in [Probability and inference](inference.html#resampling).

:::widget w4-wall Repeated confidence intervals
The wall shows simulated t intervals against the true mean. Try New samples to change the seed, then Play to compare how many dashed intervals miss zero.
:::

```python run
def t_limits(x):
    n = x.shape[-1]
    m = x.mean(axis=-1)
    h = stats.t.ppf(.975,n-1)*x.std(axis=-1,ddof=1)/np.sqrt(n)
    return m-h, m+h

rng = np.random.default_rng(201)
lo, hi = t_limits(rng.normal(size=(12000,8)))
print("normal coverage", round(np.mean((lo<=0)&(hi>=0)),4))
```

`t_limits` does the same calculation for many samples at once. `axis=-1` means the last axis, here along each row, so `m` and `h` have one entry per sample. `(lo<=0)&(hi>=0)` is `True` when an interval contains the true mean 0. The mean of these `True` and `False` values is the fraction of the 12,000 intervals that cover.

The lab makes a wall like this one from your own simulation. Missing intervals are expected even when every interval is computed correctly. If the samples are independent, the count of missed intervals follows a binomial distribution, the distribution of the number of successes in a fixed number of independent trials, with success probability .05 and number of trials equal to the number of students. It is possible for everyone to cover the mean. It is also possible for several students to miss it. Neither alone establishes that the code is incorrect.

The assumptions matter. Replace normal observations with lognormal observations. Keep the same t formula and compare against the known mean `mu`, the lognormal mean $e^{s^2/2}$ computed in the previous section. Each output row gives $n$, the fraction of intervals that cover, the Monte Carlo standard error of that fraction, and the fraction of intervals that lie entirely below the true mean.

```python run
rng = np.random.default_rng(202)
for n in [8,30,100]:
    lo,hi = t_limits(rng.lognormal(0,1.5,size=(20000,n)))
    cover = np.mean((lo<=mu)&(hi>=mu))
    print(n, round(cover,3), round(np.sqrt(cover*(1-cover)/len(lo)),4),
          "below", round(np.mean(hi<mu),3))
```

The interval often misses on the low side. Samples that omit rare large observations can have both a small mean and a small estimated standard error. An interval centred at that mean may be too short to reach the truth. The large sample approximation improves as the sample size increases, but the finite sample error is substantial. The Monte Carlo error in the printed estimates is small compared with the gap between estimated and nominal coverage. The nominal coverage is the 95% that the formula promises.

:::exercise Independent check of coverage
For the normal model, calculate the central probability of the t pivot directly.
---solution---
```python run
critical = stats.t.ppf(.975,7)
print(round(stats.t.cdf(critical,7)-stats.t.cdf(-critical,7),6))
```
The critical value was chosen to leave equal probability in both tails. Subtracting the lower cumulative probability from the upper cumulative probability checks that probability directly. This evaluates the model's analytical probability independently of the simulation.
:::

:::quiz
What does nominal 95% coverage guarantee under the independent, identically distributed normal model with positive variance and sample size at least two?
- [ ] Exactly 95% of every finite collection of intervals cover. :: Each interval covers or misses by chance, so the number that cover in a collection of 100 is random. It is often 94 or 96 and not always 95.
- [x] Each interval procedure covers with probability .95 before sampling. :: Before the sample is drawn, the interval is random and catches the fixed mean with probability .95. This is a statement about the procedure over repeated samples.
- [ ] 95% of observations fall in each interval. :: The interval is built for the mean and becomes narrower as $n$ grows. A range that holds 95% of the single observations stays about four standard deviations wide, however large $n$ is.
- [ ] Every distribution gives the same coverage. :: The exact result needs normal observations. With lognormal observations the same formula covered far less often than 95% at $n=8$ in the run above.
:::

## Bootstrap uncertainty {#bootstrap wed}

For a mean there is a formula for the "plus or minus": the standard error $S/\sqrt n$. For a median, a ratio or a 90th percentile there is usually no simple formula. You still have to state a range, and you have one sample and cannot afford another.

The **bootstrap** does it by **resampling**: drawing new samples from your own sample. It replaces the unknown population distribution by the **empirical distribution**, which gives probability $1/n$ to each of your $n$ observations. A value appearing $k$ times has probability $k/n$. You draw a new sample of the original size with replacement and calculate the statistic again. It is like writing each observation on a card, drawing a card, noting its value, and putting it back before the next draw. The comparison also shows the limit of the method: the cards cannot show a value that your data never contained.

With replacement means that an observation can be selected repeatedly and others can be absent. This is essential. Sampling without replacement at the original sample size merely rearranges the observed values. A mean is unchanged by rearrangement, giving an estimated variance of zero.

Do it four times with a sample of five values.

```python run
x5 = np.array([2, 3, 4, 8, 15])
rng_b = np.random.default_rng(8)
print("original sample", x5, " mean", x5.mean())
for _ in range(4):
    pick = rng_b.integers(0, 5, size=5)
    print("positions", pick, " values", x5[pick], " mean", x5[pick].mean())
```

Each line after the first is one bootstrap sample. `rng_b.integers(0, 5, size=5)` draws five positions between 0 and 4, each time from all five, so a position can come up more than once. `x5[pick]` reads the values at those positions. In a resample some of the original values appear twice or more and others are absent, and so its mean lies above or below the original mean. How far the mean moves over many resamples is the bootstrap answer to the question "plus or minus how much?".

Three procedures in this chapter repeat something at random: the simulation of the Monday sections, the bootstrap, and the permutation test below. They answer different questions, and [a table](#permutation) in the section on permutation tests keeps them apart.

:::widget w4-bootstrap Resampling changes the weights
Draw a bootstrap sample from simulated observations. Compare the selected indices and the resulting mean with the original mean.
:::

The next block makes 6000 resamples at once. `idx` is a matrix of positions with 6000 rows and 5 columns, `x[idx]` is the matrix of resampled values, and `mean(1)` gives one mean per row. The first output line gives the 2.5% and 97.5% quantiles of the 6000 means. The second compares their standard deviation with a formula that is explained below.

```python run
rng = np.random.default_rng(303)
x = np.array([2,3,4,8,15])
idx = rng.integers(0,len(x),size=(6000,len(x)))
boot = x[idx].mean(1)
print(np.round(np.quantile(boot,[.025,.975]),2))
print(round(boot.std(),3), round(x.std(ddof=0)/np.sqrt(len(x)),3))
```

The **percentile interval** takes the lower and upper empirical quantiles of the bootstrap statistic as the two ends of the interval: the first output line is a 95% percentile interval for the mean of these five values. Its motivation is that the sampling distribution around the unknown population parameter is approximated by the resampling distribution around the observed estimate. The percentile procedure is a particular approximation, and its coverage depends on the statistic and population. A method is called **consistent** when its error goes to zero as the sample grows. Consistency of a bootstrap approximation needs conditions. For the ordinary independent sample mean with finite positive variance, the centred and scaled bootstrap distribution consistently approximates the corresponding normal limit. That statement concerns large samples, and five values are not a large sample.

For the mean, you can derive the exact conditional bootstrap variance given the data. Conditional on the data means that you treat your five values as fixed, so that only the drawing is random. Each bootstrap draw has the empirical population variance, with denominator equal to the original sample size (`ddof=0`). Conditional on the original sample, the bootstrap draws are independent. The variance of their mean is therefore that empirical variance divided by the sample size. The theoretical calculation in the output provides a check that the resampling code is doing what you intend.

A bootstrap cannot recover an unobserved tail. For a sample maximum, no resampled maximum ever exceeds the observed maximum. If the population is uniform on an interval with an unknown upper endpoint, so that every value in the interval is equally likely, a sample maximum is below that endpoint almost surely. A percentile bootstrap interval based on maxima cannot reach the true endpoint. Its coverage is zero in this continuous model. Very small samples can also give poor intervals even for a mean because their empirical distribution is a rough representation of the population.

:::exercise Check a failed bootstrap
Generate a uniform sample and calculate the largest bootstrap maximum.
---solution---
```python run
rng = np.random.default_rng(304)
u = rng.uniform(size=12)
bmax = u[rng.integers(0,len(u),size=(3000,len(u)))].max(1)
print(u.max(), bmax.max(), np.all(bmax<=u.max()))
```
The inequality is checked for all simulated maxima, rather than judging whether a histogram looks plausible. It is also a deterministic consequence of taking a maximum over entries selected from the original array. Every resampled value was already present in the original sample. The upper endpoint of the population is outside all these bootstrap maxima.
:::

:::quiz
Why sample with replacement?
- [ ] To increase the number of original observations. :: Resampling creates no new measurements. The original values stay the only source, and only their weights in the resample change.
- [ ] To guarantee every value appears. :: With replacement, some values appear twice and others not at all. This variation is the purpose of the method and not a fault.
- [x] To let the empirical weights vary across resamples. :: This generates new statistics even for a symmetric statistic such as the mean.
- [ ] To remove bias automatically. :: Drawing with replacement corrects nothing by itself. A bootstrap interval can be biased or cover too rarely, as the example of the maximum shows.
:::

### Daily bridge counts

You want an estimate of the mean daily total for a stable period. Choose a complete calendar year before looking at the means. Use the daily totals helper and retain only days with no missing hourly readings for this exercise. This illustrates the computation; it does not establish that the resulting days form an independent random sample from a stable population.

```python run
from src.bridge import load_hourly, load_weather, daily_totals
daily = daily_totals(load_hourly())
year = daily[daily.date.dt.year==2019].copy()
complete = year[year.hours_missing==0].copy()
print(len(year),len(complete))
x = complete.total.to_numpy()
rng = np.random.default_rng(305)
boot = x[rng.integers(0,len(x),size=(5000,len(x)))].mean(1)
print(round(x.mean(),1), np.round(np.quantile(boot,[.025,.975]),1))
```

The first output line counts the days of 2019 and those among them with no missing hour. The second gives the mean of the complete days and its 95% percentile interval. In words: if these days were independent draws from one stable population, a range made in this way would catch the population mean in about 95% of such samples.

The calculation treats the retained daily counts as equally likely independent draws from an empirical distribution. It is useful as a baseline. The actual daily totals are consecutive measurements of a bridge. Weekdays and weekends differ systematically. Holidays, weather patterns, and travel patterns can persist. A daily mean for the observed calendar period is already known from its records, except for missing measurements. To interpret an interval as uncertainty about a wider process, you must describe which future or hypothetical days you mean.

## Dependence changes uncertainty {#blocks opt}

Imagine that traffic is unusually high during a spell of good weather. Adjacent days may tend to be high together. An ordinary bootstrap samples each day separately, so it removes this temporal structure. It can estimate the wrong standard error.

To say how much, you need a measure of "high together". The **covariance** of two quantities is the expectation of the product of their distances from their means. It is positive when the two tend to be high together and zero when they are independent, and the covariance of a quantity with itself is its variance. For a time series, the **autocovariance** $\gamma(k)$ is the covariance between two values that lie $k$ days apart. The number $k$ is called the lag. For a weakly stationary process, expanding the variance of the mean yields

$$
\operatorname{Var}(\bar X)=\frac{1}{n}\left[\gamma(0)+2\sum_{k=1}^{n-1}(1-k/n)\gamma(k)\right].
$$

Weak stationarity means a constant mean and variance and covariance depending only on the time difference. There are $n-k$ pairs separated by lag $k$. That explains the weight. Positive autocovariance contributes extra uncertainty; negative autocovariance can reduce it. To infer the variance from a single observed sequence you also need assumptions about how sample quantities estimate process quantities.

A moving block bootstrap draws consecutive blocks of observations with replacement and joins them to form a new series of the original length. Dependence within a block is preserved. Dependence across the joins is lost. For appropriate stationary weakly dependent processes and regular statistics, block length can grow with sample size while remaining a vanishing fraction of the sample size, allowing a consistent approximation. Trends and seasonal structure require further modelling.

Here keep the original calendar intact by taking a period with no missing counts. Choose block lengths that span complete weeks and compare results. This use of a circular block bootstrap wraps the last observation back to the first. The join is artificial and is another assumption to inspect.

```python run
period = year[(year.date>="2019-04-01")&(year.date<"2019-12-01")]
assert (period.hours_missing==0).all()
z = period.total.to_numpy()
print(len(z),round(np.corrcoef(z[:-1],z[1:])[0,1],3))
rng = np.random.default_rng(306)
for length in [1,7,14,28]:
    starts = rng.integers(0,len(z),size=(4000,int(np.ceil(len(z)/length))))
    indices = (starts[:,:,None]+np.arange(length))%len(z)
    samples = z[indices.reshape(4000,-1)[:,:len(z)]]
    print(length,round(samples.mean(1).std(),1),
          np.round(np.quantile(samples.mean(1),[.025,.975]),1))
```

The first output line gives the number of days and the correlation between each day and the next: `z[:-1]` is every day but the last, and `z[1:]` is every day but the first. A **correlation** is a covariance divided by both standard deviations, so it lies between $-1$ and 1. Each further line gives a block length, the bootstrap standard error of the mean, and the percentile interval. Block length 1 is the ordinary bootstrap.

A difference between these intervals is evidence of sensitivity to the resampling recipe. It does not identify a uniquely correct interval. Blocks are a way to retain some dependence; the choice of block length trades off the amount of dependence retained against the number of effectively distinct blocks. A year with a strong changing mean may call for modelling seasonal variation first. For a study of a fixed calendar period, you might instead target a calendar-weighted mean and resample residual variation within a model.

:::quiz
What is preserved by a moving block bootstrap?
- [ ] Every relationship in the original time series. :: Where two sampled blocks are joined, the last day of one block meets an unrelated first day of the next. The dependence across those joins is lost.
- [x] The order within sampled blocks. :: Days inside one block stay in their original order, so a run of high days inside a block is still a run in the resample.
- [ ] The exact annual mean in every resample. :: Blocks are drawn at random with replacement, so each resample holds a different mixture of days and has a different mean. This change is what the method measures.
- [ ] The full set of original days. :: Drawing blocks with replacement repeats some days and leaves out others, as the ordinary bootstrap does with single observations.
:::

## Permutation tests {#permutation wed}

Suppose dry weekdays have higher recorded bridge totals than wet weekdays. Before you say that rain keeps cyclists away, ask whether a difference of this size could also arise if the labels "dry" and "wet" had nothing to do with the counts.

That statement, that nothing is going on, is called the **null hypothesis**. A test tries to refute it. A **permutation test** takes the null hypothesis literally: if the labels carry no information, any other assignment of the same labels to the same days was just as likely. So it deals the group labels again at random, many times, and counts how often luck alone produces a difference at least as large as the observed one. The differences from all these deals form the **reference distribution**. The picture of dealing cards breaks for days in a row: neighbouring days are related, so not every deal is equally likely. The second part of this section returns to this.

The condition that makes the dealing fair is **exchangeability**: under the null hypothesis, every allowed rearrangement of the labels gives a data set that was equally likely. Formally, the joint distribution is invariant under the allowed permutations. Random assignment can justify this under a sharp null hypothesis of no effect on any unit, which says that the treatment changes not a single value. Independent draws from a common distribution can also justify exchangeability. Equality of means alone does not guarantee exchangeability when distributions or variances differ.

Start with a tiny example, so you can list every possible allocation of the labels. Six cards carry the values 1, 2, 3, 6, 7 and 9. Group A holds the cards 1, 2 and 3, and group B holds 6, 7 and 9. The statistic is the absolute difference between the two group means. Use greater than or equal to, so that ties count as at least as extreme.

```python run
from itertools import combinations
v = np.array([1,2,3,6,7,9])
def difference(v, mask):
    return v[mask].mean()-v[~mask].mean()
mask = np.arange(len(v))<3
observed = abs(difference(v,mask))
null = []
for members in combinations(range(len(v)),3):
    m = np.isin(np.arange(len(v)),members)
    null.append(abs(difference(v,m)))
print(observed,len(null),np.mean(np.array(null)>=observed))
```

`combinations(range(6), 3)` lists every way to choose 3 of the 6 positions for group A. There are $\binom63=20$ ways. The output says that the observed absolute difference of the means is 5.33, that there are 20 deals, and that the fraction of deals with a difference at least as large is 0.1. Look at all 20 of them.

```python run
print("group A group B  A - B")
for members in combinations(range(len(v)), 3):
    deal = np.isin(np.arange(len(v)), members)
    gap = difference(v, deal)
    print(v[deal], v[~deal], f"{gap:6.2f}", " *" if abs(gap) >= observed else "")
```

Each line shows the three cards of group A, the three cards of group B, and the mean of A minus the mean of B. A star marks a deal whose difference is at least as extreme as the observed one. Only two deals have a star: the observed one, and its mirror image in which A holds the three largest cards. So the fraction is $2/20=0.1$. This fraction is the **p-value**: how often luck alone does at least as well as what you saw. It is not the probability that your claim is false. Notice also that the observed deal is the most extreme one possible, and still the p-value is 0.1. With six cards no result can give a smaller value.

Under exchangeability every allocation in this enumeration is equally probable conditional on the pooled values. The exact p-value is the fraction with a statistic at least as extreme as the observed one. The observed allocation is itself an element of the enumeration. Discreteness makes this test conservative at thresholds that cannot be attained exactly, unless you randomise the decision at a boundary. Discreteness means that the p-value can take only a few values, here multiples of $1/20$. Conservative means that the test rejects less often than its threshold allows.

For large data you cannot enumerate the allocations: the bridge comparison below has 119 dry and 142 wet days, and no computer can list all ways of dealing them. Draw independent random permutations uniformly, allowing repetitions. Let $B$ be the number of shuffles and $b$ the number of them whose statistic is at least as extreme as the observation, and use

$$
p_{MC}=\frac{1+b}{1+B}.
$$

The two ones have a plain reason. Under the null hypothesis the observed data set is one more deal of the same kind, so it is counted together with the $B$ shuffles. Of these $B+1$ data sets, $b+1$ are at least as extreme as the observed one, which includes the observed one itself. In technical words: the original and simulated allocations are exchangeable under the permutation null, so the rank argument using the original statistic gives a valid conservative randomised Monte Carlo test with ties counted inclusively. Using only $b/B$ can report zero and does not give this rank guarantee. The correction is for testing with randomly generated reference statistics; the exact enumeration already includes the observed arrangement.

### Three procedures that repeat

You have now met three procedures that repeat a random step thousands of times. They are easy to confuse, because the code looks similar. Ask of each one what changes, what stays fixed, and which question it answers.

| | Simulate new samples | Resample my sample (bootstrap) | Shuffle the labels (permutation test) |
|---|---|---|---|
| You start from | a rule that you wrote | one real sample | one real sample with two groups |
| What changes each time | every value: all are drawn fresh from the rule | which of my values are in the sample, and how often | which value carries which group label |
| What stays fixed | the rule and the sample size | the observed values to draw from, and the sample size | the values, and the size of each group |
| Question it answers | What happens in a world that follows my rule? Does my method work there? | Plus or minus how much: how far could my statistic move with another sample? | Could luck alone produce a difference between the groups as large as mine? |
| What you report | a probability, a coverage, a standard error in that world | a standard error or an interval | a p-value |
| What must hold | the rule resembles the real process | the sample resembles the population, and the observations are independent | the labels are exchangeable under the null hypothesis |
| In code | `rng.normal(size=(R, n))` | `x[rng.integers(0, n, size=(R, n))]` | `rng.permutation(labels)` |

With the six cards: a simulation would write six new numbers on the cards. The bootstrap would draw six cards with replacement, so that some numbers appear twice. The permutation test keeps all six numbers and only deals again which three belong to group A.

:::quiz
When is unrestricted label permutation justified?
- [ ] When the observed means differ. :: The difference in means is the observation that you want to judge. It cannot at the same time be the reason why shuffling is allowed.
- [ ] Whenever sample sizes match. :: Balanced groups may still have different distributions under a mean null.
- [ ] Whenever the p-value is small. :: First decide whether shuffling is justified, then compute the p-value. A small p-value from an unjustified shuffle means nothing.
- [x] When the joint distribution under the null is invariant to the permitted rearrangements. :: This is exchangeability: under the null hypothesis every dealing of the labels was equally likely, so the shuffled data sets are fair comparisons for the observed one.
:::

### A bridge comparison

Choose the complete weekdays from the same calendar year and join daily weather. Define dry days as days with zero measured precipitation. The statistic is dry mean minus wet mean. Keep the sign in the report and use an absolute statistic for the two-sided test. A two-sided test counts a large difference in either direction as evidence against the null hypothesis.

```python run
d = complete.merge(load_weather(),on="date",validate="one_to_one")
d = d[d.date.dt.day_of_week<5].copy()
y = d.total.to_numpy()
dry = d.precip_mm.eq(0).to_numpy()
obs = difference(y,dry)
print(dry.sum(),(~dry).sum(),round(obs,1))
rng = np.random.default_rng(401)
B = 4999
null = np.array([difference(y,rng.permutation(dry)) for _ in range(B)])
print(round((1+np.count_nonzero(abs(null)>=abs(obs)))/(B+1),4))
```

`merge` is the [join](week3.html#joins) of week 3, and `validate="one_to_one"` stops the program if a date matches more than once. `day_of_week<5` keeps Monday to Friday. `dry` is a vector of `True` and `False`, and `rng.permutation(dry)` deals these labels again. The first output line gives the number of dry weekdays, the number of wet weekdays, and the difference of their mean totals in crossings per day. The second line is the p-value. It equals $1/5000$, the smallest value that the formula can give with 4999 shuffles: not one shuffle produced a difference as large as the observed one.

This tests an idealised null in which dry labels are exchangeable across the selected weekdays. It is a strong assumption. Dry days are not spread evenly over the year, and traffic also changes with season, temperature, daylight and holidays. A difference in means can therefore reflect seasonal differences in both weather and traffic. This is **confounding**: a variable associated with both the proposed explanatory variable and the outcome can account for part of their association.

Within-month permutation restricts rearrangements to days in the same calendar month. It keeps the number of dry and wet days in every month fixed. The resulting null distribution can have a nonzero centre because monthly differences in traffic and label frequencies remain. For a conditional comparison, use a statistic that removes monthly means, for instance a weighted sum of within-month contrasts. Here use the same raw difference and compare its deviation from the conditional null expectation.

```python run
months = d.date.dt.month.to_numpy()
groups = [np.flatnonzero(months==m) for m in np.unique(months)]
expected = sum(y[g].mean()*dry[g].sum() for g in groups)
centre = expected/dry.sum()-(y.sum()-expected)/(~dry).sum()
rng = np.random.default_rng(402)
def stratified_mask():
    m = dry.copy()
    for g in groups:
        m[g] = rng.permutation(m[g])
    return m
null = np.array([difference(y,stratified_mask()) for _ in range(B)])
print(round(centre,1),round(null.mean(),1))
print(round((1+np.count_nonzero(abs(null-centre)>=abs(obs-centre)))/(B+1),4))
```

The first output line gives the centre twice: from the formula, and as the mean of the 4999 restricted shuffles. The two agree, which is a check of the code. The second line is the p-value of the restricted test.

The centre is calculated from the average count within each month and the fixed allocation counts. The observed contrast is compared with its departure from this centre using the same rule as every permutation. For validity you still need exchangeability within each month, jointly across the permitted shuffles. Consecutive weather events and traffic dependence can violate that condition. The restriction handles month-level confounding in the reference distribution but does not guarantee causal identification. It cannot make a dry day a random treatment. It also leaves variation within months, including temperature and holidays.

:::exercise Check the restricted permutation
Verify that the new mask preserves the dry count in each month.
---solution---
```python run
m = stratified_mask()
print(all(m[g].sum()==dry[g].sum() for g in groups))
```
The index sets partition the weekdays by month. Counting the Boolean mask in each set independently checks that the restricted shuffle did not transfer any dry label between months. Preserving this invariant is necessary for a correctly implemented restricted permutation. It does not prove the scientific exchangeability assumption.
:::

## P-values and selection {#multiple wed}

You compare twenty pairs of months, and one comparison looks remarkable. If you report only that one, the reader cannot know that nineteen others were tried. With twenty tries, one result that looks remarkable is what luck alone often gives.

A **p-value** measures how extreme a statistic is relative to a specified null reference distribution, using a rule chosen for measuring extremeness. In short: how often luck alone does at least this well. A test is **valid** if it keeps its promise about false alarms. Under a valid null test, the probability that its p-value is at most a threshold $a$ is at most $a$ for every $a$ between zero and one. For continuous exactly calibrated tests it is equal to $a$. The p-value is then **uniform** under the null hypothesis: equally likely to fall anywhere between 0 and 1.

A p-value does not supply the probability that the null hypothesis is true. That would require a model assigning probabilities to hypotheses and an updating rule. It does not measure effect size. With enough independent observations, a small difference can give strong evidence against equality. With few observations, a practically important difference can yield a large p-value. Failure to reject does not show that two populations are equal.

If you calculate many p-values and report only the smallest one, your selection rule matters. With independent exactly uniform null p-values, the probability that at least one is at most .05 among twenty tests is

$$
1-(1-.05)^{20}.
$$

```python run
rng = np.random.default_rng(501)
p = rng.uniform(size=(20000,20))
print(round(1-.95**20,4),round(np.mean((p<=.05).any(1)),4))
print(round(np.mean((p<=.05/20).any(1)),4))
```

`rng.uniform(size=(20000,20))` plays 20,000 studies, each with twenty p-values from true null hypotheses. `(p<=.05).any(1)` asks for each study whether at least one of its twenty p-values is at most .05. The first output line gives the formula and the simulated fraction of such studies. The second line uses the stricter threshold $.05/20$ for each test.

To **reject** a null hypothesis is to declare an effect, and a false rejection is a false alarm. The family-wise error rate (FWER) is the probability of at least one false rejection in the family of tests. Bonferroni uses threshold $\alpha/m$ for each of $m$ tests. The union bound, $P(A\text{ or }B)\le P(A)+P(B)$, shows that the probability of any false rejection is at most the sum of the probabilities for each true null. This is at most $\alpha$ if each true null p-value is valid. No independence assumption is required. The family must include the tests involved in the selection.

Benjamini-Hochberg (BH) targets the false discovery rate (FDR), the expectation of the fraction of rejected hypotheses that are true nulls, with the fraction defined as zero when there are no rejections. Sort p-values from smallest to largest. Find the largest rank $k$ for which $p_{(k)}\le kq/m$. Reject all hypotheses through that rank. If no such rank exists reject none. The condition that follows is technical. On a first reading, remember only that BH is proved for independent p-values and for some kinds of positive dependence, and not for every kind of dependence. Under mutually independent p-values, or positive regression dependence on the subset of true nulls (PRDS) in the full joint vector, BH controls FDR at most $q$ when each true null p-value is valid. PRDS is a condition on the full vector: increasing sets of joint p-values must have nondecreasing conditional probability as a true-null p-value increases (in the original PRDS formulation). Independence of the true-null p-values alone does not suffice. Arbitrary dependence needs additional justification or an adjusted procedure.

```python run
def bh(p,q=.05):
    order = np.argsort(p)
    passed = np.flatnonzero(p[order]<=q*np.arange(1,len(p)+1)/len(p))
    return order[:passed[-1]+1] if len(passed) else order[:0]
example = np.array([.02,.024,.03,.8])
thresholds = .05*np.arange(1,len(example)+1)/len(example)
print(thresholds)
print(example<=thresholds)
print(bh(example))
```

The first rank fails its threshold, but the next ranks pass. The procedure rejects through the largest passing rank, including the first hypothesis. Stopping at the first failure would miss all of these rejections. Python returns zero-based hypothesis indices.

When every null is true, FDR equals FWER because the false discovery fraction is one whenever there is any rejection. When some effects are real, the error criteria differ. A procedure controlling FDR may permit more discoveries because its target is an expected proportion instead of the chance of any mistake. It does not guarantee an upper bound on the false discovery fraction for each realised list.

:::quiz
What does Bonferroni need for its family-wise error bound?
- [x] Valid individual null p-values and the number of tests in the family. :: The union bound adds the error probabilities of the true nulls and needs no independence. You must count every test that took part in the selection.
- [ ] Independent observations across all experiments. :: Independence may justify individual tests, but the correction itself uses a bound.
- [ ] Every null must be true. :: The bound adds the error probabilities of those nulls that are true, however many there are. A false null cannot be falsely rejected, so it adds nothing.
- [ ] All p-values must be equal. :: Each hypothesis has its own data and its own p-value. The rule only compares each of them with $\alpha/m$.
:::

:::quiz
What does BH control under its independence conditions?
- [ ] The realised false discovery fraction in every sample. :: BH bounds the average of the false discovery fraction over many repetitions. In one list of rejections the fraction can be higher than $q$.
- [x] The expected false discovery fraction. :: This is the FDR: the expected fraction of the rejections that are true nulls, counted as zero when nothing is rejected.
- [ ] The probability that each rejected null is true. :: A probability for a single hypothesis needs a model that gives probabilities to hypotheses. BH makes a statement about the whole list on average.
- [ ] The average size of the estimated effects. :: BH works with p-values only. A tiny effect with much data and a large effect with little data can have the same p-value.
:::

## Power {#power opt}

You test for an effect with ten days of data and find nothing. That may mean that there is no effect, or that ten days could never have shown it. Before you collect data, you want to know which.

A test that never rejects a null hypothesis never makes a false rejection, but it cannot find an effect either. **Power** is the probability of rejection under a specified **alternative**, a world in which the effect exists with a stated size. It depends on the effect, sample size, variability, the test, and its threshold. There is no single power number for an unspecified alternative.

For independent normal observations with unit known variance, test a mean of zero with a two-sided standard normal test. Generate samples under a range of true means and calculate the rejection fraction. Because the sample mean is exactly normal, you can also compute the rejection probability analytically from the normal tails after shifting the mean.

```python run
rng = np.random.default_rng(601)
for n in [16,64]:
    for delta in [0,.25,.5]:
        z = rng.normal(delta,1,size=(12000,n)).mean(1)*np.sqrt(n)
        c = stats.norm.ppf(.975)
        exact = stats.norm.cdf(-c-delta*np.sqrt(n))+stats.norm.sf(c-delta*np.sqrt(n))
        print(n,delta,round(np.mean(abs(z)>=c),3),round(exact,3))
```

`stats.norm.ppf(.975)` is the value that a standard normal variable stays below with probability .975, about 1.96. Each output row gives the sample size, the true mean `delta`, the simulated rejection fraction and the exact probability.

A type I error is a false rejection. At zero effect the rejection probability is the type I error rate. For a specified nonzero effect it is power. A type II error is failure to reject under that alternative. Its probability is one minus power. If you use a more stringent threshold to account for multiple tests, the rejection region shrinks, so power for the same statistic and alternative cannot increase. You might collect more independent observations to recover power.

:::exercise Design an alternative
For this known variance model, compute exact power at a mean shift of one quarter with a larger sample.
---solution---
```python run
n=256
delta=.25
print(round(stats.norm.cdf(-c-delta*np.sqrt(n))+stats.norm.sf(c-delta*np.sqrt(n)),4))
```
Each sample mean has variance equal to the reciprocal of its sample size. Multiplying it by the square root of that size gives unit variance and a mean shifted away from zero. The standardised shift grows as the square root of sample size. This calculation assumes the variance and independence model stay fixed.
:::

:::quiz
What is power?
- [ ] The probability that the alternative is true. :: A power calculation assumes the alternative and asks how often the test rejects. It gives no probability to the alternative itself.
- [ ] The probability of rejection under the null. :: The rejection probability when the null is true is the type I error rate. Power is the same probability computed in a world with an effect.
- [x] The probability of rejection under a specified alternative. :: You must state the effect size, the sample size, the variability and the test. Change one of them and the power changes.
- [ ] The probability that an observed effect replicates exactly. :: A second study has its own random sample, so its estimate differs. Power is the probability of a rejection, not of the same estimate.
:::

## Distance concentration {#distance wed}

Suppose you want to predict tomorrow's traffic from the most similar day in the past. With three columns, such as weekday, temperature and rain, "the most similar day" is a clear idea. With hundreds of columns even the nearest day can be almost as far away as the farthest, and then it is a weak guide.

You do not need this section for the bootstrap or the permutation test. It stands here for two reasons. It is a fact that a simulation shows in five lines, and it prepares the optional page on [high-dimensional probability](highdim.html), where the number of columns is large.

The usual measure of similarity is the Euclidean distance $\sqrt{\sum_i(x_i-q_i)^2}$, the length of the difference vector. It is a natural choice when the coordinates are measured in comparable units, but its behaviour changes with the dimension $d$, the number of coordinates. Generate a query point at the centre of the unit cube, the set of points whose coordinates all lie between 0 and 1, and 1000 independent points with uniform coordinates in the cube. Measure the ratio of the farthest distance to the nearest distance in the same point cloud.

```python run
rng = np.random.default_rng(701)
for dim in [1,2,10,100,1000]:
    points = rng.uniform(size=(1000,dim))
    dist = np.linalg.norm(points-.5,axis=1)
    print(dim, f"{dist.min():.6g}", f"{dist.max():.6g}", f"{dist.max()/dist.min():.4f}")
```

:::widget w4-distance Distances in a cube
Increase dimension and watch the simulated distance distribution relative to its mean. Compare nearest and farthest relative distances.
:::

`np.linalg.norm(points-.5,axis=1)` is the length of each row of differences: one distance per point. Each output row gives the dimension, the nearest distance, the farthest distance and their ratio. In one dimension the farthest point is thousands of times as far away as the nearest. In 1000 dimensions the two distances are nearly equal. The ratio uses unrounded distances, so the displayed endpoints may give a slightly different quotient.

There is a mathematical reason for this phenomenon. For independent identically distributed coordinates, let $W_i=(X_i-q_i)^2$ be the squared coordinate displacement, with common positive mean $a$ and finite variance $b$. This holds for a centred query in the uniform cube. Squared distance is $T=\sum W_i$, with mean $da$ and variance $db$. Its relative standard deviation is $\sqrt b/(a\sqrt d)$. For uniform coordinates about the centre, integration over the symmetric displacement gives

$$
E[W]=2\int_0^{1/2}u^2du=1/12,\qquad E[W^2]=2\int_0^{1/2}u^4du=1/80.
$$

Thus $a=1/12$ and $b=1/80-1/144=1/180$. The distance itself is the square root. The law of large numbers gives $T/d\to a$ in probability, so $\sqrt T/\sqrt{da}\to 1$ in probability. If $a>0$ and $b>0$, the CLT and a first order Taylor expansion of the square root give $\sqrt{T/(da)}\approx 1+(T-da)/(2da)$. The derivative of the square root at one is one half, so the distance has fluctuations of relative scale $\sqrt b/(2a\sqrt d)$.

```python run
print(1/12,1/80-(1/12)**2)
rng = np.random.default_rng(702)
for dim in [10,100,1000]:
    t = ((rng.uniform(size=(3000,dim))-.5)**2).sum(1)
    print(dim,round(t.std()/t.mean()*np.sqrt(dim),3),
          round(np.sqrt(1/180)/(1/12),3))
```

For a fixed finite number of independent points, their normalised distances all approach one in probability by a union bound, so the farthest to nearest ratio approaches one in probability. This conclusion need not hold for point clouds whose size grows very rapidly with dimension. Relative spread also depends on the distribution and dependence of coordinates.

Distance concentration makes nearest neighbours harder to distinguish when many independent irrelevant features dominate the metric. Even a small change in feature scaling may change who is nearest. It does not establish that nearest neighbours are useless on every high-dimensional data set. If the data lie near a low-dimensional subspace, the meaningful variation may be concentrated in a few directions. For an isometric embedding of a low-dimensional cloud into a larger space, distances are exactly preserved. Small orthogonal noise can perturb those distances; many noisy directions can accumulate substantial squared displacement even when each individual direction has little noise.

:::exercise Check an exact low-dimensional embedding
Append constant coordinates to a point cloud and compare its distances to the origin.
---solution---
```python run
rng = np.random.default_rng(703)
a = rng.uniform(size=(200,2))
embedded = np.pad(a,((0,0),(0,998)))
print(np.allclose(np.linalg.norm(a,axis=1),np.linalg.norm(embedded,axis=1)))
```
Padding is an exact embedding: subtraction from the origin gives precisely the same original coordinate displacements together with zeros. Squaring and adding cannot change the sum. The added coordinates contribute zero to every squared distance.
:::

:::quiz
Why can distance concentration occur in the uniform cube?
- [ ] The absolute distance goes to zero. :: The typical distance grows like $\sqrt{d/12}$. What shrinks is the spread of the distances compared with that typical size.
- [ ] The coordinates become identical. :: The coordinates stay independent and different. The concentration comes from adding many of their squared displacements.
- [ ] Every pair is exactly equidistant. :: The distances still vary from point to point. Compared with their growing typical size the variation becomes small, but it does not become zero.
- [x] Squared displacements add, and their relative variation shrinks. :: The variance grows linearly while the squared expectation grows quadratically.
:::

## Common mistakes {#mistakes}

A simulation makes it easy to produce a large table of impressive numbers. Before using those numbers as evidence, inspect the model, the repeated experiment, and the statistic. A fixed seed reproduces an experiment. It does not give independent evidence for a result obtained by searching seeds. If you explore several seeds, report the exploration and retain the distribution of results. When estimating coverage, each new sample needs its own independent observations. When checking implementation equivalence, both algorithms should operate on exactly the same input. These two uses of randomness answer different questions.

Be especially careful with data from a time series. Dropping incomplete days creates gaps in time. Treating the remaining rows as consecutive days can silently change the meaning of a block. A plausible interval from a careless bootstrap may be narrower than an interval reflecting temporal dependence. Neither width alone establishes correctness. Check the target, calendar, dependence model, and sensitivity to block length.

When testing selected contrasts, record every test that was considered and the criterion used to select it. A corrected p-value for an incomplete family can be misleading. For observational data, document what makes exchangeability plausible and what could violate it. Statistical significance is evidence relative to a reference model; it cannot repair omitted variables or faulty sensors.

:::quiz
You run several seeds and keep the one with the smallest p-value. What should you report?
- [ ] Only the smallest value because it is reproducible. :: Anyone can reproduce the number with that seed, but it was chosen because it was small. A reader who does not know about the other seeds will take it for a typical run.
- [x] The search procedure and results, with a test accounting for selection if you want an error guarantee. :: The comparison world must contain the same search: several seeds, then the smallest value. Report all runs, or use a test that accounts for the choice.
- [ ] The largest value as a correction. :: Taking the largest value is not a correction with a known error rate. It replaces one arbitrary choice by another.
- [ ] The final seed without the other runs. :: This hides that other seeds were tried. The reader cannot tell a typical run from a selected one.
:::

:::predict Would repeating the same random seed in every simulation batch reduce the Monte Carlo error?
The batches would repeat the same pseudorandom sequence. The apparent number of experiments would increase while the effective number of independent experiments would stay fixed. You need a continuing generator or independently constructed streams.
:::

:::quiz
What does a small Monte Carlo error establish?
- [ ] The scientific assumptions are accurate. :: The estimate can be very precise even if the simulated distribution is a poor model of the real population.
- [x] The simulation estimate has little numerical sampling variation. :: This conclusion requires independent repetitions and concerns the probability in the specified model.
- [ ] The observed sample size is large. :: Simulation repetitions are artificial experiments and do not enlarge the original sample.
- [ ] The original hypothesis is true. :: The simulation evaluates consequences of a specified model and cannot establish its truth.
:::

:::quiz
Why compare a distance to the mean distance in each dimension?
- [ ] This makes all points coincide. :: Division by a common positive scale preserves every distance ratio.
- [ ] This makes distance independent of coordinate scaling. :: Dividing all distances by their mean does not help when one column is in metres and another in kilometres. Rescaling one column still changes which point is nearest.
- [ ] This proves that the distance is useful for prediction. :: A geometric calculation alone gives no information about the prediction target.
- [x] It allows comparison of relative spread across dimensions. :: Typical absolute distance grows with dimension, so using a relative scale reveals concentration.
:::

## Reference {#reference ref}

| Task | Calculation |
|---|---|
| Generate independent samples | `rng.normal(size=(reps,n))` |
| Estimate event probability | mean of indicators |
| Monte Carlo error | $\sqrt{\hat p(1-\hat p)/R}$ |
| Mean standard error, independent observations | sample standard deviation divided by square root of sample size |
| Exact normal mean interval, unknown variance | $\bar x\pm t_{n-1,1-\alpha/2}s/\sqrt n$ for iid normal observations, $n\ge2$ |
| Percentile bootstrap | empirical quantiles of resampled statistics |
| Monte Carlo permutation test | include the observed statistic in the rank calculation |
| Bonferroni | divide the family error threshold by the number of tests |
| BH | sort and compare with increasing rank thresholds |

## Key terms {#terms ref}

:::cards
- Population :: Distribution or collection of units about which you want to draw a conclusion.
- Sample :: Observations collected under a sampling mechanism.
- Parameter :: Fixed, usually unknown number that describes a population, such as its mean.
- Expectation :: Population mean of a random quantity; the average over infinitely many replays.
- Statistic :: Function of observed data.
- Sampling distribution :: Distribution of a statistic under repeated sampling.
- Standard deviation :: Square root of variance.
- Standard error :: Standard deviation of an estimator's sampling distribution.
- Monte Carlo error :: Random numerical error arising from finite simulation repetitions.
- Seed :: Input fixing the initial state of a pseudorandom generator.
- Vectorisation :: Expressing computations as array operations.
- Law of large numbers :: Convergence of sample averages under appropriate integrability and sampling assumptions.
- Central limit theorem :: Normal limit for appropriately standardised sums under suitable assumptions.
- Coverage :: Probability a confidence procedure includes the true parameter.
- Confidence interval :: Interval from a procedure that includes the fixed parameter with a stated probability over repeated samples.
- Bootstrap :: Resampling from an estimated data-generating distribution.
- Block bootstrap :: Resampling contiguous groups to retain local dependence.
- Exchangeability :: Joint distribution invariant under the permitted permutations.
- Null hypothesis :: The statement that nothing is going on, which a test tries to refute.
- Permutation test :: Test based on a null distribution obtained by permitted rearrangements.
- P-value :: Null probability of a statistic at least as extreme, using a specified ordering.
- FWER :: Probability of any false rejection in a family.
- FDR :: Expected false discovery fraction, defined as zero for no discoveries.
- Power :: Rejection probability under a specified alternative.
- Confounding :: Association of another variable with exposure and outcome that can account for their association.
- Distance concentration :: Shrinking relative variation in distances under appropriate high-dimensional models.
:::
