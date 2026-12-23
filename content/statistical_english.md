# Reading and asking in statistical English

### What you will be able to do

Read a formula aloud so that a listener can write it down. Separate a spoken theorem into what is given, what is assumed and what is concluded. Recognise ordinary words that have an exact technical meaning in statistics. Take notes that survive a fast lecture, and ask a short question that gets a useful answer.

This page is practice, not theory. Read the example sentences aloud, alone or with a partner: the aim is that the patterns come without effort when a lecturer is already on the next line. The lecture passages on this page were written for practice. They are not transcripts of real lectures. The page offers common spoken forms of notation. It does not teach pronunciation, and speakers differ. Allow about an hour, and come back to the tables before you travel.

## Three sentences, nine decisions {#why}

Here is the opening of a lecture on averages, as you might hear it.

:::note Practice passage 1 (written for practice)
"Okay. So let X one through X n be i.i.d. with mean mu, and assume the variance is finite. Then the sample mean is consistent for mu. In fact, with high probability it is within a constant times one over root n of mu, and that rate is tight up to constants."
:::

It takes about fifteen seconds to say. To write correct notes you must make at least nine decisions in that time.

| You hear | You must know |
|---|---|
| "let ... be" | Objects are being named. Nothing is claimed yet. |
| "i.i.d." | Two assumptions: independent, and identically distributed. |
| "with mean mu" | A third assumption (the mean exists) and a name for it. |
| "assume the variance is finite" | A fourth assumption. Some distributions fail it. |
| "Then" | The conclusion starts here. |
| "consistent" | A technical term: the estimator converges in probability to the target as $n \to \infty$. It does not mean "without contradiction". |
| "with high probability" | A probability close to one, but how close? The speaker has not said. |
| "a constant times one over root n" | A bound of the form $C/\sqrt n$. On what does $C$ depend? |
| "tight up to constants" | No bound with a faster rate in $n$ holds in general. The constant may not be the best one. |

None of these is difficult mathematics. Your difficulty in a lecture abroad will rarely be the mathematics on the board. It will be that the board shows $\bar X_n \to \mu$ while the lecturer *says* which assumptions matter, where the proof is delicate and what the result is good for, and those spoken sentences are not written anywhere. If words such as variance, independent or average of a sample are new to you, read [Chance from zero](chance.html#spread) first. [Limits and distributions](inference.html#limits) explains convergence in probability.

The written form of the passage is short:

$$X_1,\dots,X_n \ \text{i.i.d.},\quad \mathbb{E}X_1 = \mu,\quad \operatorname{Var}(X_1) = \sigma^2 < \infty \quad\Longrightarrow\quad \bar X_n \xrightarrow{\ P\ } \mu, \qquad |\bar X_n - \mu| \le \frac{C}{\sqrt n}\ \text{with high probability}.$$

The last claim can be made exact with Chebyshev's inequality. If $\sigma > 0$, then for every $\delta \in (0,1)$,

$$\mathbb{P}\Big(|\bar X_n - \mu| \ge \frac{\sigma}{\sqrt{\delta n}}\Big) \le \delta ,$$

so "with high probability" here means "with probability at least $1-\delta$, for a $\delta$ that you fix first". It does not mean a probability that tends to 1. The "constant" is $\sigma/\sqrt\delta$: it depends on the distribution and on $\delta$, and not on $n$. The rate is tight: for normal observations $\sqrt n(\bar X_n - \mu)/\sigma$ is standard normal for every $n$, so the error really is of size $\sigma/\sqrt n$. A good question in the lecture would have been: "Does the constant depend on delta?" By the end of this page you should be able to form that question in a few seconds.

The two bounds on this page can be compared with numbers. Take variables with values in $[0,1]$, so that $\sigma \le 0.5$. The second bound is Hoeffding's inequality, which you will read aloud in the next section: for independent variables with values in $[0,1]$ and every $t>0$, $\mathbb{P}(|\bar X_n - \mathbb{E}\bar X_n| \ge t) \le 2\exp(-2nt^2)$.

```python run title="How close is the average, with probability at least 1 - delta?"
import numpy as np
for n, delta in ((100, 0.05), (100, 0.001), (10000, 0.05)):
    chebyshev = 0.5 / np.sqrt(delta * n)                 # sigma / sqrt(delta n), with sigma at most 0.5
    hoeffding = np.sqrt(np.log(2 / delta) / (2 * n))     # solve 2 exp(-2 n t^2) = delta for t
    print(f"n = {n:5d}  delta = {delta:5.3f}   Chebyshev: within {chebyshev:.3f}   Hoeffding: within {hoeffding:.3f}")
```

Say the first line aloud: "With a hundred observations, and with probability at least ninety-five percent, the average is within zero point two two four of the mean by Chebyshev, and within zero point one three six by Hoeffding." Then say what changes in the second line: a smaller delta widens Chebyshev's radius far more than Hoeffding's.

:::quiz
In passage 1 the lecturer says "assume the variance is finite". A student writes in her notes: "$X_i$ i.i.d., mean $\mu$. Then $|\bar X_n - \mu| \le C/\sqrt n$ w.h.p." and leaves out the variance. Later she applies the result to data from a distribution with a finite mean and infinite variance. What has gone wrong?
- [ ] Nothing. A finite mean is enough for every statement in the passage. :: A finite mean is enough for consistency (the law of large numbers). The rate $1/\sqrt n$ came from the variance, and without a finite variance it can fail.
- [x] The rate $C/\sqrt n$ was proved under the variance assumption, so it does not apply. Only consistency survives. :: The bound uses $\operatorname{Var}(\bar X_n) = \sigma^2/n$. With infinite variance the average still converges to $\mu$, but possibly more slowly than $1/\sqrt n$. The lost assumption was spoken, not written.
- [ ] The sample mean is no longer defined. :: The sample mean of $n$ numbers is always defined. What may fail is a statement about how close it is to $\mu$.
- [ ] The data are no longer i.i.d. :: Independence and identical distribution say nothing about the variance. A sample can be i.i.d. from a distribution with infinite variance.
:::

## Reading notation aloud {#aloud}

You will need to say formulas: in a question, in office hours, to a classmate at a whiteboard. If you cannot say it, you will point and say "this one", which fails as soon as the slide changes. The table gives one common spoken form for each item, in plain letters. Other forms exist, and your lecturer may use them.

### Symbols and Greek letters

| Written | One common way to say it | Note |
|---|---|---|
| $\mu$, $\sigma$, $\sigma^2$ | "mu", "sigma", "sigma squared" | |
| $\theta$, $\hat\theta$ | "theta", "theta hat" | The hat marks an estimate or estimator. |
| $\bar X_n$ | "X bar n" | The bar marks an average. |
| $\tilde X$, $X'$, $X^*$ | "X tilde", "X prime", "X star" | |
| $\varepsilon$, $\delta$, $\lambda$ | "epsilon", "delta", "lambda" | |
| $\beta_j$, $x_{ij}$ | "beta j" or "beta sub j", "x i j" | "Sub" is added only when needed for clarity. |
| $x^2$, $x^3$, $x^k$ | "x squared", "x cubed", "x to the k" | |
| $\sqrt{n}$, $1/\sqrt n$ | "root n", "one over root n" | |
| $e^{-x}$, $\exp(-2nt^2)$ | "e to the minus x", "exp of minus two n t squared" | Also "e to the minus two n t squared". |
| $\log n$ | "log n" | In statistics usually the natural logarithm. Ask if the base matters. |
| $n!$, $\binom{n}{k}$ | "n factorial", "n choose k" | |
| $\lvert x\rvert$, $\lVert x\rVert$, $\lVert x\rVert_2$ | "the absolute value of x", "the norm of x", "the two-norm of x" | |
| $X^\top$, $A^{-1}$ | "X transpose", "A inverse" | |

### Relations and logic

| Written | One common way to say it |
|---|---|
| $a \le b$, $a < b$ | "a is at most b" or "a is less than or equal to b"; "a is strictly less than b" |
| $a \approx b$, $a \ne b$ | "a is approximately b", "a is not equal to b" |
| $a \lesssim b$ | "a is less than b up to a constant" |
| $a_n = O(b_n)$, $a_n = o(b_n)$ | "a n is big O of b n", "a n is little o of b n" |
| $x \in A$, $A \subset B$ | "x in A", "A is a subset of B" |
| $A \cup B$, $A \cap B$, $A^c$ | "A union B", "A intersect B", "A complement" |
| $\forall \varepsilon > 0$ | "for every epsilon greater than zero" (also "for all", "for any") |
| $\exists\, n_0$ | "there exists an n zero" or "there is an n nought" |
| $p \Rightarrow q$, $p \iff q$ | "p implies q", "p if and only if q" |
| $f: \mathbb{R}^d \to \mathbb{R}$ | "f from R d to R" |
| $x \mapsto x^2$ | "x maps to x squared" |
| $:=$ | "is defined as" |

### Probability and statistics

| Written | One common way to say it |
|---|---|
| $\mathbb{P}(A)$, $\mathbb{P}(A \mid B)$ | "the probability of A", "the probability of A given B" |
| $\mathbb{E}X$, $\mathbb{E}[X \mid Y]$ | "the expectation of X" or "E of X", "the expectation of X given Y" |
| $\operatorname{Var}(X)$, $\operatorname{Cov}(X,Y)$ | "the variance of X", "the covariance of X and Y" |
| $X \sim N(\mu, \sigma^2)$ | "X is distributed as normal mu, sigma squared" or "X is normal with mean mu and variance sigma squared" |
| $X_1, \dots, X_n \overset{\text{iid}}{\sim} F$ | "X one through X n are i.i.d. from F" (say the letters: "eye eye dee") |
| $X \perp Y$ | "X is independent of Y" |
| $X_n \xrightarrow{P} X$ | "X n converges in probability to X" |
| $X_n \xrightarrow{d} X$ | "X n converges in distribution to X" |
| $X_n \to X$ a.s. | "X n converges to X almost surely" |
| $\sum_{i=1}^n x_i$ | "the sum from i equals one to n of x i" |
| $\int_0^1 f(x)\,dx$ | "the integral from zero to one of f of x, d x" |
| $\arg\min_\theta L(\theta)$ | "the arg min over theta of L of theta" |
| $\mathbb{1}\{x > 0\}$ | "the indicator that x is greater than zero" |
| $\partial L/\partial w$ | "the partial derivative of L with respect to w" or "partial L over partial w" |

### Saying a whole formula

Say a formula in the order of its structure, not character by character. Name the outermost operation first, and pause where a bracket closes. For

$$\mathbb{P}\big(|\bar X_n - \mu| \ge t\big) \le 2\exp(-2nt^2), \qquad t > 0,$$

say: "For every t greater than zero, the probability that X bar n differs from mu by at least t is at most two exp of minus two n t squared." Compare the character-by-character version: "P, open bracket, absolute value, X bar n minus mu, absolute value, greater or equal t, close bracket..." The listener has lost the meaning before the inequality sign arrives.

Three small habits help the listener.

- Say **"at most"** and **"at least"** for $\le$ and $\ge$. They are shorter than "less than or equal to" and harder to mishear.
- Say **"over"** for a fraction and finish the numerator first: "sigma squared, over n".
- Say **"the quantity"** to announce a bracket: "the quantity X minus mu, squared" is $(X - \mu)^2$, while "X minus mu squared" is $X - \mu^2$. Say **"all divided by"** to close one: "root n times the quantity x minus mu, all divided by sigma" is $\sqrt n\,(x - \mu)/\sigma$. A pause alone is not reliable.

:::quiz
A classmate reads a formula to you over the phone: "the expectation of the quantity X minus mu, squared, over n". You write it down. Which formula did she most probably mean?
- [ ] $\mathbb{E}[X - \mu^2]/n$ :: "The quantity X minus mu, squared" announces a bracket around $X - \mu$ that is then squared. Without "the quantity", this reading would be possible.
- [ ] $\mathbb{E}[X] - \mu^2/n$ :: "The expectation of the quantity" puts everything up to the pause inside the expectation, so the expectation does not end after $X$.
- [x] $\mathbb{E}[(X-\mu)^2]/n$ :: The bracket is announced by "the quantity", squared as a whole, and "over n" comes after the numerator is complete. For $n$ independent copies of $X$ with mean $\mu$, this is the variance of their average.
- [ ] $\mathbb{E}\big[(X-\mu)^{2/n}\big]$ :: "Squared, over n" divides by $n$ after squaring. An exponent of $2/n$ would be said "to the power two over n".
:::

:::exercise From symbols to speech and back
(a) Write out, in words, how you would say each formula.

1. $\hat\beta = (X^\top X)^{-1}X^\top y$
2. For every $\varepsilon > 0$: $\mathbb{P}(|\bar X_n - \mu| > \varepsilon) \to 0$ as $n \to \infty$
3. $\hat\theta_n = \arg\max_\theta \sum_{i=1}^n \log f(X_i;\theta)$

(b) Write the formula for each spoken sentence.

4. "For every epsilon greater than zero there exists an n zero such that, for all n at least n zero, the absolute value of a n minus a is less than epsilon."
5. "The risk of f is the expectation of the loss of f of X and Y."
---solution---
(a) One good version of each. Yours may differ in small words.

1. "Beta hat equals the inverse of X transpose X, times X transpose y." Saying "the inverse of" first tells the listener what is inverted.
2. "For every epsilon greater than zero, the probability that X bar n differs from mu by more than epsilon tends to zero as n tends to infinity." This is the definition of convergence in probability, and the short form is "X bar n converges in probability to mu".
3. "Theta hat n is the arg max over theta of the sum from i equals one to n of log f of X i, theta." For independent observations with density $f$, a lecturer usually shortens this to "theta hat maximises the log-likelihood".

(b)

4. $\forall \varepsilon > 0\ \ \exists\, n_0\ \ \forall n \ge n_0:\ |a_n - a| < \varepsilon$. This is the definition of $a_n \to a$. The order of the quantifiers matters: $n_0$ is chosen *after* $\varepsilon$ and may depend on it.
5. $R(f) = \mathbb{E}\,\ell\big(f(X), Y\big)$. The expectation is over the joint distribution of $X$ and $Y$, which the sentence leaves implicit.

Notice in items 2 and 3 that fluent speakers replace the long form by a named concept ("converges in probability", "maximises the log-likelihood"). To follow a lecture you need both directions: the long form to write the formula, and the name to recognise it when it is spoken quickly.
:::

## The anatomy of a statement {#patterns}

A mathematical statement has a small number of parts, and English marks each part with fixed phrases. If you know the phrases, you know which part you are hearing, even when you have not understood every word. This helps most when a lecturer states a theorem quickly and without a pause, and when a theorem in a paper runs over six lines.

| Part | What it does | Signal phrases |
|---|---|---|
| Objects | Names things, and may restrict them at once ("let X be i.i.d."). | "Let ... be", "Consider", "Fix", "Given", "Denote by", "Write ... for" |
| Definition | Gives a name to a property. | "We say that ... is ... if", "is called", "is defined as", "by ... we mean" |
| Assumption | Restricts the situation. | "Suppose", "Assume", "Under the condition that", "provided that", "as long as", "whenever" |
| Quantifier | Says how many cases. | "for every", "for all", "for any", "there exists", "for some", "for all sufficiently large n" |
| Conclusion | States the claim. | "Then", "it follows that", "we have", "we obtain", "this implies", "hence", "therefore", "in particular" |
| Scope and limits | Says how far the claim reaches. | "in general", "at most", "at least", "up to", "cannot be improved", "the converse fails" |

:::widget eng-anatomy Take a theorem apart, one phrase at a time
Step through the Hoeffding bound and say each line aloud before you read the note under it. Then switch to the central limit theorem and compare the quantifier lines: "for every t" in one, "as n tends to infinity" in the other. That one line is the difference between a guarantee at your sample size and a statement about a limit.
:::

### Definitions

A definition introduces a word. Its English form is almost always one of two patterns.

- "We say that *(object)* is *(new word)* if *(condition)*."
- "*(Object)* is called *(new word)* if *(condition)*."

"We say that an estimator $\hat\theta_n$ is **consistent** for $\theta$ if $\hat\theta_n$ converges in probability to $\theta$ as $n$ tends to infinity."

In a definition, "if" means "if and only if". This is a convention of mathematical English, and it applies only in definitions. In a theorem, "if" goes one way only.

### Assumptions and conditions

Assumptions are the part that listeners lose. They are often spoken once, quickly, at the start, or slipped in later with a small word. Learn the small words.

| Phrase | Meaning | Example |
|---|---|---|
| "provided (that)" | if; what follows is a condition that is enough | "The sample mean is unbiased for mu provided each observation has mean mu." |
| "as long as" | if; often marks the range of a parameter | "The bound holds as long as t is positive." |
| "unless" | if not | "A square matrix is invertible unless its columns are linearly dependent." |
| "whenever" | in every case in which | "The average of i.i.d. variables converges whenever their mean is finite." |
| "subject to" | under the constraint | "Minimise the loss subject to the norm being at most one." |
| "given" | conditional on; or "we are provided with" | "the distribution of Y given X"; "given a sample of size n" |
| "necessary" | the claim fails without it | "Finite variance is necessary for this rate." |
| "sufficient" | it is enough for the claim | "Boundedness is sufficient, but not necessary." |
| "under mild conditions" | assumptions exist and are not being stated | Ask which, or look in the notes. |
| "under regularity conditions" | technical assumptions, usually smoothness and moments, not being stated | Do not apply the result until you have found them. |

"Necessary" and "sufficient" are a pair that second-language speakers often exchange. $A$ is **sufficient** for $B$ when $A \Rightarrow B$. $A$ is **necessary** for $B$ when $B \Rightarrow A$. "If and only if" means both.

### Conclusions and their strength

The verb in the conclusion tells you what kind of claim it is.

| Kind | Typical phrases | What is being claimed |
|---|---|---|
| Proved, exact | "equals", "is", "we have", "holds" | A theorem, for every case covered by the assumptions |
| Proved, one-sided | "is at most", "is bounded by", "does not exceed" | An inequality. It may be far from equality |
| Proved in a limit | "converges to", "is asymptotically", "for large n" | A statement as $n \to \infty$. No promise at $n = 50$ |
| Random guarantee | "with probability at least", "with high probability", "almost surely", "in expectation" | Holds for most samples, or for the average sample |
| Empirical | "we observe", "in our experiments", "on this dataset" | Evidence from specific data |
| Heuristic | "roughly", "morally", "one expects", "it is believed", "typically" | Not proved. An intuition or a conjecture |

The last row matters. When a lecturer says "morally, this is just the central limit theorem" or "roughly speaking", the sentence is a guide to intuition and is *not* a statement you can cite. Mark such sentences in your notes with a wavy line, so that you do not later mistake them for theorems.

### Sentences for your own uncertainty

You need the same range when you speak or write about your results. These patterns state a claim exactly as strongly as the evidence allows.

| Evidence you have | A sentence that matches it |
|---|---|
| A proof | "We show that ..." / "It follows that ..." |
| One dataset, one seed | "On this dataset, with this seed, the error was 0.12." |
| Several seeds | "Over ten seeds the error ranged from 0.10 to 0.15." |
| A confidence interval | "A 95 percent confidence interval for the difference is 0.01 to 0.07." |
| A pattern without a test | "The plot suggests that ..." / "This is consistent with ..." |
| A plausible cause, not tested | "One possible explanation is ..." / "We did not test whether ..." |
| No evidence against | "We found no evidence of ..." (not "there is no ...") |

Two cautions. "This is consistent with" is the everyday meaning of *consistent* (it does not contradict), and it is weaker than it sounds: data are consistent with many explanations. And "we found no evidence of a difference" is not "there is no difference". The first reports your study. The second is a claim about the world that a small study cannot support.

:::quiz
A lecturer says: "The lasso recovers the true support, at least morally, when the design is nice." You want to use this in your project report. What is the status of the sentence?
- [ ] A theorem that you may cite, with "nice" as its assumption. :: "Nice" is not a mathematical condition and "morally" signals that precision is being left out. There is a theorem behind the sentence, but this is not its statement.
- [ ] An empirical finding from the lecturer's experiments. :: Nothing in the sentence refers to data or experiments. The words "morally" and "nice" mark an informal summary of a theoretical result.
- [x] A heuristic summary. Before using it you must find the exact statement: which condition on the design, which sample size, and with what probability. :: "At least morally" and "nice" both announce that conditions are omitted. The right next step is a question or a look at the notes: "Which condition on the design do we need?"
- [ ] A definition of the word "support". :: A definition would have the form "we say that ... if" or "is called". This sentence makes a claim about what the lasso does.
:::

:::quiz
Which sentence states a result at the right strength for this evidence: one train and test split, one random seed, model A has test error 0.118 and model B has 0.124, on 500 test points?
- [ ] "Model A is better than model B." :: This is a general claim. Three errors fewer out of 500, on one split with one seed, is weak evidence for it.
- [ ] "Model A significantly outperforms model B." :: "Significantly" announces a statistical test that was not done.
- [ ] "There is no difference between the models." :: Failing to see a clear difference in one small comparison does not show that none exists.
- [x] "On this split, model A had a test error of 0.118 and model B 0.124, three errors fewer out of 500. One split and one seed do not show that the difference would appear again." :: It reports what was measured and names the limitation. To put a number on the uncertainty you would compare the two models' predictions point by point.
:::

:::exercise Label the parts
Label each numbered phrase of the statement below as objects, definition, assumption, quantifier, conclusion, or scope. Then answer: does the statement promise anything for $n = 30$? You can label the phrases without knowing the objects in them. [Likelihood and information](inference.html#likelihood) explains the maximum likelihood estimator and the Fisher information.

"(1) Let $\hat\theta_n$ be the maximum likelihood estimator from $n$ i.i.d. observations. (2) Suppose the model is correctly specified (3) and the usual regularity conditions hold. (4) Write $I(\theta)$ for the Fisher information of one observation. (5) Then, as $n$ tends to infinity, (6) $\sqrt n(\hat\theta_n - \theta)$ converges in distribution to a normal distribution with mean zero and variance $I(\theta)^{-1}$. (7) In general the convergence can be slow when $\theta$ is near the boundary of the parameter space."
---solution---
(1) Objects: it names the estimator. (2) Assumption: the data really come from a member of the model family. (3) Assumption, but unstated in content: "the usual regularity conditions" is a pointer to a list (smoothness of the likelihood, an identifiable parameter, an interior parameter value, finite and positive Fisher information) that you must look up before you rely on the result. (4) Definition: a name for a quantity, no claim. (5) Quantifier: a limit in $n$. (6) Conclusion: asymptotic normality with a stated variance. (7) Scope: a warning about where the approximation is poor.

For $n = 30$ the statement promises nothing. It describes a limit. Whether the normal approximation is good at $n = 30$ depends on the model and on $\theta$, and phrase (7) says explicitly that it can be poor. A question that fits: "Is there a finite-sample version of this result, or a rule for when the approximation is acceptable?" The exercise also shows why phrase (3) deserves a mark in your notes: two of the most important conditions of the theorem are hidden inside the word "usual".
:::

## Ordinary words with exact meanings {#words}

The hardest vocabulary in statistics is not the long words. Nobody thinks they understand "heteroscedasticity" without looking it up. The hard words are short and familiar: you know them from everyday English, so you do not notice that the lecturer is using a different, exact meaning. This page calls them **false friends**: familiar words whose everyday meaning misleads you. They matter most when you read the results sentence of a paper or hear a lecturer summarise a result, because one adjective then carries the whole claim. Several of the exact meanings use the words test, null hypothesis and p-value, which [Permutation tests](week4.html#permutation) and [Intervals and tests](inference.html#tests) explain.

:::predict A paper says: "The effect of the treatment was significant, and the estimator is robust and efficient." How many of the three adjectives have their everyday meaning?
None. *Significant* means that a test rejected a null hypothesis at a chosen level. It says nothing about whether the effect is large or important. *Robust* means that the estimator still behaves well when some stated assumption fails, and you must ask which assumption. *Efficient* means that the estimator has the smallest possible variance in a stated class, such as unbiased estimators, at least asymptotically. It has nothing to do with speed or cost of computation.
:::

| Word | Everyday meaning | Meaning in statistics | A check question |
|---|---|---|---|
| **significant** | important, large | A test rejected the null hypothesis at a stated level (for example, p-value below 0.05). With a large sample a tiny effect can be significant. | "How large is the effect, and what is its interval?" |
| **bias** | prejudice, unfairness | $\mathbb{E}\hat\theta - \theta$: the difference between the average of an estimator over samples and its target. Also, in neural networks, the constant term $b$. | "Bias of which estimator, for which target?" |
| **risk** | danger | Expected loss, $\mathbb{E}\,\ell(f(X),Y)$. A number to minimise. | "With respect to which loss and which distribution?" |
| **consistent** | not contradicting; steady | An estimator that converges in probability to its target as $n \to \infty$. | "Consistent for what, and under which assumptions?" |
| **normal** | usual, ordinary | Having a Gaussian distribution. In linear algebra: perpendicular ("normal vector", "normal equations"). | "Normal as in Gaussian?" |
| **efficient** | fast, not wasteful | Having the smallest variance attainable in a stated class of estimators, for example unbiased estimators that reach the Cramer-Rao lower bound, often only asymptotically. | "Efficient in the statistical or the computational sense?" |
| **confidence** | a feeling of certainty | A property of a procedure: an interval built this way contains the true value in a stated fraction of repeated samples. | "Is that a confidence interval or a credible interval?" |
| **robust** | strong, healthy | Not much affected when a stated assumption fails: outliers, a wrong model, heavy tails. | "Robust to what?" |
| **power** | strength, electricity | The probability that a test rejects when the null hypothesis is false, for a given alternative. | "Power against which alternative?" |
| **error** | a mistake | The difference between an estimate and the truth, or the noise term $\varepsilon$ in a model. No one made a mistake. | "Estimation error or noise term?" |
| **population** | the people of a country | The distribution, or the full set of units, from which the data are drawn. | "What is the population here?" |
| **likelihood** | probability, chance | The probability (or density) of the observed data, read as a function of the parameter. It is not the probability that the parameter is right. | "Likelihood of the data under which parameter?" |
| **regression** | going backwards | A model for how an outcome depends on inputs, most often for its conditional mean. | |
| **independent** | free, separate | $\mathbb{P}(A \cap B) = \mathbb{P}(A)\mathbb{P}(B)$. Also "independent variable", an input of a model, which is a different use. | "Independent of what?" |
| **moment** | a short time | $\mathbb{E}X^k$. "Finite second moment" means $\mathbb{E}X^2 < \infty$. | |
| **support** | help | The smallest closed set that has probability 1 under a distribution, or the set of non-zero coefficients. | |

### Sample and samples

One pair causes confusion between fields. In statistics, **a sample** is the whole dataset: "a sample of size $n$" contains $n$ observations, and "two samples" means two datasets, as in a two-sample test. In machine learning, each observation is often called **a sample**, so "ten thousand samples" means ten thousand observations. When someone says "we used 50 samples", ask: "Fifty observations, or fifty datasets?"

### Four phrases about how sure

These four phrases sound similar and differ exactly.

| Phrase | Exact meaning | What it does not mean |
|---|---|---|
| **almost surely** (a.s.) | With probability exactly 1. The exceptions form an event of probability 0. | "Very probably". It is not a hedge. |
| **with probability at least $1-\delta$** | The event has probability $\ge 1-\delta$ for the stated $\delta$. Usually the bound gets weaker as $\delta$ gets smaller. | That the event is certain. It fails for a fraction up to $\delta$ of samples. |
| **with high probability** (w.h.p.) | Depends on the speaker. Usually either "with probability at least $1-\delta$ for a small $\delta$ that appears in the bound" or "with probability tending to 1 as $n \to \infty$". | A fixed number. Always ask which of the two is meant. |
| **in expectation** / **on average** | The mean over samples satisfies the statement. | That it holds for most samples. A mean can be dominated by rare large values. |

"Almost surely" surprises many students. In everyday English "almost" weakens a statement. In probability, "almost surely" is as strong as a random statement can be: the event fails only on a set of probability zero. A fair coin tossed for ever shows heads at least once almost surely. The sequence of all tails is possible in the sense that it is a sequence, and it has probability zero.

### Two phrases about what is being ignored

**Up to constants.** "The error is $1/\sqrt n$ up to constants" means: there is a constant $C$, not depending on $n$, such that the error is at most $C/\sqrt n$. The same idea is written $\lesssim$ or $O(\cdot)$. "The rate is $1/\sqrt n$ up to constants" usually says more: the error is also at least a constant times $1/\sqrt n$. The phrase hides what $C$ depends on. It might depend on the dimension, the noise level, or $\delta$, and a "constant" of $10^6$ is still a constant. The check question is always: "Constant with respect to what?" "Up to logarithmic factors" additionally ignores powers of $\log n$.

**Without loss of generality** (WLOG). "Without loss of generality, assume $\mu = 0$" means: I will prove only the case $\mu = 0$, and the general case follows from it by an easy step that I am not showing (here: subtract $\mu$ from every variable). It is a claim, and occasionally a wrong one. When you read it, pause and find the easy step. If you cannot, that is a good question: "Why is it enough to consider mean zero?"

:::widget eng-cover What the word "confidence" promises
Simulated samples. Count the dashed red intervals at 95%, then press the other three sample buttons: the number of misses changes from one set of samples to the next, around 2 in 40. Lower the level to 60% and count again. Then raise the observations per sample and read the width in the status line: the intervals get shorter. The long-run share that misses stays the same, and the count among these 40 still moves by chance.
:::

The widget shows why "we are 95 percent confident that the mean lies between 2.1 and 2.9" is a delicate sentence. The 95 percent is a property of the method over many samples. For the one interval you computed, the true mean is inside or it is not, and nothing random remains. A careful spoken form is: "A 95 percent confidence interval for the mean is 2.1 to 2.9." It names the procedure and makes no probability claim about this particular interval ([Intervals and tests](inference.html#tests)).

:::quiz
A study with 7 million users, half of whom saw each colour, reports: "The new button colour had a significant effect on clicks (p = 0.002). The click rate rose from 3.10 percent to 3.14 percent." A manager says: "Significant! Ship it everywhere, this is a big win." Which reply uses the word correctly?
- [ ] "Yes: p = 0.002 means the effect is large." :: The p-value measures how surprising the data would be if there were no effect. It is small here because the sample is huge, not because the effect is large.
- [ ] "No: an increase of 0.04 percentage points cannot be significant." :: It can, and here it is. With millions of users a very small difference is distinguishable from zero. Significance is about detectability.
- [x] "Significant means we can distinguish the effect from zero. Its size is 0.04 percentage points, and whether that matters is a separate, practical question." :: Statistical significance and practical importance are different properties. The report should give the effect size and an interval, and the decision should rest on those.
- [ ] "The result is not robust." :: Robustness concerns what happens when an assumption fails. Nothing in the report speaks about assumptions.
:::

Check the numbers of the button report yourself. The test compares two proportions. The standard error in the code is the standard deviation of an estimate over repeated samples ([Sampling distributions](week4.html#sampling)).

```python run title="The button experiment: tiny and significant"
from scipy.stats import norm
n = 3_500_000                                             # users who saw each colour
p_old, p_new = 0.0310, 0.0314
pooled = (p_old + p_new) / 2
se = np.sqrt(2 * pooled * (1 - pooled) / n)               # standard error of the difference
z = (p_new - p_old) / se
print(f"difference {p_new - p_old:.4f}   standard error {se:.5f}   z = {z:.2f}   two-sided p = {2 * norm.sf(z):.4f}")
print(f"95% interval for the difference: {p_new - p_old - 1.96 * se:.5f} to {p_new - p_old + 1.96 * se:.5f}")
```

Say it aloud: "The click rate rose by zero point zero four percentage points. The difference is about three standard errors from zero, so it is significant at the five percent level. A ninety-five percent confidence interval for the difference runs from about zero point zero one to zero point zero seven percentage points."

:::quiz
A theorem in your notes reads: "With probability at least $1 - \delta$, $|\bar X_n - \mu| \le \sqrt{\log(2/\delta)/(2n)}$." A classmate summarises it as: "So the error is almost surely below $\sqrt{\log(2/\delta)/(2n)}$." What is wrong?
- [ ] Nothing: "with probability at least $1-\delta$" and "almost surely" are two ways to say the same thing. :: Almost surely means probability exactly 1. The theorem allows the bound to fail with probability up to $\delta$.
- [x] "Almost surely" means with probability 1, which is stronger than the theorem. The bound may fail for a fraction up to $\delta$ of samples, and making $\delta$ smaller makes the bound wider. :: The two phrases differ exactly by the allowed failure probability. There is a trade-off inside the theorem: more certainty costs a larger bound, through $\log(2/\delta)$.
- [ ] The summary is too weak: the theorem holds for every sample. :: A statement for every sample would have no $\delta$ in it. The $\delta$ is an upper bound on the probability of the samples for which the bound fails.
- [ ] "Almost surely" can only be used for limits as $n \to \infty$. :: It is often used for limits, but it can describe any event of probability 1. The problem here is the probability, not the limit.
:::

:::quiz
A speaker says: "We trained on a thousand samples and report the mean over five samples." You want to reproduce the experiment. What must you ask?
- [ ] Nothing: a sample is always one observation. :: In statistical usage a sample is a whole dataset. The sentence uses the word twice, and the two uses probably differ.
- [ ] Whether the samples were normal. :: The distribution of the data is a different question. The ambiguity here is what one "sample" is.
- [ ] Whether "mean" is the arithmetic mean. :: That is rarely in doubt. The unclear word is "samples".
- [x] "Is that a thousand observations per training set, and five independent datasets or five random seeds?" :: "Samples" may mean observations in the first use and datasets, splits or seeds in the second. Reproduction needs the number of observations and what was repeated.
:::

:::exercise Rewrite four sentences
Each sentence uses a technical word in its everyday sense, or hides something. Rewrite it so that a statistician could not misread it. Invent reasonable details where you need them.

1. "Our estimator is very consistent: it gave almost the same value on three datasets."
2. "The algorithm is efficient, so we recommend it."
3. "The error is $O(1/n)$, so with $n = 100$ the error is about 0.01."
4. "The difference between the groups was not significant, so the treatment has no effect."
---solution---
1. *Consistent* is a property as $n \to \infty$, not agreement between three datasets. Rewrite: "The estimates on three datasets were 2.31, 2.28 and 2.35, a range of 0.07." If you mean stability, say stable, and give the numbers.

2. *Efficient* has two meanings. Rewrite for the one you mean: "The algorithm runs in time proportional to $n\log n$, against $n^2$ for the alternative" (computational), or "The estimator attains the Cramer-Rao lower bound asymptotically" (statistical).

3. $O(1/n)$ means "at most $C/n$ for some constant $C$ and all large $n$". It gives no number until $C$ is known. Rewrite: "The error is at most $C/n$ for a constant $C$ that depends on the noise variance. In our simulation with $n = 100$ the measured error was 0.04." The original sentence silently set $C = 1$.

4. Failing to reject is not evidence of absence, especially in a small study. Rewrite: "The estimated difference was 1.2 units, with a 95 percent confidence interval from $-0.8$ to 3.2. The data do not distinguish the effect from zero, and they are also compatible with an effect as large as 3." The interval shows what the study could and could not exclude.

The pattern in all four: replace the adjective by the number or the definition behind it. An adjective lets the reader choose the meaning. A number does not.
:::

## Following a fifty-minute lecture {#lecture}

A lecture in mathematical statistics moves faster than you can write, in a language that costs you effort. You cannot fix this by concentrating harder for fifty minutes. You fix it by deciding in advance what to catch and what to let go.

### Before: fifteen minutes that change the hour

- **Read the statement of the main result**, not the proofs. If notes or slides are available, find the two or three theorems and read them with the anatomy table: objects, assumptions, conclusion.
- **Make a notation list.** Write down each symbol and its meaning on one page. In the lecture you will not have time to wonder what $\mathcal{F}$ is.
- **Prepare one question.** Choose an assumption and write: "Where is this used?" If the lecture answers it, cross it out. If not, you have a question ready.

### During: catch the structure, not the sentences

Lecturers announce the structure with fixed phrases called **signposts**. They tell you what kind of sentence is coming.

| You hear | It means | Do this |
|---|---|---|
| "The goal today is ..." / "What we want to show is ..." | The destination | Write it at the top of the page |
| "Recall that ..." / "As we saw last time ..." | Old material, needed now | Note the name. Look it up later if needed |
| "The key idea is ..." / "The point is ..." / "The trick is ..." | The one step that is not routine | Write the whole sentence. Mark it with a star |
| "Here is where we use ..." | An assumption enters | Write the assumption in the margin beside this line |
| "It is not hard to see that ..." / "One can check ..." | A step is being skipped | Write "(skipped)" and continue |
| "Note that ..." / "Observe that ..." | A fact needed two lines later | Write it |
| "In other words ..." / "That is to say ..." | The same thing again, more simply | Listen. This is your second chance |
| "On the other hand ..." / "However ..." | A limitation or a contrast | Write it. Limitations are examined |
| "Roughly speaking ..." / "Morally ..." | Intuition, not a statement | Wavy underline |
| "To summarise ..." / "The takeaway is ..." | The lecturer's own summary | Write it word for word |
| "Any questions?" | A pause of about three seconds | Ask the question you prepared |

A page of notes with a fixed layout makes this manageable. Draw it before the lecture starts.

```text
+------------------+-----------------------------------------------+
| ASSUMPTIONS      |  Date, topic, goal of the lecture             |
| (as they are     +-----------------------------------------------+
|  spoken)         |  MAIN LINE                                    |
|                  |  statement of each result, in symbols         |
| 1. independent   |  * key idea of each proof, one sentence       |
| 2. bounded       |  (skipped) where a step was left out          |
| 3. ...           |  ~~~ under anything said "roughly"            |
|                  |                                               |
+------------------+-----------------------------------------------+
| QUESTIONS        |  SUMMARY (write within one hour, 3 sentences) |
| ? where is 2     |  1. What was shown                            |
|   used           |  2. Under which assumptions                   |
| ? const depends  |  3. What it is good for                       |
|   on d           |                                               |
+------------------+-----------------------------------------------+
```

The left column is the important one. Assumptions are spoken once and used silently for the rest of the hour. If they are in the margin, you can check each step against them.

**When you are lost**, and you will be, do not try to recover the lost step. Leave a gap, write the *next* statement that the lecturer puts on the board, and continue from there. A mathematical lecture restarts every time a new statement begins. A student who keeps struggling with minute 12 misses minutes 13 to 20 as well.

### After: one hour, three sentences

Within an hour of the lecture, fill the summary box: what was shown, under which assumptions, what it is good for. Then fill the gaps you marked "(skipped)" from the notes or with a classmate. The three sentences are worth more than a clean copy of the board. They are also what you would say if someone asked, "What was the lecture about?"

### Practice: an assumption hunt

Read the passage once at speaking pace. Then do the exercise below it without looking back more than once.

:::note Practice passage 2 (written for practice)
"So today the goal is a bound for the sample mean that holds for every n, not just in the limit. Recall that last time the central limit theorem gave us a normal approximation, but said nothing about a fixed sample size. So. Let X one through X n be independent. I am not assuming they have the same distribution. What I do need is that they are bounded, say each X i takes values in the interval from zero to one. Write X bar for their average and mu for the expectation of X bar. Then for every t greater than zero, the probability that X bar deviates from mu by at least t is at most two exp of minus two n t squared. This is Hoeffding's inequality. The key idea of the proof is to bound the moment generating function of each bounded variable, and here is where we use independence: the moment generating function of the sum factorises into a product. Roughly speaking, bounded variables behave like Gaussians with variance at most one quarter. Note that nothing here depends on the dimension or on the particular distribution. On the other hand, if the variables are unbounded, even with finite variance, this argument breaks down, and one needs a different condition on the tails. In other words: independence plus boundedness gives exponential concentration at every sample size."
:::

:::exercise Assumption hunt
From passage 2, without the text in front of you if you can: (a) List every assumption, and for each say whether the lecturer said where it is used. (b) List one thing the lecturer explicitly did *not* assume. (c) Write the conclusion in symbols. (d) Which sentence is intuition and not a statement? (e) Write the three-sentence summary. (f) Write one question you could ask.
---solution---
(a) Two assumptions. *Independence*: the lecturer said where it is used ("here is where we use independence: the moment generating function of the sum factorises"). *Boundedness in $[0,1]$*: used to bound the moment generating function of each variable ("the key idea"). The positivity of $t$ is a range for a parameter, not an assumption on the data.

(b) Identical distribution: "I am not assuming they have the same distribution." Also not assumed: anything about the dimension or the shape of the distribution.

(c) For every $t > 0$: $\ \mathbb{P}\big(|\bar X - \mu| \ge t\big) \le 2\exp(-2nt^2)$, where $\mu = \mathbb{E}\bar X$.

(d) "Roughly speaking, bounded variables behave like Gaussians with variance at most one quarter." The words "roughly speaking" mark it. It explains why the exponent has the form it has, and it is not a claim you can cite.

(e) One version: "Hoeffding's inequality bounds the probability that the average of $n$ variables deviates from its mean by at least $t$ by $2\exp(-2nt^2)$. It needs independence and values in $[0,1]$, and not identical distributions. Unlike the central limit theorem it holds at every sample size, and it fails as an argument for unbounded variables."

(f) Possible questions: "If the variables take values in an interval from a to b, how does the bound change?" (consequence), "Is boundedness necessary, or is there a weaker condition on the tails?" (assumption), "Could we see the bound for n equal to 100 and t equal to 0.1?" (example). The passage itself invites the second one with "one needs a different condition on the tails" ([Exponential bounds](highdim.html#exponential)).
:::

The next widget lets you remove assumptions from a statement and watch the conclusion fail. The statement is the law of large numbers: if $X_1, X_2, \dots$ are independent and identically distributed with a finite mean, then their running average converges to that mean almost surely.

:::widget eng-hunt Remove an assumption and watch the conclusion
Simulated sequences, five of them, with mean 1 when all assumptions hold. Press "Remove: independent" and read the status line: the five averages become five flat lines at different heights, and a triangle marks one that lies above the frame. Then remove "identically distributed": the target itself moves. Then "finite mean": the averages never settle. Each button suggests a different question.
:::

The same experiment in code, with a normal distribution and a Cauchy distribution, both centred at 1.

```python run title="An average that settles and one that does not"
r = np.random.default_rng(2027)
normal, cauchy = 1 + r.standard_normal(1_000_000), 1 + r.standard_cauchy(1_000_000)
for n in (100, 10_000, 1_000_000):
    print(f"n = {n:9,d}   average of normal: {normal[:n].mean():6.3f}   average of Cauchy: {cauchy[:n].mean():7.3f}")
```

Say it aloud: "The normal average converges to one. The Cauchy average does not converge, because the Cauchy distribution has no mean." The Cauchy average at a million observations is no more reliable than at a hundred. Another seed gives quite different values.

One caution about the widget. It shows that the conclusion *can* fail when an assumption is removed. It does not show that each assumption is necessary in the stated form. The law of large numbers also holds under weaker conditions than full independence, for example. "Is this assumption necessary, or only convenient for the proof?" is one of the best questions you can ask.

:::quiz
Twenty minutes into a lecture you realise that you did not understand the last three lines of a proof. The lecturer says "So that proves the lemma" and starts writing "Theorem 2". Which response serves you best?
- [ ] Reread your notes of the last three lines until they make sense. :: While you reread, the statement of Theorem 2 passes, and you lose the one thing you most need from the next ten minutes.
- [ ] Stop writing and listen, hoping the proof will be repeated. :: Proofs are rarely repeated. Without notes of the new statement you will be lost twice.
- [x] Mark the gap, write down the statement of Theorem 2 with its assumptions, and return to the gap after the lecture or in a question. :: A new statement is a restart point. Its assumptions and conclusion can be understood without the lost proof, and the gap can be filled later.
- [ ] Interrupt at once to ask for the last three lines again. :: Asking for a whole passage to be repeated costs everyone time and often does not help. A specific question about one step, at the next pause, works better.
:::

## Asking a question that gets an answer {#asking}

Many visiting students never ask a question in a lecture. The reasons are understandable: fear of bad English, fear that the question is stupid, a habit of not interrupting a teacher. Customs differ between lecturers, so find out on the first day whether questions are welcome during the lecture or at the end. In many small classes they are welcome at any time, and a lecturer may read silence as "everybody follows". A short, specific question helps the whole room.

A good question has three properties. It is **anchored**: it says which line or which object it is about. It is **narrow**: it can be answered in a sentence or two. And it shows **what you already understood**, so the answer can start from there.

Compare:

- "I don't understand." (No anchor. The lecturer must guess.)
- "Can you explain the proof again?" (Too wide.)
- "In the second line, where does the factor of two come from?" (Anchored and narrow.)

### Four kinds of question

Almost every useful question in a theory lecture is one of four kinds, and each kind points at one part of the statement.

| Kind | Points at | Pattern | Example |
|---|---|---|---|
| **Clarifying** | notation, objects | "When you write ..., do you mean ...?" / "Is ... the same as ...?" | "Is n the number of observations or the dimension?" |
| **Assumption** | conditions | "Where do we use ...?" / "Is ... necessary?" / "What happens if ... fails?" | "Where does the proof use independence?" |
| **Example** | the whole statement | "Could you give an example where ...?" / "What does this look like for ...?" | "What does the bound give for a fair coin and n equal to 100?" |
| **Consequence** | the conclusion | "Does this imply ...?" / "How does ... scale with ...?" / "Is the rate optimal?" | "Does this tell us how many samples we need?" |

:::widget eng-question Build a question from the part you did not understand
Pick a statement, then press the four kinds of question in turn and watch which box of the statement each one points at. Read every finished question aloud. Then change the opening: the words before the colon change, and the question itself does not need to.
:::

The pattern "a short opening, then the question" is worth memorising, because the opening buys you a second to form the sentence.

### Interrupting politely

| Situation | What you can say |
|---|---|
| To get attention | "Excuse me, could I ask a question?" / "Sorry, a quick question." |
| You missed something on the board | "Sorry, what is the exponent in the last line?" / "Could you scroll back for a moment?" |
| You did not hear | "Sorry, could you say the last condition again?" |
| The pace is too fast | "Could you go through that last step once more, a little more slowly?" |
| You want to check your understanding | "Just to check: so the bound does not depend on the dimension?" |
| You think there is a mistake | "Should that be a minus sign in the exponent?" (a question, not an accusation) |
| The answer did not help | "Thank you. I think my question was a bit different: ..." |
| You need more time than the lecture allows | "Could I ask you about this after class?" |

"Just to check: so ..." deserves special mention. You state what you understood, as a question. If you are right, the lecturer says "yes, exactly" and you have lost five seconds. If you are wrong, you find out at once. It is the cheapest question there is, and it works even when you could not form any other.

"Should that be ...?" is the polite form for a suspected error on the board. Lecturers make sign errors, and they are glad to have them caught early. Say what you expected, and let the lecturer decide.

### Practice dialogues

Read these aloud with a partner, then exchange roles. They were written for practice.

:::note Dialogue 1: a clarifying question
**Lecturer:** ... so the risk of the estimator is of order d over n.

**Student:** Excuse me, a quick question. Is d the number of parameters here, or the dimension of the data?

**Lecturer:** Good point, in this model they are the same. In general I mean the number of parameters.

**Student:** Thank you.
:::

:::note Dialogue 2: an assumption question
**Lecturer:** ... and that completes the proof. Any questions?

**Student:** Yes. Where did we use that the noise is Gaussian? I saw that we used mean zero, but I did not see the Gaussian part.

**Lecturer:** In the third line, where I wrote the tail bound. For that step sub-Gaussian noise would be enough.

**Student:** So the result holds for bounded noise as well?

**Lecturer:** Yes, with a different constant.
:::

:::note Dialogue 3: checking understanding, and being wrong
**Student:** Just to check: so with ten times as many observations, the interval is one tenth as long?

**Lecturer:** Not quite. The width goes like one over root n, so with ten times the data the interval is about one third as long.

**Student:** I see. One over root ten. Thank you.
:::

:::note Dialogue 4: after class
**Student:** Excuse me, Professor Lee, do you have two minutes? I have a question about today's lecture.

**Lecturer:** Sure.

**Student:** In the consistency proof you said "under regularity conditions". I looked in the notes and found three conditions. Is the one about the parameter being in the interior really needed? In my project the parameter is a variance, and its true value may be zero.

**Lecturer:** That is exactly the case where it matters. Come to office hours on Thursday and bring the model.

**Student:** Thank you, I will.
:::

```python run title="Ten times the data"
for n in (100, 1000):
    print(f"n = {n:4d}   95% interval for a mean, standard deviation 1: plus or minus {1.96 / np.sqrt(n):.3f}")
print("ratio of the two widths:", round(float(np.sqrt(100 / 1000)), 3))
```

Say it aloud: "With ten times as many observations the interval is about one third as long, not one tenth."

In Dialogue 3 the student was wrong, and nothing bad happened. In Dialogue 4 the student did three things right: asked whether the lecturer had time, quoted the lecturer's own words, and said why the question mattered.

:::quiz
A lecturer writes: "Assume the $X_i$ are independent with mean $\mu$ and sub-Gaussian with parameter $\sigma$. Then with probability at least $1 - \delta$, $\bar X_n - \mu \le \sigma\sqrt{2\log(1/\delta)/n}$." You do not know the word "sub-Gaussian". Which question is the most useful to ask at this moment?
- [ ] "I don't understand this theorem." :: There is no anchor. The lecturer cannot tell whether the problem is a word, the inequality or the whole topic.
- [ ] "Can you prove it?" :: The proof is probably coming next. The question does not address what blocks you, which is one word in the assumption.
- [x] "What does sub-Gaussian mean here? Is a bounded variable an example?" :: It is anchored on one word, narrow, and offers a guess. The answer (roughly, tails that fall at least as fast as those of a Gaussian, made exact by a condition on the moment generating function; yes, bounded variables qualify) unlocks the rest of the statement.
- [ ] "Is this on the exam?" :: It does not help you follow the next ten minutes, and it is poorly received in the middle of a statement.
:::

:::quiz
You believe the lecturer has written $\exp(2nt^2)$ on the board where it should be $\exp(-2nt^2)$. A probability bound larger than 1 would be useless. Which sentence is appropriate?
- [ ] "That is wrong." :: It may be right and you may have misread. A flat statement gives the lecturer nothing to check and sounds like an accusation.
- [ ] Say nothing and correct it in your notes. :: If you are right, the whole class copies the error. If you are wrong, you have now introduced an error into your own notes.
- [ ] "I think you made a mistake somewhere in the proof." :: "Somewhere" has no anchor. The lecturer must search the whole board.
- [x] "Should there be a minus sign in the exponent of the last line? Otherwise the bound grows with n." :: It is anchored, it is a question, and it gives the reason for your doubt. The lecturer can confirm in two seconds.
:::

:::exercise Turn confusion into questions
For each situation, write one question of the stated kind. Keep each under 25 words and anchor it.

1. The lecturer writes $\hat f = \arg\min_{f\in\mathcal F}\frac1n\sum_i \ell(f(x_i), y_i)$ and you do not know what $\mathcal F$ is. (Clarifying)
2. A theorem assumes that the loss is bounded in $[0,1]$. Your project uses squared error, and your outcomes are not bounded. (Assumption)
3. The lecturer states "the excess risk is at most $C\sqrt{\log|\mathcal F|/n}$ with high probability". (Consequence)
4. The lecturer defines a "convex" function with a formula and moves on. (Example)
---solution---
One good answer for each. Many others are possible.

1. "What is script F in the arg min: the set of all functions, or a fixed class that we choose?" The usual answer is a class chosen before seeing the data, the hypothesis class, and the theory depends on its size.
2. "The theorem assumes a bounded loss. What changes for squared error, which is unbounded?" This is an assumption question that states why you care. A typical answer: bound both the outcomes and the predictions, or use a condition on the tails.
3. "Does the constant C depend on delta, and how does the number of observations needed grow with the size of the class?" The first half finds what "high probability" hides. The second reads the scaling: for a fixed accuracy and a fixed $\delta$, the $n$ that is needed grows like $\log|\mathcal F|$, so doubling the class adds a fixed number of observations ([A finite-class guarantee](risk.html#bound)).
4. "Could you give one function that is convex and one that is not, for comparison?" A contrast pair is the fastest way to make a definition concrete.

Check your own versions against three tests. Is there an anchor (a symbol, a line, a word the lecturer used)? Could the lecturer answer in two sentences? Does the question show what you already know? A question that passes all three is a good question, whatever its grammar.
:::

## Reading an abstract and a theorem {#reading}

Before a course abroad you may be given papers or lecture notes. The same anatomy works for reading, with one addition: read in passes, and decide after each pass whether to continue.

### An abstract in four moves

Most abstracts in statistics and machine learning make four moves in the same order: the **problem**, the **gap** in what is known, the **contribution**, and the **evidence**. The abstract below was written for practice. It does not describe a real paper. Its topic, permutation importance, is explained in [Which feature does the model use?](week5.html#importance).

:::note Practice abstract (written for practice)
"(1) Permutation-based measures of feature importance are widely used to interpret prediction models. (2) However, when features are dependent, permuting one feature creates combinations of values that are rare or impossible in the data, and little is known about how this affects the resulting importance scores. (3) We show that, for a linear model under squared error loss whose error is uncorrelated with the feature, the permutation importance of a feature equals twice its squared coefficient times its variance, whatever the correlation between features, and we propose a conditional variant that respects the dependence between features. (4) In simulations and on three public datasets, the conditional variant ranks correlated features more stably across resamples, at the cost of wider uncertainty for each score. (5) Our results suggest that marginal permutation importance should be reported together with a measure of feature dependence."
:::

| Sentence | Move | Signal words | What to ask |
|---|---|---|---|
| (1) | Problem | "are widely used" | Do I care about this problem? |
| (2) | Gap | "However", "little is known" | Is the gap real, or only claimed? |
| (3) | Contribution | "We show that", "we propose" | What exactly is proved, and under which assumptions? |
| (4) | Evidence | "In simulations and on ... datasets" | How strong is the evidence? What was the cost? |
| (5) | Implication | "Our results suggest" | Is this a result or a recommendation? |

Now read the verbs. "We show that" in (3) announces a theorem, and its assumptions are in the same sentence: *a linear model, squared error loss, an error uncorrelated with the feature*. "We propose" announces a method, with no claim yet that it is good. In (4), "more stably" is a comparison from experiments, and "at the cost of" admits a disadvantage. In (5), "suggest" and "should" mark an opinion that goes beyond the results. These verbs tell you what kind of evidence to expect. They do not replace checking the theorem or the experiment.

### A theorem in three passes

**Pass 1: the shape (one minute).** Do not read the formulas. Find "Let", "Suppose", "Then". Count the assumptions. Read the conclusion's verb: equals, is at most, converges?

**Pass 2: the content (five minutes).** Read each symbol and say it aloud. For every assumption, write one object that satisfies it and one that does not. For the conclusion, put in numbers: what does the bound give for $n = 100$?

**Pass 3: the limits (as long as it takes).** Ask the four questions of the previous section of yourself. Where is each assumption used? What is a small example? What follows from it? What does the statement *not* say?

Try pass 2 on Hoeffding's inequality with numbers. For $n = 100$ and $t = 0.1$: $2\exp(-2 \cdot 100 \cdot 0.01) = 2e^{-2} \approx 0.27$. So the average of 100 independent variables with values in $[0,1]$ is within 0.1 of its mean with probability at least 0.729. For $n = 1000$: $2e^{-20} \approx 4 \times 10^{-9}$. Two numbers have told you more about the theorem than a second reading of its proof would.

:::quiz
An abstract says: "We prove that our estimator is minimax optimal up to logarithmic factors, and we observe that it outperforms the baseline on four of five benchmarks." Which reading is accurate?
- [ ] The estimator is the best possible, and it is better than the baseline on all realistic data. :: "Up to logarithmic factors" allows the rate to be worse than optimal by powers of $\log n$, and "four of five" reports one benchmark on which it was not better.
- [x] There is a theorem about the worst-case rate, exact except for constants and powers of $\log n$, and separate experimental evidence: better on four of five benchmarks, without saying whether the fifth was a tie or a loss. :: "We prove" and "we observe" mark two different kinds of support. The first is a statement about rates, and the second is about five specific datasets.
- [ ] The estimator was tested on five benchmarks and the theory is still a conjecture. :: "We prove" announces a theorem, not a conjecture. A conjecture would be marked with "we conjecture" or "we expect".
- [ ] The logarithmic factors make the result useless. :: Logarithmic factors grow slowly and are often accepted. Whether they matter depends on the sample size, and it is a fair question to ask.
:::

## Two minutes, and an email {#speaking}

### A two-minute summary

In a reading group, in office hours, or when a classmate asks what a paper is about, you need to say the essential content in about two minutes. That is roughly 250 words. Use a fixed order so that you do not have to plan the structure while speaking.

1. **The question** (one sentence). "The paper asks how many observations are needed to ..."
2. **The setting** (one or two sentences). "They consider ... and assume ..."
3. **The main result** (two sentences, with one number or rate). "They show that ... The rate is ..."
4. **The idea** (one or two sentences). "The key step is ..."
5. **The limits** (one sentence). "The result needs ..., and it does not cover ..."
6. **Your view or question** (one sentence). "What I do not understand yet is ..."

Step 5 is the one that shows you read carefully. Step 6 turns a report into a conversation.

Useful sentence openings: "The main result is that ...", "Under the assumption that ...", "In contrast to earlier work, ...", "The proof relies on ...", "This does not apply when ...", "One limitation is that ...", "I was surprised that ...".

:::exercise A two-minute summary of passage 2
Write a summary of passage 2 (the Hoeffding lecture) in the six steps, in at most 130 words. Then say it aloud and time yourself: the target is under one minute.
---solution---
One version, 126 words:

"The lecture asks how far a sample mean can be from its expectation at a fixed sample size, not just in the limit. The setting is n independent variables with values between zero and one. They need not have the same distribution. The main result is Hoeffding's inequality: the probability that the mean deviates by at least t is at most two exp of minus two n t squared, so for a fixed deviation it falls exponentially in n. The key step is to bound the moment generating function of a bounded variable and to use independence to factorise the moment generating function of the sum. The argument needs boundedness and does not cover unbounded variables. I would like to know which tail condition replaces boundedness."

Check your own version against the six steps: a question, a setting with its assumptions, a result with its rate, one idea, one limit, one open point. Notice what the model leaves out: the history, the definition of a moment generating function, and every step of the proof. A summary is defined by what it omits. If yours ran over a minute, cut the setting, not the limit.
:::

### An email to a professor

You will write to lecturers: to ask about a result, to arrange a meeting, to request a deadline. Academic emails in English are shorter and more direct than many students expect. A good one can be read in twenty seconds and answered in one line.

| Part | Guideline | Example |
|---|---|---|
| Subject | Specific. Include the course. | "STAT lecture 4: question about the constant in Hoeffding's bound" |
| Greeting | "Dear Professor *family name*," unless told otherwise | "Dear Professor Lee," |
| Who you are | One sentence, only the first time | "I am a visiting student from NSYSU in your summer course." |
| The request | First or second sentence. One request per email | "I have a short question about Tuesday's lecture." |
| The detail | What you understood, where exactly you are stuck | "On slide 12, the bound has a factor 2. I can derive the bound without it for the one-sided event, but not ..." |
| What you tried | One sentence | "I checked the notes and the textbook's Section 2.2." |
| The ask, again | Make a reply easy | "Is the factor from the union of the two tails?" |
| Close | Thanks, name | "Thank you for your time. Best regards, *your name*" |

A complete example:

```text
Subject: Summer course, lecture 4: factor 2 in Hoeffding's inequality

Dear Professor Lee,

I am a visiting student from NSYSU in your summer course, and I have a
short question about Tuesday's lecture.

On slide 12, the two-sided bound has a factor of 2 in front of the
exponential. I can derive the one-sided bound exp(-2nt^2) from the notes,
but I am not sure where the 2 comes from. Is it from applying the
one-sided bound to both tails and adding the two probabilities?

Thank you for your time.

Best regards,
Mei Lin
```

Things to avoid: a subject line that says only "Question"; a long apology for your English; several unrelated questions in one message; "Please reply as soon as possible"; attaching a photo of the board with "I don't understand this". If a question needs more than five sentences, ask for a meeting: "Could I come to your office hours to discuss this?"

:::quiz
Which opening of an email to a lecturer is the most likely to get a quick, useful reply?
- [ ] "Dear Sir, I am very sorry to disturb you. My English is poor. I have many questions about the lecture and I hope you can kindly help me to understand everything." :: It has no specific question, apologises at length and asks for "everything". The lecturer cannot answer it in a line and may put it aside.
- [x] "Dear Professor Lee, I have a short question about lecture 4. On slide 12, is the factor 2 in the bound from adding the two one-sided tails?" :: The request is in the first sentence, the anchor is exact, and the question can be answered with "Yes". It also shows what the student already worked out.
- [ ] "Hi, I don't get slide 12, can you explain? Thanks" :: It is too informal for a first message, and "explain slide 12" is too wide. The lecturer does not know which part is unclear.
- [ ] "Dear Professor, please reply as soon as possible because the homework is due tomorrow." :: It makes a demand without a question, and urgency created by the student's own timing is not persuasive.
:::

## Common mistakes {#mistakes}

| Mistake | Why it hurts | Do this instead |
|---|---|---|
| Copying formulas and missing spoken assumptions | The board shows the conclusion. The conditions were said aloud | Keep an assumptions column and fill it first |
| Hearing "significant" as "important" | A tiny effect can be significant in a huge sample | Ask for the effect size and its interval |
| Hearing "almost surely" as "probably" | It means probability exactly 1 | Compare with "with probability at least $1-\delta$" |
| Accepting "with high probability" without a number | It may mean $1-\delta$ or "tends to 1" | Ask: "How does the bound depend on delta?" |
| Reading $O(1/n)$ as a number | The constant is unknown | Ask: "Constant with respect to what?" |
| Treating "roughly speaking" as a theorem | Intuition is not a citable statement | Wavy underline; find the exact version |
| Applying an asymptotic result at small $n$ | "As n tends to infinity" promises nothing at $n = 30$ | Ask for a finite-sample version or simulate |
| "No significant difference" as "no difference" | Absence of evidence is not evidence of absence | Report the interval |
| Struggling with a lost step during the lecture | The next statement passes unseen | Mark the gap; restart at the next statement |
| "I don't understand" as a question | No anchor, nothing to answer | Name the line and what you expected |
| Staying silent because of grammar | The question matters more than the grammar | "Just to check: so ...?" |
| A long email with several requests | Hard to answer, easy to postpone | One request, in the first two sentences |

:::quiz
A lecturer says: "For n large enough, the estimator is approximately normal, so the usual interval has coverage close to 95 percent." Your sample has 40 observations from a strongly skewed distribution. Which question addresses the right issue?
- [ ] "Is the estimator consistent?" :: Consistency is about convergence to the target as $n$ grows. The issue here is the quality of an approximation at a fixed, small $n$.
- [ ] "Is 95 percent significant?" :: This mixes two terms. A confidence level is not tested for significance.
- [x] "How large does n need to be for the approximation? Is there a finite-sample guarantee, or should I check the coverage by simulation for n equal to 40?" :: "For n large enough" is an asymptotic statement with no number. Asking for a finite-sample result or a simulation is the direct way to learn whether it applies to 40 skewed observations.
- [ ] "Is the normal distribution robust?" :: Robustness is a property of procedures with respect to assumptions, not of a distribution. The question has no clear meaning.
:::

## Key terms {#terms ref}

:::cards
- Signpost :: A fixed phrase that announces what kind of sentence follows: "the key idea is", "recall that", "on the other hand".
- "Let ... be" :: Names objects, and often restricts them at once ("let X be i.i.d."). Note every restriction.
- "Suppose" / "provided that" :: Introduces an assumption. Write it in the margin: it will be used silently later.
- "Then" :: Marks the start of the conclusion of a theorem.
- Necessary / sufficient :: $A$ is sufficient for $B$ if $A \Rightarrow B$, and necessary for $B$ if $B \Rightarrow A$.
- Significant :: A test rejected the null hypothesis at a stated level. It does not mean large or important.
- Bias :: $\mathbb{E}\hat\theta - \theta$: how far the average of an estimator over samples is from its target.
- Risk :: Expected loss, $\mathbb{E}\,\ell(f(X),Y)$. Not danger.
- Consistent :: An estimator that converges in probability to its target as $n \to \infty$.
- Efficient :: Having the smallest attainable variance in a stated class of estimators, such as unbiased ones. Ask: statistical or computational?
- Confidence :: A long-run property of an interval procedure over repeated samples, not a probability for one computed interval.
- Robust :: Little affected when a stated assumption fails. Always ask: robust to what?
- A sample / samples :: Statistics: a sample is the whole dataset of $n$ observations. Machine learning: often each observation is a sample.
- Almost surely :: With probability exactly 1. Not a hedge.
- With high probability :: With probability at least $1-\delta$, or tending to 1. Ask which, and how the bound depends on $\delta$.
- Up to constants :: At most $C$ times the stated rate, for a constant $C$ that does not depend on $n$. Ask what it depends on.
- Without loss of generality :: Only a special case is proved, and the general case is claimed to follow by an easy step. Find that step.
- "Roughly speaking" / "morally" :: Marks intuition. The sentence is a guide, not a statement you can cite.
- Asymptotic :: A statement about the limit $n \to \infty$. It gives no guarantee at any particular finite $n$.
- Anchored question :: A question that names the line, symbol or word it is about, so it can be answered in a sentence.
- "Just to check: so ...?" :: States your understanding as a question. The cheapest way to find out whether you followed.
- Four moves of an abstract :: Problem, gap, contribution, evidence. The verbs "show", "propose", "observe", "suggest" mark the strength.
:::
