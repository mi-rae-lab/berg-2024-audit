"""Exploratory permutation and scaling checks. Run from the repository root.

Exchange complete listener Y vectors while holding X fixed. The reference
assumes independent exchangeable pairing of the two vectors across listeners.
It does not model shared-baseline error or test a causal treatment interaction.
For standardized stacks the statistic is the mean of the seven endpoint
correlations. For person averages it is a single between-listener correlation.
Absolute-r and null-centered tails differ when stacked tasks have nonzero
means. Both are reported to expose this dependency on the pooling rule.
"""
from itertools import combinations, permutations
from math import factorial
from functools import lru_cache
import numpy as np
from scipy import stats
from inputs import E, M, Z, load, moments, write
from audit import data, holm, pear


@lru_cache(None)
def orders(k):
    return np.array(list(permutations(range(k))))


def extreme_count(matrix, tol=0):
    """Count all labelled assignments with |sum| >= |trace| - tol.

    Given fixed columns for the first k rows there are k! left sums and
    (n-k)! right sums. Count their pairs in both tails by binary search.
    Each permutation has exactly one such split. Tied sums retain multiplicity.
    """
    n = len(matrix)
    assert matrix.shape == (n, n)
    k = n // 2
    limit = abs(matrix.trace()) - tol
    if limit <= 0:
        return factorial(n)
    count = total = 0
    for cols in combinations(range(n), k):
        rest = np.array([i for i in range(n) if i not in cols])
        left = matrix[np.arange(k), np.array(cols)[orders(k)]].sum(axis=1)
        right = np.sort(matrix[np.arange(k, n), rest[orders(n-k)]].sum(axis=1))
        total += len(left) * len(right)
        count += np.searchsorted(right, -limit-left, side='right').sum()
        count += len(left) * len(right) - np.searchsorted(right, limit-left, side='left').sum()
    assert total == factorial(n) and 1 <= count <= total
    return int(count)


def self_test():
    # Direct enumeration on small asymmetric examples, including ties.
    rng = np.random.default_rng(93421)
    for n in range(3, 8):
        for matrix in (np.zeros((n, n), dtype=int), rng.integers(-3, 5, (n, n))):
            expected = sum(abs(matrix[np.arange(n), j].sum()) >= abs(matrix.trace())
                           for j in permutations(range(n)))
            assert extreme_count(matrix) == expected


def endpoints(d):
    record = []
    for m in M:
        _, pairs = moments(d, m)
        x, y = np.array(pairs, dtype=np.int64).T
        n = len(x)
        u, v = n*x-x.sum(), n*y-y.sum()
        assert n * int(abs(u).max()) * int(abs(v).max()) < 2**62
        count = extreme_count(np.outer(u, v))
        r = 0.0 if u @ v == 0 else pear(x, y)[0]
        record.append([m, n, r, count, factorial(n), count/factorial(n)])
    write('endpoint_permutation', 'measure n r extreme all_assignments p Holm7',
          [r+[adj] for r, adj in zip(record, holm([v[-1] for v in record]))])


def aggregations(scores):
    # Dimensions are listener, condition and endpoint. The last two columns
    # contain file Z ratings, centered and scaled over the full deposited file.
    x = scores[:, 0, :] - scores[:, 4, :]
    y = scores[:, 5, :] - scores[:, 0, :]
    file_cols = [0, 1, 2, 3, 4, 7, 8]
    file_z = (x[:, file_cols], y[:, file_cols])
    x, y = x[:, :7], y[:, :7]
    sx, sy = [stats.zscore(t, axis=0, ddof=1) for t in (x, y)]
    sign = np.array([1 if e['better'] == 'higher' else -1 for e in E])
    return {
        'raw': (x, y),
        'file_z_ratings': file_z,
        'oriented': (sign*x, sign*y),
        'within_task_z': (sx, sy),
        'oriented_z_average': tuple((sign*t).mean(axis=1, keepdims=True) for t in (sx, sy))
    }


def run(d):
    endpoints(d)
    pools, standardized = [], []
    for n in (11, 12):
        scores = np.stack([data(d, m, n) for m in M+Z], axis=-1)
        # Deleted fits recompute task means and SDs for both changes.
        # File Z ratings stay as deposited by definition.
        deletions = [aggregations(np.delete(scores, j, axis=0)) for j in range(n)]
        for kind, (u, v) in aggregations(scores).items():
            r, naive_p = pear(u, v)
            if kind == 'within_task_z':
                assert abs(r - stats.pearsonr(u, v, axis=0).statistic.mean()) < 1e-12
            # A fixed grand mean and norm on each axis makes the permuted
            # Pearson coefficient the sum of assigned matrix entries.
            a, b = u-u.mean(), v-v.mean()
            matrix = (a @ b.T) / (np.linalg.norm(a)*np.linalg.norm(b))
            assert abs(r - matrix.trace()) < 1e-12
            # Under reassignment, expected sum = n times the grand matrix mean.
            # A two-sided tail about this null center removes fixed task offsets.
            null_r = n * matrix.mean()
            tolerances = (1e-14, 1e-13, 1e-12)
            counts = [extreme_count(matrix, tol) for tol in tolerances]
            adjusted = [extreme_count(matrix-matrix.mean(), tol) for tol in tolerances]
            assert len(set(adjusted)) == 1, (n, kind, adjusted)
            if kind in ('within_task_z', 'oriented_z_average'):
                assert abs(null_r) < 1e-12 and counts == adjusted
                null_r = 0.0
            assert len(set(counts)) == 1, (n, kind, counts)
            theta = [pear(*subset[kind])[0] for subset in deletions]
            pools.append([n, kind, u.size, r, naive_p, *counts, factorial(n),
                          counts[1]/factorial(n), null_r, adjusted[1], adjusted[1]/factorial(n),
                          min(theta), max(theta)])
        # This alternative divides both changes by the same personal SD
        # including IGES itself. It is descriptive, unsuitable for prediction.
        for j, m in enumerate(M):
            q = scores[:, :, j]
            sd = q.std(axis=1, ddof=1)
            assert (sd > 0).all()
            B, A, I = q[:, [0, 4, 5]].T
            x, y = B-A, I-B
            r, p = pear(x/sd, y/sd)
            b, a, i = stats.zscore(q, axis=1, ddof=1)[:, [0, 4, 5]].T
            assert abs(r - pear(b-a, i-b)[0]) < 1e-12
            raw_r = pear(x, y)[0]
            standardized.append([n, m, 0.0 if abs(raw_r) < 1e-14 else raw_r, r, p])
    write('poolcheck', 'n aggregation rows r naive_p extreme_tol1e-14 extreme_tol1e-13 '
          'extreme_tol1e-12 all_assignments block_p null_mean_r centered_extreme '
          'centered_block_p refit_drop_min refit_drop_max', pools)
    write('within_person', 'n measure raw_r person_z_r nominal_p', standardized)


if __name__ == '__main__':
    self_test()
    run(load())
