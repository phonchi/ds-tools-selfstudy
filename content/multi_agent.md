# Several agents at once

When several people work on a project, they need to agree on its inputs, outputs and responsibilities. The same is true of coding agents. You will practise deciding which tasks can run independently, calculating how much review limits the benefit of parallel work, and comparing results from different implementations. You will also learn how worktrees give each writer a separate working folder. You can investigate the examples with ordinary Python and Git. The optional applications help you manage sessions. Keep the scientific question and the criteria for accepting an answer in your own hands throughout the exercise.

## Independent work {#independent}

You ask one agent for a number, and it answers with confidence. If its method is wrong, who notices? A second worker who has not seen the reasoning of the first one can notice, and this is the reason to use more than one agent.

Suppose you want to know whether the bridge data contain a sustained run of zeros. Ask a writer to compute the longest run of zeros and ask a reviewer to examine the definition of consecutive. If they share the writer's reasoning too early, the reviewer may adopt the writer's assumptions. Independent exploration is useful because it offers a chance to catch a mistake in the original approach.

```python run
import pandas as pd
d = pd.read_csv("data/raw/fremont_hourly.csv", parse_dates=["timestamp"])
z = d.total.eq(0)
runs = z.groupby((z != z.shift()).cumsum()).sum()
print(runs.max())
```

The line with `groupby` gives every run a number of its own. `z != z.shift()` is true where a row differs from the row before it, and the running sum `cumsum()` of these marks rises by one at each change. Adding up `z` inside each group ([Groups](numpy_pandas.html#groups)) then counts the zeros of that run. This works if the records are ordered and adjacent rows correspond to successive hours. We need to check that condition.

```python run
assert d.timestamp.notna().all()
assert d.timestamp.diff().iloc[1:].eq(pd.Timedelta(hours=1)).all()
print(d.timestamp.iloc[[0,-1]].tolist())
print("Timestamp grid continuous")
```

This checks the recorded local-label grid (the timestamps as they are written in the file, in local time). Compare its printed endpoints with the expected snapshot endpoints independently. Missing timestamp labels must be rejected before checking the successive differences.

The longest run is a property of the recorded values. A model that reports an exact duration can still be wrong if it describes the duration as the time during which nobody crossed the bridge. The interpretation depends on the reliability of the measuring instrument.

Here is another method using a loop.

```python run
longest = current = 0
for flag in z:
    current = current + 1 if flag else 0
    longest = max(longest, current)
print(longest)
```

Agreement helps us detect implementation mistakes. Both programs depend on the same assumption about what a zero represents. We cannot resolve that assumption by comparing their numerical outputs.

## Review is part of the cost {#speed}

Four agents finish in ten minutes what one agent needs forty minutes for. Then you read four patches (sets of changes to files), and your reading takes as long as before. The time you save is smaller than it looks, and this section computes how much smaller.

Assume the parallel work can be divided continuously or evenly among workers, and there is a fixed amount of human review that must happen serially (one piece after another, by one person). Let $P$ be the total time spent on the agent tasks if they run in sequence, and $R$ the review time. With $n$ identical workers and ideal scheduling, the time is $T(n)=R+P/n$. The speedup relative to a single worker is $(R+P)/T(n)$. This is an idealised version of Amdahl's law.

```python run
P, R = 40, 20
for n in (1, 2, 4, 8):
    print(n, P/n + R, round((P+R)/(P/n+R),2))
```

For $m$ indivisible jobs of equal duration $t$, the ideal time is $R+t\lceil m/n\rceil$, where $\lceil x\rceil$ means $x$ rounded up to a whole number. Uneven division leaves some workers idle.

```python run
import math
print("divisible:", 3*10/2, "indivisible:", 10*math.ceil(3/2))
```

There is a limit as the number of workers increases. The limit is $(P+R)/R$ if $R>0$. This model assumes review takes the same amount of time regardless of how many workers produce material. If the reviewer has to compare many different patches or reconcile incompatible assumptions, the serial work can increase. The actual speedup may be much less than the formula predicts.

:::widget multi-speed How review limits parallel work
For perfectly divisible work, change the review duration and the number of workers. The parallel segment shrinks but the review segment keeps its length.
:::

:::predict With the same total agent work, can adding workers make the process take longer?
Yes, if the additional coordination or merge costs exceed the time saved by parallel execution. The ideal model omits these costs.
:::

## Separate working folders {#worktree}

If agents edit the same file in the same folder, one may overwrite the other's changes before either sees a diff (the line-by-line difference between two versions, see [Spot the difference](first_steps.html#diff)). A Git worktree is a working folder linked to an existing repository. Each worktree can have its own checked-out branch (a separate line of commits, see [Branches and conflicts](week1.html#branches)) and staging area while sharing the repository history. See the [Git worktree manual](https://git-scm.com/docs/git-worktree).

Run the following practice demonstration in a fresh temporary directory. The subshell (the commands between the outer brackets, which run in a shell of their own) stops on errors and every repository path is inside the new directory.

```bash run
(
set -e
practice=$(mktemp -d)
git init -q -b main "$practice/main"
cd "$practice/main"
printf 'claim under review\n' > report.txt
git add report.txt
git commit -qm 'initial claim'
git worktree add -qb writer "$practice/writer"
git worktree add -qb reviewer "$practice/reviewer"
printf 'computed run length\n' > "$practice/writer/result.txt"
git -C "$practice/writer" add result.txt
git -C "$practice/writer" commit -qm 'add result'
printf 'check time continuity\n' > "$practice/reviewer/check.txt"
git -C "$practice/reviewer" add check.txt
git -C "$practice/reviewer" commit -qm 'add check'
ls
git merge -q writer
git merge -q reviewer
cat result.txt check.txt
git worktree list
git -C "$practice/writer" status --short
git -C "$practice/reviewer" status --short
git worktree remove "$practice/writer"
git worktree remove "$practice/reviewer"
printf 'Practice repository: %s\n' "$practice/main"
)
```

The main folder initially has no result or check file. The merge integrates the committed files. Before removing a worktree, inspect its status and preserve any work you need. The command refuses removal of a dirty worktree (one with changes that are not committed) in ordinary use. The printed path identifies the remaining practice repository, which you can inspect and dispose of using your file manager.

These changes concern different files, so they integrate cleanly. If the writer and reviewer both edit the same line differently, Git may stop with a conflict. A conflict is evidence that you need to decide which version represents your intention. Changes to different lines may still conflict semantically. For instance, a writer can change the unit of a result from hours to days and a reviewer can retain a threshold expressed in hours. The merge can succeed while the calculation becomes meaningless.

A worktree separates paths. It does not restrict a process to those paths. An executable with access to the rest of your account can still read files outside the worktree. Treat isolation of files for coordination and isolation for security as different requirements.

## Managing sessions {#interfaces}

When several sessions are active, you need to see which ones are working and which need your input. Herdr is a terminal management interface aimed at agent workflows. Its [official site](https://herdr.dev/) provides the desktop application and links to its terminal interface. You run an agent in an appropriate terminal and use the interface to manage it. Decide where the terminal starts before asking it to edit. A terminal pane by itself provides no separate repository.

[T3 Code](https://github.com/pingdotgg/t3code) is an interface for controlling coding agents such as Claude Code and Codex. Consult its official repository for current supported providers and installation requirements. [Orca](https://github.com/stablyai/orca) describes managing agents using your existing subscriptions and offers desktop, mobile and remote runtime options. In a remote session, investigate where the files and computation live before starting a task. These interfaces manage agents. They do not make an answer correct or supply evidence that a task has finished.

For any of these tools, check the supported platform and agent runtime in the current official download instructions. Verify the actual working folder inside each session using `pwd`. If an interface creates a worktree, check its branch and status before editing. If it starts a terminal in the original project, create a separate working folder yourself when independent edits are needed. Record which session produced each patch, and use the Git history to check the resulting state rather than relying on a visual completion indicator.

## Correlated mistakes {#correlation}

Two reviewers read your report, and both say that it is fine. That feels twice as safe as one reviewer. It is not, if both learned from the same material or read the same misleading summary.

A reviewer can repeat the error of a writer. Suppose a simulated reviewer misses a planted error with probability $p$ ([Probability](chance.html#probability)). If reviewers miss independently ([Independence](chance.html#independence)), the probability that both miss is $p^2$. But the independence assumption can be unreasonable when they read the same flawed report or use the same training material.

Consider a mixture model. With probability $q$, both reviewers use the same Bernoulli draw (one random yes or no) for whether they miss an error. Otherwise they use independent draws with probability $p$. Each marginal probability of missing (the probability for one reviewer alone) is still $p$. The joint probability is $qp+(1-q)p^2$. This simple construction has positive correlation when $0<p<1$ and $q>0$: the two misses tend to happen together. With $p=0.2$ and $q=0.7$ the joint probability is $0.14+0.012=0.152$, almost four times the independent value $0.04$.

```python run
import numpy as np
rng = np.random.default_rng(2027)
p, q = .2, .7
a = rng.random(100000) < p
b = np.where(rng.random(len(a)) < q, a, rng.random(len(a)) < p)
print(round(a.mean(),3), round(b.mean(),3), round((a & b).mean(),3))
print(q*p+(1-q)*p*p)
```

:::widget multi-errors Shared assumptions and missed mistakes
Change the amount of shared reasoning. Compare the chance that both reviewers miss an error with the independent calculation.
:::

The simulation is an illustration of a probability model. It gives no estimate of actual reviewer accuracy. To measure accuracy you would need a collection of representative tasks with established answers or planted mistakes, and a way to count what the reviewers detect. A test on one planted mistake is a useful diagnostic, but it cannot establish a detection probability.

## A protocol for your team {#protocol}

Two agents that start without an agreement often solve two slightly different problems, and you find out only when their numbers disagree. A few rules, written down before anybody starts, prevent this.

Before assigning work, write the claim and the conditions under which you would reject it. Give each agent the same source data and a clear output path. For independent solutions, keep the initial answers private until both are finished. Ask each agent to describe its reasoning and the assumptions needed. Then compare the outputs yourself.

For a writer and reviewer, ask the writer to produce a patch and a reproduction command. Give the reviewer the claim and patch, and require findings with evidence. The reviewer should report the smallest counterexample it can find. A reviewer who automatically rewrites the implementation makes it difficult to track which claim was challenged. Keep the review report and decide which fixes to accept.

For a split by file, establish an interface before either agent edits. Define column names, units, treatment of missing records and the return type of functions. A function that returns the mean given observed hours has a different interpretation from a function that estimates a daily mean using imputed hours (missing hours filled in with estimated values). The test should exercise the interface between functions as well as the functions individually.

When a session is blocked by model availability, you can carry out the same procedure with classmates. Assign one person to calculate and another to check the assumptions. Exchange scripts without exchanging conclusions. You can reproduce every numerical example on this page offline.

:::exercise Find the bound
Under the example time model, compute the limiting speedup and the speedup with two workers.
---solution---
```python run
print((P+R)/R, (P+R)/(R+P/2))
```
The limit comes from letting the parallel term tend to zero while keeping the review time positive. With a finite number of workers the parallel term remains positive. The difference explains why you may gain little from adding more workers when review occupies much of the total time.
:::

:::exercise Check shared errors
Calculate the probability of both reviewers missing when they share every draw, compared with independent draws.
---solution---
```python run
print(p, p*p)
```
When they share the same draw, detection by either is equivalent to detection by both, so the joint failure probability is the marginal probability. Independence gives the product. Both cases can have the same marginal accuracy, illustrating why individual reviewer quality alone does not determine combined quality.
:::

:::exercise Review the bridge claim
Find the first and last timestamps in the longest zero run and explain what is established.
---solution---
```python run
group = (z != z.shift()).cumsum()
segment = d[group == runs.idxmax()]
print(segment.timestamp.min(), segment.timestamp.max(), len(segment))
```
The timestamps and length describe consecutive stored zero counts. They do not establish that the traffic was zero. The result should prompt investigation of the sensor or collection process, and an analysis should document how it treats these suspicious observations.
:::

## Decisions {#questions}

:::quiz
Two independent scripts use the same defective input file and agree. What has their agreement checked?
- [x] Some implementation differences. :: Distinct calculations can reveal algorithmic errors while sharing errors inherited from the same input.
- [ ] Correctness of the input. :: Both scripts can be fooled by the same stored values without independent measurement evidence.
- [ ] Cause of the defect. :: Agreement on a calculation does not identify why the input file contains a defect.
- [ ] Independent measurement. :: Both methods read the same file, so the measurements themselves are shared.
:::
:::quiz
In the ideal time model with positive review cost, which term remains as workers increase without bound?
- [ ] Parallel work. :: Dividing fixed parallel work by increasingly many workers makes its contribution approach zero.
- [x] Review time. :: The review is serial by assumption, so its duration remains part of the total.
- [ ] Zero. :: The positive serial review duration remains even if the parallel duration approaches zero.
- [ ] Number of workers. :: The number of workers enters the denominator of the parallel term, not as a duration.
:::
:::quiz
A writer changes a committed file in a separate worktree on its own branch. When does that committed change enter main?
- [ ] Immediately upon typing. :: The working folders are separate, and editing a file does not change the main branch.
- [ ] When a reviewer looks at it. :: Reading the patch does not integrate the commit into another branch.
- [x] When integrated into main. :: The selected commit must be integrated, for example through a merge, to change main.
- [ ] When the terminal closes. :: Closing a session does not merge branch histories or commit its outstanding modifications.
:::
:::quiz
In the shared draw model, q equals one. What is the probability both miss?
- [ ] The square of p. :: That expression assumes independence, whereas the draws are identical under this setting.
- [ ] Zero. :: Both can miss together whenever their common draw falls in the miss event.
- [ ] Twice p. :: Adding marginal probabilities double counts the shared event of both missing.
- [x] p. :: The events coincide, so their intersection has exactly the marginal probability.
:::
:::quiz
An agent in a worktree has ordinary unrestricted user permissions. Can it edit the original folder?
- [x] Yes, if the account permits it. :: A worktree separates working directories but does not enforce operating system access restrictions.
- [ ] No, because it has a different branch. :: Branch names do not change the process permissions to files elsewhere.
- [ ] No, because Git prevents writing. :: Git tracks file changes and does not act as a general filesystem sandbox.
- [ ] Only after merging. :: A merge changes history and working files but does not grant the process filesystem permissions.
:::
:::quiz
Two patches merge cleanly but use different units for the same value. What is needed before acceptance?
- [ ] Another automatic merge. :: A textual merge cannot resolve the semantic mismatch between the units of different calculations.
- [x] A check of the interface and units. :: An integration test can expose incompatibility even when there is no textual conflict.
- [ ] A new model subscription. :: Changing the model cannot itself establish the intended units or guarantee compatibility.
- [ ] A larger worktree. :: The directory arrangement does not resolve an inconsistency in the meaning of shared values.
:::
:::quiz
You want two genuinely different implementations of a known calculation. Which brief best helps?
- [ ] Give the second agent the first implementation. :: This encourages reuse of the same algorithm and may preserve its mistakes.
- [ ] Ask both to share one output file. :: This risks overwriting output and makes independent comparison difficult.
- [x] Give each the specification and distinct output path. :: Separate outputs and independent reasoning make comparison possible before integrating any changes.
- [ ] Accept whichever gives an answer first. :: Completion speed supplies no evidence that either implementation matches the specification.
:::
:::quiz
A session shows that it finished. The agreed acceptance criterion is a passing reproducible test. What do you need?
- [ ] A screenshot of the session status. :: The status shows session activity rather than the result of the acceptance test.
- [ ] Another completion message. :: Repeated assertions of completion do not supply evidence of test execution or correctness.
- [ ] A more detailed agent profile. :: A profile can shape actions but cannot substitute for checking the actual output.
- [x] Run the specified test on the integrated code. :: The agreed test provides concrete evidence about the version that the team intends to use.
:::

## Key terms {#terms ref}

:::cards
- Worktree :: Separate working directory linked to a repository.
- Branch :: Named line of Git history.
- Merge :: Integration of histories.
- Conflict :: Incompatible changes requiring resolution.
- Serial work :: Work that cannot overlap with other work in the assumed schedule.
- Speedup :: Original execution time divided by new execution time.
- Reviewer :: An agent or person who examines a claim and its evidence.
- Independence :: Joint event probability equals product of marginal probabilities.
- Correlated errors :: Errors whose occurrence is statistically associated.
- Interface :: Agreement about inputs and outputs.
- Counterexample :: Instance that falsifies a universal claim.
- Acceptance criterion :: Observable condition required to accept work.
:::
