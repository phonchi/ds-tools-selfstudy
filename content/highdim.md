# High-dimensional probability

A vector with many coordinates can have properties that surprise you if you reason from a drawing in the plane. You will learn to bound rare events without knowing an entire distribution, then apply these bounds to sums, maxima, lengths and distances. You will see why random projection can preserve distances and why a sample covariance matrix can give a misleading picture of a population even when every coordinate is an independent normal variable. Work through the proofs with pencil and paper, and compare their predictions with the simulations. Use the [distance experiment](week4.html#distance) as a starting point for your own checks.

## From moments to tail probabilities {#tails}

This page is optional theory; the seven weeks of the course do not need its proofs. You wait 5 minutes for a bus on average, and this is all you know about the waiting time. Can you wait 20 minutes or more on over a quarter of the days? No, and the first theorem is the reason.

The words come from [Chance from zero](chance.html#probability) and [Inference](inference.html#moments). A **random variable** is a number that depends on the outcome of an experiment, and its expectation $E$ is its long-run average. "Almost surely" means with probability one, and $1\{A\}$ is 1 when the statement $A$ is true and 0 otherwise. Variables are **independent** when knowing one of them tells you nothing about the others ([Chance from zero](chance.html#independence)).

Suppose you know the expected value of a nonnegative random variable but you do not know its distribution. Can you say anything about the probability it is unusually large? A concentration inequality bounds the probability of a deviation using limited information. The bound may be conservative, but it applies to every distribution satisfying its assumptions. That is the distinction between a universal guarantee and a calculation under a specific probability model.

:::theorem Markov's inequality
If $Y\ge0$ almost surely and $E Y<\infty$, then for $a>0$, $P(Y\ge a)\le EY/a$.
:::

:::proof
Pointwise $Y\ge a1\{Y\ge a\}$. Taking expectations preserves the inequality, and dividing by $a$ gives the result.
:::

The proof explains exactly what is lost. On the event of interest you replace every value by the threshold, and outside the event you discard all mass. The bound uses no assumptions about independence, normality or continuity. It can be sharp when the variable takes only zero and the threshold as its values. If the random variable has negative values, the pointwise comparison can fail outside the event. Applying the inequality to the absolute value restores nonnegativity if the absolute moment exists.

The next theorem uses more information. The variance $\sigma^2$ is the expected squared distance from the mean, and its square root $\sigma$ is the standard deviation ([Chance from zero](chance.html#spread)). The $k$-th moment of $X$ is $EX^k$. With $t=2\sigma$ the theorem says that, for every distribution with finite variance, the probability of a value two standard deviations or more from the mean is at most a quarter.

:::theorem Chebyshev's inequality
If $X$ has finite mean $\mu$ and finite variance $\sigma^2$, then $P(|X-\mu|\ge t)\le \sigma^2/t^2$ for $t>0$.
:::

:::proof
Apply Markov's inequality to the nonnegative random variable $(X-\mu)^2$ and threshold $t^2$. Its expectation is the variance, and the event is precisely $|X-\mu|\ge t$.
:::

The square gives a stronger decay in the threshold than a first absolute moment gives. It requires the stronger assumption that the second moment is finite. Chebyshev's inequality is an upper bound on a two-sided probability, including both large positive and large negative deviations. Upper bounds greater than one can be clipped to one because probabilities are at most one.

```python run
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
rng=np.random.default_rng(2027)
for t in [1,2,3,4]:
    print(t, np.round([2*norm.sf(t),min(1,1/t**2)],6))
```

For the standard normal distribution (the [normal curve](chance.html#normal) with mean 0 and variance 1) the exact probability falls faster than the Chebyshev bound. The bound continues to apply to distributions having the same mean and variance but very different tails. You cannot infer a normal tail probability from a mean and a variance alone.

:::quiz
You are given a nonnegative random variable with mean equal to a quarter of the threshold. Which statement follows without further distribution assumptions?
- [x] The probability of reaching the threshold is at most a quarter. :: Markov compares the expectation with the threshold using nonnegativity and requires no distribution model.
- [ ] The probability equals a quarter. :: Equality requires particular distributions and cannot be assumed from the mean alone.
- [ ] The probability is zero. :: A small mean permits occasional large values, which can reach the threshold.
- [ ] The variable is approximately normal. :: The mean supplies no information about the shape of the distribution.
:::

:::exercise A sharp bound
Construct a distribution that attains Chebyshev's inequality at threshold $t$ for mean zero and variance one, with $t\ge1$. Check its moments numerically for a choice of threshold.
---solution---
Put mass $1/(2t^2)$ at each of $-t$ and $t$, and mass $1-1/t^2$ at zero. All probabilities are nonnegative under the condition on $t$. Symmetry gives zero mean. The second moment is $t^2/t^2=1$. The tail probability is exactly $1/t^2$.
```python run
t=3
values=np.array([-t,0,t])
weights=np.array([.5/t**2,1-1/t**2,.5/t**2])
print("mean, variance, tail",np.round([weights@values,weights@(values**2),
                                      weights@(abs(values)>=t)],6))
```
This distribution shows why Chebyshev cannot in general be replaced by a normal tail bound. Its probability at large values can be much greater than the normal probability, even though the variance matches exactly.
:::

## Exponential bounds {#exponential}

You ask 100 people a yes or no question, independently, and you want to know how probable it is that the share of "yes" in your sample is 0.2 or more away from its expected value. Chebyshev's inequality allows up to 0.0625. The bound at the end of this section allows about 0.0007, because it uses more than the variance: it uses that every answer lies between 0 and 1.

You have seen that a square transforms a deviation into a nonnegative quantity. An exponential gives a different transformation, one that turns sums of independent variables into products in expectations. This is especially useful when the variables are bounded or have tails that decay rapidly.

:::definition Moment generating function
The moment generating function of $X$ at $s$ is $M_X(s)=E e^{sX}$ whenever the expectation is finite. For independent variables the moment generating function of their sum is the product of their moment generating functions at arguments where these functions are finite.
:::

In the next theorem, the infimum is the greatest lower bound. It is the minimum when a minimum exists.

:::theorem Chernoff bound
For $s>0$ with $E e^{sX}<\infty$,
$$P(X\ge t)\le e^{-st}E e^{sX}.$$
Taking the infimum over admissible positive $s$ preserves the inequality.
:::

:::proof
Since the exponential is increasing, $\{X\ge t\}=\{e^{sX}\ge e^{st}\}$. Markov's inequality on the exponential gives the result. Every admissible $s$ gives an upper bound on the same number, so their infimum is still an upper bound.
:::

For a standard normal $Z$, completing the square in its density gives $E e^{sZ}=e^{s^2/2}$. Minimising the Chernoff exponent $-st+s^2/2$ for $t>0$ gives $s=t$ and upper bound $e^{-t^2/2}$. Symmetry, or applying the same argument to $-Z$, gives a two-sided bound $2e^{-t^2/2}$. The transformation discards information in Markov's proof, but optimising it exploits the full moment generating function.

:::predict If a bound exceeds the true probability by a large factor, is the theorem false?
No. An upper bound permits the true probability to be much smaller. To refute a theorem you would need an example satisfying its assumptions for which the actual probability exceeds the claimed upper bound. To reject a bound for a particular decision you may only need to show that it is too loose to be useful.
:::

:::widget hd-bounds Truth and tail bounds
Move the deviation threshold for a standard normal variable. Compare the exact two-sided probability with Chebyshev and the optimised Chernoff bound on a logarithmic probability axis.
:::

Now consider independent bounded observations that need not have identical distributions. You may know their possible ranges without knowing their entire distribution. For example, a binary observation always lies between zero and one. Its variance depends on the unknown success probability. A bound expressed in terms of the range can avoid estimating this variance. A variable is **centred** when its expectation has been subtracted, as in $X-EX$.

:::theorem Hoeffding's lemma
For $a\le X\le b$ almost surely,
$$ E e^{s(X-EX)}\le \exp\left(\frac{s^2(b-a)^2}{8}\right)$$
for every real $s$.
:::

:::deep Proof of Hoeffding's lemma
Let $g(s)=\log E e^{sX}$. Boundedness allows differentiation under the expectation. The first derivative is the mean of $X$ under the tilted probability distribution with likelihood ratio $e^{sX}/Ee^{sX}$ relative to the original distribution. The second derivative is its variance under that same distribution.

For any random variable $U$ supported on $[a,b]$, $\operatorname{Var}(U)\le E(U-(a+b)/2)^2\le(b-a)^2/4$. The support is unchanged by exponential tilting. Thus $g''(s)\le(b-a)^2/4$ for all real $s$. Taylor's theorem gives $g(s)-g(0)-sg'(0)\le s^2(b-a)^2/8$. Since $g(0)=0$ and $g'(0)=EX$, exponentiation proves the lemma. If the interval has zero width the variable is constant and the inequality is an equality.
:::

:::theorem Hoeffding's inequality
Suppose $X_1,\ldots,X_n$ are independent, with $a_i\le X_i\le b_i$ almost surely. Let $V=\sum_i(b_i-a_i)^2>0$. For $t>0$,
$$P\left(\sum_i(X_i-EX_i)\ge t\right)\le e^{-2t^2/V}.$$
The probability that the absolute centred sum reaches $t$ is at most $2e^{-2t^2/V}$.
:::

:::proof
Apply Chernoff to the centred sum. Independence factors its exponential moment, and Hoeffding's lemma bounds the factors. The resulting exponent is $-st+s^2V/8$. Its minimum over positive $s$ is attained at $4t/V$, yielding the stated upper bound. Apply the argument to the negative sum, whose ranges have the same widths, and add the two probabilities to bound the absolute deviation.
:::

For independent observations in $[0,1]$, the bound for the sample mean deviating from its expected value by at least $u$ is $2\exp(-2nu^2)$. The sample mean has variance at most $1/(4n)$ because of independence and the bounded variance argument above. Thus Chebyshev gives $1/(4nu^2)$. Both inequalities require finite ranges in this comparison, though Chebyshev itself requires only finite variance.

```python run
from scipy.stats import binom
n=100
for k in [5,10,20]:
    exact=2*binom.sf(n//2+k-1,n,.5)
    print(k, np.round([exact,min(1,n/(4*k*k)),
                        min(1,2*np.exp(-2*k*k/n))],7))
```

A Bernoulli variable takes the value 1 with some probability and 0 otherwise, like one toss of a coin. The number of ones in $n$ independent tosses has the binomial distribution.

The exact calculation uses a fair independent Bernoulli experiment, with integer thresholds on the centred sum. The two sides are disjoint and equally probable by symmetry. If the probability of success changes, the exact binomial calculation may require modification, while Hoeffding still holds for independent bounded variables.

:::quiz
A team measures a bounded quantity repeatedly from the same person and applies Hoeffding's inequality as if all measurements were independent. What should you check first?
- [ ] Whether the graph is symmetric. :: Symmetry neither supplies independence nor is required by Hoeffding's inequality.
- [x] Whether the dependence invalidates the product of exponential moments. :: The proof factors a joint expectation using independence, which repeated measurements may violate.
- [ ] Whether the observations have the same mean. :: The theorem permits different means and ranges for independent observations.
- [ ] Whether the sample mean is an integer. :: The bound applies to continuous and discrete bounded observations alike.
:::

:::exercise Design a sample size
Use Hoeffding's bound to obtain a sufficient sample size for independent observations in $[0,1]$, so that the probability of absolute mean error at least $0.05$ is at most $0.05$.
---solution---
Solve $2e^{-2nu^2}\le\alpha$ for $n$. Taking logarithms and dividing gives $n\ge\log(2/\alpha)/(2u^2)$. Round upwards to guarantee the inequality.
```python run
u,alpha=.05,.05
required=int(np.ceil(np.log(2/alpha)/(2*u*u)))
print(required,2*np.exp(-2*required*u*u))
```
This sufficient sample size works uniformly over the independent distributions in the stated range. It may exceed the sample size needed for a particular distribution. Replacing independent observations with dependent observations needs a different argument.
:::

## Sub-Gaussian variables and maxima {#maxima}

You measure 10,000 features and report the one with the largest value. Even if every feature is pure noise, the largest looks impressive, as in the selection problem of [week 4](week4.html#multiple). To judge it you must know how large the maximum of $m$ noise values usually is, and this section shows that for independent standard normal values it grows only like $\sqrt{2\log m}$.

The moment generating function of a centred normal has a particularly simple quadratic logarithm. Other variables can have exponential moments bounded by the same expression even if their distribution is quite different. They are called sub-Gaussian, where Gaussian is another name for normal. This property supplies a common language for concentration results about many coordinates.

:::definition Sub-Gaussian variable
A centred random variable $X$ is sub-Gaussian with variance proxy $v>0$ when $Ee^{sX}\le e^{vs^2/2}$ for every real $s$. The proxy need not equal the variance. For a noncentred variable apply the definition to $X-EX$.
:::

:::theorem Sub-Gaussian tail and addition
For such a variable $P(X\ge t)\le e^{-t^2/(2v)}$ for $t>0$. If centred sub-Gaussian variables are independent with proxies $v_i$, their sum is sub-Gaussian with proxy $\sum_i v_i$.
:::

:::proof
The first statement follows from the Chernoff bound by choosing $s=t/v$. For the second, factor the moment generating function by independence and multiply the separate upper bounds. Multiplication adds their exponents, which gives the claimed proxy.
:::

Normal variables have proxy equal to their variance, while Hoeffding's lemma gives proxy $(b-a)^2/4$ for a centred bounded variable. A finite variance alone does not imply this exponential moment bound. For example, a distribution with polynomial tails can have finite variance but infinite positive exponential moments. You must establish the exponential moment condition or use a theorem with weaker assumptions.

:::theorem Union bound and maxima
For events $A_1,\ldots,A_m$, $P(\bigcup_i A_i)\le\sum_iP(A_i)$. Consequently, if $X_1,\ldots,X_m$ are centred sub-Gaussian with common proxy $v$, then for every $t>0$,
$$P(\max_i X_i\ge t)\le\min\{1,m e^{-t^2/(2v)}\}.$$
:::

:::proof
The indicator of the union is pointwise at most the sum of indicators. Taking expectations yields the union bound. Apply it to the events $X_i\ge t$ and substitute the sub-Gaussian tail inequality.
:::

Notice that the last theorem required no independence. Individual coordinate events may overlap. The sum counts overlap more than once, which is why the bound can be loose. Choosing $t=\sqrt{2v\log(m/\delta)}$ gives probability at most $\delta$. A similar statement for absolute maxima uses $2m$ in place of $m$. This is how a logarithm of the number of coordinates enters simultaneous confidence statements. If you require control over all coordinates, you cannot simply reuse a guarantee for each coordinate.

For independent standard normal variables, the maximum actually has the asymptotic scale $\sqrt{2\log m}$. To be precise, the ratio of the maximum to this quantity converges in probability to one as $m\to\infty$. Convergence in probability means that the probability of an error larger than any fixed size tends to zero ([Inference](inference.html#limits)). The upper side follows from the union bound with threshold $(1+\epsilon)\sqrt{2\log m}$. For the lower side let $t=(1-\epsilon)\sqrt{2\log m}$ with $0<\epsilon<1$. The normal upper tail is bounded below for $t\ge1$ by integrating the density over $[t,t+1/t]$, giving at least $c e^{-t^2/2}/t$ for a positive absolute constant $c$. Thus $mP(Z>t)\to\infty$. Independence gives $P(\max Z_i\le t)=(1-P(Z>t))^m\le\exp(-mP(Z>t))\to0$. Together the sides prove the convergence. General sub-Gaussian variables need not have this lower bound; bounded variables supply an immediate counterexample.

```python run fig
sizes=[10,100,1000,10000]
med=[]
for m in sizes:
    maxima=rng.normal(size=(150,m)).max(axis=1)
    med.append(np.median(maxima))
fig,ax=plt.subplots(figsize=(8,3.6))
ax.plot(sizes,med,"o-",label="simulated median")
ax.plot(sizes,np.sqrt(2*np.log(sizes)),"--",label="asymptotic scale")
ax.set(xscale="log",xlabel="number of coordinates",ylabel="maximum")
ax.legend()
```

The scale grows slowly, but the finite-sample difference can be visible. The approximation is a limiting ratio statement. It does not promise close absolute agreement at every sample size.

:::quiz
All coordinates of a random vector equal the same standard normal variable. You apply a union bound for the maximum. Which statement is correct?
- [ ] The union bound fails because the coordinates are dependent. :: The indicator inequality in the proof holds for arbitrary dependence.
- [ ] The maximum grows at the independent normal scale. :: Repeated copies of one variable have exactly the same maximum as that variable.
- [x] The upper bound holds but can be very loose. :: It adds identical event probabilities repeatedly even though the union is just one event.
- [ ] Each coordinate loses its normal distribution. :: Perfect dependence changes joint probabilities and leaves each marginal distribution normal.
:::

:::widget hd-maxima Many chances for an extreme value
Change the number of independent standard normal coordinates. The plot shows the distribution function of their maximum and the simulated maxima from repeated samples.
:::

## Lengths and angles {#geometry}

Nearest neighbours and clustering compare lengths and distances between vectors of features. With hundreds of coordinates the picture from the plane fails: the [distance experiment](week4.html#distance) showed that the nearest point can be almost as far away as the farthest. This section proves two facts behind it for Gaussian vectors, which have independent standard normal coordinates: their lengths are almost equal in relative terms, and two independent directions are almost perpendicular.

When a vector is random, its length and direction are random too. In high dimensions these quantities can concentrate even when every coordinate has a broad distribution. Let $G=(G_1,\ldots,G_d)$ have independent standard normal coordinates. Then $\|G\|^2=\sum_j G_j^2$ has the chi-squared distribution with $d$ degrees of freedom. This is only the name of the distribution of such a sum of $d$ independent squares. Each squared coordinate has mean one and variance two, obtained from the second and fourth normal moments.

:::theorem Concentration of normal lengths
For $\epsilon>0$,
$$P(|\|G\|^2/d-1|\ge\epsilon)\le 2/(d\epsilon^2).$$
In particular $\|G\|/\sqrt d$ converges in probability to one as $d\to\infty$.
:::

:::proof
The mean of the average of squared coordinates is one and its variance is $2/d$ by independence. Chebyshev proves the first claim. Since square root is continuous at one, convergence in probability is preserved by taking the square root. Equivalently, $|\sqrt x-1|=|x-1|/(\sqrt x+1)\le |x-1|$ for $x\ge0$.
:::

The radius grows with dimension. The relative variation falls. A common mistake is to interpret concentration as saying every Gaussian vector is close to a fixed point. The expected vector is zero, but a random vector typically has a large length. The statement says its distance from zero lies in a relatively narrow range.

```python run
for d in [2,20,200,1000]:
    g=rng.normal(size=(400,d))
    lengths=np.linalg.norm(g,axis=1)/np.sqrt(d)
    print(d,np.round(np.quantile(lengths,[.1,.5,.9]),3))
```

:::widget hd-shell Concentration of relative radius
Change dimension and compare the simulated distribution of normalised Gaussian lengths. The vertical line represents the limiting relative radius.
:::

A stronger bound follows from the moment generating function of the chi-squared variable. Direct integration of a standard normal density gives $Ee^{sG_j^2}=(1-2s)^{-1/2}$ for $s<1/2$. Independence raises that expression to the power $d$. Chernoff gives, for $0<\epsilon<1$,
$$P(\|G\|^2\ge d(1+\epsilon))\le\exp[-d(\epsilon-\log(1+\epsilon))/2],$$
$$P(\|G\|^2\le d(1-\epsilon))\le\exp[-d(-\epsilon-\log(1-\epsilon))/2].$$
For the upper tail choose $s=\epsilon/[2(1+\epsilon)]$, and for the lower tail apply the exponential argument with negative $s=-\epsilon/[2(1-\epsilon)]$. Both exponents are negative and proportional to dimension for a fixed relative tolerance. The expansion of the logarithm gives quadratic dependence on a small tolerance.

### Random directions

Normalise two independent standard Gaussian vectors to unit length. Their directions are uniform on the unit sphere because the joint normal density is unchanged by orthogonal transformations. The probability of a zero vector is zero. Rotational invariance gives $EU=0$ for a uniform direction $U$, and $EUU^T=I_d/d$. Indeed, changing the sign of one coordinate makes all off-diagonal second moments vanish. Coordinate permutations make the diagonal moments equal. Their sum is one. In the proof below, $E[\,\cdot\mid U]$ is the expectation when $U$ is held fixed and only $V$ is random ([Inference](inference.html#conditional)).

:::theorem Near orthogonality
For independent uniform sphere directions $U,V$, $E(U^TV)^2=1/d$ and $P(|U^TV|\ge\epsilon)\le1/(d\epsilon^2)$ for $\epsilon>0$.
:::

:::proof
Condition on $U$. Then $E[(U^TV)^2\mid U]=U^T E(VV^T)U=\|U\|^2/d=1/d$. Average over $U$ and apply Markov to the square.
:::

```python run
for d in [2,20,200,1000]:
    u=rng.normal(size=(400,d))
    v=rng.normal(size=(400,d))
    cosine=np.sum(u*v,axis=1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(v,axis=1))
    print(d,round(np.sqrt(np.mean(cosine**2)),4),round(1/np.sqrt(d),4))
```

The inner product of unit vectors is the cosine of the angle between them. As dimension increases, an independently chosen pair is nearly perpendicular with high probability. This does not imply that every pair among arbitrarily many points is nearly perpendicular. A union bound over all pairs introduces a factor that grows with the number of points. You need sufficiently strong tails and a suitable relationship between sample size and dimension.

:::quiz
A Gaussian vector has relative length close to one after division by the square root of dimension. What does this tell you about its position?
- [ ] It is close to the origin in Euclidean distance. :: Its unnormalised length is close in relative terms to the square root of dimension, which grows.
- [ ] It has almost equal coordinates. :: Concentration of a sum of squares does not force the summands to be equal.
- [ ] It must point in a fixed direction. :: Rotational invariance gives uniform directions even when the radius is concentrated.
- [x] Its distance from zero is relatively predictable. :: The norm divides by the natural dimensional scale and the resulting relative fluctuations shrink.
:::

:::exercise Compare pairwise distances with radii
Generate independent standard Gaussian vectors $G,H$ in the same dimension. Derive the distribution of $G-H$ and compare the typical pairwise distance with the typical radius.
---solution---
Coordinate differences are independent centred normals of variance two because the vectors are independent. Therefore $\|G-H\|^2/2$ has the chi-squared distribution with $d$ degrees of freedom. The radius scales as $\sqrt d$, and the pairwise distance scales as $\sqrt{2d}$.
```python run
d=200
g=rng.normal(size=(500,d))
h=rng.normal(size=(500,d))
print(np.round([np.median(np.linalg.norm(g,axis=1))/np.sqrt(d),
                np.median(np.linalg.norm(g-h,axis=1))/np.sqrt(2*d)],4))
```
Both normalised medians should be near one under this model. The distance is larger because two independent directions contribute variation. This calculation is specific to independent isotropic Gaussian vectors and does not justify using the same ratio for arbitrary correlated data.
:::

## Volume and boundary mass {#volume}

Suppose you estimate a volume or a probability by throwing random points into a box and counting how many land in the region you care about. In high dimension the region can fill so little of the box that no random point lands in it, and your count of zero tells you almost nothing. This section computes how little a ball fills.

Which part of a high-dimensional cube is also inside its inscribed Euclidean ball? In the plane the circle fills much of the square. In high dimensions the volume fraction tends to zero. This observation concerns uniform volume, not Gaussian sampling.

The volume of a radius-$r$ ball in dimension $d$ is $r^d V_d$ by the change of variables formula, where $V_d$ is the unit ball volume. To derive $V_d$, integrate $e^{-\|x\|^2}$ over all space. The product of the one-dimensional Gaussian integrals gives $\pi^{d/2}$. Integrating in radial shells instead gives
$$dV_d\int_0^\infty e^{-r^2}r^{d-1}\,dr=V_d\Gamma(1+d/2).$$
Here the gamma function is $\Gamma(a)=\int_0^\infty t^{a-1}e^{-t}\,dt$ for $a>0$, and the equality uses substitution $t=r^2$ and integration by parts. Therefore
$$V_d=\frac{\pi^{d/2}}{\Gamma(1+d/2)}.$$
The cube $[-1,1]^d$ has volume $2^d$. Its inscribed unit ball occupies fraction $V_d/2^d$. The ratio for dimension $d+2$ divided by the ratio for dimension $d$ is $\pi/[2(d+2)]$ by the gamma recurrence. This tends to zero, which implies convergence to zero along both even and odd dimensions.

```python run
from scipy.special import gammaln
for d in [2,5,10,20,50]:
    logfrac=d/2*np.log(np.pi)-gammaln(1+d/2)-d*np.log(2)
    print(d, f"{np.exp(logfrac):.4g}")
```

The logarithmic calculation avoids intermediate overflow in the gamma function. Direct simulation becomes unreliable when the event is very rare. A sample with no observations inside the ball does not prove that its volume is zero. The analytic formula gives a check on a simulation's ability to measure rare probabilities.

A point is **uniform** in a region when its probability of landing in any part of the region equals the share of the volume that this part has.

:::definition Boundary shell
For a uniform vector in the unit ball, the probability that its norm lies in $[1-\epsilon,1]$ for $0<\epsilon<1$ is $1-(1-\epsilon)^d$. This follows by subtracting the volume of the smaller ball from the total.
:::

:::widget hd-volume The shrinking interior
Change dimension and the thickness of a boundary shell. Compare the exact volume fraction in the shell with the inner fraction, and the inscribed ball's fraction of its enclosing cube.
:::

The shell result shows that most of the ball's volume is near its boundary for fixed shell thickness in high dimension. For the cube, the points at distance at least $\epsilon$ from every face form $[-1+\epsilon,1-\epsilon]^d$. The same fraction $(1-\epsilon)^d$ applies to the cube's interior, but here distance to the boundary is measured by the minimum distance to any face. Concentration at the boundary thus has different geometric meanings for the two shapes.

:::predict If most of the ball's volume is close to the sphere, does the sphere itself have positive volume?
No. The shell formula tends to zero as thickness goes to zero at fixed dimension. The sphere is the boundary of a solid of one higher dimension than its own surface dimension and has zero ambient Lebesgue volume, that is, zero ordinary $d$-dimensional volume. The concentration statement instead holds when dimension grows while thickness stays positive.
:::

:::quiz
A simulation samples uniformly in a cube and finds no observations inside the inscribed ball. What is the best interpretation?
- [x] The event may be too rare for the chosen simulation size. :: Zero observed successes are compatible with a positive but very small volume fraction.
- [ ] The inscribed ball has zero volume. :: Its positive radius gives positive volume in every finite dimension.
- [ ] The random generator must be defective. :: A valid uniform sample can miss an event whose expected number of hits is tiny.
- [ ] The cube and ball have equal volumes. :: Missing the ball suggests the opposite and cannot establish equality.
:::

:::exercise Sample uniformly inside a ball
You have a uniform random direction and an independent uniform variable $W$ on $[0,1]$. Find a transformation of $W$ giving the radius of a uniform point in the unit ball. Verify a shell probability.
---solution---
The desired radius satisfies $P(R\le r)=r^d$. Taking $R=W^{1/d}$ gives exactly this cumulative distribution. Independence of direction yields the uniform distribution in the ball by radial integration.
```python run
d=20
radius=rng.uniform(size=10000)**(1/d)
eps=.1
print("empirical, exact",np.round([np.mean(radius>=1-eps),1-(1-eps)**d],4))
```
Using $W$ directly as the radius would make the radius uniform irrespective of dimension and would assign too much mass to the centre. A uniform distribution in space is defined by volume, so the radial distribution must compensate for the growth of shell volume.
:::

## Random projections {#projection}

An array of many features can be expensive to store and compare. You might hope to reduce its dimension without severely changing pairwise distances. A random projection chooses a smaller set of linear measurements without learning the structure of the observations. The surprising fact is that a finite set of points needs a projection dimension depending on the logarithm of the number of points rather than directly on the original dimension.

In the theorem, $N(0,1/k)$ is the normal distribution with mean 0 and variance $1/k$, and "simultaneously for all pairs" means that one random matrix must work for every pair at once.

:::theorem Johnson-Lindenstrauss lemma, Gaussian construction
Let $x_1,\ldots,x_m\in\mathbb R^d$ be fixed, $m\ge2$, and $0<\epsilon,\delta<1$. Let $A$ be a $k\times d$ matrix with independent $N(0,1/k)$ entries. If
$$k\ge \frac{4\log(m(m-1)/\delta)}{\epsilon^2(1-2\epsilon/3)},$$
then with probability at least $1-\delta$ simultaneously for all pairs,
$$(1-\epsilon)\|x_i-x_j\|^2\le\|A(x_i-x_j)\|^2\le(1+\epsilon)\|x_i-x_j\|^2.$$
:::

:::proof
For any fixed nonzero difference $v$, each row of $Av$ is an independent normal variable with variance $\|v\|^2/k$. Hence the squared length ratio has distribution $\chi_k^2/k$. The chi-squared Chernoff bounds established earlier give failure probability at most $2\exp[-k(\epsilon^2/4-\epsilon^3/6)]$. To obtain this expression use $\epsilon-\log(1+\epsilon)\ge\epsilon^2/2-\epsilon^3/3$ and $-\epsilon-\log(1-\epsilon)\ge\epsilon^2/2$, both obtained by integrating the corresponding derivatives on $[0,\epsilon]$. The union bound over $m(m-1)/2$ pairs makes the total failure probability at most $m(m-1)\exp[-k(\epsilon^2/4-\epsilon^3/6)]$. The displayed condition makes this at most $\delta$. Equal points have zero difference both before and after projection and require no bound.
:::

The proof first controls one fixed vector, then uses a union bound to extend to a finite set. The random matrix is shared across all pairs, so the pairwise distortion events are not generally independent. The union bound does not require independence. The guarantee is for points fixed independently of the projection. It does not preserve all distances on the full original space if $k<d$, because a linear map then has a nontrivial null space.

```python run fig
from scipy.spatial.distance import pdist
X=rng.normal(size=(60,500))
orig=pdist(X)**2
fig,ax=plt.subplots(figsize=(8,3.6))
ratios = {}
for k in [20,80,200]:
    A=rng.normal(size=(k,X.shape[1]))/np.sqrt(k)
    ratio=pdist(X@A.T)**2/orig
    ratios[k] = ratio
    print(k,np.round([ratio.min(),np.median(ratio),ratio.max()],3))
edges = np.linspace(0, max(r.max() for r in ratios.values()), 41)
for k, ratio in ratios.items():
    ax.hist(ratio,bins=edges,histtype="step",density=True,label=f"k={k}")
ax.set(xlabel="projected / original squared distance",ylabel="density")
ax.legend()
```

:::widget hd-projection Inspect every pair
Change projection dimension for fixed simulated points. Compare each projected squared distance with its original value and inspect the number of tolerance violations.
:::

Evaluate the sufficient dimension from the theorem for this experiment.

```python run
m, eps, delta = len(X), .2, .05
required = int(np.ceil(4*np.log(m*(m-1)/delta)/(eps**2*(1-2*eps/3))))
print("sufficient dimension", required, "original dimension", X.shape[1])
for k, ratio in ratios.items():
    print(k, "outside tolerance", np.count_nonzero((ratio < 1-eps)|(ratio > 1+eps)))
```

The required dimension exceeds the original dimension for these parameters. The experimental projections all use smaller dimensions, so either success or failure at those dimensions is compatible with the theorem. The sufficient condition does not give a necessary dimension.

A successful average ratio is insufficient evidence for a simultaneous guarantee. Inspect the extreme ratios too. The sufficient dimension from the theorem can be conservative. It may even exceed the original dimension for demanding tolerances and large samples; in that case the theorem provides no useful compression guarantee at the chosen parameters. An empirical experiment can use smaller dimensions and report observed distortion without claiming a universal probability bound.

:::quiz
A student projects points with a matrix of independent standard normal entries, without dividing by the square root of the projection dimension. What happens to the expected squared distance?
- [ ] It stays equal to the original squared distance. :: Each projected coordinate contributes the original squared length in expectation before scaling.
- [x] It is multiplied by the projection dimension. :: Independent row contributions add, and dividing the matrix by the square root of that dimension corrects the expectation.
- [ ] It is divided by the projection dimension. :: That would require much smaller entries than standard normals.
- [ ] It becomes zero. :: A fixed nonzero vector has nondegenerate normal projected coordinates.
:::

:::exercise Distortion of bridge profiles
Use complete positive daily profiles from the bridge and compute the distribution of squared-distance ratios after projecting the fraction vectors. Exclude pairs with identical original profiles. Compare two target dimensions while using the same source observations.
---solution---
```python run
from src.bridge import load_hourly
b=load_hourly()
b=b[b.timestamp.dt.year==2025]
p=b.assign(date=b.timestamp.dt.normalize(),hour=b.timestamp.dt.hour).pivot(index="date",columns="hour",values="total")
valid=p.notna().all(axis=1)&(p.sum(axis=1)>0)
print("excluded days",int((~valid).sum()))
p=p.loc[valid]
F=p.div(p.sum(axis=1),axis=0).to_numpy()
dist=pdist(F)**2
keep=dist>0
for k in [6,12]:
    A=rng.normal(size=(k,F.shape[1]))/np.sqrt(k)
    ratio=pdist(F@A.T)[keep]**2/dist[keep]
    print(k,np.round(np.quantile(ratio,[0,.1,.5,.9,1]),3))
```
The ratios quantify preservation of the chosen shape distances. They do not measure whether these distances are scientifically meaningful. Daily fractions discard total volume, and projections may further obscure individual hours. Compression is useful when the downstream task depends on overall distance and tolerates the observed error.
:::

## Covariance and eigenvalue spread {#covariance}

Principal component analysis (PCA, see [Risk](risk.html#pca)) looks for the direction along which the data of a table with many columns vary most, and presents it as the main pattern. With 150 columns and 100 rows of pure noise it still finds a direction, and the simulation below gives it a sample variance of almost five where the true variance is one. If you do not know this, you may report a pattern that is not there.

The covariance matrix of a random vector holds the variances of its coordinates on the diagonal and the covariances of pairs of coordinates elsewhere ([Inference](inference.html#moments)). When it is the identity, each coordinate has variance one and no two coordinates are correlated.

For a population with covariance equal to the identity, every unit direction has variance one. Principal component analysis seeks directions of largest sample variance. When the number of features is comparable to the number of observations, the selected direction can have substantially larger sample variance than its population variance. Selection uses the same data on which the variance is evaluated.

:::definition Sample second-moment matrix
For an $n\times d$ observation matrix $X$ with known zero population mean, use $S=X^TX/n$. Its eigenvalues are nonnegative, and the largest is $\max_{\|v\|=1}v^TSv$. If the mean is unknown, a common covariance estimator uses centred rows and denominator $n-1$.
:::

For the known-mean estimator under independent standard normal observations, $ES=I_d$. This is entrywise unbiasedness. It guarantees the mean estimation error of each entry is zero, but says little about the largest sample eigenvalue. The maximum is a nonlinear operation chosen after seeing the data. Moreover the rank is at most $n$. When $d>n$, some eigenvalues must be zero even though the population covariance is positive definite.

The next theorem describes how far the sample eigenvalues spread when the population has no special direction at all. Some of its words: the empirical spectral distribution is the histogram of the $d$ eigenvalues of one matrix, each with weight $1/d$. An atom is a single value that carries positive probability. The number $\gamma$ is the limit of the ratio of columns to rows.

:::theorem Marchenko-Pastur edges
For a sequence of matrices with independent standard normal entries, with $n,d\to\infty$ and $d/n\to\gamma\in(0,\infty)$, the empirical spectral distribution of $X^TX/n$ converges almost surely to the Marchenko-Pastur law. Its continuous part has support $[(1-\sqrt\gamma)^2,(1+\sqrt\gamma)^2]$, with an atom of mass $1-1/\gamma$ at zero if $\gamma>1$. In this Gaussian setting the largest eigenvalue converges almost surely to the upper edge, and the smallest nonzero eigenvalue converges to the lower edge.
:::

The theorem specifies limits of growing matrices. It is stated here as a standard result of random matrix theory. It is deeper than the elementary moment inequalities because it describes the entire spectrum and the behaviour of extreme eigenvalues. It does not imply that any given finite matrix has all its eigenvalues within the limiting edges. When the features are correlated, have unequal variances or have heavy tails, the assumptions of the statement may fail.

```python run fig
from threadpoolctl import threadpool_limits
threadpool_limits(1)
fig,ax=plt.subplots(figsize=(8,3.6))
n=300
for d in [30,150,450]:
    X=rng.normal(size=(n,d))
    eig=np.linalg.eigvalsh(X.T@X/n)
    gamma=d/n
    edge=(1+np.sqrt(gamma))**2
    positive=eig[eig>1e-10]
    print(d,np.round([positive.min(),eig.max(),(1-np.sqrt(gamma))**2,edge],3))
    ax.hist(positive,bins=np.linspace(0,6,41),histtype="step",density=True,label=f"d={d}")
ax.set(xlabel="nonzero sample eigenvalue",ylabel="conditional density")
ax.legend()
```

The matrix entries are generated independently from the same standard normal law. The population contains no special direction. Yet the sample spectrum spreads as the aspect ratio increases. The histogram conditions on positive numerical eigenvalues to show the spread of the nonzero part. When dimension exceeds the number of observations there is also a mass at zero, which you should count separately if you want to describe the full empirical spectrum.

:::quiz
You observe a large largest eigenvalue for a covariance matrix from independent standard normal features. Which conclusion is warranted?
- [ ] A latent population factor has been discovered. :: Sample eigenvalues can spread substantially even with identity population covariance.
- [ ] The covariance estimator is biased in every entry. :: Its expectation can equal the identity even when the extremes of its spectrum are spread.
- [x] Compare the observed eigenvalue against the expected noise spectrum. :: The aspect ratio and distribution assumptions determine a useful reference for apparent sample directions.
- [ ] Every eigenvalue should be close to one whenever the sample size is large. :: In the simultaneous high-dimensional limit the ratio of dimension to sample size also matters.
:::

```python run
X=rng.normal(size=(100,150))
S=X.T@X/len(X)
e,V=np.linalg.eigh(S)
direction=V[:,-1]
held=rng.normal(size=(2000,150))
print("training, held-out variance",np.round([e[-1],np.mean((held@direction)**2)],3))
print("numerical nullity",np.sum(e<1e-10))
```

The training variance is the largest eigenvalue by the definition of the selected direction. Conditional on the training matrix, the direction is fixed and has norm one. Held-out standard Gaussian observations projected along it therefore have standard normal distribution. Their independent squared projections average towards one. This is a direct way to detect selection effects in principal component analysis. If you use the same sample to find a direction and evaluate its variability, you give the direction an advantage that it may not retain on new data.

:::quiz
With more features than observations, you find zero eigenvalues of the known-mean sample covariance. Why?
- [ ] The population necessarily lies in a lower-dimensional subspace. :: The sample rank does not provide that conclusion when the population is full rank.
- [ ] The eigenvalue solver must be incorrect. :: Exact rank deficiency follows algebraically from the shape of the observation matrix.
- [ ] The sample has fewer measured coordinates than expected. :: All coordinates may be present while their sample columns are linearly dependent.
- [x] The rank of the sample matrix is bounded by its row count. :: The Gram matrix has the same rank as the observation matrix and cannot have more nonzero eigenvalues than rows.
:::

## When dimension can help {#structure}

After the last sections you might conclude that more columns always make things worse. That is false, and if you believed it you would throw away useful measurements. What matters is what the extra coordinates contain: independent information helps, and repeated or empty coordinates do not.

High dimension can be difficult when you estimate unrestricted distributions or covariance matrices. It can also make signals easier to distinguish if the extra coordinates provide independent useful information. For example, suppose observations from two populations differ by the same small shift in each coordinate, with independent unit-variance Gaussian noise. Averaging the coordinates reduces the noise variance as the dimension increases, whereas the shift in the mean coordinate does not change. This model describes many independent measurements of a common signal. If the coordinates repeat the same noise, the gain from averaging disappears.

```python run
for d in [2,20,200]:
    y=rng.integers(0,2,size=2000)
    X=rng.normal(size=(len(y),d))+.3*y[:,None]
    pred=X.mean(axis=1)>.15
    print(d,round(np.mean(pred==y),3))
```

The example is a known-model classification experiment, with equal class probabilities and a fixed decision threshold. It illustrates that dimension and information are different quantities. Adding pure noise features to a learned classifier can increase estimation error. Adding independent informative measurements in this particular model improves the signal-to-noise ratio.

Intrinsic dimension describes the effective degrees of freedom of a structured distribution. For instance, points $x=Bz$ where $B$ has orthonormal columns and $z$ is a lower-dimensional vector lie in a subspace. The ambient coordinate count may be large even though distances satisfy $\|Bz-Bw\|=\|z-w\|$. Local density estimation on the true subspace faces the dimension of $z$ rather than the dimension of the enclosing coordinate space. Recovering that subspace from noisy observations is itself a statistical task.

Sparsity is another type of structure. A vector is sparse when few coordinates are nonzero, or approximately sparse when most entries are small enough to discard for the desired accuracy. A model with sparse coefficients can have many potential predictors but relatively few active ones. The location of the active coefficients is unknown, so estimating a sparse vector still entails a multiple-comparison problem: among many candidates some look active by luck alone ([week 4](week4.html#multiple)). The maximum bound earlier explains why the logarithm of the ambient coordinate count often appears in simultaneous noise control.

:::quiz
You add many exact duplicates of a useful feature and assume that averaging them reduces variance like independent measurements. What is wrong?
- [x] The duplicated noise is perfectly dependent. :: Variance of the average includes covariance terms, so duplicates do not create independent information.
- [ ] Averages cannot reduce variance under any model. :: Independent measurements with finite variance can have a much smaller average variance.
- [ ] Duplicated measurements always have zero variance. :: They retain the variance of the original feature, even though they coincide.
- [ ] Duplication makes the feature's mean vanish. :: The average of identical copies equals the original variable and keeps its original mean.
:::

:::quiz
For independent observations all taking values in the same fixed interval $[0,1]$, you increase the number of observations while holding a positive tolerance on their average fixed. What does Hoeffding's inequality predict?
- [ ] The bound increases because there are more opportunities for an extreme individual value. :: The event concerns the average, so independence strengthens its concentration rather than producing a maximum effect.
- [x] The upper bound decreases exponentially in sample size. :: Substitution of the sum threshold equal to sample size times tolerance gives a negative exponent proportional to sample size.
- [ ] The error is exactly equal to the bound. :: The inequality allows conservative upper bounds, as the binomial experiment demonstrates.
- [ ] The average must have a normal distribution. :: Bounded independent variables satisfy the bound without any normal distribution assumption.
:::

:::quiz
You repeatedly draw independent Gaussian vectors and record their normalised lengths. The interval containing most observed lengths becomes narrower with dimension. What should you expect of their unnormalised lengths?
- [ ] A decreasing expected length. :: The natural scale increases with dimension even though the relative variation decreases.
- [ ] All unnormalised lengths equal zero. :: The Gaussian coordinates remain nondegenerate, and their squares accumulate in the squared length.
- [x] A length on the scale of the square root of dimension. :: The normalised length approaches one, so reversing the normalisation gives the growing radius.
- [ ] Identical directions in successive draws. :: Radius concentration does not constrain directions, which remain independent and uniform in this model.
:::

:::quiz
You obtain a random projection preserving distances between all training points but then deliberately choose a vector in the null space of the projection. Why might its distance from zero be completely lost?
- [ ] The union bound requires independent pairwise events. :: The union bound holds for dependent events and the original finite-set guarantee remains valid.
- [ ] The projection matrix must have positive entries. :: Gaussian matrices contain both signs, and the argument relies on their centred normal entries.
- [ ] The projection theorem promises preservation of every vector. :: The guarantee concerns a fixed finite set and does not control all vectors in the ambient space.
- [x] The new vector was selected using the projection itself. :: Its dependence on the matrix violates the fixed-vector premise, and a nontrivial null space exists whenever the map reduces dimension.
:::

## Practice: project and measure the damage {#workshop opt}

Extra practice, about 45 minutes. Nothing is handed in.

The claim is that a random projection keeps all distances in a finite set of points.

```bash
uv run python labs/prep_highdim.py
```

1. **Predict.** Run the starter. It counts zero violations, and its ratios are far from one. Why can both not be right?
2. **Repair.** Compute the sufficient dimension, scale the matrix, and count every pair outside the tolerance.
3. **Check.** The number of tested distances must equal the number of unordered pairs of points. Compare the sufficient dimension with the dimensions where violations disappear in practice.

A worked version runs from the project root with `python ../reference/prep_highdim.py`.

:::grad
Derive the two chi-squared Chernoff exponents without the quadratic relaxation and compute the sufficient projection dimension using the sharper bound. Explain why a union bound remains valid despite dependence among pairwise distances.
:::

## Key terms {#terms ref}

:::cards
- Tail probability :: Probability of an observation beyond a given threshold.
- Markov bound :: Upper bound using the mean of a nonnegative random variable.
- Chebyshev bound :: Upper bound on absolute deviation using variance.
- Moment generating function :: Expected exponential of a random variable.
- Chernoff bound :: Exponential Markov bound optimised over its parameter.
- Hoeffding's lemma :: Quadratic exponential moment bound for bounded variables.
- Hoeffding's inequality :: Exponential deviation bound for sums of independent bounded variables.
- Sub-Gaussian :: Centred variable whose exponential moment is bounded by a centred normal exponential moment.
- Union bound :: Sum of event probabilities bounds the probability of their union.
- Variance proxy :: Parameter in a sub-Gaussian exponential moment bound.
- Chi-squared variable :: Sum of squares of independent standard normal variables.
- Concentration :: A random quantity lies within a specified region with high probability.
- Rotational invariance :: A distribution is unchanged under orthogonal transformations.
- Boundary shell :: Region within a specified thickness of a boundary.
- Random projection :: Linear map with randomly generated coefficients that reduces dimension.
- Johnson-Lindenstrauss lemma :: Finite-set distance preservation with logarithmic dependence on set size.
- Aspect ratio :: Ratio of feature dimension to sample size.
- Marchenko-Pastur law :: Limiting noise eigenvalue distribution for suitable random covariance matrices.
- Intrinsic dimension :: Effective number of degrees of freedom of structured observations.
- Sparsity :: A representation with few nonzero or substantially important coordinates.
:::
