"""Check simultaneous distance preservation on a simulated finite set."""
import numpy as np
from scipy.spatial.distance import pdist


def main():
    rng = np.random.default_rng(2027)
    points = rng.normal(size=(60, 500))
    original = pdist(points)**2
    eps, delta = .2, .05
    m = len(points)
    sufficient = int(np.ceil(4*np.log(m*(m-1)/delta)/(eps**2*(1-2*eps/3))))
    print("Sufficient dimension:", sufficient)
    for k in [20, 80, 200]:
        matrix = rng.normal(size=(k, points.shape[1])) / np.sqrt(k)
        ratio = pdist(points @ matrix.T)**2 / original
        violations = np.count_nonzero((ratio < 1-eps) | (ratio > 1+eps))
        print(k, "ratio range", np.round([ratio.min(), ratio.max()], 3),
              "violations", violations, "of", len(ratio))


if __name__ == "__main__":
    main()
