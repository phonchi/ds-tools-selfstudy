# Lab 6

### What you will find out

You will guess whether six confident claims are true, and let the solver Z3 search for counterexamples. Then you will finish a proof of four lines in Lean. At the end you will meet a correct proof of a statement that promises too little, and repair the statement.

This lab is optional practice for one person, after the lecture. Nothing is handed in. The core takes about 75 minutes, and you can stop after any section. You need the project folder `bridge-lab` from [Set up your computer](setup.html). The Lean part runs in your browser, so you do not install anything. If you want to review first, read [Z3](week6.html#z3) and [Lean](week6.html#lean) in week 6.

## Make your predictions {#predict}

Somebody tidies a filter and says "it is the same rule, only written differently". Sentences like the six below are accepted because they sound right, and the one input that breaks them is rarely the one you try by hand. Write your guesses first, so that you can see afterwards where your own confidence was wrong.

This takes about 10 minutes. A Boolean value is either true or false, and the pooled mean is the mean of all values of both groups together. For each claim, write down true or false and a short reason. Do not run a solver yet. All counts are invented.

| Claim | Domain and promise |
|---|---|
| A | For any nonnegative integer count, the rule "at least 50" accepts the same counts as the rule "more than 50". |
| B | For Boolean warnings a and b, NOT(a AND b) equals (NOT a) AND (NOT b). |
| C | For Boolean warnings a and b, NOT(a AND b) equals (NOT a) OR (NOT b). |
| D | For two groups with positive integer sizes and real means, the average of the two group means equals the pooled mean. |
| E | Take two unsigned 8-bit integers (0 to 255), the lower one first. Add them, keep only the lowest 8 bits of the sum (that is, subtract 256 if the sum is above 255), and halve the result, rounding down. The result lies between the two inputs. |
| F | For any nonnegative integer count, the rule "at least 50" accepts the same counts as the rule "more than 49". |

:::predict Which of your answers depend on the type of the input?
E and F do. For E, think about what happens when the sum needs more than 8 bits. For F, think about which numbers lie between 49 and 50, and whether they are integers. For A the type changes nothing: both rules use the same limit, so look at the limit itself. For D, note that the claim allows any positive group sizes, so think about unequal groups. You may change your answers now, but keep the old ones visible.
:::

## Search for counterexamples with Z3 {#encode}

You could test a claim about two rules with the counts 0, 10 and 100, find no difference, and call it true. The cases you think of are the cases you already understand. [Z3](week6.html#z3) is a search through every allowed case. It skips none, but it may give up and answer `unknown`.

This takes about 30 minutes. Z3 tries to satisfy the constraints you give it. To refute a claim, you ask for an input where the assumptions are true and the claim is false. Here is claim A. To try a code block from this page, save it as `try6.py` in `bridge-lab` and run `uv run python try6.py`.

```python run
import z3 as z
x = z.Int("x")
s = z.Solver()
s.add(x >= 0, z.Not((x >= 50) == (x > 50)))
result = s.check()
print(result)
if result == z.sat:
    print(s.model())
elif result == z.unknown:
    print(s.reason_unknown())
```

The answer `sat` means that the constraints can be satisfied, and the model gives such an input. Check it without trusting the solver: put the value into the ordinary Python expressions. Add these lines to the same file.

```python run
if result == z.sat:
    value = s.model()[x].as_long()
    print(value, value >= 50, value > 50)
```

The other two answers need care.

- `unsat` means that no input satisfies all constraints together, so the claim holds for everything you encoded. If your assumptions already contradict each other, you also get `unsat`, and it says nothing about the claim. When in doubt, check the assumptions alone: they must give `sat`.
- `unknown` means that the solver gave up. The claim stays undecided.

:::quiz
What does sat mean in the example?
- [ ] The two filters are equivalent. :: The solver was asked for a disagreement and found one, so the filters are not equivalent.
- [ ] The model is a random example of a valid input. :: The solver selects an input that satisfies the disagreement constraints. It is not a random draw.
- [x] There is an allowed input where the decisions differ. :: The model gives a nonnegative integer that one filter accepts and the other rejects.
- [ ] Every count causes disagreement. :: One value is enough for sat. Counts above 50 satisfy both rules, so they cause no disagreement.
:::

### Encode the other claims

Open `labs/lab6_claims.py` and run it from the project folder.

```bash
uv run python labs/lab6_claims.py
```

Claim A is already there. The other five report that they are not encoded yet. Replace each `None` by the claim, and fill the list of assumptions where the claim needs them. The helper `check` adds the negation for you, so write the claim itself.

- **B and C.** Use `z.And`, `z.Or` and `z.Not`. Python's `and` and `or` expect ordinary truth values and do not work on symbols.
- **D.** The pooled mean is $(mu+nv)/(m+n)$ and the average of the means is $(u+v)/2$. Multiply both sides by $2(m+n)$, which is positive, so that no division is left. The assumptions are $m\ge1$ and $n\ge1$.
- **E.** The file already defines `mid` with unsigned division. Use `z.ULE(p, q)` for "p is less than or equal to q" on unsigned numbers. You need one assumption and two bounds.
- **F.** Use the same domain as in claim A.

:::exercise Claims B and C
Complete the two Boolean checks. For the claim that fails, check the model with ordinary Python.
---solution---
```python run
import z3 as z
a, b = z.Bools("a b")
for label, expr in [("B", z.And(z.Not(a), z.Not(b))), ("C", z.Or(z.Not(a), z.Not(b)))]:
    s = z.Solver()
    s.add(z.Not(z.Not(z.And(a, b)) == expr))
    result = s.check()
    print(label, result)
    if result == z.sat:
        m = s.model()
        aa, bb = [z.is_true(m.eval(t, model_completion=True)) for t in (a, b)]
        print("  a, b:", aa, bb, "  left side:", not (aa and bb), "  right side:", not aa and not bb)
```
In `labs/lab6_claims.py` the two claims are `z.Not(z.And(a, b)) == z.And(z.Not(a), z.Not(b))` and the same line with `z.Or` on the right. Claim B fails when exactly one warning is on. Claim C has no counterexample, so it holds for all Boolean inputs. A real filter may also contain missing values, and this encoding does not cover them.
:::

:::exercise Claims D, E and F
Complete the three checks. For each `sat`, compute both sides again with ordinary Python numbers.
---solution---
```python run
import z3 as z
from fractions import Fraction

def refute(label, assumptions, claim):
    s = z.Solver()
    s.add(*assumptions, z.Not(claim))
    result = s.check()
    print(label, result)
    return s.model() if result == z.sat else None

u, v = z.Reals("u v")
m, n = z.Ints("m n")
model = refute("D", [m >= 1, n >= 1], (u + v) * (m + n) == 2 * (m * u + n * v))
if model:
    M, N, U, V = [Fraction(str(model.eval(t, model_completion=True))) for t in (m, n, u, v)]
    print(f"  sizes {M}, {N}  means {U}, {V}  average of means {(U + V) / 2}  pooled {(M * U + N * V) / (M + N)}")

lo, hi = z.BitVecs("lo hi", 8)
mid = z.UDiv(lo + hi, 2)
model = refute("E", [z.ULE(lo, hi)], z.And(z.ULE(lo, mid), z.ULE(mid, hi)))
if model:
    p, q = [model.eval(t, model_completion=True).as_long() for t in (lo, hi)]
    print(f"  inputs {p}, {q}  sum {p + q}  kept {(p + q) % 256}  midpoint {(p + q) % 256 // 2}")

x = z.Int("x")
refute("F", [x >= 0], (x >= 50) == (x > 49))
```
Your solver may print other values, so repeat the calculation with yours. In D the group sizes differ, so the pooled mean gives more weight to the larger group. Negative means are allowed by the claim. In E the sum is larger than 255 and loses its highest bit, so the midpoint falls below the lower input. F has no counterexample among nonnegative integers, because no integer lies strictly between 49 and 50.
:::

:::widget lab6-bets See where claims A and E fail
Choose a claim and move the input across the boundary. For A only one count makes the two rules disagree. For E the lower input is fixed at 4, and the failure starts when the sum passes 255.
:::

:::quiz
Your model for claim E has two large inputs. What should you do next?
- [x] Add them, subtract 256 if the sum passes 255, halve it, and compare with the lower input. :: This repeats the 8-bit calculation by hand and shows whether the model really breaks the claim.
- [ ] Read the inputs as signed integers. :: The claim is about unsigned numbers. The same bits read as signed numbers can have other values.
- [ ] Average the values in ordinary Python and discard the model. :: Python integers have no upper limit, so the sum loses no bit and the failure disappears.
- [ ] Conclude that a midpoint can lie outside its interval. :: With exact arithmetic it cannot. The failure comes from the lost bit in the sum.
:::

## Finish a short Lean proof {#build}

For claims C and F the solver found no counterexample, and you had to take its word for that. Sometimes you want the reasons as well: an argument that is written down and that another program can check line by line.

This takes about 15 minutes. Z3 searched for a counterexample. In Lean you write the proof yourself, and the program checks every step, like a referee. It cannot tell whether you stated the right claim, which is the subject of the next section.

Open `labs/lab6_proof.lean` in your editor and copy the whole file into [Lean in your browser](https://live.lean-lang.org/). Put the cursor inside a proof. The panel on the right shows the goal: above the symbol `⊢` is what you already have, and after it is what you still need to prove. Warnings about `sorry` are expected, because `sorry` marks a missing proof.

```lean run
example (P Q : Prop) (h : P ∧ Q) : Q := by
  exact h.2
```

`Prop` is Lean's type of statements that can be true or false, `∧` means "and", and the `→` in the theorem below means "implies" ([The logic of a claim](week6.html#logic)). Here `h` is a proof of "P and Q". Its second part, `h.2`, is a proof of Q. The first part, `h.1`, would give P. The proof does not look at the content of P or Q.

Now complete the theorem `filterRule`. After `intro h`, you have a proof of the left side. After `constructor`, there are two goals, one for each part of the conclusion. Replace each `sorry` by `exact` and the right part of `h`. Watch each goal disappear.

:::exercise Finish the conjunction proof
Prove that P AND Q implies Q AND P. Which part of `h` closes which goal?
---solution---
```lean run
theorem filterRule (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  constructor
  · exact h.2
  · exact h.1
#print axioms filterRule
```
The first goal after the split is Q, and `h.2` proves it. The second is P, and `h.1` proves it. The theorem holds for all propositions, not for one table or data set. The last line lists the axioms that the proof uses. If a `sorry` were left, the list would contain `sorryAx`.
:::

Copy your finished proof back into the file in `bridge-lab` if you want to keep it.

## A correct proof of a wrong statement {#wrong-statement}

A sorting function with a theorem that a proof checker has accepted sounds safe to use. Before you rely on it, you must know what the theorem promises, because the checker checks the proof and not your intention. This takes about 20 minutes. Stay in the same Lean file and read `badSort` and `badSortOrdered`. The theorem says that the output of `badSort` is always in order.

:::predict What does badSort return for the list [3, 1, 2], and does Lean accept the theorem?
It returns the empty list, and Lean accepts the theorem. The definition of `ordered` is true for the empty list. The theorem promises only that the output is in order. It does not promise that the output has anything to do with the input.
:::

```lean run
def ordered : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a ≤ b ∧ ordered (b :: rest)
def badSort (_xs : List Nat) : List Nat := []
theorem badSortOrdered (xs : List Nat) :
    ordered (badSort xs) := by
  simp [ordered, badSort]
#eval badSort [3, 1, 2]
#print axioms badSortOrdered
```

In the code, `List Nat` is a list of natural numbers, `[]` is the empty list, and `a :: rest` is the list that starts with `a` and continues with `rest`. The proof is correct, and the function is useless. The mistake is in the statement. A sorting function must also keep the elements: the output must be a permutation of the input, that is, the same values, each the same number of times. In Lean, `xs.Perm ys` says this for two lists.

:::exercise Repair the specification
In the file, `sortSpec xs ys` should say that `ys` is a sorted version of `xs`. At the moment it only says that `ys` is in order. Add the missing condition with `∧`. Then show that `badSort` fails the repaired specification for the input `[1]`. The second part is harder. If you have no idea after five minutes, read the solution and explain each line.
---solution---
This block stands alone, so you can paste it into an empty Lean page. In your own file, replace the old `sortSpec` and put `badSortFails` directly after it.

```lean run
def ordered : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a ≤ b ∧ ordered (b :: rest)
def badSort (_xs : List Nat) : List Nat := []

def sortSpec (xs ys : List Nat) : Prop :=
  ordered ys ∧ xs.Perm ys

theorem badSortFails : ¬ sortSpec [1] (badSort [1]) := by
  intro h
  have equalLength := h.2.length_eq
  simp [badSort] at equalLength

#print axioms badSortFails
```

To prove "not", assume the statement and find a contradiction. The assumption `h` contains a permutation, and permutations have equal length. But the input has one element and the output has none, and `simp` finds this contradiction. The list of axioms may contain `propext`, a standard axiom of Lean. It must not contain `sorryAx`. The theorem rules out `badSort`. It does not show that some other sorting function is correct.
:::

:::quiz
A proposed sorter maps [3, 1, 2] to [0, 0, 0]. Somebody suggests the specification "the output is in order and has the same length as the input". What is the problem?
- [ ] It cannot be tested. :: Both conditions are easy to compute. They are too weak, not untestable.
- [ ] It rules out correct sorters. :: A correct sorter keeps every element, so it keeps the length and satisfies both conditions.
- [ ] The condition on the order is no longer needed. :: The list [3, 1, 2] has the right length and is not in order, so both conditions are needed.
- [x] It allows the original elements to be replaced by others. :: The list [0, 0, 0] is in order and has length 3. Only the permutation condition keeps the values.
:::

## If something goes wrong {#offline ref}

| Problem | What to do |
|---|---|
| `Symbolic expressions cannot be cast to concrete Boolean values` | You used Python's `and`, `or` or `not` on symbols. Use `z.And`, `z.Or`, `z.Not` |
| In claim E, the lower input is larger than the upper one | You compared with `<=`, which is signed for bit vectors. Use `z.ULE` |
| Lean says that `sortSpec` has already been declared | The file contains two definitions. Delete the old one |
| Lean warns that a declaration uses `sorry` | A proof is still missing. For `keepLength` this is expected, because it belongs to the optional challenge |
| The Lean page does not open | Work through the goals on paper and compare them with the solutions here. The Z3 part needs no network |

## What you should be able to do now {#done}

- Turn a claim into a search for a counterexample: keep the assumptions and negate the claim.
- Say what `sat`, `unsat` and `unknown` tell you about the claim, and check a model by hand.
- Read a Lean goal and close it with a part of a hypothesis.
- Explain how a proof can be correct while the program is useless, and which condition was missing from the statement.

A counterexample settles that a claim is false. A proof settles exactly the statement that you wrote, so read the statement first.

## Optional challenges {#extension opt}

These two challenges are independent of each other. Choose one, or none.

### Prove a fact about every list

This takes about 30 minutes. The function `keep` in the Lean file filters a list. Show that its output is never longer than its input. The proof uses induction: prove the claim for the empty list, then for a list `x :: xs`, and assume in the second case that the claim holds for the tail `xs`. In that case, split on whether `p x` is true, simplify, and use `omega` for the inequality that is left. A similar proof is explained in [week 6](week6.html#induction).

:::exercise Prove keepLength
Replace the last `sorry` in the file. Then answer: would a function that always returns the empty list satisfy the same theorem?
---solution---
```lean run
def keep (p : Nat → Bool) : List Nat → List Nat
  | [] => []
  | x :: xs => if p x then x :: keep p xs else keep p xs

theorem keepLength (p : Nat → Bool) (xs : List Nat) :
    (keep p xs).length ≤ xs.length := by
  induction xs with
  | nil => simp [keep]
  | cons x xs ih =>
    cases h : p x <;> simp [keep, h] <;> omega

#print axioms keepLength
```
The name `ih` stands for the induction hypothesis, the claim for the tail. If `p x` is true, both lengths grow by one. If it is false, only the input grows. Yes, a function that always returns the empty list satisfies this theorem too. The list of axioms may contain `propext` and `Quot.sound`, two standard axioms of Lean, but not `sorryAx`. A stronger specification would say that the output contains exactly the elements with `p x` true, in their original order and as often as in the input.
:::

### Ask an agent to attack a claim

This takes about 20 minutes and needs a network connection. Start `opencode` in the project folder, in a new session. Choose a claim about your own code or about a script in `labs/`. Do not tell the agent what you think of it.

```prompt
Act as an adversarial reviewer. Read the claim and the files below.
Do not modify files or commit anything.
Try to construct a counterexample within the stated domain.
Check boundary cases, missing values, duplicates and data leakage.
For each objection, give the file and function, the exact claim
it attacks, a runnable check and the predicted result.
If a check is not possible, explain what evidence is missing.
Claim and relevant files:
[Paste here.]
```

Choose one objection and run its check yourself. The objection is **confirmed** if the check shows the defect for an allowed input, **refuted** if the check contradicts it, and **undecided** otherwise.

For practice, suppose that the agent says: "`daily_totals` turns a day with only missing hours into zero, because a pandas sum ignores missing values." The second half is right for the ordinary sum. Test the function itself.

```python run
import pandas as pd
from src.bridge import daily_totals

hourly = pd.DataFrame({
    "timestamp": pd.to_datetime(["2025-01-01 00:00", "2025-01-01 01:00"]),
    "total": [float("nan"), float("nan")]})
print("ordinary sum:", hourly["total"].sum())
print(daily_totals(hourly))
```

The function returns `NaN`, a missing value, and not zero. This objection is refuted. A different objection, about another function, would need its own check.

:::quiz
An agent claims that a function for nonnegative counts is wrong. Its check uses the input -5, and the function does fail there. How do you classify the objection?
- [ ] Confirmed, because the function failed. :: The function promises nothing for negative counts, so this failure does not break the claim.
- [ ] Refuted, so the function is correct. :: One unsuitable input proves nothing about the allowed inputs.
- [x] Undecided, until there is a check with an allowed input. :: An objection needs evidence inside the promised domain. Look for a nonnegative count that fails.
- [ ] Confirmed, because the agent did not write the function. :: An independent reviewer can find good objections, but the evidence is the check, not the reviewer.
:::
