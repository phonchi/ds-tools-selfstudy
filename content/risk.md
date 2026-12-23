# Risk, regularisation and selection

A model that fits the training data perfectly may be a poor predictor of new observations. You need a mathematical language for the difference between fitting and predicting. In this chapter you will define loss and risk, derive the best predictor under squared error and classification loss, and understand why restrictions on a model can improve prediction. You will connect linear regression, ridge, lasso and principal component analysis through linear algebra. Work through the calculations using recorded bridge counts and independent simulated data. When a theorem uses an idealised sampling law, write that assumption beside the result. It will help you recognise which conclusions transfer to a real forecasting problem and which require further evidence.

## What are you trying to minimise? {#loss}

Suppose you want to predict a recorded bridge count from the hour of day. You can fit a line to numbers representing hours, but the line may miss the shape of the traffic pattern. You can instead predict the average for each hour. Before deciding which prediction is better, specify how errors are measured. Large errors may be especially costly, or you may care only about whether a threshold is exceeded. The choice of loss determines the meaning of the optimal prediction.

:::definition Loss and risk
A loss $\ell(y,a)$ is a nonnegative measurable function of an outcome $y$ and an action $a$. For a measurable predictor $f$ and a joint law of features and outcomes $(X,Y)$, its risk is
$$R(f)=E[\ell(Y,f(X))].$$
For a realised training sample $D=((X_i,Y_i))_{i=1}^n$, empirical risk is
$$\hat R_D(f)=\frac1n\sum_i\ell(Y_i,f(X_i)).$$
:::

A risk is a population quantity. It includes the probability of each kind of observation, as well as the loss incurred there. If you change the distribution of observations, you change the risk even when the predictor stays fixed. In traffic forecasting, you might weight rush hours more because an error then has larger consequences. Such a choice must be explicit, because a model that wins under one weighting can lose under another.

Empirical risk is a computable estimate of risk for a fixed predictor when observations are independent and identically distributed (iid) from the target law. Its expectation equals the risk whenever the loss is integrable. If you choose the predictor by minimising the same empirical risk, this expectation argument no longer applies. The predictor is then a function of the sample used to evaluate it.

```python run
import numpy as np
import pandas as pd
from src.bridge import load_hourly
rng = np.random.default_rng(2027)
d = load_hourly().dropna(subset=["total"])
hours = d.timestamp.dt.hour.to_numpy()
y = d.total.to_numpy()
idx = rng.choice(len(y), size=500, replace=True)
average = y[idx].mean()
hour_mean = d.groupby(d.timestamp.dt.hour).total.mean().to_numpy()
print("constant population MSE",np.mean((y-average)**2))
print("hour population MSE",np.mean((y-hour_mean[hours])**2))
```

Here the population is the set of retained records with equal probability for each row. We can compute its risk exactly for any fitted predictor. The hour means use the whole population and act as a theoretical benchmark for predictors using the hour feature. The sample mean uses a finite random training sample. If you wanted an honest practical comparison of two training algorithms, both would have to be fitted using comparable training information. The benchmark is accessible here because this is a finite population experiment, not future forecasting.

:::theorem Bayes predictor for squared loss
If $EY^2<\infty$, the conditional mean $m(X)=E[Y\mid X]$ minimises squared-loss risk over measurable predictors. For any square-integrable predictor,
$$R(f)=E[\operatorname{Var}(Y\mid X)]+E[(m(X)-f(X))^2].$$
The minimiser is unique up to almost sure equality.
:::
:::proof
Write $Y-f(X)=(Y-m(X))+(m(X)-f(X))$. Expand the square. The cross term has expectation zero because, conditional on $X$, the first factor has mean zero and the second is known. The last term is nonnegative and vanishes exactly when $m(X)=f(X)$ almost surely. Predictors with infinite risk cannot improve on this finite minimum.
:::

The first term is sometimes called irreducible error relative to the available features. It depends on which features are available. If you observe additional information before making the prediction, the conditional mean and conditional variance can change. An hour-only predictor cannot distinguish a rainy working day from a sunny weekend at the same hour. A suitable extra feature could reduce the average conditional variance. A feature observed after the prediction time cannot be used in this way for forecasting.

:::widget risk-bayes Choosing an action under squared loss
Move the predicted value for a simulated conditional outcome distribution. See the weighted squared errors grow on both sides of the conditional mean.
:::

For classification, suppose $Y$ takes values in a finite label set. Under zero-one loss, a correct prediction incurs zero loss and an incorrect prediction incurs unit loss. The risk is the error probability. The best action given a feature value is the most probable label, even if its probability is far from certainty.

:::theorem Bayes classifier
Let $\eta_j(X)=P(Y=j\mid X)$ for finitely many classes. With zero-one loss a Bayes classifier chooses a label attaining $\max_j\eta_j(X)$. Its risk is $E[1-\max_j\eta_j(X)]$.
:::
:::proof
Conditional on $X$, predicting label $j$ gives expected loss $P(Y\ne j\mid X)=1-\eta_j(X)$. Minimising this expression means maximising $\eta_j(X)$. A measurable rule can break ties by choosing the first maximising label in a fixed order. Total expectation gives the unconditional risk.
:::

A costly false negative may justify a different loss. For binary classification with false positive cost $c_0>0$ and false negative cost $c_1>0$, predicting success has conditional risk $c_0(1-\eta)$ and predicting failure has risk $c_1\eta$. Thus predict success when $\eta\ge c_0/(c_0+c_1)$, allowing either action at equality. Accuracy alone ignores those different consequences.

:::exercise A traffic threshold
Treat counts above the recorded population mean as successes. Compute the optimal hour-only classification rule under zero-one loss and compare it with the best constant classification.
---solution---
```python run
labels = y > y.mean()
eta = pd.Series(labels).groupby(hours).mean().to_numpy()
pred = eta[hours]>=.5
print("conditional probabilities",np.round(eta,2))
print("hour error",np.mean(pred!=labels))
print("constant error",min(labels.mean(),1-labels.mean()))
```
Each hour chooses the more probable label in the recorded population. The weighted sum of conditional error probabilities equals the overall error. The constant predictor ignores hour, so its best risk cannot be lower. In a deployment experiment the conditional probabilities would need estimating from training data, and future traffic may have a different distribution.
:::

:::quiz
Suppose the true conditional probability of success is .4. False negatives cost more than false positives by enough to put the optimal threshold below .4. Which action minimises conditional expected cost?
- [ ] Predict failure because probability is below .5. :: That threshold minimises symmetric zero-one loss, which is different from the specified cost.
- [x] Predict success. :: The conditional cost of missing a success now exceeds that of predicting success incorrectly.
- [ ] Predict the probability as a class label. :: The action space is binary and a probability is information used to choose an action.
- [ ] Ignore probability and predict the common class. :: Overall class frequency discards conditional information and the specified costs.
:::

## Empirical minimisation and excess risk {#erm}

You may choose any curve to predict the count from the hour. The curve that fits your days best goes through every point and is useless tomorrow. So the *collection* of curves that you allow matters as much as the fit.

When the population law is unknown, a usual strategy is to choose a collection of candidate predictors and minimise empirical risk. A collection $\mathcal H$ is called a hypothesis class. It might contain constant functions, polynomials or all linear functions of a chosen feature representation. An empirical risk minimiser (ERM) is any element attaining the minimum on the training sample, when a minimiser exists. The optimisation may have multiple solutions. Risk can differ between them even if training losses agree exactly.

Consider a sample in which certain hours are missing. Their conditional means cannot be estimated by averaging observations within those hours. An implementation must specify how to predict in these cells. It might use the global training mean or a smoothing model borrowing information across neighbouring hours. Each repair corresponds to some assumption about the missing cells. The optimisation objective alone places no penalty on a prediction for an unobserved cell.

```python run
small = rng.choice(len(y),size=30,replace=True)
def fit_hours(indices):
    m = pd.Series(y[indices]).groupby(hours[indices]).mean()
    return m.reindex(range(24)).fillna(y[indices].mean()).to_numpy()
f = fit_hours(small)
print("observed cells",len(np.unique(hours[small])))
print("training",np.mean((y[small]-f[hours[small]])**2))
print("population",np.mean((y-f[hours])**2))
```

A very flexible class can match the training sample even if it contains little information about future observations. Training loss measures fit at points that helped choose the prediction rule. The population calculation tests the fitted rule at all possible feature and outcome pairs in our defined population. The difference between these quantities is a generalisation gap.

:::definition Approximation and estimation error
Assume all relevant population risks are finite and a Bayes predictor $f^*$ and a population risk minimiser $f_{\mathcal H}$ in the chosen class exist. For a fitted predictor $\hat f\in\mathcal H$,
$$R(\hat f)-R(f^*)=[R(f_{\mathcal H})-R(f^*)]+[R(\hat f)-R(f_{\mathcal H})].$$
The terms on the right are approximation error and estimation error, respectively.
:::

Both terms are nonnegative. The first asks how close the best available model class can get to the optimal rule. The second asks how far your actual fitted member is from the best in that class. For a numerical optimiser that stops before attaining the empirical minimum, estimation error may also reflect imperfect optimisation. If population minima are not attained, the decomposition can use finite infima of risk and a fitted predictor of finite risk instead.

With nested classes, the best available population risk cannot increase when you enlarge the class. Estimation error need not decrease, because more possible fits compete on the same noisy sample. This is the central reason that adding features can damage predictions. Estimation error is random through the training sample, so you can also average it over independent training samples. That average is a performance property of a training algorithm.

:::quiz
An hour-only model class gains a separate intercept for each weekday. The original class is contained in the new class. What must happen to the best population risk?
- [ ] It strictly increases. :: The new class still permits the original best rule, so its minimum cannot exceed that risk.
- [ ] It strictly decreases. :: The added features may provide no additional conditional information, resulting in equal minima.
- [x] It cannot increase. :: Inclusion of the original class supplies a feasible rule with the old optimal risk.
- [ ] It equals training risk. :: Population and empirical optimisation involve different distributions, even in a nested class.
:::

:::exercise Separate the errors
For the finite bridge population, compare a constant-class fit and an hour-class fit using the small sample above. Compute approximation and estimation error for each.
---solution---
```python run
bayes = np.mean((y-hour_mean[hours])**2)
constant_best = y.var()
constant_fit = np.mean((y-y[small].mean())**2)
hour_fit = np.mean((y-f[hours])**2)
print("constant",np.round([constant_best-bayes,constant_fit-constant_best],2))
print("hour",np.round([0,hour_fit-bayes],2))
```
The benchmark uses the conditional mean for the available feature, the hour. The best constant is the population mean. The difference between these benchmark risks is approximation error for the constant class. Subtract the appropriate class benchmark from each fitted risk to obtain estimation error. A richer class reduces approximation error here, but its estimates depend on how many training observations land in each cell.
:::

## Bias and variance of a training algorithm {#bias}

You train the same model repeatedly on new samples. At a particular feature value, the predictions vary. Their average may also differ from the Bayes prediction. These are distinct properties of the training rule. A model can have little bias but large variation from sample to sample. Another model can systematically miss the correct curve but have very stable predictions.

Suppose $D$ is a random training sample and $(X,Y)$ is an independent test observation. Let $f_D$ be the fitted predictor. For a fixed test feature value $x$ define $g(x)=E_D f_D(x)$, assuming finite second moments. The bias of the learning algorithm at $x$ is $g(x)-m(x)$, with $m(x)=E[Y\mid X=x]$. The variance at $x$ is the sampling variance of $f_D(x)$ across training sets.

:::theorem Prediction bias-variance decomposition
If the training data are independent of the test pair and all terms are square integrable, then for almost every test feature value $x$,
$$E_{D,Y\mid X=x}(Y-f_D(x))^2
=\operatorname{Var}(Y\mid X=x)+(g(x)-m(x))^2+\operatorname{Var}_D(f_D(x)).$$
Integrating over the test feature distribution gives expected test risk.
:::
:::proof
Write the error as $Y-m(x)+m(x)-g(x)+g(x)-f_D(x)$. Each random deviation has mean zero under the indicated conditional law. Independence of training and test pair makes their product have mean zero too. Expanding the square therefore leaves only the three squared terms.
:::

The first term arises from new outcome noise, the second from systematic displacement of the training algorithm's average prediction, and the third from random displacement of its fitted predictions. This is related to the estimator MSE identity in [probability and inference](inference.html#estimators), with the additional unavoidable outcome noise of prediction.

```python run
grid = np.linspace(-1,1,101)
truth = np.sin(3*grid)
predictions = {degree:[] for degree in [1,3,9]}
for _ in range(400):
    u = rng.uniform(-1,1,25)
    v = np.sin(3*u)+rng.normal(0,.3,len(u))
    for degree in predictions:
        coef = np.polynomial.polynomial.polyfit(u,v,degree)
        predictions[degree].append(np.polynomial.polynomial.polyval(grid,coef))
for degree, rows in predictions.items():
    arr=np.asarray(rows)
    bias2=np.mean((arr.mean(axis=0)-truth)**2)
    variance=np.mean(arr.var(axis=0))
    corrected = bias2 - np.mean(arr.var(axis=0,ddof=1))/len(arr)
    print(degree,np.round([bias2,variance,bias2+variance+.3**2,corrected],3))
```

The test feature distribution here is uniform over the displayed grid. The actual training design is continuously uniform on the interval. Each row in the prediction array is a fitted curve evaluated at the same grid points. The mean across rows estimates the average training rule. Squared differences from the known sine curve estimate integrated squared bias, but have an upward Monte Carlo bias. For $R$ independent fits, $E[(\bar f_R(x)-m(x))^2]=(g(x)-m(x))^2+\operatorname{Var}_D(f_D(x))/R$ when second moments exist. The last printed column subtracts the unbiased sample variance divided by the number of fits. A negative corrected estimate is possible because this noisy difference of estimates need not be nonnegative, even though true squared bias is. Large variation across fits can dominate the uncorrected estimate. Variance across rows estimates the instability of the rule. Adding the known test noise variance gives a Monte Carlo approximation to expected prediction risk on that grid.

:::widget risk-bias Fitting noisy samples
Change polynomial flexibility in the simulated learning experiment. Individual fitted curves and their mean show how the training rule changes across samples.
:::

High-degree polynomials can have very large extrapolation errors close to the edge of the region where observations are sparse. These large errors may dominate the mean across training sets. A median across fits would measure a different quantity, and would not satisfy the displayed mean squared error decomposition. If a simulation is unstable, inspect quantiles of errors as well as means, and state the training design.

:::predict If a fitted curve has zero training error, does its prediction bias vanish?
No. Perfect interpolation only specifies the fitted values on the training features. The average prediction at a fixed new feature may systematically differ from the true conditional mean. Sampling variation may also be large. Check repeated independent training samples against a known simulated conditional mean.
:::

:::quiz
A simulation holds the fitted model fixed and repeatedly generates independent test noise at a single feature value. Which term can it measure directly by taking prediction variance across these repetitions?
- [x] None of the model's sampling variance. :: Its predictions stay fixed; measuring algorithm variance requires varying the training data.
- [ ] The algorithm variance. :: Varying only test noise leaves the fitted function unchanged.
- [ ] The squared bias. :: A variance across outcomes is not the squared difference between average fitted prediction and conditional mean.
- [ ] The approximation error. :: Approximation error requires comparing best population predictors in specified classes.
:::

## A finite-class guarantee {#bound}

How can you quantify the uncertainty caused by searching many candidate predictors? Imagine a collection of rules fixed before seeing the data. Loss is bounded between zero and unity, as for classification error. For a single fixed candidate, the empirical risk is the average of bounded iid random variables. Hoeffding's inequality bounds the chance that the average differs substantially from its expectation. To handle the entire collection, require that every candidate has a good approximation simultaneously.

:::theorem Uniform finite-class bound
Let $\mathcal H$ be a fixed finite nonempty class, and let training observations be iid from the target law. Assume all losses lie in $[0,1]$. For $\epsilon>0$,
$$P\left(\sup_{f\in\mathcal H}|\hat R_D(f)-R(f)|>\epsilon\right)
\le 2|\mathcal H|e^{-2n\epsilon^2}.$$
Consequently with probability at least $1-\delta$, for $0<\delta<1$, every member satisfies
$$|\hat R_D(f)-R(f)|\le\sqrt{\frac{\log(2|\mathcal H|/\delta)}{2n}}.$$
:::
:::proof
For a fixed member the independent bounded losses have common expectation $R(f)$. Hoeffding's inequality bounds the two-sided deviation probability by $2e^{-2n\epsilon^2}$. The event that any member violates the bound is a union over the class. Its probability is at most the sum of the individual probabilities by the union bound. Substitute the displayed radius so that this sum equals $\delta$.
:::

On this simultaneous event, the population risk of an empirical minimiser is at most the optimal class risk plus twice the radius. Indeed, first bound its population risk by its empirical risk plus the radius. Then use empirical optimality to replace its empirical risk by that of the population minimiser. Finally bound the latter empirical risk by its population risk plus the radius. This argument remains valid for the selected member because the event already covers all members before selection.

```python run
for n in [100,1000,10000]:
    for size in [10,1000]:
        radius=np.sqrt(np.log(2*size/.05)/(2*n))
        print(n,size,round(radius,3))
```

The radius depends logarithmically on class size. It is an upper bound, and can exceed the range of possible risk differences in small samples. Its purpose is a guarantee under stated assumptions, not a claim that all observed gaps reach this value. For unbounded squared loss the displayed Hoeffding bound does not apply. If you truncate losses you obtain a different risk and must account for the tail you removed.

:::widget risk-bound Search cost
Change the sample size and compare the simultaneous Hoeffding radii for the different fixed candidate counts. Try the smallest sample size and inspect how much the radius grows with the class size.
:::

Why does independence matter? Suppose you evaluate every rule on a single randomly chosen observation and repeat it throughout the training set. The loss average then equals the original loss, whatever the nominal sample size. Hoeffding's independent summand argument cannot give an exponentially decreasing bound in this nominal size. For temporal bridge records, a day or another block may be a more relevant sampling unit. A valid bound for correlated observations needs a separate dependence analysis.

Why must the class be fixed in advance? Build a predictor that memorises every observed input and returns an arbitrary answer elsewhere. On a nonatomic feature distribution, the observed points have probability zero under a fresh draw. For labels that are always success, a memoriser returning success only at observed points has training error zero and population error unity. If after fitting you call the singleton containing this predictor your entire class, the finite-class bound with class size unity would become arbitrarily small. The failure is in the application of the fixed-candidate inequality. The selected predictor is already dependent on the training sample. The class of all such memorisers is infinite and has a uniform generalisation gap of unity in this example. A useful guarantee requires restricting the class or evaluating the fitted predictor independently.

:::quiz
You generate a candidate from the training labels and then apply the bound with class size one. What is missing?
- [ ] A larger confidence level. :: Changing the probability level does not establish independence between a fitted candidate and its evaluation data.
- [ ] A lower training loss. :: The requirement concerns how the class was chosen, regardless of its observed loss.
- [ ] A different random seed. :: Reproducibility of the selection does not make it independent of the training sample.
- [x] A fixed class or a valid independent evaluation. :: The fixed-member deviation inequality cannot be applied as though the selected rule were decided before the data.
:::

:::exercise Design a sample size
Choose the smallest integer sample size making the displayed bound radius at most .05 for a fixed class of a hundred members and failure probability .05.
---solution---
```python run
delta, size, eps = .05,100,.05
required = int(np.ceil(np.log(2*size/delta)/(2*eps**2)))
print(required)
print(np.sqrt(np.log(2*size/delta)/(2*required)))
```
Rearrange the squared radius inequality for sample size and round up, because a fractional observation is impossible. The result is sufficient under iid bounded losses, and the actual radius may be conservative. An ERM excess risk guarantee would use twice this radius, so you would need a smaller radius to guarantee that same tolerance on excess risk.
:::

## Regression as projection {#projection}

You know from linear algebra that $Ax=b$ often has no solution, and that the closest $Ax$ is the projection of $b$ onto the column space of $A$. Fitting a line to data is exactly this problem. You already know the mathematics. Only the words are new.

Linear regression minimises squared training residuals. Write a training design matrix $A$ with rows representing observations and columns representing features. Include a constant column if an intercept is desired. The vector of responses is $y$. A coefficient vector $\beta$ gives fitted response $A\beta$, so every possible fitted response lies in the column space of $A$.

:::theorem Least-squares projection
A least-squares solution minimises $\|y-A\beta\|^2$. Its fitted response is the orthogonal projection of $y$ onto the column space of $A$, and the normal equations are $A^TA\beta=A^Ty$. If $A$ has full column rank, the coefficient vector is unique.
:::
:::proof
Let $p$ be the orthogonal projection onto the column space, which exists because it is a finite-dimensional closed subspace. For any coefficient vector,
$\|y-A\beta\|^2=\|y-p\|^2+\|p-A\beta\|^2$ by orthogonality. The minimum occurs exactly at $A\beta=p$, equivalently $A^T(y-A\beta)=0$. Full column rank makes the map from coefficients to fitted values injective.
:::

```python run
A = np.column_stack([np.ones(len(hours)), np.sin(2*np.pi*hours/24),
                     np.cos(2*np.pi*hours/24)])
coef = np.linalg.lstsq(A,y,rcond=None)[0]
residual = y-A@coef
print("coefficients",np.round(coef,2))
print("residual inner products",np.round(A.T@residual,5))
print("population MSE",np.mean(residual**2))
```

Sine and cosine encode the periodic hour feature. The dot products are close to zero, as required by the normal equations. A residual orthogonal to both feature columns does not imply that it is independent of them or that its conditional mean vanishes. Orthogonality states that the residual has zero linear inner product with the chosen columns. The conditional mean can contain other patterns, for example separate peaks that a single harmonic cannot express.

In the population counterpart of linear regression, the inner product of random variables is $E[UV]$ on square-integrable variables identified up to almost sure equality. The best linear predictor is the projection onto the span of the features in this Hilbert space. The Bayes predictor is the projection onto all square-integrable functions of the observed features. This aligns the geometric and statistical meanings of approximation error: the difference between the corresponding squared residual norms.

Rank deficiency occurs when columns are linearly dependent. For example, including an intercept and a full set of mutually exclusive hour indicators gives a linear dependence because the indicators sum to the intercept. A least-squares fitted vector still exists and is unique, but many coefficient vectors can yield it. Predictions for a new row may differ if it does not obey the same linear relations. Therefore you need to know which solution your numerical method returns.

:::quiz
Your centred training matrix has duplicate columns. What is unique in ordinary least squares?
- [ ] Every coefficient. :: Duplicated features allow coefficients to trade off without changing their combined contribution.
- [x] The fitted training response. :: Orthogonal projection onto the column space is unique even when coefficient representations are not.
- [ ] All extrapolated predictions on arbitrary rows. :: Rows outside the observed linear constraints can distinguish different coefficient solutions.
- [ ] The inverse of the Gram matrix. :: Duplicate columns make the Gram matrix singular, so its ordinary inverse does not exist.
:::

## Ridge and lasso {#regularisation}

Two nearly identical features can create a direction in coefficient space that changes the fitted training response very little. Noise in the responses can then cause large movement along this direction. The least-squares objective does not discourage large coefficients when the residual barely changes. Regularisation adds a penalty or constraint to prefer certain solutions.

Use the convention that ridge minimises $\|y-A\beta\|^2+\lambda\|\beta\|_2^2$, with $\lambda>0$. This is the sum of squared errors convention. If instead you divide the first term by sample size, the equivalent penalty coefficient has to be divided by sample size as well. When fitting an intercept you often centre the features and response, fit slopes with a penalty, and recover the intercept separately. The derivations below penalise every displayed coefficient, so apply them directly to centred problems without an intercept column.

:::theorem Ridge solution and singular directions
For any real design matrix and $\lambda>0$,
$$\hat\beta_\lambda=(A^TA+\lambda I)^{-1}A^Ty.$$
With a compact singular value decomposition $A=U\operatorname{diag}(s_j)V^T$ over positive singular values, it equals
$$\sum_j\frac{s_j}{s_j^2+\lambda}v_j u_j^Ty.$$
:::
:::proof
The gradient divided by the common factor is $(A^TA+\lambda I)\beta-A^Ty$. The matrix is positive definite because $v^T(A^TA+\lambda I)v=\|Av\|^2+\lambda\|v\|^2>0$ for nonzero $v$. Thus the stationary point is the unique minimiser. Substituting the singular vector relations gives the displayed representation, with zero coefficient along any null-space direction.
:::

The minimum-norm least-squares coefficient in singular direction $v_j$ is $u_j^Ty/s_j$. Ridge multiplies it by $s_j^2/(s_j^2+\lambda)$, a number between zero and unity. Small singular values receive stronger relative shrinkage. This reduces amplification of noise from poorly identified directions. It also shrinks a real signal in those directions and induces bias. The relative scale of the columns determines which directions are costly in the penalty.

```python run
u = rng.normal(size=80)
B = np.column_stack([u,u+.02*rng.normal(size=len(u))])
target = u+rng.normal(0,.3,len(u))
U,s,Vt = np.linalg.svd(B,full_matrices=False)
print("singular values",s)
for lam in [0,.1,1,10]:
    beta=Vt.T@((s/(s*s+lam))*(U.T@target))
    print(lam,np.round(beta,3),round(np.mean((B@beta-target)**2),4))
```

Notice how the coefficient vector can change substantially while training error changes less. The two near-duplicate features identify their common direction much more strongly than their difference. If future features are generated with a different correlation structure, that difference direction could become more important. This is another reason to evaluate predictions under a distribution matching the intended application.

Lasso uses the sum of absolute coefficient values rather than the sum of squares. With the convention $\tfrac12\|y-A\beta\|^2+\lambda\sum_j|\beta_j|$, it can set coefficients exactly to zero. The differentiability of the penalty matters: the absolute value has a corner at zero and a range of subgradients there. A subgradient is a slope of a supporting line to a convex function.

:::theorem Soft thresholding
Assume $A^TA=I$. For $\lambda\ge0$ the lasso solution has coordinates
$$\hat\beta_j=\operatorname{sign}(z_j)\max(|z_j|-\lambda,0),\qquad z=A^Ty.$$
:::
:::proof
Expand the squared residual. Up to a constant the objective is the sum of scalar objectives $\tfrac12(\beta_j-z_j)^2+\lambda|\beta_j|$. For a positive solution its derivative vanishes at $z_j-\lambda$, feasible when $z_j>\lambda$. For a negative solution the derivative vanishes at $z_j+\lambda$, feasible when $z_j<-\lambda$. At zero, the subgradient condition is $0\in-z_j+\lambda[-1,1]$, equivalent to $|z_j|\le\lambda$. Convexity and strict quadratic curvature give the unique solution.
:::

:::widget risk-geometry Penalty geometry
Change the penalty strength for a simulated orthonormal design. The circular loss contours touch the ridge circle or lasso diamond; try increasing the penalty until the lasso solution reaches an axis.
:::

In more general designs the residual quadratic contains cross terms, so applying the soft threshold directly to $A^Ty$ is generally incorrect. Iterative methods can use coordinate updates, but they must account for other current coefficients and column scales. Correlated features may make lasso support unstable: one member of a correlated group can replace another with little change in risk. Selecting a variable therefore does not establish that variable as a cause or as the only useful predictor.

```python run
Q,_ = np.linalg.qr(B)
z = Q.T@target
for lam in [0,.2,1,5]:
    lasso=np.sign(z)*np.maximum(abs(z)-lam,0)
    ridge=z/(1+lam)
    print(lam,np.round(lasso,3),np.round(ridge,3))
```

Here the orthonormal coordinates were constructed from the original features by a change of basis. Sparsity in those coordinates is sparsity in a rotated representation. It need not correspond to choosing a subset of the original variables. Unlike the Euclidean norm, the sum of absolute values is not invariant under general orthogonal changes of coordinates. This makes the choice of representation particularly important for lasso.

:::exercise Check a threshold solution
Take the orthonormal design above and verify the subgradient condition for the lasso solution at penalty .2.
---solution---
```python run
lam=.2
beta=np.sign(z)*np.maximum(abs(z)-lam,0)
gradient=Q.T@(Q@beta-target)
nonzero=beta!=0
print(np.allclose(gradient[nonzero],-lam*np.sign(beta[nonzero])))
print(np.all(abs(gradient[~nonzero])<=lam+1e-10))
```
For nonzero coefficients the penalty has a unique derivative, so the two derivatives must cancel. At zero the negative quadratic gradient must lie inside the penalty's subgradient interval. Together these are sufficient conditions for optimality of this convex objective. An empty set of zero coefficients satisfies the second check automatically.
:::

:::quiz
A ridge penalty changes from a small positive value to a much larger one. Which statement is justified by the singular value formula?
- [ ] Every fitted coefficient grows in absolute value. :: Each singular coordinate is multiplied by a decreasing positive shrinkage factor.
- [ ] Training error must decrease. :: The less penalised fit is closer to the unconstrained least-squares minimiser.
- [x] Every singular-coordinate magnitude is nonincreasing. :: The factor shrinks monotonically with the penalty, with zero coordinates remaining zero.
- [ ] Every original feature coefficient is exactly zero. :: Ridge generally approaches zero continuously and does not perform exact variable selection at a finite penalty.
:::

## Choosing complexity and interpreting selection {#selection}

Every method has a setting that makes it more or less flexible. If you choose the setting with the best test score and then report that same score, you have used the exam to prepare for the exam.

The penalty parameter controls the compromise between fitting and restriction. In real data you do not know the population risk for each parameter, so you estimate it using held-out observations. Cross-validation (CV) repeatedly fits a candidate on a training subset and evaluates it on the complementary validation subset. Aggregate the validation losses across folds. The split scheme defines what kind of prediction the estimate addresses. A random split of adjacent hours can make a forecasting task look easier than prediction on genuinely future dates.

See [week 5](week5.html#cv) for validation procedures and [feature selection](week5.html#selection) for how leakage can enter through preprocessing. Any fitted transformation or screening procedure must be computed within each training fold, including scaling, feature selection and principal component directions. The validation observations should enter only after the candidate pipeline has been fitted. Choosing a penalty from these scores introduces selection at the validation level. Assess the selected procedure on an independent test set or use an outer validation loop when estimating its performance.

```python run
# Independent simulated regression data, fixed folds.
X = rng.normal(size=(100,12))
response = X[:,0]+rng.normal(size=len(X))
folds = np.array_split(rng.permutation(len(X)),5)
penalties = np.array([.01,.1,1,10,100])
scores=[]
for lam in penalties:
    errors=[]
    for val in folds:
        tr=np.setdiff1d(np.arange(len(X)),val)
        fit=np.linalg.solve(X[tr].T@X[tr]+lam*np.eye(X.shape[1]),X[tr].T@response[tr])
        errors.append(np.mean((response[val]-X[val]@fit)**2))
    scores.append(errors)
scores=np.array(scores)
avg=scores.mean(axis=1)
se=scores.std(axis=1,ddof=1)/np.sqrt(scores.shape[1])
best=avg.argmin()
eligible=penalties[avg<=avg[best]+se[best]]
print(np.round(np.column_stack([penalties,avg,se]),3))
print("minimum",penalties[best],"one-SE",eligible.max())
```

The one-standard-error rule selects the simplest candidate whose mean validation loss is within an estimated standard error of the minimum mean validation loss. Here larger penalty means stronger shrinkage, so choose the largest eligible penalty in the grid. The standard error is taken at the minimum-loss candidate in this convention. This is a heuristic for preferring a more restricted model when validation differences are small. Fold losses are dependent because their training sets overlap, so dividing their sample standard deviation by the square root of fold count is a rough convention rather than an exact confidence interval. A different split or penalty grid may give a different choice.

:::quiz
You select a penalty using CV and report the smallest CV loss as an unbiased estimate of the selected model's new-data risk. Which issue matters?
- [x] Selection favours candidates with lucky validation errors. :: A separate test evaluation or outer validation loop is needed to assess the selection procedure honestly.
- [ ] Validation losses always exceed test losses. :: Their relation depends on sample variation, training sizes and distribution, with no universal ordering.
- [ ] The penalty must be negative. :: Regularisation uses a nonnegative penalty; the problem is reuse of validation evidence.
- [ ] CV cannot compare different penalties. :: Comparing candidate pipelines is a normal use of CV when their validation folds are appropriately preserved.
:::

Feature selection and statistical inference are related but have different targets. Suppose you regress a response on many noise columns, choose the column with the largest absolute sample correlation, then fit a single-variable regression and quote its ordinary t-test p-value. The usual t reference distribution assumes the model or tested coefficient was specified independently of the same outcome noise. Selection deliberately chooses a large association, so the reference distribution of the selected statistic changes.

```python run
from scipy import stats
# Under independent Gaussian columns and outcome, individual slope tests are exact.
minp=[]
for _ in range(500):
    predictors=rng.normal(size=(40,20))
    outcome=rng.normal(size=40)
    xc=predictors-predictors.mean(axis=0)
    yc=outcome-outcome.mean()
    corr=xc.T@yc/np.sqrt((xc*xc).sum(axis=0)*(yc@yc))
    t=abs(corr)*np.sqrt(38/(1-corr*corr))
    minp.append((2*stats.t.sf(t,38)).min())
print("selected rejection proportion",np.mean(np.array(minp)<.05))
```

Every column is independent of the response in the simulation. The apparent evidence from the selected p-value is therefore an artefact of search. The remedy depends on the inferential target. You could prespecify the candidate family and control family-wise error, split data into a selection part and an inference part, or use a method designed for selective inference with a specified selection mechanism. Merely refitting the selected model on the same observations leaves the selection effect intact. Even with independent inference data, the regression coefficient is an association in the chosen model and not automatically a causal effect.

## Principal components and interpolation {#pca}

The temperature at noon and the temperature at 3 pm say almost the same. A table with many such columns is wide and contains little. You would like a few new columns that keep most of the variation. The answer is a problem about eigenvectors.

Principal component analysis (PCA) chooses orthogonal feature directions along which projected observations have high variance. It does not use the response. Begin with a centred data matrix $C$ whose rows have mean zero across observations for each feature. Use the empirical covariance $S=C^TC/n$. For a unit vector $v$, the projected scores $Cv$ have empirical mean zero and empirical variance $v^TSv$. Without the unit constraint we could increase variance just by multiplying the vector by a large constant.

:::theorem Leading principal component
For symmetric positive semidefinite $S$, the maximum of $v^TSv$ subject to $v^Tv=1$ is the largest eigenvalue. Any unit vector in its eigenspace attains the maximum. Subsequent components maximise projected variance subject to orthogonality to previous component directions.
:::
:::proof
Choose an orthonormal eigenbasis with eigenvalues $\lambda_1\ge\lambda_2\ge\cdots\ge0$. Write the unit vector as $\sum_j a_jv_j$ with $\sum_j a_j^2=1$. Then $v^TSv=\sum_j\lambda_ja_j^2\le\lambda_1$. Equality holds exactly when all weight lies in the leading eigenspace. Restricting to the orthogonal complement of chosen eigenvectors yields the same argument for each subsequent direction.
:::

```python run
C=d[["nb","sb"]].to_numpy(dtype=float)
C=C-C.mean(axis=0)
S=C.T@C/len(C)
eig,vec=np.linalg.eigh(S)
print("covariance eigenvalues",np.round(eig,2))
print("leading direction",np.round(vec[:,-1],3))
print("explained fraction",eig[-1]/eig.sum())
scaled=C/C.std(axis=0)
print("scaled eigenvalues",np.linalg.eigvalsh(scaled.T@scaled/len(C)))
```

The sign of a component direction is arbitrary: its negative gives identical variance. If eigenvalues tie, the eigenbasis within their eigenspace need not be unique. For a centred matrix the singular values satisfy $\lambda_j=s_j^2/n$. Consequently PCA can be computed directly from a singular value decomposition without explicitly forming the covariance matrix.

Scaling alters the geometric problem. A feature measured in larger units may dominate the covariance, even when its variation has little practical importance. Standardising each nonconstant column to unit variance gives a correlation-matrix PCA. It is appropriate when equal marginal variance weights represent the intended question. Constant columns cannot be divided by their standard deviations. For forecasting, centring and scaling parameters must be fitted on the training data and applied to the test data.

PCA retains directions of large feature variation; it may discard a low-variance direction that predicts the outcome very well. For example, the small difference between two near-duplicate measurements may contain the signal. A classifier or regression model trained on only the leading component could lose that information. Decide the number of components using a criterion matching your goal, and include the PCA transform inside the validation pipeline.

:::quiz
You multiply one feature column by a large positive unit conversion factor before covariance PCA. What can happen?
- [ ] Every direction stays identical. :: Covariance PCA depends on scale, and unit conversion changes both variance and covariances.
- [ ] The response determines the new component. :: PCA uses only feature variation in the given formulation.
- [ ] The rank must decrease. :: Multiplication by a nonzero factor is invertible and preserves matrix rank.
- [x] The leading direction can change. :: Variance maximisation now weights the rescaled coordinate differently.
:::

The classical intuition about complexity says that prediction error may first fall and then rise as you add parameters. In some modern learning settings a further decline occurs beyond the interpolation threshold, called double descent. This is a possible behaviour, not a universal law. It depends on the data model, optimisation rule, noise and feature representation.

```python run
# Independent Gaussian features, null signal, unit noise.
dims=[5,15,25,29,30,31,35,45,60,100]
n=30
for p in dims:
    risks=[]
    train=[]
    for _ in range(100):
        A=rng.normal(size=(n,p))
        target=rng.normal(size=n)
        beta=np.linalg.lstsq(A,target,rcond=None)[0]
        train.append(np.mean((A@beta-target)**2))
        # Exact conditional test risk for independent N(0,I) features.
        risks.append(1+beta@beta)
    print(p,round(np.median(train),5),round(np.median(risks),3))
```

The signal is zero in this experiment. For an independent standard Gaussian test feature and independent unit-variance noise, the risk conditional on the fitted coefficient is unity plus its squared Euclidean norm. The least-squares solver yields the minimum Euclidean norm solution in the underdetermined case through the pseudoinverse. Near the interpolation threshold, a small singular value can make the coefficients enormous. With abundant extra independent Gaussian columns, the minimum-norm rule can distribute its fit across more directions, reducing coefficient norm. We report medians because near singular designs can produce extremely heavy-tailed risks across repetitions. The median is not the expected risk used in the bias-variance identity. The experiment suggests a mechanism in this controlled model; it does not establish that adding arbitrary bridge features improves forecasting.

:::predict Once the training residual is zero, can the test risk still change as more columns are added?
Yes. Many coefficient vectors may interpolate the same labels. The minimum-norm solution changes when the design gains columns, and the test law determines how those changes affect new predictions. Zero training residual only certifies interpolation.
:::

:::exercise Check the conditional risk formula
For a fitted coefficient from the simulation, generate an independent test sample and compare its average squared error with the formula.
---solution---
```python run
Xt=rng.normal(size=(10000,len(beta)))
yt=rng.normal(size=len(Xt))
print("test estimate",np.mean((yt-Xt@beta)**2))
print("conditional risk",1+beta@beta)
```
Conditional on the training data the coefficients are fixed. The independent test feature has identity covariance and mean zero, so its linear prediction has mean zero and variance equal to the squared coefficient norm. The independent response contributes unit variance and zero covariance with the prediction. The empirical test estimate fluctuates around this conditional risk. No new fitting is performed on the test sample.
:::

## Practice: choose a ridge penalty {#workshop opt}

Extra practice, about 45 minutes. Nothing is handed in.

```bash
uv run python labs/prep_risk.py
```

1. **Predict.** Which observations leak into the starter's ridge fits? Run it before you edit. Explain why a validation score can look too good when the same observations were used for the fit.
2. **Repair.** Fit on the training part only, then add the one-standard-error rule: choose the strongest penalty whose mean loss is within one standard error of the best.
3. **Check.** Run seeds 2027 and 2028. With the repaired fit, the first selects penalty 10 under either rule. The second gives 10 for the smallest loss and 100 for the one-standard-error rule. The standard error over folds is a heuristic, because the folds share training data.

:::grad
Given $Y=A\beta+\varepsilon$, assume $E(\varepsilon\mid A)=0$ and $\operatorname{Cov}(\varepsilon\mid A)=\sigma^2I$. Derive the conditional bias and covariance of ridge. Put $M=A^TA+\lambda I$ with $\lambda>0$. Then
$$\hat\beta=M^{-1}A^TA\beta+M^{-1}A^T\varepsilon.$$
Taking conditional expectations yields bias $-\lambda M^{-1}\beta$, since $M^{-1}A^TA=I-\lambda M^{-1}$. Taking conditional covariances yields $\sigma^2M^{-1}A^TAM^{-1}$. In each positive singular direction $v_j$, the squared bias is $(\lambda/(s_j^2+\lambda))^2(v_j^T\beta)^2$ and the variance is $\sigma^2s_j^2/(s_j^2+\lambda)^2$. Add these over positive singular directions and include $\|P_{\ker A}\beta\|^2$, the full squared bias of the null-space component, which ridge estimates as zero. This gives conditional expected squared coefficient error. No Gaussian feature law is needed for the conditional calculation.
:::

## Common mistakes {#mistakes}

A low training error measures how well the fitted function represents the realised training observations. It may be evidence of flexibility, but prediction requires a test law and separate evaluation. Ask whether the rows used in the reported error could influence any part of training, including choosing the feature representation and tuning the penalty. If they could, the reported error is a property of the fit and search procedure on those observations.

A coefficient can be small because the feature has large units, because regularisation shrinks it, or because another correlated feature substitutes for it. Reading coefficient magnitude as feature importance without examining these possibilities can confuse the geometry of the penalty with the scientific meaning of the variable. If a lasso solution changes support across splits but prediction stays stable, the selected set may not be well identified by the data. Report that instability.

A principal component with high explained feature variance need not have high predictive value. Likewise a feature with a tiny marginal variance can be highly informative. The feature covariance matrix and the joint distribution with the outcome address different questions. When evaluating a dimension reduction method, decide whether the criterion is reconstruction error or prediction loss before choosing a component count.

A theoretical bound is useful only for its stated class and sampling law. In practice you often choose a class after inspecting data. Counting only the final retained predictors understates the search involved. A bound that covers a data-dependent procedure may require a complexity measure for the complete set of possible outputs or independent evaluation data. For time-dependent observations, independence is another substantive requirement. Check which observations can reasonably be regarded as fresh draws.

:::quiz
A squared-loss predictor is replaced by the true conditional mean. Which part of its population risk can remain positive?
- [ ] The squared distance from that conditional mean. :: The replacement equals the conditional mean, so the squared distance vanishes.
- [ ] Estimation error relative to the Bayes rule. :: The fitted function is stipulated to be the Bayes rule, so this difference is zero.
- [x] Average conditional variance. :: Outcomes can still vary within a feature cell, even when its optimal prediction is known exactly.
- [ ] A penalty on the size of the coefficients. :: Population squared-loss risk here contains no coefficient penalty.
:::

:::quiz
An empirical minimiser searches a fixed finite class with bounded loss on iid data. The simultaneous deviation radius is r. What excess risk relative to the best class member is guaranteed on the event?
- [x] At most twice r. :: Apply the deviation bound to the selected rule and the optimal population rule, with empirical optimality between the two.
- [ ] At most r for every class. :: This ignores the second deviation when replacing the population optimum's empirical loss by its risk.
- [ ] Exactly zero. :: Empirical optimisation does not necessarily find the population minimiser.
- [ ] At most $r/|\mathcal H|$. :: The simultaneous deviation bound permits errors on both the selected and optimal rules, so dividing the radius by class size has no justification.
:::

:::quiz
Your CV pipeline computes PCA once on all feature rows before splitting. What repair matches the intended prediction experiment?
- [ ] Keep PCA fixed because it never reads labels. :: Test feature statistics can still influence the fitted representation, which changes the evaluated training procedure.
- [ ] Choose components using the validation outcomes before splitting. :: This introduces additional outcome-dependent selection into every fold.
- [ ] Remove the response from the final test set. :: Feature leakage occurs before evaluation and removing labels does not correct it.
- [x] Fit PCA separately inside each training fold. :: The held-out features must be transformed using directions learned only from that fold's training features.
:::

:::quiz
A polynomial training rule shows higher variance at an endpoint than at the centre. What does this mean in the repeated-fit experiment?
- [ ] The endpoint outcomes must have greater noise variance. :: Variation of fitted coefficients can produce unequal prediction variance even with constant outcome noise.
- [x] Predictions vary more there across training samples. :: The decomposition defines algorithm variance at a fixed feature value over repeated training sets.
- [ ] The true conditional mean is necessarily farther from zero. :: The magnitude of the target mean does not determine the variability of a fitted prediction.
- [ ] The average fitted rule is necessarily biased there. :: Bias concerns systematic displacement of the average prediction, separate from its sampling spread.
:::

## Key terms {#terms ref}

:::cards
- Loss :: Numerical cost of a prediction for a realised outcome.
- Risk :: Expected loss under the target joint law.
- Empirical risk :: Average loss on a realised sample.
- Bayes predictor :: A measurable predictor minimising population risk.
- Conditional mean :: Optimal action for squared loss.
- ERM :: A minimiser of empirical risk over a specified class.
- Approximation error :: Best class risk minus Bayes risk.
- Estimation error :: Fitted risk minus best class risk.
- Bias :: Difference between average fitted prediction and conditional mean.
- Algorithm variance :: Variation of fitted predictions across training samples.
- Generalisation gap :: Difference between population and empirical risk.
- Orthogonal projection :: Closest point in a closed linear subspace.
- Ridge :: Squared Euclidean coefficient penalty.
- Lasso :: Sum of absolute coefficient values penalty.
- Soft thresholding :: Shrinkage towards zero with an interval mapped exactly to zero.
- Cross-validation :: Repeated held-out evaluation of a training procedure.
- One-standard-error rule :: Prefer a simpler model within an estimated standard error of the CV minimum.
- PCA :: Orthogonal directions maximising successive projected variances.
- Interpolation :: Exact fit to the training responses.
- Double descent :: Possible test-risk decline beyond an interpolation peak.
:::
