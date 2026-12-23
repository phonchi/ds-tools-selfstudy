# Neural networks in one sitting

### What you will be able to do

Build a small neural network from NumPy arrays and explain every line. Compute a forward pass and a backward pass by hand for a network with one hidden layer, and test your gradient against finite differences. Train the network with gradient descent, see what the learning rate and the starting weights do, and recognise overfitting. Compare a network honestly with a linear model and a tree on the hourly bridge counts, and state what the universal approximation theorem does and does not promise.

Work from the top: the Python examples share one session. Do the hand calculation in the backpropagation section with pen and paper before you run the code. The page takes two to three hours. Lectures on machine learning usually assume the chain rule, the idea of a loss, and the vocabulary in the last section.

## From a line to a neuron {#neuron}

This page is useful if you have heard the words "neural network" and want to see that it is built from the calculus and linear algebra you already have. It starts with a curve that a straight line cannot follow.

On weekdays the Fremont Bridge counter shows two peaks, one in the morning and one in the late afternoon. Take the weekdays of 2022 and 2023 and average the recorded count for each hour of the day.

```python run title="Mean recorded count by hour, weekdays 2022 to 2023"
import numpy as np, pandas as pd
from src.bridge import load_hourly, load_weather

h = load_hourly().dropna()
h = h[h.timestamp < "2026-11-13"]               # before the run of zeros
h = h.assign(date=h.timestamp.dt.normalize(), hour=h.timestamp.dt.hour,
             weekend=(h.timestamp.dt.day_of_week >= 5).astype(int)).merge(load_weather(), on="date")
wk = h[(h.weekend == 0) & (h.timestamp >= "2022-01-01") & (h.timestamp < "2024-01-01")]
profile = wk.groupby("hour")["total"].mean()
print(profile.round(0).astype(int).to_dict())
slope, intercept = np.polyfit(wk["hour"], wk["total"], 1)
r2 = np.corrcoef(wk["hour"], wk["total"])[0, 1] ** 2
print(f"best straight line: count = {intercept:.1f} + {slope:.2f} * hour,  R^2 = {r2:.2f}")
```

The mean climbs to 273 at 08:00, falls to about 90 around midday, climbs to 359 at 17:00 and falls again. The best straight line through these data rises by 4.54 counts per hour and explains 7 percent of the variance. The variance measures how far the counts spread around their mean ([Mean and standard deviation](chance.html#spread)), so 93 percent of that spread is left unexplained. No straight line can go up, down, up and down. A model of this curve has to bend.

A linear model is $\hat y = w^\top x + b$: multiply each input by a weight, add them, add a constant $b$ called the **bias**. A **neuron** (also called a **unit**) does the same and then passes the result through a fixed non-linear function $\varphi$, the **activation**:

$$z = w^\top x + b, \qquad h = \varphi(z).$$

The number $z$ is the **pre-activation** and $h$ is the unit's output. Three common activations:

| Name | $\varphi(z)$ | Range | Derivative $\varphi'(z)$ |
|---|---|---|---|
| ReLU (rectified linear unit) | $\max(0, z)$ | $[0, \infty)$ | 1 if $z > 0$, 0 if $z < 0$ |
| tanh | $\dfrac{e^{z} - e^{-z}}{e^{z} + e^{-z}}$ | $(-1, 1)$ | $1 - \tanh^2 z$ |
| sigmoid | $\sigma(z) = \dfrac{1}{1 + e^{-z}}$ | $(0, 1)$ | $\sigma(z)(1 - \sigma(z))$ |

A **neural network** is a composition of layers of such units: the outputs of one layer are the inputs of the next. A layer between the input and the output is called a **hidden layer**, because its values are not observed in the data.

### Why the activation must be non-linear

Suppose you stack two layers and forget the activation: $h = W_1 x + b_1$ and $\hat y = W_2 h + b_2$. Substitute the first into the second:

$$\hat y = W_2(W_1 x + b_1) + b_2 = (W_2 W_1)\,x + (W_2 b_1 + b_2).$$

That is one linear layer with weight matrix $W_2 W_1$ and bias $W_2 b_1 + b_2$. The same substitution works for any number of layers. A hundred linear layers represent only functions that one linear layer can represent. (They may represent fewer: a narrow layer in the middle limits the rank of the product.)

```python run title="Two linear layers are one linear layer"
rng = np.random.default_rng(2027)
W1, b1 = rng.normal(size=(3, 2)), rng.normal(size=3)
W2, b2 = rng.normal(size=(1, 3)), rng.normal(size=1)
x = np.array([0.5, -1.0])
print("two layers:", W2 @ (W1 @ x + b1) + b2)
print("one layer: ", (W2 @ W1) @ x + (W2 @ b1 + b2))
```

### A problem that no linear model solves

The smallest example of what is lost is called XOR (exclusive or). There are four points. The label is 1 when exactly one coordinate is 1.

| $x_1$ | $x_2$ | label |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 1 | 0 |

A **classifier** is a model whose output is a category, here the label 0 or 1 ([What is a model?](week5.html#model)). A linear classifier predicts 1 when $w_1 x_1 + w_2 x_2 + b > 0$. Suppose one classified all four points correctly. The four rows give four conditions:

$$b \le 0, \qquad w_1 + b > 0, \qquad w_2 + b > 0, \qquad w_1 + w_2 + b \le 0 .$$

Add the two middle conditions: $w_1 + w_2 + 2b > 0$, so $w_1 + w_2 + b > -b$. The first condition says $-b \ge 0$. Hence $w_1 + w_2 + b > 0$, which contradicts the last condition. So no weights exist. The proof used nothing but the four rows.

Two hidden ReLU units are enough. Take $h_1 = \max(0, x_1 + x_2)$ and $h_2 = \max(0, x_1 + x_2 - 1)$, and output $h_1 - 2h_2$.

```python run title="XOR with two hidden units, weights written by hand"
X_xor = np.array([[0, 0], [1, 0], [0, 1], [1, 1]], dtype=float)
W1 = np.array([[1.0, 1.0], [1.0, 1.0]])         # one row per hidden unit
b1 = np.array([0.0, -1.0])
w2 = np.array([1.0, -2.0])
Z = X_xor @ W1.T + b1
H = np.maximum(Z, 0)
print("hidden values:\n", H)
print("output:", H @ w2)
best_linear = np.linalg.lstsq(np.c_[X_xor, np.ones(4)], np.array([0, 1, 1, 0.0]), rcond=None)[0]
print("best linear fit (w1, w2, b):", best_linear.round(3), " its predictions:", (np.c_[X_xor, np.ones(4)] @ best_linear).round(3))
```

The first unit counts how many inputs are on (0, 1, 1, 2). The second switches on only when both are on. Subtracting it twice brings the last row back to 0. The best linear fit, by contrast, predicts 0.5 for every point: it has learned nothing.

Look at what the hidden layer did. In the hidden coordinates $(h_1, h_2)$ the four points are $(0,0)$, $(1,0)$, $(1,0)$, $(2,1)$, and there a single line, $h_1 - 2h_2 = 0.5$, separates the classes. The hidden layer computed **new features** in which the problem is linear. That is the main idea of a neural network: it learns the features and the linear model on top of them at the same time.

:::quiz
A colleague builds a network with three hidden layers of 50 units each for the hourly bridge counts, and by mistake uses the identity $\varphi(z) = z$ as activation in every layer. The inputs are `hour` and `weekend`. Assume training finds the best possible weights. What will the fitted function of `hour` look like on weekdays?
- [ ] A curve with two peaks, because 150 units give enough flexibility. :: The number of units does not matter without a non-linear activation. A composition of linear maps is one linear map.
- [x] A straight line in `hour`, the same as ordinary linear regression would give. :: With identity activations the whole network equals $w^\top x + b$ for some $w$ and $b$, so the best it can do is the least-squares line, which explains about 7 percent of the variance here.
- [ ] A piecewise linear curve with up to 150 corners. :: Corners come from ReLU units, each of which bends once. The identity never bends.
- [ ] A constant, because gradients vanish in deep linear networks. :: Nothing forces the slope to zero. The network can still represent and reach any linear function.
:::

:::exercise A different labelling
Change the XOR table so that the label is 1 for the points $(0,0)$ and $(1,1)$ and 0 for the other two (this function is called XNOR). (a) Show, with the same kind of argument, that no linear classifier labels all four points correctly. (b) Change one line of the hand-built network so that it computes the new labels exactly.
---solution---
(a) Correct classification now needs $b > 0$, $w_1 + b \le 0$, $w_2 + b \le 0$ and $w_1 + w_2 + b > 0$. Add the two middle conditions: $w_1 + w_2 + 2b \le 0$, so $w_1 + w_2 + b \le -b < 0$, because $b > 0$. This contradicts the last condition.

(b) The new label is one minus the old one. The hidden layer can stay. Change the output to $1 - h_1 + 2h_2$, that is, output weights $(-1, 2)$ and an output bias of 1.

```python run
print("XNOR output:", 1 + np.maximum(X_xor @ W1.T + b1, 0) @ np.array([-1.0, 2.0]))
```

The hidden features are reused and only the last linear step changes. This is typical: hidden layers that are useful for one task are often useful for a related one.
:::

## The forward pass, with shapes {#forward}

Before a network can learn, it must compute: numbers go in and a prediction comes out. Written for all examples at once, one wrong shape can give wrong numbers with no error message. This section fixes the shapes once, so that every later section can rely on them.

Computing the output of a network from its input is called the **forward pass**. With one hidden layer of $H$ units and $d$ inputs:

$$z = W_1 x + b_1, \qquad h = \varphi(z), \qquad \hat y = w_2^\top h + b_2 .$$

Here $W_1$ is an $H \times d$ matrix (row $j$ holds the weights of hidden unit $j$), $b_1$ and $w_2$ are vectors of length $H$, and $b_2$ is a number. The network has $Hd + H + H + 1$ parameters.

Most errors in neural network code are shape errors, so fix one convention and keep it. In this page, as in scikit-learn, **each row of the data matrix is one example**. A batch of $n$ examples is an $n \times d$ array `X`. Then all $n$ forward passes are three lines:

```python run title="A forward pass for a batch of four examples"
rng = np.random.default_rng(2027)
n, d, H = 4, 3, 5
X = rng.normal(size=(n, d))
W1, b1 = rng.normal(size=(H, d)), np.zeros(H)
w2, b2 = rng.normal(size=H), 0.0

Z = X @ W1.T + b1            # (n, d) @ (d, H) -> (n, H); b1 of shape (H,) is added to every row
Hid = np.tanh(Z)             # (n, H), elementwise
out = Hid @ w2 + b2          # (n, H) @ (H,) -> (n,)
for name, a in (("X", X), ("W1", W1), ("Z", Z), ("Hid", Hid), ("out", out)):
    print(f"{name:4} shape {a.shape}")
print("parameters:", W1.size + b1.size + w2.size + 1)
```

Two details deserve a second look. `X @ W1.T` uses the transpose because the examples are rows: row $i$ of the result is $W_1 x_i$ written as a row. And `+ b1` adds a vector of length 5 to an array of shape (4, 5). NumPy repeats the vector for every row. This is **broadcasting** ([NumPy and pandas](numpy_pandas.html#broadcast)), a common source of silent shape mistakes: if `b1` had shape (4,) by accident and $n$ equalled $H$, the addition would run and be wrong.

:::warn Print the shapes
When a network gives strange numbers, print `.shape` after every line before you look at anything else. A shape of `(n, 1)` where you expected `(n,)` makes `out - y` an $n \times n$ array, and the loss is then an average of $n^2$ meaningless differences.
:::

:::quiz
A network takes 6 inputs, has one hidden layer of 10 units and a single output. You pass a batch `X` of shape (32, 6) through the code above. Which line of shapes is right, in the order `W1`, `Z`, `out`, and how many parameters are there?
- [ ] (6, 10), (32, 10), (32,), and 70 parameters. :: With the convention of this page, row $j$ of `W1` belongs to hidden unit $j$, so `W1` is (10, 6). The count also forgets the output bias.
- [ ] (10, 6), (10, 32), (32,), and 81 parameters. :: `Z` has one row per example and one column per hidden unit, so it is (32, 10). Rows are examples everywhere.
- [x] (10, 6), (32, 10), (32,), and 81 parameters. :: $10 \times 6$ weights and 10 biases in the hidden layer, 10 output weights and 1 output bias: $60 + 10 + 10 + 1 = 81$.
- [ ] (10, 6), (32, 10), (32, 10), and 80 parameters. :: The output layer reduces the 10 hidden values to one number per example, so `out` is (32,). The count forgets the output bias.
:::

## The loss, the chain rule and backpropagation {#backprop}

The network that solved XOR had weights written by hand. For the bridge counts nobody can do that: the weights must be found from the data, and for that you need to know in which direction to change each one.

A network with random weights computes a useless function. **Training** means changing the weights so that the outputs come close to the targets. Closeness is measured by a **loss**, a number that is larger when the prediction is worse ([Loss, risk and two kinds of error](week5.html#loss)). For one example with target $y$ and output $\hat y$, the squared-error loss is

$$L = \tfrac12(\hat y - y)^2 .$$

The factor $\frac12$ only makes the derivative tidy. To improve the weights you need to know, for every weight, whether increasing it makes $L$ larger or smaller, and how fast. That is the **gradient**: the vector of partial derivatives of $L$ with respect to all parameters. A partial derivative is the ordinary derivative with respect to one parameter while all the others are held fixed. **Backpropagation** is the method that computes the whole gradient in one sweep from the output back to the input. It is the chain rule, applied in an order that never repeats work ([Rumelhart, Hinton and Williams, 1986](https://doi.org/10.1038/323533a0)).

### One example, by hand

Take a network with two inputs, two hidden ReLU units and one output, and these numbers:

$$W_1 = \begin{pmatrix} 1 & 1 \\ 2 & -3 \end{pmatrix}, \quad b_1 = \begin{pmatrix} 0 \\ 1 \end{pmatrix}, \quad w_2 = \begin{pmatrix} 2 \\ -1 \end{pmatrix}, \quad b_2 = -1, \qquad x = \begin{pmatrix} 1 \\ 2 \end{pmatrix}, \quad y = 3 .$$

**Forward.** Compute from left to right and keep every intermediate value.

- $z_1 = 1\cdot 1 + 1\cdot 2 + 0 = 3$ and $z_2 = 2\cdot 1 - 3\cdot 2 + 1 = -3$.
- $h_1 = \max(0, 3) = 3$ and $h_2 = \max(0, -3) = 0$. The second unit is off.
- $\hat y = 2\cdot 3 - 1\cdot 0 - 1 = 5$.
- $L = \frac12(5 - 3)^2 = 2$.

**Backward.** Now go from right to left. At each step, ask: if this quantity changed by a small amount, how much would $L$ change?

1. *The output.* $L = \frac12(\hat y - y)^2$, so $\dfrac{\partial L}{\partial \hat y} = \hat y - y = 2$.
2. *The output weights.* $\hat y = w_{2,1}h_1 + w_{2,2}h_2 + b_2$, so $\dfrac{\partial \hat y}{\partial w_{2,j}} = h_j$. By the chain rule, $\dfrac{\partial L}{\partial w_{2,j}} = \dfrac{\partial L}{\partial \hat y}\cdot h_j$: that is $2 \cdot 3 = 6$ and $2 \cdot 0 = 0$. For the bias, $\dfrac{\partial \hat y}{\partial b_2} = 1$, so $\dfrac{\partial L}{\partial b_2} = 2$.
3. *The hidden values.* From the same formula, $\dfrac{\partial \hat y}{\partial h_j} = w_{2,j}$, so $\dfrac{\partial L}{\partial h_j} = 2 \cdot w_{2,j}$: that is $4$ and $-2$.
4. *Through the activation.* $h_j = \max(0, z_j)$ has derivative 1 where $z_j > 0$ and 0 where $z_j < 0$. So $\dfrac{\partial L}{\partial z_1} = 4 \cdot 1 = 4$ and $\dfrac{\partial L}{\partial z_2} = -2 \cdot 0 = 0$. The unit that was off passes nothing back.
5. *The first-layer weights.* $z_j = W_{1,j1}x_1 + W_{1,j2}x_2 + b_{1,j}$, so $\dfrac{\partial z_j}{\partial W_{1,ji}} = x_i$ and $\dfrac{\partial L}{\partial W_{1,ji}} = \dfrac{\partial L}{\partial z_j}\cdot x_i$. For unit 1: $4\cdot 1 = 4$ and $4 \cdot 2 = 8$. For unit 2: 0 and 0. The biases get $\dfrac{\partial L}{\partial b_{1,j}} = \dfrac{\partial L}{\partial z_j}$: 4 and 0.

Nine parameters, nine derivatives, and each step reused the result of the step before it.

:::widget nn-graph Forward and backward through the same network
Step through the eleven frames with the default input and target and compare each number with your hand calculation. Then choose "Input (2, 1)": the second hidden unit switches on, the output is exactly 3, and with target 3 every gradient is 0. Now press "Target 7": the output is too low, both units receive gradients, and their signs are opposite to those of the first example.
:::

Check the numbers in code, then use them.

```python run title="The hand example in NumPy"
W1 = np.array([[1.0, 1.0], [2.0, -3.0]]); b1 = np.array([0.0, 1.0])
w2 = np.array([2.0, -1.0]); b2 = -1.0
x = np.array([1.0, 2.0]); y = 3.0

def forward_backward(W1, b1, w2, b2):
    z = W1 @ x + b1
    hid = np.maximum(z, 0)
    out = hid @ w2 + b2
    loss = 0.5 * (out - y) ** 2
    d_out = out - y                      # step 1
    d_w2, d_b2 = d_out * hid, d_out      # step 2
    d_hid = d_out * w2                   # step 3
    d_z = d_hid * (z > 0)                # step 4
    d_W1, d_b1 = np.outer(d_z, x), d_z   # step 5
    return loss, (d_W1, d_b1, d_w2, d_b2)

loss, grads = forward_backward(W1, b1, w2, b2)
print("loss:", loss)
for name, g in zip(("dL/dW1", "dL/db1", "dL/dw2", "dL/db2"), grads):
    print(name, "=", (np.round(g, 3) + 0.0).tolist())
for lr in (0.1, 0.01):
    new = [p - lr * g for p, g in zip((W1, b1, w2, b2), grads)]
    print(f"after one step with learning rate {lr}: loss = {forward_backward(*new)[0]:.4f}")
```

The last two lines use the gradient. A **gradient step** moves every parameter a little *against* its derivative: $\theta \leftarrow \theta - \eta\,\partial L/\partial\theta$, where $\eta$ is the **learning rate**. With $\eta = 0.01$ the loss falls from 2 to about 0.89. With $\eta = 0.1$ it *rises* to about 5.64: the step was in the right direction and too long, and the output went past the target. The gradient gives the direction of steepest descent at the current point, not how far that direction stays downhill.

### The general rule

Write $\delta_{\text{out}} = \partial L/\partial\hat y$ and $\delta = \partial L/\partial z$ (a vector of length $H$). The five steps above, for any activation $\varphi$, are:

$$\frac{\partial L}{\partial w_2} = \delta_{\text{out}}\,h, \qquad \frac{\partial L}{\partial b_2} = \delta_{\text{out}}, \qquad \delta = \big(\delta_{\text{out}}\,w_2\big)\odot\varphi'(z), \qquad \frac{\partial L}{\partial W_1} = \delta\,x^\top, \qquad \frac{\partial L}{\partial b_1} = \delta ,$$

where $\odot$ is the elementwise product. Every formula has the same pattern: **the gradient of a weight is the gradient arriving at its output end times the value at its input end.** The shapes check themselves: $\delta\,x^\top$ is $H \times d$, like $W_1$.

For a batch of $n$ examples the loss is the mean of the per-example losses, and the gradient is the mean of the per-example gradients. In matrix form, with examples as rows, put the factor $1/n$ in at the start: `d_out = (out - y) / n`. Then row $i$ of `dZ` is $\delta$ for example $i$ divided by $n$, and $\partial L/\partial W_1$ is `dZ.T @ X`.

:::key Why backpropagation matters
A forward pass costs a fixed amount of arithmetic. The backward pass costs about the same again, and returns the derivative with respect to *every* parameter. Changing one parameter at a time and recomputing the loss needs one forward pass per parameter: a factor of a million for a million parameters.
:::

### A network class

```python run title="One hidden layer, forward and backward"
class Net:
    """One hidden layer. Rows of X are examples. The output is one number per example."""
    def __init__(self, n_in, n_hidden, rng, act="tanh", scale=None):
        if scale is None:
            scale = np.sqrt((2.0 if act == "relu" else 1.0) / n_in)
        self.W1 = rng.normal(size=(n_hidden, n_in)) * scale
        self.b1 = np.zeros(n_hidden)
        self.w2 = rng.normal(size=n_hidden) * np.sqrt(1.0 / n_hidden)
        self.b2 = 0.0
        self.act = act

    def forward(self, X):
        self.X = X
        self.Z = X @ self.W1.T + self.b1
        self.H = np.tanh(self.Z) if self.act == "tanh" else np.maximum(self.Z, 0)
        return self.H @ self.w2 + self.b2

    def backward(self, d_out):
        """d_out[i] = dLoss/d(output i). Returns the gradient of every parameter."""
        d_H = np.outer(d_out, self.w2)
        d_Z = d_H * ((1 - self.H ** 2) if self.act == "tanh" else (self.Z > 0))
        return {"W1": d_Z.T @ self.X, "b1": d_Z.sum(axis=0), "w2": self.H.T @ d_out, "b2": d_out.sum()}

    def step(self, grad, lr):
        for name in ("W1", "b1", "w2", "b2"):
            setattr(self, name, getattr(self, name) - lr * grad[name])

net = Net(2, 2, np.random.default_rng(0), act="relu")
net.W1, net.b1, net.w2, net.b2 = W1.copy(), b1.copy(), w2.copy(), b2
out = net.forward(x[None, :])
print("output:", out, " gradient of W1:", net.backward(out - y)["W1"].tolist())
```

The class reproduces the hand example: output 5 and the gradient $\begin{pmatrix}4 & 8\\ 0 & 0\end{pmatrix}$. The `forward` method stores `X`, `Z` and `H`, because `backward` needs them. That is the memory cost of backpropagation: every intermediate value of the forward pass is kept until the backward pass has used it.

:::quiz
In the hand example, change only the target from $y = 3$ to $y = 5$. The forward values stay $z = (3, -3)$, $h = (3, 0)$, $\hat y = 5$. What is the gradient of the loss with respect to $W_1$?
- [ ] $\begin{pmatrix}4 & 8\\ 0 & 0\end{pmatrix}$, as before, because the weights and the input did not change. :: The gradient depends on the target through the first backward step, $\partial L/\partial\hat y = \hat y - y$. That factor multiplies everything upstream.
- [x] The zero matrix. :: Now $\partial L/\partial\hat y = 5 - 5 = 0$, and every later gradient is that zero times something. The output already equals the target, so no change of any weight can reduce the loss to first order.
- [ ] $\begin{pmatrix}-4 & -8\\ 0 & 0\end{pmatrix}$, because the error changed sign. :: The error did not change sign. It became exactly zero, since $\hat y = y$.
- [ ] It cannot be computed, because ReLU is not differentiable. :: ReLU is not differentiable only at $z = 0$. Here $z = 3$ and $z = -3$, where the derivative is 1 and 0.
:::

:::quiz
In the hand example the second hidden unit has $z_2 = -3$, so it is off, and all of its gradients are 0. Suppose that for *every* example in the training set this unit has a negative pre-activation. What happens to its weights during gradient descent?
- [ ] They grow until the unit switches on, because the loss is large. :: The size of the loss does not reach the unit. The ReLU derivative is 0 for negative $z$, so the gradient that arrives at its weights is exactly 0.
- [ ] They shrink towards zero. :: A zero gradient means no movement in any direction, neither growth nor shrinkage.
- [ ] They change only through the bias. :: The bias gradient is $\partial L/\partial z_2$, which is also 0 when the unit is off.
- [x] They never change, so the unit stays off for the rest of training. :: Every example gives a zero gradient for this unit's weights and bias. Such a unit is called a dead ReLU. Leaky variants of ReLU give negative inputs a small slope to avoid this.
:::

:::exercise Backpropagation with tanh, by hand
Keep the weights, the input $x = (1, 2)$ and the target $y = 3$ of the hand example, and replace ReLU by tanh in the hidden layer. Compute $z$, $h$, $\hat y$, $L$, then $\partial L/\partial w_2$ and $\partial L/\partial W_1$, to three decimals. Use $\tanh(3) = 0.995055$ and $\tanh(-3) = -0.995055$. Then check with the class.
---solution---
Forward. $z = (3, -3)$ as before. $h = (0.995055, -0.995055)$. $\hat y = 2(0.995055) - 1(-0.995055) - 1 = 2.985165 - 1 = 1.985165$. $L = \frac12(1.985165 - 3)^2 = \frac12(1.014835)^2 = 0.51495$.

Backward. $\delta_{\text{out}} = \hat y - y = -1.014835$. Output weights: $\partial L/\partial w_2 = \delta_{\text{out}}\,h = (-1.00982, 1.00982)$. Hidden values: $\delta_{\text{out}}\,w_2 = (-2.02967, 1.01484)$. Activation: $\varphi'(z) = 1 - h^2 = 1 - 0.990134 = 0.009866$ for both units, so $\delta = (-0.02002, 0.01001)$. First layer: $\partial L/\partial W_1 = \delta\,x^\top = \begin{pmatrix}-0.020 & -0.040\\ 0.010 & 0.020\end{pmatrix}$.

```python run
t = Net(2, 2, np.random.default_rng(0), act="tanh")
t.W1, t.b1, t.w2, t.b2 = W1.copy(), b1.copy(), w2.copy(), b2
out = t.forward(x[None, :])
g = t.backward(out - y)
print("output:", out.round(5), " loss:", (0.5 * (out - y) ** 2).round(5))
print("dL/dw2:", g["w2"].round(5), "\ndL/dW1:\n", g["W1"].round(5))
```

The first-layer gradients are about 200 times smaller than with ReLU. At $z = \pm 3$ the tanh curve is nearly flat, so its derivative, 0.0099, shrinks everything that passes through. A unit in this state is called **saturated**. Saturation is the reason why inputs are standardised and initial weights are kept small: both keep $z$ near 0, where tanh has slope close to 1.
:::

## Check the gradient before you trust it {#gradcheck}

A backward pass with a mistake in it still returns numbers of the right shape. Training may even make slow progress with a wrong gradient, and you will blame the learning rate. The cheap test that can refute your backward pass is a **gradient check**: compare it with a derivative computed in a completely different way.

The definition of a partial derivative suggests the method. For a small $\varepsilon$,

$$\frac{\partial L}{\partial\theta} \approx \frac{L(\theta + \varepsilon) - L(\theta - \varepsilon)}{2\varepsilon}.$$

This is the **centred difference**. Why centred, and not $[L(\theta+\varepsilon) - L(\theta)]/\varepsilon$? Expand $L$ in a Taylor series, assuming $L$ is three times continuously differentiable near $\theta$:

$$L(\theta \pm \varepsilon) = L(\theta) \pm \varepsilon L'(\theta) + \tfrac12\varepsilon^2 L''(\theta) \pm \tfrac16\varepsilon^3 L'''(\theta) + \dots$$

Subtract the two versions: the terms with $L$ and $L''$ cancel, and after division by $2\varepsilon$ the result is $L'(\theta) + \frac16\varepsilon^2L'''(\theta) + \dots$. The error is of order $\varepsilon^2$. The one-sided formula keeps the term $\frac12\varepsilon L''(\theta)$, an error of order $\varepsilon$.

```python run title="Gradient check on a small tanh network"
def mse(net, X, y):
    return 0.5 * np.mean((net.forward(X) - y) ** 2)

def numerical_gradient(net, name, X, y, eps=1e-5):
    P = np.array(getattr(net, name), dtype=float)                # a copy; also works for the single number b2
    G = np.zeros_like(P)
    for idx in np.ndindex(P.shape):
        for sign in (1, -1):
            Q = P.copy(); Q[idx] += sign * eps
            setattr(net, name, Q if Q.ndim else float(Q))
            G[idx] += sign * mse(net, X, y) / (2 * eps)
    setattr(net, name, P if P.ndim else float(P))                # put the parameter back
    net.forward(X)                                               # and the stored hidden values
    return G

def rel_diff(a, b):                                              # largest error, relative to the largest entries
    return np.abs(a - b).max() / max(np.abs(a).max() + np.abs(b).max(), 1e-12)

rng = np.random.default_rng(2027)
Xc, yc = rng.normal(size=(6, 3)), rng.normal(size=6)
net = Net(3, 4, rng, act="tanh")
analytic = net.backward((net.forward(Xc) - yc) / len(yc))       # the mean over 6 examples
for name in ("W1", "b1", "w2", "b2"):
    print(f"{name}: relative difference = {rel_diff(numerical_gradient(net, name, Xc, yc), analytic[name]):.1e}")
```

The check loops over every entry of all four parameters and runs two forward passes for each. It is too slow for training and right for testing. Report a **relative** difference, because gradients can be tiny or huge. With 64-bit floating point numbers, a relative difference near $10^{-10}$ means the two methods agree. A value near $10^{-2}$ that stays when you change $\varepsilon$ points to a bug.

### What a failed check looks like

A common mistake is to forget the derivative of the activation in step 4.

```python run title="A backward pass with one factor missing"
class BuggyNet(Net):
    def backward(self, d_out):
        d_Z = np.outer(d_out, self.w2)                           # bug: the factor (1 - H**2) is missing
        return {"W1": d_Z.T @ self.X, "b1": d_Z.sum(axis=0), "w2": self.H.T @ d_out, "b2": d_out.sum()}

bug = BuggyNet(3, 4, np.random.default_rng(2027), act="tanh")
wrong = bug.backward((bug.forward(Xc) - yc) / len(yc))
for name in ("W1", "w2"):
    print(f"{name}: relative difference = {rel_diff(numerical_gradient(bug, name, Xc, yc), wrong[name]):.1e}")
```

The check localises the bug. The gradient of `w2` still agrees, so the output layer is right. The gradient of `W1` is wrong, so the error lies between the output layer and the first layer.

### Choosing the step

:::predict The centred difference has error of order eps squared. Should you then take eps as small as possible, for example 1e-13?
No. The two losses $L(\theta+\varepsilon)$ and $L(\theta-\varepsilon)$ are each stored with a relative rounding error near $10^{-16}$. Their difference is then divided by $2\varepsilon$, so the rounding error in the result is of order $10^{-16}/\varepsilon$. Making $\varepsilon$ smaller reduces the truncation error $\varepsilon^2$ and increases the rounding error $1/\varepsilon$. The total is smallest somewhere near $\varepsilon = 10^{-5}$.
:::

```python run title="Error of the numerical gradient for different steps"
print("     eps   centred   one-sided")
for eps in (1e-1, 1e-3, 1e-5, 1e-7, 1e-9, 1e-11, 1e-13):
    old = net.W1[0, 0]; base = mse(net, Xc, yc)              # one parameter is enough to see the pattern
    net.W1[0, 0] = old + eps; up = mse(net, Xc, yc)
    net.W1[0, 0] = old - eps; down = mse(net, Xc, yc)
    net.W1[0, 0] = old
    centred = abs((up - down) / (2 * eps) - analytic["W1"][0, 0])
    one_sided = abs((up - base) / eps - analytic["W1"][0, 0])
    print(f"{eps:8.0e}  {centred:8.1e}  {one_sided:8.1e}")
```

The table follows one parameter. Read down the centred column: the error falls by a factor near $10^4$ when $\varepsilon$ falls by $10^2$, as the $\varepsilon^2$ term predicts, reaches its minimum at $10^{-5}$, and then *rises* again as rounding takes over. At $10^{-13}$ the numerical gradient is about as poor as at $10^{-1}$. The one-sided difference is worse for every step from $10^{-1}$ down to $10^{-7}$, and its error falls only by $10^2$ when $\varepsilon$ falls by $10^2$.

:::warn Gradient checks and ReLU
ReLU has a corner at $z = 0$. If a shift of a parameter by $\varepsilon$ moves some pre-activation across zero, the two shifted losses fall on different sides of the corner, and the numerical gradient disagrees with any analytic value. This is rare with random inputs and not rare with inputs that contain exact zeros. Check with a smooth activation such as tanh first. If the check passes there, the remaining ReLU code differs only in one line.
:::

:::quiz
You run a gradient check with centred differences and $\varepsilon = 10^{-5}$ in 64-bit arithmetic on a tanh network whose hidden values all lie between $-0.9$ and $0.9$. The relative difference is $3 \times 10^{-11}$ for `w2` and `b2`, and $0.4$ for `W1` and `b1`. Which conclusion is best supported?
- [ ] The backward pass is correct, since two of four gradients agree. :: A relative difference of 0.4 means the analytic and numerical values differ in their leading digit. Two correct gradients do not excuse two wrong ones.
- [ ] The numerical gradient is unreliable at this $\varepsilon$, so the check is void. :: The same step works very well for `w2` and `b2`, so there is no reason to discard the whole check. If you doubt it for `W1` and `b1`, try two other step sizes and look at the absolute errors.
- [x] The output layer's gradients are right, and the first place to look is the code that carries the gradient from the output back to the hidden pre-activations. :: `W1` and `b1` both depend on $\partial L/\partial z$, and `w2` and `b2` do not. A shared error in exactly these two points to the step that computes $\delta$.
- [ ] The network has saturated units. :: The question rules this out. With saturated units the true gradients are tiny, and rounding alone can then make a check fail, so look at absolute errors too.
:::

:::exercise Find the bug with a gradient check
The function below is meant to return the mean squared-error loss and the gradient of `w2` for a batch. It contains one mistake. Use a centred difference on one entry of `w2` to show that it is wrong, find the factor by which it is wrong, and correct it.

```python
def loss_and_grad_w2(net, X, y):
    out = net.forward(X)
    return 0.5 * np.mean((out - y) ** 2), net.H.T @ (out - y)
```
---solution---
```python run
def loss_and_grad_w2(net, X, y):
    out = net.forward(X)
    return 0.5 * np.mean((out - y) ** 2), net.H.T @ (out - y)

loss0, claimed = loss_and_grad_w2(net, Xc, yc)
eps, old = 1e-5, net.w2[0]
net.w2[0] = old + eps; up = mse(net, Xc, yc)
net.w2[0] = old - eps; down = mse(net, Xc, yc)
net.w2[0] = old
numeric = (up - down) / (2 * eps)
print("claimed:", claimed[0].round(6), " numerical:", numeric.round(6), " ratio:", (claimed[0] / numeric).round(4))
```

The claimed derivative is 6 times the numerical one, and the batch has 6 examples. The loss is a *mean* over the batch, $L = \frac{1}{2n}\sum_i(\hat y_i - y_i)^2$, so $\partial L/\partial\hat y_i = (\hat y_i - y_i)/n$. The function forgot the division by $n$. The correct last line is `net.H.T @ ((out - y) / len(y))`. A wrong constant factor leaves the direction of the gradient unchanged, so training would still work, with a learning rate $n$ times larger than intended, until the batch size changes and training suddenly diverges.
:::

## Gradient descent, the learning rate and the starting point {#descent}

In the hand example the same correct gradient made the loss fall from 2 to about 0.89 with one learning rate and rise to about 5.64 with another. So a correct gradient is not enough: training can still make the loss grow without bound, move very slowly or not move at all, and no error message says why.

You can now compute the gradient. **Gradient descent** repeats one line: $\theta \leftarrow \theta - \eta\,\nabla L(\theta)$, where $\nabla L(\theta)$ is another way to write the gradient of the loss at the parameters $\theta$. Three choices decide whether this works: how long the step is, how much data each step uses, and where you start.

### How long a step?

In the hand example, a learning rate of 0.1 made the loss worse. The simplest loss that shows why is a parabola, $L(b) = \frac12\kappa b^2$, with curvature $\kappa > 0$ and minimum at $b = 0$. Its derivative is $\kappa b$, so one step gives

$$b_{t+1} = b_t - \eta\kappa b_t = (1 - \eta\kappa)\,b_t, \qquad\text{hence}\qquad b_t = (1-\eta\kappa)^t\,b_0 .$$

From a start with $b \neq 0$, the sequence converges to 0 exactly when $|1 - \eta\kappa| < 1$, that is, when $0 < \eta < 2/\kappa$. For $\eta < 1/\kappa$ the factor is positive and $b$ shrinks steadily. Between $1/\kappa$ and $2/\kappa$ the factor is negative: $b$ jumps to the other side of the minimum at every step and still shrinks. Above $2/\kappa$ it grows without bound.

A real loss has many directions with different curvatures. For a bowl, the learning rate must be below $2/\kappa$ for the *steepest* direction, and then progress in the flat directions, where the factor $1 - \eta\kappa$ is close to 1, is slow. This tension is the basic difficulty of gradient descent. The loss of a network is not a bowl and its curvature changes along the way, so read the limit as local intuition, not as a formula for the right rate.

:::widget nn-rate A learning rate that is too small, right, and too large
The bowl has curvature 1 along a and 10 along b, so the limit is 0.2. Raise the learning rate from 0.02 to 0.1, then 0.19, 0.2 and 0.21, and read the two multiplication factors in the status line each time. Then lower the curvature of the steep direction to 2: the same learning rates now behave differently.
:::

:::quiz
Gradient descent runs on $L(a, b) = \frac12(a^2 + 25\,b^2)$ from the start $(a, b) = (4, 1)$ with learning rate $\eta = 0.1$. What happens?
- [ ] Both coordinates converge, because 0.1 is a small number. :: Whether a learning rate is small depends on the curvature. The limit here is $2/25 = 0.08$, and 0.1 is above it.
- [ ] Both coordinates diverge. :: The direction $a$ has curvature 1, and its factor is $1 - 0.1 = 0.9$, so $a$ shrinks towards 0.
- [x] $a$ shrinks by the factor 0.9 per step, while $b$ is multiplied by $1 - 2.5 = -1.5$ per step and diverges with alternating sign. :: Each coordinate follows its own factor $1 - \eta\kappa$. One direction with $|1-\eta\kappa| > 1$ is enough to make the loss grow without bound.
- [ ] $b$ converges quickly and $a$ slowly, because steep directions are easy. :: Steep directions converge fast only when $\eta\kappa < 2$. Here $\eta\kappa = 2.5$.
:::

### How much data per step?

The training loss is a mean over $n$ examples, $L = \frac1n\sum_i \ell_i$, so its gradient is a mean of $n$ per-example gradients. Using all of them for each step is called **batch** (or full-batch) gradient descent. **Stochastic gradient descent (SGD)** uses a small random subset, a **mini-batch** $B$, and the step $\theta \leftarrow \theta - \eta\,\frac{1}{|B|}\sum_{i\in B}\nabla\ell_i$.

Why is that allowed? If the index $i$ is drawn uniformly from $\{1,\dots,n\}$, then $\mathbb{E}\,\nabla\ell_i = \sum_i \frac1n\nabla\ell_i = \nabla L$. Here $\mathbb{E}$ is the expectation: the average over every possible draw, each weighted by its probability, which is $\frac1n$ for every index. A mini-batch drawn freshly at random gives an **unbiased** estimate of the full gradient at the current parameters: right on average, noisy in each draw. (The code below shuffles once per epoch and walks through the data, as is usual. Later batches of an epoch come from the examples that are left, so they need not be unbiased.) The idea of following noisy unbiased estimates goes back to [Robbins and Monro (1951)](https://doi.org/10.1214/aoms/1177729586). One pass through all the training examples is called an **epoch**. With $n = 400$ and mini-batches of 32, one epoch contains 13 parameter updates instead of one.

To see both at work you need a problem. The classic one has two inputs and two classes that no line separates. The baseline in the code is logistic regression, a classifier that separates the classes with one straight line ([A brilliant model of nothing](week5.html#noise)). Held-out accuracy is the share of correct labels on points that were not used for fitting.

```python run title="Two moons, and a linear baseline"
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression

Xm, ym = make_moons(400, noise=0.25, random_state=2027)          # training set
Xv, yv = make_moons(2000, noise=0.25, random_state=1)            # held-out set from the same distribution
logistic = LogisticRegression().fit(Xm, ym)
print("logistic regression, held-out accuracy:", logistic.score(Xv, yv))
```

For classification, the network's output $z$ is turned into a probability $p = \sigma(z)$ by the sigmoid, and the loss is the **binary cross-entropy**, the negative log-likelihood of the label, that is, minus the logarithm of the probability ([Probability](chance.html#probability)) that the model gave to the label that occurred:

$$\ell = -\big[y\log p + (1-y)\log(1-p)\big].$$

Its derivative with respect to $z$ is remarkably simple. By the chain rule, $\dfrac{\partial\ell}{\partial z} = \dfrac{\partial\ell}{\partial p}\cdot\dfrac{\partial p}{\partial z}$. The first factor is $-\dfrac{y}{p} + \dfrac{1-y}{1-p}$. The second is $\sigma'(z) = p(1-p)$. Multiply:

$$\frac{\partial\ell}{\partial z} = -y(1-p) + (1-y)\,p = p - y .$$

So the gradient that enters the backward pass is "predicted probability minus label", and the `Net` class needs no change.

```python run title="Full-batch gradient descent and mini-batch SGD"
sigmoid = lambda z: 1 / (1 + np.exp(-z))
cross_entropy = lambda z, y: np.mean(np.logaddexp(0, z) - y * z)    # a numerically stable form of the loss

def train(net, X, y, lr, epochs, batch, seed=0, report=()):
    r = np.random.default_rng(seed)
    for epoch in range(1, epochs + 1):
        order = r.permutation(len(X))
        for start in range(0, len(X), batch):
            rows = order[start:start + batch]
            z = net.forward(X[rows])
            net.step(net.backward((sigmoid(z) - y[rows]) / len(rows)), lr)
        if epoch in report:
            print(f"  epoch {epoch:3d}  training loss {cross_entropy(net.forward(X), y):.3f}")
    return net

for batch in (400, 32):
    print("batch size", batch)
    net = train(Net(2, 8, np.random.default_rng(2027)), Xm, ym, lr=1.0, epochs=60, batch=batch, report=(1, 5, 20, 60))
print("held-out accuracy of the last network:", ((net.forward(Xv) > 0) == yv).mean())
```

After the same number of passes through the data, the mini-batch version has a much lower loss, because it has made 13 times as many updates. Each update is noisier, but an approximate direction followed often beats an exact direction followed rarely. Two caveats: the comparison is per epoch, not per unit of computing time, and with more epochs the full-batch version also arrives.

### Where to start?

The starting weights look like a detail. They are not.

:::predict You set every weight and bias of the network to zero and train with gradient descent on the two moons. What accuracy do you expect on held-out data?
Exactly 50 percent, the same as a coin. With all weights zero, every hidden value is $\tanh(0) = 0$, so the gradient of the output weights, $\delta_{\text{out}}\,h$, is zero. The gradient that flows back to the hidden layer is multiplied by the output weights, which are zero, so the first layer gets no gradient either. Only the output bias moves, and the classes are balanced, so it stays near zero. The network never leaves its starting point.
:::

```python run title="Three ways to start"
def start(kind):
    net = Net(2, 8, np.random.default_rng(2027))
    if kind == "all zero":
        net.W1[:] = 0; net.w2[:] = 0
    if kind == "all equal":
        net.W1[:] = 0.5; net.w2[:] = 0.5
    return net

for kind in ("all zero", "all equal", "random"):
    net = train(start(kind), Xm, ym, lr=1.0, epochs=2000, batch=400)
    distinct = len(np.unique(net.W1.round(6), axis=0))
    print(f"{kind:10} held-out accuracy {((net.forward(Xv) > 0) == yv).mean():.3f}   distinct hidden units after training: {distinct} of 8")
```

The second line is the instructive one. If all hidden units start with the same weights, they compute the same value, receive the same gradient, and take the same step. They remain identical for ever, and eight units do the work of one. The accuracy, 0.862, is that of the linear baseline (0.861). This is a **symmetry**, and gradient descent cannot break it, because it treats identical units identically. Random starting weights break it.

The *scale* of the random weights matters too. Large weights saturate tanh, and gradients vanish. Tiny weights shrink the signal layer by layer. The usual recipes choose the variance of each weight so that the variance of the signal stays roughly constant from layer to layer: variance $2/(n_{\text{in}} + n_{\text{out}})$ in [Glorot and Bengio (2010)](https://proceedings.mlr.press/v9/glorot10a.html), and $2/n_{\text{in}}$ for ReLU in [He and others (2015)](https://arxiv.org/abs/1502.01852), where $n_{\text{in}}$ and $n_{\text{out}}$ count the inputs and outputs of the layer. The `Net` class uses the simpler $1/n_{\text{in}}$ for tanh, which agrees with the first recipe when the two widths are equal, and $2/n_{\text{in}}$ for ReLU.

:::quiz
A network has one hidden layer of 16 tanh units. All 16 rows of $W_1$ are initialised to the same random vector, and all entries of $w_2$ to the same random number. The biases start at zero. You train for a long time with full-batch gradient descent. Which statement about the trained network is true?
- [ ] It is as flexible as any 16-unit network, because training will spread the units out. :: Identical units get identical gradients at every step, so nothing can spread them. Gradient descent preserves the symmetry exactly.
- [x] It computes the same function as some network with one hidden unit. :: All 16 units stay equal, so the output is $16\,w\tanh(u^\top x + c) + b_2$ for a single direction $u$: one unit with a larger output weight.
- [ ] It cannot learn at all, like the all-zero network. :: The shared weights are non-zero, so gradients are non-zero and the common unit does learn. What is lost is the difference between units.
- [ ] It diverges, because 16 equal units multiply the gradient by 16. :: The gradient of each unit is not multiplied. The effective output weight is larger, but for a reasonable learning rate training converges.
:::

## Training a classifier, and training it too well {#train}

A network with more units can fit more shapes, so it is tempting to make it large and to train it for a long time. On a small data set this goes wrong in a way that the training loss never shows: below, a network with 801 parameters ends with a lower test accuracy than a model with 3. This section shows which number to watch instead.

### What more hidden units buy

```python run title="Hidden units from 1 to 16 on the two moons"
for hidden in (1, 2, 3, 8, 16):
    net = train(Net(2, hidden, np.random.default_rng(2027)), Xm, ym, lr=1.0, epochs=3000, batch=400)
    print(f"{hidden:2d} hidden units: training loss {cross_entropy(net.forward(Xm), ym):.3f}   held-out accuracy {((net.forward(Xv) > 0) == yv).mean():.3f}")
```

One hidden unit gives about the accuracy of logistic regression (0.859 against 0.861): the output $w\tanh(u^\top x + c) + b$ is positive on one side of a line and negative on the other. With three units the held-out accuracy reaches about 93 percent, and more units add almost nothing. The two moons overlap, and no boundary classifies the overlap correctly.

:::widget nn-boundary A boundary that bends as hidden units are added
Simulated data, trained in your browser from a fixed start. Move the slider from 1 to 2 to 3 on the two moons and watch the boundary go from a line to a curve with two bends. Then try the ring: two units leave one side open (about 96 percent), and three close a region. The dashed lines show where each unit switches. The boundary between the colours is built from all of them and need not lie on any one. For the four corners, one unit reaches about 71 percent and two reach 99.
:::

### Too many units, too few points

Now make the problem harder for the network and easier to overfit: 60 training points, more noise, and 200 hidden units. The network has 801 parameters for 60 examples. The code keeps three sets apart: the training points, a validation set that is used only to decide when to stop, and a test set for the final report ([Cross-validation](week5.html#cv)).

```python run title="Training loss falls; validation loss turns"
Xs, ys = make_moons(60, noise=0.35, random_state=3)              # small training set
Xval, yval = make_moons(200, noise=0.35, random_state=4)         # validation set: used to choose when to stop
Xtest, ytest = make_moons(2000, noise=0.35, random_state=1)      # test set: for the final report only

big = Net(2, 200, np.random.default_rng(2027))
history, best = [], (np.inf, None, 0)
for it in range(1, 20001):
    z = big.forward(Xs)
    big.step(big.backward((sigmoid(z) - ys) / len(ys)), 0.5)
    if it % 250 == 0:
        val = cross_entropy(big.forward(Xval), yval)
        history.append((it, cross_entropy(big.forward(Xs), ys), val))
        if val < best[0]:
            best = (val, {k: np.copy(getattr(big, k)) for k in ("W1", "b1", "w2", "b2")}, it)
history = np.array(history)
acc = lambda net: ((net.forward(Xtest) > 0) == ytest).mean()
print("after 20000 steps: training loss", history[-1, 1].round(3), " validation loss", history[-1, 2].round(3), " test accuracy", acc(big))
early = Net(2, 200, np.random.default_rng(2027))
for k, v_ in best[1].items():
    setattr(early, k, v_)
print("lowest validation loss", round(best[0], 3), "at step", best[2], " test accuracy there:", acc(early))
logit = LogisticRegression().fit(Xs, ys)
print("logistic regression on the same 60 points: test accuracy", logit.score(Xtest, ytest))
win = ((early.forward(Xtest) > 0) == ytest).astype(int) - (logit.predict(Xtest) == ytest)   # +1, 0 or -1 per test point
print("early-stopped network minus logistic, point by point: mean", win.mean().round(4), " standard error", (win.std() / np.sqrt(len(win))).round(4))
```

```python run fig title="The two curves separate"
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.plot(history[:, 0], history[:, 1], label="training loss (60 points)")
ax.plot(history[:, 0], history[:, 2], label="validation loss (200 points)")
ax.axvline(best[2], color="#8a8578", ls="--", lw=1); ax.text(best[2] + 200, history[:, 2].max() * 0.9, "lowest validation loss")
ax.set_xlabel("gradient step"); ax.set_ylabel("cross-entropy"); ax.legend(loc="center right")
```

The training loss keeps falling towards zero. The validation loss falls at first, reaches its minimum early, and then climbs to several times that minimum. This is **overfitting**: the model keeps improving on the data it sees and gets worse on data it does not see ([Loss, risk and two kinds of error](week5.html#loss)).

Compare the three test accuracies in the output. The fully trained network (0.786) is clearly *below* logistic regression (0.836), a model with 3 parameters. Stopped at the step with the lowest validation loss, the same network reaches 0.842. That is about equal to logistic regression. Both are scored on the same 2000 points, so compare them point by point: the mean difference in correctness is 0.0065 with a standard error of about 0.0079, less than one standard error from zero. The standard error says how much such a mean would move from one sample of test points to another ([An average is random too](chance.html#average)).

**Early stopping** is this recipe: watch the loss on a validation set during training, keep a copy of the weights at its lowest point, and return that copy. It costs one extra forward pass per check, and it is the most widely used protection against overfitting in neural networks.

:::warn The validation set is now part of training
The stopping step was chosen to make the validation loss small. So the validation loss at that step is an optimistic estimate, for the same reason as in [Choosing complexity](risk.html#selection): a minimum over many noisy numbers is biased downwards. Report performance on a third set that played no role.
:::

:::quiz
You train a network for 300 epochs and record the validation loss after each epoch. It is lowest at epoch 40. You report "validation loss at epoch 40" as the model's expected loss on new data. Assume the validation set has 200 examples and the test set was never used. What is wrong, and what is the fix?
- [ ] Nothing is wrong: the validation set was not used to compute gradients. :: It was used to choose the epoch. A number selected because it is the smallest of 300 noisy values is biased downwards.
- [ ] The report should use the loss at epoch 300, the final model. :: The model at epoch 300 is the overfitted one. Early stopping returns the model of epoch 40, and that is the model to evaluate.
- [x] The estimate is optimistic because the epoch was selected on the same data. Evaluate the epoch-40 model once on the untouched test set and report that. :: Selection and evaluation need different data. The test set gives an honest estimate for the model that early stopping returned.
- [ ] The validation set is too small, so early stopping cannot be used. :: A set of 200 gives a noisy curve, but the method still applies. The noise is one more reason not to quote its minimum as the final result.
:::

:::exercise A simpler model as a yardstick
Using `Xs`, `ys`, `Xval`, `yval` from above, train networks with 2, 8 and 200 hidden units for 20000 full-batch steps with learning rate 0.5, each with and without early stopping (check every 250 steps). Make a table of validation loss for the six candidates and choose one. Use only that table to choose. Then compute the test accuracy of your choice, and compare it with logistic regression.
---solution---
```python run title="Choose on validation"
def fit(hidden, steps=20000):
    net = Net(2, hidden, np.random.default_rng(2027)); best = (np.inf, None)
    for it in range(1, steps + 1):
        z = net.forward(Xs)
        net.step(net.backward((sigmoid(z) - ys) / len(ys)), 0.5)
        if it % 250 == 0:
            val = cross_entropy(net.forward(Xval), yval)
            if val < best[0]:
                best = (val, {k: np.copy(getattr(net, k)) for k in ("W1", "b1", "w2", "b2")})
    stopped = Net(2, hidden, np.random.default_rng(2027))
    for k, v_ in best[1].items():
        setattr(stopped, k, v_)
    return {f"{hidden} units, trained to the end": net, f"{hidden} units, early stopping": stopped}

candidates = {}
for hidden in (2, 8, 200):
    candidates.update(fit(hidden))
val_loss = {name: cross_entropy(net_.forward(Xval), yval) for name, net_ in candidates.items()}
for name, v_ in val_loss.items():
    print(f"{name:32} validation loss {v_:.3f}")
chosen = min(val_loss, key=val_loss.get)
print("chosen on validation:", chosen)
```

```python run title="Then score the chosen network on the test set"
win = ((candidates[chosen].forward(Xtest) > 0) == ytest).astype(int) - (logit.predict(Xtest) == ytest)
print(f"{chosen}: test accuracy {acc(candidates[chosen]):.3f}   logistic regression {logit.score(Xtest, ytest):.3f}")
print(f"difference, point by point: {win.mean():+.4f}   standard error {win.std() / np.sqrt(len(win)):.4f}")
print("for study only, all six on the test set:", {name: round(float(acc(net_)), 3) for name, net_ in candidates.items()})
```

Read the validation table first. Every network trained to the end has a higher validation loss than its early-stopped version, even the one with 2 hidden units: a small model is not automatically safe. The lowest validation loss belongs to 200 units with early stopping, so that is the choice, and the test set plays no part in it. (This section has already shown you this network's test accuracy. In a project of your own, you would see it here for the first time.) Its test accuracy is 0.842 against 0.836 for logistic regression. Point by point the difference is $+0.0065$ with a standard error of about 0.0079, so the network is not shown to beat a model with 3 parameters. The last line is for study only: the early-stopped test accuracies range from 0.830 to 0.844. A network that does not clearly beat three parameters has not earned its 801.
:::

## The bridge by the hour: network, line and tree {#bridge}

Is a neural network the right tool for a table of counts and weather? If you train only the network, you cannot know: its error means nothing until simpler models have been scored on the same hours.

Return to the curve with two peaks. The task: predict the recorded hourly count from the hour of day, the day type and the day's weather. Train on 2022 and 2023, choose settings on 2024 (validation), and test on everything from 2025 to 12 November 2026. The split follows time, so the test asks how the models carry over to a later period. The weather is the day's recorded weather, so a real forecast would need weather forecasts in its place.

Two of the baselines are trees. A decision tree predicts by a chain of yes-or-no questions about the inputs, and boosted trees add up many small trees, each fitted to the errors of the sum so far ([Models you can read directly](xai.html#interpretable)). MAE is the mean absolute error, here in counts per hour.

```python run title="Data and four baselines"
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import HistGradientBoostingRegressor

cols = ["hour", "weekend", "tmax_c", "precip_mm", "wind_kmh"]
parts = [h[(h.timestamp >= a) & (h.timestamp < b)] for a, b in (("2022", "2024"), ("2024", "2025"), ("2025", "2027"))]
(Xtr, ytr), (Xva, yva), (Xte, yte) = [(p[cols].to_numpy(float), p["total"].to_numpy(float)) for p in parts]
print("hours:  train", len(ytr), " validation", len(yva), " test", len(yte))

def one_hot(X):                                  # 24 hour indicators for weekdays, 24 for weekends, then the weather
    hour = np.eye(24)[X[:, 0].astype(int)]
    return np.c_[hour * (1 - X[:, 1:2]), hour * X[:, 1:2], X[:, 2:]]

mae = lambda pred, y: np.abs(pred - y).mean()
results = {"training mean": (mae(ytr.mean(), yva), mae(ytr.mean(), yte))}
models = {"linear, raw inputs": (LinearRegression(), lambda X: X),
          "linear, hour as 48 indicators": (LinearRegression(), one_hot),
          "tree, depth 12": (DecisionTreeRegressor(max_depth=12, random_state=2027), lambda X: X),
          "boosted trees, default settings": (HistGradientBoostingRegressor(random_state=2027), lambda X: X)}
for name, (model, prep) in models.items():
    model.fit(prep(Xtr), ytr)
    results[name] = (mae(model.predict(prep(Xva)), yva), mae(model.predict(prep(Xte)), yte))
for name, (v_, t_) in results.items():
    print(f"{name:32} validation MAE {v_:5.1f}   test MAE {t_:5.1f}")
```

The linear model on raw inputs is hardly better than the mean: `hour` enters as one number, and the count is not a straight line in the hour. Give the linear model 48 indicator columns, one for each hour on each day type (an indicator column is 1 in the rows of its own hour and day type and 0 in all others), and it becomes a strong baseline. A person supplied the non-linearity by hand. The trees find it themselves.

Now the network. It gets the five raw inputs, as the trees do. Two preparations are needed that trees do not need. The inputs are **standardised** with the mean and standard deviation of the *training* set, so that pre-activations start near zero, and the same two numbers are applied to validation and test ([Pipelines](week5.html#pipeline)). The target is standardised too, and predictions are transformed back.

```python run title="A network with 64 hidden units, mini-batch SGD and early stopping"
mu, sd = Xtr.mean(axis=0), Xtr.std(axis=0)
y_mu, y_sd = ytr.mean(), ytr.std()
scale = lambda X: (X - mu) / sd
predict = lambda net, X: net.forward(scale(X)) * y_sd + y_mu

net = Net(5, 64, np.random.default_rng(2027), act="tanh")
r = np.random.default_rng(2027)
A, target = scale(Xtr), (ytr - y_mu) / y_sd
best, curve = (np.inf, None, 0), []
for epoch in range(1, 41):
    order = r.permutation(len(A))
    for start in range(0, len(A), 128):
        rows = order[start:start + 128]
        out = net.forward(A[rows])
        net.step(net.backward((out - target[rows]) / len(rows)), 0.2)
    val = mae(predict(net, Xva), yva)
    curve.append(val)
    if val < best[0]:
        best = (val, {k: np.copy(getattr(net, k)) for k in ("W1", "b1", "w2", "b2")}, epoch)
for k, v_ in best[1].items():
    setattr(net, k, v_)
print("validation MAE every 5 epochs:", np.round(curve[4::5], 1).tolist())
test, err = parts[2], np.abs(predict(net, Xte) - yte)
year, to_nov = test.timestamp.dt.year.to_numpy(), (test.timestamp.dt.strftime("%m-%d") < "11-13").to_numpy()
for y_ in (2025, 2026):
    w = (year == y_) & to_nov                    # the same months in both years: 1 January to 12 November
    print(y_, " test MAE of the network:", err[w].mean().round(1), "  mean recorded count per hour:", yte[w].mean().round(1))
print(f"best epoch {best[2]}:  validation MAE {best[0]:.1f}   test MAE {mae(predict(net, Xte), yte):.1f}   parameters: {net.W1.size + 64 + 64 + 1}")
```

Put the results side by side.

| Model | What a person had to do | Validation MAE | Test MAE |
|---|---|---|---|
| Training mean | nothing | 89.9 | 102.3 |
| Linear, raw inputs | nothing | 77.0 | 89.0 |
| Linear, 48 hour indicators | design the indicators | 38.1 | 50.3 |
| Tree, depth 12 | choose the depth | 28.1 | 42.8 |
| Boosted trees | nothing (default settings) | 26.2 | 41.2 |
| Network, 64 hidden units | standardise, choose width, learning rate, epochs; stop early | 30.8 | 43.5 |

The network learned the two-peak curve from the raw hour. It beats both linear models without being given indicator columns, which is what the hidden layer is for. It does not beat the trees. The boosted trees needed no preparation and no tuning, and they are ahead on validation (26.2 against 30.8) and on test (41.2 against 43.5). The single tree is ahead too. The network's width and learning rate came from trying a few values on validation, so it also had more attention than any other row.

Two more observations keep the comparison honest.

- Every model is worse on the test period than on validation. From 1 January to 12 November the network's error is 37.6 in 2025 and 51.8 in 2026. Over the same months the mean recorded count per hour rose from 125.2 to 152.7, and none of the models has an input that could know this. That is consistent with a change in the world ([When the world changes](week5.html#shift)). The table cannot separate it from other causes, such as settings chosen on 2024.
- The network's validation error moves up and down between epochs. Mini-batch noise and a fairly large learning rate cause this, and it is why the best epoch must be chosen on validation data and not assumed to be the last one.

:::key On tables, start with trees
Small tabular problems with a few meaningful columns are where tree ensembles are hardest to beat. A large benchmark study reaches the same conclusion for medium-sized tabular data ([Grinsztajn, Oyallon and Varoquaux, 2022](https://arxiv.org/abs/2207.08815)). Neural networks earn their cost where the inputs are raw signals with structure in space or time, such as images, sound and text, and where a person cannot design the features.
:::

:::quiz
In the experiment above, a teammate proposes to standardise all rows at once, `(X - X.mean()) / X.std()`, computed on training, validation and test hours together, "so that all three sets are on exactly the same scale". The split is by time. What is the precise objection?
- [ ] None. Standardisation is a linear change of units and cannot leak anything. :: The mean and standard deviation are estimated from data. Estimating them from the test period uses information from the future that the model would not have when deployed.
- [ ] The three sets would then have different scales. :: The proposal gives them the same scale. The problem is where the two numbers per column come from, not whether they are shared.
- [ ] Neural networks must never be standardised with a standard deviation. :: Standardising with the training mean and standard deviation is the normal and recommended preparation.
- [x] The scaling constants would depend on validation and test rows, so the evaluation is no longer of a procedure that saw only the training period. Fit the constants on training data and apply them unchanged. :: Every quantity estimated from data belongs to the fitted procedure. Here the leak is probably small, but it makes the reported error an estimate for a model that could not exist at prediction time.
:::

:::exercise What did the hidden layer learn?
Use the trained `net`. Fix a dry, calm day with `tmax_c` = 18, `precip_mm` = 0 and `wind_kmh` = 8. (a) Print the network's predicted count for each hour 0 to 23, once for a weekday and once for a weekend day. (b) Compare the weekday predictions at 08:00 and 17:00 with the mean weekday profile printed at the top of the page. (c) Does the weekend prediction have the two commuting peaks? What does that tell you about the function the network represents?
---solution---
```python run
hours = np.arange(24.0)
for weekend in (0, 1):
    grid = np.c_[hours, np.full(24, weekend), np.full(24, 18.0), np.zeros(24), np.full(24, 8.0)]
    pred = predict(net, grid)
    print("weekend" if weekend else "weekday", pred.round(0).astype(int).tolist())
    print("   peak hour:", int(hours[np.argmax(pred)]), " prediction at 08:00:", round(pred[8]), " at 17:00:", round(pred[17]))
```

(a) and (b): the weekday row rises to a morning peak of 273 at 08:00, dips to about 104 around midday, and rises to a higher peak of 388 at 17:00. The profile at the top of the page has 273 and 359 there, as means over all weekdays of 2022 and 2023. The predictions are for one warm dry day, so they need not equal those means. Notice also the first two weekday values, $-12$ and $-6$: nothing in the network keeps its output above zero, and a count cannot be negative. (c) The weekend row has one broad maximum near 13:00 and no morning peak. So the effect of `hour` depends on `weekend`: the network represents an **interaction** between the two inputs. Nobody told it to. A linear model on raw inputs cannot represent this, and the 48 indicator columns wrote the same interaction down by hand. The hidden units combine `hour` and `weekend` in one weighted sum before the non-linearity, and that is where the interaction comes from.
:::

## What width and depth can represent {#depth}

You may hear the sentence "a neural network can approximate any function" given as a reason to use one. This section is a wider view that the course does not need. It states what the theorem behind that sentence says, so that you can tell when the sentence claims more than the theorem proves.

How complicated a function can a network compute? There is a famous theorem, and it is quoted wrongly more often than rightly.

### One hidden layer is enough, in a precise sense

Start in one dimension, where you can see the argument. A one-hidden-layer ReLU network on $[0, 1]$,

$$g(x) = c_0 + \sum_{j=1}^{k} c_j\,\max(0,\ x - t_j),$$

is a continuous function made of straight pieces, with a possible corner at each **knot** $t_j$. Conversely, any continuous piecewise linear function with corners at $t_2 < \dots < t_k$ can be written in this form: take $t_1 = 0$, let $c_1$ be the first slope and $c_j$ the *change* of slope at $t_j$.

So choose $k$ equal intervals and let $g$ connect the points of a target function $f$ at the knots. For a continuous $f$ on $[0,1]$, the gap $\max_x|f(x) - g(x)|$ tends to 0 as $k \to \infty$, because a continuous function on a closed bounded interval is uniformly continuous (for any gap you choose there is one distance, valid on the whole interval, such that points closer than this distance have values of $f$ closer than the gap). If $f$ is twice continuously differentiable, the classical bound for linear interpolation gives more:

$$\max_{x\in[0,1]}|f(x) - g(x)| \le \frac{1}{8k^2}\,\max_{x\in[0,1]}|f''(x)| .$$

Doubling the number of units divides the bound by four.

:::widget nn-pieces Straight pieces that add up to a curve
Each amber line is one ReLU unit alone, and the blue curve is their sum plus the target's value at 0. Raise the units from 4 to 8 to 16 on the smooth curve and watch the largest gap shrink by about a factor of four each time. Then switch to the fast wiggle, where 8 units are useless and 40 are barely enough: the number of units needed depends on the target.
:::

```python run title="The interpolation bound, checked"
f = lambda x: np.sin(2 * np.pi * x) + 0.5 * x
xs = np.linspace(0, 1, 20001)
for k in (4, 8, 16, 32, 64):
    knots = np.linspace(0, 1, k + 1)
    slopes = np.diff(f(knots)) / np.diff(knots)
    c = np.r_[slopes[0], np.diff(slopes)]                         # first slope, then the changes of slope
    g = f(0) + (np.maximum(0, xs[:, None] - knots[None, :-1]) * c).sum(axis=1)
    print(f"{k:3d} units: largest gap {np.abs(f(xs) - g).max():.5f}   bound {(2 * np.pi) ** 2 / (8 * k * k):.5f}")
```

The gap stays below the bound and falls by a factor close to four per doubling. In higher dimensions and for other activations the proof is harder, and the statement is this. In it, $\sup_{x\in K}$ is the supremum over $K$: the largest gap over all points of $K$ when a largest one exists, and otherwise the smallest number that no gap exceeds.

:::theorem Universal approximation (one hidden layer)
Let $\varphi:\mathbb{R}\to\mathbb{R}$ be continuous and not a polynomial. Let $K \subset \mathbb{R}^d$ be compact (closed and bounded) and $f: K \to \mathbb{R}$ continuous. Then for every $\varepsilon > 0$ there exist a number of units $H$ and parameters $c_j, b_j \in \mathbb{R}$, $w_j \in \mathbb{R}^d$ such that
$$\sup_{x\in K}\ \Big|\,f(x) - \sum_{j=1}^{H} c_j\,\varphi(w_j^\top x + b_j)\Big| < \varepsilon .$$
If $\varphi$ is a polynomial of degree $m$, every such sum is a polynomial of degree at most $m$, and on $K = [0,1]$ these cannot approximate every continuous $f$.
:::

This form is due to [Leshno, Lin, Pinkus and Schocken (1993)](https://doi.org/10.1016/S0893-6080(05)80131-5). Earlier versions for sigmoid-type activations are by [Cybenko (1989)](https://doi.org/10.1007/BF02551274) and [Hornik (1991)](https://doi.org/10.1016/0893-6080(91)90009-T). ReLU and tanh are continuous and not polynomials, so both qualify.

Read the theorem as a mathematician reads any theorem: what is assumed, what is concluded, and what is *not* said.

| The theorem says | The theorem does not say |
|---|---|
| Some finite network is within $\varepsilon$ of $f$ | How many units $H$ are needed. It may be astronomically large |
| Such weights **exist** | That gradient descent **finds** them |
| The approximation holds on a compact set $K$ | Anything outside $K$: no statement about extrapolation |
| $f$ is a continuous function | That $f$ can be learned from a finite, noisy sample |
| The error is measured in the supremum over $K$ | Anything about the error on new data |

It is an existence theorem about **representation**. It says the family of one-hidden-layer networks is rich enough. Polynomials are also rich enough in this sense (the Weierstrass theorem). Being able to represent the target is necessary for learning it and nowhere near sufficient. The overfitting experiment above used a network that could represent a good boundary and learned a poor one.

:::quiz
A blog post says: "By the universal approximation theorem, a neural network with one hidden layer can learn any function from data." Which correction is accurate?
- [ ] The theorem needs at least two hidden layers. :: One hidden layer is exactly the setting of the theorem. Depth is not required for the statement.
- [ ] The theorem holds only for the sigmoid activation. :: It holds for every continuous activation that is not a polynomial, including ReLU and tanh.
- [x] The theorem states that suitable weights exist for a continuous function on a compact set. It says nothing about finding them by training, about the number of units, or about a finite noisy sample. :: "Can represent" and "can learn" are different claims. Learning also depends on the optimiser, the amount of data and the noise, none of which appear in the theorem.
- [ ] The theorem is false, because networks overfit. :: Overfitting does not contradict the theorem. The theorem says that a good approximation exists. Overfitting is about finding one from a sample.
:::

### What depth adds

If one hidden layer suffices, why are modern networks deep? Because "suffices" ignores the cost. Some functions need far fewer units when layers are composed.

The tent map $T(x) = 2\max(0, x) - 4\max(0, x - \frac12)$ uses two ReLU units. On $[0, 1]$ it goes up from 0 to 1 and back down to 0. Apply it again to its own output, and each rising or falling piece is folded once more.

```python run title="Composing a two-unit layer with itself"
tent = lambda x: 2 * np.maximum(x, 0) - 4 * np.maximum(x - 0.5, 0)
xs = np.linspace(0, 1, 100001)
out = xs.copy()
for layers in range(1, 7):
    out = tent(out)
    direction = np.sign(np.diff(out))
    pieces = 1 + int((np.diff(direction) != 0).sum())
    print(f"{layers} layers, {2 * layers:2d} units in total: {pieces:3d} linear pieces   (units needed with one hidden layer: at least {pieces - 1})")
```

With $k$ layers of two units the function has $2^k$ linear pieces. A one-hidden-layer ReLU network of one input with $H$ units has at most $H + 1$ pieces, since each unit adds at most one corner. So it needs at least $2^k - 1$ units to produce the same function: 12 units in depth against 63 in width at $k = 6$, and the gap roughly doubles with every layer. Telgarsky turned this construction into a general separation between deep and shallow networks ([Benefits of depth in neural networks](https://arxiv.org/abs/1602.04485)).

The lesson is limited. Depth lets a network *reuse* a computation: each layer works on features that the previous layer built. Functions with that compositional structure are represented efficiently. The example shows that such functions exist. It does not show that your data have this structure, and deeper networks are harder to train.

:::exercise Count pieces and parameters
(a) A one-hidden-layer ReLU network with one input and $H$ hidden units has how many parameters, and at most how many linear pieces? (b) A network with one input, $k$ hidden layers of 2 ReLU units each and one linear output has how many parameters? (c) For $k = 10$, compare the parameters of the deep network with those of the smallest one-hidden-layer network that can have as many pieces as the tent construction.
---solution---
(a) Each hidden unit has one weight and one bias, and the output has $H$ weights and one bias: $3H + 1$ parameters. Each unit contributes at most one corner, so there are at most $H$ corners and $H + 1$ pieces.

(b) The first hidden layer has $2 \times 1$ weights and 2 biases, 4 parameters. Each of the other $k - 1$ hidden layers has $2 \times 2$ weights and 2 biases, 6 parameters. The output has 2 weights and 1 bias. Total: $4 + 6(k-1) + 3 = 6k + 1$.

(c) For $k = 10$ the deep network has 61 parameters and the tent construction gives $2^{10} = 1024$ pieces. A one-hidden-layer network needs $H + 1 \ge 1024$, so $H \ge 1023$ units and $3 \times 1023 + 1 = 3070$ parameters. The ratio is about 50, and it nearly doubles with every added layer, because the deep count grows linearly in $k$ and the shallow one like $2^k$. The comparison is about one specific, highly regular function. It shows what depth *can* buy, not what it buys on a typical dataset.
:::

## What modern networks add {#modern}

In a lecture you may hear "convolutional network" and "attention" without a definition. This section is a wider view that the course does not need. It gives each idea one small calculation, so that you know what is being computed when the word appears.

The networks above are called **fully connected**: every unit sees every input, and nothing in the architecture knows what the inputs mean. Modern architectures build knowledge about the data into the connections. Two ideas cover most of what you will hear about.

### Convolution: the same small detector everywhere

Suppose you want to find the hour at which traffic rises fastest. A detector for "rising" needs two weights: $-1$ on one hour and $+1$ on the next. A **convolution** applies the same small set of weights, the **kernel**, at every position of the input.

```python run title="One kernel, slid along the weekday profile"
kernel = np.array([-1.0, 1.0])                                  # responds to an increase from one hour to the next
p = profile.to_numpy()
response = np.array([p[t:t + 2] @ kernel for t in range(len(p) - 1)])
print("response:", response.round(0).astype(int).tolist())
print("strongest rise: from hour", int(np.argmax(response)), "to", int(np.argmax(response)) + 1,
      "  strongest fall: from hour", int(np.argmin(response)), "to", int(np.argmin(response)) + 1)
```

The same two numbers, applied at 23 positions, find the steepest rise between 06:00 and 07:00 and the steepest fall between 17:00 and 18:00. The layer has 2 parameters. A fully connected layer from 24 inputs to 23 outputs would have $24 \times 23 = 552$ weights and would have to learn the same detector 23 separate times. Sharing the weights is a built-in assumption: *a pattern means the same thing wherever it occurs*. For images and many time series the assumption is good, and convolutional networks then learn from far fewer examples than fully connected ones ([LeCun and others, 1998](https://doi.org/10.1109/5.726791)). In a real network the kernel values are parameters, learned by backpropagation like every other weight.

### Attention: a weighted average with learned weights

In a sentence or a time series, the relevant context for one position may be far away, and which positions are relevant depends on the content. **Attention** lets each position build its own weighted average of all positions. The weights come from a similarity score between a **query** vector for the current position and a **key** vector for every position ([Vaswani and others, 2017](https://arxiv.org/abs/1706.03762)).

A small example with three positions and vectors of dimension $d = 2$. To keep it readable, each position's vector $x_i$ serves as its query, its key and its value:

$$x_1 = (1, 0), \qquad x_2 = (0, 1), \qquad x_3 = (1, 1).$$

Compute the new vector for position 3.

1. **Scores.** The score of position $i$ is the inner product of the query with key $i$, divided by $\sqrt d$: $s_i = x_3^\top x_i/\sqrt 2$. That gives $s = (1, 1, 2)/\sqrt 2 = (0.707,\ 0.707,\ 1.414)$.
2. **Weights.** The **softmax** turns scores into positive weights that sum to one: $a_i = e^{s_i}/\sum_k e^{s_k}$. Here $e^{0.707} = 2.028$ and $e^{1.414} = 4.113$, the sum is $8.169$, and $a = (0.248,\ 0.248,\ 0.503)$.
3. **Output.** The new vector is the weighted average of the values: $0.248\,(1,0) + 0.248\,(0,1) + 0.503\,(1,1) \approx (0.752,\ 0.752)$ with unrounded weights.

Position 3 attends most to itself, because its own key is most similar to its query, and equally to the other two.

```python run title="Scaled dot-product attention for all three positions"
Xa = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
scores = Xa @ Xa.T / np.sqrt(Xa.shape[1])                       # entry (i, k): query i with key k
weights = np.exp(scores) / np.exp(scores).sum(axis=1, keepdims=True)
print("weights (row i: how position i distributes its attention):\n", weights.round(3))
print("outputs:\n", (weights @ Xa).round(3))
```

In matrix form this is $\operatorname{softmax}(QK^\top/\sqrt{d})\,V$, the formula in the paper, with $Q = K = V = X$. A real attention layer first multiplies $X$ by three learned matrices to get separate queries, keys and values, so the network learns *what to look for* and *what to pass on*. The paper's reason for the division by $\sqrt d$: if the entries of queries and keys are independent ([Independence](chance.html#independence)) with mean 0 and variance 1, a dot product has variance $d$, and dividing keeps it near 1. Large scores would push the softmax into a region where one weight is nearly 1 and gradients vanish.

Two properties of this formula, as shown, are worth remembering. The output for a position depends on all other positions, however far away, in one step. And nothing in the formula knows the *order* of the positions: permute the rows of $X$ and the outputs are permuted in the same way. Networks built on attention therefore add information about position to the inputs.

### What stays the same

Convolution, attention, and the other parts of modern networks (normalisation layers, connections that skip layers, adaptive optimisers such as [Adam](https://arxiv.org/abs/1412.6980)) change the function family and make training easier. They do not change the method of this page. Every one of these networks is a composition of differentiable steps, trained by a forward pass, a loss, a backward pass and a gradient step on mini-batches. Libraries such as PyTorch compute the backward pass from the forward code. You have now done by hand what they automate.

:::quiz
Scaled dot-product attention is applied to three positions with vectors $x_1 = (2, 0)$, $x_2 = (0, 2)$, $x_3 = (0, 2)$, used as queries, keys and values, with $d = 2$. Consider the output for position 1. Use $e^{2.83} \approx 16.9$. Which statement is right?
- [ ] It is $(2, 0)$ exactly, because position 1 is most similar to itself. :: The softmax gives every position a positive weight. The largest weight is below 1, so the output is pulled towards the other vectors.
- [ ] It is the plain average $(0.67, 1.33)$, because attention averages. :: The average is weighted by the softmax of the scores. The scores are $4/\sqrt2 = 2.83$ for position 1 and 0 for the other two, so the weights are far from equal.
- [x] It is about $(1.79, 0.21)$: weights of about 0.89, 0.05 and 0.05. :: The scores are $(2.83, 0, 0)$, so the weights are $16.9/18.9 \approx 0.894$ and $1/18.9 \approx 0.053$ twice. The output is $0.894\,(2,0) + 0.106\,(0,2)$.
- [ ] It cannot be computed without learned query and key matrices. :: Learned matrices are part of a full attention layer. The formula itself applies to any queries, keys and values, including the raw vectors.
:::

:::quiz
A convolutional layer slides one kernel of length 3 along a sequence of 24 hourly values (no padding, step 1) and has one bias. A fully connected layer maps the same 24 values to the same number of outputs, with one bias per output. How do the parameter counts compare?
- [ ] 3 against 72. :: The convolution also has its bias. The fully connected layer has one weight for every pair of input and output, not three per output.
- [ ] 4 against 24. :: The number of outputs is 22, and each fully connected output has 24 weights and a bias.
- [ ] 66 against 550: the kernel has 3 weights at each of 22 positions. :: The kernel's 3 weights are *shared* by all 22 positions. Counting them 22 times misses the point of a convolution.
- [x] 4 against 550. :: The convolution has 3 shared weights and 1 bias. It produces $24 - 3 + 1 = 22$ outputs, and a fully connected layer with 22 outputs has $22 \times 24 + 22 = 550$ parameters.
:::

## Common mistakes {#mistakes}

| Mistake | What you see | Do this |
|---|---|---|
| No non-linearity between layers | A deep network that fits like linear regression | Put an activation after every hidden layer |
| Wrong shapes that broadcast | A loss that runs and does not fall; an $n \times n$ array | Print `.shape` after every line; keep rows as examples |
| Forgetting a factor in the backward pass | Slow or unstable training with no error message | Run a gradient check with centred differences |
| $\varepsilon$ too small in the check | The check fails although the code is right | Use about $10^{-5}$ in 64-bit arithmetic and a relative difference |
| Learning rate above $2/\kappa$ | The loss rises, then becomes `nan` | Reduce it by a factor of 3 to 10; plot the loss |
| All-zero or all-equal starting weights | Accuracy of a coin, or of one hidden unit | Random weights with variance near $1/n_{\text{in}}$ or $2/n_{\text{in}}$ |
| Inputs not standardised | Saturated units, tiny gradients | Standardise with training statistics only |
| Training until the training loss is zero | Validation loss rises; worse than a linear baseline | Early stopping on a validation set |
| Reporting the validation minimum | An optimistic number | Evaluate once on an untouched test set |
| No simple baseline | "The network reaches 43" means nothing alone | Fit a linear model and a tree first |
| "Universal approximation, so it will learn" | Confidence without evidence | The theorem is about existence, not training or data |

:::quiz
You train a one-hidden-layer network on standardised inputs. The training loss falls for three epochs, then jumps to a very large value and becomes `nan`. The gradient check passed on a small example. Which first action is most likely to help?
- [ ] Add more hidden units. :: A larger network does not make steps shorter. With the same learning rate it tends to diverge in the same way.
- [x] Reduce the learning rate, for example by a factor of 10, and plot the loss per step. :: A loss that grows and overflows is the typical sign of a step that is too long for the steepest direction. If a smaller rate does not help, look for values that are not finite and repeat the gradient check.
- [ ] Rewrite the backward pass. :: The gradient check compared it with finite differences and it agreed. The evidence points away from the gradient.
- [ ] Train for more epochs. :: Once parameters are `nan`, every later value is `nan`. More epochs cannot recover.
:::

## Key terms {#terms ref}

:::cards
- Neuron (unit) :: Computes $h = \varphi(w^\top x + b)$: a weighted sum of inputs plus a bias, passed through an activation.
- Activation :: The fixed non-linear function $\varphi$ applied by a unit, such as ReLU, tanh or sigmoid. Without it, layers collapse into one linear map.
- ReLU :: $\max(0, z)$. Slope 1 for positive $z$, slope 0 for negative $z$, a corner at 0.
- Hidden layer :: A layer between input and output. Its values are learned features, not observed in the data.
- Forward pass :: Computing the output from the input, layer by layer, and storing the intermediate values.
- Loss :: A number that measures how far outputs are from targets, such as squared error or cross-entropy. Training minimises it.
- Gradient :: The vector of partial derivatives of the loss with respect to all parameters. It points in the direction of steepest increase.
- Backpropagation :: The chain rule applied from the loss back to the inputs. One backward pass gives every partial derivative.
- Gradient check :: Comparing the backward pass with centred finite differences, $[L(\theta+\varepsilon) - L(\theta-\varepsilon)]/2\varepsilon$, as a test.
- Learning rate :: The step length $\eta$ in $\theta \leftarrow \theta - \eta\nabla L$. On a bowl with curvature $\kappa$, steps diverge when $\eta > 2/\kappa$.
- Mini-batch SGD :: Gradient steps computed on small random subsets. A freshly drawn subset gives an unbiased, noisy estimate of the full gradient.
- Epoch :: One pass through all training examples. With $n$ examples and batch size $m$, about $n/m$ updates.
- Cross-entropy :: $-[y\log p + (1-y)\log(1-p)]$ for a label $y$ and probability $p$. With a sigmoid output, $\partial\ell/\partial z = p - y$.
- Symmetry breaking :: Units with equal starting weights get equal gradients and stay equal. Random initialisation makes them differ.
- Saturation :: A tanh or sigmoid unit with large $|z|$: its derivative is near zero, so little gradient passes through.
- Dead ReLU :: A ReLU unit whose pre-activation is negative for every example. Its gradient is zero and it never recovers.
- Overfitting :: Training loss keeps falling while the loss on unseen data rises. The model is fitting noise in the sample.
- Early stopping :: Keep the weights from the step with the lowest validation loss. Report performance on a separate test set.
- Universal approximation :: For a continuous function on a compact set, some one-hidden-layer network is uniformly close. Existence only.
- Convolution :: One small kernel of weights applied at every position. Assumes a pattern means the same wherever it occurs.
- Attention :: Each position outputs a softmax-weighted average of value vectors, with weights from query and key inner products.
- Softmax :: Maps scores $s_i$ to weights $e^{s_i}/\sum_k e^{s_k}$: positive, summing to one, larger for larger scores.
:::
