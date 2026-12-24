# Week 5

### What you will be able to do

Say what a test score estimates and what it does not. Build a pipeline that cannot look at its own test data. Recognise five kinds of leakage, choose a validation scheme that matches how the model will be used, compare every model with a simple baseline, and report a forecast with its uncertainty.

**If you have thirty minutes after the lectures**, reread [the model of nothing](#noise) and [pipelines](#pipeline), then the table in [a catalogue of leaks](#leakage). The sections marked *Optional* go beyond the lecture.

Keep your own `bridge-lab` folder open and type the commands. The code blocks form one session: run them in order. [Lab 5](lab5.html) is extra practice that starts from the first section.

You need the project from [Set up your computer](setup.html) and the ideas of simulation from [week 4](week4.html). The machine-learning library is [scikit-learn](https://scikit-learn.org/stable/), which is already in your lock file.

### What you still learn when an AI can do it

| Be able to do it yourself | Be able to read it | Give it to an AI |
|---|---|---|
| ask: is this known when we predict? | a pipeline | trying many settings |
| choose the baseline and the split | a cross-validation | plots of the errors |
| decide which score to report | an importance plot | rewriting code as a pipeline |

A leak can make a score *look* better than it is. An AI that is asked for a better score may therefore deliver a leak.

## What is a model? {#model mon}

You want to know how many bicycles will cross the bridge tomorrow. Nobody can look it up. But you have old days, and for each of them you know the temperature *and* the count. Can the old days help you to answer for a new one? This is what a **model** is for: it is a function whose input is something you know, and whose output is a guess about something you do not know.

Here are six invented days, small enough to check by hand.

```python run session=model
import numpy as np
temp  = np.array([5, 10, 12, 18, 22, 25])
count = np.array([1100, 1500, 1900, 2300, 2600, 3200])
```

Some words that are used in the whole chapter:

| Word | Meaning | Here |
|---|---|---|
| **case**, or row | one example | one day |
| **feature** | what you know when you make the guess | the temperature |
| **target** | what you want to guess | the count |
| **fit** | choose the function with the help of examples whose target is known | choose a line |
| **predict** | apply the chosen function to a case | read the line at 20 degrees |

The simplest function is a line, $\text{count}\approx a+b\cdot\text{temp}$. No line goes through all six points, so we take the line for which the sum of the squared errors is smallest.

You know this problem from linear algebra. Six points give six equations for two unknowns, $A\beta=y$, with a column of ones and the column of temperatures in $A$. The system has no solution. The best we can do is to replace $y$ by the closest vector that *can* be written as $A\beta$, its **projection** onto the column space of $A$.

```python run session=model
A = np.column_stack([np.ones(6), temp])
beta = np.linalg.solve(A.T @ A, A.T @ count)        # the normal equations
print("a, b            :", beta.round(1))
print("errors          :", (count - A @ beta).round(0))
print("orthogonal to A :", (A.T @ (count - A @ beta)).round(6) + 0.0)
```

scikit-learn is a library with many kinds of models. All of them have the same two commands, `fit` and `predict`. For the line it gives the same answer:

```python run session=model
from sklearn.linear_model import LinearRegression
model = LinearRegression().fit(temp.reshape(-1, 1), count)    # one column of features
print("a, b       :", round(model.intercept_, 1), model.coef_.round(1))
print("20 degrees :", model.predict([[20]]).round(0))
```

`reshape(-1, 1)` turns the vector into a matrix with one column, because a model expects one row per case and one column per feature.

### Practice questions and the exam

How good is the model? You could measure its errors on the six days. But the line was *chosen* to make these errors small. It is like testing a student with exactly the questions that were practised. A student who has learned the answers by heart gets full marks and has understood nothing.

Take a more flexible function, a polynomial of degree 5. It has six coefficients, so it can go through all six points.

```python run session=model
line, poly = np.polyfit(temp, count, 1), np.polyfit(temp, count, 5)
for name, c in [("line", line), ("degree 5", poly)]:
    print(f"{name:9} largest error on the six days: {abs(count - np.polyval(c, temp)).max():6.1f}"
          f"   guess for 2 degrees: {np.polyval(c, 2):5.0f}")
```

On the six known days the polynomial makes no error. For a cold day with 2 degrees, however, it promises more bicycles than on the warmest day of all, while the line gives a sensible number. It has learned the answers by heart. This is called **overfitting**. A model has no intention, of course. It is just flexible enough to follow every accident in the data.

So we keep the two things apart. The **training set** contains the cases used for fitting: the practice questions. The **test set** contains cases that the model has never met: the exam. Only the exam tells you how the model does on new cases.

### Guessing a category

Sometimes the target is not a number but a category, such as *busy* or *quiet*, *ill* or *healthy*. Such a model is called a **classifier**. The simplest one calculates a number and compares it with a threshold. Its **accuracy** is the fraction of correct guesses.

Always ask what a model reaches without knowing anything. If half of the people are ill, tossing a coin gives an accuracy of about 50%. This comparison is called a **baseline**. An accuracy of 98% sounds wonderful next to it. The next section shows how to get it from nothing.

:::quiz
A model was fitted to 40 days. On these 40 days its average error is 10 bicycles. On 40 other days the average error is 600. What do you report to someone who wants to use it tomorrow?
- [x] About 600, the error on days that the model had not seen. :: Tomorrow is a new day. The large gap between the two numbers also tells you that the model overfits.
- [ ] 10, because the model has shown that it can be this good. :: It was fitted to exactly these days. Tomorrow is not one of them.
- [ ] 305, the average of both numbers. :: The first number answers a different question. Averaging mixes practice with the exam.
- [ ] Neither, because a model must have no error. :: Every useful model makes errors. The question is how large they are on new cases.
:::

## A brilliant model of nothing {#noise mon}

"98% accurate" is a sentence that sells products and fills newspapers. In this section you build a model with this accuracy from data that contain **nothing at all**, with a method that looks careful. If you can build it, you can recognise it.

A small study measures 5000 features on each of 50 people. Half of the people have a condition and half do not. The team keeps the 20 features that differ most between the two groups, fits a classifier, and checks it with cross-validation, a method that always tests on people the classifier was not fitted to. We will define it properly below. For now, read the code as a story: make data, keep the 20 best columns, test the classifier.

```python run hide
import sklearn.ensemble, scipy.linalg, scipy.stats
from threadpoolctl import threadpool_limits
threadpool_limits(1)
```

Three names in the code are new. `f_classif` gives each column a score: how much do the averages of the two groups differ, compared with the spread inside the groups? `SelectKBest(..., k=20)` keeps the 20 columns with the best score. `LogisticRegression` is a classifier. It calculates a weighted sum of the features, as a line does, and turns it into a probability between 0 and 1.

```python run title="A brilliant classifier, ten times"
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score

def noise_data(seed, n=50, p=5000):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, p))                       # features: pure noise
    y = rng.permutation(np.repeat([0, 1], n // 2))    # labels: 25 zeros, 25 ones, shuffled
    return X, y

def brilliant(seed):
    X, y = noise_data(seed)
    X20 = SelectKBest(f_classif, k=20).fit_transform(X, y)   # keep the 20 best columns
    folds = StratifiedKFold(5, shuffle=True, random_state=seed)
    return cross_val_score(LogisticRegression(), X20, y, cv=folds).mean()

leaky = np.array([brilliant(s) for s in range(2027, 2037)])
print("accuracy, ten data sets:", leaky.round(2))
print("average:", leaky.mean().round(2))
```

The average accuracy is 0.95, and the fifth data set gives 0.98. A team that happened to have that data set would report "98% accurate, cross-validated".

Now read the first function again. The features are random numbers. The labels are a shuffled list. **There is nothing to learn**, and no method can predict these labels better than a coin. The high score is produced entirely by the way we tested.

How would the 98% model do on new people from the same world?

```python run
X, y = noise_data(2031)
chooser = SelectKBest(f_classif, k=20).fit(X, y)
model = LogisticRegression().fit(chooser.transform(X), y)

X_new, y_new = noise_data(1, n=2000)                  # 2000 new people, same 5000 columns
print("cross-validated accuracy:", brilliant(2031).round(2))
print("accuracy on new people:  ", round(model.score(chooser.transform(X_new), y_new), 2))
```

:::predict The cross-validation tested every person with a classifier that had not been fitted to that person. So where did the information come from?
From the choice of columns. `SelectKBest` looked at all 50 labels, including the labels of the people who were later used for testing. By the time cross-validation started, the test answers had already shaped the data. The classifier was fitted without the test rows, but the *columns* were not chosen without them.
:::

### Why noise can look so good

With only 50 people, a random column and the labels are never perfectly uncorrelated. Most correlations are small. But we looked at 5000 columns and kept the most extreme.

```python run
from scipy.stats import norm
r = np.array([np.corrcoef(X[:, j], y)[0, 1] for j in range(5000)])
top = np.sort(np.abs(r))[::-1][:20]
print("typical |correlation| with y:", np.median(np.abs(r)).round(2))
print("the 20 kept columns:", top.min().round(2), "to", top.max().round(2))

gap = 2 * top / np.sqrt(1 - top**2)                   # distance between class means, in within-class sd
print("average gap per kept column:", gap.mean().round(2), "sd")
print("accuracy if 20 independent columns really had such gaps:",
      norm.cdf(np.sqrt((gap**2).sum()) / 2).round(3))
```

A typical column has a correlation of about 0.1 with the labels. The 20 winners all have more than 0.4. In each of them, the two groups of people really are about one standard deviation apart, *in these 50 people*. The code gets this gap from the correlation. Let $\Delta$ be the difference between the two class means, and let $s_{\text{within}}$ and $s_{\text{total}}$ be the standard deviations inside the classes and of the whole column, both computed with denominator $n$. With two classes of equal size,
$$s_{\text{total}}^2=s_{\text{within}}^2+\tfrac14\Delta^2,\qquad |r|=\frac{|\Delta|}{2\,s_{\text{total}}},\qquad\text{so}\qquad \frac{|\Delta|}{s_{\text{within}}}=\frac{2|r|}{\sqrt{1-r^2}}.$$

One such column separates the groups poorly. Twenty of them together separate the groups very well: if the two classes were equally common, and 20 independent normal columns with the same spread in both classes truly had these gaps, the best possible accuracy would be about 0.99. (It is $\Phi(d/2)$, where $\Phi$ is the normal distribution function and $d$ is the square root of the sum of the squared gaps.) The classifier found real separation in the sample. It is separation that we created by selecting, and it includes the test people. In new people the same columns are noise again.

This error has several names: **selection bias**, **feature selection outside the cross-validation**, or more generally **data leakage**: information that would not be available at prediction time was used to build the model. The scikit-learn guide shows [the same trap](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) with a different example.

:::widget w5-noise More noise, better score
Move the slider. The histogram shows how strongly each noise column is correlated with the labels in one simulated data set of 50 people. The accuracy curve averages over 8 such data sets, using a simple classifier that picks the nearer class mean. With 20 columns there is nothing to choose, so both methods agree.
:::

### The repair

The selection is part of the learning. So it must be repeated inside every fold, using only that fold's training rows. In scikit-learn, one line does this: put both steps into a **pipeline**.

```python run
from sklearn.pipeline import make_pipeline

def honest(seed):
    X, y = noise_data(seed)
    pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
    folds = StratifiedKFold(5, shuffle=True, random_state=seed)
    return cross_val_score(pipe, X, y, cv=folds).mean()

repaired = np.array([honest(s) for s in range(2027, 2037)])
print("accuracy, ten data sets:", repaired.round(2))
print("average:", repaired.mean().round(2))
```

The scores now scatter around 0.5, which is the truth. Some are far from 0.5, because each one rests on only 50 people. That scatter is honest too. The average, 0.45, is not exactly 0.5 either: a mean of ten such small studies still moves by a few hundredths.

:::proof Why the honest version is right on average
In this world all features are independent of all labels. Take the labels and the folds as given, and fix one fold. The classifier, *including its choice of columns*, is computed from the training rows only. The features of the test people are fresh noise: they are independent of the training rows, and they have the same distribution for both classes. So the classifier answers "1" with the same probability $q$ for every test person, whatever that person's label is. Each test fold contains five people of each class, so the expected share of correct answers is $\tfrac12 q + \tfrac12(1-q) = \tfrac12$. In the leaky version this argument breaks at the choice of columns, which used the features and labels of the test people.
:::

:::key Everything that looks at the labels is part of the model
Choosing columns, choosing a transformation, choosing a threshold, choosing among ten models: if the data influenced the choice, then the choice must be repeated without the test rows, or checked on data that played no part in it.
:::

:::quiz
In the leaky experiment you replace the logistic regression with the rule from the widget, "choose the nearer class mean", and keep the same leaked selection. What does the simulation show?
- [ ] It falls to about 0.5, because a simple model cannot overfit. :: The damage was done before the classifier was fitted. The kept columns already separate the groups, including the test rows.
- [x] The score stays far above 0.5, because the leak is in the choice of columns. :: The widget above shows it. Only a rule that ignores the columns, such as "always say 1", would stay at 0.5.
- [ ] It becomes honest, provided we use more folds. :: More folds do not change the fact that all labels were used before the folds were made.
- [ ] It cannot be computed, because simple models have no accuracy. :: Any rule that outputs a class has an accuracy.
:::

:::quiz
A colleague says: "I selected the features on all the data, but without looking at accuracy. I only removed columns that are almost constant." Is this the same error?
- [ ] Yes, any calculation on all rows is equally bad. :: The size of the harm depends on what was used. The noise example needs the labels.
- [ ] No, and calculations without labels can never cause a leak. :: They can. A mean over all rows, or over future days, also carries information about test rows, usually less.
- [x] It is a much weaker form: the labels were not used, though the test rows were. Doing it inside the pipeline removes the question. :: The labels of the test rows did not influence the choice, so noise will not turn into a high score this way. The pipeline costs nothing and settles the matter.
- [ ] No, because constant columns are useless. :: They probably are, but usefulness is not the reason why a step is or is not a leak.
:::

## Loss, risk and two kinds of error {#loss mon}

Two forecasts for tomorrow: one is usually very close and sometimes terribly wrong, the other is never close and never terrible. Which one is better? You cannot answer until you have said how much each kind of mistake costs.

To judge a model we must first say what we want. A **prediction problem** has inputs $X$ (the **features**), an output $Y$ (the **target**), and a rule $f$ that turns inputs into a prediction $f(X)$. If $Y$ is a number, such as tomorrow's count, the problem is a **regression**. If it is a category, it is a **classification**.

A **loss** $L(y, f(x))$ says how bad a single prediction is. Common choices are the squared error $(y-f(x))^2$, the absolute error $|y-f(x)|$, and for classes the 0-1 loss: 1 if wrong, 0 if right. The **risk** is the average loss over the whole population of future cases. The symbol $\mathbb E$, the **expectation**, is the average that you would get in the long run over all cases ([Chance from zero](chance.html#spread) introduces the mean):

$$R(f) = \mathbb{E}\,[L(Y, f(X))].$$

We never see the risk, because we never see the whole population. We see $n$ rows. The **training error** is the average loss on the rows that were used to fit $f$. The **test error** is the average loss on rows that were not.

:::theorem A clean test set is fair
Let $f$ be fixed, and let $(X_1,Y_1),\dots,(X_m,Y_m)$ be independent draws from the population that defines $R$, independent of everything used to build $f$. Then the test error $\hat R=\frac1m\sum_i L(Y_i,f(X_i))$ satisfies $\mathbb{E}[\hat R]=R(f)$, and its variance is $\sigma^2/m$, where $\sigma^2$ is the variance of the loss of one case (assumed finite).
:::

The proof is one line: the losses are independent, with the same distribution, and each has mean $R(f)$. The important part is the conditions. If the test rows helped to choose $f$, or if they come from a different population than the future cases, the theorem says nothing.

The training error breaks the first condition. The rule was chosen *because* it does well on those rows. Watch what happens when we fit polynomials of growing degree to 20 points from a sine curve with noise.

```python run fig
import matplotlib.pyplot as plt
f = lambda x: np.sin(2 * np.pi * x)
def sample(rng, n):
    x = rng.uniform(0, 1, n)
    return x, f(x) + rng.normal(0, 0.3, n)

rng = np.random.default_rng(2027)
x, t = sample(rng, 20)
x_test, t_test = sample(rng, 5000)
degrees = range(0, 11)
train, test = [], []
for k in degrees:
    curve = np.polynomial.Polynomial.fit(x, t, k, domain=[0, 1])
    train.append(np.mean((t - curve(x))**2))
    test.append(np.mean((t_test - curve(x_test))**2))
for k in (0, 1, 3, 5, 10):
    print(f"degree {k:2}: training error {train[k]:.3f}   test error {test[k]:.3f}")

fig, ax = plt.subplots(figsize=(8, 3.4))
ax.plot(degrees, train, "o-", label="training error")
ax.plot(degrees, test, "s--", label="test error")
ax.axhline(0.09, color="#8a8578", lw=1, ls=":", label="noise variance 0.09")
ax.set(xlabel="degree of the polynomial", ylabel="mean squared error", yscale="log"); ax.legend();
```

The training error can only go down when we add a degree, because every polynomial of degree 3 is also a polynomial of degree 5. The test error goes down, then up, and at degree 10 it explodes. With degree 3 the model has learned the curve. With degree 10 it has learned the curve *and the accidents of these 20 points*. This is **overfitting**. The opposite, a model too simple to follow the pattern, is **underfitting**.

:::widget w5-fit One sample, ten models
Move the degree. Then press the button that draws fits from 20 other samples. For low degrees the fits agree with each other and miss the truth. For high degrees they disagree with each other. Curves that leave the first picture are cut at its edge. The error picture changes its scale so that every error is visible.
:::

:::deep Bias and variance, precisely
For squared loss, the trade-off is an identity. Suppose $Y=f(x)+\varepsilon$ with $\mathbb{E}[\varepsilon]=0$ and $\operatorname{Var}(\varepsilon)=\sigma^2$, and let $\hat f$ be fitted to a random training set independent of the new $\varepsilon$, with $\hat f(x)$ of finite variance. At a fixed point $x$,
$$\mathbb{E}\big[(Y-\hat f(x))^2\big]=\underbrace{\sigma^2}_{\text{noise}}+\underbrace{\big(\mathbb{E}[\hat f(x)]-f(x)\big)^2}_{\text{bias}^2}+\underbrace{\operatorname{Var}(\hat f(x))}_{\text{variance}}.$$
To see it, write $Y-\hat f=\varepsilon+(f-\mathbb{E}\hat f)+(\mathbb{E}\hat f-\hat f)$ and expand the square. The cross terms have expectation zero: $\varepsilon$ has mean 0 and is independent of $\hat f$, and $\hat f-\mathbb{E}\hat f$ has mean 0. The expectation is over training sets and over the new noise $\varepsilon$. Bias and variance therefore belong to the *method*, not to one fitted curve. Simulation can estimate both, because it can draw as many training sets as we like:

```python run
grid = np.linspace(0.05, 0.95, 91)
print("degree  bias^2  variance   sum")
for k in (0, 1, 3, 5, 7):
    fits = []
    for s in range(500):                              # 500 different training sets
        x, t = sample(np.random.default_rng(s), 20)
        fits.append(np.polynomial.Polynomial.fit(x, t, k, domain=[0, 1])(grid))
    fits = np.array(fits)
    bias2, var = ((fits.mean(0) - f(grid))**2).mean(), fits.var(0).mean()
    print(f"{k:5}  {bias2:7.3f}  {var:7.3f}  {bias2 + var:7.3f}")
```

Among these five, degree 3 has the smallest sum. Low degrees suffer from bias, and high degrees from variance. The change is not perfectly regular: the variance at degree 3 is a little *smaller* than at degree 1, because the slope of a badly fitting line depends on where the 20 points happen to fall. For degree 7, a few samples with wild curves dominate the average, so its numbers are rough. Its bias of 0.016 is within the simulation error. The identity is special to squared loss. The trade-off returns in [Risk, regularisation and selection](risk.html).
:::

:::quiz
Your model has training error 2 and test error 40, on the same scale. Which step is the most sensible first?
- [ ] Use a more flexible model, because an error of 40 is large. :: The model already fits its training data very closely. More flexibility usually increases the gap.
- [ ] Report the average, 21. :: The training error does not estimate future error, so the average has no meaning.
- [ ] Move some test rows into the training set until the errors agree. :: The errors would agree because the test is no longer a test.
- [x] Suspect overfitting: try a simpler or more regularised model, or more data. :: A large gap between the two errors is the sign of a model that learned accidents. Also check that both sets come from the same population.
:::

## Cross-validation {#cv mon}

You keep a fifth of your data as the exam. The model gets 85%. Your friend keeps a *different* fifth and gets 70%. Same data, same model. Which number do you believe, and can you do better than choose the nicer one?

Data usually has three jobs, and each job needs rows of its own.

| Set | Question it answers | How often may you look? |
|---|---|---|
| **Training** | What are the parameters of this model? | As often as you like |
| **Validation** | Which model, which settings, which features? | Often, but every look uses it up a little |
| **Test** | How good is the one model I finally chose? | Once, at the end |

The validation score of the winner is too good, for the same reason as in the noise example: you selected it *because* its score was high. The test set exists to replace that number by a fair one.

With 50 rows, three sets are a luxury. Think of a book with five chapters: each chapter takes a turn as the exam, and the other four are for practice. At the end every chapter has been the exam once. **K-fold cross-validation** lets the training data play both roles. Cut the rows into $K$ groups, called **folds**. Hide one fold, fit on the rest, score on the hidden fold. Do this for every fold and average the $K$ scores.

:::widget w5-cv Five folds, step by step
Press Next. Follow one row: it is hidden exactly once and used for fitting four times. In the last step, look at the five lines.
:::

Here it is by hand, with a data set that does contain a signal: 3 useful columns and 17 useless ones.

```python run
rng = np.random.default_rng(2027)
def signal_data(rng, n, p=20):                        # 3 useful columns, 17 useless ones
    X = rng.normal(size=(n, p))
    chance = 1 / (1 + np.exp(-0.8 * X[:, :3].sum(axis=1)))
    return X, (rng.uniform(size=n) < chance).astype(int)

X, y = signal_data(rng, 60)
order = rng.permutation(60)
scores = []
for fold in np.array_split(order, 5):                 # five groups of 12 rows
    rest = np.setdiff1d(order, fold)
    m = LogisticRegression().fit(X[rest], y[rest])    # learn without the fold
    scores.append(m.score(X[fold], y[fold]))          # score on the fold
print("fold accuracies:", np.round(scores, 2))
print("5-fold estimate:", np.mean(scores).round(3))
```

`cross_val_score(model, X, y, cv=5)` does the same in one line. For a classifier it also keeps the class shares similar in all folds, which is called **stratified** splitting. It [does not shuffle](https://scikit-learn.org/stable/modules/cross_validation.html) unless you ask, so if your file is sorted, pass `KFold(5, shuffle=True, random_state=...)`. For time series, neither is right, as we will see.

### What does the number estimate?

Look at the five fold accuracies above: from 0.50 to 0.75. Each fold has only 12 people, and each uses a different model. So what is 0.617 the accuracy *of*?

It is not the accuracy of one of those five models, and not exactly that of the model you will finally fit to all 60 rows. Suppose the rows are independent draws from one population, the folds have equal size, and **rows are assigned to folds without looking at the data**. Then the cross-validation average is an unbiased estimate of the **expected risk of your procedure when it is trained on $n(K-1)/K$ rows**, averaged over all the training sets you might have had. With $K=5$ that means 80% of your data, so for a method that improves with more data the estimate is slightly pessimistic. [Bates, Hastie and Tibshirani](https://arxiv.org/abs/2104.00673) study this question in detail. Stratified folds do look at the labels, so this argument does not cover them exactly. The difference is usually small, but it exists: with four rows, fair coin labels, two stratified folds and the rule "predict the majority", the expected score is 0.5625, although no rule is right more than half of the time on average.

How precise is it? The usual habit is to report the standard deviation of the fold scores divided by $\sqrt K$. A simulation can test that habit, since there we can come close to the truth. We draw 400 data sets of 60 people and run (stratified) 10-fold cross-validation on each. Then we compare with the accuracy of the model fitted to all 60 rows, measured on 20,000 new people. That benchmark is itself uncertain by about 0.003.

```python run
from scipy.stats import t as student
rng = np.random.default_rng(2027)
X_big, y_big = signal_data(rng, 20000)                # stands in for the population
est, se, truth = [], [], []
for _ in range(400):
    X, y = signal_data(rng, 60)
    s = cross_val_score(LogisticRegression(), X, y, cv=10)
    est.append(s.mean()); se.append(s.std(ddof=1) / np.sqrt(10))
    truth.append(LogisticRegression().fit(X, y).score(X_big, y_big))
est, se, truth = map(np.array, (est, se, truth))
print(f"average CV estimate {est.mean():.3f}, average true accuracy {truth.mean():.3f}")
print(f"real spread of the CV estimate {est.std():.3f}, average reported standard error {se.mean():.3f}")
print(f"95% intervals that contain the true accuracy: {np.mean(abs(est - truth) < student.ppf(.975, 9) * se):.0%}")
print(f"correlation between estimate and truth: {np.corrcoef(est, truth)[0, 1]:.2f}")
```

Three lessons, for this simulated setting:

- On average the estimate agrees with the benchmark.
- The usual standard error is too small: 0.059 instead of 0.076. Intervals that claim 95% contain the benchmark in about 88% of the data sets.
- Data sets with a higher score did not have clearly better models. The correlation is close to zero.

The main reason for the second point is that fold scores are **not independent**. (Smaller contributions: each fold model learns from 54 rows and not 60, and the folds are stratified.) Any two of the ten training sets share most of their rows, and each row is used for testing once and for training nine times.

:::theorem How much too small?
Suppose the $K$ fold scores have the same mean and the same variance $\sigma^2$, and every pair of them has the same covariance $\gamma_K$. Let $s^2$ be the sample variance of the $K$ scores. Then
$$\operatorname{Var}(\text{CV average})=\frac{\sigma^2-\gamma_K}{K}+\gamma_K,\qquad \mathbb{E}\!\left[\frac{s^2}{K}\right]=\frac{\sigma^2-\gamma_K}{K}.$$
On average the usual estimate misses exactly $\gamma_K$. The size and even the sign of $\gamma_K$ depend on the method, the data and $K$. If it is positive, the usual standard error is too small.
:::

[Bengio and Grandvalet](https://www.jmlr.org/papers/v5/grandvalet04a.html) proved that no estimator computed from one K-fold run is unbiased for this variance under all distributions. So write the fold-to-fold spread as a *rough* guide, and say so. An independent test set gives an interval that is easier to defend.

:::quiz
You compare 30 models with 5-fold cross-validation. The best has mean accuracy 0.84. What is the best description of 0.84?
- [ ] An unbiased estimate of the winner's accuracy on new data. :: It would be about right for a procedure chosen in advance. This one was chosen because its score was high.
- [x] An estimate that is probably too high, because it is the largest of 30 noisy numbers. :: The winner was probably good and lucky. A test set, or nested cross-validation, measures it without the luck.
- [ ] A training error. :: Each score was computed on hidden folds. The problem is the selection among 30, not the fitting.
- [ ] A lower bound, since the final model uses all the data. :: More data may help a little, but nothing guarantees that this outweighs the selection.
:::

:::quiz
Why not use $K=n$, leaving out one row at a time, in every project?
- [ ] It is biased, because the test folds are too small. :: The size of a test fold does not cause bias. The training sets have $n-1$ rows, so there is very little bias.
- [ ] It uses the test row for training. :: The row that is tested is always left out.
- [x] It needs $n$ fits, and the training sets are almost identical, so it is expensive and does not guarantee a more precise estimate. :: Five or ten folds are a common compromise. For some models, such as least squares, shortcuts make leave-one-out cheap.
- [ ] It works only for classification. :: It works for any loss.
:::

## Pipelines: one recipe, fitted as a whole {#pipeline mon}

You promise to keep the exam questions secret. Before you put them away, you use *all* rows to calculate an average, and then you use this average to prepare the training rows. Have you kept your promise? No, and nothing in the output will tell you.

Real tables need preparation: scaling, encoding categories, filling gaps, choosing columns. Each of these steps *learns* something from data. A scaler learns a mean and a standard deviation. An encoder learns the list of categories. The rule is short.

:::key The pipeline rule
Call `fit` on training rows only. Then call `transform` and `predict` on any rows.
:::

Following this by hand in every fold is tedious, and one mistake is enough. A `Pipeline` is an object that chains the steps. When cross-validation calls `fit` on it, every step is fitted on the training rows of that fold. When it calls `predict`, every step only applies what it learned.

:::widget w5-pipe Who has seen the test rows?
Step through one fold with the scaler inside the pipeline, then with the scaler applied before the split. Thick borders show which rows are being read. Compare the two numbers that the scaler remembers.
:::

Let us build one for the bridge. The goal is to **predict the total count of a day, using what is known when that day begins**. We fix the moment precisely: the forecast for a day is issued at **00:05 on that day**, just after the counter has delivered the complete total of the day before. (We assume that it delivers without delay. In a real project you would check this.) First, one row per day.

```python run title="One row per day"
import pandas as pd
from src.bridge import load_hourly, load_weather, daily_totals

hourly, weather = load_hourly(), load_weather()
day = daily_totals(hourly).merge(weather, on="date", validate="one_to_one").set_index("date")
sensor = (day["total"] == 0) | (day["hours_missing"] >= 2)
print("days:", len(day), "  counts set to missing:", int(sensor.sum()))
day.loc[sensor, "total"] = np.nan

F = pd.DataFrame({"y": day["total"]})                     # what we want to predict: the count of this day
F["yesterday"] = F["y"].shift(1)
F["last_week"] = F["y"].shift(7)
F["mean_7"] = F["y"].shift(1).rolling(7).mean()           # shift first, then average
F["mean_28"] = F["y"].shift(1).rolling(28).mean()
F["weekday"] = F.index.day_name()
angle = 2 * np.pi * F.index.day_of_year / 365.25
F["season_sin"], F["season_cos"] = np.sin(angle), np.cos(angle)
F = F.dropna()
print("usable days:", len(F), "from", F.index[0].date(), "to", F.index[-1].date())
print("usable days up to 2024:", len(F[:"2024"]), "  flagged days up to 2024:", int(sensor[:"2024"].sum()))
print(F.loc["2024-06-03", ["y", "yesterday", "last_week", "mean_7", "weekday"]].to_string(float_format="{:.0f}".format))
```

Read this block slowly, because every line is a decision. Eight daily counts become missing: the five days of zeros in November 2026, which are almost certainly not real, and three days on which two or more hours have no record. A day with one missing hour stays, because these are the March days when the clock skips an hour. Because `mean_28` needs 28 complete days before it, a missing count also removes the days that follow. We lose 133 of 5172 days, and we can say why.

Yesterday's rain is missing from the table on purpose. We return to it [below](#time).

The word `shift(1)` moves the column down by one row, so that each day sees the value of the day before. It is the most important word in this chapter.

The columns `season_sin` and `season_cos` are a **cyclical encoding**. The day of the year jumps from 365 to 1 on New Year's Day, although the two days are neighbours. If we place the day on a circle and use its two coordinates, 31 December and 1 January are close together. We need both coordinates: with the sine alone, a day in spring and a day in summer can have the same value.

Now the pipeline. Numbers should be scaled, and the name of the weekday must become columns of 0 and 1. A `ColumnTransformer` sends each group of columns to its own step.

```python run title="A pipeline for mixed columns"
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error

numbers = ["yesterday", "last_week", "mean_7", "mean_28", "season_sin", "season_cos"]
words = ["weekday"]
def forecaster(numbers=numbers):
    prepare = ColumnTransformer([("num", StandardScaler(), numbers),
                                 ("cat", OneHotEncoder(handle_unknown="ignore"), words)])
    return make_pipeline(prepare, Ridge())

past, y2024 = F[:"2023"], F["2024":"2024"]
m = forecaster().fit(past, past["y"])
print("mean absolute error, 2024:", round(mean_absolute_error(y2024["y"], m.predict(y2024))))
scaler = m[0].named_transformers_["num"]
print("mean of `yesterday` that the scaler learned:", round(scaler.mean_[0]),
      "  in the training years:", round(past["yesterday"].mean()), "  in 2024:", round(y2024["yesterday"].mean()))
```

Ridge regression is linear regression with a small penalty on large coefficients. The error means that the forecasts for 2024 were wrong by 482 bicycles on average. Is that good? We cannot say yet. A score needs something to be compared with, and that comes [below](#time).

The last lines open the pipeline and check it. The scaler's mean agrees with the mean of the training years, and not with the mean of 2024. **Inspecting what a step has learned is the direct test for leakage in preparation.**

:::quiz
Which code is safe?
- [ ] `X = StandardScaler().fit_transform(X)`, then `cross_val_score(Ridge(), X, y)` :: The scaler has read every row before the first fold is made.
- [ ] `scaler.fit(X_train)` for the training rows, `scaler.fit(X_test)` for the test rows :: The test rows are now scaled with their own mean. The model receives numbers on a different scale from the one it learned. With a single new row, every scaled value would be 0, whatever the row contains.
- [x] `cross_val_score(make_pipeline(StandardScaler(), Ridge()), X, y)` :: The scaler is refitted in every fold, on training rows only.
- [ ] `make_pipeline(StandardScaler(), Ridge()).fit(X, y).score(X, y)` :: The pipeline is fine, but the score is a training score.
:::

:::quiz
You give `handle_unknown="ignore"` to the encoder. When does it matter?
- [x] When a test row contains a category that never appeared in the training rows. :: The row gets 0 in all category columns instead of an error. Think about whether that is what you want.
- [ ] When a number is missing. :: This option concerns unseen categories. For missing numbers you need a separate decision: a step that fills them, a model that accepts them, or leaving the rows out.
- [ ] When the categories are not in alphabetical order. :: The encoder sorts them by itself.
- [ ] When a category appears very often. :: Frequent categories cause no difficulty.
:::

## A catalogue of leaks {#leakage mon}

A student gets full marks because some exam questions were in the practice set. Usually nobody cheated. Somebody copied a page too many. With models this accident is called **leakage**, and it is easy to miss because the result looks like success.

A leak is information in the training process that you will not have when the model is used. Leaks rarely give an error message. They give a good score. Here are five kinds, each with a computation.

### 1. Preparation before the split

The noise example is the extreme case. Not every such mistake is a disaster. Here we scale the columns of a small classification problem before the split, and then inside it:

```python run
a, b = [], []
for s in range(50):
    X, y = signal_data(np.random.default_rng(s), 60)
    folds = StratifiedKFold(5, shuffle=True, random_state=s)
    a.append(cross_val_score(LogisticRegression(), StandardScaler().fit_transform(X), y, cv=folds).mean())
    b.append(cross_val_score(make_pipeline(StandardScaler(), LogisticRegression()), X, y, cv=folds).mean())
print("scaler saw all rows:     ", np.mean(a).round(3))
print("scaler inside the folds: ", np.mean(b).round(3))
```

There is no visible difference. The scaler uses no labels, and one mean over 60 rows hardly depends on any single row. We still do it correctly, for two reasons: you do not know in advance which leaks are harmless, and the correct version is not longer. But when you review other people's work, **measure the leak before you call the result worthless**.

### 2. The target in disguise

Every hour in the file satisfies `total = nb + sb`. Suppose someone predicts the total and leaves these two columns in the table.

```python run
from sklearn.linear_model import LinearRegression
h = hourly.dropna()
tr, te = h[h["timestamp"].dt.year == 2023], h[h["timestamp"].dt.year == 2024]
m = LinearRegression().fit(tr[["nb", "sb"]], tr["total"])
print("R^2 on 2024:", round(m.score(te[["nb", "sb"]], te["total"]), 6), "  coefficients:", m.coef_.round(3))
```

An $R^2$ of 1 means that predictions and values agree perfectly. The model has discovered addition. In real projects the disguise is better: a hospital table with the column "discharge ward", a loan table with "date of final reminder". Ask of every column: *when was this value written down, and could it have been written before the outcome?*

:::warn A result that is too good is a symptom
Before you celebrate, find the feature that carries the score and explain how it could know. A nearly perfect score on a problem that people find hard is more often a leak than a discovery.
:::

### 3. The future

In a table of days, a feature can contain later days without any visible sign. Take the seven-day average and forget the word `shift`:

```python run
G = F.copy()
G["mean_7"] = day["total"].rolling(7).mean()              # no shift: today is inside the average
for name, D in [("with shift(1)", F), ("without shift", G)]:
    D = D.dropna()
    m = forecaster().fit(D[:"2023"], D[:"2023"]["y"])
    print(f"{name:14} MAE 2024: {mean_absolute_error(D['2024':'2024']['y'], m.predict(D['2024':'2024'])):.0f}")
```

The error drops from 482 to 451. This is no improvement: the average now includes the very day we want to predict. The change is small enough to look like a normal success, and that makes it dangerous. A leak does not have to be dramatic.

### 4. Relatives in both sets

Rows can be tied together: several photos of one patient, several hours of one day, exact duplicates. If some go to the training set and others to the test set, the model can recognise the family and does not need to understand the pattern. Let us predict the *hourly* count in 2024 from the hour and the weather of the day. All 24 hours of a day share the same weather values, which makes the weather a kind of name tag for the day.

```python run
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold, KFold

H = hourly.dropna().assign(date=lambda d: d["timestamp"].dt.normalize(), hour=lambda d: d["timestamp"].dt.hour)
H = H[H["date"].dt.year == 2024].merge(weather, on="date", validate="many_to_one")
cols = ["hour", "tmax_c", "tmin_c", "precip_mm", "wind_kmh"]
forest = RandomForestRegressor(60, random_state=0, n_jobs=2)
for name, cv in [("rows shuffled freely", KFold(5, shuffle=True, random_state=2027)),
                 ("whole days together", GroupKFold(5, shuffle=True, random_state=2027))]:
    who = H["date"] if "days" in name else None              # the group label: which day is this row from?
    s = -cross_val_score(forest, H[cols], H["total"], cv=cv, groups=who, scoring="neg_mean_absolute_error")
    print(f"{name:21} MAE {s.mean():.1f} bicycles per hour")
```

With free shuffling, the forest has seen other hours of the same day. It recognises the day by its weather and knows whether it was busy. Keep whole days together, and the error is about 26% higher. The second number is the relevant one if we want to say something about a *new* day. The function `GroupKFold` keeps every group on one side. Which group? The unit for which you will really predict: a new patient, a new school, a new day.

### 5. Tuning on the test set

The last leak goes through your own eyes. You try a model, look at the test score, change something, look again. Suppose you test 100 models that only guess, on a test set with 50 cases:

```python run
rng = np.random.default_rng(2027)
best, fresh = [], []
for _ in range(200):                                      # repeat the whole story 200 times
    y_test, y_later = rng.integers(0, 2, 50), rng.integers(0, 2, 50)
    guesses_test = rng.integers(0, 2, (100, 50))          # 100 "models" that only guess
    guesses_later = rng.integers(0, 2, (100, 50))
    acc = (guesses_test == y_test).mean(axis=1)
    win = acc.argmax()
    best.append(acc[win]); fresh.append((guesses_later[win] == y_later).mean())
print("best of 100 on the test set:", np.mean(best).round(3))
print("the same model on later data:", np.mean(fresh).round(3))
```

On average, the best of 100 guessers reaches 68% on that test set, and half on later data. The test set was clean at the beginning. It was used up by looking.

| Leak | Typical sign | Defence |
|---|---|---|
| Preparation before the split | `fit_transform(X)` near the top of the script | Pipeline |
| Target in disguise | One feature dominates, score almost perfect | Ask when each column is recorded |
| The future | Rolling statistics without `shift`, shuffled dates | Split by time, build features from the past |
| Relatives | Same person, day or image in both sets | `GroupKFold` |
| Tuning on the test set | "We tried several versions and report the best" | Nested validation, one final look |

:::quiz
A model predicts whether a student will fail a course. One feature is "number of visits to the re-examination page", counted until the end of the term. That page opens only after the final results are published. The cross-validated accuracy is 0.97. What is the most likely explanation?
- [ ] Students who fail are easy to recognise. :: Perhaps, but look at the feature first. Students can visit that page only after they learn that they failed.
- [ ] The folds were too small. :: Small folds make a score noisy. They do not push it to 0.97.
- [x] The feature is recorded after the outcome. :: The page opens after the results. At the time when a warning would be useful, the number of visits is zero for everybody. Without that information about the page, the name alone would only be a reason to ask.
- [ ] The scaler was fitted on all rows. :: That leak is usually small and does not explain such a score.
:::

:::quiz
Your data has 10 blood samples from each of 40 patients, and you want to diagnose new patients. Which split?
- [ ] `KFold` with shuffling, because 400 rows are plenty :: Samples of one patient would be in both sets. The model could recognise patients.
- [ ] `StratifiedKFold`, because the classes must be balanced :: Balance is useful, but it does not keep patients together.
- [ ] `TimeSeriesSplit`, because blood samples have a date :: The aim is new patients, not later dates. Time matters only if the measurement changes over time.
- [x] `GroupKFold` with the patient as the group :: Each test patient is then new to the model, as in the clinic. The effective number of units is 40, not 400.
:::

## Predicting the next day {#time wed}

It is easy to guess Tuesday's traffic if you already know Monday *and Wednesday*. In real life, nobody gives you Wednesday. If your test does, its score is a promise that you cannot keep.

Neighbouring days resemble each other. Shuffled folds put Tuesday into the test set and leave Monday and Wednesday in the training set. That is a different and easier task than the one we have: predict a day when *nothing after it* is known.

:::widget w5-time Holes or a horizon?
Compare the three schemes. In each round, count how many test days have training days after them. The 36 squares are days.
:::

How much does it matter? We give a random forest only the calendar: day number, weekday and day of the year. Then we test it on the same 1825 days, up to the end of 2024, in two ways.

```python run
from sklearn.model_selection import TimeSeriesSplit
D = day[["total"]].dropna().copy()
D["day_number"] = (D.index - D.index[0]).days
D["weekday"], D["day_of_year"] = D.index.day_of_week, D.index.day_of_year
D = D[:"2024"]
cal = ["day_number", "weekday", "day_of_year"]
forest = RandomForestRegressor(100, random_state=0, n_jobs=2)
splits = {"shuffled KFold": KFold(5, shuffle=True, random_state=2027), "TimeSeriesSplit": TimeSeriesSplit(5, test_size=365)}
last = D.index[-5 * 365:]                                 # score both methods on the same 1825 days
known = {}
for name, cv in splits.items():
    pred = pd.Series(np.nan, index=D.index)
    for tr, te in cv.split(D):
        train_days = set(D.index[tr])
        if name == "shuffled KFold": known.update(dict.fromkeys(D.index[te], train_days))
        pred.iloc[te] = forest.fit(D[cal].iloc[tr], D["total"].iloc[tr]).predict(D[cal].iloc[te])
    print(f"{name:16} MAE on the last 1825 days: {mean_absolute_error(D.loc[last, 'total'], pred[last]):.0f}")
one = pd.Timedelta(days=1)
print("shuffled: days with both neighbours in the training set:", sum(d - one in known[d] and d + one in known[d] for d in last))
```

Same days, same features, same algorithm. The shuffled error is about half of the other one. For 1101 of the 1825 days the forest knew both the day before and the day after, and for most others at least days close by, so it could look up the level of the surroundings. It has learned to fill holes. When it must continue into a new year, a forest repeats roughly the level it saw last, and one of these years is 2020. (The forward scheme also trains on fewer rows, so part of the difference is due to that.) The error of 808 describes what this model would have done in those five years. The next five may be easier or harder.

`TimeSeriesSplit(5, test_size=365)` makes five rounds. Each tests on the next 365 rows and trains on everything before. The option `gap` leaves out rows between the two parts. You need it when the target or a feature of a training row reaches into the test period, for example when you predict the total of the *next seven* days, or when you forecast a week ahead (see the exercise below).

### Always compare with a baseline

A **baseline** is a forecast that needs no learning. For daily counts, two are natural: "the same as yesterday" and "the same as this weekday last week". Everything up to 2024 is for development. We keep **2025 as the evaluation year**, and we have not used it so far.

```python run
dev, final = F[:"2024"], F["2025":"2025"]
cv = TimeSeriesSplit(5, test_size=365)
rows = []
for tr, te in cv.split(dev):
    A, B = dev.iloc[tr], dev.iloc[te]
    p = forecaster().fit(A, A["y"]).predict(B)
    rows.append([B.index[0].date(), mean_absolute_error(B["y"], B["yesterday"]),
                 mean_absolute_error(B["y"], B["last_week"]), mean_absolute_error(B["y"], p)])
table = pd.DataFrame(rows, columns=["test year starts", "yesterday", "last week", "model"]).set_index("test year starts")
print(table.round().astype(int)); print("\naverage:", table.mean().round().astype(int).to_dict())
```

On average the pipeline wins, 530 against 584 for "yesterday". It does not win every time. In the round that covers most of 2020, "yesterday" was better by 59 bicycles, and in the next round by 31. An average alone would have hidden this. (The dates shift a little because 365 *rows* are not always 365 calendar days when some days are missing.)

If you report only "MAE 530", the reader learns nothing. "530, while repeating yesterday gives 584" is a claim that can be judged.

### Would I know this at the moment of prediction?

It is natural to expect that cyclists care about the weather. Our table contains the weather of every day. Let us add it:

```python run
W = F.join(day[["tmax_c", "tmin_c", "precip_mm", "wind_kmh"]])      # weather OF the day we predict
extra = ["tmax_c", "tmin_c", "precip_mm", "wind_kmh"]
for name, cols in [("known when the forecast is made", numbers), ("plus observed weather of the day", numbers + extra)]:
    s = -cross_val_score(forecaster(cols), W[:"2024"], W[:"2024"]["y"], cv=cv, scoring="neg_mean_absolute_error")
    print(f"{name:34} MAE {s.mean():.0f}")
```

The error falls by 53. But the added columns are the **observed** weather of the day we predict. At 00:05, nobody has observed it. What you would have is a weather *forecast*, which is sometimes wrong. Our project has no archive of old forecasts, so we cannot say what the honest gain is. We can say this much: 477 shows what perfect knowledge of the weather would give to this model, and real forecasts will probably give less.

### An archive is not a diary

Then at least *yesterday's* rain must be allowed? It has already fallen. But look at where our number comes from. The file was downloaded years later from an archive of [reanalysis data](https://open-meteo.com/en/docs/historical-weather-api): a weather model that is run over past observations. The documentation says that one of its main sources, ERA5, appears with a delay of five days. The file does not say which value a forecaster could have read at 00:05 on a given day in 2016.

**A date in a table tells you which day a value describes. It does not tell you when the value was available, or whether it was corrected later.** Until we have a source that shows this, archived rain of the previous day stays out of our features. A thermometer or rain gauge that you read yourself every midnight would settle the question. The same doubt applies in principle to the bicycle counts, and there we state an assumption: the total arrives by 00:05 and is not revised.

:::key The prediction-time question
For every feature, name the moment when the prediction is made, and the moment when the value becomes known. If the second is later than the first, the feature is not allowed.
:::

| Feature, for a forecast of day $d$ issued at 00:05 on day $d$ | Allowed? |
|---|---|
| Weekday and season of day $d$ | Yes, the calendar is known years ahead |
| Total of day $d-1$ | Yes, under our assumption that it has arrived |
| Mean of the seven days $d-7$ to $d-1$ | Yes, under the same assumption |
| Rain of day $d-1$ from an archive | Not until its release time is known |
| Observed rain of day $d$ | No |
| Rain forecast for day $d$, published before 00:05 | Yes, if you train on *forecasts* as well |
| Count of day $d$ between 07:00 and 09:00 | No |
| Mean count of 2025, for a day in March 2025 | No |

:::exercise Forecast a week ahead
The city plans staff in advance. When the forecast for a day is issued, the latest complete count is from *seven days before* that day. Which of our features are still allowed? And which rows may be used for *training*? Build a legal version and compare it with the one-day forecast on the same dates.
---solution---
The calendar features stay. For counts, the most recent known day is seven days before the target, so every shift must be at least 7. `yesterday` is not allowed, and the averages must end seven days earlier. `last_week` is just allowed.

The second question is easier to miss. To forecast 29 November, we know the counts up to 22 November. A training row for 25 November has legal features, but its *target* is not known yet. So the training rows must also end seven days before the first test day. `TimeSeriesSplit` has the option `gap` for this. It counts rows, and we have lost some days, so the code compares dates.

```python run
W7 = pd.DataFrame({"y": day["total"]})
W7["last_week"], W7["two_weeks"] = W7["y"].shift(7), W7["y"].shift(14)
W7["mean_7"], W7["mean_28"] = W7["y"].shift(7).rolling(7).mean(), W7["y"].shift(7).rolling(28).mean()
W7["weekday"] = W7.index.day_name()
angle = 2 * np.pi * W7.index.day_of_year / 365.25
W7["season_sin"], W7["season_cos"] = np.sin(angle), np.cos(angle)
ahead = ["last_week", "two_weeks", "mean_7", "mean_28", "season_sin", "season_cos"]
W7 = W7.dropna()[:"2024"]
common = W7.index.intersection(dev.index)                      # both forecasts are scored on the same dates

def rolling_mae(table, columns, days_ahead):
    errors = []
    for _, te in TimeSeriesSplit(5, test_size=365).split(common):
        test = table.loc[common[te]]
        train = table[table.index <= test.index[0] - pd.Timedelta(days=days_ahead)]   # outcomes already known
        errors.append(mean_absolute_error(test["y"], forecaster(columns).fit(train, train["y"]).predict(test)))
    return np.mean(errors)

rounds = [te for _, te in TimeSeriesSplit(5, test_size=365).split(common)]
print("one day ahead:      ", round(rolling_mae(dev, numbers, 1)))
print("seven days ahead:   ", round(rolling_mae(W7, ahead, 7)))
print("same day last week: ", round(np.mean([mean_absolute_error(W7.loc[common[te], "y"], W7.loc[common[te], "last_week"]) for te in rounds])))
```

On the same 1825 dates, the error rises from 530 to 559, still below 610 for "same as last week". Here the six illegal training rows would have changed almost nothing. With a target such as "total of the next 90 days", the same mistake would let a whole season into the training set.
:::

:::exercise Audit a list of features
A bakery predicts, at 05:00 each morning, how many loaves it will sell that day. For each feature, say whether it is allowed: (a) sales yesterday, (b) the average of the whole month's sales, (c) today's temperature at noon, (d) whether today is a public holiday, (e) the number of loaves baked today, (f) sales on the same weekday last year.
---solution---
(a) Allowed, if yesterday's sales are entered before 05:00. (b) Not allowed, because the month includes today and later days. The average of the *previous* 30 days is allowed. (c) Not allowed. A temperature forecast published before 05:00 is allowed. (d) Allowed. (e) Dangerous. If the amount was decided before 05:00, it is known, but the baker chose it with the expected demand in mind, and sales cannot be larger than production. The model would learn the baker's own guess. (f) Allowed.
:::

:::quiz
Which statement about the shuffled score of our calendar forest is correct?
- [ ] It is wrong because of a programming error. :: The code does what it says. The question it answers is different.
- [x] It answers "how well can the model fill in days that were removed at random from a known period?" :: If you want to repair gaps in old data, this can even be the right score. For forecasts it is not.
- [ ] It would be honest with 10 folds instead of 5. :: More folds leave even more neighbours in the training set.
- [ ] It is honest because the forest never saw the test rows. :: It never saw those rows, but for most of them it saw days close by, before and after.
:::

## Choosing the number you report {#metrics opt}

A warning system for floods that never warns is right on almost every day. Would you buy it? One number can hide the only thing that matters, so choose it before you look at the results.

A **metric** turns many errors into one number. Each metric is an opinion about which errors matter.

- **MAE**, mean absolute error: $\frac1m\sum|y_i-\hat y_i|$. In the units of the target. An error of 200 counts twice as much as one of 100.
- **RMSE**, root mean squared error: $\sqrt{\frac1m\sum(y_i-\hat y_i)^2}$. Same units, but large errors count more. It is never smaller than the MAE.
- $R^2 = 1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2}$: the improvement in squared error over always predicting $\bar y$, the mean *of the test set*. A value of 1 is perfect, 0 is no better than that constant, and it can be negative.

Now we open the evaluation year, 2025. The model is fitted once, on all data up to 2024.

```python run
from sklearn.metrics import r2_score, root_mean_squared_error
m = forecaster().fit(dev, dev["y"])
for name, p in [("model", m.predict(final)), ("same day last week", final["last_week"]), ("training mean", np.full(len(final), dev["y"].mean()))]:
    print(f"{name:21} MAE {mean_absolute_error(final['y'], p):4.0f}   RMSE {root_mean_squared_error(final['y'], p):5.0f}   R^2 {r2_score(final['y'], p):5.2f}")
```

The error is 482 against 651 for the same day last week. Note the last row. Predicting the training mean gives a *negative* $R^2$, because 2025 was busier than the average of the earlier years. A negative value does not mean that the program is broken. It means that the forecast was worse than a constant which nobody could have known in advance.

This table is our one planned evaluation. In the rest of the chapter we look at 2025 again, to explain alarms, importance and intervals. After so many looks the year is no longer fresh, so treat those later results as **exploratory**. We do not use them to improve the forecast.

:::exercise Which constant is best?
You must predict all days by a single number. Which constant minimises the MAE, and which minimises the RMSE? Guess, then check on the development data, and prove one of the two.
---solution---
```python run
c1, c2 = dev["y"].mean(), dev["y"].median()
for name, c in [("mean", c1), ("median", c2)]:
    e = dev["y"] - c
    print(f"always say the {name:6} ({c:.0f}): MAE {e.abs().mean():.1f}   RMSE {np.sqrt((e**2).mean()):.1f}")
```

The mean minimises the RMSE and the median minimises the MAE. For the mean: $\sum(y_i-c)^2$ has derivative $-2\sum(y_i-c)$ in $c$, which is zero exactly at $c=\bar y$, and the second derivative $2n$ is positive. For the median: moving $c$ to the right increases the distance to all points on its left and decreases it for all points on its right, so the sum falls until half of the points are on each side. The lesson is practical. A model trained with squared loss aims at the *mean* of $Y$ given $X$. If you will be judged by absolute error, a loss that aims at the median may do better.
:::

### When one class is rare

Suppose the city wants a warning before very quiet days, with fewer than 1000 bicycles, to schedule repairs. This is a classification problem, and quiet days are rare. We ask a logistic regression for the *chance* of a quiet day and then give an alarm when the chance is above a cut-off.

```python run
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score
quiet, q_test = (dev["y"] < 1000).astype(int), (final["y"] < 1000).astype(int)
clf = make_pipeline(forecaster()[0], LogisticRegression(max_iter=1000)).fit(dev, quiet)
prob = clf.predict_proba(final)[:, 1]
print("quiet days in 2025:", q_test.sum(), "of", len(q_test))
print("always say 'not quiet': accuracy", round(1 - q_test.mean(), 3))
for cut in (0.5, 0.2):
    say = (prob >= cut).astype(int)
    tn, fp, fn, tp = confusion_matrix(q_test, say).ravel()
    print(f"alarm if chance >= {cut}: accuracy {accuracy_score(q_test, say):.3f}  precision {precision_score(q_test, say):.2f}"
          f"  recall {recall_score(q_test, say):.2f}   (found {tp}, missed {fn}, false alarms {fp})")
```

Always saying "not quiet" is right on 91% of days and useless. The model with cut-off 0.5 has almost the same accuracy, 0.921, and with cut-off 0.2 it has *less* accuracy than the useless rule. Yet that last version finds 27 of the 33 quiet days. Accuracy is the wrong opinion here. Two better questions:

- **Precision**: of the alarms, how many were right?
- **Recall**: of the quiet days, how many did we find?

You can trade one for the other by moving the cut-off. The right place depends on what a missed day and a false alarm cost, which is a question for the city, not for scikit-learn. Choose the cut-off on development data. We show two values on 2025 only to explain the terms.

:::widget w5-cut Move the cut-off
Simulated days. First find a cut-off with high recall. Then set the cut-off back to 0.5 and reduce the share of quiet days from 0.5 to 0.1: accuracy rises while recall falls. The predicted chance is computed anew for each share, as a well-calibrated model would do, so the same cut-off becomes a stricter rule.
:::

A predicted chance should also mean what it says. If we collect all days with a predicted chance near 0.3, about 30% of them should turn out quiet. This is **calibration**.

```python run
from sklearn.metrics import brier_score_loss
bins = pd.cut(prob, [0, .05, .2, .5, 1], include_lowest=True)
print(pd.DataFrame({"predicted": prob, "happened": q_test.values}).groupby(bins, observed=True).agg(
    days=("happened", "size"), predicted=("predicted", "mean"), happened=("happened", "mean")).round(2))
print("Brier score:", round(brier_score_loss(q_test, prob), 3),
      "  constant forecast at the training rate:", round(brier_score_loss(q_test, np.full(len(q_test), quiet.mean())), 3))
```

The table is roughly in order: higher predictions, higher frequencies. The last two groups contain about 30 days each, so differences of 0.1 or so between prediction and frequency are not surprising. The **Brier score** is the mean squared difference between the predicted chance and the outcome (0 or 1). It rewards predictions that are both calibrated and informative, and lower is better.

:::exercise A good test for a rare event
A detector finds 90% of all quiet days (recall 0.9) and stays silent on 90% of the other days. Only 5% of days are quiet. What share of its alarms is correct? What if 50% of days are quiet?
---solution---
Take 1000 days. With 5% quiet days there are 50 quiet and 950 other days. Alarms: $0.9\cdot 50=45$ correct and $0.1\cdot 950=95$ false. Precision is $45/140\approx 0.32$. With 50%: $450$ correct and $50$ false, so precision is $0.9$. The detector is the same, in contrast to the widget above, where the chances were recomputed. Precision depends on how common the event is, so a precision measured on a balanced sample does not carry over to the real world.
:::

:::quiz
A model for fraud detection has accuracy 0.998. What must you know before you are impressed?
- [ ] The number of folds. :: It affects how noisy the number is, not what it means.
- [ ] Whether the features were scaled. :: That does not tell you whether 0.998 is good.
- [x] The share of fraud in the data. :: If 0.2% of the payments are fraud, a program that never reports fraud has the same accuracy.
- [ ] The name of the algorithm. :: A useless rule can have this accuracy whatever it is called.
:::

## Fewer features, chosen honestly {#selection opt}

The measurements you use tomorrow must also be collected tomorrow, and somebody has to pay for them. If five columns do the work of two hundred, you would like to know, but choosing them is also the easiest way to fool yourself.

Why remove features at all? Useless columns add variance, cost money to collect, and make a model harder to explain. There are three families of methods.

| Family | Idea | Example | Weak point |
|---|---|---|---|
| **Filter** | Score each column alone, keep the best | `SelectKBest` | Misses columns that only help together |
| **Wrapper** | Fit models with different sets of columns, keep the best set | `RFE`, `RFECV` | Many fits; can overfit the validation score |
| **Embedded** | The fitting itself sets some coefficients to zero | lasso | With correlated columns, the choice is unstable |

The **lasso** is linear regression with a penalty on the sum of absolute coefficients. It minimises $\frac{1}{2n}\sum_i (y_i-x_i^\top\beta)^2+\alpha\sum_j|\beta_j|$ (the intercept is not penalised). The corners of the absolute value make some coefficients exactly zero. A test with 100 rows and 200 columns, of which only 5 matter:

```python run
from sklearn.feature_selection import RFE, f_regression
from sklearn.linear_model import Lasso
from sklearn.model_selection import GridSearchCV
rng = np.random.default_rng(2027)
n, p = 100, 200
X = rng.normal(size=(n, p)); beta = np.zeros(p); beta[:5] = [2, -2, 1.5, 1, 1]
y = X @ beta + rng.normal(0, 2, n)
outer = KFold(5, shuffle=True, random_state=1); inner = KFold(5, shuffle=True, random_state=2)
methods = {
  "all 200 columns, no selection": make_pipeline(StandardScaler(), LinearRegression()),
  "filter: best k by correlation": GridSearchCV(make_pipeline(SelectKBest(f_regression), LinearRegression()),
                                                {"selectkbest__k": [2, 5, 10, 20, 40]}, cv=inner),
  "wrapper: drop 20% at a time": GridSearchCV(make_pipeline(StandardScaler(), RFE(Ridge(), step=0.2), LinearRegression()),
                                              {"rfe__n_features_to_select": [2, 5, 10, 20, 40]}, cv=inner),
  "embedded: lasso": GridSearchCV(make_pipeline(StandardScaler(), Lasso()), {"lasso__alpha": np.geomspace(0.02, 2, 15)}, cv=inner)}
for name, est in methods.items():
    s = cross_val_score(est, X, y, cv=outer, scoring="r2")
    print(f"{name:31} R^2 {s.mean():5.2f}")
lasso = methods["embedded: lasso"].fit(X, y).best_estimator_[-1]
kept = np.flatnonzero(lasso.coef_)
print("lasso keeps", len(kept), "columns; true ones among them:", int((kept < 5).sum()), "of 5")
```

The first line tunes nothing. The other three choose a setting by an inner cross-validation: the number of columns, or the lasso penalty. The scaler sits *inside* the pipeline that the search refits, so the inner validation rows do not influence it either. The outer folds judge the whole procedure. In this simulated data set, using everything is nearly worthless, and the lasso does best. With other data the order can change. Note also that the lasso kept 10 columns for 5 real ones: a selected feature is **not** a proven feature.

### Nested cross-validation

The code above contains a loop in a loop. The **inner** loop chooses settings. The **outer** loop measures how well the choosing works. Do we need both? Ask pure noise once more. We search over 35 combinations of settings and compare the best score of the search with the nested score.

```python run
grid = {"selectkbest__k": [1, 2, 5, 10, 20, 50, 100], "logisticregression__alpha": [1000, 100, 10, 1, 0.1]}
flat, nest = [], []
for s in range(8):
    X, y = noise_data(s, p=200)                           # noise again
    search = GridSearchCV(make_pipeline(SelectKBest(f_classif), LogisticRegression()), grid,
                          cv=StratifiedKFold(5, shuffle=True, random_state=s))
    flat.append(search.fit(X, y).best_score_)
    nest.append(cross_val_score(search, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=100 + s)).mean())
print("best score of the search, average:", np.mean(flat).round(2))
print("nested cross-validation, average: ", np.mean(nest).round(2))
```

The pipeline is clean, and still the best score of the search is 0.58 on average, where the truth is 0.5. It is the maximum of 35 noisy numbers. The nested score is not lifted by this choice, because the outer test rows had no part in it. With only 8 data sets, 0.46 is compatible with the true value of 0.5.

:::note What do I deliver after nested cross-validation?
The nested score describes the *procedure* "search, then fit". To get the model, run the same search once on all development data. Do not take the settings from the "best outer fold".
:::

### Making new features: principal components

**Feature selection** keeps some columns. **Feature extraction** builds a few new ones. Principal component analysis (PCA) finds the direction in which the data varies most, then the next direction at a right angle to it, and so on. Consider each day of 2024 as a point with 24 coordinates, one per hour.

```python run fig
from sklearn.decomposition import PCA
P = hourly.assign(date=hourly["timestamp"].dt.normalize(), hour=hourly["timestamp"].dt.hour)
P = P[P["date"].dt.year == 2024].pivot(index="date", columns="hour", values="total").dropna()
pca = PCA(2).fit(P)
Z, weekend = pca.transform(P), P.index.day_of_week >= 5
print("table:", P.shape, "  share of variance:", pca.explained_variance_ratio_.round(2))
fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
ax[0].plot(pca.components_[0], "o-", ms=4, label="component 1"); ax[0].plot(pca.components_[1], "s--", ms=4, label="component 2")
ax[0].set(xlabel="hour of day", ylabel="weight"); ax[0].legend(fontsize=9)
ax[1].scatter(*Z[~weekend].T, s=10, marker="o", label="weekday"); ax[1].scatter(*Z[weekend].T, s=14, marker="^", label="weekend")
ax[1].set(xlabel="component 1", ylabel="component 2"); ax[1].legend(fontsize=9); fig.tight_layout()
```

Two numbers per day keep 94% of the variance of 24. The first component has large weights at the commuting hours, so it is high on busy workdays. The second compares midday with the morning rush. Together they place most weekends apart from most weekdays, although **PCA never saw the calendar**. It uses only the features, not the target. That is also its limit: a direction with much variance need not be useful for *your* prediction.

PCA depends on units. Look at a table that mixes counts, degrees, millimetres and kilometres per hour:

```python run
A = day.loc["2024", ["total", "tmax_c", "tmin_c", "precip_mm", "wind_kmh"]]
raw, std = PCA(1).fit(A), PCA(1).fit(StandardScaler().fit_transform(A))
print("columns:    ", list(A.columns))
print("raw units:  ", raw.components_[0].round(3), " share", raw.explained_variance_ratio_[0].round(4))
print("standardised:", std.components_[0].round(2), " share", std.explained_variance_ratio_[0].round(2))
```

In raw units, the first component *is* the count, simply because counts are large numbers. If the columns have different units, standardise first. If they share one unit, as the 24 hours do, you may prefer not to, because the size of the variation carries meaning. In both cases scaler and PCA learn from data, so they belong in the pipeline.

:::exercise How does the leak depend on the number of kept columns?
Repeat the opening experiment with $k = 1, 5, 20, 100$ kept columns, with the selection outside and inside the folds. Predict the direction of the change first.
---solution---
```python run
for k in (1, 5, 20, 100):
    a, b = [], []
    for s in range(2027, 2037):
        X, y = noise_data(s)
        folds = StratifiedKFold(5, shuffle=True, random_state=s)
        a.append(cross_val_score(LogisticRegression(), SelectKBest(f_classif, k=k).fit_transform(X, y), y, cv=folds).mean())
        b.append(cross_val_score(make_pipeline(SelectKBest(f_classif, k=k), LogisticRegression()), X, y, cv=folds).mean())
    print(f"k = {k:3}: selection outside {np.mean(a):.2f}   selection inside {np.mean(b):.2f}")
```

Outside the folds, one column alone gives 0.72 on noise, and 100 columns give a perfect score. Many weak false signals add up. Inside the folds, all values stay near 0.5. A common hope is that keeping "only a few" features makes the leak harmless. This experiment does not support it.
:::

:::quiz
Where does the choice of the lasso penalty $\alpha$ belong?
- [ ] In the test set, because that is the fairest place :: Choosing on the test set uses it up. Its score is no longer fair.
- [ ] In the training error, choosing the smallest :: The training error is smallest with no penalty at all.
- [x] In an inner cross-validation inside the training data :: This is what `GridSearchCV` around a pipeline does. The outer folds or the test set then judge the result.
- [ ] Nowhere, the default value is always right :: The best penalty depends on the noise, the number of rows and the scale of the target.
:::

## Which feature does the model use? {#importance wed}

Weather data for another year cost money. Before you pay, you want to know whether your model uses them at all, or whether it lives from the day of the week.

After the score comes the question "what is the model looking at?" **Permutation importance** answers with an experiment. Take the fitted model and held-out data. Shuffle one column, so that its values are real but belong to the wrong rows. Predict again. The rise in error is the importance of that column for this model.

```python run
from sklearn.inspection import permutation_importance
m = forecaster().fit(dev, dev["y"])
used = numbers + words
imp = permutation_importance(m, final[used], final["y"], scoring="neg_mean_absolute_error", n_repeats=30, random_state=2027)
order = imp.importances_mean.argsort()[::-1]
for i in order: print(f"{used[i]:15} MAE rises by {imp.importances_mean[i]:5.1f}  (sd over shuffles {imp.importances_std[i]:.1f})")
```

The forecast depends most on yesterday, then on the weekday and last week. Shuffling `mean_7` changes the error by less than one bicycle, and here a careless reader would write "the average of the last week is irrelevant". Two points before we agree.

First, the result is about **this model**. The scikit-learn guide [puts it well](https://scikit-learn.org/stable/modules/permutation_importance.html): it shows how important a feature is for a particular model, not its predictive value in itself. Second, `mean_7` has relatives.

### Correlated features share the credit

In this simulation, `a` matters most. Then we add an almost exact copy of it.

```python run
rng = np.random.default_rng(2027)
a, c, noise = rng.normal(size=2000), rng.normal(size=2000), rng.normal(size=2000)
y = 2 * a + c + noise                                     # a matters twice as much as c
twin = a + rng.normal(0, 0.1, 2000)                       # almost a copy of a
tr, te = slice(0, 1000), slice(1000, None)
for name, X in [("a, c", np.c_[a, c]), ("a, twin, c", np.c_[a, twin, c])]:
    m = RandomForestRegressor(200, max_features=1, min_samples_leaf=5, random_state=0, n_jobs=2).fit(X[tr], y[tr])
    r = permutation_importance(m, X[te], y[te], scoring="r2", n_repeats=10, random_state=0)
    print(f"{name:11} test R^2 {m.score(X[te], y[te]):.2f}   importance {dict(zip(name.split(', '), r.importances_mean.round(2).tolist()))}")
both = X[te].copy(); both[:, :2] = both[rng.permutation(1000), :2]
print("shuffle a and twin together:", round(m.score(X[te], y[te]) - m.score(both, y[te]), 2))
```

Nothing in the world changed, and the model is as good as before. But the importance of `a` fell from 1.18 to 0.35. When `a` is shuffled, the forest can still read almost the same information from the twin. Only when both are shuffled *together* do we see what they carry. In the same way, `yesterday`, `last_week`, `mean_7` and `mean_28` all describe the recent level.

:::widget w5-twins Same predictions, different ranking
The feature "copy" is an exact copy of a. The slider moves weight from a to the copy, which does not change a single prediction. Watch the ranking. The bars show the exact expected rise in squared error when a and c have variance 1 and are independent.
:::

:::predict We remove `mean_7` and fit the model again. Then we remove all four recent-count columns. What happens to the error of 482?
```python run
recent = ["yesterday", "last_week", "mean_7", "mean_28"]
for name, gone in [("nothing", []), ("mean_7", ["mean_7"]), ("all four recent counts", recent)]:
    left = [c for c in numbers if c not in gone]
    again = forecaster(left).fit(dev, dev["y"])           # a new model without these columns
    print(f"remove {name:23} MAE 2025: {mean_absolute_error(final['y'], again.predict(final)):.1f}")
```

Without `mean_7` the error changes by 0.2, far too little to call it better or worse. A likely reason is that its relatives carry overlapping information. Without all four, the error rises by 97. Removing a column and refitting answers a different question from shuffling it: "could a new model do without it?" and not "does this model lean on it?"
:::

:::exercise Importance of a group
Compute the importance of the four recent-count columns as a group, and of the two season columns as a group. Use the same new row order for all columns of a group. Compare with the single values.
---solution---
```python run
rng = np.random.default_rng(2027)
m = forecaster().fit(dev, dev["y"])                        # the bridge model again
start = mean_absolute_error(final["y"], m.predict(final))
def group_importance(cols, repeats=30):
    rise = []
    for _ in range(repeats):
        Z = final.copy()
        Z[cols] = final[cols].to_numpy()[rng.permutation(len(final))]      # same new order for all columns of the group
        rise.append(mean_absolute_error(final["y"], m.predict(Z)) - start)
    return np.mean(rise)
print("recent counts together:", round(group_importance(["yesterday", "last_week", "mean_7", "mean_28"])))
print("season pair together:  ", round(group_importance(["season_sin", "season_cos"])))
```

The recent counts together cost about 693 bicycles of extra error. The four single values add up to about 473, so single importances understate the group. The two season columns are worth little to this model, 23. A likely reason is that the recent level already contains much of the season. That does not mean the season has no influence on cyclists.
:::

### Importance is not a cause

A model may use a feature that has no effect at all. Simulate a town in which rain keeps cyclists at home *and* makes people carry umbrellas. We predict cyclists from umbrellas.

```python run
rng = np.random.default_rng(2027)
def world(n, umbrellas=None):
    rain = rng.gamma(1, 3, n)
    u = 10 * rain + rng.normal(0, 3, n) if umbrellas is None else np.full(n, umbrellas)
    return u.reshape(-1, 1), 3000 - 100 * rain + rng.normal(0, 100, n)
U, riders = world(2000)
m = LinearRegression().fit(U[:1000], riders[:1000])
print("test R^2 from umbrellas alone:", round(m.score(U[1000:], riders[1000:]), 2))
print("importance:", permutation_importance(m, U[1000:], riders[1000:], random_state=0).importances_mean.round(2))
print("model: riders if we ban umbrellas:", round(m.predict([[0]])[0]), "  simulated truth:", round(world(100000, 0)[1].mean()))
```

The importance is high and the test score is excellent. Then the town bans umbrellas to get more cyclists. The model promises 2996. In the simulated world the average stays at 2700, because umbrellas never stopped anybody. The feature is useful for **prediction** and misleading for **action**. To predict the result of an intervention you need an experiment or causal assumptions, and no importance score contains either. [Explaining models](xai.html) continues from here.

:::quiz
Two sensors measure almost the same temperature. The permutation importance of both is near zero. What follows?
- [ ] Temperature is irrelevant, so remove both. :: If you remove both, the information is gone. Each looked useless because the other one replaced it.
- [ ] The model is wrong. :: The model can be fine. Importance is divided between copies.
- [x] Little about temperature so far. Shuffle both together, or refit without one of them and compare the scores. :: These two experiments ask about the information and not about one of its copies.
- [ ] Temperature has no effect on the outcome. :: That is a causal statement, and importance cannot support it in either direction.
:::

:::quiz
You compute permutation importance on the *training* rows of a model that overfits badly. What is the danger?
- [x] A useless column can look important, because the model used it to memorise the training rows. :: On held-out rows, shuffling such a column does not hurt, and the importance is near zero.
- [ ] The computation fails. :: It works without any warning.
- [ ] All importances become zero. :: They tend to be too large, not zero.
- [ ] None, since the features are the same. :: The features are the same, but the model's behaviour on seen and unseen rows is different.
:::

## When the world changes, and what to report {#shift opt}

A student practises with the exams of the last ten years, and then the teacher retires. The preparation was honest, and it does not fit any more. The same happened to models of traffic in 2020.

All guarantees so far compare the test data with a future that *looks like it*. If the relation between features and target changes, or the mix of cases changes, we speak of **distribution shift**. Our data contains a famous year. We train on everything before a year and test on that year, four times.

```python run
for train_end, test_year in [("2017", "2018"), ("2018", "2019"), ("2019", "2020"), ("2020", "2021")]:
    A, B = F[:train_end], F[test_year:test_year]
    p = forecaster().fit(A, A["y"]).predict(B)
    print(f"train to {train_end}, test {test_year}: model {mean_absolute_error(B['y'], p):4.0f}   yesterday {mean_absolute_error(B['y'], B['yesterday']):4.0f}"
          f"   last week {mean_absolute_error(B['y'], B['last_week']):4.0f}   mean error (forecast - actual) {np.mean(p - B['y']):+5.0f}")
```

In 2018 and 2019 the model is far better than both baselines. In 2020 it loses to "same as yesterday": 727 against 633. On average it predicted 168 bicycles too many. In 2021 it loses again, by less.

:::predict In which months of 2020 do you expect the model to be worst? Think of a date before you open this.
```python run fig
A, B = F[:"2019"], F["2020":"2020"]
p = pd.Series(forecaster().fit(A, A["y"]).predict(B), index=B.index)
gap = pd.DataFrame({"model": (p - B["y"]).abs(), "yesterday": (B["yesterday"] - B["y"]).abs()}).resample("MS").mean()
print(gap.round().astype(int).set_axis(gap.index.month_name().str[:3]).T.to_string())
ax = gap.plot(style=["o-", "s--"], figsize=(8, 3.2)); ax.set(ylabel="mean absolute error", xlabel="2020", ylim=(0, None));
```

In January and February the model is clearly better than "yesterday". From March on it is worse in every month except May, which is hard for both. The model still expects the weekday pattern and the typical level of earlier years, while "yesterday" expects nothing. The timing coincides with the start of the COVID-19 pandemic. The counts alone do not prove the cause.
:::

No cross-validation inside the years before 2020 could have shown this, because the change was not in the data. Three habits help: keep the baseline running beside the model, plot the error over time, and write down the conditions under which you would stop trusting the model.

### An honest interval

In 2025 the model beat "same day last week", 482 against 651. For that year this is simply a fact. If we want to say more, for example how much the improvement could have differed in another year of the same kind, we need a model of chance. Use the bootstrap from [week 4](week4.html) on the daily *differences* in absolute error. Since errors on neighbouring days may be similar, we resample blocks of consecutive days and not single days.

```python run
m = forecaster().fit(dev, dev["y"])
err_model = (final["y"] - m.predict(final)).abs()
err_base = (final["y"] - final["last_week"]).abs()
gain = (err_base - err_model).to_numpy()
rng = np.random.default_rng(2027)
def interval(values, block, B=5000):
    starts = rng.integers(0, len(values) - block + 1, (B, int(np.ceil(len(values) / block))))
    idx = (starts[:, :, None] + np.arange(block)).reshape(B, -1)[:, :len(values)]
    return np.percentile(values[idx].mean(axis=1), [2.5, 97.5]).round().astype(int)
print(f"MAE model {err_model.mean():.0f}, last week {err_base.mean():.0f}, improvement {gain.mean():.0f}")
for b in (1, 7, 14, 28): print(f"95% bootstrap interval for the improvement, blocks of {b:2} days: {interval(gain, b)}")
```

The observed improvement is 169 bicycles per day, and the interval for blocks of seven days is 119 to 225. It rests on an assumption: the daily differences behave like a stable process whose memory is short compared with the block. The seasons strain this assumption, so read the interval as an **illustration of the uncertainty**, not as a guaranteed 95%. That four block lengths give similar intervals is reassuring about the block length and about nothing else. The interval treats the fitted model as fixed. It does not cover another training sample, and it does not cover a year like 2020.

### A model card in five lines

A **model card** is a short document that travels with a model ([Mitchell and others](https://arxiv.org/abs/1810.03993) proposed a longer form). Five lines are enough for this course:

:::note Fremont daily forecast, version 1
1. **Purpose**: predicts the total of a day at the Fremont Bridge, issued at 00:05 on that day, when the total of the day before has arrived. Not for hourly planning, safety decisions or other bridges.
2. **Data**: 4358 usable days from 2012-10-31 to 2024-12-31 for fitting. In this period, three daily counts were set to missing because two or more hours have no record. No weather is used. Feature list in `forecaster()`.
3. **Performance**: MAE 482 in 2025, against 651 for the same day last week. Improvement 169, approximate 95% interval 119 to 225 (block bootstrap, 7 days, assumes a stable process).
4. **Known failure**: trained to 2019 and tested on 2020, it lost to "yesterday" (727 against 633).
5. **Watch**: compare with "yesterday" every month. Stop using the model if it loses for two months in a row.
:::

:::exercise Repair a claim
A team writes: "Our AI predicts bicycle traffic with 98% accuracy. The most important factor is yesterday's traffic, so the city should increase traffic today to have more tomorrow." Find at least four problems and rewrite it in two sentences, using numbers from this chapter.
---solution---
(1) "Accuracy" is not defined for a number. (2) There is no baseline. (3) There is no test period, and no word on how the split was made. (4) "Most important" is a statement about one model, and correlated features share the credit. (5) The advice treats importance as a cause. (6) No uncertainty and no limits.

A better version: "Trained on data up to 2024, our model predicted the daily totals of 2025 with a mean absolute error of 482 bicycles, compared with 651 for repeating the same weekday of the week before (improvement 169, approximate 95% interval 119 to 225). The model relies mainly on recent counts and the weekday; this describes the model and does not say what would happen if the city changed something."
:::

:::quiz
A model trained on 2013 to 2019 has excellent cross-validation scores and fails in 2020. What went wrong in the validation?
- [ ] The folds were shuffled, and forward splitting would have shown the failure. :: Forward splits are better, but all their test periods also lie before 2020.
- [ ] The model overfitted. :: It predicted 2018 and 2019 well on unseen data. Overfitting would have shown up there.
- [x] Nothing. Validation estimates performance on data like the past, and 2020 was not like the past. :: This is why a report needs a sentence about when the estimate stops being valid.
- [ ] The metric was wrong. :: With any sensible error measure the change of level would show.
:::

## Common mistakes {#mistakes}

| What you see | What usually happened | What to do |
|---|---|---|
| Accuracy far above what experts reach | A leak | Find the feature or step that carries the score |
| Excellent score, and noise labels also give an excellent score | Selection or tuning outside the folds | Put it into the pipeline, repeat with shuffled labels |
| Cross-validation good, next month bad | Shuffled time, or the world changed | `TimeSeriesSplit`, error plot over time |
| Negative $R^2$ | Worse than the mean of the test set | Compare with a baseline, check for a change of level |
| High accuracy, no alarm ever | One class is rare | Precision, recall, cut-off |
| `NaN` errors after making lags | The first rows have no past | Drop them and count them |
| The new feature improves the score a little, every time | You are tuning on the same folds again and again | Keep a final test period closed |

:::qa Is there a quick test for leakage?
Shuffle the target, rerun the *entire* procedure, and look at the score. If the target is noise and the score still beats the baseline every time, information is leaking through the procedure. This finds errors like the one at the start of the chapter. It does not find features that know the future, because shuffling the target also destroys their connection. Those need the prediction-time question.
:::

:::qa My dataset is large. Do I still need cross-validation?
Often not. With 100,000 independent rows, one split into training, validation and test sets is precise enough and much cheaper. The leaks in this chapter do not disappear with size, though. Groups and time remain groups and time.
:::

:::qa After testing, should the final model use all the data?
Usually yes. The test score then describes a model trained on slightly less data. Report the score as it is, and say that the final model was refitted on everything.
:::

:::qa Can I trust an agent to write the evaluation?
You can let it write the code. Then check three things yourself: where `fit` is called, whether the split matches the use, and what a run with shuffled labels gives. An agent can write every leak in this chapter, and so can a person in a hurry.
:::

:::quiz Final check
A report says: "We standardised the data, chose the 30 best features, and then obtained 91% accuracy with 10-fold cross-validation (standard error 1%)." Which request would teach you the most?
- [ ] Use 20 folds instead of 10. :: The number of folds does not repair a selection that has already seen all labels.
- [ ] Report the standard error with more digits. :: The standard error describes a biased number, and it is itself only approximate.
- [ ] Try a neural network. :: A different model on the same selected features has the same problem.
- [x] Repeat it with the feature selection inside the folds. :: This removes the serious leak. If the 91% survives, it means something.
:::

## Reference {#reference ref}

| Task | Code |
|---|---|
| Chain steps | `make_pipeline(StandardScaler(), Ridge())` |
| Different steps for different columns | `ColumnTransformer([("num", StandardScaler(), nums), ("cat", OneHotEncoder(handle_unknown="ignore"), cats)])` |
| Score with cross-validation | `cross_val_score(pipe, X, y, cv=cv, scoring="neg_mean_absolute_error")` (errors are returned as negative numbers) |
| Independent rows | `KFold(5, shuffle=True, random_state=1)`, `StratifiedKFold(...)` |
| Rows in groups | `GroupKFold(5)`, and pass `groups=` |
| Time | `TimeSeriesSplit(5, test_size=365, gap=0)` |
| Tune inside a pipeline | `GridSearchCV(pipe, {"ridge__alpha": [0.1, 1, 10]}, cv=inner)` |
| Nested score | `cross_val_score(GridSearchCV(...), X, y, cv=outer)` |
| Lag, past average | `s.shift(1)`, `s.shift(1).rolling(7).mean()` |
| Cyclical feature | `np.sin(2*np.pi*day/365.25)`, `np.cos(2*np.pi*day/365.25)` |
| Importance | `permutation_importance(model, X_test, y_test, n_repeats=30, random_state=1)` |

**Before you ship a model**

- The moment of prediction is written down, and every feature is known by then.
- Every step that learns is [inside the pipeline](#pipeline).
- The split matches the use: rows, groups or time.
- There is a baseline in the same table.
- The test period was opened once, or the report says how often.
- The report names one condition under which the model fails.

**Read more**: scikit-learn on [common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html), [cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) and [nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html).

## Key terms {#terms ref}

:::cards
- Risk :: The expected loss of a rule over the population of future cases. We can only estimate it.
- Training error :: Average loss on the rows used to fit the model. Usually too optimistic.
- Overfitting :: The model has learned accidents of the training rows, so its test error is much higher.
- Validation set :: Rows used to choose between models or settings.
- Test set :: Rows that played no part in any choice. Used once, at the end.
- K-fold cross-validation :: Hide each of K folds once, fit on the rest, average the K scores.
- What CV estimates :: The average risk of the procedure at training size n(K-1)/K, if rows are independent and folds ignore the data. Not the risk of one fitted model.
- Pipeline :: Steps chained into one object, so that every step is fitted on training rows only.
- Data leakage :: Using information to build a model that is not available when it predicts.
- Target leakage :: A feature that contains the outcome, or was recorded after it.
- Group leakage :: Related rows, such as one patient's samples, are in both training and test sets.
- Baseline :: A forecast that needs no learning, such as "same as yesterday".
- Forecast origin :: The moment when the forecast is issued. Features and training outcomes must be known by then.
- `shift(1)` :: Moves a column down one row, so that each day sees the previous day's value.
- `TimeSeriesSplit` :: Each round trains on earlier rows and tests on the rows that follow.
- Cyclical encoding :: Sine and cosine of a position on a circle, so that December is next to January.
- MAE and RMSE :: Both in units of the target. RMSE gives large errors more weight.
- Precision :: Of the alarms, the share that was right.
- Recall :: Of the real cases, the share that was found.
- Calibration :: Among cases with predicted chance 0.3, about 30% happen.
- Nested cross-validation :: An inner loop chooses settings, an outer loop measures the whole procedure.
- Lasso :: Linear regression with a penalty on absolute coefficients. Some become exactly zero.
- Permutation importance :: The rise in error after one column is shuffled. It describes one model.
- Distribution shift :: Future cases differ from the training data. Validation on the past cannot reveal it.
- Model card :: A short report: purpose, data, performance, known failures, what to watch.
:::
