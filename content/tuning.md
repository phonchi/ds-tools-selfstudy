# Tuning and experiment tracking

You have a model and a validation score, but you need to decide which settings to keep. In this chapter you will compare search strategies with a fixed computation budget, estimate the optimism caused by choosing the best noisy score and build a record of your experiments. The examples use an artificial search surface whose optimum is known and a historical bridge prediction task whose future errors are unknown. Keep the distinction between these experiments in mind. The first explains a mechanism and the second shows what a real evaluation must protect.

From the project root, prepare the optional dependencies once.

```bash
uv sync --locked --group toolbox
```

Use `uv run --group toolbox python` for the Python session on this page.

## What are you choosing? {#choice}

This page is an optional toolbox for the day when a model has settings that you must choose yourself; it builds on [week 5](week5.html#cv). You try four values of one setting and report the best of the four scores. Which value was really best, and is the reported score still honest? Before you can answer, you must separate what the model learns from what you choose.

A parameter is a quantity estimated by fitting a model, such as the slope of a linear regression. A hyperparameter controls the fitting procedure or model family. Ridge regression minimises squared residuals (a residual is an observed value minus the predicted one) plus a penalty on squared coefficients. Its penalty strength is a hyperparameter. A larger penalty generally shrinks the coefficient vector towards zero. Its value can affect both the sensitivity to the sample and the approximation error.

If you select the penalty using training loss alone, the unpenalised fit can win because its optimisation criterion allows the smallest training residual sum of squares. This contest does not measure generalisation, that is, how well the model predicts new cases. You need to evaluate predictions for records whose outcomes were unavailable during the fitting process.

Here is an hourly historical forecasting task. Predict using the hour and the recorded count at the same hour a day earlier. Remove rows with unavailable features or targets. We use an earlier period to fit and a later period to evaluate.

```python run
import numpy as np
import pandas as pd
from src.bridge import load_hourly
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
d = load_hourly()
d = d[d.timestamp.dt.year.eq(2019)].copy()
assert d.timestamp.diff().dropna().eq(pd.Timedelta(hours=1)).all()
d["lag"] = d.total.shift(24)
h = d.timestamp.dt.hour * 2*np.pi/24
d["sin"],d["cos"] = np.sin(h),np.cos(h)
d = d.dropna()
X = d[["lag","sin","cos"]]
y = d.total
cut = int(.7*len(d))
for alpha in [.01,1,100,10000]:
    model = make_pipeline(StandardScaler(),Ridge(alpha=alpha))
    model.fit(X.iloc[:cut],y.iloc[:cut])
    print(alpha,round(mean_absolute_error(y.iloc[cut:],model.predict(X.iloc[cut:])),2))
```

In the code, `make_pipeline` joins the scaling step and the model into one object, and `fit` is called with the earlier rows only, so both steps learn from those rows alone ([week 5](week5.html#pipeline)). The printed number is the mean absolute error: the average distance between the prediction and the recorded count, in counts per hour ([week 5](week5.html#metrics)). The lag is the count at the same hour one day earlier.

The lag is available before the forecast if the sensor has delivered its previous measurements. The validation score depends on the choice of period. A change in commute behaviour or sensor calibration could make another period harder. Keep the feature computation fixed across candidates so that the comparison isolates the chosen hyperparameter.

The forecast origin is immediately before the target hour begins, for a succession of hourly predictions. For example, before the hour beginning at 08:00 on 2019-01-02, use the completed count labelled 08:00 on 2019-01-01. Assume it has arrived by the forecast origin. Within each evaluation period, coefficients remain fixed while lag inputs are refreshed as observations arrive. This is not a batch of forecasts issued at the start of the evaluation period. The timestamp assertion checks the hourly label grid before using a row shift; local daylight-saving labels still require interpretation.

## Grid and random search {#search}

Each trial of a setting costs at least one model fit, and a fit can take minutes or hours. With three settings and five values for each, a full table already needs 125 trials. You need a plan for where to spend a limited number of trials.

A grid enumerates combinations of selected values. Random search samples settings from distributions. Suppose only one coordinate matters. A grid spends most of its trials repeating the same important coordinate with different irrelevant coordinates. A continuous random search almost surely (that is, with probability one) samples a different value of the important coordinate at each draw.

```python run
rng = np.random.default_rng(2027)
from itertools import product
grid = np.array(list(product(np.linspace(0,1,5),repeat=3)))
random = rng.uniform(0,1,grid.shape)
def loss(a):
    return (a[:,0]-.37)**2
for name,a in [("grid",grid),("random",random)]:
    print(name,len(a),len(np.unique(a[:,0])),round(loss(a).min(),6))
```

The artificial objective ignores the other coordinates. For a target region occupying fraction $p$ of a random trial's probability distribution, the probability of visiting it with independent draws is $1-(1-p)^n$. This is one minus the probability of missing $n$ times, and the misses multiply because the draws are [independent](chance.html#independence). This formula assumes that the region and the sampling distribution are fixed. It does not describe an adaptive search whose distributions change after feedback.

:::widget tune-search Where is the good region?
Change the budget and compare how the simulated grid and random points cover a narrow vertical region.
:::

A grid remains useful for a small discrete space, especially when each setting is scientifically meaningful and the goal is to compare effects. Random search can be inefficient if the distribution assigns little mass to sensible values. Choose ranges from subject knowledge. For a positive scale spanning orders of magnitude, choose a uniform distribution for its logarithm. This assigns equal probability to intervals with equal ratios of endpoints.

:::exercise Budget and coverage
Compute the probability of hitting a region of probability mass .02 with independent draws. Compare budgets of 20 and 100.
---solution---
```python run
for n in [20,100]:
    print(n, round(1-(1-.02)**n,4))
```
The complement is the probability of missing on every draw. More draws reduce this probability, but the additional benefit from each draw declines. A region of the same geometric size can have different probability under another sampling distribution, so specify that distribution with your budget.
:::

## Search with feedback {#adaptive}

Grid search and random search do not learn: trial 40 is chosen without a look at trials 1 to 39. When one trial is expensive, you want later trials to use what earlier ones showed. The methods here do that, and each of them can be misled by noisy early results.

Bayesian optimisation uses observations of objective values to choose promising future evaluations. A surrogate describes what the objective might look like in unexplored regions. An acquisition rule balances searching near good observed settings and exploring uncertain regions. Surrogate accuracy matters, especially near the optimum.

Optuna provides an interface in which an objective receives a trial, suggests settings and returns a score. Here the tree-structured Parzen estimator (TPE) sampler uses past trials to guide suggestions. We use the known artificial objective so you can inspect the result without spending time on model fits.

```python run
import optuna
optuna.logging.set_verbosity(optuna.logging.ERROR)
def objective(trial):
    a = trial.suggest_float("a",0,1)
    b = trial.suggest_float("b",0,1)
    return (a-.37)**2 + .01*(b-.8)**2
study = optuna.create_study(direction="minimize",sampler=optuna.samplers.TPESampler(seed=2027))
study.optimize(objective,n_trials=40)
print(study.best_params,round(study.best_value,6))
```

A promising surrogate is itself based on noisy estimates. It can spend much of a budget around a setting that happened to receive a favourable score. Retain each trial, including failures, to see which areas were explored. For model tuning, each objective call might be a complete validation procedure. Multiply the number of trials by the number of folds to estimate the number of fits before starting.

Successive halving assigns a small resource to many candidates, removes poorly scoring candidates and increases the resource for survivors. Resources can be training examples or training iterations. The assumption is that early performance carries information about performance under a larger resource. Some models learn slowly and would be removed before their strengths appear.

```python run
candidates = list(range(16))
resource = 10
while len(candidates)>1:
    print("candidates",len(candidates),"resource per candidate",resource)
    score = [(abs(a-9)+rng.normal(0,2/np.sqrt(resource)),a) for a in candidates]
    candidates = [a for _,a in sorted(score)[:len(candidates)//2]]
    resource *= 2
print("survivor",candidates)
```

The simulated scores become less noisy with more resource. Real training curves may cross because different methods have different rates of improvement. Successive halving cannot undo the elimination of a strong candidate. If the resource is data size, the subsets must preserve the structure of the intended forecast. For example, sampling individual hours randomly may destroy a time-dependent training procedure.

## The winner's curse {#winner}

Suppose you try 100 settings, the best one has an error of 0.8 where the others are near 1.0, and you report 0.8. On new data the chosen model gives about 1.0 again. No calculation was wrong: the mistake is in which number you reported.

A validation score is an estimate from finite data. Even when every candidate has the same true risk (the average loss over all future cases, see [week 5](week5.html#loss)), differences in estimated risk will appear. Selecting the smallest estimated error selects favourable noise. The resulting estimate is optimistic on average. This phenomenon is called the winner's curse.

```python run
for n in [1,10,100,1000]:
    scores = rng.normal(1,.1,size=(2000,n))
    chosen = scores.argmin(axis=1)
    fresh = rng.normal(1,.1,size=len(chosen))
    print(n,round(scores.min(axis=1).mean(),3),round(fresh.mean(),3))
```

The simulation assumes independent Gaussian score errors and equal true risks. Actual scores obtained on the same validation sample are correlated. The magnitude of the effect depends on this correlation and on the differences between true risks. Perfectly identical errors across candidates would produce no additional selection optimism from comparing them.

:::predict If all candidates have equal true risk, does a larger search create a better population predictor?
It creates more opportunities to select a favourable estimated risk. By assumption every selected candidate has the same true risk.
:::

:::widget tune-winner The cheapest score in a noisy contest
Increase the number of simulated candidates. The selected point is the minimum on the validation axis; its independent test score need not be low.
:::

:::exercise Estimate optimism
Use the simulation to estimate the average difference between the selected validation error and the true risk. Compare two search budgets using the same noise scale.
---solution---
```python run
for n in [5,50]:
    z = rng.normal(1,.1,(5000,n))
    print(n,round(1-z.min(axis=1).mean(),4))
```
The gap is positive because minimisation tends to select downward fluctuations. It increases in expectation as more independent candidates participate. This does not imply that real tuning is useless, because candidates in practice may also differ in true risk. It means the selected score must be evaluated separately.
:::

## Nested validation {#nested}

A test set becomes another validation set if you repeatedly use its results to change the model. Nested cross-validation separates the selection procedure from its evaluation. Each outer fold supplies an untouched evaluation set. Within its training portion, an inner validation loop picks a setting. Refit on that outer training portion and evaluate once on the outer evaluation portion.

For time-dependent data, use ordered folds. A model that forecasts tomorrow must train on the past. Overlapping lag histories are permissible if the measurements would be available at prediction time. Longer horizon labels may require a gap between training and validation to prevent training outcomes from overlapping the prediction period.

```python run
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
for tr,te in TimeSeriesSplit(3).split(X):
    search = GridSearchCV(make_pipeline(StandardScaler(),Ridge()),
        {"ridge__alpha":[.01,1,100,10000]},
        cv=TimeSeriesSplit(3),scoring="neg_mean_absolute_error")
    search.fit(X.iloc[tr],y.iloc[tr])
    error = mean_absolute_error(y.iloc[te],search.predict(X.iloc[te]))
    print(search.best_params_,round(error,2))
```

The outer scores estimate the performance of a selection and refitting procedure at the particular training sizes and evaluation periods. They are not independent replicates because training sets overlap. A standard error (how much an average would move from sample to sample, see [week 4](week4.html#sampling)) computed as if the outer folds were independent can therefore be misleading. Report the individual periods and scores. A later evaluation period may reveal a shift in the distribution.

:::exercise Inspect the temporal split
Print the final training time and first evaluation time for each outer split. Explain why their ordering matters.
---solution---
```python run
for tr,te in TimeSeriesSplit(3).split(X):
    print(d.timestamp.iloc[tr[-1]],d.timestamp.iloc[te[0]])
```
Each training interval ends before its evaluation interval begins. This protects the evaluation against fitting on future outcomes. It does not protect against a feature computed using future data, so audit every input separately.
:::

## A record you can read again {#log}

Three weeks after a search you find a note that says "best error 0.31, penalty 100". You cannot tell which data, which split or which version of the code produced it, so you cannot repeat it and nobody can check it.

A best score without its context is difficult to interpret. A log should contain candidate settings, split definition, metric, data identity, seed, software environment and code identity. Record whether an evaluation failed. Never silently replace a failed trial with an excellent score. A Git hash identifies committed code, but if the working tree is dirty, the hash alone does not describe the execution. A Git hash is the identifier of one commit, a save point with a note, and the working tree is dirty when files have changed since that save. Git never saves by itself ([First steps](first_steps.html#git)).

```python run
import json
from pathlib import Path
records = [{"trial":t.number,"settings":t.params,"loss":t.value,
            "state":t.state.name,"seed":2027,"git_hash":None}
           for t in study.trials]
path = Path("data/clean/tuning.jsonl")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text("".join(json.dumps(r)+"\n" for r in records))
print(len(path.read_text().splitlines()))
```

The null hash in this teaching example identifies an unrecorded code version. In your own repository capture the hash with `git rev-parse HEAD` and check the working tree before starting the search. JSON Lines stores one object per line, allowing you to append completed trials. CSV is also suitable when all trials share the same columns. Save artifacts such as fitted models under names linked to trial identifiers.

When the experiment grows, dedicated tracking tools include [MLflow](https://mlflow.org/docs/latest/) and [Weights & Biases](https://docs.wandb.ai/). Review their data destinations before enabling them. Keep sensitive inputs and credentials out of tracking records.

## Check your judgement {#checks}

:::quiz
A ridge fit estimates coefficients using training data. Which quantity is selected using validation?
- [x] Penalty strength. :: The penalty controls the fitting criterion and can be chosen by comparing held-out predictions.
- [ ] Every training residual. :: Residuals are computed from fitted predictions and observed training outcomes.
- [ ] The raw target observations. :: These are measured values rather than settings of the fitting algorithm.
- [ ] The fitted coefficient vector directly. :: The fitting algorithm estimates those coefficients conditional on the penalty strength.
:::

:::quiz
A grid repeats the same important coordinate with many irrelevant settings. Which search can sample more distinct important coordinates at equal budget?
- [ ] A finer grid on irrelevant axes. :: This increases repetitions along the important coordinate and consumes more evaluations.
- [x] Continuous random sampling. :: Independent continuous draws almost surely give distinct values on the important coordinate.
- [ ] Repeating the original grid. :: With the same coordinates this cannot explore new values of the important dimension.
- [ ] Sorting the grid alphabetically. :: Changing execution order does not change the set of evaluated configurations.
:::

:::quiz
An early training score is poor, but the final score would be excellent. Which method risks eliminating this candidate?
- [ ] Exhaustive full-resource evaluation. :: Each candidate receives the complete budget before it is compared.
- [ ] Random full-resource evaluation. :: A sampled candidate is evaluated at full resource in this specified procedure.
- [x] Successive halving. :: Early scores determine survival, so slowly improving candidates can be discarded prematurely.
- [ ] Logging final results. :: Recording scores alone makes no decision about candidate survival.
:::

:::quiz
Independent estimates have equal true error and zero-mean noise. You choose the smallest among many. What is expected?
- [ ] The true error decreases. :: Equality of true errors rules out genuine improvement in this simulation.
- [ ] The selected noise has positive mean. :: Minimisation favours negative fluctuations rather than positive fluctuations.
- [ ] The independent test score must match. :: A fresh estimate has new noise and is not constrained to equal the selected estimate.
- [x] The selected estimate is optimistic. :: The minimum preferentially selects negative noise even though individual estimates are unbiased.
:::

:::quiz
You alter settings repeatedly after reading your test scores. What has happened?
- [x] The test is being used for selection. :: Decisions now depend on test outcomes and the reported performance can become optimistic.
- [ ] The test becomes larger. :: Repeated inspection creates no additional independent observations.
- [ ] The training sample becomes independent. :: Selection based on the test introduces dependence rather than removing it.
- [ ] The model parameters are unchanged by definition. :: Changing settings and refitting can change fitted coefficients and predictions.
:::

:::quiz
In an outer fold, which observations may an inner search use?
- [ ] All outer evaluation outcomes. :: Those outcomes would influence selection and compromise the outer evaluation.
- [x] Only the outer training portion. :: Inner fitting and selection can use this portion while outer evaluation remains untouched.
- [ ] Only the outer evaluation portion. :: This makes the supposedly independent evaluation set into the selection sample.
- [ ] Future observations outside both portions. :: Extra future information violates the forecast information boundary.
:::

:::quiz
Two nested folds have overlapping training subsets. Can their scores be assumed independent?
- [ ] Yes, because the evaluation sets differ. :: Shared training observations can produce correlated fitted models and errors.
- [ ] Yes, if the metric is absolute error. :: Changing the loss does not remove dependence between the fitted models.
- [x] No, independence requires justification. :: Training overlap and temporal dependence can both induce score dependence.
- [ ] Yes, if the same seed is used. :: A shared seed does not establish probabilistic independence between results.
:::

:::quiz
A record contains only the best loss and a hyperparameter value. What is essential for rerunning it?
- [ ] A nicer chart. :: Visual presentation cannot identify the original data and execution procedure.
- [ ] A changed seed. :: A new seed defines a new experiment rather than reconstructing the original one.
- [ ] Only the model name. :: The name alone omits data, splits, code and execution settings.
- [x] Data, code, split and environment identity. :: These describe the evaluation conditions under which the score was produced.
:::

## Key terms {#terms ref}

:::cards
- Parameter :: Quantity estimated during fitting.
- Hyperparameter :: Setting controlling the fitting procedure.
- Grid search :: Evaluation of a product of candidate lists.
- Random search :: Sampling configurations from distributions.
- Surrogate :: Approximation to an expensive objective.
- Acquisition :: Criterion for choosing a new evaluation.
- Successive halving :: Filtering candidates with increasing resources.
- Budget :: Limit on evaluation effort.
- Winner's curse :: Optimism induced by selecting a favourable estimate.
- Inner fold :: Data partition for model selection.
- Outer fold :: Data partition for evaluating the selection procedure.
- Trial log :: Persistent record of each candidate evaluation.
:::
