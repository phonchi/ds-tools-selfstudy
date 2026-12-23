# The verification landscape

You have used tests to search for mistakes in a data analysis. Here you will explore tools that can establish mathematical properties of a program. Start with the statement you want to establish. Learn how to translate it into logic, how to work backwards through an assignment, and how to use a loop invariant to reason about an arbitrary number of iterations. You will also compare proof assistants and languages designed for verification. The examples use small integer computations so that you can check the reasoning yourself. Keep the distinction between correctness of a computation and reliability of an observation in mind.

## What counts as evidence? {#map}

Your function passed its test on the bridge file. Tomorrow somebody gives it another file. Does the pass tell you anything about that file? This page is optional. It looks further than [The ladder of certainty](week6.html#ladder), for readers who want to know what lies behind the tools of that chapter.

You want to guarantee that a function which adds recorded counts returns a non-negative value. First check whether the observed inputs satisfy a sufficient precondition (a condition on the inputs that is enough for the result: here, every count is at least zero, and a sum of such numbers is at least zero). Then call the actual summation function and test its output.

```python run
import pandas as pd
d = pd.read_csv("data/raw/fremont_hourly.csv")
counts_observed = d.total.dropna().astype(int).tolist()
print(all(x >= 0 for x in counts_observed))

def faulty_sum(values):
    return -1

def sum_counts(values):
    return sum(values)

print("faulty output:", faulty_sum(counts_observed))
print("faulty passes:", faulty_sum(counts_observed) >= 0)
print("correct output:", sum_counts(counts_observed))
print("correct passes:", sum_counts(counts_observed) >= 0)
```

The result looks reassuring, but a sensor failure could produce recorded zeros and pass this check. Moreover, the check describes the observations in this particular file. It does not describe the behaviour of every possible input to your program.

A test executes code with selected inputs and compares its behaviour against an expectation. Property testing generates inputs and examines a general property on those inputs ([Generate tests that can surprise you](week6.html#hypothesis)). Model checking explores the states of a model to establish a property or find a path that violates it. Satisfiability modulo theories (SMT) asks whether logical constraints can hold together under specified mathematical theories, such as integer arithmetic ([Z3: search for a counterexample](week6.html#z3)). Deductive verification derives logical obligations from code and a specification. A proof assistant checks formal derivations ([Lean: a proof is a term](week6.html#lean)). A type system restricts which expressions and programs are accepted according to rules about their types.

| Method | What you learn | What you need to supply |
|---|---|---|
| Example test | Behaviour on the tested input | Expected result |
| Property test | Property on generated inputs | Generator and property |
| Model checking | Property over the explored model, within its stated scope | State transitions and model |
| SMT | Satisfiability or unsatisfiability in the encoded problem, if decided | Formula and theory |
| Deductive verification | Code meets a formal specification under the verification semantics | Specification and proof obligations |
| Proof assistant | Valid derivation under the trusted rules and assumptions | Statement and proof |
| Type system | Program obeys typing rules | Types and typing rules |

The methods can work together. A failing example supplies a counterexample when the input satisfies the stated precondition, the expected property is correct, and the observed failure is attributable to the implementation under the specified semantics. A property test can help you discover a missing assumption before spending time trying to write a proof. A solver can help discharge (prove) an arithmetic obligation arising from deductive verification. The strength of the evidence comes from the scope and correctness of the statement being checked.

## Logic and counterexamples {#logic}

A report says that every hour with a recorded count has a count of at least zero. To attack this claim you must know exactly what would make it false: one hour with a recorded count below zero. Logic gives the rule that turns a claim into the description of its counterexample.

A proposition is a statement that can be true or false. In classical propositional logic, conjunction means that both propositions hold, disjunction means that at least one holds, and implication $P\to Q$ is false precisely when $P$ is true and $Q$ is false. The code prints this truth table: its third column, `(not p) or q`, is false only in the row `True False`. [The logic of a claim](week6.html#logic) explains the same table with an everyday example.

```python run
from itertools import product
for p,q in product([False,True],repeat=2):
    print(p,q,(not p) or q)
```

A universal claim says that every element in a specified domain satisfies a property. First-order logic allows quantification over individuals in the domain and uses predicates to describe properties and relations. The formula $\forall x\,(P(x)\to Q(x))$ says that each element satisfying $P$ also satisfies $Q$. Its negation in classical logic is $\exists x\,(P(x)\land\neg Q(x))$. Read $\forall$ as "for every", $\exists$ as "there exists", $\land$ as "and" and $\neg$ as "not". So the negation says that there exists an element which satisfies $P$ and does not satisfy $Q$. This transformation explains how to search for a counterexample.

Suppose we encode a missing observation as a negative number and require recorded valid counts to be non-negative. If a programmer forgets to check validity, an assertion that a sum is non-negative can fail. Use Z3 to examine the arithmetic. Z3 is a solver: a program that searches for values which satisfy all the given constraints together. The two constraints below say that $x$ is a valid count and that the sum $x+y$ is negative.

```python run
import z3
x,y = z3.Ints("x y")
s = z3.Solver()
s.add(x >= 0, x+y < 0)
result = s.check()
print(result)
if result == z3.sat:
    print(s.model())
```

The answer `sat` means that such values exist, and the model shows one pair. A satisfying assignment shows that the claim fails under these assumptions. Add the required condition on the second count.

```python run
s.add(y >= 0)
print(s.check())
```

When the constraints are unsatisfiable, there is no integer pair that satisfies them all in the encoded theory. The tool can also return unknown on problems it cannot decide. See the [Z3 project](https://github.com/Z3Prover/z3). The mathematical integers used here do not model machine overflow (a computer integer of fixed size, such as NumPy's `int64`, cannot hold arbitrarily large values). If your production function uses fixed-width arithmetic, you need to encode that behaviour or establish a bound ensuring no overflow occurs.

## Work backwards through code {#hoare}

A running total starts at zero, and each new count is added to it. You want to promise that the total never becomes negative, for every possible input and not only for the inputs that you tried. To make such a promise you reason about one line of code at a time, from the result you want back to what must hold before the line.

Suppose you write an accumulator (a variable that collects a running total) that is intended to preserve non-negativity. A Hoare triple $\{P\}\ C\ \{Q\}$ expresses partial correctness when interpreted to mean that, starting from a state satisfying $P$, any terminating execution of command $C$ ends in a state satisfying $Q$. $P$ is called the precondition (what you assume before the command) and $Q$ the postcondition (what you want after it). Total correctness additionally requires termination.

Consider the assignment `total = total + count`. You want the new total to be non-negative. The weakest precondition for this assignment and postcondition is `total + count >= 0`, evaluated in the state before the assignment. You obtain it by substitution: in the wanted condition `total >= 0`, replace `total` by the assigned expression `total + count`. A weakest precondition describes exactly the starting states from which the postcondition is guaranteed with termination. For this mathematical assignment termination is immediate.

Your proposed precondition might be stronger. For example, `total >= 0 and count >= 0` is sufficient. To check it, ask whether there exists a state satisfying the proposed precondition and violating the substituted postcondition.

```python run
def check_assignment(pre, variable, expression, post):
    wp = z3.substitute(post, (variable, expression))
    solver = z3.Solver()
    solver.add(pre, z3.Not(wp))
    result = solver.check()
    print("weakest precondition:", wp, "counterexample query:", result)
    if result == z3.sat:
        print(solver.model())
check_assignment(x>=0, x, x+y, x>=0)
check_assignment(z3.And(x>=0,y>=0), x, x+y, x>=0)
```

The first query is satisfiable: when only `x >= 0` is assumed, the solver finds a negative `y` that makes the new total negative. The second query is unsatisfiable, so under the stronger precondition no such state exists.

:::widget ver-assignment Move through the assignment
Change the incoming count and observe the old and new state. The boundary for the weakest precondition moves with the count.
:::

This small checker only handles a mathematical assignment. A full verification system needs semantics for branching, loops, functions, memory and exceptions. For sequential assignments the order matters. You substitute backwards through each assignment starting with the final postcondition. For a conditional you establish the appropriate obligation for each branch under its branch condition.

:::predict Can an assignment preserve a non-negative total when an incoming count is negative?
Yes, if the old total is large enough to absorb that subtraction. Requiring non-negative incoming counts is sufficient, but stronger than the weakest precondition.
:::

## Loop invariants {#invariant}

A loop that adds up hourly counts runs once for each row, and the number of rows differs from file to file. You cannot check every pass of every possible run. You need one statement that is true before the loop and is still true after each pass.

You can reason about an arbitrary sequence of input counts without listing every possible sequence. A loop invariant is a property that holds initially and is preserved by each iteration when the loop guard holds (the guard is the condition that keeps the loop running, here $i<n$). When the loop exits, the invariant and the negation of the guard should establish your postcondition.

For a list of valid counts $a$ and an index $i$, suppose the loop starts with $i=0$ and $s=0$. It adds $a_i$ to $s$ and increments $i$ while $i$ is less than the length $n$. An invariant is $0\le i\le n$ and $s=\sum_{j<i}a_j$, the sum of the first $i$ counts. Initialization follows from the empty sum being zero. Preservation follows from the definition of a prefix sum. At exit $i=n$, so the sum includes all elements. The variant $n-i$ is a non-negative integer that decreases at every iteration before exit, which establishes termination for this loop under the stated semantics.

```python run
counts = d.total.dropna().astype(int).head(5).tolist()
s = 0
for i, a in enumerate(counts):
    assert s == sum(counts[:i])
    s += a
    print(i+1, a, s)
assert s == sum(counts)
```

:::widget ver-loop Prefix sum invariant
Advance the index to add each simulated count. Change the input and inspect how the prefix sum agrees with the accumulated value at every step.
:::

The assertions above monitor a specific execution. The inductive argument (true at the start, and every pass keeps it true, see [Prove a data invariant by induction](week6.html#induction)) establishes the mathematical relationship for arbitrary lists under exact arithmetic. If you remove the condition that inputs are non-negative, the prefix-sum invariant is still true but non-negativity of the accumulated value need not hold.

## Types and formal derivations {#types}

Python accepts `counts[7]` for a list of five counts and fails only when that line runs. Some languages can refuse such a program before it runs, because the type of an index can say how long the list is. This section is a wider view, and you can skip it without losing anything for the course.

In a simply typed setting, a function type $A\to B$ describes a function taking an input of type $A$ and returning an output of type $B$. A dependent type can refer to a value. For instance, a type describing a valid index into a sequence may depend on the sequence's length. When the length changes, the constraints on the index change with it.

Lean is a programming language and proof assistant. Its [official site](https://lean-lang.org/) gives examples of mathematical statements checked as formal proofs. The examples here use stand-alone Lean files and the course engine's Lean 4.34.1 environment, using core only.

```lean run
def increment (n : Nat) : Nat := n + 1
#eval increment 7
```

```lean run
def firstIndex (n : Nat) : Fin (n + 1) :=
  ⟨0, Nat.zero_lt_succ n⟩
#check firstIndex
#eval (firstIndex 5).val
```

In these files `Nat` is the type of the natural numbers 0, 1, 2 and so on. `#eval` asks Lean to compute a value and `#check` asks for a type. The angle brackets build a value from its parts, here the number 0 and a proof that 0 is less than $n+1$. The type `Fin (n + 1)` includes a natural number and evidence that it is less than the bound. The result is allowed to depend on the input value. A value of `Fin 0` cannot be constructed without contradictory assumptions.

```lean run fail
def impossible : Fin 0 := ⟨0, by decide⟩
```

Under the propositions-as-types interpretation, a proof of a proposition is a term whose type is that proposition. An implication can be proved by constructing a function from evidence of its premise to evidence of its conclusion.

```lean run
theorem keepLeft (P Q : Prop) : P ∧ Q → P :=
  fun h => h.left
#print axioms keepLeft
```

`#print axioms` lists the unproved assumptions on which a proof depends. The theorem does not require the truth of each proposition in isolation. It shows how to extract evidence of the first proposition from evidence of their conjunction. Type theory is an alternative foundation for mathematics used by several proof assistants. Set theory remains an important foundation. Isabelle/HOL uses higher-order logic, Mizar uses a set-theoretic foundation, and Metamath uses a framework in which axioms and rules can be specified for different formal systems. These choices affect the way you express statements and construct proofs.

## Tools and trust {#tools}

This section is a map of tools that exist. Apart from Lean, which you met in [Lean: a proof is a term](week6.html#lean), the course uses none of them. Read it when a paper or a classmate names one of them and you want to know what kind of thing it is.

When you choose a verification tool, ask which language it reasons about, what statement it checks, and which assumptions remain outside the check. There are differences between proving a mathematical lemma and showing that an executable implementation obeys a contract.

| Tool | What is checked | What you must trust | Maturity |
|---|---|---|---|
| [Lean and Mathlib](https://github.com/leanprover-community/mathlib4) | Formal proof terms for mathematical statements | Kernel, assumptions and correspondence between statement and intended problem | Active mathematical library |
| [Verus](https://verus-lang.github.io/verus/guide/) | Specifications and proof obligations for supported Rust code | Verification translation, solver, trusted code and specification | Active verification project |
| [PDD Kit](https://github.com/githubnext/pdd-kit) | Proof-driven development workflow and underlying formal checks | Selected verification backend and specification | Research prototype |
| [Bend 2](https://github.com/bendlang/bend) | Proofs expressed in its language | Language implementation, checking rules and stated specifications | Emerging language |
| [Rattle](https://github.com/anthropics/rattle) | Formal derivations in its research system | Implementation, rules and assumptions | Research preview, not maintained |

Verus uses static verification of Rust code (Rust is a programming language; static means before the program runs) with mathematical specifications. Its guide describes reasoning about memory and aliasing with lightweight linear type checking, and solving verification conditions with SMT. This is especially relevant when reasoning about mutation and ownership. When another reference can change a value, a proof about that value must account for the allowed changes.

Bend 2 is a different language from Bend 1. The old programs and HVM do not carry over. Its repository describes the supported environment, including WSL as an option for Windows users without native Windows support. Rattle's repository describes AnTT as a predicative Cartesian cubical type theory. This is the name of a specialised kind of type theory, and you do not need to understand it here. The research preview targets x86-64 Linux. Treat both projects as opportunities to explore new approaches rather than prerequisites for your course project.

Large language models may change how much human time goes into producing candidate proofs. In a proof assistant such as Lean, a candidate formal derivation is checked by a kernel (a small trusted program that checks every step). You can ask a model for the proof, and let the checker reject an invalid derivation. You still need to read the statement. A proof of a weak claim can pass perfectly while leaving your actual problem unresolved. Inspect assumptions too. If an inconsistent axiom is allowed, the meaning of a proof changes dramatically.

## Apply this to data science {#application}

A pipeline that promises to preserve the total of a data set when grouping by day needs a statement about each input row. Is each row assigned to exactly one day? Are missing values dropped, imputed (filled in with an estimate) or treated as zero? Does a join duplicate any rows? ([Fan-out](week3.html#fanout) shows how this happens.) You can use a mathematical property to derive a check for each of these choices.

```python run
valid = d.dropna(subset=["total"])
by_day = valid.groupby(valid.timestamp.str[:10]).total.sum()
print(by_day.sum(), valid.total.sum())
```

The agreement establishes a check of mass preservation (nothing is lost and nothing is counted twice when the rows are regrouped) for this file. It leaves open whether the stored values reflect actual traffic. In November the zero counts can all pass an arithmetic identity such as the agreement between a total and the sum of its component columns. A proof about the summation program cannot independently validate the observations.

:::exercise Repair a precondition
For the assignment x = x - y, derive a precondition for the final x to be non-negative. Check your result.
---solution---
```python run
check_assignment(x>=y,x,x-y,x>=0)
```
Substitute the expression for the assigned variable in the postcondition, obtaining x - y >= 0. Over mathematical integers this is equivalent to x >= y. The counterexample query is unsatisfiable because it requires this inequality and its negation together. This establishes the partial correctness of the stated assignment under the proposed precondition.
:::
:::exercise Find a missing assumption
Check whether adding an unrestricted integer preserves a non-negative total.
---solution---
```python run
check_assignment(x>=0,x,x+y,x>=0)
```
The solver can choose a negative incoming count of sufficiently large magnitude relative to the old total. The proposed precondition does not constrain that count. You can use the weakest precondition x+y >= 0, or impose non-negativity of each summand if that stronger precondition matches the intended data contract.
:::
:::exercise Check the prefix
Compute the prefix sum of the observed sample excluding its final element and compare with the full sum.
---solution---
```python run
print(sum(counts[:-1]),counts[-1],sum(counts))
```
The prefix plus the last count equals the full sum. This is the preservation step of the invariant for one particular example. A general argument follows from the recursive definition of the sum of a finite list. Checking one list alone does not prove that a program maintains the invariant on arbitrary inputs.
:::

## Check your understanding {#questions}

:::quiz
A solver returns sat for a precondition and the negated postcondition after substitution. What follows under the encoded integer semantics?
- [x] There is a counterexample. :: The satisfiable constraints describe an initial state violating the required final property.
- [ ] The specification follows. :: Satisfiability of the negation is evidence against the implication you intended to prove.
- [ ] The inputs are all invalid. :: The model establishes existence of a violating state while many other states may satisfy the property.
- [ ] The solver timed out. :: A satisfiable result is a decision about the constraints, whereas a timeout may yield unknown.
:::
:::quiz
A loop invariant holds initially and is preserved by each iteration. What additional fact establishes a desired postcondition for terminating runs?
- [ ] The loop has a short body. :: Body length does not determine the property that holds at the final state.
- [x] The invariant and exit condition imply the postcondition. :: This logical implication transfers the established invariant to the required final result.
- [ ] All inputs have different values. :: Distinctness is irrelevant unless the invariant or required postcondition explicitly depends on it.
- [ ] Each iteration calls a solver. :: Solver invocation alone does not specify which obligations are established or whether they imply the result.
:::
:::quiz
The weakest precondition for x = x+y and final x>=0 uses mathematical integers. Which expression is correct?
- [ ] x>=0. :: This allows a negative y large enough to make the final total negative.
- [ ] y>=0. :: This leaves the initial x unrestricted and can permit a negative final total.
- [x] x+y>=0. :: Substituting the right-hand expression for final x gives exactly the required initial condition.
- [ ] x=y. :: Equality alone permits both values to be negative and their sum to be negative.
:::
:::quiz
Lean checks a proof that a list sum is non-negative given non-negative input values. What remains for your recorded counts?
- [ ] Nothing about data collection. :: A theorem on list operations supplies no independent measurement of the physical traffic.
- [ ] The counter definitely worked. :: The premises constrain numbers rather than establishing that a measurement instrument operated correctly.
- [ ] All zeros represent no traffic. :: Zero satisfies the non-negativity property even when it was produced by a faulty instrument.
- [x] Check that the measurement and representation support the scientific claim. :: Formal arithmetic correctness is conditional on the model and cannot establish the reliability of observations.
:::
:::quiz
A model checker establishes a property over a bounded model. Which conclusion is justified?
- [x] The property holds within the verified model and scope. :: The conclusion follows for the explored states and assumptions of that model.
- [ ] The physical world obeys it. :: The relationship between the formal state model and the world needs independent justification.
- [ ] All larger models obey it. :: Increasing the bound may introduce new states and transitions outside the proof scope.
- [ ] Every implementation obeys it. :: A separate correspondence argument is required between the checked model and an implementation.
:::
:::quiz
What additional property does total correctness require beyond partial correctness?
- [ ] Faster execution. :: A terminating program can run slowly and still satisfy total correctness.
- [x] Termination on states satisfying the precondition. :: Partial correctness constrains results of terminating executions, while total correctness requires termination too.
- [ ] A graph of every input. :: A visual representation of input does not establish that execution will eventually end.
- [ ] No integer variables. :: Integer variables can occur in programs for which both termination and correctness are established.
:::
:::quiz
A proof assistant accepts a theorem under an explicit axiom A. What is the conclusion?
- [ ] A is physically true. :: An axiom is an assumption in the formal system and its empirical truth is a separate question.
- [ ] The proof used only computation. :: Acceptance alone does not show which tactics or proof techniques produced the derivation.
- [x] The theorem is derivable with the stated assumptions. :: The checker establishes formal derivability relative to its rules and trusted premises.
- [ ] No assumptions matter. :: The acceptance of a proof is meaningful only relative to the formal rules and assumptions used.
:::
:::quiz
A total-preservation test passes for a single table. What would justify universal mathematical total preservation for a grouping algorithm?
- [ ] Repeating the same test. :: Repetition on identical inputs yields no new information about arbitrary tables.
- [ ] Changing the colour of the chart. :: Plot styling does not constrain assignment of rows to output groups.
- [ ] Asking for a confident explanation. :: Confidence in an explanation provides no logical guarantee of the universal property.
- [x] A proof under explicit assumptions about assignment and arithmetic. :: The proof must establish that every input contributes exactly once under the specified semantics.
:::
:::quiz
A solver returns unknown on a counterexample query. What can you infer about validity from that result alone?
- [x] Neither validity nor a counterexample has been established. :: Unknown means the solver has not decided the satisfiability question in the attempted check.
- [ ] The formula is unsatisfiable. :: Only an unsatisfiable decision supports exclusion of every satisfying assignment in the encoding.
- [ ] The formula is satisfiable. :: Unknown does not provide a satisfying assignment or demonstrate existence of one.
- [ ] The code is correct. :: The undecided logical query cannot establish the correctness of the encoded operation.
:::
:::quiz
A dependent index type is Fin n. Which property does a constructed element carry in the Lean example?
- [ ] Its value equals n. :: The bound in Fin n is strict, so an equal index fails the required property.
- [x] Its natural-number value is less than n. :: The type contains the numerical value together with evidence of the strict upper bound.
- [ ] The index is a negative integer. :: Fin uses a natural-number value and cannot express a negative index.
- [ ] The bound never changes with input. :: The type depends on n, so different input bounds give different index types.
:::

## Key terms {#terms ref}

:::cards
- Proposition :: A statement that can be true or false.
- Implication :: Logical relation from premise to conclusion.
- Quantifier :: Operator expressing universality or existence.
- Counterexample :: Instance that refutes a universal statement.
- SMT :: Satisfiability modulo theories.
- Hoare triple :: Precondition, command and postcondition.
- Weakest precondition :: Weakest starting condition guaranteeing termination and the postcondition.
- Invariant :: Property preserved through a loop transition.
- Variant :: Quantity in a well-founded order that decreases to establish termination.
- Partial correctness :: Correctness of terminating executions under an initial condition.
- Total correctness :: Partial correctness plus termination.
- Dependent type :: Type that can depend on a value.
- Kernel :: Trusted component that checks formal derivations.
- Axiom :: Assumption available in a formal system.
- Proof obligation :: Formula that must be established for verification.
- Specification :: Formal description of required behaviour.
:::
