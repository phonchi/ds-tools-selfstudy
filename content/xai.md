# Explaining models

### What you will be able to do

Say which question an explanation answers before you compute it. Read a linear model and a small tree directly. Compute permutation importance, partial dependence and Shapley values by hand on a case small enough to check, then with a library on a model of daily bridge totals. For each method, state what it averages over, and show how correlated features, a random seed or a confounder can make a tidy explanation misleading.

Work from the top: every Python example continues the same session. Predict before you open a hidden answer. The page takes about 90 minutes. If permutation importance is new to you, read [Which feature does the model use?](week5.html#importance) first.

## What question does an explanation answer? {#question}

This page is useful when you must defend a number from a model to a person who did not build the model. A **model** here is a function, fitted to old data, that turns known inputs into a guess ([What is a model?](week5.html#model)).

Later on this page you will fit a model that predicts the daily total of the Fremont Bridge counter from the weather and the day of the week. For Monday 25 August 2025 it predicts 4837. The counter recorded 3832 that day. Somebody asks: "Why?"

That one word hides at least four different questions.

| Question | About | Scope | A tool that can answer it |
|---|---|---|---|
| Why did the model say 4837 for this day? | the model | local (one prediction) | Shapley values, a local surrogate, a counterfactual |
| Which inputs does the model rely on in general? | the model | global (a population of days) | permutation importance, partial dependence |
| Would the count rise if tomorrow were warmer? | the world | an intervention | an experiment, or causal assumptions that you state |
| Why was the recorded count 3832 and not 4837? | the world, and the model's error | one day | none on this page: the answer is not inside the model |

Every method on this page answers a question in the first two rows. Each one takes a fitted function $f$, changes its inputs in some systematic way, and reports how the output or the error moves. None of them looks at the bridge. They look at $f$.

:::definition Local, global, model, world
A **local** explanation concerns one prediction $f(x)$. A **global** explanation concerns the behaviour of $f$ over a stated population of inputs. An explanation **of the model** describes how $f$ uses its inputs. A statement **about the world** describes what would happen to the real outcome if an input were changed by an intervention. The first three can be computed from $f$ and data. The fourth cannot, unless you add causal assumptions.
:::

First, a correct explanation of a wrong model is still correct, and still about the wrong model. The model was 1005 counts too high on 25 August 2025. An explanation of the value 4837 explains a number that did not happen.

Second, an explanation depends on choices that are not part of the model: which rows you average over, what "removing a feature" means, which loss you use (the loss is the rule that scores how wrong one prediction is, see [Loss, risk and two kinds of error](week5.html#loss)). Two honest people can explain the same prediction and get different numbers. So an explanation is a claim like any other in this course, and you should ask what could refute it.

:::quiz
A city officer reads your report: "`tmax_c` is the most important feature of the model." She concludes that a warm spring next year will raise bicycle traffic by a predictable amount. Assume the model was fitted to observed days only, with no experiment. Which reply is accurate?
- [ ] "Yes. The most important feature is the main cause of the outcome." :: Importance measures how much the model's error grows when the feature is disturbed. A feature that only predicts, such as a proxy for the season, can be very important and cause nothing.
- [ ] "No. Importance is a property of the test set, so it says nothing." :: It says something precise: this model's predictions depend strongly on that column for days like the test days. That is a fact about the model and is worth reporting.
- [x] "The model's predictions depend strongly on `tmax_c`. Whether warmth changes traffic is a causal question that the importance does not answer." :: This separates the model from the world. A warm spring may also change daylight, school terms and rain, and the model cannot tell these apart from observed days alone.
- [ ] "Only if the test error is small." :: A small test error makes the predictions trustworthy for days like the test days. It does not turn a predictive dependence into a causal effect.
:::

## Models you can read directly {#interpretable}

Somebody asks in a meeting why the model gave a certain number, and you have no computer with you. With some models you can still answer, because the whole model fits on a page and you can read the answer off it. This section fits two such models and measures what their simplicity costs in accuracy.

Before you explain a complicated model, ask whether a simple one would do. Some models are their own explanation.

```python run title="A daily model with five features"
import numpy as np, pandas as pd
from src.bridge import load_hourly, load_weather, daily_totals
from sklearn.linear_model import LinearRegression

d = daily_totals(load_hourly()).merge(load_weather(), on="date")
d = d[(d.hours_missing == 0) & (d.date < "2026-11-13")].copy()
d["weekend"] = (d.date.dt.day_of_week >= 5).astype(int)
F = ["tmax_c", "tmin_c", "precip_mm", "wind_kmh", "weekend"]
is_train = (d.date < "2025-01-01").to_numpy()
X, y = d[F].to_numpy(float), d["total"].to_numpy(float)
Xtr, ytr, Xte, yte = X[is_train], y[is_train], X[~is_train], y[~is_train]

mae = lambda model: round(np.abs(yte - model.predict(Xte)).mean())
lin = LinearRegression().fit(Xtr, ytr)
print("training days:", len(Xtr), " test days:", len(Xte))
print("test MAE, always predict the training mean:", round(np.abs(yte - ytr.mean()).mean()))
print("test MAE, linear model:", mae(lin))
```

The rows are days with all 24 hours present, before the run of zeros that starts on 13 November 2026. The model trains on days before 2025 and is tested on the days after (the training set is the rows a model is fitted to, and the test set is rows it has never seen: [Cross-validation](week5.html#cv)), because a model of a time series must be tested on its future ([Predicting tomorrow](week5.html#time)). The weather columns are the values recorded for the same day, so this is a model for looking back. A forecast made in advance would need weather forecasts in their place. MAE is the mean absolute error, in counts per day. The linear model cuts the error of the trivial prediction from 1245 to 710.

### A linear model: one number per feature

A linear model predicts $\hat y = \beta_0 + \sum_j \beta_j x_j$. Each coefficient $\beta_j$ is the change in the prediction when $x_j$ rises by one unit and the other inputs are held fixed.

```python run
sd = Xtr.std(axis=0)
table = pd.DataFrame({"per unit": lin.coef_, "sd of feature": sd, "per sd": lin.coef_ * sd}, index=F)
print("intercept:", round(lin.intercept_))
print(table.round(1))
```

Read the first row: one more degree of daily maximum goes with 123.7 more counts in the prediction, with the other four inputs fixed. The units matter. The coefficient of `weekend` is the largest in size, $-1250.1$, but its unit is the whole difference between a weekday and a weekend day, while a unit of `tmax_c` is one degree out of more than thirty. With precipitation in metres, its coefficient would be 1000 times as large and the model the same function.

To compare features, multiply each coefficient by the standard deviation of its feature (the column `per sd`). The standard deviation is a typical distance of the values from their mean ([Mean and standard deviation](chance.html#spread)), so it stands for a typical change of that feature. Now `tmax_c` leads with 866.8 counts per standard deviation.

Notice the sign of `tmin_c`: $-28.8$. Does a warmer night reduce the count? The coefficient says something narrower: among days with the *same maximum*, precipitation and wind, the model predicts slightly less when the minimum is higher. The minimum and the maximum move together (correlation 0.89; a correlation is a number between $-1$ and $1$, and $1$ would mean that one column is an exact increasing linear function of the other), so such a comparison describes an unusual kind of day. "Holding the others fixed" is part of every coefficient, and with correlated features it is the part that people forget.

### A small tree: one path per prediction

A **decision tree** predicts by asking a short chain of yes-or-no questions about the features, such as "is `tmax_c` above 15.4?". Each chain ends in a **leaf**, and the prediction there is the mean of the training days that reach that leaf.

```python run
from sklearn.tree import DecisionTreeRegressor, export_text
small = DecisionTreeRegressor(max_depth=2, random_state=2027).fit(Xtr, ytr)
print(export_text(small, feature_names=F, decimals=1))
print("test MAE, tree with four leaves:", mae(small))
```

The whole model is four sentences. A weekday with a maximum above 15.4 degrees gets 3801.0, the mean of the training days in that leaf. To explain a prediction, read the path. This tree is worse than the linear model (843 against 710) and far easier to defend.

### A model you cannot read

```python run
from sklearn.ensemble import GradientBoostingRegressor
make = lambda: GradientBoostingRegressor(n_estimators=200, max_depth=3, random_state=2027)
boost = make().fit(Xtr, ytr)
print("test MAE, 200 boosted trees:", mae(boost))
print("leaves in total:", sum(t[0].get_n_leaves() for t in boost.estimators_))
```

Gradient boosting adds 200 small trees, each fitted to the errors of the sum so far. It reaches 671. Nobody can read 1568 leaves. The gain over the linear model is 39 counts per day, about 5 percent of its error.

:::key Interpretability has a price, and you can measure it
Here the price of a readable model is 39 counts of MAE out of 710. Compute it before you choose a black box and then struggle to explain it. Cynthia Rudin argues this position for high-stakes decisions in [Stop explaining black box machine learning models](https://arxiv.org/abs/1811.10154).
:::

The rest of this page explains `boost`, because black boxes are what you will meet. Keep `lin` and `small` in mind as the alternative.

:::quiz
In the table above, `precip_mm` has coefficient $-35.4$ per millimetre and `wind_kmh` has $-14.3$ per km/h. A classmate writes: "Precipitation matters 2.5 times as much as wind." Using the table, what is the best correction?
- [ ] The claim is right, because $35.4 / 14.3 \approx 2.5$. :: The ratio compares one millimetre with one kilometre per hour. These units are not comparable, so the ratio has no meaning.
- [ ] The claim is wrong, because wind has the larger standard deviation and so matters more. :: A larger spread alone does not decide it. You need the product of coefficient and spread.
- [ ] The claim cannot be checked without refitting on standardised features. :: Refitting is not needed. For a linear model, multiplying each coefficient by the standard deviation of its feature gives the same numbers.
- [x] Compare per standard deviation: $-226.9$ for precipitation against $-107.9$ for wind, a ratio near 2.1, and say "in this linear model". :: A typical change in precipitation moves the prediction about twice as far as a typical change in wind. The statement is about this fitted function, with the other inputs fixed.
:::

:::exercise Read a prediction off two models
A Saturday has `tmax_c` = 20.0, `tmin_c` = 11.0, `precip_mm` = 0.0 and `wind_kmh` = 10.0. (a) Compute the linear model's prediction by hand from the printed intercept and coefficients. (b) Read the small tree's prediction. (c) The two differ. Name one reason, from the form of each model.
---solution---
(a) $1626 + 123.7 \times 20 - 28.8 \times 11 - 35.4 \times 0 - 14.3 \times 10 - 1250.1 \times 1 = 1626 + 2474 - 316.8 - 143 - 1250.1 = 2390.1$.

```python run
saturday = np.array([[20.0, 11.0, 0.0, 10.0, 1.0]])
print("linear:", lin.predict(saturday).round(0), " small tree:", small.predict(saturday).round(0))
```

The code agrees with the hand calculation up to the rounding of the printed coefficients. (b) The path is `tmax_c > 15.4`, then `weekend > 0.5`: 2310.5. (c) The tree gives every warm weekend day the same value, so a dry calm day at 20 degrees and a wet windy day at 16 degrees both get 2310.5. The linear model moves with each degree and each millimetre, and it assumes that the weekend effect is the same $-1250$ at every temperature. Neither assumption is checked by reading the model. That is what the test error is for.
:::

## Permutation importance, and what correlation does to it {#permutation}

Suppose somebody asks which of the five inputs the model relies on most. You cannot read the answer off 1568 leaves, and a wrong answer may lead people to trust or to drop the wrong column.

The first question about a black box is usually global: which inputs does it rely on? Permutation importance answers by damage. Take held-out rows (rows that were not used for fitting, here the test days), record the error, shuffle one column so that its values land on the wrong rows, predict again with the *same fitted model*, and see how much worse the error is.

```python run title="One shuffle, by hand"
rng = np.random.default_rng(2027)
before = np.abs(yte - boost.predict(Xte)).mean()
Xs = Xte.copy()
Xs[:, 0] = rng.permutation(Xs[:, 0])          # column 0 is tmax_c
after = np.abs(yte - boost.predict(Xs)).mean()
print("MAE before:", round(before), " after shuffling tmax_c:", round(after), " importance:", round(after - before))
```

One shuffle is one random draw, so repeat it and report the spread. scikit-learn's [`permutation_importance`](https://scikit-learn.org/stable/modules/permutation_importance.html) does this.

```python run
from sklearn.inspection import permutation_importance
for seed in (2027, 2028):
    p = permutation_importance(boost, Xte, yte, scoring="neg_mean_absolute_error", n_repeats=10, random_state=seed)
    print(seed, {f: f"{m:.0f} +/- {s:.0f}" for f, m, s in zip(F, p.importances_mean, p.importances_std)})
```

With both seeds the order is the same: `tmax_c` far ahead, then `weekend`, then `precip_mm`. The numbers after `+/-` are standard deviations over the ten shuffles. They describe the randomness of the shuffling only, not how the importance would change with a different training set.

The definition below uses three terms from probability. $\mathbb{E}$ is the expectation: the average over the whole population of days, which a mean over many rows estimates. Two quantities are independent when knowing one tells you nothing about the other ([Independence](chance.html#independence)), and the distribution of a feature is the list of its possible values with how often each occurs ([Distribution](chance.html#distribution)).

:::definition Permutation importance
For a fitted model $f$, a loss $L$ and a feature $j$, let $\tilde X_j$ be a random draw of feature $j$ that is independent of everything else and has the same distribution as $X_j$. The permutation importance is
$$I_j = \mathbb{E}\,L\big(Y, f(\tilde X_j, X_{-j})\big) - \mathbb{E}\,L\big(Y, f(X)\big),$$
where $X_{-j}$ means all features except $j$. Shuffling a column of a test set estimates the first term.
:::

Read the definition for what it averages over. The second term averages over real rows. The first term averages over rows in which feature $j$ comes from one day and all other features from another day. These are **synthetic rows**. If feature $j$ is independent of the others, a synthetic row looks like a real one. If not, it may be a day that cannot happen.

### A feature that looks useless

`tmin_c` has an importance near 35, about one sixteenth of the value for `tmax_c`. Is the daily minimum nearly irrelevant to bridge traffic? Remove `tmax_c`, fit the same kind of model again and look.

```python run
keep = [1, 2, 3, 4]                             # every feature except tmax_c
boost2 = make().fit(Xtr[:, keep], ytr)
print("correlation of tmax_c and tmin_c:", np.corrcoef(Xtr[:, 0], Xtr[:, 1])[0, 1].round(2))
print("test MAE without tmax_c:", round(np.abs(yte - boost2.predict(Xte[:, keep])).mean()))
p = permutation_importance(boost2, Xte[:, keep], yte, scoring="neg_mean_absolute_error", n_repeats=10, random_state=2027)
print({F[k]: round(m) for k, m in zip(keep, p.importances_mean)})
```

Without `tmax_c` the error rises only from 671 to 688, and `tmin_c` now has an importance of 238. The minimum carried most of the same information all the time.

:::warn Importance is a statement about one model, given its other inputs
"`tmin_c` has low importance" means: *this* model, which also has `tmax_c`, loses little when `tmin_c` is disturbed. It does not mean that the minimum temperature is unrelated to the counts. A different model with the same accuracy can share the credit differently.
:::

How differently? When two features are nearly copies of each other, the data cannot say which one a model should use. The next widget makes this exact. The outcome is $y = x_1 + x_2 + \text{noise}$, and the model is $f_w(x) = 2w\,x_1 + 2(1-w)\,x_2$.

:::widget xai-permute The same accuracy, any importance you like
Simulated data. Leave the correlation at 0.95 and drag the weight from 0% to 100%: the test error on real rows changes far less than the importance of x1, which runs from 0 to about 8. Then lower the correlation to 0 and repeat. Now only one weight fits, the importance at 100% is about 4, and almost all hollow red rows stay inside the cloud.
:::

### Why the bars have that length

For a linear model and squared error, the importance has a closed form. The derivation is short and shows where each assumption enters. It uses the variance $\operatorname{Var}(X_j)$, which is the square of the standard deviation, and the covariance $\operatorname{Cov}(e, X_j) = \mathbb{E}\big[(e - \mathbb{E}e)(X_j - \mathbb{E}X_j)\big]$, which is zero exactly when the two are uncorrelated ([Random variables and moments](inference.html#moments)).

:::theorem Permutation importance of a linear model
Let $f(x) = \beta_0 + \sum_k \beta_k x_k$ and let $e = Y - f(X)$ be its error. Assume that $\mathbb{E}e^2$ and $\mathbb{E}X_j^2$ are finite, and write $\sigma_j^2 = \operatorname{Var}(X_j)$. Then, for squared error loss, $I_j = 2\beta_j^2\sigma_j^2 + 2\beta_j\operatorname{Cov}(e, X_j)$. If the error is uncorrelated with $X_j$, this is $2\beta_j^2\sigma_j^2$.
:::

:::proof
Replacing $X_j$ by $\tilde X_j$ changes the prediction by $\beta_j(\tilde X_j - X_j)$, because $f$ is linear. So the new error is $e - \beta_j(\tilde X_j - X_j) = e + \beta_j(X_j - \tilde X_j)$. Square and take expectations:
$$\mathbb{E}\big[e + \beta_j(X_j - \tilde X_j)\big]^2 = \mathbb{E}e^2 + 2\beta_j\,\mathbb{E}\big[e\,(X_j - \tilde X_j)\big] + \beta_j^2\,\mathbb{E}(X_j - \tilde X_j)^2 .$$
In the middle term, $\tilde X_j$ is independent of $e$ and has the mean of $X_j$, so $\mathbb{E}[e \tilde X_j] = \mathbb{E}[e]\,\mathbb{E}[X_j]$ and $\mathbb{E}[e(X_j - \tilde X_j)] = \operatorname{Cov}(e, X_j)$. In the last term, $X_j$ and $\tilde X_j$ are independent with the same mean and the same variance, so $\mathbb{E}(X_j - \tilde X_j)^2 = \operatorname{Var}(X_j) + \operatorname{Var}(\tilde X_j) = 2\sigma_j^2$. Subtracting $\mathbb{E}e^2$ leaves $2\beta_j\operatorname{Cov}(e, X_j) + 2\beta_j^2\sigma_j^2$.
:::

For a model whose error is uncorrelated with the feature, the result contains $\beta_j$ and $\sigma_j$ and nothing else. In particular it does not contain the correlation between features. In the widget the model is $2w\,x_1 + (2-2w)\,x_2$ and the truth is $x_1 + x_2$ plus noise, so $e = (1-2w)(x_1 - x_2) + \text{noise}$ and $\operatorname{Cov}(e, x_1) = (1-2w)(1-\rho)$. The importance of $x_1$ is $8w^2 + 4w(1-2w)(1-\rho)$. At correlation 0.95 the second term is at most 0.2 in size, and the importance is close to $8w^2$ for every weight. At correlation 0 and $w = 1$ it is 4, not 8: a badly fitting model has an error that is correlated with its inputs. The correlation also decides how many values of $w$ fit the data well.

A least-squares fit with an intercept (what `LinearRegression` computes: the coefficients with the smallest sum of squared errors on the training rows) has an error that is exactly uncorrelated with every feature on its own training rows, so you can test the formula there.

```python run title="Check the formula on the linear model"
resid2 = (ytr - lin.predict(Xtr)) ** 2
for j in (0, 4):
    gain = []
    for seed in range(20):
        Xp = Xtr.copy()
        Xp[:, j] = np.random.default_rng(seed).permutation(Xp[:, j])
        gain.append(((ytr - lin.predict(Xp)) ** 2).mean() - resid2.mean())
    print(F[j], " measured:", round(np.mean(gain)), " formula 2*beta^2*var:", round(2 * lin.coef_[j] ** 2 * Xtr[:, j].var()))
```

The measured values and the formula agree to within the noise of twenty shuffles.

### Shuffling makes impossible days

```python run
gap = Xte[:, 0] - Xte[:, 1]
print("real test days: smallest tmax_c - tmin_c =", gap.min().round(1), " days with tmax_c below tmin_c:", int((gap < 0).sum()))
bad = Xs[:, 0] < Xs[:, 1]
print("after the shuffle, rows with tmax_c below tmin_c:", f"{bad.mean():.0%}")
err0, err1 = np.abs(yte - boost.predict(Xte)), np.abs(yte - boost.predict(Xs))
print("MAE on those rows: before", round(err0[bad].mean()), " after", round(err1[bad].mean()), "  on the other rows: before", round(err0[~bad].mean()), " after", round(err1[~bad].mean()))
```

On every real day the maximum is above the minimum. After `tmax_c` is shuffled, one row in five has a maximum *below* its minimum. The model has never seen such a row, and what it returns there is extrapolation, a guess outside the region where it saw data. The last line shows the cost: on the rows that became impossible, the mean absolute error rose from 779 to 2230, and on the other rows from 644 to 968. (The two groups contain different days, so this describes and does not prove.) Permutation importance mixes how much the model uses the feature on real days with how it behaves on days that cannot occur ([Hooker, Mentch and Zhou](https://arxiv.org/abs/1905.03151)).

:::quiz
You add a sixth feature to `boost`: `tmax_f`, the same maximum temperature in degrees Fahrenheit. It is an exact function of `tmax_c`. You refit and compute permutation importance on the test set. Assume the new model's test error is unchanged and that its trees split on both temperature columns. What is the most probable result for `tmax_c`, and what would you do about it?
- [ ] Its importance stays near 566, because the temperature still matters as much as before. :: The quantity is not "how much temperature matters". It measures the damage from disturbing one column while its copy stays intact, and the model can read the copy.
- [x] Its importance probably drops, because the trees can read either column. Measure each column and the two shuffled together. :: Shuffling one column leaves the splits on the other correct, so the error usually grows less. This is a tendency and not a guarantee: how the model behaves on rows where the two columns disagree is an accident of fitting, so you must measure.
- [ ] Its importance becomes exactly zero, because the copy contains all the information. :: Nothing forces it to zero. The trees still split on `tmax_c`, so shuffling it can change predictions and the error.
- [ ] Its importance doubles, because temperature is now counted twice. :: Importances are not added over copies. Each is computed by shuffling one column alone, and the model can still read the other.
:::

:::quiz
A permutation importance comes out as $-18$ with a standard deviation of 4 over ten shuffles. The loss is MAE on a test set of 679 days. Which reading is justified?
- [ ] The computation has a bug, because damage cannot be negative. :: The error after shuffling can be lower than before by chance, or because the model had fitted noise in that feature. A negative value is possible and is information.
- [ ] The feature harms the outcome in the real world. :: Importance is about the model's error, not about any effect in the world.
- [ ] The feature is the least important one, so it should be deleted from the dataset. :: Deleting a column is a modelling decision that needs a refit and a comparison of test errors. The importance alone does not show what a model without the column would do.
- [x] On this test set the model predicts slightly better when the column is scrambled, which suggests that the model learned nothing reliable from it. :: The model's use of this column does not carry over to the test days. A refit without the column, compared on held-out data, would confirm it.
:::

:::exercise Importance of a pair
The importances of `tmax_c` (about 566) and `tmin_c` (about 35) do not tell you how much the model relies on temperature as a whole. Compute the importance of the *pair*: shuffle both columns together, with the same permutation so that each row keeps a real (maximum, minimum) pair from another day. Use ten permutations with seeds 0 to 9. Is the result near $566 + 35$? Explain.
---solution---
```python run
pair = []
for seed in range(10):
    idx = np.random.default_rng(seed).permutation(len(Xte))
    Xp = Xte.copy()
    Xp[:, [0, 1]] = Xte[idx][:, [0, 1]]
    pair.append(np.abs(yte - boost.predict(Xp)).mean() - before)
print("importance of the pair:", round(np.mean(pair)), "+/-", round(np.std(pair)))
print("rows with tmax_c below tmin_c after a joint shuffle:", int((Xp[:, 0] < Xp[:, 1]).sum()))
```

The pair moves together, so no row has a maximum below its minimum. The importance of the pair is 437. That is not $566 + 35 = 601$, and it is even below the 566 of `tmax_c` alone. Importances are not additive, and the direction of the difference is informative: part of the 566 measured the model's behaviour on impossible days, where its error was especially large. Shuffling a group of correlated features together is the honest way to ask "how much does the model rely on temperature?" It keeps the dependence inside the group. It still breaks the dependence on the other columns, so some synthetic days remain unrealistic.
:::

## Partial dependence and individual curves {#dependence}

Somebody asks: "Does the model keep predicting a higher count as the day gets hotter, or does the prediction stop rising?" The importance of `tmax_c`, 566, cannot answer this.

Importance gives one number per feature. It does not say in which direction or in what shape the prediction changes. For that you draw a curve.

Take one test day. Replace its `tmax_c` by 0, then 5, then 10, and so on, keep everything else, and record the predictions. That curve is an **individual conditional expectation (ICE) curve** for that day ([Goldstein and others, 2015](https://arxiv.org/abs/1309.6392)). Do it for every day and average the curves pointwise: that is the **partial dependence (PD) curve** ([Friedman, 2001](https://doi.org/10.1214/aos/1013203451)).

```python run title="Partial dependence by hand"
grid = np.arange(0, 36, 5.0)
ice = np.empty((len(Xte), len(grid)))
for k, g in enumerate(grid):
    Xg = Xte.copy()
    Xg[:, 0] = g                                # every test day gets the same maximum
    ice[:, k] = boost.predict(Xg)
pd_curve = ice.mean(axis=0)
impossible = [(Xte[:, 1] > g).mean() for g in grid]
print(pd.DataFrame({"tmax_c": grid, "partial dependence": pd_curve.round(0),
                    "share of rows with tmin_c above it": np.round(impossible, 2)}).to_string(index=False))
cold = Xte[:, 0] < 5
from sklearn.inspection import partial_dependence
library = partial_dependence(boost, Xte, [0], method="brute", custom_values={0: grid})["average"][0]
print("same as scikit-learn with method='brute':", np.allclose(library, pd_curve))
print("real test days with tmax_c below 5:", int(cold.sum()), " their mean prediction:", round(boost.predict(Xte[cold]).mean()))
```

The curve rises from 728 at 0 degrees to 3782 at 25 degrees, then falls a little. scikit-learn's [`partial_dependence`](https://scikit-learn.org/stable/modules/generated/sklearn.inspection.partial_dependence.html) computes the same thing when you pass `method="brute"`. For this kind of model its default is a faster method, `"recursion"`, which weights the tree paths by training rows and leaves out the model's constant, so its numbers differ (here it gives $-1799$ at 0 degrees).

Two terms in the definition below come from probability. The bar in $\mathbb{E}[\,\cdot \mid X_j = g]$ reads "given": it is the average over only those days whose feature $j$ equals $g$ ([Conditioning on information](inference.html#conditional)). The marginal distribution of the other features is their distribution when you ignore the value of feature $j$.

:::definition Partial dependence
For a feature $j$ and a value $g$,
$$\mathrm{PD}_j(g) = \mathbb{E}\,f(g, X_{-j}) \approx \frac{1}{n}\sum_{i=1}^{n} f\big(g, x_{i,-j}\big).$$
The average is over the **marginal** distribution of the other features: all of their observed values, whatever $g$ is. It is not the average prediction among days whose feature $j$ equals $g$. That would be $\mathbb{E}[f(X) \mid X_j = g]$, a different quantity.
:::

The third column of the table shows why the difference matters. At the grid value 0, the method sets the maximum to 0 degrees on every test day, including July days whose minimum was 15. On 96 percent of the rows the minimum is then above the maximum, so the left end of the curve is an average over days that cannot exist. The last line of the first output is the other quantity: the model's mean prediction on the 18 test days that really were colder than 5 degrees. It is 1291, well above the curve's 728 and 1119.

```python run fig title="Thirty ICE curves, their average, and the real days"
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 3.8))
fine = np.arange(0, 36.0)
curves = np.column_stack([boost.predict(np.c_[np.full(len(Xte), g), Xte[:, 1:]]) for g in fine])
for row in curves[::23]:
    ax.plot(fine, row, color="#8a8578", lw=0.7, alpha=0.6)
ax.plot(fine, curves.mean(axis=0), color="#c0392b", lw=2.6, label="partial dependence (average curve)")
ax.plot(Xte[:, 0], np.full(len(Xte), 150), "|", color="#2c3e7a", ms=9, label="tmax_c of the real test days")
ax.set_xlabel("value given to tmax_c (degrees C)"); ax.set_ylabel("predicted daily total"); ax.legend(loc="upper left")
day_type = lambda w: np.column_stack([boost.predict(np.c_[np.full(len(Xte), g), Xte[:, 1:4], np.full(len(Xte), w)]) for g in (0.0, 25.0)])
print("mean prediction, weekday minus weekend, other columns equal: at 0 degrees, at 25 degrees:", (day_type(0) - day_type(1)).mean(axis=0).round(0))
```

Each grey line is one day. The lines are not parallel: there are two bundles, the upper one for weekdays and the lower one for weekends, and the gap between them is larger on warm days than on cold ones. Lines that are not parallel mean the model contains an **interaction**: the effect of temperature depends on another feature. The curves alone do not say which one, because the days differ in every column. The printed line does: with the other columns held equal, a weekday is predicted 728 above a weekend day at 0 degrees and 1567 above at 25. The red average hides this. Always draw some ICE curves beside a PD curve.

The blue marks at the bottom show where real days lie. Few test days are colder than 5 degrees or hotter than 32. Outside the marks, both kinds of curve show the model where it has almost no data.

:::predict Two features are strongly correlated. A model predicts perfectly on every real row. Can its partial dependence curve be wrong about how the model behaves on real rows?
Yes. The curve averages over synthetic rows, many of which lie far from the data. Two models that give *identical* predictions on every real row can still differ on the synthetic rows, so their PD curves differ. The widget below builds such a pair.
:::

:::widget xai-pdp A partial dependence curve that leaves the data
Simulated data, 200 rows. On every one of them the model predicts exactly x1 (the green line). Move the grid value to 2.5 and count the red crosses: these synthetic rows lie outside the band that the 200 rows cover. Raise the curvature and the dashed curve bends away, although the predictions on real rows do not change at all. Then set the correlation to 0: this makes new data, and a new and wider band.
:::

What should you do about it? Three habits help.

1. Draw the data under the curve, as the blue marks do, and do not read the curve where data are thin.
2. Check the dependence between the feature and the others before you trust the curve. For `tmax_c` and `tmin_c` the correlation is 0.89.
3. For strongly dependent features, consider **accumulated local effects (ALE)**, which average changes of the prediction over small steps *within* the conditional distribution, so they stay near the data ([Apley and Zhu, 2020](https://arxiv.org/abs/1612.08468)).

:::quiz
You draw the PD curve of `tmax_c` for `boost`. At 0 degrees it reads 728. A colleague says: "So on freezing days the model predicts about 728 counts." The output above shows that the test days with `tmax_c` below 5 have a much higher mean prediction. Which explanation is right?
- [ ] The PD value is wrong because of sampling noise in 679 rows. :: Noise of that size would need a very small sample. The gap is systematic and comes from which rows are averaged.
- [ ] The colleague is right, and the mean over cold days is biased because cold days are rare. :: That mean is exactly the model's average prediction on the real cold days in the test set. Rare days make it noisy. They do not make it an answer to a different question.
- [x] The two numbers answer different questions: 728 averages over all test days with their maximum forced to 0, and the other averages over the days that really were cold. :: The first is $\mathbb{E}f(0, X_{-j})$ and includes summer days with a forced maximum of 0. The second is $\mathbb{E}[f(X)\mid X_j<5]$, over real days with their real minimums.
- [ ] PD curves are only valid for linear models. :: PD is defined for any model. It is easiest to misread when features are dependent, whatever the model class.
:::

:::exercise Partial dependence of a model with an interaction
A model of two features is $f(x_1, x_2) = x_1 x_2$. The test set has four rows: $(1, -1)$, $(2, -1)$, $(1, 1)$, $(2, 1)$. (a) Compute $\mathrm{PD}_1(g)$ for every $g$. (b) Compute the two different ICE curves for $x_1$. (c) A reader sees only the PD curve and concludes that the model ignores $x_1$. What is wrong, and which plot would have prevented it?
---solution---
(a) $\mathrm{PD}_1(g) = \frac14\big(g\cdot(-1) + g\cdot(-1) + g\cdot 1 + g\cdot 1\big) = 0$ for every $g$. The curve is flat at zero.

(b) For rows with $x_2 = -1$ the ICE curve is $g \mapsto -g$, a line with slope $-1$. For rows with $x_2 = 1$ it is $g \mapsto g$, slope $+1$.

(c) The model depends on $x_1$ in every row: changing $x_1$ by one unit changes the prediction by one unit, up or down. The average of the slopes is zero because the two groups cancel. The ICE plot shows two lines that cross, which is the sign of an interaction. A flat PD curve means "no effect on average over these rows", not "no effect".
:::

## Shapley values: a fair division {#shapley}

Importance and PD curves are global. Now return to one prediction. The model says 4837 for one day while an average day gets about 2400. How much of the difference of about 2400 belongs to each feature?

The difficulty is interaction. If features only added up, you would read each share off directly. When two features together give more than the sum of their separate contributions, the extra has no obvious owner. In 1953 Lloyd Shapley solved this problem for cooperative games, in which players work together and must then divide what they earned ([A value for n-person games](https://doi.org/10.1515/9781400881970-018)).

### A game with three players

Simplify the day to three facts: it is **warm**, it is **dry**, and it is a **weekday**. Suppose a toy model predicts as follows.

- A reference day (cool, wet, weekend) gets 2000.
- Warm adds 600. Dry adds 300. Weekday adds 800.
- Warm and dry together add a further 400, because a warm dry day is more attractive than the two facts suggest separately.

Write $v(S)$ for the prediction when exactly the facts in the set $S$ are switched on. The function $v$ is called the **value function** of the game, and a set $S$ is a **coalition**.

| Coalition $S$ | $v(S)$ |
|---|---|
| none | 2000 |
| warm | 2600 |
| dry | 2300 |
| weekday | 2800 |
| warm, dry | 3300 |
| warm, weekday | 3400 |
| dry, weekday | 3100 |
| warm, dry, weekday | 4100 |

The day gets 4100, which is 2100 above the reference. Try to divide the 2100.

Switch the facts on one at a time and credit each with the change it makes. In the order warm, dry, weekday: warm adds $2600 - 2000 = 600$, dry adds $3300 - 2600 = 700$, weekday adds $4100 - 3300 = 800$. Dry got the whole extra 400. In the order dry, warm, weekday: dry adds 300, warm adds $3300 - 2300 = 1000$, weekday adds 800. Now warm got it. The credit depends on the order, and no order is more natural than another.

Shapley's answer: use every order, and average.

| Order of entry | warm adds | dry adds | weekday adds |
|---|---|---|---|
| warm, dry, weekday | 600 | 700 | 800 |
| warm, weekday, dry | 600 | 700 | 800 |
| dry, warm, weekday | 1000 | 300 | 800 |
| dry, weekday, warm | 1000 | 300 | 800 |
| weekday, warm, dry | 600 | 700 | 800 |
| weekday, dry, warm | 1000 | 300 | 800 |
| **average** | **800** | **500** | **800** |

Warm gets $(600 + 600 + 1000 + 1000 + 600 + 1000)/6 = 800$. Dry gets $(700+700+300+300+700+300)/6 = 500$. Weekday gets 800 in every order, because it takes part in no interaction. The three values sum to 2100. The extra 400 was split equally, 200 to warm and 200 to dry: in half of the orders warm comes after dry and collects it, and in the other half dry does.

:::widget xai-orders Build the Shapley values one order at a time
Step through the six orders and watch the bar for dry change length with its position, while the bar for weekday never changes. Then switch to "No interaction" and to "+800": the averages at the bottom always add up to the gap between the two dashed lines.
:::

### The definition

:::definition Shapley value
Let $N = \{1, \dots, p\}$ be the players and $v$ a function that gives a number $v(S)$ to every subset $S \subseteq N$. The **Shapley value** of player $j$ is its marginal contribution $v(S \cup \{j\}) - v(S)$, averaged over all $p!$ orders of the players, where $S$ is the set of players that come before $j$ in the order:
$$\phi_j = \frac{1}{p!}\sum_{\text{orders } \pi}\Big[v\big(P_j^\pi \cup \{j\}\big) - v\big(P_j^\pi\big)\Big], \qquad P_j^\pi = \{\text{players before } j \text{ in } \pi\}.$$
:::

Many orders have the same set before $j$. Count them to get the formula that textbooks print. Fix a set $S$ that does not contain $j$. An order has exactly $S$ before $j$ when it starts with the members of $S$ in some arrangement ($|S|!$ ways), then has $j$, then has the remaining $p - |S| - 1$ players in some arrangement ($(p-|S|-1)!$ ways). So $|S|!\,(p-|S|-1)!$ of the $p!$ orders give the same marginal contribution, and

$$\phi_j = \sum_{S \subseteq N\setminus\{j\}} \frac{|S|!\,(p-|S|-1)!}{p!}\,\big[v(S\cup\{j\}) - v(S)\big].$$

Check it on warm, with $p = 3$. The weights are $\frac{0!\,2!}{3!} = \frac13$ for the empty set, $\frac{1!\,1!}{3!} = \frac16$ for each set of size one, and $\frac{2!\,0!}{3!} = \frac13$ for the set of both others:

$$\phi_{\text{warm}} = \tfrac13(600) + \tfrac16(1000) + \tfrac16(600) + \tfrac13(1000) = 200 + 166.67 + 100 + 333.33 = 800 .$$

```python run title="Both formulas in code"
from itertools import permutations, combinations
from math import factorial

def v(S):
    S = set(S)
    return 2000 + 600 * ("warm" in S) + 300 * ("dry" in S) + 800 * ("weekday" in S) + 400 * ({"warm", "dry"} <= S)

players = ["warm", "dry", "weekday"]
by_orders = dict.fromkeys(players, 0.0)
for order in permutations(players):
    for k, j in enumerate(order):
        by_orders[j] += (v(order[:k + 1]) - v(order[:k])) / 6

by_subsets = {}
for j in players:
    others = [k for k in players if k != j]
    by_subsets[j] = sum(factorial(r) * factorial(3 - r - 1) / factorial(3) * (v(S + (j,)) - v(S))
                        for r in range(3) for S in combinations(others, r))
print("average over orders:", {j: round(x, 6) for j, x in by_orders.items()})
print("sum over subsets:   ", {j: round(x, 6) for j, x in by_subsets.items()})
print("sum of values:", round(sum(by_orders.values()), 6), "  v(all) - v(none):", v(players) - v([]))
```

### Why this division and no other

The average over orders is not an arbitrary recipe. It is the only division with four properties.

:::theorem Shapley (1953)
For games on a fixed finite set $N$ of $p$ players, the Shapley value is the unique rule $v \mapsto (\phi_1, \dots, \phi_p)$ that satisfies all four of the following.

1. **Efficiency.** $\sum_j \phi_j = v(N) - v(\emptyset)$. Everything is divided, nothing more.
2. **Symmetry.** If $v(S \cup \{i\}) = v(S \cup \{j\})$ for every $S$ containing neither $i$ nor $j$, then $\phi_i = \phi_j$.
3. **Null player.** If $v(S \cup \{j\}) = v(S)$ for every $S$, then $\phi_j = 0$.
4. **Additivity.** For two games $v$ and $w$ on the same players, $\phi_j(v + w) = \phi_j(v) + \phi_j(w)$.
:::

The order-average satisfies the four properties. Efficiency: within one order the marginal contributions telescope to $v(N) - v(\emptyset)$, and an average of equal numbers is that number. Null player: every marginal contribution of $j$ is zero. Additivity: marginal contributions of $v + w$ are sums of those of $v$ and $w$, and averaging is linear. Symmetry: swapping $i$ and $j$ in every order maps the set of orders onto itself and exchanges their contributions. Uniqueness is the harder half and is proved in Shapley's paper. (Shapley's own games have $v(\emptyset) = 0$. A model's value function does not, so efficiency is written with the difference.)

The properties are what you are buying. Efficiency is the reason the values can be drawn as a stack from the reference to the prediction. Symmetry is the reason the extra 400 was split equally.

:::warn A Shapley value is not "the effect of the feature"
In the game, warm adds 600 alone and 1000 after dry. Its Shapley value, 800, is neither. It is an average over situations with and without dry. If someone asks "what happens if this day were not warm?", the answer is $4100 - 3100 = 1000$, not 800.
:::

:::quiz
A game has three players. Player C never changes the value: $v(S \cup \{C\}) = v(S)$ for all $S$. Also $v(\emptyset) = 0$, $v(\{A\}) = 10$, $v(\{B\}) = 0$, $v(\{A,B\}) = 30$. What are the Shapley values of A and B?
- [ ] A = 10, B = 20, because A earns 10 alone and B brings the rest. :: This uses only the order A, then B. In the order B, then A, B adds 0 and A adds 30. Both orders count equally.
- [ ] A = 15, B = 15, because the total 30 is split equally. :: Equal split would follow from symmetry only if A and B were interchangeable. They are not: A alone earns 10 and B alone earns 0.
- [ ] A = 30, B = 0, because B alone earns nothing. :: B is not a null player. Adding B to A raises the value from 10 to 30, so B must receive credit.
- [x] A = 20, B = 10. :: C is a null player and can be ignored. A adds 10 when first and 30 when second, average 20. B adds 0 when first and 20 when second, average 10. They sum to 30, as efficiency requires.
:::

:::exercise Shapley values of a majority vote
Three committee members have 2, 1 and 1 votes. A proposal passes with at least 3 of the 4 votes. Let $v(S) = 1$ if the members in $S$ can pass a proposal and $0$ otherwise. Compute the three Shapley values with the table of six orders. Does the member with 2 votes get half of the power?
---solution---
Call the members A (2 votes), B and C (1 vote each). A coalition wins when it has at least 3 votes: $\{A,B\}$, $\{A,C\}$ and $\{A,B,C\}$ win. $\{B,C\}$ has 2 votes and loses, and no single member wins. In each order exactly one member turns a losing coalition into a winning one and gets 1.

| Order | Who turns the vote |
|---|---|
| A, B, C | B (A has 2 votes, and with B there are 3) |
| A, C, B | C |
| B, A, C | A |
| B, C, A | A |
| C, A, B | A |
| C, B, A | A |

A is decisive in 4 of 6 orders: $\phi_A = 4/6 = 2/3$. B and C are decisive in one order each: $\phi_B = \phi_C = 1/6$. The values sum to $1 = v(N) - v(\emptyset)$. A holds half of the votes and two thirds of the Shapley value, because no winning coalition exists without A, while B and C can replace each other. The value measures how often a player is needed, not how large the player is. This reading belongs to voting games, where every contribution is 0 or 1. In a prediction game the Shapley value averages the size and the sign of the contributions as well.
:::

## From a game to a model: SHAP {#shap}

Two colleagues compute Shapley values of a prediction, for the same model and the same day, and their numbers for one feature differ. It is possible that neither made a mistake. This section shows the choice that separates them, so that you can state it whenever you report a value.

To use Shapley values for a prediction $f(x)$, the features are the players. The hard part is the value function: what does the model predict when only the features in $S$ are "present"? A model cannot be called with missing inputs. Every answer to this question is a modelling choice, and the two common answers give different explanations. SHAP (SHapley Additive exPlanations) is the name given by [Lundberg and Lee (2017)](https://arxiv.org/abs/1705.07874) to Shapley values with such a value function.

:::definition Two value functions
Let $x$ be the row to explain, $x_S$ its features in $S$, and $X$ a random row from a **background** distribution.

- **Interventional** (also called marginal): $v(S) = \mathbb{E}\,f(x_S, X_{-S})$. Fix the features in $S$ at their values in $x$, and draw the others from the background, ignoring any dependence between the two groups.
- **Conditional** (also called observational): $v(S) = \mathbb{E}\big[f(X) \mid X_S = x_S\big]$. Average the model over the conditional distribution of the other features given $X_S = x_S$. With continuous features no second row matches exactly, so this distribution must be modelled or approximated, for example by rows with nearly equal values.

In both cases $v(\emptyset) = \mathbb{E}f(X)$, the average prediction over the background, and $v(N) = f(x)$. By efficiency, the values sum to $f(x) - \mathbb{E}f(X)$.
:::

The interventional version has the same structure as partial dependence: it mixes values from different rows, and it inherits the problem of impossible rows. The conditional version stays near the data, if the conditional distribution can be estimated. It has a different problem, which a two-feature example shows. In the example both features follow the bell-shaped normal distribution ([The normal curve](chance.html#normal)). "Jointly normal" means that every weighted sum $aX_1 + bX_2$ also follows a normal distribution, and a correlation of 0.9 means that the two tend to be high or low together.

:::predict A model is f(x1, x2) = 2 x1. It does not use x2 at all. The features are jointly normal with mean 0, variance 1 and correlation 0.9. You explain the prediction at x = (1, 1). Can x2 receive a non-zero Shapley value?
With the interventional value function, no: changing $x_2$ never changes $f$, so $x_2$ is a null player and gets 0. With the conditional value function, yes. Knowing $x_2 = 1$ tells you that $x_1$ is probably near 0.9, so $v(\{2\}) = \mathbb{E}[2X_1 \mid X_2 = 1] = 1.8$. Then $\phi_2 = \frac12(1.8 - 0) + \frac12(2 - 2) = 0.9$ and $\phi_1 = \frac12(2 - 0) + \frac12(2 - 1.8) = 1.1$. A feature that the model never reads gets 45 percent of the credit.
:::

```python run title="The same model and point, two value functions"
r = np.random.default_rng(2027)
n = 1_000_000
x1 = r.normal(size=n)
x2 = 0.9 * x1 + np.sqrt(1 - 0.9 ** 2) * r.normal(size=n)
f = lambda a, b: 2 * a + 0 * b                  # the model ignores its second input
near = np.abs(x2 - 1) < 0.02                    # rows whose x2 is close to 1
v_int = {"": f(x1, x2).mean(), "1": f(1, x2).mean(), "2": f(x1, 1).mean(), "12": 2.0}
v_con = {"": f(x1, x2).mean(), "1": 2.0, "2": f(x1[near], 1).mean(), "12": 2.0}
for name, val in (("interventional", v_int), ("conditional", v_con)):
    phi1 = 0.5 * (val["1"] - val[""]) + 0.5 * (val["12"] - val["2"])
    phi2 = 0.5 * (val["2"] - val[""]) + 0.5 * (val["12"] - val["1"])
    print(f"{name:15} v({{2}}) = {val['2']:.2f}   phi1 = {phi1:.2f}   phi2 = {phi2:.2f}")
```

The simulation agrees with the calculation up to sampling error and the small error of the window. Neither row is a mistake. The interventional values describe **what the model computes**: $x_2$ is not used, so it gets nothing. The conditional values describe **what each feature tells you about the prediction** in this population: $x_2$ is informative, so it gets credit. To audit which inputs a model reads, use the interventional version. To learn which measurements carry information about the output, the conditional version is closer, and an unused feature can then get credit ([Janzing, Minorics and Bloebaum](https://arxiv.org/abs/1910.13413)).

### A closed form for linear models

For a linear model the interventional Shapley values need no sum over subsets.

:::theorem Interventional Shapley values of a linear model
If $f(x) = \beta_0 + \sum_k \beta_k x_k$ and $\mu_k$ is the background mean of feature $k$, then $\phi_j = \beta_j\,(x_j - \mu_j)$.
:::

:::proof
Expectation is linear, so $v(S) = \mathbb{E}f(x_S, X_{-S}) = \beta_0 + \sum_{k\in S}\beta_k x_k + \sum_{k\notin S}\beta_k\mu_k$. Adding $j$ to any $S$ replaces the term $\beta_j\mu_j$ by $\beta_j x_j$ and changes nothing else. So the marginal contribution is $\beta_j(x_j - \mu_j)$ for every $S$, and an average of equal numbers is that number.
:::

So for a linear model, a Shapley value is "coefficient times distance from the average day". Two days with the same coefficient table get different explanations.

### Exact values for the boosted model

The model `boost` has 5 features, so there are $2^5 = 32$ coalitions. That is small enough to compute the definition directly. The background is 100 training days.

```python run title="Interventional Shapley values from the definition"
background = Xtr[np.random.default_rng(2027).choice(len(Xtr), 100, replace=False)]

def shapley(model, x, background=background):
    p, cache = len(x), {}
    def value(S):                               # mean prediction with the features in S fixed at x
        if S not in cache:
            Z = background.copy()
            Z[:, list(S)] = x[list(S)]
            cache[S] = model.predict(Z).mean()
        return cache[S]
    phi = np.zeros(p)
    for j in range(p):
        others = [k for k in range(p) if k != j]
        for r in range(p):
            for S in combinations(others, r):
                weight = factorial(r) * factorial(p - r - 1) / factorial(p)
                phi[j] += weight * (value(tuple(sorted(S + (j,)))) - value(S))
    return phi

i = int(np.argmax(boost.predict(Xte)))          # the test day with the highest prediction
day = d[~is_train].iloc[i]
print(day["date"].date(), dict(zip(F, Xte[i].tolist())), " recorded:", int(day["total"]), " predicted:", round(boost.predict(Xte[i:i + 1])[0]))
phi = shapley(boost, Xte[i])
print("average prediction over the background:", round(boost.predict(background).mean()))
print({f: round(v_) for f, v_ in zip(F, phi)}, " sum:", round(phi.sum()))
print("linear model, closed form:", {f: round(v_) for f, v_ in zip(F, lin.coef_ * (Xte[i] - background.mean(axis=0)))})
```

Read it as a stack. The average prediction over the background is 2404. On 25 August 2025 the maximum of 29.9 degrees adds 1508, being a weekday adds 550, no precipitation adds 266, a light wind adds 200, and the minimum of 17.1 takes away 90. The unrounded values sum to 2433 (the rounded ones to 2434), and $2404 + 2433 = 4837$, the prediction. The last line is the same day under the linear model: a different function, a different division.

Three cautions belong to this output.

- The counter recorded 3832. The explanation accounts for the model's 4837, an overshoot of 1005. The model has no feature for the year, and the mean daily total of 2025 (2826) is below that of the busiest training years (3257 in 2019).
- "Adds 1508" is relative to the background. With a background of summer days only, the same day would get a much smaller value for `tmax_c`. The background is part of the question.
- The values come from the interventional value function, so they average over synthetic rows such as a maximum of 29.9 with a January minimum.

### The library

The function above calls the model 32 times per explained row, and the number doubles with every feature. For tree models, the [`shap` library](https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html) has an algorithm designed to give exact values far faster ([Lundberg and others, 2020](https://arxiv.org/abs/1905.04610)). Passing background data with `feature_perturbation="interventional"` selects the value function used above. In the starter project `shap` belongs to the optional group `toolbox`: run `uv sync --locked --group toolbox` once, and start Python with `uv run --group toolbox python`.

```python run title="shap against the definition"
import shap
explainer = shap.TreeExplainer(boost, data=background, feature_perturbation="interventional")
sv = explainer(Xte)
print("shape of the values:", sv.values.shape, " base value:", round(float(sv.base_values[i])))
print("shap, the same day:", {f: round(v_) for f, v_ in zip(F, sv.values[i])})
exact = np.array([shapley(boost, x) for x in Xte])           # the definition on every test day: about ten seconds
diff = np.abs(sv.values - exact).max(axis=1)
print("days where a value differs from the definition by more than 1:", int((diff > 1).sum()), "of", len(Xte), "  largest difference:", diff.max().round(1))
print("library: largest gap between base value + values and the prediction:", np.abs(sv.base_values + sv.values.sum(axis=1) - boost.predict(Xte)).max().round(4))
print("recorded mean daily total:", d.groupby(d.date.dt.year)["total"].mean().round(0).loc[[2019, 2025]].to_dict())
```

For the day above the two agree. Over all test days they agree to within one count on 665 days and differ on 14, by up to 49 counts. The library's base value plus its values still gives the prediction on every row, because its errors in different features cancel, so the sum cannot reveal them. The cause was not traced here (shap 0.54.1, scikit-learn 1.10.0). The numbers taught on this page therefore come from `exact`, the slow computation.

A common global summary is the mean of $|\phi_j|$ over many rows.

```python run fig title="Mean absolute SHAP value and permutation importance"
mean_abs = np.abs(exact).mean(axis=0)
perm = permutation_importance(boost, Xte, yte, scoring="neg_mean_absolute_error", n_repeats=10, random_state=2027).importances_mean
print(pd.DataFrame({"mean |SHAP|": mean_abs.round(0), "permutation importance": perm.round(0)}, index=F))
fig, ax = plt.subplots(1, 2, figsize=(8, 2.8), sharey=True)
ax[0].barh(F[::-1], mean_abs[::-1]); ax[0].set_xlabel("mean |SHAP value| (counts)")
ax[1].barh(F[::-1], perm[::-1], color="#c0392b"); ax[1].set_xlabel("permutation importance (MAE increase)")
```

The two summaries put `tmax_c` first and `weekend` second. They measure different things, so the numbers are not comparable across the two panels. Mean $|\text{SHAP}|$ asks how far a feature moves the *prediction* from the average, and never looks at $y$. Permutation importance asks how much the *error* grows, and needs $y$. A feature can move predictions a great deal and be useless for accuracy.

| Method | Scope | Averages over | Needs $y$? | Breaks when |
|---|---|---|---|---|
| Permutation importance | global | rows with feature $j$ taken from another row | yes | features are dependent: impossible rows, shared credit |
| ICE curve | one row | nothing: one row, feature $j$ on a grid | no | the grid leaves the data |
| Partial dependence | global | all rows, feature $j$ forced to one value | no | features are dependent, or interactions cancel |
| Interventional SHAP | local | coalitions, and background rows for absent features | no | features are dependent: impossible rows |
| Conditional SHAP | local | coalitions, and rows consistent with present features | no | unused features get credit; the conditional distribution must be estimated |

:::quiz
You explain one prediction of a model with interventional SHAP and a background of 100 training rows. The values are 300, $-120$ and 40 for its three features, and the base value is 2500. Assume the computation is exact. What is the model's prediction for this row?
- [ ] 2500, because the base value is the prediction and the SHAP values are corrections for error. :: The base value is the average prediction over the background, not the prediction for this row. SHAP values do not involve the error at all.
- [ ] 2960, the base value plus the absolute values. :: Signs matter. A negative value means the feature moves this prediction below the background average.
- [x] 2720, the base value plus the sum of the values. :: Efficiency gives $f(x) = v(\emptyset) + \sum_j \phi_j = 2500 + 300 - 120 + 40$. If a library's output fails this identity, its values are wrong.
- [ ] It cannot be known without the true outcome $y$. :: The values and the base value are computed from the model and the background alone. The outcome plays no role.
:::

:::quiz
A model for house prices takes `area_m2` and `area_ft2`, which are exact multiples of each other. During fitting, the trees happened to split only on `area_m2`. You compute SHAP values twice for one house, with the interventional and with the conditional value function, both exactly. What do you expect for `area_ft2`?
- [ ] Zero in both, because the trees never split on it. :: That holds for the interventional version only. The conditional version asks what knowing `area_ft2` tells you about the prediction, and it tells you everything that `area_m2` does.
- [ ] Half of the area credit in both, by symmetry. :: Symmetry applies to players that are interchangeable in the value function. Under the interventional value function the output never changes with `area_ft2`, so the two are not interchangeable.
- [x] Zero with the interventional version, and half of the area credit with the conditional version. :: Interventionally `area_ft2` is a null player. Conditionally the two columns carry identical information, so they are symmetric players and get equal values.
- [ ] A negative value in both, to correct for double counting. :: Nothing in the definition corrects for double counting. Efficiency only fixes the sum.
:::

:::exercise Shapley values of a product, by hand
A model is $f(x_1, x_2) = x_1 x_2$. The background has two rows, $(0, 0)$ and $(2, 0)$, each with weight one half. Explain the prediction at $x = (3, 4)$ with the interventional value function. Compute the four coalition values, then $\phi_1$ and $\phi_2$, and check efficiency. Then say what $\phi_2$ would be if the background rows were $(0, 2)$ and $(2, 2)$.
---solution---
The coalition values average $f$ over the two background rows, with the present features fixed.

- $v(\emptyset) = \frac12 f(0,0) + \frac12 f(2,0) = 0$.
- $v(\{1\}) = \frac12 f(3,0) + \frac12 f(3,0) = 0$: feature 1 is fixed at 3, feature 2 comes from the background and is 0.
- $v(\{2\}) = \frac12 f(0,4) + \frac12 f(2,4) = \frac12(0) + \frac12(8) = 4$.
- $v(\{1,2\}) = f(3,4) = 12$.

With two players there are two orders. $\phi_1 = \frac12[v(\{1\}) - v(\emptyset)] + \frac12[v(\{1,2\}) - v(\{2\})] = \frac12(0) + \frac12(8) = 4$. $\phi_2 = \frac12[v(\{2\}) - v(\emptyset)] + \frac12[v(\{1,2\}) - v(\{1\})] = \frac12(4) + \frac12(12) = 8$. Efficiency: $4 + 8 = 12 = v(\{1,2\}) - v(\emptyset)$.

With the background $(0,2)$ and $(2,2)$: $v(\emptyset) = \frac12(0) + \frac12(4) = 2$, $v(\{1\}) = f(3,2) = 6$, $v(\{2\}) = \frac12 f(0,4) + \frac12 f(2,4) = 4$, $v(\{1,2\}) = 12$. Then $\phi_2 = \frac12(4 - 2) + \frac12(12 - 6) = 4$ and $\phi_1 = \frac12(6-2) + \frac12(12-4) = 6$, which sum to $10 = 12 - 2$. The same model and the same row give $\phi_2 = 8$ with one background and $\phi_2 = 4$ with the other. A SHAP value without its background is not a complete statement.
:::

## Local surrogates and counterfactuals {#local}

Shapley values are one way to explain a single prediction. Often the person who asks wants something shorter: "near this day, what does one more degree do to the prediction?", or "what would have to be different for the model to say 3000?". Two other ideas answer these questions. Both are common and easy to state, and each has a weakness that you must report with it.

### A local surrogate: fit a simple model nearby

A complicated function may still look simple in a small neighbourhood. The method known as LIME (local interpretable model-agnostic explanations, [Ribeiro, Singh and Guestrin, 2016](https://arxiv.org/abs/1602.04938)) uses this idea. In outline:

1. Draw random points around the row $x$ to explain.
2. Ask the black box for its prediction at each point.
3. Weight each point by its closeness to $x$, with a kernel of some width. A kernel here is a function that turns a distance into a weight: 1 at distance zero, and smaller for points further away.
4. Fit a weighted linear model to these predictions. Its coefficients are the explanation.

The code below implements this outline for four weather features. It is a teaching version, not the LIME library, which also discretises features and selects a subset of them.

```python run title="A local linear surrogate, three kernel widths, three seeds"
def surrogate(x, width, seed, n=500):
    r = np.random.default_rng(seed)
    Z = x + r.normal(size=(n, 5)) * sd * [1, 1, 1, 1, 0]     # perturb the weather, keep the day type
    Z[:, 2:4] = np.maximum(Z[:, 2:4], 0)                     # no negative precipitation or wind
    dist = np.sqrt((((Z - x) / sd) ** 2).sum(axis=1))        # distance in standard deviations
    weights = np.exp(-dist ** 2 / width ** 2)
    fit = LinearRegression().fit((Z - x)[:, :4], boost.predict(Z), sample_weight=weights)
    return fit.coef_, int((Z[:, 0] < Z[:, 1]).sum())

j = int(np.argsort(boost.predict(Xte))[len(Xte) // 2])       # the test day with the median prediction
print(dict(zip(F, Xte[j].tolist())), " predicted:", round(boost.predict(Xte[j:j + 1])[0]))
for width in (0.3, 1.0, 3.0):
    for seed in (1, 2, 3):
        print(f"width {width}  seed {seed} ", {f: round(c) for f, c in zip(F[:4], surrogate(Xte[j], width, seed)[0])})
print("seed 1: random points with tmax_c below tmin_c:", surrogate(Xte[j], 1.0, 1)[1], "of 500")
```

Each line is an explanation of the *same* prediction by the *same* method. With the widest kernel the three seeds agree: about 137 counts per degree of maximum, about $-60$ per millimetre. With the narrowest kernel, the slope for `precip_mm` is $-98$, $-167$ or $-90$ depending on the seed, and the slope for `tmin_c` runs from $+16$ to $-37$.

Two causes act together. A narrow kernel gives real weight to few points. And a tree model is a step function: the slope of a line fitted across a jump depends on exactly where the random points fall. The wide kernel is stable, but it no longer describes the neighbourhood of this day. The random points are also drawn one column at a time, so 148 of the 500 have a maximum below the minimum: the surrogate inherits the problem of impossible rows.

:::widget xai-surrogate One prediction, one method, five different slopes
Simulated one-feature model with steps, like a tree. Set the kernel width to 0.5 and press the five sample buttons: the red line swings although nothing but the random neighbours changed. Widen the kernel to 8 and press them again. Then move the day to 30 degrees, where the steps go down.
:::

:::warn A surrogate has parameters, and they are part of the explanation
The kernel width, the sampling distribution, the number of points and the seed all change the answer, and no value of them is correct by definition. Report them. If the explanation changes its sign when you change the seed, you do not have an explanation. Alvarez-Melis and Jaakkola measure this instability in [On the robustness of interpretability methods](https://arxiv.org/abs/1806.08049).
:::

:::quiz
You explain one prediction of a tree model with a local linear surrogate, twice, using 500 random neighbours each time. With kernel width 0.3 the slope for precipitation is $-98$ with seed 1 and $-167$ with seed 2. With width 3.0 it is $-59$ and $-63$. A teammate proposes to report the width 3.0 result "because it is stable". What should the report add?
- [ ] Nothing. Stability across seeds shows that the wide-kernel slope is the true local effect. :: Stability shows low sampling noise. It does not show that the line describes the neighbourhood of this row, because a wide kernel averages over a large part of the input space.
- [ ] That the narrow kernel is always better, because it is more local. :: A narrow kernel gives real weight to few points, and across a step of a tree model the fitted slope depends on where those few points fall.
- [x] That the answer depends on the width, with both sets of slopes, and that the wide kernel describes a broad region around the row and not the row alone. :: The width is a free parameter with no correct value. Reporting it, and how the answer changes with it and with the seed, lets the reader judge how much the explanation can carry.
- [ ] That 500 neighbours prove the slopes are significant. :: The number of sampled points reduces Monte Carlo noise only. It says nothing about the data or about any statistical test.
:::

### A counterfactual: the smallest change that flips the outcome

Sometimes the reader does not want shares. The reader wants to know: what would have to be different for the model to say something else? A **counterfactual explanation** is a point $x'$ close to $x$ whose prediction reaches a target, for example "the smallest change that brings the prediction to 3000" ([Wachter, Mittelstadt and Russell, 2017](https://arxiv.org/abs/1711.00399)).

```python run title="Search along one feature at a time"
x = Xte[j].copy()
print("start:", dict(zip(F, x.tolist())), " predicted:", round(boost.predict([x])[0]))
for k, candidates in ((0, np.arange(x[0], 40.01, 0.5)), (2, np.arange(x[2], -0.01, -0.1).clip(0))):
    Z = np.tile(x, (len(candidates), 1))
    Z[:, k] = candidates                        # a finite list of values for one feature
    pred = boost.predict(Z)
    hit = np.flatnonzero(pred >= 3000)
    print(f"{F[k]} from {candidates[0]:.1f} to {candidates[-1]:.1f}:", f"first value that reaches 3000 is {candidates[hit[0]]:.1f}, predicted {pred[hit[0]]:.0f}" if len(hit) else f"target not reached, highest prediction {pred.max():.0f}")
```

For this day, "the model would have predicted at least 3000 if the maximum had been 14.9 instead of 11.4" is a counterfactual. It is the first success on a grid with steps of 0.5, and a finer grid may find a smaller change. No smaller amount of precipitation on the searched grid reaches the target.

Counterfactuals are concrete and need no averaging, which makes them easy to communicate. They have three weaknesses.

- **They are not unique.** Many different changes reach the target, and "closest" depends on how you measure distance across features with different units.
- **They can be impossible.** The search above raised the maximum and held the minimum at 5.9. That is plausible at 14.9 degrees. A search that lowered `tmin_c` below what the season allows, or that changed `weekend` to 0.5, would return a point that is not a day.
- **They are about the model.** "If the maximum had been 14.9, the model would have said 3173" is true. "If the day had been warmer, 500 more counts would have been recorded" is a claim about the world that the model cannot support.

:::quiz
A bank's model refuses a loan. The explanation says: "If your age were 5 years lower, the loan would be approved." Assume the statement is a correct counterfactual of the model. What is the main problem with giving it to the applicant?
- [ ] It is false, because age cannot be the closest feature. :: The statement is assumed to be a correct counterfactual. Closeness depends on the chosen distance, and age may well be closest.
- [x] It is true of the model and useless as advice, because nobody can lower their age. :: A counterfactual that requires an impossible change gives no action. A useful one is restricted to features that the person can change, and stays in a plausible region of the data.
- [ ] Counterfactuals are only defined for regression models. :: They apply to any model with an output that can cross a threshold, and classification is the most common case.
- [ ] It shows that age causes loan defaults. :: It shows that the model's output depends on the age input. Nothing about causes in the world follows.
:::

## Explanation is not cause {#cause}

Every method so far describes $f$. The temptation is to read the description as a fact about the world: "temperature adds 1508 counts". A simulation shows how far apart the two can be. In a simulation you know the truth, because you wrote it.

The simulated world has three variables. Daylight $L$ (standardised hours of light) drives both temperature and the daily total. Temperature has **no effect at all** on the total.

$$L \sim N(0,1), \qquad T = 0.9\,L + 0.45\,\varepsilon_T, \qquad Y = 3000 + 800\,L + 200\,\varepsilon_Y ,$$

with independent standard normal $\varepsilon_T$ and $\varepsilon_Y$. Such a set of equations, in which each variable is computed from its causes, is called a **structural model**. A variable like $L$, which causes both the feature and the outcome, is a **confounder**. The analyst observes $T$ and $Y$ only. The notation $L \sim N(0,1)$ means that $L$ is drawn from the normal distribution with mean 0 and variance 1, which is also what "standard normal" means.

```python run title="A world in which temperature does nothing (simulated)"
r = np.random.default_rng(2027)
n = 4000
L = r.normal(size=n)                            # daylight: the common cause
T = 0.9 * L + 0.45 * r.normal(size=n)           # temperature follows daylight
eps = r.normal(size=n)
Y = 3000 + 800 * L + 200 * eps                  # the total depends on daylight only
m_T = make().fit(T[:, None], Y)
print("correlation of T and Y:", np.corrcoef(T, Y)[0, 1].round(2))
print("model: prediction at T = -1:", round(m_T.predict([[-1.0]])[0]), "  at T = +1:", round(m_T.predict([[1.0]])[0]))
r2 = np.random.default_rng(2028)                # new days from the same world, for the importance
L2 = r2.normal(size=n); T2 = 0.9 * L2 + 0.45 * r2.normal(size=n); Y2 = 3000 + 800 * L2 + 200 * r2.normal(size=n)
imp = permutation_importance(m_T, T2[:, None], Y2, scoring="neg_mean_absolute_error", n_repeats=5, random_state=2027)
print("permutation importance of T (MAE increase):", round(imp.importances_mean[0]))
```

The model depends strongly on $T$. Its prediction rises from 2207 at $T = -1$ to 3671 at $T = +1$, and its importance is large. Every explanation method would name temperature. As descriptions of the model they are all correct: the model does use $T$, and it should, because $T$ predicts $Y$ well.

Now intervene. Imagine heating every day by 1 unit without touching daylight. In the simulation an intervention is easy: change $T$ and compute $Y$ again from its structural equation.

```python run title="Intervene on temperature"
T_new = T + 1                                   # the intervention: warm every day by 1 unit
Y_new = 3000 + 800 * L + 200 * eps              # the equation of Y does not contain T
print("world: mean total before:", round(Y.mean()), "  after the intervention:", round(Y_new.mean()))
print("model: mean prediction before:", round(m_T.predict(T[:, None]).mean()), "  with T + 1:", round(m_T.predict(T_new[:, None]).mean()))
```

In the world, nothing happens: the mean total stays at 3008, because the total does not depend on $T$. The model predicts an increase of about 700. The model learned "warm days are busy days", which is true of days as they occur, and false as a statement about what warming would do.

Does it help to give the model the confounder?

```python run
m_TL = make().fit(np.c_[T, L], Y)
imp = permutation_importance(m_TL, np.c_[T2, L2], Y2, scoring="neg_mean_absolute_error", n_repeats=5, random_state=2027)
print("importance with both features   T:", round(imp.importances_mean[0]), "  L:", round(imp.importances_mean[1]))
print("prediction at L = 0:  T = -1:", round(m_TL.predict([[-1.0, 0.0]])[0]), "  T = +1:", round(m_TL.predict([[1.0, 0.0]])[0]))
```

Yes, here. With $L$ in the model, the importance of $T$ on new days is 10 against 721 for $L$, and the prediction moves by only 7 between $T = -1$ and $T = +1$ when $L$ is held at 0. But you had to know that $L$ exists, measure it, and include it. With real data you never know that the list of confounders is complete.

:::key What an explanation can and cannot support
An explanation supports: "the model's prediction changes by this much when this input changes, with the other inputs handled in this stated way". It does not support: "the outcome would change by this much if we changed this in the world". The second statement needs an experiment, or a causal model whose assumptions you write down and defend.
:::

For the real bridge the same doubt applies. Temperature, daylight, school terms and holidays all move with the season. The model knows the day type but has no feature for daylight, the time of year or the year, so the weather columns may stand in for some of what is seasonal, and the values do not say for how much. Nothing computed on this page says how many counts a warmer day would add.

:::quiz
In the simulated world above, a student fits a model on $T$ alone, computes SHAP values, and finds that $T$ explains almost all of the variation in the predictions. She writes: "The SHAP analysis is wrong, because we know that $T$ has no effect." Which reply is accurate?
- [ ] She is right. A correct explanation method would give $T$ a value of zero. :: The model does use $T$: its predictions change when $T$ changes. A method that returned zero would misdescribe the model.
- [x] The SHAP values are a correct description of the model. The error would be to read them as the effect of an intervention on $T$. :: The method answered "how does the model use $T$?" correctly. The causal question needs the structural equations, which the model does not contain.
- [ ] The values would become correct with a larger sample. :: More data makes the model a better predictor from $T$. It strengthens the dependence on $T$ and never reveals that $L$ is the cause.
- [ ] The values would become correct with conditional SHAP. :: With one feature both value functions coincide. The problem is the missing confounder, not the value function.
:::

:::exercise The sign of a coefficient can flip
Simulate $n = 5000$ rows with seed 2027: $L \sim N(0,1)$, $T = 0.9L + 0.45\,\varepsilon_T$ and $Y = 3000 + 800L - 150T + 200\,\varepsilon_Y$. In this world, warming *reduces* the total: the direct effect of $T$ is $-150$. Fit two linear regressions, $Y$ on $T$ alone and $Y$ on $T$ and $L$. Report the coefficient of $T$ in each and explain the first from the equations.
---solution---
```python run
r = np.random.default_rng(2027)
n = 5000
L2 = r.normal(size=n)
T2 = 0.9 * L2 + 0.45 * r.normal(size=n)
Y2 = 3000 + 800 * L2 - 150 * T2 + 200 * r.normal(size=n)
print("coefficient of T, alone:   ", LinearRegression().fit(T2[:, None], Y2).coef_.round(0))
print("coefficients of T and L:   ", LinearRegression().fit(np.c_[T2, L2], Y2).coef_.round(0))
print("theory for T alone: -150 + 800 * cov(L, T) / var(T) =", round(-150 + 800 * 0.9 / (0.9 ** 2 + 0.45 ** 2)))
```

With $L$ in the regression, the coefficient of $T$ is close to the true direct effect $-150$. Alone, it is large and *positive*. The regression of $Y$ on $T$ has slope $\operatorname{Cov}(Y,T)/\operatorname{Var}(T)$. From the equations, $\operatorname{Cov}(Y,T) = 800\operatorname{Cov}(L,T) - 150\operatorname{Var}(T)$, with $\operatorname{Cov}(L,T) = 0.9$ and $\operatorname{Var}(T) = 0.9^2 + 0.45^2 = 1.0125$. So the slope is $-150 + 800 \times 0.9/1.0125 \approx 561$. The omitted variable adds its own effect, 800, times the slope of $L$ on $T$. The model that sees only $T$ predicts well and has the wrong sign for the question "what does warming do?".
:::

## Checks before you believe an explanation {#checks}

The explanation of 25 August 2025 looked precise: 1508 counts for `tmax_c`, 550 for the weekday. Would the same numbers come out of a model fitted to slightly different days, or of the fast library that most people use in place of the definition? If you never ask, you may present numbers that nobody can obtain a second time.

An explanation is a computed claim. The course's question applies: what is the cheapest test that could refute it? Three tests cost a few lines each.

### Does it survive a different training sample?

The explanation of 25 August 2025 came from one fitted model. Refit on bootstrap samples of the training days (rows drawn with replacement, as in [week 4](week4.html#bootstrap)) and explain the same day again.

```python run title="The same day, eight refits"
rows = []
for s in range(8):
    idx = np.random.default_rng(s).integers(0, len(Xtr), len(Xtr))
    rows.append(shapley(make().fit(Xtr[idx], ytr[idx]), Xte[i]))
rows = np.array(rows)
both = rows[:, 0] + rows[:, 1]
print(pd.DataFrame({"min": rows.min(axis=0), "mean": rows.mean(axis=0), "max": rows.max(axis=0)}, index=F).round(0))
print("tmax_c + tmin_c together:  min", round(both.min()), " mean", round(both.mean()), " max", round(both.max()))
```

The value for `weekend` is stable: every refit gives between 525 and 572. The value for `tmax_c` ranges from 960 to 1933, and `tmin_c` from $-600$ to 58. The answer "`tmax_c` adds 1508 and `tmin_c` takes away 90" looked precise. Across refits the two temperature columns trade credit, as in the widget. Their sum also moves, from 793 to 1660: this day lies at the hot edge of the data, where few training days constrain the model. Report the ranges, not one number.

:::predict You shuffle the training outcomes, so that each day gets the count of a random other day, and fit the same boosted model. It has learned nothing real. Will its SHAP values look different in kind from those of the real model?
No. The model fitted to shuffled outcomes still produces predictions that vary with its inputs, because 200 trees fit noise. Its SHAP values are non-zero, add up with the base value to its predictions, and can be drawn as the same tidy bar chart. Nothing in the picture reveals that the model is worthless. Only the test error does.
:::

### Does a worthless model get a convincing explanation?

```python run title="A model of shuffled outcomes"
y_shuffled = np.random.default_rng(2027).permutation(ytr)
junk = make().fit(Xtr, y_shuffled)
print("test MAE of the junk model:", round(np.abs(yte - junk.predict(Xte)).mean()), "  of the training mean:", round(np.abs(yte - ytr.mean()).mean()))
k = int(np.argmax(junk.predict(Xte)))
phi_junk = shapley(junk, Xte[k])
print("its highest prediction:", round(junk.predict(Xte[k:k + 1])[0]), " background average:", round(junk.predict(background).mean()))
print({f: round(v_) for f, v_ in zip(F, phi_junk)}, " sum:", round(phi_junk.sum()))
p = permutation_importance(junk, Xte, yte, scoring="neg_mean_absolute_error", n_repeats=10, random_state=2027)
print("permutation importance on the test set:", {f: round(m) for f, m in zip(F, p.importances_mean)})
```

The junk model is no better than predicting the mean (1240 against 1245). Its explanation still has the usual form: a base value of 2541, a contribution of 1340 from `tmax_c`, smaller ones from the rest, and a sum that with the base value gives the prediction exactly.

The last line shows which method notices. Permutation importance on held-out data uses the true outcomes, and for a model that has learned nothing it stays near zero (between $-49$ and 63 here, against 566 for the real model). SHAP values and PD curves never look at $y$, so they cannot notice. Adebayo and others found image explanation methods whose pictures hardly changed when the model was randomised ([Sanity checks for saliency maps](https://arxiv.org/abs/1810.03292)).

:::key Evaluate first, explain second
An explanation inherits the quality of the model. Report the test error and a trivial baseline before any explanation, and do not explain a model that fails to beat the baseline.
:::

### Does the library agree with the definition?

For `boost` the library differed from the definition on a few days and passed its own test. Here is the same explainer on a different model: a single deep tree.

```python run fail title="The same explainer on a deep tree"
deep = DecisionTreeRegressor(min_samples_leaf=5, random_state=2027).fit(Xtr, ytr)
print("depth:", deep.get_depth(), " leaves:", deep.get_n_leaves())
shap.TreeExplainer(deep, data=background, feature_perturbation="interventional")(Xte)
```

The library stops with an error: for at least one row, the values plus the base value do not equal the model's output. That is the efficiency property, and the library tests it for you. The message offers a switch, `check_additivity=False`, that silences the test.

```python run title="What the switch would have hidden"
quiet = shap.TreeExplainer(deep, data=background, feature_perturbation="interventional")(Xte, check_additivity=False)
gap = np.abs(quiet.values.sum(axis=1) + quiet.base_values - deep.predict(Xte))
worst = int(np.argmax(gap))
print("rows where base value + values differ from the prediction by more than 1:", int((gap > 1).sum()), "of", len(Xte), "  largest gap:", round(gap.max()))
print("library:   ", quiet.values[worst].round(0))
exact_deep = np.array([shapley(deep, x) for x in Xte])
print("definition:", exact_deep[worst].round(0))
print("rows where a value differs from the definition by more than 1:", int((np.abs(quiet.values - exact_deep).max(axis=1) > 1).sum()))
```

Only 3 rows fail the sum test, but on 624 of the 679 rows at least one value differs from the definition by more than one count, because errors in different features cancel in the sum. Efficiency is an identity that you can test on every row, and it is not enough: a small exact computation is the reference that a fast algorithm must match. Never switch off a check to make an error disappear.

:::quiz
A colleague computes SHAP values for 5000 rows with a tree explainer. The library raises "Additivity check failed" and names one row whose values sum to 1795 while the model's output is 3038. The deadline is today. Which action is defensible?
- [ ] Pass `check_additivity=False`, because one row in 5000 cannot change a bar chart. :: The check failing on one row shows that the algorithm and the model disagree. Other rows may be wrong by smaller amounts that the check does not flag, so the whole table is in doubt.
- [ ] Delete the named row and rerun. :: Removing the evidence does not repair the cause. The same disagreement can affect rows that pass the tolerance of the check.
- [ ] Report the values, with a footnote that they are approximate. :: A gap of 1243 on an output of 3038 is not an approximation error. A footnote would present wrong numbers as nearly right.
- [x] Keep the check on, compare the library with a brute-force computation on a few rows, and switch to a method that passes before reporting anything. :: Efficiency is an identity, so a failure means the values are not Shapley values of this model. A small exact reference shows which numbers to trust.
:::

:::exercise An explanation audit
A report shows a SHAP bar chart for a model and nothing else. Write four questions you would ask before using it, each tied to something computed on this page, and say what answer would make you distrust the chart.
---solution---
One good set of four, with the evidence from this page behind each.

1. **How does the model compare with a trivial baseline on held-out data?** The junk model had a tidy explanation and a test error no better than that of the training mean. If the model does not clearly beat the baseline, the chart explains noise.
2. **Which value function and which background?** In the product exercise, the same row had $\phi_2 = 8$ with one background and 4 with another. In the two-feature simulation, an unused feature got 0 interventionally and about 0.9 conditionally. A chart without this information cannot be interpreted.
3. **How dependent are the features?** `tmax_c` and `tmin_c` have correlation 0.89, and across eight refits the value of `tmax_c` for one day ranged from 960 to 1933. With strongly dependent features, credit moves between them from one fit to the next.
4. **Is the claim about the model or about the world?** In the confounded simulation the model relied on $T$ and an intervention on $T$ changed nothing. If the report's conclusion is an action ("raise this to increase that"), the chart does not support it.

Other acceptable questions: does the base value plus the sum of values equal the prediction on every row (necessary, and as `boost` showed not sufficient), and does the explanation survive a different seed or sample. A weak answer to any one of these is a reason to return the report, not to guess.
:::

## Common mistakes {#mistakes}

| Mistake | What goes wrong | Do this |
|---|---|---|
| Reading importance as cause | A proxy for a confounder gets the credit; an intervention does nothing | State that the result describes the model; name plausible confounders |
| Explaining before evaluating | A model of shuffled outcomes gets the same tidy chart | Report held-out error and a baseline first |
| "Low importance, so unrelated" | A correlated twin carried the information (`tmin_c`: 35, then 238) | Refit without the twin, or shuffle the group together |
| Comparing raw coefficients | The ratio depends on units (millimetres or metres) | Compare per standard deviation, or standardise first |
| Reading a PD curve where no data lie | The curve averages impossible rows (96 percent at 0 degrees) | Draw the data under the curve; draw ICE curves; check dependence |
| Reading a flat PD curve as "no effect" | Opposite effects cancel in the average | Look at ICE curves for crossing lines |
| Quoting a SHAP value without its background | The same row gives 8 or 4 with different backgrounds | State the background and the value function |
| Treating a SHAP value as "the effect" | It is an average over coalitions (800, between 600 and 1000) | For "what if this were different", compute that difference directly |
| One seed, one fit | Local surrogate slopes change sign; credit moves between twins | Repeat over seeds and bootstrap refits; report the range |
| Silencing a failed check | Wrong values are reported with full confidence | Test efficiency; compare with a brute-force case |

:::quiz
You have a classifier with 40 features, several of them strongly correlated, and one hour before a meeting. You may report only one of the following. Assume the audience will decide whether to deploy the model. Which is most defensible?
- [ ] A SHAP bar chart of the 40 features, computed on the training set. :: With correlated features the split of credit is unstable, and a chart on the training set says nothing about whether the model predicts new cases.
- [ ] The PD curves of the three most important features. :: Curves describe the shape of the model's dependence. With correlated features they average over impossible rows, and they do not show whether the model is good.
- [x] Held-out error against a simple baseline, then permutation importance of *groups* of correlated features, with its spread over repeats. :: Deployment depends first on whether the model predicts well. Grouped importance on held-out data uses the true outcomes, avoids splitting credit inside a group, and comes with a measure of its own noise.
- [ ] Ten counterfactual examples. :: They illustrate single cases vividly, but they are not unique and say nothing about overall quality.
:::

## Key terms {#terms ref}

:::cards
- Local explanation :: An account of one prediction $f(x)$. Examples: Shapley values, a local surrogate, a counterfactual.
- Global explanation :: A description of how $f$ behaves over a stated population of inputs. Examples: permutation importance, partial dependence.
- Model versus world :: Explanation methods describe the fitted function. What an intervention would do to the real outcome is a separate, causal question.
- Standardised coefficient :: A linear coefficient times the standard deviation of its feature: the change in prediction for a typical change in the input.
- Permutation importance :: Increase in held-out loss when one column is shuffled and the fitted model is kept. Uses the true outcomes.
- Synthetic row :: A row made by combining feature values from different real rows. With dependent features it may be impossible.
- ICE curve :: Predictions for one row while a single feature runs over a grid and the rest stay fixed. Nothing is averaged.
- Partial dependence :: The pointwise average of all ICE curves: $\mathbb{E}f(g, X_{-j})$, over the marginal distribution of the other features.
- Interaction :: The effect of one feature depends on the value of another. ICE curves that are not parallel reveal it.
- Value function :: $v(S)$: what a coalition $S$ of players earns. For a model: the expected prediction when only the features in $S$ are known.
- Shapley value :: A player's marginal contribution $v(S\cup\{j\}) - v(S)$, averaged over all orders in which players can enter.
- Efficiency :: Shapley values sum to $v(N) - v(\emptyset)$. For a model: prediction minus average prediction. A testable identity.
- Null player :: A player that never changes the value of any coalition. Its Shapley value is zero.
- Background data :: The rows that supply values for absent features. They define the base value and change every SHAP value.
- Interventional SHAP :: $v(S) = \mathbb{E}f(x_S, X_{-S})$: absent features drawn from the background, ignoring dependence. Unused features get zero.
- Conditional SHAP :: $v(S) = \mathbb{E}[f(X)\mid X_S = x_S]$. Stays on the data; a feature the model never reads can get credit.
- Local surrogate :: A simple model fitted to the black box's predictions near one row, with kernel weights. Depends on width and seed.
- Counterfactual explanation :: A nearby input whose prediction reaches a target. Concrete, not unique, and possibly an impossible row.
- Confounder :: A variable that causes both a feature and the outcome. It makes the feature predictive without making it a cause.
- Sanity check :: A test that an explanation should fail when it ought to: shuffled outcomes, a new seed, or a brute-force reference.
:::
