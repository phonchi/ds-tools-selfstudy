# Density estimation and clustering

You have observations but no labels. Can you estimate where future observations will occur? Can you recover groups that have a scientific meaning? This chapter introduces density estimation, centroid methods, mixture models and connectivity methods. You will derive their objectives and examine the consequences of changing their tuning parameters. Keep a Python session open as you read. The simulated examples have known generating mechanisms, so you can compare an estimate with the truth. At the end you will analyse daily profiles of the Fremont Bridge. Treat each proposed partition as a hypothesis about the representation of the data, and use resampling and calendar information to examine it.

## From counts to density {#histogram}

This page is optional theory; the seven weeks of the course do not need its proofs, and its words come from [Chance from zero](chance.html#distribution) and [Inference](inference.html#moments). The bridge gives you thousands of hourly counts, and you want to say which values are common and which are rare. A bar chart of raw counts cannot be compared between a year of data and a month of data, so you need a quantity that depends neither on how much data you have nor on how wide you draw the bars.

A histogram of observations is often the first picture you make. Suppose you want to compare two samples of different sizes. A bar showing the number of observations depends both on the sample size and on the width of the interval. Dividing by sample size gives relative frequency but still leaves the problem of width. If one interval is wide, it has more opportunity to collect observations. To compare the rate of probability per unit of measurement, divide by width as well.

Three terms in the box are explained here. A **density** is a curve whose area between $a$ and $b$ is the probability of a value there ([Chance from zero](chance.html#distribution)). Observations are **independent** when knowing one of them tells you nothing about the others ([Chance from zero](chance.html#independence)). The symbol $1\{\cdot\}$ is 1 when the statement inside is true and 0 otherwise, so the sum counts the observations that fall in the same bin as $x$.

:::definition Histogram estimator
Let $X_1,\ldots,X_n$ be independent observations from a common density $f$ on the real line. For a partition of the line into intervals of width $h>0$, let $B(x)$ denote the bin containing $x$. Define
$$\hat f_h(x)=\frac{1}{nh}\sum_{i=1}^n 1\{X_i\in B(x)\}.$$
Use half-open intervals to make the assignment unambiguous. The integral of this function is one, since each observation contributes area $1/n$.
:::

Here is a simulated distribution with two concentrations. The standard deviations describe the width of each concentration. The separation between the means describes how far apart the concentrations are. These are different properties; a good representation should allow you to see both.

```python run
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
rng = np.random.default_rng(2027)
component = rng.integers(0, 2, 300)
x = rng.normal(np.where(component == 0, 8, 17), 0.8)
for h in [0.5, 2, 5]:
    edges = np.arange(0, 25+h, h)
    counts, _ = np.histogram(x, edges)
    print(h, counts.max(), round(counts.sum()/len(x), 3))
```

The last column is the area when you use the density convention. Inspect the middle column. It is the largest raw bin count, which depends on how you divide the axis. A high count can mean that the bin is broad. It can also mean that the underlying density is high. Without the denominator you cannot distinguish those explanations.

:::widget dens-hist Bin width and bin origin
Change the width and origin of the bins for a simulated sample. Compare the bars with the generating density and notice how a peak can move when only the edges move.
:::

How good is this estimate? The next box answers with two numbers. $E$ is the expectation, the long-run average over many repeated samples, and $\operatorname{Var}$ is the variance, the expected squared distance from that average ([Inference](inference.html#moments)). $O(h)$ means at most a constant times $h$ when $h$ is small. Locally Lipschitz means that near $x$ the density changes by at most a constant $L$ times the distance moved. A Bernoulli variable takes only the values 1 and 0, here for "in the bin" and "not in the bin".

:::theorem Pointwise mean and variance
If $p=\int_{B(x)}f(t)\,dt$, then $E\hat f_h(x)=p/h$ and $\operatorname{Var}(\hat f_h(x))=p(1-p)/(nh^2)$. If $f$ is locally Lipschitz near $x$, the bias is $O(h)$. If $f$ is continuous at $x$, the variance is $O(1/(nh))$ as $h\to0$.
:::

:::proof
The count is a sum of independent Bernoulli variables with success probability $p$. Its mean is $np$ and its variance is $np(1-p)$. Divide by $nh$ for the mean and by its square for the variance. For the bias, subtract $f(x)$ inside the integral and apply $|f(t)-f(x)|\le L|t-x|\le Lh$. Continuity gives a local bound on $f$, so $p=O(h)$. Substitution gives the variance bound.
:::

The bias is the difference between the expected estimator and the target. You would need repeated independent samples to observe that expectation directly. The variance describes the spread of the estimator between those samples. In a narrow interval you have less bias from averaging the density over a region, but you also have fewer observations. At a bin centre a smooth density can have a smaller bias because positive and negative first-order terms cancel. At an arbitrary point that cancellation need not happen.

Consider the limiting process carefully. If you keep the width fixed and gather more data, the estimator at a point converges to the bin average. That average can differ from the value at the point even with unlimited observations. If you shrink the width too quickly, the bin can be empty most of the time. Consistency requires both a local region and enough observations in it. Under continuity at the point, $h\to0$ and $nh\to\infty$ suffice for mean squared consistency. This means that the expected squared error $E(\hat f_h(x)-f(x))^2$ tends to zero.

:::predict If you halve the width, must the height of the tallest bar increase?
No. Its numerator changes too, and the new edges may cut through the previous peak. Even if the edges are nested, the largest height cannot decrease in that special nested case with equal subdivisions, but moving the origin removes that guarantee.
:::

:::quiz
You divide counts by sample size in a histogram whose bins have unequal widths. You compare the resulting heights as estimates of density. What should you repair?
- [x] Divide each relative frequency by its own width. :: Probability is represented by area, and equal probabilities in unequal intervals require unequal heights.
- [ ] Divide by the largest count. :: This rescales the highest bar but does not make areas sum to one.
- [ ] Use the same height for every occupied bin. :: This throws away the information about how observations are distributed over the bins.
- [ ] Increase the sample size only. :: The incorrect denominator persists even if the counts are measured with negligible sampling error.
:::

## Kernel density estimation {#kde}

In a histogram a peak can move when only the bin edges move, as the widget above shows. If you must say at which hour the rush is, you want a picture that does not depend on where the bars start.

You can avoid the abrupt jumps at bin edges by spreading each observation into a smooth bump. This is a kernel density estimate (KDE). Imagine depositing a fixed amount of mass at each observation and then smoothing it over a neighbourhood. The total mass stays fixed as the neighbourhood changes.

:::definition Kernel estimator
A kernel $K$ here is a nonnegative, symmetric probability density on the real line. With bandwidth $h>0$, define
$$\hat f_h(x)=\frac1{nh}\sum_{i=1}^n K\left(\frac{x-X_i}{h}\right).$$
The factor $1/h$ preserves the integral of each scaled kernel. The bandwidth is in the units of the original variable, while the kernel argument is dimensionless.
:::

```python run fig
grid = np.linspace(0, 24, 400)
def kde(grid, sample, h):
    return norm.pdf((grid[:, None]-sample)/h).mean(axis=1)/h
fig, ax = plt.subplots(figsize=(8, 3.6))
for h in [0.2, 0.8, 4]:
    ax.plot(grid, kde(grid, x, h), label=f"h={h}")
ax.plot(grid, (norm.pdf(grid,8,.8)+norm.pdf(grid,17,.8))/2,
        "--", label="truth")
ax.legend()
ax.set(xlabel="simulated hour", ylabel="density")
```

The curves use exactly the same observations. The small bandwidth describes fine features of the empirical distribution, including fluctuations due to sampling. The large bandwidth spreads probability into the valley. Neither changing the bandwidth nor making the graph smoother changes the data. This is important when someone sends you a figure of a distribution with many apparent modes. A mode is a local maximum of density. Before interpreting a mode, ask whether it survives reasonable changes in the smoothing parameter.

:::widget dens-bandwidth Summing kernels
Move the bandwidth slider. The thin curves represent individual contributions to the density, and the thick curve is their sum. The area stays fixed as the bumps broaden.
:::

The theorem below says how far the smooth curve is from the true density, on average and from sample to sample. Some of its words: $o(h^2)$ stands for a term that becomes small compared with $h^2$ as $h\to0$, and the second moment $\mu_2$ measures how wide the kernel is. The expected value of the estimate is the density smoothed by the kernel, $\int K(u)f(x-hu)\,du$, and this smoothing operation is called a convolution. The proof uses dominated convergence, a theorem that allows a limit and an integral to be exchanged. Gaussian is another name for normal, so a Gaussian kernel is the density of a [normal curve](chance.html#normal).

:::theorem Interior bias and variance
Assume the observations are independent with common bounded density $f$, twice continuously differentiable near a fixed interior point $x$, with globally bounded second derivative. Assume $K$ is symmetric, integrates to one, has finite second moment $\mu_2=\int u^2K(u)\,du$ and finite $R(K)=\int K^2$. Then as $h\to0$,
$$E\hat f_h(x)-f(x)=\tfrac12 h^2\mu_2 f''(x)+o(h^2),$$
$$\operatorname{Var}(\hat f_h(x))=\frac{f(x)R(K)+o(1)}{nh}.$$
:::

:::proof
By substitution $u=(x-t)/h$, the mean is $\int K(u)f(x-hu)\,du$. Taylor expansion at $x$ gives a constant term, a linear term and a quadratic term. The constant integrates to $f(x)$. The linear term integrates to zero by symmetry. Divide the remaining difference by $h^2$. Taylor's theorem and the bounded second derivative give an integrable dominating function proportional to $u^2K(u)$, so dominated convergence gives the stated coefficient.

Write $Y=h^{-1}K((x-X)/h)$. Then $EY^2=h^{-1}\int K(u)^2f(x-hu)\,du$. Boundedness and continuity of $f$ allow dominated convergence. Thus $hEY^2\to f(x)R(K)$, and $h(EY)^2\to0$ since the mean is bounded. Independence gives $\operatorname{Var}(\hat f_h)=\operatorname{Var}(Y)/n$, which proves the result.
:::

The mean squared error, $E(\hat f_h(x)-f(x))^2$, equals squared bias plus variance, so the theorem gives both of its parts.

For fixed $x$ with positive density and nonzero second derivative, the leading mean squared error is $Ah^4+B/(nh)$ with $A=(\mu_2 f''(x)/2)^2$ and $B=f(x)R(K)$. Differentiate with respect to $h$, set the derivative equal to zero and obtain $4Ah^5=B/n$. Thus the optimal bandwidth for this leading approximation is proportional to $n^{-1/5}$ and the resulting error is of order $n^{-4/5}$. This is a statement about an asymptotic approximation under the stated conditions. At a point of zero curvature the leading bias term vanishes and this calculation alone cannot determine the optimal bandwidth.

An integrated version uses the integral of squared bias and the integral of variance. It requires control over the density and derivatives over the whole domain, for example a smooth density with square-integrable second derivative. The optimal constant depends on the unknown roughness of the density. That dependence is the reason bandwidth selection is a statistical problem even after you know the rate.

:::quiz
You double the sample size and keep the same bandwidth. Under the theorem, what happens to the leading bias and variance at a fixed interior point?
- [ ] Both halve. :: More observations reduce sampling variation, but the expected convolution has not changed.
- [x] Bias stays the same and variance halves. :: The expectation depends on the bandwidth and density, and the variance of an independent sample mean scales inversely with sample size.
- [ ] Bias halves and variance stays the same. :: This reverses the two effects of averaging independent observations.
- [ ] Both vanish immediately. :: The bandwidth remains positive and the sample mean still fluctuates.
:::

:::exercise Verify a leading-order scaling
For a standard normal target, use a Gaussian kernel. Compute the exact bias at the origin as a function of bandwidth and compare bias divided by squared bandwidth as you halve the bandwidth.
---solution---
The convolution of independent centred normals adds their variances. Hence the expected KDE at the origin is the normal density with standard deviation $\sqrt{1+h^2}$. The second derivative of the original density there is $-f(0)$.
```python run
for h in [.8,.4,.2,.1]:
    bias = norm.pdf(0, scale=np.sqrt(1+h*h))-norm.pdf(0)
    print(h, round(bias/h**2, 5))
print("limit", round(-norm.pdf(0)/2,5))
```
The ratios approach the predicted negative coefficient. This calculation isolates smoothing bias from sampling variation. It also explains why a peak tends to be lowered by smoothing when its curvature is negative.
:::

## Choosing and checking bandwidth {#bandwidth}

The last figure showed three bandwidths and three different pictures of the same 300 observations. Somebody has to choose one, and "the curve that looks best" is not a rule that another person can repeat. This section gives two rules and shows how each of them can fail.

Silverman's rule of thumb for a Gaussian kernel is $h=0.9\min(s,\mathrm{IQR}/1.34)n^{-1/5}$, where $s$ is the sample standard deviation and IQR is the interquartile range, the width of the interval that holds the middle half of the observations. It uses a scale estimate motivated by normal reference distributions. It was designed with data from a [normal curve](chance.html#normal) in mind, which has one peak. A bimodal distribution can have large overall spread even if each concentration is narrow. The overall spread then gives a poor estimate of the within-mode scale. Hour-of-day distributions often have this kind of structure because people travel at different times of day.

```python run
silver = .9*min(x.std(ddof=1),np.subtract(*np.percentile(x,[75,25]))/1.34)*len(x)**(-.2)
print("Silverman bandwidth", round(silver,3))
from scipy.special import logsumexp
D = x[:,None]-x
def cv_score(h):
    logk = norm.logpdf(D/h)-np.log(h)
    np.fill_diagonal(logk,-np.inf)
    return (logsumexp(logk,axis=1)-np.log(len(x)-1)).mean()
hs = np.geomspace(.15,4,30)
best = hs[np.argmax([cv_score(h) for h in hs])]
print("CV bandwidth", round(best,3))
```

The second rule in the code is cross-validation. It tests a fit on observations that were not used to make it. It is like an exam for which each part of the data takes a turn, although the turns are not independent ([week 5](week5.html#cv)).

Likelihood cross-validation (CV) scores each observation using the density built without that observation. Its score is the mean log density at the omitted points. The logarithm punishes assigning very low probability density to a held-out observation. Maximising the score tries to predict future observations from the same distribution. In expectation, the difference between the log score of the true density and that of a positive candidate density is the Kullback-Leibler divergence, when both integrals exist. This divergence is a number that is never negative, and it is zero when the two densities agree. This loss differs from integrated squared error, so the selected bandwidth need not minimise squared error.

Leaving the diagonal in the matrix is a subtle and serious mistake. Each observation would receive a bump centred exactly on itself. Its contribution to its own density tends to infinity as the bandwidth approaches zero for the Gaussian kernel. The training log likelihood, the sum of the log densities at the training points themselves, therefore rewards memorising the data. The held-out criterion removes this direct contribution. The use of log-sum-exp prevents many very small kernel values from underflowing before their logarithm is taken.

:::quiz
A student chooses the smallest bandwidth because it has the highest log likelihood evaluated on the training points. What comparison should you request?
- [ ] A finer grid of tiny bandwidths. :: The training criterion rewards the observation's own kernel, so a finer grid intensifies the defect.
- [ ] A larger font on the graph. :: Changing the graph cannot remove the self-contribution in the objective.
- [x] Held-out log density across candidate bandwidths. :: Removing held-out points from the fit tests prediction and removes the artificial reward for placing a spike on the observation.
- [ ] The largest observed value of the density. :: A single peak height measures neither prediction nor the quality of the overall distribution.
:::

### The boundary problem

The **support** of a variable is the set of values that it can take. Waiting times and counts, for example, cannot be negative, and a smooth curve drawn through such data may still put probability below zero.

A Gaussian kernel has mass on the entire real line. If the target variable is nonnegative, observations close to zero contribute mass to negative values. At a support boundary where the true density is continuous from the right and positive, the expected ordinary symmetric KDE at zero converges to half the right-hand density, assuming bounded density and a symmetric kernel. Substitute into the convolution and integrate only the half-line. The missing half of the kernel explains a bias that does not disappear with bandwidth.

```python run
u = rng.uniform(0,1,500)
h=.08
ordinary = kde(np.array([0.]),u,h)[0]
reflected = ordinary + kde(np.array([0.]),-u,h)[0]
print("truth, ordinary, reflected", np.round([1,ordinary,reflected],3))
```

Reflection places a copy of each observation on the other side of the boundary and counts its contribution within the support. For a single lower boundary at zero, the two contributions integrate to one over the positive half-line because the kernel is symmetric. Other boundaries need their own treatment. Reflection can reduce boundary bias but may impose an unsuitable shape, such as zero derivative at the boundary for a smooth symmetric kernel. For time of day the boundary is different again. Midnight is adjacent to the end of the preceding day, so a periodic kernel with mass wrapped around the clock is a natural choice for genuinely circular measurements. A KDE on continuous recorded event times also differs from a density fitted to integer hours, whose distribution is discrete.

:::exercise Test the self-contribution
Compute the mean training log score and leave-one-out score for the sample above at competing bandwidths, including a very small one. Explain the difference.
---solution---
```python run
for h in [.01,.2,1]:
    train = (logsumexp(norm.logpdf(D/h),axis=1)-np.log(h*len(x))).mean()
    print(h, round(train,3),round(cv_score(h),3))
```
The diagonal term is present only in the first score. At tiny bandwidths the estimate can give a high density to training observations while assigning extremely low density to nearby omitted observations. The gap represents a failure to generalise, even though the training optimisation is implemented correctly.
:::

### Increasing the dimension

So far each observation was one number. A day of the bridge is 24 hourly numbers, and the same kind of estimate needs far more data there. This subsection says how much more.

A multivariate product kernel spreads probability over a volume proportional to $h^d$. For a smooth density in fixed dimension $d$, with a symmetric second-order product kernel and a scalar bandwidth, the interior bias is typically of order $h^2$ and the variance of order $1/(nh^d)$. The assumptions for these orders are analogous to the one-dimensional case, with bounded continuous second partial derivatives and finite kernel second moments. Balancing squared bias and variance gives $h$ proportional to $n^{-1/(d+4)}$ and mean squared error of order $n^{-4/(d+4)}$ under nondegenerate leading coefficients. This is one form of the curse of dimensionality. As dimension increases, a small neighbourhood occupies a rapidly shrinking fraction of the space. You need more observations to obtain stable local averages. The formula is a fixed-dimension asymptotic calculation, not a guarantee when dimension grows with the sample size.

## Centroids and the k-means objective {#kmeans}

A year of the bridge is 365 daily curves, and nobody can look at all of them at once. You would like to replace them with a few typical curves and say which days belong to which. The method below always returns such groups, also when the data contain none, and this is the reason to learn exactly what it optimises.

When observations are vectors, you may want a compact summary by representative points. The k-means algorithm chooses centres to minimise squared Euclidean distances. It can be useful even when the data have no latent (hidden, never observed) categories, because it is a form of quantisation, or approximation by a finite set of representatives. The danger is interpreting the resulting groups as evidence of natural populations.

:::definition K-means objective
For vectors $x_i\in\mathbb R^d$, assignments $z_i\in\{1,\ldots,k\}$ and centres $c_j$, minimise $J(z,c)=\sum_i\|x_i-c_{z_i}\|^2$. Lloyd's algorithm alternates assigning each point to its nearest centre and updating each nonempty centre to the mean of its assigned points.
:::

:::widget dens-lloyd Lloyd's algorithm
Choose an initialisation and step through assignments and centre updates. Lines show the distances being penalised and the status reports the actual objective.
:::

:::theorem Descent of Lloyd steps
Each assignment step and each mean update weakly decreases the objective, provided empty centres are kept fixed or handled without increasing the current objective.
:::

:::proof
For fixed centres each summand is minimised independently by choosing the nearest centre. For a nonempty assigned set $S$, write its mean as $m$. Expanding the square gives
$$\sum_{i\in S}\|x_i-c\|^2=\sum_{i\in S}\|x_i-m\|^2+|S|\|m-c\|^2.$$
The cross term vanishes because the centred observations sum to zero. Hence replacing $c$ by $m$ minimises the objective for that assignment. Empty sets have zero contribution. Combining the two inequalities proves descent.
:::

Descent means that a sequence of objective values cannot increase. Since the objective is nonnegative, those values converge. It does not imply the solution is globally optimal. Different starting centres may lead to different stable assignments, and ties require a consistent convention. Repeated starts are useful because you can compare the final objective values. Even a global minimum would answer only the specified squared-distance question.

```python run
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits
threadpool_limits(1)
cloud = rng.uniform(0,1,(300,2))
fits = [KMeans(n_clusters=4,n_init=1,random_state=s).fit(cloud)
        for s in range(8)]
print("objectives",np.round([m.inertia_ for m in fits],2))
```

The observations were generated from a single uniform distribution on a square. All fits produce groups. Their existence is guaranteed by assignment to centres. Some solutions are better quantisers than others, but none of their colours was supplied by a generating class.

:::predict Will the sum of squared distances always fall when you increase the number of centres?
The globally minimal objective cannot increase because you can retain the old centres and add another. An approximate algorithm started afresh can return a worse solution. Even when the computed objectives fall, the fall itself does not establish a meaningful population structure.
:::

```python run fig
ks=range(1,9)
cost=[KMeans(n_clusters=k,n_init=10,random_state=2027).fit(cloud).inertia_ for k in ks]
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(list(ks),cost,"o-")
ax.set(xlabel="number of centres",ylabel="sum of squared distances")
```

The elbow heuristic looks for a change from steep decrease to shallow decrease. It has no universal rule for locating that transition. In this example the data have no separated components, yet the costs decrease rapidly at first because each additional representative covers a region formerly represented by a more distant point. You could use held-out quantisation error if compression is your goal. You could examine stability across samples if repeatability matters. You could also simulate a reference distribution with similar marginal spreads and compare its cost curve. Each check addresses a specific claim.

:::quiz
A colleague reports an elbow in the uniform square experiment and concludes that four populations exist. Which test addresses this reasoning?
- [ ] Increase the number of iterations until assignments stop. :: Convergence of the algorithm only confirms a stationary quantisation procedure.
- [ ] Sort the labels before plotting. :: Sorting changes the display but leaves the generating distribution uniform.
- [ ] Use the same colours in all plots. :: Consistent colours help reading but cannot establish distinct populations.
- [x] Compare the elbow with repeated samples from a uniform distribution. :: A similar elbow under the reference distribution would weaken the interpretation that distinct groups caused the elbow.
:::

:::exercise Units and geometry
Multiply the first coordinate of the uniform cloud by a large constant and refit k-means. Compare assignments using the adjusted Rand index, a measure of agreement between partitions that corrects for chance and ignores label numbering.
---solution---
```python run
from sklearn.metrics import adjusted_rand_score
a=KMeans(n_clusters=4,n_init=10,random_state=2027).fit_predict(cloud)
b=KMeans(n_clusters=4,n_init=10,random_state=2027).fit_predict(cloud*[10,1])
print("agreement",round(adjusted_rand_score(a,b),3))
```
The transformation increases the penalty for differences along the first coordinate. It changes the objective's meaning and can change the best partition. Standardising features is a modelling decision about their relative importance. It is appropriate when differences measured in units of feature spread are relevant, but can amplify irrelevant low-variance noise.
:::

## Mixtures and soft assignments {#mixtures}

K-means gives a day at the border between two groups a hard label, as if there were no doubt. Often you want to say "70% this group, 30% that group", and you want groups that may be wide or narrow. A mixture model gives both, at the price of assuming a shape for each group.

A centroid ignores differences in spread and shape between groups. A probabilistic mixture represents data as arising from an unobserved component. In a Gaussian mixture the component distributions are normal. Their covariance matrices describe direction and spread, while mixing weights describe probabilities of component membership. A covariance matrix holds the variance of each coordinate on its diagonal and the covariances of pairs of coordinates elsewhere ([Inference](inference.html#moments)). In the box, $\phi(x;\mu,\Sigma)$ is the normal density with mean $\mu$ and covariance $\Sigma$, and a conditional probability given the observation is the probability once you know the value $x_i$ ([Inference](inference.html#conditional)).

:::definition Gaussian mixture
A mixture density is $p(x)=\sum_{j=1}^k\pi_j\phi(x;\mu_j,\Sigma_j)$ with nonnegative weights summing to one and positive definite covariance matrices. The responsibility of component $j$ for observation $i$ is
$$r_{ij}=\frac{\pi_j\phi(x_i;\mu_j,\Sigma_j)}{\sum_l\pi_l\phi(x_i;\mu_l,\Sigma_l)}.$$
This is the conditional probability of the latent component given the observation under the fitted model.
:::

The expectation-maximisation (EM) algorithm alternates computing responsibilities and maximising a weighted complete-data log likelihood. The complete data are the observations together with their unobserved component labels ([Inference](inference.html#likelihood) explains likelihood). For unconstrained Gaussian components the updated weight is $\sum_i r_{ij}/n$, the mean is the weighted average, and the covariance is the weighted centred outer product divided by the sum of weights. These updates require positive effective component sizes and nonsingular weighted covariance matrices.

:::widget dens-em Responsibilities and weighted means
Step through a simulated Gaussian mixture with fixed common variance. Change the starting separation and inspect how the responsibilities and means evolve.
:::

Why does this alternation never make the fit worse? The theorem and its proof answer this. In them, "posterior" means after seeing the observation: the posterior responsibility vector is the $r_{ij}$ defined above.

:::theorem EM lower bound
For any probability vector $q_i$ on components with positive model joint densities, the observed log likelihood is at least
$$F(q,\theta)=\sum_{ij}q_{ij}\log\frac{p_\theta(x_i,j)}{q_{ij}},$$
where zero-weight terms are interpreted as zero. Equality holds when $q_i$ is the posterior responsibility vector.
:::

:::proof
For a single observation, subtract the displayed bound from $\log p_\theta(x_i)$. The difference is $\sum_j q_{ij}\log(q_{ij}/p_\theta(j\mid x_i))$, the divergence between the proposed and posterior probabilities. It is nonnegative by the inequality $\log t\le t-1$ applied on the positive support of $q_i$. It vanishes when the probability vectors coincide. Summing proves the claim.
:::

At the expectation step the bound touches the old likelihood. At the maximisation step increasing the bound ensures the new likelihood is at least the increased bound, which is at least the old likelihood. Increasing the expected complete-data log likelihood, with responsibilities fixed at their current posterior values, cannot decrease the observed log likelihood. The proof also applies to a partial maximisation that merely increases the bound.

```python run
from sklearn.mixture import GaussianMixture
mix=GaussianMixture(n_components=2,n_init=5,random_state=2027).fit(x[:,None])
print("means",np.round(mix.means_.ravel(),2))
from scipy.optimize import brentq
def difference(t):
    return mix.predict_proba([[t]])[0,0] - .5
equal = brentq(difference, *sorted(mix.means_.ravel()))
for t in [12.5, equal]:
    print("location", round(t,4), "responsibilities",
          np.round(mix.predict_proba([[t]])[0],3),
          "density", f"{np.exp(mix.score_samples([[t]])[0]):.3g}")
```

The probability in the valley depends on both fitted density values. A point can have almost equal responsibilities even when both component densities are very small. Membership certainty and overall plausibility are different quantities. Use the sum of weighted densities to assess plausibility under the mixture model. Also note that unrestricted Gaussian mixture likelihoods can become unbounded when one covariance shrinks towards zero at an observation while other components account for the remaining points. Regularisation or covariance constraints are needed to control this degeneracy.

:::quiz
A Gaussian mixture gives almost equal responsibilities to an observation far from both centres. What can you conclude?
- [x] Conditional membership is uncertain under this model. :: Responsibilities normalise the component likelihoods and may be balanced even when total density is tiny.
- [ ] The point is typical of the population. :: Typicality requires examining density or another calibrated measure of fit, not normalised membership alone.
- [ ] The model must have equally sized components. :: Equal posterior values at a point do not establish equal prior mixing weights.
- [ ] EM must be broken. :: Balanced posterior probabilities are a valid outcome when weighted component densities agree.
:::

## Connectivity and density levels {#connectivity}

Imagine points on two rings, one inside the other. Both rings have the same centre, where no point lies, so a method that describes each group by its centre cannot separate them. You then need methods that ask which points are joined by a chain of close neighbours, and you need to know which of their settings change the answer.

A set of points arranged along curved paths may have no useful centroid. Hierarchical clustering builds nested groups from distances between observations or groups. Agglomerative clustering starts with individual observations, merges the closest groups according to a linkage rule, and continues until all points belong to one group. Single linkage uses the minimum pairwise distance between groups, complete linkage the maximum, and average linkage the average. These different choices embody different geometric assumptions.

```python run fig
from scipy.cluster.hierarchy import linkage,dendrogram
angles=rng.uniform(0,np.pi,40)
arc=np.c_[np.cos(angles),np.sin(angles)]
fig,ax=plt.subplots(figsize=(8,3.6))
dendrogram(linkage(arc,method="single"),ax=ax,no_labels=True)
ax.set(ylabel="merge distance",xlabel="observations")
```

The dendrogram is a tree of merges. The height describes the chosen linkage distance when two groups merge. Horizontal spacing is a display convention, and rotating children of a merge does not change the hierarchy. Cutting the tree at a specified height gives a partition. Single linkage can connect a long curve through a chain of short steps. A few intermediate points can also link two otherwise separated regions. Complete linkage discourages such long chains, but may split long narrow structures.

The next definition is the population version of this idea: it describes groups of a density, not of a sample. In plain words, a set is connected when it is in one piece, and its connected components are its separate pieces.

:::definition Density cluster tree
For a continuous density $f$ and threshold $\lambda>0$, define the upper level set $L_\lambda=\{x:f(x)\ge\lambda\}$. Its connected components are density clusters at that level. As the threshold decreases, level sets expand. Their components form nested branches, called a cluster tree.
:::

An isolated local maximum can generate a component at a sufficiently high threshold if it is separated by a valley. Two peaks can become part of the same connected component below the valley height. In multiple dimensions a path between regions may avoid a low-density valley seen in a particular projection, so the cluster tree is a property of the entire density. Connected components need not be path-connected for arbitrary continuous densities. For the one-dimensional widget, connected components are intervals.

:::widget dens-levels From density peaks to connected components
Change the density threshold on a simulated mixture. The filled regions are the portions above the threshold, and the labels count their connected intervals.
:::

Density-based spatial clustering of applications with noise (DBSCAN) uses a related finite-sample idea. A point is a core point when its closed neighbourhood of radius $\epsilon$ contains at least the specified minimum number of observations, including itself. Core points connected by chains of core-neighbour links define the core groups. Non-core points within reach of a core point may be assigned as border points. Remaining points are noise. A border point touching multiple core groups can have an ambiguous assignment.

```python run
from sklearn.cluster import DBSCAN
for eps in [.05,.1,.2]:
    labels=DBSCAN(eps=eps,min_samples=5).fit_predict(cloud)
    print(eps,len(set(labels)-{-1}),sum(labels==-1))
```

This is the same uniform square as before. With a small radius many neighbourhoods contain few points. With larger radius, increasing numbers of core points connect. A finite sample may contain fluctuations in local density that lead to apparently separated groups. In addition, points near the boundary have fewer neighbours because part of their neighbourhood lies beyond the support. DBSCAN does not require a prespecified number of clusters, but its radius and minimum count play important roles in the statistical question it answers.

:::quiz
At a fixed threshold two connected components of a density level set merge when you lower the threshold. What happened?
- [ ] The density itself changed. :: Changing the level changes the set being examined while leaving the density function fixed.
- [x] The regions now belong to the same connected component of the expanded level set. :: Lowering the threshold expands the set. Previously separate components can become part of a larger connected component.
- [ ] The components must have equal mass. :: Connectivity concerns paths, and imposes no equality of probability mass.
- [ ] The sample size increased. :: The threshold operation can be performed on a fixed density without collecting any observations.
:::

:::exercise Compare linkage rules
Construct a line of equally spaced observations. Compare the final merge heights using single and complete linkage.
---solution---
```python run
line=np.arange(10)[:,None]
for method in ["single","complete"]:
    print(method,linkage(line,method=method)[-1,2])
```
Single linkage needs only adjacent points to connect the entire line. Complete linkage compares the most distant points in the two groups, and at the final merge that distance is the diameter of the line. A threshold chosen in the units of a local gap therefore means different things under the two rules.
:::

## Bridge profiles and repeatability {#bridge}

A daily total discards the time at which travel occurs. To study shape, construct a vector of hourly fractions for each day. This representation makes a busy day and a quiet day with the same proportions coincide. Before dividing, check that the daily total is positive and that the hourly record is complete. The course data contain known missing values and an extended zero run, whose cause is unknown. Restrict this example to a calendar year before that run; even then incomplete days must be excluded.

```python run
from src.bridge import load_hourly
d=load_hourly()
d=d[d.timestamp.dt.year==2025]
p=d.assign(date=d.timestamp.dt.normalize(),hour=d.timestamp.dt.hour).pivot(index="date",columns="hour",values="total")
valid=p.notna().all(axis=1)&(p.sum(axis=1)>0)
print("days, excluded",len(p),sum(~valid))
p=p.loc[valid]
profiles=p.div(p.sum(axis=1),axis=0)
weekend=p.index.day_of_week>=5
def fit_profiles(data, seed=2027):
    return KMeans(n_clusters=2,n_init=20,random_state=seed).fit(data)
m=fit_profiles(profiles)
import pandas as pd
print(pd.crosstab(m.labels_,weekend))
```

The calendar information was not passed to the clustering algorithm. It supplies an external comparison with a known weekly pattern. The table compares the fitted groups with weekend status. The numerical labels themselves are arbitrary and can exchange places after refitting. Disagreement can reflect holidays, unusual weather, seasonal variation or limitations in the representation. You need additional evidence to attribute particular days to any of these explanations.

```python run fig
fig,ax=plt.subplots(figsize=(8,3.6))
for j,c in enumerate(m.cluster_centers_):
    ax.plot(c,label=f"cluster {j}")
for v in [False,True]:
    ax.plot(profiles.loc[weekend==v].mean(), "--",label=f"weekend={v}")
ax.set(xlabel="hour of day",ylabel="fraction of daily total")
ax.legend()
```

The centroid curves are means of daily fractions, so each day has equal influence irrespective of its total. Dividing the sum of counts by the total over all days instead gives more influence to days with high traffic. Both computations can be sensible for different questions. Here we want to understand the shape of a day sampled uniformly from the selected days. The calendar comparison therefore uses the same weighting as the fit.

### Stability check

A clustering algorithm can be deterministic conditional on its sample and still be sensitive to the sample itself. To examine this, draw bootstrap samples of days, fit the model on each, predict cluster labels for the same original days and compare the partitions. A bootstrap sample draws days from your own data and puts each back, so some days appear twice and others not at all ([week 4](week4.html#bootstrap)). The adjusted Rand index is invariant to permuting labels. Its value is one for identical partitions and its expected value under a common fixed-marginal random partition model is zero. Negative values are possible. This check measures stability of a fitted partition in the chosen representation.

```python run
scores=[]
for _ in range(20):
    i=rng.integers(0,len(profiles),len(profiles))
    boot=fit_profiles(profiles.iloc[i])
    scores.append(adjusted_rand_score(m.labels_,boot.predict(profiles)))
print("stability quantiles",np.round(np.quantile(scores,[0,.25,.5,1]),3))
```

To distinguish sampling sensitivity from sensitivity to the optimiser, keep the data fixed and change only the random seed. Both checks use identical fitting settings.

```python run
fixed_scores = [adjusted_rand_score(m.labels_, fit_profiles(profiles, seed).labels_)
                for seed in range(2027, 2037)]
print("fixed-sample agreement range", np.round([min(fixed_scores), max(fixed_scores)],3))
```

A low agreement in this experiment suggests that optimisation variability alone can change the partition. The bootstrap comparison holds the fitting settings constant to examine what happens when the input sample changes.

Resampling individual days treats them as exchangeable, that is, as if their order carried no information, which is questionable for time series. Weekdays occur in a regular order and nearby weeks can share weather or seasonal effects. For stronger evidence you could resample whole weeks, fit on separate seasons or compare different years. You should preserve temporal structure when it matters to the intended population. The bootstrap here is a sensitivity experiment, and its quantiles are descriptive summaries of the fitted stability scores rather than confidence bounds for a population parameter.

:::quiz
Two bootstrap fits exchange the names of their clusters but assign exactly the same pairs of days together. Which measure is appropriate?
- [ ] Fraction of equal integer labels. :: This changes when the arbitrary names exchange, even if the partition is identical.
- [ ] Mean of the labels. :: Numeric cluster names have no meaningful magnitude and the mean discards pairwise membership.
- [x] Adjusted Rand index. :: It compares pairwise partition agreement without requiring the cluster labels to have the same names.
- [ ] Difference in the number of centres. :: Equal numbers of centres can occur for completely different partitions.
:::

:::quiz
A daily profile has missing counts and its remaining entries are divided by their sum. Why can it be misleading?
- [x] The observed hours may receive too much relative mass. :: The denominator omits unobserved traffic, so the fractions describe only the recorded portion of that day.
- [ ] The fractions must sum to more than one. :: Dividing by the observed sum can still produce a vector summing to one, concealing the problem.
- [ ] K-means automatically reconstructs the missing hours. :: The objective uses the supplied coordinates and has no temporal reconstruction model.
- [ ] Missing hours are equivalent to observed zero traffic. :: Missingness leaves the actual count unknown and converting it to zero assumes a value without evidence.
:::

:::exercise Shape versus magnitude
Fit the same number of centres to raw hourly counts and compare this partition with the fraction-based partition. Explain what the comparison measures.
---solution---
```python run
rawlabels=KMeans(n_clusters=2,n_init=15,random_state=2027).fit_predict(p)
print("raw versus fractions",round(adjusted_rand_score(m.labels_,rawlabels),3))
print(pd.DataFrame({"total":p.sum(axis=1),"group":rawlabels}).groupby("group").total.mean().round())
```
Raw counts preserve differences in daily scale and give large-count hours a large influence on Euclidean distances. Fractions remove daily scale. Agreement measures whether these modelling choices give similar partitions for this sample. It cannot tell which question you should ask, because the two representations target different aspects of traffic.
:::

:::quiz
The calendar table agrees well with the fitted partition. What additional claim still needs evidence?
- [ ] The partition was compared with weekends. :: The printed table already directly reports that comparison for the selected calendar year.
- [ ] The input consisted of daily fractions. :: The displayed transformation defines these fractions before the model is fitted.
- [ ] Labels can be permuted without changing the partition. :: This follows from treating groups as sets rather than numeric quantities.
- [x] The same relationship holds in future years. :: Calendar agreement in a selected year does not establish temporal generalisation; test on a later period.
:::

:::quiz
You fit a KDE to nonnegative durations and observe density below zero. Which repair targets the boundary?
- [ ] Increase the bandwidth. :: This spreads more of each boundary kernel outside the domain and can increase smoothing bias.
- [x] Reflect observations at zero and restrict evaluation to the positive half-line. :: Reflection returns kernel mass to the support and can correct leading boundary bias.
- [ ] Remove every short duration. :: This changes the target population and discards precisely the region of interest.
- [ ] Divide the sample by its variance. :: Rescaling the variable preserves the boundary problem while changing the units.
:::

:::quiz
A mixture likelihood rises after an EM iteration. Which claim is justified by the lower-bound argument?
- [ ] The fitted parameters equal the generating parameters. :: Sampling variability and model misspecification can persist even at a global optimum.
- [ ] The global likelihood maximum has been attained. :: Monotone ascent permits local stationary solutions and gives no global certificate.
- [x] The observed likelihood has improved for this step. :: The posterior makes the bound tight at the old parameters and increasing the bound improves or preserves likelihood.
- [ ] The fitted covariance cannot be singular in a later iteration. :: Monotonicity does not prevent the likelihood from increasing towards a degenerate covariance.
:::

:::quiz
You compare independently sampled daily profiles with randomly shuffled hour coordinates in each day. What feature does shuffling destroy?
- [ ] The daily total before normalisation. :: A permutation preserves the sum of the original hourly counts.
- [ ] The number of coordinates in a daily profile. :: The transformation reorders entries without adding or removing any.
- [ ] The set of hourly fractions. :: The same fractions remain present in each shuffled vector.
- [x] Alignment of traffic peaks to clock time. :: Shuffling destroys the shared time coordinate on which shape comparisons and calendar interpretation depend.
:::

## Practice: are the clusters stable? {#workshop opt}

Extra practice, about 45 minutes. Nothing is handed in.

The claim is that the grouping of daily shapes survives a new sample and a new starting point.

```bash
uv run python labs/prep_density.py
```

1. **Predict.** Run the starter. Why does comparing a partition with itself tell you nothing?
2. **Repair.** Complete the loop over seeds and the bootstrap sampling step. Keep the number of starts equal. Evaluate every fitted partition on the original daily profiles, so that the adjusted Rand index compares labels of the same days.
3. **Check.** Look at the number of excluded days and confirm that each retained profile sums to one. Then say in one sentence what the seeds measure and what the bootstrap measures.

A worked version runs from the project root with `python ../reference/prep_density.py`.

:::grad
Replace independent daily resampling with resampling complete calendar weeks. Explain how the block choice preserves dependence within a week and what remains uncontrolled.
:::

## Key terms {#terms ref}

:::cards
- Density :: Probability per unit of measurement.
- Bin width :: Length of an interval used in a histogram.
- Kernel :: A probability density used to spread mass around each observation.
- Bandwidth :: Scale controlling the spread of a kernel.
- Bias :: Expected estimate minus target.
- Variance :: Expected squared deviation from the mean.
- Likelihood CV :: Held-out log density for selecting a model.
- Boundary bias :: Smoothing bias caused by the edge of the support.
- Centroid :: Mean vector of an assigned group.
- Quantisation :: Approximation of observations by representative values.
- Responsibility :: Conditional component membership probability.
- EM :: Alternating posterior calculation and lower-bound maximisation.
- Linkage :: Rule for measuring distance between groups.
- Dendrogram :: Tree displaying hierarchical merges.
- Level set :: Region where density is at least a specified value.
- Core point :: Point with sufficient neighbours within the DBSCAN radius.
- Cluster stability :: Sensitivity of a partition to sampling or modelling changes.
- Adjusted Rand index :: Chance-adjusted pairwise agreement between partitions.
:::
