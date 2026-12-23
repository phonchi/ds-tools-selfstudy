# Probability and inference

You have a sample of bicycle counts and want to say something about an underlying population. What exactly is random, and what would happen if you collected the sample again? Read [Chance from zero](chance.html) and [week 4](week4.html) first: this page uses their words and adds the exact statements. It develops the language used in graduate statistics lectures. Each boxed definition is preceded by the same statement in plain words, and you can follow the page with the plain version alone. Work through the simulations before reading the proofs. Keep a sheet of paper beside your computer and derive each formula before inspecting the output. You will learn to distinguish an estimator from its realised value, measure sampling uncertainty, derive a likelihood, invert a test and update a prior. The bridge records give you a concrete population to sample from, while invented probability models let you check claims against known truth.

## Random variables and moments {#moments}

"The count at 08:00 tomorrow" is not a number yet. Still, you want to say what it will be on average and how far it tends to lie from that average. For this you need a mathematical object for a value that is not yet known.

A spreadsheet column is a list of observed values. A **random variable** describes a rule for obtaining a value before you know the outcome. For example, choose an observed hour uniformly from the bridge snapshot, so that every recorded hour is equally likely, and report its count. The probability law, another word for the distribution, is here a finite population law: the population is the finite list of recorded hours. It describes your sampling experiment exactly, even if the original traffic process has complicated dependence. If you want to forecast an actual hour tomorrow, you have changed the experiment and must justify a different law.

In plain words, a random variable is a number that depends on the outcome of an experiment, and its distribution says how probable each set of values is. The box says this in the language of measure theory. Read its symbols like this: $\Omega$ is the set of all possible outcomes, $\mathcal F$ is the collection of events that have a probability, and $P$ gives those probabilities. "Measurable" means that "$X$ falls in this interval" is such an event for every interval. The Borel sets are the sets that can be built from intervals, which includes every set you will meet here.

:::definition Random variable and distribution
On a probability space $(\Omega,\mathcal F,P)$, a real random variable is a measurable function $X:\Omega\to\mathbb R$. Its distribution is the probability measure $P_X(A)=P(X\in A)$ for Borel sets $A$. Its cumulative distribution function is $F_X(t)=P(X\le t)$.
:::

The **expectation** $EX$ is the population mean of the variable, its probability-weighted average. For a discrete variable it is $\sum_x xP(X=x)$, and for a variable with density $f$ it is $\int xf(x)dx$. In general it is the integral of the identity function against the distribution of $X$. The weights are probabilities, and their sum or integral is unity. A variable is called integrable when $E|X|$ is finite, and you need this absolute integrability for an ordinary finite expectation. Cancellation of divergent positive and negative integrals cannot define a mean.

**Variance** is $\operatorname{Var}(X)=E[(X-EX)^2]$, provided the second moment $EX^2$ is finite. It has squared units. Its square root, the standard deviation, has the same units as the variable. A variance of zero implies that the variable equals its mean almost surely. Almost surely means outside a set of probability zero.

Let us define a population by dropping missing counts and retaining all other hours. This population includes the long run of recorded zeros. We are studying recorded counts, so those observations belong to the definition. Changing the definition to exclude suspect readings changes the target.

```python run
import numpy as np
from scipy import stats
from src.bridge import load_hourly
rng = np.random.default_rng(2027)
d = load_hourly().dropna(subset=["total", "nb", "sb"])
x = d.total.to_numpy()
print(len(x), x.mean(), x.std())
print(np.round(np.mean(x*x)-x.mean()**2, 2))
```

The last calculation uses the identity $\operatorname{Var}(X)=EX^2-(EX)^2$. It follows by expanding the square and taking expectations term by term. This identity is useful algebraically, but subtracting large nearly equal numbers can lose precision on a computer. Centring first is often safer.

Two variables on the same probability space have a joint distribution, which says how probable each pair of values is. You need it as soon as you add or compare two columns. **Covariance** is $\operatorname{Cov}(X,Y)=E[(X-EX)(Y-EY)]$ for variables with finite second moments. Positive covariance means that deviations tend to have the same sign when weighted by their magnitude. Negative covariance means that opposing deviations dominate. Covariance is symmetric and bilinear, like a dot product. Correlation divides covariance by the product of the standard deviations, if both are positive. By Cauchy-Schwarz its absolute value is at most unity.

If variables are independent and integrable, $E(XY)=EX EY$, so independent square-integrable variables have zero covariance. The reverse implication fails. A symmetric random variable and its square can be uncorrelated even though knowing the variable completely determines its square.

```python run
a = np.array([-1., 0., 1.])
print(np.mean((a-a.mean())*(a*a-(a*a).mean())))
b = d[["nb","sb","total"]].to_numpy()
C = np.cov(b, rowvar=False, ddof=0)
print(np.round(C, 1))
print(C[0,0]+C[1,1]+2*C[0,1], C[2,2])
```

The covariance term is essential when adding the pathway columns. The expression on the last line is the variance of the sum, obtained from bilinearity. Each raw row satisfies the sum identity, so the two results must agree up to rounding. If you treat the columns as independent, your model of the total discards their shared variation. Weather, hour of day and other common influences can affect both columns. The covariance calculation alone cannot determine which influences caused the association.

:::quiz
You calculate the variance of total by adding the variances of nb and sb. The covariance is positive. What happens?
- [ ] The result is too large. :: Positive covariance adds a positive term to the actual variance of the sum.
- [x] The result is too small. :: Expansion of the centred sum gives an additional twice-covariance term that you omitted.
- [ ] The means must be wrong. :: Linearity of expectation applies even when the two pathways are dependent.
- [ ] The formula is valid because the counts are nonnegative. :: Nonnegativity imposes no condition that removes the covariance term.
:::

## Conditioning on information {#conditional}

The mean count over all hours says little about 08:00 on a Monday. Almost every useful question has the form: what do I expect, given what I already know?

When you hear a lecturer say "given X", ask what information has become available. For example, the distribution of a recorded count given the hour of day may differ greatly from its **marginal** distribution, the distribution before knowing the hour. The conditional mean depends on which hour you observe. It is itself a random variable when the hour is random.

In plain words, the conditional expectation $E[Y\mid X]$ is the prediction of $Y$ from $X$ alone that has the smallest mean squared error, when $EY^2$ is finite. For the hour of day it is the mean count within each hour. The box says the same for any kind of information. A sub-sigma-field $\mathcal G$ is a collection of events of which you know whether they happened, here "the hour is 8", "the hour is 9" and their combinations. A $\mathcal G$-measurable variable is one whose value is determined by that information. $1_A$ is the indicator of the event $A$, equal to 1 when $A$ happens and 0 otherwise. The identity says that the prediction $M$ and the variable $Y$ have the same average over every event that your information lets you recognise.

:::definition Conditional expectation
For integrable $Y$ and a sub-sigma-field $\mathcal G\subseteq\mathcal F$, $E[Y\mid\mathcal G]$ is an integrable $\mathcal G$-measurable variable $M$ with $E[Y1_A]=E[M1_A]$ for every $A\in\mathcal G$. It exists and is unique up to almost sure equality. We write $E[Y\mid X]$ for conditioning on $\sigma(X)$.
:::

In the finite partition case you can construct this variable by averaging within each cell of positive probability. Its value on a zero-probability cell is irrelevant. The integral identity says that replacing each value by its cell mean preserves the contribution from any union of cells. In a continuous model conditioning on a particular exact value often involves events of probability zero, so the elementary ratio of probabilities is insufficient. A conditional density, when available, supplies a version of the conditional law.

In the next block `m`, `v` and `n` are the mean, the variance and the number of records for each of the 24 hours, and `w` is the fraction of all records that fall in each hour. The first output line checks that the weighted mean of the hourly means is the overall mean. The second line splits the overall variance into two parts, which the theorem below explains.

```python run
g = d.groupby(d.timestamp.dt.hour).total
m, v, n = g.mean(), g.var(ddof=0), g.size()
w = n/n.sum()
print("mean", np.dot(w,m), x.mean())
print("within, between, total", np.dot(w,v),
      np.dot(w,(m-x.mean())**2), x.var())
```

:::widget inf-conditional Mixing conditional distributions
Change the probability of the high-mean group. Watch the component distributions and overall mean in this simulated discrete population.
:::

In plain words, the next theorem says two things. The overall mean is the weighted mean of the group means. The overall variance is the mean of the variances within the groups plus the variance of the group means. These are the two lines that the code above printed.

:::theorem Total expectation and total variance
If $Y$ is integrable, $E(E[Y\mid X])=EY$. If $EY^2<\infty$, then
$$\operatorname{Var}(Y)=E[\operatorname{Var}(Y\mid X)]+\operatorname{Var}(E[Y\mid X]).$$
Here the conditional variance is $E[(Y-E[Y\mid X])^2\mid X]$.
:::
:::proof
Take $A=\Omega$ in the defining identity to get total expectation. Write $M=E[Y\mid X]$ and $\mu=EY$. Expand $Y-\mu=(Y-M)+(M-\mu)$. The cross term has expectation zero because $E[Y-M\mid X]=0$ and $M-\mu$ is measurable with respect to $\sigma(X)$. Conditional Jensen, the inequality $(E[Y\mid X])^2\le E[Y^2\mid X]$, ensures $M$ is square integrable, which means that $EM^2$ is finite, so all products are integrable. Taking expectations gives the stated identity.
:::

The within-hour term is the mean of the conditional variances, weighted by the probabilities of the hours. The between-hour term is the variance of the conditional means. Unequal group sizes matter. Missing counts are removed from our population, so the group weights need to be computed from the retained records. If you assign all groups equal weight, you are instead defining a population that first chooses an hour uniformly, then chooses a record within that hour. The two experiments need not have the same expectations.

:::exercise Change the partition
Replace the hour partition by a weekend indicator. Compute the between-group fraction of the variance and check the identity.
---solution---
```python run
h = d.groupby(d.timestamp.dt.day_of_week >= 5).total
weights = h.size()/len(d)
between = np.dot(weights,(h.mean()-x.mean())**2)
within = np.dot(weights,h.var(ddof=0))
print("between fraction", round(between/x.var(),4))
print("identity", np.isclose(within+between,x.var()))
```
The numerator measures the variation in the prediction that uses only the weekend indicator. The denominator measures all variation in the recorded population. Their ratio describes how informative that partition is for squared-error prediction on this population. It cannot establish a causal effect of changing a working day to a weekend.
:::

:::quiz
A group has very few records but a high mean. You average group means with equal weights to estimate the overall recorded mean. Which repair is appropriate?
- [x] Weight by retained group sizes. :: Every retained record then contributes equally, matching the uniform record experiment.
- [ ] Weight by group variance. :: This changes the population weights and generally changes the target mean.
- [ ] Drop the smallest group. :: Removing observations defines yet another target population and requires justification.
- [ ] Average group standard deviations instead. :: Standard deviations measure spread and cannot recover the overall mean.
:::

## Estimators and sampling error {#estimators}

You want the long-run mean count per hour, and you have a sample of 40 hours. Your average is one of many that you could have obtained. Is the rule you used right on average, and how far off is a typical result?

A **parameter** is a feature of a probability law, such as its expectation. In frequentist inference, the kind that reasons about long-run frequencies over repeated samples, the law is fixed but unknown. An **estimator** is a rule that turns a sample into a number, formally a measurable function of the sample, so it has a sampling distribution. An **estimate** is the value obtained on the sample you actually observed. Write the estimator with a hat and remember that it would change if you repeated the experiment.

```python run
samples = rng.choice(x, size=(4000, 40), replace=True)
means = samples.mean(axis=1)
print("sample estimate", round(means[0],2))
print("sampling sd", round(means.std(),2))
print("theoretical se", round(x.std()/np.sqrt(samples.shape[1]),2))
```

`rng.choice(x, size=(4000, 40), replace=True)` draws 4000 samples of 40 recorded hours each, one sample per row, and `mean(axis=1)` gives one sample mean per row. Sampling with replacement from the fixed finite population gives independent identically distributed observations (iid). The [standard error](week4.html#sampling) is the standard deviation of an estimator under the sampling law. It is distinct from the standard deviation of the observations. Here dividing by the square root of sample size follows from the independence of the summands. For a real traffic time series the assumptions may fail. Correlations contribute extra covariance terms to the variance of the average.

In plain words, the bias says whether the estimator is right on average, and the mean squared error says how far off it typically is, squared. In the box, $E_\theta$ is the expectation when the true parameter is $\theta$, and square-integrable means that $E_\theta T^2$ is finite.

:::definition Bias and mean squared error
For a scalar target $\theta$ and a square-integrable estimator $T$, bias is $E_\theta T-\theta$. Mean squared error (MSE) is $E_\theta(T-\theta)^2$. Both expectations refer to repeated sampling under the specified law.
:::
In plain words, the theorem says that the mean squared error is the variance plus the squared bias: an estimator can be wrong because it moves a lot, or because it aims at the wrong place.

:::theorem MSE decomposition
$$E_\theta(T-\theta)^2=\operatorname{Var}_\theta(T)+(E_\theta T-\theta)^2.$$
:::
:::proof
Put $m=E_\theta T$. Then $T-\theta=(T-m)+(m-\theta)$. The expected cross term vanishes because $E_\theta(T-m)=0$. The remaining terms are the variance and squared bias.
:::

Unbiasedness alone is a weak design criterion. Suppose you have a noisy estimate of a mean near a known reference value. Pulling the estimate towards that reference introduces bias unless the reference equals the truth. But it may reduce mean squared error by reducing variance. The best amount depends on the unknown truth, so tuning using that truth in a real analysis would be invalid.

:::widget inf-shrink Bias and spread
Move the shrinkage control and inspect the sampling distribution of a simulated normal mean estimate. The target is fixed; the centre and width of the distribution change.
:::

```python run
for c in [0, .5, 1]:
    t = c*means+(1-c)*100
    print(c, np.round([t.mean()-x.mean(), t.var(),
                       np.mean((t-x.mean())**2)],2))
```

The printed bias is a Monte Carlo estimate of bias. It differs from the exact bias because we only simulate finitely many samples. Nevertheless the decomposition holds exactly for the empirical distribution of the simulated estimates. This gives a cheap check on your implementation. If your estimated squared bias plus estimated variance disagrees with your estimated MSE, first inspect your centring, denominator and target.

:::predict Should every unbiased estimator be preferred to a biased one?
No. The comparison depends on the loss. A constant estimator has no sampling variance at all but may be far from the target. Under squared error both bias and variance matter. A rule that helps near its reference value can be very poor far away from that value.
:::

An estimated standard error for the iid sample mean uses the sample standard deviation $S$, computed with denominator $n-1$, divided by $\sqrt n$. The denominator correction makes $S^2$ unbiased for the observation variance. It does not make $S$ unbiased for the observation standard deviation. Jensen's inequality, $E\,g(X)\le g(EX)$ for a concave function $g$, explains the difference because square root is concave.

:::exercise Check the denominator correction
For iid observations with finite variance, derive the expectation of the sum of squared residuals and check it in the simulated population.
---solution---
Expand $\sum_i(X_i-\bar X)^2=\sum_i(X_i-\mu)^2-n(\bar X-\mu)^2$. The first expectation is $n\sigma^2$, the last is $n\sigma^2/n=\sigma^2$. Subtracting gives $(n-1)\sigma^2$.
```python run
print(samples.var(axis=1,ddof=0).mean())
print(samples.var(axis=1,ddof=1).mean())
print(x.var())
```
The corrected average should be close to the population variance, subject to simulation error. The correction addresses loss of a degree of freedom from estimating the mean. It does not repair dependence or nonrepresentative sampling.
:::

:::quiz
Your iid sample size increases by a factor of four with the observation variance fixed. What happens to the standard error of its mean?
- [ ] It stays constant. :: This confuses the observation standard deviation with the spread of the sample mean.
- [ ] It becomes one quarter. :: The variance becomes one quarter but standard error is its square root.
- [x] It becomes one half. :: Independence makes variance inversely proportional to sample size, and taking the square root gives this factor.
- [ ] It becomes zero. :: A larger finite sample still has a nonzero sampling variance when the population variance is positive.
:::

## Limits and distributions {#limits}

"With enough data the estimate is right" is a promise about a limit. You have 40 or 400 observations, not infinitely many, and an estimator can be accurate in a large sample while very noisy on your current data. To express this distinction, probability uses several modes of convergence. Each specifies what it means for a sequence of random variables to approach a limit.

In plain words: almost surely means that the sequence of numbers you actually see converges, in every run except a set of runs with probability zero. In probability means that an error larger than any fixed tolerance becomes less and less likely. In $L^p$ means that the average size of the error goes to zero. In distribution means that the histogram approaches a limiting shape, which says nothing about single values. The paragraph after the box says which of these kinds implies which. In the box, $F_X$ is the cumulative distribution function, and a continuity point is a value $t$ at which $F_X$ has no jump.

:::definition Modes of convergence
$X_n\to X$ almost surely if $P(\lim_n X_n=X)=1$. Convergence in probability means $P(|X_n-X|>\epsilon)\to0$ for every $\epsilon>0$. Convergence in $L^p$, for $p\ge1$, means $E|X_n-X|^p\to0$ (with finite $p$-moments). Convergence in distribution means $F_{X_n}(t)\to F_X(t)$ at every continuity point of $F_X$.
:::

Almost sure convergence implies convergence in probability, by dominated convergence (a theorem that allows a limit and an expectation to be exchanged) applied to the indicator of the deviation event. Convergence in $L^p$ implies convergence in probability by Markov's inequality, $P(|Y|\ge a)\le E|Y|/a$. Convergence in probability implies convergence in distribution: sandwich the distribution function of $X_n$ between those of $X$ at $t-\epsilon$ and $t+\epsilon$, with an error bounded by the deviation probability, then let $\epsilon$ decrease to zero at a continuity point. These implications are generally irreversible. Distribution convergence to a constant does imply convergence in probability to that constant.

For an instructive example, take $U$ uniform on the unit interval and define $X_n=n1_{\{U<1/n\}}$. For almost every $U$, the indicator eventually vanishes. Yet $EX_n$ stays at unity. Hence almost sure convergence need not imply mean convergence. Rare large values can dominate expectation. If you simulate this example, a finite run may miss the rare events completely, which gives you another reason to inspect the analytic mechanism.

The next two theorems are the exact forms of two facts from [week 4](week4.html#sampling): the sample mean settles near the population mean, and its remaining error has a bell shape. In the statements, integrable means that $E|X_i|$ is finite, $\xrightarrow{d}$ means convergence in distribution, and $\to_p$ means convergence in probability.

:::theorem Laws of large numbers
For iid integrable $X_i$ with mean $\mu$, the sample mean converges to $\mu$ almost surely (strong law), hence in probability (weak law). With finite variance a direct weak-law proof is available.
:::
:::proof
Under finite variance, $E\bar X_n=\mu$ and $\operatorname{Var}(\bar X_n)=\sigma^2/n$ by independence. Chebyshev's inequality yields $P(|\bar X_n-\mu|>\epsilon)\le\sigma^2/(n\epsilon^2)$, tending to zero. This proves the finite-variance weak law. The strong law and the integrable case require additional arguments beyond this proof.
:::

An estimator sequence is consistent if it converges in probability to its target under each law in the model. Vanishing MSE implies consistency by Markov's inequality applied to squared error. Consistency alone need not imply vanishing MSE, as rare large errors may persist in expectation.

:::widget inf-clt From observations to averages
Change sample size and watch the standardised averages of simulated exponential observations. The reference curve is the standard normal density, and the population itself remains skewed.
:::

```python run
for n in [1, 8, 64]:
    z = (rng.exponential(size=(5000,n)).mean(axis=1)-1)*np.sqrt(n)
    print(n, np.round(np.quantile(z,[.025,.5,.975]),3))
```

:::theorem Central limit theorem (CLT)
If $X_i$ are iid with mean $\mu$ and finite positive variance $\sigma^2$, then
$$\frac{\sqrt n(\bar X_n-\mu)}{\sigma}\xrightarrow{d}N(0,1).$$
:::
:::proof Sketch via characteristic functions
Standardise an observation to $Z=(X-\mu)/\sigma$. Its characteristic function $\phi(t)=E e^{itZ}$, a Fourier transform that determines the distribution, has expansion $1-t^2/2+o(t^2)$ at zero by the finite second moment, where $o(t^2)$ stands for a term that is small compared with $t^2$. Independence makes the characteristic function of $n^{-1/2}\sum_i Z_i$ equal to $\phi(t/\sqrt n)^n$, which tends to $e^{-t^2/2}$. The continuity theorem for characteristic functions identifies the distributional limit as standard normal.
:::

The CLT describes a standardised statistic, whereas the law of large numbers describes the unscaled mean. Both statements can hold together because the spread of the raw mean shrinks. The normal approximation need not be good for a particular sample size, especially with very skewed or heavy-tailed observations. If the observations have infinite variance the stated CLT does not apply. If observations are dependent the characteristic function product argument fails. There are other limit theorems for dependent data, but each needs its own conditions.

Slutsky's theorem lets you replace a positive unknown scale in a distributional limit by a consistent estimator of that scale. Thus for iid observations with finite positive variance the standardised mean using $S$ also converges in distribution to standard normal. Define the statistic arbitrarily on $S=0$. Since $S^2\to_p\sigma^2>0$ by the law of large numbers applied to observations and their squares, the probability of this event tends to zero. This is how we turn a limit theorem into an approximate practical interval.

:::quiz
You sample one random recorded hour and repeat its count in every position of an array. What happens to the sample mean as the array grows?
- [ ] It converges to the population mean by the iid law. :: The repeated positions are perfectly dependent and violate the iid condition.
- [ ] Its variance decreases as the inverse array length. :: Every pair of positions has the same covariance as the observation variance.
- [ ] It becomes normally distributed. :: Repetition leaves its distribution identical to that of the original count.
- [x] It stays at the first random count. :: Averaging identical values changes nothing, so its variance stays unchanged.
:::

## Likelihood and information {#likelihood}

On 3 of 10 days it rained. Which probability of rain explains this best: 0.1, 0.3 or 0.5? Calculus gives the answer once you write down how probable the observation is under each candidate.

A **likelihood** starts with a model for how data are generated. Once you see the observations, regard their joint density, or for discrete data their probability mass (the probability of exactly these observations), as a function of the unknown parameter. In a Bernoulli model each observation records whether an event occurred. A success probability $p$ gives mass $p$ to success and $1-p$ to failure. Independent trials with observed sum $k$ have likelihood $p^k(1-p)^{n-k}$ for the ordered outcomes. For the rain example, $k=3$ and $n=10$:

```python run
for cand in [.1, .3, .5]:
    print(cand, round(cand**3*(1-cand)**7, 5))
```

Among the three candidates, the observed days are most probable under $p=0.3$, which is the observed fraction. The rest of this section shows that this is no accident.

This is not a probability distribution on $p$. You can multiply the likelihood by a positive constant independent of $p$ without changing the ordering of parameter values. A likelihood for continuous data is a density evaluated at the observations and need not lie below unity.

:::widget inf-likelihood Bernoulli log-likelihood
Change the observed number of successes and see how the log-likelihood curve and its maximiser move. The trials are simulated examples.
:::

In plain words, the maximum likelihood estimator is the parameter value under which the observed data were most probable.

:::definition Maximum likelihood estimator (MLE)
For joint density or mass $f_\theta(x)$, a maximum likelihood estimator is a measurable choice of parameter maximising $L(\theta;x)=f_\theta(x)$ over the parameter space, when such a maximum exists.
:::

The logarithm preserves order for positive values. It turns products into sums and helps avoid numerical underflow. For Bernoulli data the log-likelihood is $k\log p+(n-k)\log(1-p)$. Its derivative with respect to the parameter is called the **score**. Here it is $k/p-(n-k)/(1-p)$. If both outcomes occur, setting the score to zero gives $\hat p=k/n$ and the second derivative is strictly negative. When all outcomes agree the maximum is at a boundary of the closed parameter interval. On the open interval no maximiser exists in that case.

```python run
sample = rng.choice(x, size=80, replace=True)
success = sample > x.mean()
k, n = success.sum(), len(success)
pgrid = np.linspace(.001,.999,999)
logL = k*np.log(pgrid)+(n-k)*np.log1p(-pgrid)
print("successes, trials",k,n)
print("grid, exact",pgrid[logL.argmax()],k/n)
```

Here a success is a count exceeding a fixed known reference, the recorded population mean. If you estimate the reference from the same sample, the indicators become dependent and the Bernoulli likelihood above no longer describes their joint law. The model depends on your entire data collection rule, including how thresholds were chosen.

How sure can you be of the maximiser? In plain words, the Fisher information measures how sharply the log-likelihood is curved at its top. A sharp peak leaves little room for the parameter, and a flat one leaves much. In the box, the support of a density is the set of values where it is positive, and the regularity conditions are smoothness conditions that allow derivative and integral to be exchanged.

:::definition Fisher information
For a differentiable scalar density model, the Fisher information per observation is $I(\theta)=E_\theta[(\partial_\theta\log f_\theta(X))^2]$, when finite. Under regularity conditions allowing differentiation under the integral with common support, the score has mean zero and $I(\theta)=-E_\theta[\partial_\theta^2\log f_\theta(X)]$.
:::

For Bernoulli data the score is $(X-p)/(p(1-p))$, so the information is $1/(p(1-p))$ for interior $p$. Independent observations add information because the score contributions are independent and centred. Large information means the log-likelihood changes rapidly under small perturbations of the parameter in that parametrisation. It depends on the parameter units.

In plain words, the next theorem says that in a well-behaved model with many observations the maximum likelihood estimator is approximately normal around the true value, with standard error $1/\sqrt{nI(\theta_0)}$. The list of assumptions says what well-behaved means. Identifiable means that different parameter values give different distributions, and interior means that the true value does not lie on the edge of the parameter space.

:::theorem Regular MLE asymptotic normality
In a regular iid scalar model at an identifiable interior true parameter $\theta_0$, assume a consistent MLE, smooth log-density near the truth with common support, zero mean score and finite positive information, and a uniform local law of large numbers for the second derivative with continuous expectation at the truth. Assume the information identity holds and the MLE satisfies the score equation with probability tending to unity. Then
$$\sqrt n(\hat\theta-\theta_0)\xrightarrow{d}N(0,I(\theta_0)^{-1}).$$
:::
:::proof
Write $\ell_n$ for the total log-likelihood. Taylor expansion gives $$0=\ell_n\prime(\theta_0)+\ell_n\prime\prime(\tilde\theta_n)(\hat\theta-\theta_0).$$ Hence $$\sqrt n(\hat\theta-\theta_0)=-\frac{\ell_n\prime(\theta_0)/\sqrt n}{\ell_n\prime\prime(\tilde\theta_n)/n}.$$ Consistency puts the intermediate point $\tilde\theta_n$ near the truth, and positive information makes the limiting denominator nonzero. The scaled score tends to a normal law with variance $I(\theta_0)$ by the iid CLT. Consistency and the local uniform law make the scaled second derivative converge in probability to $-I(\theta_0)$. Solving the expansion and applying Slutsky gives the result.
:::

The assumptions are substantive. A uniform distribution on $[0,\theta]$ has support depending on $\theta$, and its MLE is the sample maximum. For iid observations and $\theta>0$, the maximum $M_n$ satisfies $P_\theta(M_n\le x)=(x/\theta)^n$ for $0\le x\le\theta$. Thus for fixed $t\ge0$ and $n>t$, $$P_\theta(n(\theta-M_n)/\theta>t)=(1-t/n)^n\to e^{-t}.$$ The scaled error has a unit-rate exponential limit at the $n$ rate. The regular score argument fails. A large data set alone does not establish regularity.

:::exercise Information for a normal location
Assume a normal observation with unknown mean and known positive variance. Find the score, information and approximate MLE standard error. Compare with a direct sampling calculation.
---solution---
The log-density up to terms independent of $\mu$ is $-(x-\mu)^2/(2\sigma^2)$. Its derivative is $(x-\mu)/\sigma^2$, with second moment $1/\sigma^2$. The joint score vanishes at the sample mean. Here the MLE standard error $\sigma/\sqrt n$ is exact because of normal closure under independent sums.
```python run
z = rng.normal(10,3,size=(5000,25)).mean(axis=1)
print(z.std(),3/np.sqrt(25))
```
The simulation estimates the repeated-sampling spread. Independence and normality of these observations make the distribution of the mean exactly normal for every positive sample size.
:::

:::quiz
All observed Bernoulli trials are successes. Your optimiser restricts the parameter to the open unit interval. What is wrong with reporting an interior MLE?
- [ ] The likelihood is constant. :: With successes only, the likelihood increases strictly with the success probability.
- [x] The supremum occurs at a missing boundary. :: There is no attained maximum in this open parameter space, even if a numerical optimiser returns a nearby value.
- [ ] The log transformation changes the location of the maximum. :: The logarithm is strictly increasing wherever the likelihood is positive.
- [ ] The estimate must equal the prior mean. :: A prior belongs to a Bayesian analysis; it is absent from maximum likelihood.
:::

## Intervals and tests {#tests}

A reader of your report asks two questions: plus or minus how much, and could this be chance? [Week 4](week4.html#coverage) answered both by simulation. This section gives the exact statements behind the two answers and the conditions under which they hold.

A **confidence interval** is a random set constructed by a procedure. Its coverage probability is the probability that the set includes the fixed parameter when the entire sampling experiment is repeated. A nominal level states the desired coverage, not a guarantee that an approximation reaches it. The simulation in [week 4](week4.html#coverage) lets you inspect coverage directly.

Let $X_1,\ldots,X_n$ be iid $N(\mu,\sigma^2)$ with $0<\sigma^2<\infty$. When $\sigma$ is known, an exact confidence interval for $\mu$ is $\bar X\pm z_{1-\alpha/2}\sigma/\sqrt n$, where $z_q$ is the standard normal quantile, the value that a standard normal variable stays below with probability $q$. The event that the interval contains $\mu$ is equivalent to the standardised mean lying between the corresponding negative and positive quantiles. The standard normal law gives coverage $1-\alpha$ exactly.

```python run
alpha = .05
q = stats.norm.ppf(1-alpha/2)
print("normal critical value",q)
print("coverage", np.mean(np.abs(z-10)<=q*3/5))
```

If the scale is unknown and estimated from the same iid normal sample, the [Student t pivot](week4.html#coverage) with $n-1$ degrees of freedom gives an exact interval for the mean when $n>1$. With nonnormal iid data of finite positive variance it is generally approximate. If the sample was selected after screening outcomes, or the observations overlap in time, even a very carefully computed standard error may describe the wrong sampling law.

In plain words, a test is a rule that looks at the data and either raises an alarm against the null hypothesis or does not. Its power says how often it raises the alarm in each possible world, and its size is the largest false alarm rate over all worlds in which the null hypothesis is true. In the box, the supremum is the least upper bound, the maximum if one exists.

:::definition Tests
A test is a decision rule that rejects or retains a null hypothesis $H_0$. The power function is the probability of rejection at each parameter value. The size is the supremum of that probability over the null parameter set. A level-$\alpha$ test has size at most $\alpha$.
:::

A simple null specifies a single probability law. A composite null specifies a set of laws. A significance level limits the false rejection probability under each null law. A false rejection is called a type I error. A failure to reject under an alternative is called a type II error. Its probability at a particular alternative is one minus the power there. The distinction matters: a weak test may retain a false null very often.

A p-value measures how far a statistic falls into a rejection tail of its null distribution. For a simple null, if large values of $T$ indicate departure and $F_0$ is its continuous null CDF (cumulative distribution function, $F_0(t)=P(T\le t)$ under the null), the p-value is $1-F_0(T)$. Two-sided tests need a statistic that captures departures on both sides, for example the absolute normal pivot. If the statistic has atoms, single values with positive probability, using the inclusive upper tail generally gives a conservative p-value.

In plain words, the next theorem says that when the null hypothesis is true, a p-value from a continuous statistic is equally likely to fall anywhere between 0 and 1. So it is below 0.05 in exactly 5% of the samples.

:::theorem Uniform p-values
If the simple null is true and $T$ has a continuous CDF $F_0$, then $P=1-F_0(T)$ is uniform on the unit interval.
:::
:::proof
For $0<u<1$, continuity and the limits of a CDF give a threshold with $F_0(t)=u$. Any flat part at this level carries zero probability. Thus $P_0(F_0(T)\le u)=u$. Consequently $F_0(T)$ is uniform, and subtracting it from unity preserves that law. Rejecting for p-values at most $\alpha$ has rejection probability $\alpha$.
:::

```python run
null_z = rng.normal(size=10000)
pvals = 2*stats.norm.sf(abs(null_z))
print("null rejection fraction",np.mean(pvals<=alpha))
for shift in [0,1,2,3]:
    print(shift, np.mean(abs(null_z+shift)>q))
```

The same normal noise is shifted to represent alternative means in standard error units. The rejection proportion estimates power at each shift. Using common random numbers makes comparisons easier but introduces correlation between the simulated proportions. The p-value computed on one sample does not reveal the probability that the null is true. That probability would require a probability model for the hypotheses themselves.

:::quiz
A valid test returns a p-value below its prespecified significance level. Which interpretation follows?
- [ ] The null has that probability of being true. :: The calculation conditions on the null law and never assigns probability to the null itself.
- [ ] The effect is large enough to matter in practice. :: Statistical significance depends on sampling precision and can occur for a tiny effect.
- [x] The observed statistic enters the specified rejection region. :: The decision rule rejects and its false rejection rate is controlled under its null assumptions.
- [ ] A repeat experiment must reject too. :: Power is a probability, and another sample can fall outside the rejection region.
:::

The duality between tests and confidence sets follows from rearranging events. For each point null $H_0:\theta=\theta_0$, define a level-$\alpha$ test. Collect all values $\theta_0$ whose null is retained. The resulting set contains the true parameter exactly when the test at that parameter retains it. Therefore the set has coverage at least $1-\alpha$. For a normal mean with known variance, the ordinary two-sided test and symmetric interval are related in this way. A one-sided test instead inverts to a one-sided set.

:::exercise Invert a normal test
Use the first simulated normal mean above as an estimate, with known standard error. Test the true mean and check whether the inverted interval gives the same decision.
---solution---
```python run
estimate = z[0]
se = 3/5
pvalue = 2*stats.norm.sf(abs((estimate-10)/se))
lo, hi = estimate-q*se, estimate+q*se
print("estimate, interval, p", np.round([estimate,lo,hi,pvalue],4))
print((lo<=10<=hi), pvalue>=alpha)
```
The equivalence follows by dividing the interval inequalities by the positive standard error. At a boundary choose consistent weak or strict inequalities; in a continuous model equality has probability zero. A disagreement away from that boundary means that the tests or intervals use different assumptions or critical values.
:::

:::quiz
You try many null hypotheses using the same data and report only the smallest p-value. Can you interpret it as the p-value of a prespecified single test?
- [x] No, selection changes the null distribution. :: Even independent uniform p-values have a minimum that favours small values; account for the family or confirm on fresh data.
- [ ] Yes, each test was computed correctly. :: Correct marginal calculations do not calibrate the data-dependent choice of which result is reported.
- [ ] Yes, provided the tests use the same significance level. :: A common threshold does not control the probability of any rejection across the family.
- [ ] Only if the sample mean is unbiased. :: Unbiased estimation does not control the distribution of the selected minimum p-value.
:::

## Resampling and posterior uncertainty {#resampling}

For a median or a ratio there is often no formula for the "plus or minus". The computer can produce one by drawing again and again from the data you have. This section says when that is justified. Then it turns to a different way of stating uncertainty: a probability distribution for the parameter itself.

The nonparametric [bootstrap](week4.html#bootstrap) replaces the unknown population law by the empirical distribution $\hat F_n$, which puts equal mass on each observed sample position. Conditional on the data, which means with the observed sample held fixed, draw iid resamples of size $n$ from that law and recompute the statistic. For a smooth statistic such as the mean this can approximate its sampling distribution. For example, under iid sampling and finite positive variance, the conditional distribution of $\sqrt n(\bar X^*-\bar X)$, where $\bar X^*$ is the mean of a resample, converges weakly (that is, in distribution) in probability to the same normal limit as $\sqrt n(\bar X-\mu)$. The centring is crucial. See [week 4](week4.html#bootstrap) for implementation and coverage experiments.

```python run
boot = rng.choice(sample,size=(4000,len(sample))).mean(axis=1)
print("bootstrap se",boot.std())
print("empirical law se",sample.std()/np.sqrt(len(sample)))
```

There are two sources of error. The empirical law differs from the population, and a finite number of bootstrap samples only approximates the conditional law. Increasing the number of bootstrap repetitions reduces Monte Carlo error; it does not supply new observations. Here the conditional variance of the bootstrap mean is known exactly from the empirical law, so simulation can be checked against it. For a maximum under a continuous bounded population law, the resampled maximum cannot exceed the observed maximum. This makes ordinary bootstrap inference for the endpoint problematic. For temporal clusters, resampling individual observations may destroy dependence. A block bootstrap is a different method with conditions concerning the dependence and block length.

:::predict If you increase the number of bootstrap repetitions indefinitely, will the estimated standard error necessarily reach the true population standard error?
It reaches the conditional bootstrap standard error for the observed sample, assuming the relevant moment exists. The sample is still finite. The correspondence with the true standard error needs a theorem about the statistic and the sampling law.
:::

A confidence interval never says "the parameter lies in this range with probability 95%", although that is the sentence most readers want. To say it, you must treat the parameter itself as random and state what you believed about it before you saw the data.

Bayesian inference does this. It starts from a **prior** probability distribution for an unknown parameter, written $\pi(\theta)$: your belief before the data. For data with likelihood $L(\theta;x)$, Bayes' rule gives a **posterior** density proportional to $L(\theta;x)\pi(\theta)$, when the normalising integral is positive and finite. The posterior is the belief after the data. The likelihood is the same data model as before, but the posterior is a probability distribution over parameters under the adopted prior.

Take a Bernoulli success probability $p$ for exceeding the fixed reference in our sampling experiment. A beta prior with positive shape parameters $a,b$ has density proportional to $p^{a-1}(1-p)^{b-1}$ on the open unit interval. Multiplying by the Bernoulli likelihood yields a beta posterior with parameters $a+k,b+n-k$. A beta distribution has mean $a/(a+b)$, so the update combines the prior mean and observed success fraction, with weights proportional to the prior shape sum and sample size.

```python run
a,b = 2,2
post = stats.beta(a+k,b+n-k)
print("posterior shapes",a+k,b+n-k)
print("posterior mean",post.mean())
print("equal-tail interval",post.ppf([.025,.975]))
```

A credible interval contains a specified posterior probability conditional on the observed data. Its interpretation holds within the chosen model and prior. A frequentist confidence procedure has repeated-sampling coverage for a fixed parameter. Both can be numerically similar, particularly in regular large samples, but their probability statements condition on different things. A prior concentrated far from the truth may make a posterior interval very misleading in a small sample.

:::exercise Prior sensitivity
Use the same successes and failures but change the prior to favour success strongly. Compare posterior means and intervals and explain what happened.
---solution---
```python run
for a,b in [(2,2),(40,2)]:
    posterior=stats.beta(a+k,b+n-k)
    print(a,b,np.round([posterior.mean(),*posterior.ppf([.025,.975])],4))
```
The updated shapes add observed successes and failures to the prior shapes. The larger prior shape sum contributes more to the posterior mean. Its influence is especially noticeable when comparable to the sample size. Neither calculation checks whether the Bernoulli sampling model describes tomorrow's traffic. That is a separate modelling question.
:::

:::quiz
You bootstrap a sample of adjacent traffic hours by drawing individual rows independently. What is the main assumption to examine?
- [ ] Whether the bootstrap random seed equals the original sampling seed. :: Seed equality does not restore the dependence structure of the observations.
- [ ] Whether every original row appears in every resample. :: Ordinary bootstrap samples repeat and omit rows as part of the procedure.
- [ ] Whether the bootstrap count is larger than the sample size. :: Repetitions reduce simulation noise without addressing the sample dependence.
- [x] Whether the resampling law preserves relevant dependence. :: Individual resampling treats rows as iid and can misrepresent the sampling variance of a time-series statistic.
:::

:::quiz
Your beta posterior interval has posterior probability .95. What does this claim require?
- [ ] Exact .95 coverage for all fixed success probabilities. :: Posterior probability alone gives no such uniform repeated-sampling coverage guarantee.
- [x] The specified prior and sampling likelihood. :: The probability is conditional on the data under those assumptions, which determine the posterior law.
- [ ] A normally distributed posterior. :: Beta quantiles give posterior intervals without requiring normality.
- [ ] A uniform prior in every analysis. :: Other proper beta priors also define valid posterior laws and can produce different intervals.
:::

## Practice: repair an interval {#workshop opt}

A script can print an interval, a p-value and a power that agree perfectly with each other and are all wrong, because they share one wrong standard error. Finding such an error is what this practice trains. Extra practice, about 45 minutes. Nothing is handed in.

The script below reports an interval, a test and a power calculation. It has three gaps.

```bash
uv run python labs/prep_inference.py
```

1. **Predict.** Is the starter's interval too wide or too narrow? Then run it. The interval and the test agree perfectly although the coverage is wrong. Explain why.
2. **Repair.** Derive the variance of the mean under independent normal sampling. Complete the standard error and the p-value. Watch the coverage, the rejection fraction and the agreement. Change the sample size and keep the correct formula.
3. **Power.** Correct the last gap and compare the simulated power with the exact value below.

Use the same normal model with a mean shift of .6 and a standard error of $3/\sqrt{25}$. Generate an independent batch of alternative samples. The rejection probability is $\Phi(-q-\Delta)+1-\Phi(q-\Delta)$ where $\Delta$ is the shift in standard error units and $q$ is the two-sided normal critical value.

```python run
alt_rng = np.random.default_rng(2028)
shift, sigma, n = .6, 3, 25
se = sigma/np.sqrt(n)
alt = alt_rng.normal(10+shift,sigma,size=(4000,n)).mean(axis=1)
power = np.mean(abs(alt-10)>q*se)
delta = shift/se
exact = stats.norm.cdf(-q-delta)+stats.norm.sf(q-delta)
print("power simulation, exact, Monte Carlo SE",
      power, exact, np.sqrt(exact*(1-exact)/len(alt)))
```

:::grad
Derive the two tails by writing the alternative pivot as a standard normal plus $\Delta$. Explain why the simulated rejection indicators are iid Bernoulli variables and why the displayed Monte Carlo standard error describes their average.
:::

## Common misreadings {#mistakes}

When you read a paper, identify the random quantities before reading the numerical results. A standard error formula often hides a sampling assumption that matters more than the algebra. If repeated observations come from the same person, location or time period, ask what an independent sampling unit would be. A confidence interval computed with the wrong unit can be very narrow and still miss the target systematically.

A failure to reject can mean that the null is plausible or that the data and test have little discriminatory power. To separate these possibilities, specify an alternative effect size and calculate power under that alternative. Report the estimate and its uncertainty alongside a p-value. The significance threshold is a decision convention, whereas practical importance depends on the question and the units.

An asymptotic theorem describes a sequence of experiments. Its conclusion need not be accurate for your present sample. Try a simulation at the actual sample size and under plausible departures from the model. For a confidence procedure, record how often the intervals contain the simulated truth and how wide they are. An interval can achieve high coverage simply by being extremely wide. For an estimator, record bias and sampling variance separately so that a small average error does not conceal large errors in individual repetitions.

Finally, distinguish a simulation under a chosen probability law from evidence that this law describes the world. Our bridge sampling experiment uses a known finite population and independent draws with replacement. Actual traffic observations are not generated by that experiment. The convenience of checking a formula against known truth is precisely why the artificial sampling rule is useful. You can then ask what changes when sampling is temporal, when the population shifts or when recorded zeros represent an outage.

:::quiz
For an iid sample of size $n\ge2$ from a population with finite positive variance, what happens if you use denominator $n$ instead of $n-1$ after estimating the sample mean?
- [x] It underestimates variance in expectation. :: Estimating the mean consumes a degree of freedom, so the expected residual sum of squares is smaller than the population-centred sum.
- [ ] It overestimates variance in expectation. :: Dividing the same residual sum by a larger denominator makes the estimate smaller.
- [ ] It always equals the population variance. :: Sample residuals vary across samples even when the denominator is corrected.
- [ ] It corrects for serial correlation. :: Neither denominator automatically incorporates covariances between observations.
:::

:::quiz
A uniform endpoint model is fitted by the sample maximum. Why question a regular MLE normal interval?
- [ ] Maximum likelihood cannot use continuous observations. :: Likelihood uses densities for continuous observations and is well defined here.
- [ ] The sample maximum is always unbiased. :: It tends to fall below the endpoint under this model, even though it is consistent.
- [ ] The sample size must be odd. :: Parity does not affect the support or the regularity of the likelihood.
- [x] The support changes with the parameter. :: The score differentiation argument assumes sufficient regularity, which fails when the endpoint determines the support.
:::

:::quiz
Two models give the same estimated mean but different standard errors. Which comparison is meaningful?
- [ ] Choose the smaller standard error automatically. :: A smaller estimated uncertainty can result from ignoring dependence and need not imply better estimation.
- [ ] Choose the larger standard error automatically. :: A larger number can also be wrong; its validity depends on the sampling assumptions.
- [x] Check how each sampling law was specified. :: The standard error describes repeated samples under a law, so compare the unit of sampling and covariance assumptions.
- [ ] Average the two errors. :: Averaging incompatible uncertainty calculations does not establish a valid sampling variance.
:::

## Key terms {#terms ref}

:::cards
- Random variable :: A measurable function from outcomes to real values.
- Distribution :: Probability law induced by a random variable.
- Expectation :: Integral of a variable with respect to its probability law.
- Variance :: Expected squared deviation from the mean.
- Covariance :: Expected product of centred variables.
- Conditional expectation :: Integrable measurable prediction preserving integrals over known events.
- Estimator :: A sample-dependent function estimating a parameter.
- Bias :: Expected estimate minus target.
- MSE :: Expected squared estimation error.
- Standard error :: Sampling standard deviation of an estimator.
- Consistency :: Convergence in probability to the target.
- CLT :: Distributional limit for appropriately standardised sums.
- Likelihood :: Joint data density or mass as a function of the parameter.
- Fisher information :: Expected squared score under regularity.
- Size :: Supremum of rejection probability over null laws.
- Power :: Rejection probability at a specified law.
- Confidence interval :: Random interval with a repeated-sampling coverage property.
- Credible interval :: Interval with specified posterior probability.
- Bootstrap :: Resampling from an estimated law to approximate a sampling distribution.
- Posterior :: Updated probability law for a parameter given data.
:::
