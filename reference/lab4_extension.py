"""Coverage comparisons with paired Monte Carlo estimates."""
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import t

def main():
    rng = np.random.default_rng(2030)
    mu = np.exp(1.5**2/2)
    reps, boot = 1500, 499
    sizes = [8,30,100]
    coverage, errors, differences, paired_errors = [], [], [], []
    for n in sizes:
        hits = []
        for x in rng.lognormal(0,1.5,size=(reps,n)):
            half = t.ppf(.975,n-1)*x.std(ddof=1)/np.sqrt(n)
            lo,hi = np.quantile(x[rng.integers(0,n,size=(boot,n))].mean(1),[.025,.975])
            hits.append([abs(x.mean()-mu)<=half,lo<=mu<=hi])
        h = np.asarray(hits,dtype=float)
        print(n, "coverage", np.round(h.mean(0),3),
              "MC SE", np.round(h.std(0,ddof=1)/np.sqrt(reps),3))
        delta = h[:,1]-h[:,0]
        coverage.append(h.mean(0))
        errors.append(h.std(0,ddof=1)/np.sqrt(reps))
        differences.append(delta.mean())
        paired_errors.append(delta.std(ddof=1)/np.sqrt(reps))
        print("paired difference and SE",round(delta.mean(),3),
              round(delta.std(ddof=1)/np.sqrt(reps),3))

    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for j, label in enumerate(["t", "Percentile bootstrap"]):
        axes[0].errorbar(sizes, np.array(coverage)[:,j],
                         yerr=2*np.array(errors)[:,j], marker="o", label=label)
    axes[0].axhline(.95, linestyle="--")
    axes[0].set(xlabel="Sample size", ylabel="Coverage")
    axes[0].legend()
    axes[1].errorbar(sizes, differences, yerr=2*np.array(paired_errors), marker="o")
    axes[1].axhline(0, linestyle="--")
    axes[1].set(xlabel="Sample size", ylabel="Bootstrap minus t coverage")
    fig.tight_layout()
    Path("figs").mkdir(exist_ok=True)
    fig.savefig("figs/lab4_extension.png")
    plt.close(fig)

if __name__ == "__main__":
    main()
