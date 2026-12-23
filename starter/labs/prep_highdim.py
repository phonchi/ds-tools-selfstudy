"""Check simultaneous distance preservation on a simulated finite set."""
import numpy as np
from scipy.spatial.distance import pdist


def main():
    rng = np.random.default_rng(2027)
    points = rng.normal(size=(60, 500))
    original = pdist(points)**2
    eps, delta = .2, .05
    m = len(points)
    # TODO: compute the sufficient dimension using the theorem.
    sufficient = 0
    print("Sufficient dimension:", sufficient)
    for k in [20, 80, 200]:
        matrix = rng.normal(size=(k, points.shape[1]))  # TODO: normalise the matrix by the correct factor.
        ratio = pdist(points @ matrix.T)**2 / original
        # TODO: count every ratio outside the tolerance interval.
        violations = 0
        print(k, "ratio range", np.round([ratio.min(), ratio.max()], 3),
              "violations", violations, "of", len(ratio))


if __name__ == "__main__":
    main()
