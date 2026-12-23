# Week 6: Counterexamples and proof

You have built analyses that run, checked data contracts, simulated uncertainty and tested models on held-out data. This week you will ask a different question: can a claim fail even if all your examples pass? You will learn to express a claim precisely, search for a counterexample with Hypothesis and Z3, and read and write small machine-checked proofs in Lean. You will also learn to inspect the statement of a theorem and the assumptions behind it. Keep your project open while you read.

**If you have thirty minutes after the lectures**, reread [the ladder](#ladder), [Z3](#z3) and [Lean](#lean). The sections marked *Optional* go beyond the lecture.

### What you still learn when an AI can do it

| Be able to do it yourself | Be able to read it | Give it to an AI |
|---|---|---|
| look for a counterexample | a property test | many random inputs |
| read the statement of a theorem | a question to Z3 | translating a rule into Z3 |
| say what the claim is about | a short Lean proof | finding the proof |

A machine can check a proof. You check that it proves what you wanted.

## The ladder of certainty {#ladder mon}

Imagine that you have written a function to combine the mean counts from separate groups of hours. You test it on groups of equal size and it gives the correct answer. You send the function to a colleague, who uses it with groups of different sizes. The answer is wrong, but the script runs and the result looks entirely reasonable. Your original examples were real computations. The problem was the claim you made about them.

Here is a small version of the experiment. The lists are invented counts. You can compute the mean of the combined observations directly, then compare it with the average of the group means.

```python run
from statistics import mean
def combine(x, y):
    return (mean(x) + mean(y)) / 2

for x, y in [([4, 8], [10, 14]), ([4], [10, 14])]:
    print(x, y, "group means:", combine(x, y),
          "pooled:", mean(x + y))
```

The implementation gives each group equal weight. The pooled mean gives each observation equal weight. When you change group size, you change the contribution each observation should make to the pooled result. The mistake is quite easy to make in data science because a summary table may contain only group means, and the original observations may no longer be available.

Write down the domain before checking a claim. For example, take nonempty finite lists of real numbers and assume arithmetic is exact. If the group sizes are $m$ and $n$ and their means are $u$ and $v$, the pooled mean is

$$\frac{mu+nv}{m+n}.$$

The difference from $(u+v)/2$ is $(m-n)(u-v)/(2(m+n))$. The equal-weight expression is correct exactly when the group sizes agree or the group means agree. This derivation depends on the denominators being positive. With missing observations, you need to decide which observations enter each of the sums and counts before applying the identity.

The same weighting issue occurs in the bridge snapshot. Compare the weekday and weekend means at a fixed hour, giving each recorded observation equal weight in the pooled calculation.

```python run
from src.bridge import load_hourly
d = load_hourly()
h = d[(d.timestamp.dt.year == 2025) & (d.timestamp.dt.hour == 8)].copy()
g = h.groupby(h.timestamp.dt.day_of_week < 5)["total"].agg(["sum","count","mean"])
print(g.round(2))
print("Equal group weight:", round(g["mean"].mean(), 2))
print("Observation weight:", round(g["sum"].sum()/g["count"].sum(), 2))
```

The Boolean group key is true for Monday through Friday. The group count excludes missing readings. A mean of means answers a question about equally weighted group categories; the weighted mean answers a question about equally weighted recorded hourly observations. Neither can establish how changing weekday travel behaviour would affect traffic causally.

Each rung of the following ladder answers a different question. For a universal claim, a single valid counterexample ends the search for a proof of that claim. If you find none, the meaning of the result depends on the method.

| Method | What you learn | Cost and limitation |
|---|---|---|
| One example | The claim holds or fails at that input | Cheap, may miss a different input |
| Many examples | The claim holds on the inputs tried, or you have a witness of failure | Coverage depends on how you select inputs |
| Property test | A generated family of inputs is tested against a stated invariant | Needs a useful strategy and a correct test oracle, finite search |
| Solver | Satisfiability of formal constraints, when a definite answer is returned | Requires a faithful encoding and may be expensive or inconclusive |
| Proof | A proposition follows from the definitions and assumptions in a formal system | Requires a suitable statement and proof |

An invariant is a property you expect to remain true across a specified collection of inputs or operations. An oracle in testing is a rule for deciding whether the observed result is acceptable. For the pooled mean, recomputing from the original list is a useful oracle. Checking that the result falls between the smallest and largest observations is much weaker. The wrong equal-weight formula also has that property.

:::widget w6-ladder Change the group sizes
The grid shows where equal-weight pooling fails for each pair of group sizes. Move the second group mean to match the first, or increase the number of balanced examples tested, and compare sampled checks with the full failure region.
:::

The methods complement one another. Before spending an afternoon proving a complicated identity, try to break it with an easy example. When a property test finds a witness, keep it as a regression test, meaning a test that will fail if the same defect returns. If a solver finds a witness, try it in the actual program. If you prove a theorem, compare the definitions with the program you intend to use.

A test can be exhaustive if the input domain is finite and small enough. In that case, with a correct oracle and correct enumeration, checking every possible input can establish the property over that domain. The size of a list is usually unbounded, even if each list element belongs to a finite set. Testing every list up to a chosen length leaves longer lists outside the experiment.

:::predict You tested the pooling formula on every pair of equal-size nonempty groups from a small domain. Can a solver still find a counterexample?
Yes, if the solver permits unequal sizes and unequal group means. The test covered a restricted domain. Even exhaustive work within that domain says nothing directly about an input outside it.
:::

:::quiz
You checked the pooling formula on lists of equal length drawn at random and found no error. Which conclusion follows?
- [ ] The probability the claim is true is high. :: You have supplied no probability model for the truth of mathematical claims.
- [x] No counterexample was found in that sample. :: This describes the evidence without extending it to unexplored inputs.
- [ ] The test proves the claim. :: Unless coverage is exhaustive or a separate argument applies, other inputs remain.
- [ ] The claim is false. :: The samples contain no witness of failure, so you cannot infer falsity from the absence of a proof.
:::

:::quiz
For groups [4] and [10, 14], which oracle detects the equal-weight pooling error?
- [ ] The result is numeric. :: Both formulas return numbers, even when unequal group sizes make their results differ.
- [ ] The result is between the group means. :: Both formulas satisfy this property in exact arithmetic.
- [x] The result agrees with a direct mean of all observations. :: This compares the intended quantity with the implementation.
- [ ] The result does not change when you run the function again. :: Repeatability only checks stability; the same incorrect weighting returns the same wrong answer each time.
:::

## The logic of a claim {#logic mon}

Your teacher says: "If you miss more than one class, you lose attendance marks." You missed one class and lost marks. Did the teacher break the promise? Many quarrels, and many wrong programs, come from reading an "if" as more than it says. This section makes "if", "for every" and "there is" exact. You know "for every" and "there is" from the definition of a limit.

The sentence says nothing about people who missed one class or none. For them the teacher may have another rule. It would be broken only by a student who missed more than one class and lost nothing.

Before choosing a tool, you need to know which input would make your claim false. A **proposition** is a statement that can be true or false, such as "this row has a missing count". A predicate is a proposition that depends on an input, such as "row $r$ has a missing count". If you have not specified what counts as missing, you have not yet defined the predicate.

An implication $P\Rightarrow Q$ says that whenever $P$ holds, $Q$ holds. It makes a promise only when the premise $P$ holds. In classical logic its truth table is:

```python run
from itertools import product
for p, q in product([False, True], repeat=2):
    print(p, q, "implies", (not p) or q)
```

For example, if a row is a complete, valid count record, then its total equals the sum of its directional columns. If the row is not complete and valid, this implication gives you no information about its total. This is why a contract can pass vacuously when its premise is never satisfied. If you test a contract on a table with no eligible rows, check that your intended population was actually reached.

The **converse** of $P\Rightarrow Q$ is $Q\Rightarrow P$. It is a new claim. A row whose total equals the sum of the directional columns may still contain physically impossible negative counts. The **contrapositive** is $\neg Q\Rightarrow\neg P$, which is classically equivalent to the original implication. A failure of the sum identity disproves the claim that the row is complete and valid under the stated contract. It does not tell you which column is wrong.

Negating an implication gives $P\land\neg Q$. This is the shape of a useful bug report. The premise holds, the promise fails. Include both facts when sending a witness to a colleague.

:::widget w6-logic Explore a truth table
Follow the truth values through the negation and OR gates for implication, converse and contrapositive. Toggle P or Q and find a state where the converse differs.
:::

A **quantifier** tells you how many objects a claim concerns. The universal quantifier $\forall$ means "for every". The existential quantifier $\exists$ means "there exists". To refute $\forall x\in D, P(x)$, you need an $x\in D$ with $\neg P(x)$. To refute $\exists x\in D, P(x)$, you need to establish that every element of $D$ fails the predicate. These are classical logical equivalences.

Order matters. Imagine that for each observed hour you want to choose an appropriate prediction. The statement $\forall h\,\exists c,\;c=y_h$ is true if the count $y_h$ exists in your prediction domain. You can choose a different $c$ for each hour. The statement $\exists c\,\forall h,\; c=y_h$ claims one constant works for all hours. It can fail even when the first statement holds. A much more useful statistical claim would restrict how $c$ is chosen, for example by requiring that a predictor uses only information available before the hour starts.

```python run
counts = [3, 7, 3]
choices = range(min(counts), max(counts) + 1)
print(all(any(c == y for c in choices) for y in counts))
print(any(all(c == y for y in counts) for c in choices))
```

When you negate a quantified statement, change the quantifier and negate its body. For example the negation of $\forall h\exists c, P(h,c)$ is $\exists h\forall c,\neg P(h,c)$. An hour where one choice fails is insufficient, because another choice might work. An hour where every permitted choice fails is a witness. If the domain of hours is empty, the universal statement holds vacuously. If the choices are empty and there is an hour, the existential part fails.

:::quiz
What is the classical negation of "every eligible row passes the check"?
- [x] Some eligible row fails the check. :: Negate the universal quantifier and the predicate within it.
- [ ] Every eligible row fails the check. :: This requires much more than a counterexample.
- [ ] Some ineligible row fails the check. :: An ineligible row violates the premise of the contract, so its failure cannot refute the promise.
- [ ] Some eligible row passes the check. :: A passing eligible row is consistent with every eligible row passing, so it cannot negate the claim.
:::

:::quiz
A review says that for each day there is a threshold that classifies that day's observations correctly. What follows?
- [ ] A common threshold exists. :: The threshold may depend on the day; moving the existential quantifier outside the universal one strengthens the claim.
- [ ] The thresholds generalise to new days. :: The claim concerns only the specified days.
- [ ] The threshold is known before the day starts. :: The existential claim does not specify a procedure or information constraint.
- [x] Each specified day admits at least one threshold. :: The claim allows a separate threshold for each day, so a different witness may be chosen every time.
:::

:::exercise Negate a pipeline contract
Let $P(r)$ mean that row $r$ satisfies the input contract, and $Q(r)$ mean that the output contains exactly one corresponding record. State the negation of $\forall r, P(r)\Rightarrow Q(r)$.
---solution---
The negation is $\exists r, P(r)\land\neg Q(r)$. A valid input row that disappears or produces multiple records is a witness. Here is a computation against a deliberately broken output table.

```python run
import pandas as pd
input_ids = pd.Series([10, 11, 12], name="row_id")
output_ids = pd.Series([10, 10, 12], name="row_id")
multiplicity = output_ids.value_counts().reindex(input_ids, fill_value=0)
print(multiplicity.to_string())
print("Violating identifiers:", multiplicity[multiplicity != 1].index.tolist())
```

The input and output lengths agree, but one identifier is duplicated and another is lost. A malformed input row that disappears is outside the promise. You must also define what correspondence means, for example by retaining a unique input identifier. Comparing total input and output row counts cannot detect a disappearance compensated by a duplicate.
:::

## Generate tests that can surprise you {#hypothesis mon}

A shop promises a discount from \$50. You test the program with \$20 and with \$80, and both are right. The first customer who pays exactly \$50 gets no discount. You did not think of that input, and that is the point: how do you test what you did not think of?

When people write examples by hand, they often choose comfortable values. A list is nonempty, sizes are convenient, and the boundary almost never appears. A property-based test generates inputs from a description called a **strategy**. Hypothesis is a Python library that supports this pattern. It is like a play-tester who never gets tired and tries thousands of strange inputs to break your function. If it finds nothing, that is still not a proof. A strategy specifies the kinds of inputs you permit, and the test states the property each generated input must satisfy.

Here is a reproducible search for a witness against the group mean formula. The integers represent invented nonnegative counts. We restrict sizes and values to keep the witness easy to read. Fractions give exact rational arithmetic, so rounding does not obscure the issue.

```python run
from fractions import Fraction
from hypothesis import find, settings, strategies as st

groups = st.tuples(
    st.lists(st.integers(0, 20), min_size=1, max_size=6),
    st.lists(st.integers(0, 20), min_size=1, max_size=6),
)
def avg(xs):
    return Fraction(sum(xs), len(xs))
def is_wrong(pair):
    x, y = pair
    return (avg(x) + avg(y))/2 != avg(x+y)

config = settings(derandomize=True, database=None, deadline=None)
witness = find(groups, is_wrong, settings=config)
print(witness)
print(is_wrong(witness))
```

The strategy describes two lists separately. A common mistake would be to generate a list of pairs and unzip it. That makes the lengths equal by construction and excludes the failure mode we want. Your strategy is part of the scientific design of a test.

The library attempts to **shrink** a failing input, meaning it searches for simpler inputs that still exhibit the failure. A shorter list or smaller number can help you understand which feature causes the bug. Shrinking is a search procedure. Its result need not be a globally smallest counterexample according to a measure that you invent. It also cannot shrink away a required condition: both lists must stay nonempty.

:::widget w6-shrink Follow a shrinking path
The bars represent individual counts during an illustrative shrinking search. Change the last surviving count and step through the candidates to see whether the failure survives.
:::

Now define the corrected implementation. It uses the size of each group and exact fractions. A property test calls the implementation with generated inputs and compares it against a direct computation. The decorator `@given` supplies inputs to a Python test function.

```python run
from hypothesis import given
def weighted(x, y):
    return (len(x)*avg(x) + len(y)*avg(y))/(len(x)+len(y))

@config
@given(groups)
def test_pool(pair):
    x, y = pair
    assert weighted(x, y) == avg(x+y)

test_pool()
print("Generated pooling checks passed.")
```

Notice the difference between the test and the formula. The formula uses group sizes and group summaries. The expected result is computed directly from the concatenation. If you wrote the same weighted implementation on both sides of the assertion, a shared error could pass. Testing requires an oracle that has some independent basis. With larger software, useful oracles can be slow reference implementations, identities, or relations linking the outputs for transformed inputs.

A property may also be too weak. For a filter, the output length should be at most the input length. A function that returns an empty list for all inputs passes this test. You need to check that each record that satisfies the predicate appears, that no other record appears, and, if the interface promises it, that order and multiplicity are preserved. Distinct record identifiers help when two rows have identical values.

:::quiz
Your strategy generates a list of pairs and unzips it into two groups. Why replace this with independently generated lengths?
- [ ] It guarantees a failing input. :: Independent generation allows equality as well as inequality.
- [ ] It makes the test exhaustive. :: Changing the strategy increases the kinds of cases that can be sampled, while the search still checks finitely many inputs.
- [ ] It eliminates the need for an oracle. :: Generating a pair of lists supplies inputs only; an oracle is needed to identify when the computed result is incorrect.
- [x] It permits unequal sizes, where the bug can appear. :: Restricting lengths to equality would hide this particular defect.
:::

:::quiz
A property test for pooling fails with ([0], [0, 1]). What should you save?
- [ ] Only the number of generated tests. :: This does not allow another person to inspect the failure.
- [x] The witness, the property and the environment needed to rerun it. :: The two lists and the exact comparison allow another person to reproduce the failure independently.
- [ ] A statement that the witness is globally minimal. :: Shrinking searches for simpler failing examples but need not find the global minimum under a chosen complexity measure.
- [ ] Only the corrected implementation. :: If you keep only the correction, a future change may reintroduce the defect without anyone rerunning the failing input.
:::

:::exercise A stronger filter oracle
Write a property test for a function expected to retain positive integers in their original order. Include empty lists and repeated values.
---solution---
```python run
def keep_positive(xs):
    return [x for x in xs if x > 0]

@config
@given(st.lists(st.integers(-10, 10)))
def test_filter(xs):
    expected = []
    for x in xs:
        if x > 0:
            expected.append(x)
    assert keep_positive(xs) == expected
test_filter()
print("Filter checks passed.")
```
The expected list is constructed in order and contains a copy of each qualifying occurrence. A set comparison would lose multiplicity. A length comparison would lose membership. The direct reference is simple enough to inspect, although both functions depend on the same interpretation of positive.
:::

## Z3: search for a counterexample {#z3 wed}

Suppose you want to check a claim about every possible count near a decision threshold. You could enumerate the counts, but a problem with several quantities may have far too many combinations. A satisfiability solver searches for values that obey a collection of constraints. Z3 can handle constraints involving Boolean values, integers, real numbers and other formal theories. A theory specifies the meaning of its operations and objects.

Instead of asking the solver to assert your claim, ask whether its negation can hold. If your claim is $\forall x, A(x)\Rightarrow B(x)$, give the solver $A(x)\land\neg B(x)$. The free constants represent a possible witness.

In words, for the shop: do not ask "is my program right?". Ask "is there an amount for which the rule and the program disagree?". Two answers are possible.

| Answer of the solver | Meaning | For your claim |
|---|---|---|
| `sat` (satisfiable) | "Yes, such a value exists, and here it is." | the claim is **false** |
| `unsat` (unsatisfiable) | "No value satisfies all the conditions." | no counterexample exists for the claim as you wrote it |

`sat` sounds like good news. When you search for a counterexample, it is bad news for the claim. A third answer, `unknown`, means that the solver gave up.

```python run
import z3 as z
x = z.Int("count")
s = z.Solver()
s.add(x >= 0, x <= 100, z.Not((x >= 50) == (x > 50)))
result = s.check()
print(result)
if result == z.sat:
    print(s.model())
elif result == z.unknown:
    print(s.reason_unknown())
```

Here the policy says to include the threshold itself, but an implementation uses a strict comparison. The model is an assignment satisfying the constraints and disagreement. This is an excellent unit test since the boundary value is precisely the one the two rules treat differently. Try to run the real program with this value. If the program never receives it, investigate why before deciding whether the bug matters.

```python run
s = z.Solver()
s.add(x >= 0, x <= 100, z.Not((x >= 50) == (x > 49)))
print(s.check())
```

This time `unsat` means there is no integer in the specified interval where the rules disagree, assuming the solver is correct. It establishes equivalence under the encoded constraints. It does not establish equivalence on every real-valued measurement. If a reading can be fractional, an interval exists between the cutoffs.

```python run
r = z.Real("reading")
s = z.Solver()
s.add(r >= 0, r <= 100, z.Not((r >= 50) == (r > 49)))
result = s.check()
print(result)
if result == z.sat:
    print(s.model())
elif result == z.unknown:
    print(s.reason_unknown())
```

There are three possible check results. A model is available after `sat`. After `unsat`, the negated claim cannot be satisfied in the encoded theory. After `unknown`, the solver has not established either result. A time or resource limit can cause this last outcome. Never convert it to a pass just because no witness was printed. If you receive it, inspect `reason_unknown()`, simplify constraints where justified, or use a smaller search as explicitly limited evidence.

:::quiz
To check whether x >= 50 and x > 50 agree for all nonnegative integer x, what should you assert?
- [ ] The policy alone. :: A satisfying example of the policy says nothing about failures.
- [ ] The negation of validity. :: Negating validity selects inputs outside the stated contract, so a model may fail the policy for irrelevant reasons.
- [x] Validity and the negation of the policy. :: A satisfying assignment then witnesses a failure within the promise.
- [ ] Validity and the policy. :: That may return a good example even if failures also exist.
:::

:::quiz
You get unsat for disagreement between x >= 50 and x > 49 on integers from 0 through 100. What have you established?
- [x] The encoded counterexample cannot occur in that interval. :: The solver excludes disagreements only for the encoded integer interval; fractional readings have different semantics.
- [ ] The actual sensor will always behave as expected. :: The constraints represent numerical comparisons, leaving sensor operation and data quality outside the formal claim.
- [ ] Any implementation of the policy is correct. :: The correspondence between code and constraints needs checking.
- [ ] The solver has timed out. :: A timeout can lead to unknown; unsat is a definite result excluding a witness in the encoded domain.
:::

## When averages change direction {#averages opt}

A colleague reports that a new procedure has improved the success rate in every subgroup. You are asked to write a rule that the overall success rate must also have improved. This sounds like a consequence of the definition of the mean. It can be false when the subgroup weights differ between procedures.

Let each procedure have observations in each of two strata, meaning groups defined by a common characteristic. The rate in a stratum is the number of successes divided by the number of observations. You can compare rates by multiplying across their denominators as long as both denominators are positive. In particular, $a/b>c/d$ is equivalent to $ad>cb$ when $b,d>0$. This lets you express the search using integer counts with no approximate division.

The following solver searches simulated counts with a small upper limit on each denominator. It forces strict improvement within both strata and strict reversal when pooling observations.

```python run
from itertools import product
a,b,c,d,e,f,g,h = z.Ints("a b c d e f g h")
s = z.Solver()
for successes, total in [(a,b),(c,d),(e,f),(g,h)]:
    s.add(total >= 1, total <= 8,
          successes >= 0, successes <= total)
s.add(a*f > e*b, c*h > g*d)
s.add((a+c)*(f+h) < (e+g)*(b+d))
result = s.check()
print(result)
if result == z.sat:
    model = s.model()
    values = [model[v].as_long() for v in (a,b,c,d,e,f,g,h)]
    a0,b0,c0,d0,e0,f0,g0,h0 = values
    print("New:", (a0,b0), (c0,d0))
    print("Old:", (e0,f0), (g0,h0))
    print("Rates new:", [str(Fraction(i,j)) for i,j in
                         [(a0,b0),(c0,d0),(a0+c0,b0+d0)]])
    print("Rates old:", [str(Fraction(i,j)) for i,j in
                         [(e0,f0),(g0,h0),(e0+g0,f0+h0)]])
elif result == z.unknown:
    print(s.reason_unknown())
```

This reversal is called Simpson's paradox. The overall rate of a procedure is a weighted average of its stratum rates, with weights given by the shares of observations in the strata. One procedure may have a larger share of observations in the difficult stratum. Even if it has the better rate in each stratum, its overall average can be smaller.

If both procedures have the same stratum weights, strict improvement in each stratum does imply strict improvement in the pooled rate. For common nonnegative weights summing to one, the difference of pooled rates is a weighted average of the stratum differences. If every difference is strictly positive, that average is strictly positive. This argument also covers more strata, as long as there are finitely many and the assumptions hold.

The example is an arithmetic reversal. It does not tell you which rate is the relevant measure for a real decision. If you compare cyclists across different weather conditions, you might want to standardise to a common weather distribution. If your question is actual total traffic under each period's actual conditions, the observed weights may be relevant. Changing the estimator changes the question. In observational data, even within-stratum comparisons may reflect other differences between populations, and a reversal alone gives no causal interpretation.

:::widget w6-weights Watch a reversal
Move the share of the easier stratum for each procedure. Within-stratum rates stay fixed. The pooled comparison changes because the composition changes. All values are simulated.
:::

:::quiz
Both strata improve from 75% to 100% and from 25% to 2/7. What additional condition guarantees an increase in the pooled rate?
- [ ] Whenever each procedure has the same total sample size. :: Equal total size can still allow different stratum weights.
- [x] When the procedures have common stratum weights summing to one. :: A weighted average of strictly positive differences is positive.
- [ ] Whenever each stratum has at least one success. :: Positive success counts leave the group denominators free to differ, as the equal-total reversal demonstrates.
- [ ] Whenever the strata have names in common. :: Labels do not fix the number of observations in each group.
:::

:::predict If both procedures have exactly the same total number of observations, can Simpson’s reversal still occur?
Yes. Equal totals leave the stratum shares free to differ. Check this simulated table using exact arithmetic.

```python run
for label, easy, hard in [("New",(1,1),(2,7)),("Old",(3,4),(1,4))]:
    a1,b1 = easy
    c1,d1 = hard
    print(label, "easy", Fraction(a1,b1), "hard", Fraction(c1,d1),
          "pooled", Fraction(a1+c1,b1+d1), "total", b1+d1)
```

The new procedure assigns seven of its eight observations to the difficult stratum. The old procedure assigns four. Both rates improve, yet the pooled rate falls from one half to three eighths. Positive success counts and equal total sizes do not prevent reversal.
:::

A different mistake is to assume that an increase in the median implies an increase in the mean. The median depends on order and central positions. The mean depends on the sum of all observations. You can ask the solver for sorted lists of odd length, so the median is just the central element. Bound the counts to make the search concrete.

```python run
u = z.Ints("u0 u1 u2")
v = z.Ints("v0 v1 v2")
s = z.Solver()
for seq in (u,v):
    s.add(*(z.And(t >= 0,t <= 10) for t in seq))
    s.add(seq[0] <= seq[1], seq[1] <= seq[2])
s.add(v[1] > u[1], z.Sum(v) < z.Sum(u))
result = s.check()
print(result)
if result == z.sat:
    m = s.model()
    for seq in (u,v):
        data = [m[t].as_long() for t in seq]
        print(data, "median", data[1], "mean", mean(data))
elif result == z.unknown:
    print(s.reason_unknown())
```

Notice that the lists have the same length. Equal lengths do not link the median and mean strongly enough to ensure that changes have the same direction. A change in the largest observation can outweigh a change in the middle observation. Both summaries are useful, and you should state which one your scientific claim concerns.

:::exercise Repair the median claim
Suppose two nonempty sorted lists of equal length satisfy $v_i\ge u_i$ at every position. What can you establish about the mean and median?
---solution---
Summing the component inequalities and dividing by the common positive length shows that the mean cannot decrease. For odd length the middle position also cannot decrease. For even length with the usual median defined as the average of the central pair, both central positions cannot decrease, so their average cannot decrease. The conclusion is non-strict because equality at every position is allowed. A strict increase at an extreme position may increase the mean while leaving the median unchanged.
:::

## Does your encoding mean what your program means? {#encoding opt}

Imagine reviewing a filter that rejects rows only when two warning conditions are both present. A colleague proposes replacing `not (a and b)` with `not a and not b`. The new expression looks shorter. You can check the equivalence without involving any data.

```python run
p,q = z.Bools("p q")
s = z.Solver()
s.add(z.Not(z.Not(z.And(p,q)) ==
            z.And(z.Not(p),z.Not(q))))
result = s.check()
print(result)
if result == z.sat:
    print(s.model())
elif result == z.unknown:
    print(s.reason_unknown())
```

The correct Boolean transformation is De Morgan's law: $\neg(P\land Q)\equiv\neg P\lor\neg Q$. The original expression rejects a row only when both conditions hold. The proposed expression rejects a row if either condition holds. The difference has a practical meaning: a row with a single warning changes from retained to rejected.

```python run
s = z.Solver()
s.add(z.Not(z.Not(z.And(p,q)) ==
            z.Or(z.Not(p),z.Not(q))))
print(s.check())
```

A table filter may also receive missing values. SQL uses an unknown truth state for comparisons with NULL. In SQL, `WHERE` retains rows whose condition is true. Both false and unknown conditions are excluded. Treating missing as false at the input is a different policy. For example, no recorded warning does not necessarily mean that there was no warning.

```python run
import duckdb
print(duckdb.sql("""
SELECT a, b, NOT(a AND b) AS original,
       NOT a AND NOT b AS changed,
       NOT a OR NOT b AS repaired
FROM (VALUES (true),(false),(NULL)) t(a)
CROSS JOIN (VALUES (true),(false),(NULL)) u(b)
""").df().to_string(index=False))
```

In SQL's three-valued logic, De Morgan's law used above still holds, including when the result is unknown. But the law of excluded middle, $P\lor\neg P$, can evaluate to unknown when $P$ is unknown. The Boolean solver example alone tells you nothing about how SQL treats that state. The table computation makes the extra semantics visible. With a nullable pandas Boolean series you also need to inspect how the mask treats missing values. In ordinary Python, `not None` evaluates to true, and `and` and `or` can return operands rather than Boolean values. Similar-looking syntax does not ensure identical behaviour.

:::predict A row has a true first warning and an unknown second warning. Does SQL retain it under the original filter?
The conjunction is unknown, so its negation is unknown. The row is excluded by a WHERE clause. A policy that treats unknown as false before testing would retain the row. Choose the policy explicitly.
:::

:::quiz
Your SQL filter receives a=true and b=NULL, so the original NOT(a AND b) is unknown. Which replacement preserves the original expression for all rows?
- [ ] NOT a AND NOT b :: When a is true and b is false, this expression rejects the row while the original expression retains it.
- [ ] a OR b :: This tests for a warning instead of negating the conjunction.
- [x] NOT a OR NOT b :: De Morgan's law holds under these three-valued operations.
- [ ] COALESCE(a, false) AND b :: This changes missing-value semantics and removes the negation.
:::

Arithmetic also has semantics. Integers in a mathematical constraint can be unbounded. Machine integers in fixed-width storage may wrap around, saturate, raise an error or have other behaviour depending on the language and operations. Consider unsigned modular arithmetic. A bit-vector is a fixed-width sequence of bits. In Z3, bit-vector addition wraps modulo the size of its representable range. Use unsigned comparisons and unsigned division explicitly for unsigned values.

```python run
a,b = z.BitVecs("left right", 8)
mid = z.UDiv(a+b, 2)
s = z.Solver()
s.add(z.ULE(a,b), z.ULT(mid,a))
result = s.check()
print(result)
if result == z.sat:
    m = s.model()
    print("inputs", m[a].as_long(), m[b].as_long(),
          "wrapped midpoint", m.eval(mid).as_long())
elif result == z.unknown:
    print(s.reason_unknown())
```

The mathematical mean of nonnegative inputs must lie between them. Their sum may exceed the storage range before division takes place. The division then receives an already damaged value. For ordered unsigned inputs, the formula $a+\lfloor(b-a)/2\rfloor$ computes the rounded-down midpoint without overflowing. The difference is nonnegative and bounded by the larger input, and adding at most the difference to the smaller input cannot exceed the larger input.

```python run
safe_mid = a + z.UDiv(b-a, 2)
s = z.Solver()
s.add(z.ULE(a,b),
      z.Or(z.ULT(safe_mid,a),z.UGT(safe_mid,b)))
print(s.check())
```

This last check establishes the bounds property for the encoded unsigned width with ordered inputs. A proof of equality to the mathematical rounded-down midpoint requires more than the bounds, since many incorrect values could be within the interval. You can compare to the operation on widened bit-vectors, or reason about each arithmetic step as above.

Real arithmetic is another domain. An exact rational model represents decimal fractions without binary rounding. Python's usual floating-point values approximate many decimal fractions. The result of an addition is rounded according to the floating-point implementation.

```python run
print(0.1+0.2, (0.1+0.2)==0.3)
print(Fraction("0.1")+Fraction("0.2")==Fraction("0.3"))
```

Testing approximate equality requires choosing a tolerance appropriate to the quantity and purpose. A single absolute tolerance may fit quantities of roughly the same scale, but be unreasonable when scales differ greatly. An exact solver over reals does not automatically guarantee a floating-point program. You must either analyse the rounding explicitly, encode the relevant machine operations, or use a separate numerical error argument.

:::quiz
Z3 proves a midpoint property for mathematical integers. Your program uses fixed-width unsigned addition. What remains?
- [ ] Nothing, since both are integers. :: The operations have different meanings when overflow occurs.
- [x] Check that machine operations preserve the required mathematical semantics. :: You can model the width or establish a no-overflow bound.
- [ ] Change the test oracle to agree with overflow. :: That may hide violation of the intended property.
- [ ] Increase the sample size of real data. :: More observations do not establish arithmetic semantics.
:::

:::exercise Check a boundary in the actual program
Your input contract requires a nonnegative integer count. Compare `count > 49` and `count >= 50` under that contract. Then imagine the column is an estimate stored as a real number.
---solution---
For integers the comparisons agree, since there is no integer strictly between the cutoffs. With real inputs a value strictly between them is a counterexample. Check the dtype, coercions and handling of missing values in the implementation. A proof about integer counts cannot justify treating fractional estimates the same way.
:::

## Lean: a proof is a term {#lean wed}

You checked a rule on thousands of lists. Tomorrow somebody uses a list that is longer than all of them. No number of examples covers "every list of every length". For this you need a proof, and a proof on paper can contain a step that nobody checked.

A solver works well when you can express the counterexample in a theory it can handle. Some claims involve recursively defined objects, arbitrary lengths, or mathematical structures that require a longer argument. Lean is a proof assistant. You state a theorem in its formal language and supply a proof, often with the help of tactics. A small trusted core called the kernel checks the resulting proof term. It is a referee who checks every single step against the rules and accepts no "obviously".

To be honest: you do not need Lean for everyday work with data. You meet it here because it shows most clearly the difference between *evidence from examples* and a *guarantee*, and because it shows what even a guarantee leaves open.

In Lean a proposition has type `Prop`. A proof of a proposition $P$ is a term of type `P`. This is the propositions-as-types correspondence. For example, if you have a proof `hp : P`, an implication `P → Q` acts as a function from proofs of `P` to proofs of `Q`. This lets you apply the usual idea of passing a value to a function to the logic of a mathematical argument.

Open [Lean in your browser](https://live.lean-lang.org/) and paste the following stand-alone file. Use the course's core Lean environment. You do not need Mathlib for these examples. The notation `→` means implication between propositions, and can also describe the type of a function.

```lean run
theorem identityProof (P : Prop) : P → P := by
  intro hp
  exact hp

theorem identityTerm (P : Prop) : P → P :=
  fun hp => hp

#print axioms identityProof
```

The proof term in the second theorem is an identity function: given a proof, return it. The first theorem asks Lean to construct a proof term through a sequence of tactics. A tactic is an instruction for changing the current proof state. The proof state contains the hypotheses you can use and the remaining goals, written after the symbol `⊢`. Read it like a page of your own proof: above `⊢` is what you know, after it is what you still have to show. Every tactic changes this page, and you are finished when no goal remains.

For `identityProof` the page changes like this:

| After the line | You know | You must show |
|---|---|---|
| (start) | `P` is a proposition | `P → P` |
| `intro hp` | `hp`: a proof of `P` | `P` |
| `exact hp` | | nothing, finished |

`intro hp` is the sentence "assume $P$" of a proof on paper.

The following theorem composes two implications. You can read its statement aloud: for arbitrary propositions P, Q and R, given a method of obtaining Q from P and a method of obtaining R from Q, obtain R from P.

```lean run
theorem composeProof (P Q R : Prop)
    (hpq : P → Q) (hqr : Q → R) : P → R := by
  intro hp
  apply hqr
  apply hpq
  exact hp

#print axioms composeProof
```

The tactic `intro` moves the premise of an implication into the context. The tactic `apply` can use an implication whose conclusion matches the goal, leaving its premise to be proved. The tactic `exact` supplies a term whose type matches the goal. Here the transformation of the goal follows the implications backwards, starting from R and working towards P.

:::widget w6-proof Read the changing goal
Follow the proof tree from the R goal through Q to P. Toggle the availability of hpq and step through again to see where the tactic sequence gets stuck.
:::

An equality whose two sides reduce to the same term can often be proved by `rfl`, which uses reflexivity. It is useful for small computation facts and definitional equalities. It does not automatically establish every true equality.

```lean run
example : (3 + 4 : Nat) = 7 := by
  rfl

example (n : Nat) : n = n := by
  rfl
```

Conjunction requires evidence for both parts. The tactic `constructor` can split a conjunction into separate goals. A bullet focuses on the particular goal beneath it. The hypotheses of a conjunction can be accessed with projections such as `h.1` and `h.2`.

```lean run
theorem swapAnd (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  constructor
  · exact h.2
  · exact h.1
```

For an alternative, `cases` can split evidence into its possible constructors. If your hypothesis is a disjunction, you must handle either possible source of evidence.

```lean run
example (P Q : Prop) (h : P ∨ Q) : Q ∨ P := by
  cases h with
  | inl hp => exact Or.inr hp
  | inr hq => exact Or.inl hq
```

Other tactics perform computations or automated reasoning. `simp` uses simplification rules, including supplied equations. `omega` can solve many goals involving linear integer and natural-number arithmetic. `decide` can prove a decidable proposition when its decision procedure computes to true. They each construct evidence that Lean checks. Their applicability depends on the shape of the goal and available definitions.

```lean run
example (n : Nat) : n ≤ n + 1 := by omega
example : (7 : Nat) < 10 := by decide
example (xs : List Nat) : ([] ++ xs) = xs := by simp
```

:::quiz
The goal is Q and you have hp : P and hpq : P → Q. Which term has the required type?
- [ ] hp :: The term hp supplies evidence for P, while the current goal requires a term whose type is Q.
- [ ] hpq :: This is an implication, whose type is P → Q.
- [x] hpq hp :: Applying the implication to evidence for P obtains evidence for Q.
- [ ] hp hpq :: The hypothesis hp is a proof of P, with no assumed function type.
:::

:::quiz
After replacing a proof of False with sorry, the goal list is empty. What does the empty list tell you?
- [ ] The theorem matches your scientific question. :: Goal completion does not examine the informal question.
- [ ] Every hypothesis describes a real observation. :: Hypotheses are formal assumptions; a successful tactic cannot establish that an observation satisfies them.
- [ ] There are no axioms involved. :: An empty tactic goal list can coexist with sorryAx or other axioms, so run the dependency inspection separately.
- [x] There are no remaining tactic goals at that point. :: You must still inspect the statement, diagnostics and dependencies.
:::

## Prove a data invariant by induction {#induction opt}

A filter is supposed to remove records. A colleague's new version sometimes creates extra ones, and nobody notices until the totals are too large. Can you establish that yours never does?

You know induction from sums such as $1+2+\dots+n$. The same argument works for lists: the empty list is the first case, and one more element is the step.

Suppose a data transformation filters a list of records using a Boolean predicate. We expect its output length never to exceed its input length. The assertion is useful for detecting a join or other operation that duplicates records. A property test can find a failure in a particular implementation. A proof can establish the invariant for a specified list function, for lists of any finite length.

The argument is induction on the list. Induction is a reasoning principle for recursively constructed objects. A list is either empty or a head followed by a tail. For an empty list, filtering returns an empty list. For a nonempty list, assume the result holds for the tail. If the head satisfies the predicate, both lengths are increased by one relative to the tail argument. Otherwise the output contains only the filtered tail, while the input includes the head as well. Either way the inequality follows.

```lean run
def retain (p : Nat → Bool) : List Nat → List Nat
  | [] => []
  | a :: xs => if p a then a :: retain p xs else retain p xs

theorem retainLength (p : Nat → Bool) (xs : List Nat) :
    (retain p xs).length ≤ xs.length := by
  induction xs with
  | nil => simp [retain]
  | cons a xs ih =>
    cases h : p a <;> simp [retain, h] <;> omega

#print axioms retainLength
```

The function takes a predicate on natural numbers. The notation `a :: xs` constructs a list by attaching its head to its tail. The theorem quantifies over every predicate of that type and every list of natural numbers. No list-length bound appears. The induction tactic introduces the empty-list case and the nonempty-list case. In the nonempty case, `ih` is the inductive hypothesis about the tail.

The expression `cases h : p a` handles the possible Boolean values of the predicate on the head and records the corresponding equation. The syntax `<;>` applies a tactic to all goals produced by the previous tactic. Simplifying with the recursive definition and the recorded equation removes the conditional and exposes the relevant lengths. Arithmetic reasoning can then use the induction hypothesis.

The invariant holds regardless of whether the predicate is always true, always false, or depends on the natural-number value in a complicated way. It says nothing about the meaning of the predicate. If you had intended to keep only trustworthy observations, a separate formal specification would need to define trustworthy and show that the retained values satisfy it. An empty list may still meet the length claim.

:::quiz
In retainLength, the list is a :: xs. What is the inductive hypothesis?
- [x] The length inequality for the tail. :: Induction supplies the result for the smaller recursive object.
- [ ] The inequality for the entire list. :: The induction hypothesis is restricted to the tail; assuming the inequality for the entire list would be circular.
- [ ] Every element satisfies the predicate. :: The theorem quantifies over arbitrary predicates, so the head might be retained or discarded in the induction step.
- [ ] The tail is empty. :: The tail can have any finite length; treating it as empty handles only a singleton input.
:::

:::exercise An aggregate invariant
Let a list contain nonnegative integer counts. Explain why the sum of the retained counts cannot exceed the sum of all counts. What change in the domain can break this argument?
---solution---
For the empty list both sums are zero. Assume the inequality for the tail. If the head is retained, add its value to both sides of the tail inequality. If it is discarded, the input sum adds a nonnegative value while the output sum is unchanged. This establishes the inequality by induction. If negative values are permitted, discarding a negative value can increase the sum, so the claim needs a nonnegativity condition or a different conclusion.

```python run
for xs in ([3,0,5], [3,-2,5]):
    retained = [x for x in xs if x > 0]
    print(xs, sum(xs), sum(retained), sum(retained) <= sum(xs))
```

The second input breaks the inequality because removing a negative contribution increases the total.
:::

## The proof is correct and the statement is wrong {#wrong-statement wed}

Imagine a sorting service that claims to return the records in increasing order. A colleague writes a formal specification that requires the result to be sorted, then proves the implementation meets it. The code always returns an empty list. Since there are no adjacent elements in the output that violate the ordering, the empty list satisfies sortedness.

Here is a core Lean definition of a simple order condition for natural numbers. It requires that adjacent elements be in nondecreasing order. The deliberately useless implementation has a clean proof.

```lean run
def ordered : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a ≤ b ∧ ordered (b :: rest)

def uselessSort (_xs : List Nat) : List Nat := []

theorem uselessSortOrdered (xs : List Nat) :
    ordered (uselessSort xs) := by
  simp [ordered, uselessSort]

#print axioms uselessSortOrdered
#eval uselessSort [3, 1, 2]
```

You can repair the specification by requiring the output to be a permutation of the input as well as sorted. A permutation preserves the elements and their multiplicities. Length equality is necessary but insufficient: a function could replace every value by the same value and return a list of the same length. A set equality is also insufficient because it ignores multiplicity. In a table sort you may need to preserve associated columns, record identities and stable order for ties, if the interface promises stable sorting.

Do not ask an agent to prove the weak statement and infer that sorting is correct. Give it the intended behaviour in words and formal notation, then ask it to test the statement with deliberately bad implementations. This is a useful test of the specification itself. A theorem may be logically impeccable and fail to address the reason you wrote it.

A similar problem occurs with contradictory hypotheses. Suppose a threshold theorem assumes a count is both greater than a cutoff and less than it. There are no such counts, and Lean can derive a conclusion that would otherwise be absurd.

```lean run
theorem vacuous (n : Nat) (h1 : n < 5) (h2 : 5 < n) :
    n = 100 := by
  omega
#print axioms vacuous
```

No natural number satisfies both assumptions. The implication is therefore true regardless of its conclusion. For example, 100 satisfies the second assumption and the conclusion, while failing the first assumption. In a solver workflow you can detect this problem by checking the assumptions alone before adding the negated conclusion. In a proof workflow, you should ask whether the hypotheses have a concrete intended instance.

Lean allows an incomplete proof to contain `sorry`. This is convenient when you want to map out a proof before solving each part. Lean can accept the file with a warning and permit other declarations to depend on that placeholder.

```lean run
theorem unfinished : False := by
  sorry
#print axioms unfinished
```

The command `#print axioms` reports axiom dependencies of the specified declaration, including indirect dependencies. An appearance of `sorryAx` reveals a placeholder somewhere in that dependency chain. In Lean, an axiom introduces a constant of a specified type without a definition. When that type is a proposition, the declaration supplies evidence for it without a proof. Standard axiom names you may encounter in Lean are `propext`, `Classical.choice` and `Quot.sound`, used for particular principles of the formal system. Inspect unfamiliar axiom names and their declarations; an agent could introduce a custom axiom that asserts the full result. Even a theorem with no axiom dependencies can be unrelated to your intended statement.

```lean run fail
example (P Q : Prop) (hp : P) : Q := by
  exact hp
```

Read the error: the type of the supplied evidence differs from the goal. A proof assistant can catch that formal mismatch. It cannot tell you whether Q should have been the goal or whether P should have been assumed. The trusted base includes the kernel's correctness, the accepted foundations and axioms, and the definitions and statement used to express the task. Translating an informal model into those definitions is an intellectual responsibility that remains with you.

:::quiz
For input [3, 1, 2], badSort returns []. The verified theorem requires only sorted output. What additional requirement is essential to establish ordinary sorting?
- [ ] The result contains at least one element. :: Empty inputs must be allowed, and nonempty outputs may lose elements.
- [x] The result is a permutation of the input. :: This preserves all occurrences while allowing reordering.
- [ ] The proof uses induction. :: Induction can establish the weak sortedness statement perfectly while leaving preservation of input records unproved.
- [ ] The result has a type List Nat. :: The type alone permits any list of natural numbers.
:::

:::exercise Audit an assumption
A theorem states: for every natural-number count n, if n is strictly above and strictly below the same threshold, the filter accepts it. How do you audit the theorem?
---solution---
First check whether the premises can hold together. They cannot, by the order properties of natural numbers. The implication is vacuous. Compare the premises to the original business rule and remove or correct the accidental restriction only if that reflects the intended rule. Then prove the revised promise or find a counterexample. A passing proof of the original declaration cannot settle the revised claim.
:::

## Ask a second agent to attack the claim {#reviewer wed}

You have used a coding agent to build project scripts. A second agent may help you examine the result from a different perspective. If you simply give both agents the same question and ask whether the code is correct, their answers may agree because their training and reasoning patterns share weaknesses. Agreement by itself is weak evidence. The goal of an adversarial review is to produce a check independently of the implementation.

Give the reviewer the actual claim, intended input domain, and a way to run the project. Ask for a witness, a prediction of an observable failure or an explicit argument about the domain. Keep the original implementation available for comparison. A useful prompt is:

```prompt
Read the claim and the files it refers to. Do not edit anything.
Try to construct a valid input on which the claim fails.
Look for boundaries, empty inputs, missing data, leakage,
confused units, and assumptions that are never satisfied.
For each objection give the relevant file and function,
the assumption it attacks, a runnable check and the expected result.
Label any objection you cannot test as undecided.
```

If the reviewer alleges that a filter drops missing observations, construct a small table with the missing case and run the filter. If the reviewer suspects that features include future information, inspect the construction and timestamps rather than asking another model to vote. If it claims that a theorem has an incomplete proof, run the checker and inspect the axiom dependencies.

Record each objection as confirmed, refuted or undecided. Confirmed means you have evidence of the alleged problem within the specified domain. Refuted means the particular objection was contradicted by evidence or an adequate argument. A counterexample suggested by the agent may be invalid because it violates the input contract. Refuting that example does not establish that all other examples are safe. Undecided is an honest outcome if you lack a witness, the relevant file, or the resources required to check the claim.

The method is particularly important for statistical claims. A machine-checked theorem can prove that a formula follows from specified assumptions, that a data transformation preserves a property, or that an algorithm meets a formal specification. It can prove a statistical theorem about an idealised probability model, for example a coverage property under a particular sampling procedure and distributional assumptions. It cannot make the underlying assumptions true of your population. Observed data do not prove a general empirical law. An association in a sample does not establish a causal relationship without extra assumptions and evidence.

Suppose your project has a model that forecasts recorded bridge counts. You can prove a property of the function calculating a loss, or test an invariant ensuring that target times follow feature times. You can measure predictive performance on a held-out period. These are distinct parts of the evidence. Even if the loss function is proved correct and the validation script uses only appropriate features, the distribution of future traffic may change. A theorem conditional on unchanged conditions gives no empirical guarantee that those conditions will hold.

When handing over a project, therefore, include both a formal or computational check and a sentence naming what it leaves open. The statements you can establish about code and the statements you estimate about the world need precise domains of their own.

:::quiz
Two agents say tomorrow’s observed weather is a valid feature for a forecast made today. What would strengthen that evidence most?
- [ ] A third agent says the same thing. :: Repeated agreement can reproduce a shared blind spot.
- [ ] Both agents write longer explanations. :: A longer explanation still needs to establish whether each feature is available at the time the forecast is made.
- [x] A runnable check of feature construction and information availability. :: Checking timestamps and feature construction establishes whether the predictor receives information from after the forecast time.
- [ ] The model obtains a high validation score. :: Future weather observations may improve the score precisely because they supply information unavailable when the forecast is issued.
:::

## Common mistakes {#mistakes}

- Treating a solver model as proof of the original universal claim. Read the constraints and determine which proposition the model witnesses.
- Reporting unsat without recording the domain restrictions. A bound used for a quick search becomes part of the scope of the result.
- Generating only inputs you already know work. Include boundary, empty (when valid), unequal-size and repeated-value cases.
- Ignoring contradictions in the premises. Test that the domain has an intended instance.
- Using mathematical arithmetic for a machine-arithmetic contract without an error or overflow argument.
- Replacing a statement until its proof goes through. If the mathematical goal changes, explain why and obtain agreement on the new specification.
- Treating a clean dependency report as evidence of a faithful formalisation. Inspect the definitions and quantifiers even when the proof is complete.
- Treating the verified calculation of a statistic as proof of a population claim. The population and sampling assumptions remain empirical or model-based questions.

## Reference {#reference ref}

| Task | Pattern |
|---|---|
| Generate | `@given(strategy)` with a stated oracle |
| Find a witness | `find(strategy, predicate)` |
| Check universal implication with Z3 | add premise and negated conclusion |
| Read satisfiability | `check()`, then `model()` only after sat |
| Inspect Lean declaration | `#check name` |
| Check dependencies | `#print axioms name` |
| Introduce a premise | `intro h` |
| Supply evidence | `exact term` |
| Split conjunction | `constructor` |
| Split cases | `cases h` |
| Recursive reasoning | `induction xs` |

## Key terms {#terms ref}

:::cards
- Proposition :: A statement represented in logic.
- Predicate :: A proposition depending on an input.
- Implication :: A conditional promise whose failure requires a true premise and false conclusion.
- Converse :: Implication with premise and conclusion exchanged.
- Contrapositive :: Implication from negated conclusion to negated premise.
- Universal quantifier :: For every object in the specified domain.
- Existential quantifier :: There exists an object in the specified domain.
- Counterexample :: A witness that refutes a universal claim.
- Invariant :: A property expected across specified inputs or operations.
- Property test :: Generated input checks against a stated property.
- Strategy :: Description of the inputs a property-testing tool generates.
- Shrinking :: Searching for a simpler input that still fails.
- Satisfiability :: Existence of an assignment satisfying constraints.
- Model :: An interpretation or assignment satisfying the constraints.
- Unsat :: No satisfying assignment exists in the encoded theory.
- Unknown :: The solver has not established sat or unsat.
- Bit-vector :: A fixed-width sequence of bits.
- Proof term :: A term whose type is the proved proposition.
- Kernel :: The trusted core checking Lean proof terms.
- Tactic :: An instruction for constructing a proof through goals.
- Induction :: Reasoning from base cases and smaller recursive objects.
- Axiom :: A constant introduced without a definition, possibly of a proposition type.
- Vacuous implication :: An implication whose premise cannot hold in the given setting.
- Specification :: A precise description of required behaviour.
- Oracle :: A rule for checking a test outcome.
:::
