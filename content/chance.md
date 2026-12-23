# Chance from zero

This page is for you if you have never taken a course in probability or statistics. You need calculus, a little linear algebra, and basic programming. You will learn the six ideas that week 4 uses all the time: probability, distribution, mean, spread, independence, and the surprising fact that an average is itself random. Each idea starts from a situation, then you let the computer play it many times, and only then comes the formula. Allow about 45 minutes. Nothing is handed in, and you can stop after any section.

## Is the game unfair, or am I unlucky? {#why}

In a game, a treasure box contains a rare sword with probability 10%. So the shop says. You open 20 boxes and find no sword. Is the shop lying?

Most people have a feeling about this, and feelings about chance are often wrong. Let us calculate. One box has no sword with probability $0.9$. If the boxes do not influence each other, 20 boxes in a row have no sword with probability

$$0.9\times 0.9\times\cdots\times 0.9 = 0.9^{20}\approx 0.12 .$$

So if the shop tells the truth, about one player in eight has your bad luck. Your result is annoying, but it is no evidence of a lie. After 60 boxes without a sword the number would be $0.9^{60}\approx 0.002$, and it would be time to complain.

This is the question behind most of statistics: **I have seen something remarkable. Would it also happen if nothing special were going on?** You will ask it about boxes here, about bicycles in week 4, and about models in week 5.

:::quiz
The probability $0.12$ in this example is the probability of what?
- [ ] That the shop is lying. :: The calculation assumed that the shop tells the truth. It cannot at the same time give the probability that it lies.
- [ ] That the next box contains a sword. :: That is 0.1 for every box, whatever happened before.
- [x] That a player finds no sword in 20 boxes, if the shop tells the truth. :: It is a statement about results in a world with a known rule. The words "if the shop tells the truth" are part of it.
- [ ] That you will never find a sword. :: The number is about exactly 20 boxes.
:::

## Probability: what happens in the long run {#probability}

What does "10%" mean? You cannot see it in one box. A box has a sword or it has none. The number describes what happens when you open **very many** boxes: the fraction with a sword comes close to $0.1$.

You cannot open ten thousand boxes by hand. A computer can. It plays the same game again and again with different luck and writes down each result. This is a **simulation**.

```python run
import numpy as np
rng = np.random.default_rng(2027)

u = rng.random(5)
print(u.round(2))
print(u < 0.1)
```

Two lines of explanation, because we use them on the whole page.

- `rng` is a **random number generator**. `rng.random(5)` gives five numbers between 0 and 1, spread evenly. The number `2027` is the **seed**. It works like the seed of a generated game world: the same seed gives the same world. With it, you will see exactly the numbers on this page.
- `u` is an **array**, NumPy's word for a vector. `u < 0.1` compares every entry and gives a vector of `True` and `False`. A number between 0 and 1 is below $0.1$ in 10% of the cases, so `True` plays the part of "sword".

Python counts `True` as 1 and `False` as 0. The mean of such a vector is therefore the **fraction** of `True`.

```python run
swords = rng.random(100_000) < 0.1
for n in [10, 100, 1000, 10_000, 100_000]:
    print(n, "boxes: fraction with a sword", swords[:n].mean())
```

The fraction moves around at first and then settles near $0.1$. You know this pattern from calculus: it looks like a sequence with a limit. There is one difference. A sequence like $1/n$ comes closer to its limit in every step. Here the fraction can also move away for a while. Only a large distance becomes less and less likely. This fact is called the **law of large numbers**.

:::warn The boxes have no memory
After 20 empty boxes, many people believe that a sword must come soon. It does not have to. The next box still has probability $0.1$. In the long run the fraction approaches $0.1$ because the early bad luck is *diluted* by thousands of later boxes, not because it is *repaid*.
:::

:::quiz
A coin has shown heads five times in a row. You and a friend bet on the next toss. What is the probability of heads, if the coin is fair?
- [ ] Less than one half, because tails is due. :: The coin does not remember. Nothing pushes the next toss towards tails.
- [x] One half, as before. :: "Fair" and "independent tosses" mean exactly this. If you doubt that the coin is fair, that is a different question, and five tosses are weak evidence.
- [ ] More than one half, because heads is on a run. :: For a fair coin a run has no influence on the next toss either.
- [ ] $0.5^6$. :: This is the probability of six heads in a row, asked before the first toss. Five of them have already happened.
:::

Now replay the original question. One player opens 20 boxes. We need many players, so we use a matrix: **one row per player, one column per box**.

```python run
boxes = rng.random((10_000, 20)) < 0.1
found = boxes.sum(axis=1)
print(boxes.shape, found.shape)
print("first ten players found:", found[:10])
print("fraction with no sword :", (found == 0).mean())
print("exact answer           :", round(0.9**20, 4))
```

`axis=1` means: add **along each row**, so that one number per player remains. In linear algebra this is the product $A\mathbf 1$ of the matrix with a vector of ones. The simulation and the formula agree in the first two digits. This is typical. A simulation gives an approximate answer, also in cases where you do not know a formula.

:::quiz
You have the matrix `boxes` with one row per player and one column per box. What does `boxes.sum(axis=0)` give?
- [ ] The number of swords of each player. :: That is `axis=1`, a sum along each row.
- [ ] The total number of swords. :: Without `axis`, NumPy adds everything.
- [ ] An error, because the entries are `True` and `False`. :: They count as 1 and 0, so they can be added.
- [x] For each of the 20 box positions, the number of players who found a sword there. :: `axis=0` adds down each column. The result has 20 entries, one per column.
:::

:::exercise How long until most players have a sword?
How many boxes must a player open so that the probability of at least one sword is more than one half? Find the answer with a formula, and check it with a simulation.
---solution---
The probability of no sword in $n$ boxes is $0.9^n$. We need $1-0.9^n>\tfrac12$, so $0.9^n<\tfrac12$ and $n>\ln 0.5/\ln 0.9\approx 6.58$. Seven boxes are enough, not five, although $5\times 10\%=50\%$ looks convincing.

```python run
for n in [5, 6, 7]:
    lucky = (rng.random((100_000, n)) < 0.1).any(axis=1).mean()
    print(n, "boxes  simulated", round(lucky, 3), " exact", round(1 - 0.9**n, 3))
```
`any(axis=1)` asks for each row whether at least one entry is `True`. Adding the probabilities, $5\times0.1$, counts players with two swords twice.
:::

## Distribution: all results and how often {#distribution}

"On average a player finds two swords." This sentence is true, and it hides the interesting part. Some players find none and are angry. Some find five and tell everybody. If you know only the average, you cannot say whether *your* result is unusual. For this you need the whole picture: **which results are possible, and how often each one happens**. This is called a **distribution**.

For the boxes, count how many players found 0, 1, 2, ... swords.

```python run fig
import matplotlib.pyplot as plt
values, counts = np.unique(found, return_counts=True)
fig, ax = plt.subplots(figsize=(8, 3.2))
ax.bar(values, counts / len(found))
ax.set(xlabel="swords in 20 boxes", ylabel="fraction of players")
```

The heights add up to 1, because every player is in exactly one bar. To find how unusual "five or more" is, add the heights from 5 to the right.

```python run
print("five or more swords:", (found >= 5).mean())
```

Swords can be counted. Waiting times, lengths and temperatures cannot: between two values there is always another one. For such quantities we use intervals. This picture is a **histogram**: each bar shows how many values fall into one interval.

Now make the intervals narrower and use more data. The steps become a smooth curve, which is called the **density**. You have seen this step before, in the definition of the integral. The bars are a Riemann sum, and

$$\text{probability of a value between } a \text{ and } b=\int_a^b f(x)\,dx .$$

:::key Probability is area
For a quantity that can take every value in an interval, the **height** of the curve is not a probability. The **area** under it is. The whole area is 1. The probability of exactly one value, for example a height of exactly 170 cm with infinitely many zeros, is $\int_a^a f=0$.
:::

:::widget ch-area From bars to an area
Move the two sliders for a and b. The shaded area is the probability between them. Then make the intervals narrower and watch the bars approach the curve.
:::

:::quiz
A density has height $f(170)=0.05$ at 170 cm. What does this say?
- [x] About 5% of the people are between 169.5 and 170.5 cm tall. :: The area of a strip with width 1 and height about 0.05 is about 0.05. This is correct if the curve is nearly flat over the strip.
- [ ] 5% of the people are exactly 170 cm tall. :: The probability of one exact value is zero. The height of the curve is not a probability.
- [ ] 5% of the people are shorter than 170 cm. :: That would be the area to the left of 170.
- [ ] The average height is 170 cm. :: One point of the curve does not give the average.
:::

## Mean and standard deviation: the centre and the spread {#spread}

Two bus lines both take 30 minutes on average. One always needs between 28 and 32 minutes. The other needs 10 minutes on a good day and 60 on a bad day. Which one do you take to an examination? The average is the same, so you need a second number: how far the values usually are from their average.

Write the data as a vector $x=(x_1,\dots,x_n)$. The **mean** is $\bar x=\frac1n\sum x_i$. Now look at the vector of the distances from it, $x-\bar x\mathbf 1$. How large is it? Linear algebra has an answer for the size of a vector: its length. We square the length, divide by the number of entries, and take the root at the end:

$$\text{variance}=\frac{\lVert x-\bar x\mathbf 1\rVert^2}{n},\qquad \text{standard deviation}=\sqrt{\text{variance}} .$$

The **standard deviation** has the same unit as the data. You can read it as a typical distance from the mean.

```python run
steady = np.array([29, 31, 30, 28, 32, 30])
wild = np.array([12, 55, 20, 38, 10, 45])
for name, x in [("steady", steady), ("wild", wild)]:
    d = x - x.mean()
    print(name, " mean", x.mean(), " distances", d, " sd", round(np.sqrt((d @ d) / len(x)), 2))
```

`d @ d` is the dot product, so it is the squared length. `x.std()` does the same calculation in one call.

Why not take the average of the distances themselves? Because positive and negative distances cancel. Their sum is always zero: the vector $x-\bar x\mathbf 1$ is orthogonal to $\mathbf 1$.

:::note Dividing by n or by n − 1
In many books, and later in this course, you see $n-1$ instead of $n$. The reason is that the distances are measured from the mean of the *same* data, which makes them slightly too small. Dividing by $n-1$ corrects this. In NumPy it is `x.std(ddof=1)`. For large $n$ there is almost no difference.
:::

:::quiz
You add 10 to every value of a data set. What happens?
- [ ] Mean and standard deviation both grow by 10. :: The distances from the mean do not change when everything moves together.
- [x] The mean grows by 10, and the standard deviation stays the same. :: Moving all points and their centre by the same amount leaves the vector of distances unchanged.
- [ ] Nothing changes. :: The centre has moved.
- [ ] The standard deviation grows by $\sqrt{10}$. :: It would change only if you stretched the data, for example by multiplying.
:::

:::exercise Which box do you buy?
Box A always contains 10 coins. Box B contains 0 coins with probability 0.9 and 100 coins with probability 0.1. Calculate mean and standard deviation of the coins in each box. You need at least 50 coins today and can buy one box. Which one do you take?
---solution---
The mean of B is $0.9\times0+0.1\times100=10$, the same as for A. For the variance, weight each squared distance with its probability: $0.9\times(0-10)^2+0.1\times(100-10)^2=90+810=900$. The standard deviation of B is 30 coins, and that of A is 0.

```python run
coins = np.where(rng.random(100_000) < 0.1, 100, 0)
print("mean", round(coins.mean(), 1), " sd", round(coins.std(), 1))
```
If you need 50 coins, only B can help, with probability 0.1. If you need 10 coins for certain, only A is safe. The mean alone cannot tell the two boxes apart.
:::

## Independence: when squares add {#independence}

You throw a die twice. The first result tells you nothing about the second. Two quantities are **independent** if knowing one does not change the probabilities of the other. It matters because almost every formula in statistics assumes it, and real data often break it. Today's temperature tells you a lot about tomorrow's.

What happens to the spread when you add two independent quantities? Many people expect the standard deviations to add. Try it.

```python run
a = rng.normal(0, 3, 100_000)
b = rng.normal(0, 4, 100_000)
print("sd of a, b      :", round(a.std(), 2), round(b.std(), 2))
print("sd of a + b     :", round((a + b).std(), 2))
print("sd of a + a     :", round((a + a).std(), 2))
```

`rng.normal(m, s, n)` draws `n` values with mean `m` and standard deviation `s`. The next section explains the name.

The result is not $3+4=7$. It is $5$, and $3^2+4^2=5^2$. This is the theorem of Pythagoras, and that is no accident. For independent quantities, the vectors of distances from the mean are nearly orthogonal in a large sample, and for orthogonal vectors $\lVert u+v\rVert^2=\lVert u\rVert^2+\lVert v\rVert^2$. So for independent quantities the **variances** add, not the standard deviations.

The last line shows the opposite case. `a` is certainly not independent of itself. Both vectors point in the same direction, and the lengths add: $3+3=6$.

:::key What to remember
Independent errors partly cancel. Errors that move together do not. This is why 100 measurements from one broken thermometer do not help you, while 100 independent measurements do.
:::

:::quiz
Three independent waiting times each have a standard deviation of 2 minutes. What is the standard deviation of their sum?
- [ ] 6 minutes :: This would be correct if the three always moved together. Independent times partly cancel.
- [ ] 2 minutes :: The sum varies more than a single waiting time.
- [x] about 3.5 minutes :: The variances add: $4+4+4=12$, and $\sqrt{12}\approx3.46$.
- [ ] 12 minutes :: This is the variance, in square minutes. Take the square root.
:::

## The normal curve {#normal}

The height of people, the error of a careful measurement, the total of 100 dice: very different things, and their histograms have nearly the same shape, a bell. When you know this shape, two numbers are enough to answer "is this value unusual?".

The bell is called the **normal distribution**. Its density is

$$f(x)=\frac{1}{\sigma\sqrt{2\pi}}\,e^{-\frac{(x-\mu)^2}{2\sigma^2}} ,$$

where $\mu$ (*mu*) is the mean and $\sigma$ (*sigma*) is the standard deviation. You do not need to learn the formula. Notice only that $x$ appears as $(x-\mu)/\sigma$: the **distance from the mean, counted in standard deviations**. Three areas are worth remembering.

| Distance from the mean | Area under the curve |
|---|---|
| within 1 standard deviation | about 68% |
| within 2 standard deviations | about 95% |
| within 3 standard deviations | about 99.7% |

Where does the bell come from? Often from **adding many independent things**. One die is flat: every number has the same probability. The total of many dice is not.

```python run
for k in [1, 2, 10, 50]:
    total = rng.integers(1, 7, size=(50_000, k)).sum(axis=1)
    z = (total - total.mean()) / total.std()
    print(f"{k:2} dice: within 1 sd {np.mean(abs(z) <= 1):.3f}   within 2 sd {np.mean(abs(z) <= 2):.3f}")
```

With 50 dice the fractions are close to 0.68 and 0.95. The totals are whole numbers, so they cannot fit exactly. This fact, that sums of many independent parts look normal, is called the **central limit theorem**.

:::warn Not everything is a bell
Income, waiting times and the number of bicycles per hour are often far from normal. The 68 and 95 percent are then wrong. Look at a histogram before you use them.
:::

:::quiz
The heights in a group are normal with mean 170 cm and standard deviation 8 cm. How unusual is a person of 190 cm?
- [x] Rare: 2.5 standard deviations above the mean. :: Only about 5% of the values are more than 2 standard deviations away, on both sides together. At 2.5 it is about 1%, and half of these are tall.
- [ ] Very common, because 190 is close to 170. :: "Close" must be measured in standard deviations. The distance is 2.5 of them.
- [ ] Impossible, because it is outside the 95%. :: Outside 95% means that about 5% are there. Rare is not impossible.
- [ ] It cannot be said without the formula of the curve. :: The distance in standard deviations and the table are enough for a rough answer.
:::

## An average is random too {#average}

You want to know how long students need to get to the university. You ask 25 people and calculate the average: 41.4 minutes. Your friend asks 25 other people and gets 39.8. Nobody made a mistake. You asked different people, so you got a different average. **An average that comes from a random sample is itself random.** If you forget this, you will explain differences that need no explanation.

How much do averages differ? Simulate many friends. Each one asks 25 people from the same population, with a true mean of 40 minutes and a standard deviation of 5.

:::predict The single travel times have a standard deviation of 5 minutes. Guess the standard deviation of the averages of 25 people.
```python run
people = rng.normal(40, 5, size=(20_000, 25))
averages = people.mean(axis=1)
print("sd of single people:", round(people.std(), 2))
print("sd of the averages :", round(averages.std(), 2))
print("first five friends :", averages[:5].round(1))
```
The answer is 1 minute, five times smaller. High and low values in one sample partly cancel.
:::

You can derive this from what you know. The sum of $n$ independent values has variance $n\sigma^2$, so its standard deviation is $\sqrt n\,\sigma$. The average is the sum divided by $n$:

$$\text{sd of the average}=\frac{\sqrt n\,\sigma}{n}=\frac{\sigma}{\sqrt n}.$$

This number has its own name, the **standard error**. Keep two things apart:

| | Question | Here |
|---|---|---|
| **standard deviation** | How different are single people? | 5 minutes |
| **standard error** | How different are averages of $n$ people? | $5/\sqrt{25}=1$ minute |

More data make the average more reliable. They do not make people more equal. And the root is expensive: to halve the standard error you need **four** times as many people.

:::widget ch-average Single values and averages
Choose how many people each friend asks. The first picture shows the samples of four friends. Below it are the single travel times and the averages of 2000 friends. Which of the two histograms becomes narrow?
:::

:::quiz
You raise the sample from 100 to 400 people. What happens to the standard error?
- [ ] It becomes four times smaller. :: The variance of the average becomes four times smaller. The standard error is its root.
- [ ] It stays the same, because the people are the same kind of people. :: The spread of single people stays the same. The average becomes more reliable.
- [ ] It doubles. :: More independent data never make the average less reliable.
- [x] It is halved. :: $\sigma/\sqrt{400}$ is half of $\sigma/\sqrt{100}$.
:::

:::exercise Two classes
Class A has 9 students and an average of 78 points. Class B has 9 students and an average of 72. In both classes the standard deviation of single students is about 12. Is class A better, or could this be luck? Use the standard error of each average and the rule for the variance of a sum of independent quantities. It holds for a difference too.
---solution---
Each average has a standard error of $12/\sqrt9=4$ points. The variance of the difference is $4^2+4^2=32$, so its standard deviation is $\sqrt{32}\approx5.7$. The observed difference of 6 points is about one standard deviation. If both classes were equally good, a difference of this size or more, in one direction or the other, would appear in roughly 30% of the cases.

```python run
diff = rng.normal(0, 4, 100_000) - rng.normal(0, 4, 100_000)
print("sd of the difference       :", round(diff.std(), 2))
print("fraction at least 6 points :", round(np.mean(abs(diff) >= 6), 3))
```
This does **not** show that the classes are equal. It shows that these data cannot tell. This is how week 4 argues: build a world in which nothing is going on, replay it, and look where your result falls.
:::

You are ready for [week 4](week4.html).

## All words on one page {#words ref}

| Idea | In one sentence | In NumPy |
|---|---|---|
| probability | the fraction in the long run | `(x < 0.1).mean()` |
| simulation | playing the same rules many times with different luck | `rng.random((replays, n))` |
| distribution | all possible results and how often each happens | `np.unique`, a histogram |
| density | a curve whose area is probability | |
| mean | the centre | `x.mean()` |
| standard deviation | a typical distance from the mean | `x.std()` |
| independence | knowing one tells you nothing about the other | separate draws |
| standard error | how much an average moves from sample to sample | `x.std(ddof=1) / np.sqrt(n)` |

:::cards
- probability :: the fraction of times something happens when you repeat it very often
- law of large numbers :: the observed fraction or average settles near the true value as the number of independent repetitions grows
- simulation :: letting the computer play the same rules many times
- seed :: the number that fixes the random numbers; the same seed gives the same numbers
- distribution :: which results are possible, and how often each one happens
- density :: a curve; the area between $a$ and $b$ is the probability of a value there
- variance :: the squared length of the vector of distances from the mean, divided by $n$
- standard deviation :: the root of the variance; a typical distance from the mean
- independent :: knowing one quantity does not change the probabilities of the other
- variance of a sum :: for independent quantities the variances add
- normal distribution :: the bell curve; about 95% lies within 2 standard deviations of the mean
- standard error :: the standard deviation of an average; $\sigma/\sqrt n$ for independent values
:::
