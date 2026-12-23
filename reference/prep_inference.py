"""Optional practice on inference. Run from the starter project root."""
import numpy as np
from scipy.stats import norm

rng = np.random.default_rng(2027)
truth = 10.0
sigma = 3.0
samples = rng.normal(truth, sigma, size=(4000, 25))
estimates = samples.mean(axis=1)

# Standard error under independent normal sampling.
se = sigma / np.sqrt(samples.shape[1])
critical = norm.ppf(.975)
covered = abs(estimates - truth) <= critical * se
print("coverage", covered.mean())

# Invert the matching two-sided test.
pvalues = 2 * norm.sf(abs(estimates - truth) / se)
print("rejection", (pvalues < .05).mean())
print("interval/test agreement", np.mean(covered == (pvalues >= .05)))

# Independent alternative experiment. Keep the null calculation above intact.
alt_rng = np.random.default_rng(2028)
shift = .6
alt = alt_rng.normal(truth + shift, sigma, size=samples.shape).mean(axis=1)
power = np.mean(abs(alt-truth)>critical*se)
delta = shift / (sigma / np.sqrt(samples.shape[1]))
exact = norm.cdf(-critical-delta) + norm.sf(critical-delta)
print("power simulation, exact, Monte Carlo SE",
      power, exact, np.sqrt(exact*(1-exact)/len(alt)))
