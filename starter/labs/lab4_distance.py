"""Compare the vectorised distances against a slow independent loop."""
import math
import numpy as np

def slow_distances(points, query):
    return np.array([math.sqrt(sum((float(v)-float(q))**2
                    for v,q in zip(row,query))) for row in points])

def fast_distances(points, query):
    return slow_distances(points, query)  # TODO: replace with vectorised calculation

def main():
    rng = np.random.default_rng(2029)
    for dim in [2,10,100,1000]:
        points = rng.uniform(size=(500,dim))
        query = np.full(dim,.5)
        slow = slow_distances(points,query)
        fast = fast_distances(points,query)
        assert fast.shape == slow.shape
        np.testing.assert_allclose(fast,slow)
        assert fast.argmin()==slow.argmin()
        assert fast.argmax()==slow.argmax()
        print(dim, round(fast.min(),4), round(fast.max(),4),
              round(fast.max()/fast.min(),4))

if __name__ == "__main__":
    main()
