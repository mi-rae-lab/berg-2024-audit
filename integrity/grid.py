"""Exact Table III score-grid tests. Run from the repository root with Python 3.12+."""
import csv
import os
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement
from math import isqrt
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path.cwd() / 'analysis'))
import inputs  # verifies the original external file and panel keys


class Grid(NamedTuple):
    measure: str
    label: str
    step: F
    low: int | None   # low and high in integer ticks
    high: int | None


# Rectangular supports, no restriction on the frequency of a tick.
RELEASE = [
    Grid('SRT', 'released', F(1), None, None),
    Grid('VOWELS', 'released', F(1, 100), 0, 10000),
    Grid('CONS', 'released', F(1, 100), 0, 10000),
    Grid('BKBSIN', 'released', F(1, 2), None, None),
    Grid('QSMD', 'released', F(1, 100), None, None),
    Grid('SOUNDQUALITY', 'released', F(1), 0, 10),
    Grid('DIFFICULTY', 'released', F(1), 0, 10),
]
OTHER = [
    Grid('SRT', 'half_dB', F(1, 2), None, None),
    Grid('BKBSIN', 'CI_loss', F(1, 2), -10, 52),
    Grid('BKBSIN', 'SNR50', F(1, 2), -15, 47),
    *[Grid(m, f'trials_{k}', F(100, k), 0, k)
      for m, nominal in [('VOWELS', 36), ('CONS', 60)] for k in [nominal, 24]]
]
MODES = ['nearest', 'even', 'inclusive', 'truncate', 'double', 'sd_double', 'double_even']


def ceil(x):
    return -(-x // 1)


class Interval(NamedTuple):
    a: F
    b: F
    left: bool
    right: bool

    def integers(self):
        return (ceil(self.a) if self.left else self.a // 1 + 1,
                self.b // 1 if self.right else ceil(self.b) - 1)


def window(target, mode, sd=False):
    """Invert rounding a mean or nonnegative SD to the printed tenth."""
    k = 10 * target
    assert k.denominator == 1
    if mode == 'sd_double':
        mode = 'double' if sd else 'nearest'
    if mode == 'truncate':
        return Interval(target - F(target <= 0, 10), target + F(target >= 0, 10),
                        target > 0, target < 0)
    a, b = target - F(1, 20), target + F(1, 20)
    if mode == 'inclusive':
        return Interval(a, b, True, True)
    if mode in ('even', 'double_even'):
        keep = (k % 2 == 0)
        if mode == 'even':
            return Interval(a, b, keep, keep)
        # The first/last admissible hundredths have odd last digits for
        # an even target tenth (both boundary hundredths included).
        w = F(1 if keep else -1, 200)
        return Interval(a - w, b + w, not keep, not keep)
    assert mode in ('nearest', 'double')
    w = F(1, 200) if mode == 'double' else F(0)
    return Interval(a - w if k > 0 else a + w, b + w if k < 0 else b - w,
                    k > 0, k < 0)


def forward(z, places, root, even, truncate):
    """Independent forward display check, with root=True for a variance."""
    numerator = abs(z.numerator) * 10 ** (places * (2 if root else 1))
    denominator = z.denominator
    digit = numerator // denominator
    if root:
        assert z >= 0
        digit = isqrt(digit)
        diff = 4 * numerator - (2 * digit + 1) ** 2 * denominator
    else:
        diff = 2 * numerator - (2 * digit + 1) * denominator
    if not truncate and (diff > 0 or (diff == 0 and (not even or digit % 2))):
        digit += 1
    return F(-digit if z < 0 else digit, 10 ** places)


def shown(z, target, mode, root=False):
    if mode == 'inclusive':
        return (max(0, target - F(1, 20)) ** 2 <= z <= (target + F(1, 20)) ** 2
                if root else abs(z - target) <= F(1, 20))
    even = mode in ('even', 'double_even')
    if mode in ('double', 'double_even') or (mode == 'sd_double' and root):
        z = forward(z, 2, root, even, False)
        root = False
    return forward(z, 1, root, even, mode == 'truncate') == target


def sum_bounds(g, n, m, mode):
    a, b, left, right = window(m, mode)
    lo, hi = Interval(a * n / g.step, b * n / g.step, left, right).integers()
    if g.low is not None:
        lo, hi = max(lo, n * g.low), min(hi, n * g.high)
    return lo, hi


def square_bounds(g, n, df, d, mode, s):
    a, b, left, right = window(d, mode, True)
    assert b > 0 and d >= 0
    base, mult = F(s * s, n), df / (g.step * g.step)
    return Interval(base + mult * max(0, a) ** 2, base + mult * b ** 2,
                    left or a < 0, right).integers()


def balanced(n, s):
    x, r = divmod(s, n)
    return (n - r) * x * x + r * (x + 1) ** 2


def spread(n, s, lo, hi):
    if lo == hi:
        return n * lo ** 2
    extra = s - n * lo
    k, r = divmod(extra, hi - lo)
    return n * lo ** 2 + 2 * lo * extra + k * (hi - lo) ** 2 + r * r


def width(n, s, q):
    # At most sqrt((n-1)(nQ-S^2))/n from the mean.
    return isqrt((n - 1) * (n * q - s * s))


def limits(g, n, s, q):
    if g.low is not None:
        return g.low, g.high
    w = width(n, s, q)
    return -((w - s) // n), (s + w) // n


def candidates(g, n, df, d, mode, s):
    """Return count after each necessary filter and final search interval."""
    low, high = square_bounds(g, n, df, d, mode, s)
    q_count = max(0, high - low + 1)
    low += (s - low) % 2
    high -= (high - s) % 2
    parity = max(0, 1 + (high - low) // 2)
    low = max(low, balanced(n, s))
    if high < low:
        return q_count, parity, 0, None
    a, b = limits(g, n, s, high)
    high = min(high, spread(n, s, a, b))
    if high < low:
        return q_count, parity, 0, None
    return q_count, parity, 1 + (high - low) // 2, (low, high, a, b)


def multisets(n, s, low, high, a, b):
    """Enumerate sorted tick vectors. All cuts are necessary conditions."""
    if s < n * a or s > n * b or high < balanced(n, s) or low > spread(n, s, a, b):
        return
    if n == 1:
        yield (s,)
        return
    a = max(a, -((width(n, s, high) - s) // n))
    for x in range(a, min(b, s // n) + 1):
        if low > spread(n, s, x, b):
            break
        for xs in multisets(n - 1, s - x, low - x*x, high - x*x, x, b):
            yield (x, *xs)


@lru_cache(None)
def sd_possible(g, n, df, d, mode):
    # In an unbounded lattice translating all scores by one tick shifts
    # the sum by n at fixed SD. For bounded grids, cover every allowed sum.
    sums = (range(n) if g.low is None else
            sorted(range(n*g.low, n*g.high+1), key=lambda x: abs(2*x-n*(g.low+g.high))))
    for s in sums:
        *_, args = candidates(g, n, df, d, mode, s)
        if args and (v := next(multisets(n, s, *args), None)) is not None:
            assert shown(moments(v, g, df)[1], d, mode, True)
            return True
    return False


def moments(ticks, g, df):
    n, s, q = len(ticks), sum(ticks), sum(x*x for x in ticks)
    return g.step * s/n, g.step ** 2 * F(n*q - s*s, n*df)


def verify(ticks, g, n, df, m, d, mode):
    assert len(ticks) == n and tuple(sorted(ticks)) == ticks
    assert all(type(x) is int for x in ticks)
    assert g.low is None or g.low <= ticks[0] <= ticks[-1] <= g.high
    mean, variance = moments(ticks, g, df)
    assert shown(mean, m, mode) and shown(variance, d, mode, True)


def solve(g, n, df, m, d, mode, full=False):
    lo, hi = sum_bounds(g, n, m, mode)
    totals = max(0, hi - lo + 1)
    full = full or g.measure in ['SOUNDQUALITY', 'DIFFICULTY']
    pairs = parity = bounded = solutions = 0
    examples = []
    for s in range(lo, hi + 1):
        assert shown(g.step * s / n, m, mode)
        p, r, b, args = candidates(g, n, df, d, mode, s)
        pairs, parity, bounded = pairs+p, parity+r, bounded+b
        if not args or (solutions >= 2 and not full):
            continue
        for v in multisets(n, s, *args):
            verify(v, g, n, df, m, d, mode)
            solutions += 1
            if len(examples) < 2:
                assert v not in examples
                examples.append(v)
            if solutions == 2 and not full:
                break
    alone = bool(solutions) or sd_possible(g, n, df, d, mode)
    status = ('no_mean' if not totals else 'no_square' if not pairs else
              'parity' if not parity else 'bounds' if not bounded else
              'no_multiset' if not solutions else 'unique' if solutions == 1 else 'multiple')
    return (totals, pairs, parity, bounded, int(alone), solutions,
            int(full or solutions < 2), status), examples


def transfer_search(g, n, df, m, d):
    """SPRITE-style deterministic local search. Failure is inconclusive."""
    lo, hi = sum_bounds(g, n, m, 'nearest')
    steps = 0
    tried = 0
    for s in sorted(range(lo, hi+1), key=lambda x: abs(g.step*x/n - m)):
        tried += 1
        low, high = square_bounds(g, n, df, d, 'nearest', s)
        q = balanced(n, s)
        if high < q:
            continue
        a, b = limits(g, n, s, high)
        x, r = divmod(s, n)
        v = [x]*(n-r) + [x+1]*r
        while q < low:
            best = (0,)
            for i in range(n-1):
                for j in range(i+1, n):
                    gap = v[j] - v[i]
                    # Concentrate several one-tick transfers into a single step.
                    t = min(v[i] - a, b - v[j],
                            (isqrt(gap*gap + 2*(high-q)) - gap)//2)
                    if t > 0:
                        best = max(best, (2*t*(gap+t), i, j, t))
            if best[0] == 0:
                break
            change, i, j, t = best
            v[i] -= t
            v[j] += t
            v.sort()
            q += change
            steps += 1
            assert sum(v) == s and sum(x*x for x in v) == q <= high
        if low <= q <= high:
            v = tuple(v)
            verify(v, g, n, df, m, d, 'nearest')
            return tried, steps, v
    return tried, steps, None


def write(path, header, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        for row in rows:
            assert len(row) == len(header.split())
            w.writerow(row)


def ticks_from_csv(data, g, c, n):
    assert g.label == 'released'
    values = [F(data[p, c][g.measure]) / g.step for p in range(1, n+1)]
    assert all(y.denominator == 1 for y in values)
    v = tuple(sorted(int(y) for y in values))
    assert g.low is None or g.low <= v[0] <= v[-1] <= g.high
    return v


def supports(values, n):
    """Bit s of R[k][i] says k scores from values[i:] can sum to s."""
    size = len(values)
    reach = [[1] * (size + 1)]
    for _ in range(n):
        row = [0] * (size + 1)
        for i in range(size-1, -1, -1):
            row[i] = row[i+1] | (reach[-1][i] << values[i])
        reach.append(row)
    return reach


def subset(n, s, lo, hi, values, reach, start=0):
    """First sorted witness on a possibly uneven set of allowed ticks."""
    if s < 0 or ((reach[n][start] >> s) & 1) == 0:
        return None
    if hi < balanced(n, s) or lo > spread(n, s, values[start], values[-1]):
        return None
    if n == 1:
        return (s,)
    a = -((width(n, s, hi) - s) // n)
    for i in range(start, len(values)):
        x = values[i]
        if x < a:
            continue
        if x > s//n or lo > spread(n, s, x, values[-1]):
            break
        v = subset(n-1, s-x, lo-x*x, hi-x*x, values, reach, i)
        if v:
            return (x, *v)
    return None


def trial_sensitivity():
    """Exact feasibility after rounding individual percentages before aggregation."""
    for g in OTHER:
        if not g.label.startswith('trials_'):
            continue
        for n in (11, 12):
            scenarios = []
            for p in (2, 1, 0):
                y = Grid(g.measure, 'preround', F(1, 10**p), 0, 100 * 10**p)
                values = [int(10**p * forward(x * g.step, p, False, False, False))
                          for x in range(g.high + 1)]
                scenarios.append((y, values, supports(values, n)))
            for row in inputs.T:
                label, sd = row[g.measure].split()
                m, d = F(label), F(sd)
                closest = round(m * n / g.step)
                gap = abs(closest * g.step / n - m)
                a, b = sum_bounds(g, n, m, 'nearest')
                hits = []
                for y, values, reach in scenarios:
                    lo, hi = sum_bounds(y, n, m, 'nearest')
                    sums = [s for s in range(lo, hi+1) if (reach[n][0] >> s) & 1]
                    hits.append(int(bool(sums)))
                    for s in sums:
                        qlo, qhi = square_bounds(y, n, n-1, d, 'nearest', s)
                        v = subset(n, s, qlo, qhi, values, reach)
                        if v:
                            verify(v, y, n, n-1, m, d, 'nearest')
                            assert all(x in values for x in v)
                            hits.append(1)
                            break
                    else:
                        hits.append(0)
                assert not hits[0] or gap <= F(55, 1000)
                yield [n, g.measure, g.high, row['code'], row['condition'], label, sd,
                       closest, f'{float(gap):.8f}', int(a<=b), *hits]


def bkb_control(known):
    """Direct enumeration over a safe interval using no branch-and-bound."""
    m, d = map(F, inputs.T[4]['BKBSIN'].split())
    assert m == F(233,10) and d == F(8,10)
    for n in (11, 12):
        # An individual lies within sqrt(n-1) times sample SD of the mean.
        # Hence ticks between 41 and 52 inclusive cover all relevant scores.
        assert (F('23.25') - 20)**2 > (n-1)*F('.85')**2
        assert (F('26.5') - F('23.35'))**2 > (n-1)*F('.85')**2
        raw = []
        for v in combinations_with_replacement(range(41, 53), n):
            s = sum(v)
            if 465*n <= 10*s < 467*n:
                u = n * sum(x*x for x in v) - s*s
                if 225*n*(n-1) <= 100*u < 289*n*(n-1):
                    raw.append(v)
        for g in RELEASE + OTHER:
            if g.measure == 'BKBSIN':
                allowed = [v for v in raw if g.low is None or g.low <= v[0] <= v[-1] <= g.high]
                assert len(allowed) == known[n, g.label]
                ties = [max(Counter(v).values()) for v in allowed]
                yield [n, g.label, len(ties), min(ties, default=''), max(ties, default=''),
                       sum(k>=10 for k in ties)]


def test(crosscheck, bkb):
    """Check inverse displays, small synthetic failures and exhaustive ratings."""
    controls = []
    cases = 0
    for mode in MODES:
        for root in (True, False):
            for i in range(0 if root else -2, 3):
                target = F(i,10)
                a, b, left, right = window(target, mode, root)
                for j in range(-101, 102):
                    z = target + F(j,1000)
                    if root and z < 0:
                        continue
                    actual = shown(z*z if root else z, target, mode, root)
                    assert actual == ((a<z or (a==z and left)) and (z<b or (z==b and right)))
                    cases += 1
    controls.append(('inverse_vs_forward_including_negative_zero_and_ties', cases, 0))
    g = Grid('toy', 'test', F(1), 0, 4)
    altered = [('1.9', '0.8', 'no_mean'), ('2.0', '0.1', 'no_square'),
               ('2.0', '0.6', 'parity'), ('2.0', '2.4', 'bounds'),
               ('2.0', '2.0', 'no_multiset'), ('2.0', '0.8', 'unique'),
               ('2.0', '1.4', 'multiple')]
    for mean, sd, expected in altered:
        m, d = F(mean), F(sd)
        result = solve(g, 4, 3, m, d, 'nearest')[0]
        assert result[-1] == expected
        combos = [moments(v, g, 3) for v in combinations_with_replacement(range(5), 4)]
        a = sum(shown(z,m,'nearest') and shown(t,d,'nearest',True) for z,t in combos)
        assert min(2, a) == result[5]
        assert result[4] == any(shown(t,d,'nearest',True) for _,t in combos)
        controls.append((f'toy_{mean}_{sd}_{expected}', 1, 0))
    for n in (11, 12):
        hist = defaultdict(Counter)
        for v in combinations_with_replacement(range(11), n):
            hist[sum(v)][sum(x*x for x in v)] += 1
        cases = 0
        for (size, df, m, d, mode), count in crosscheck.items():
            if size == n:
                tot = 0
                for s, freq in hist.items():
                    if shown(F(s,n), m, mode):
                        tot += sum(c for q,c in freq.items()
                                   if shown(F(n*q-s*s,n*df), d, mode, True))
                assert count == tot
                cases += 1
        controls.append((f'ratings_all_histograms_n{n}', cases, 0))
    assert len(bkb)==6
    controls.append(('BKB_full_blur_histograms', len(bkb), 0))
    return controls


def run(data, out):
    records, repairs, summaries = [], [], defaultdict(Counter)
    crosscheck, bkb_counts = {}, {}
    for n in (11, 12):
        for g in RELEASE + OTHER:
            for row in inputs.T:
                c = int(row['code'])
                labels = row[g.measure].split()
                m, d = map(F, labels)
                if g.label == 'released':
                    original = ticks_from_csv(data, g, c, n)
                for df in (n-1, n):
                    if g.label == 'released':
                        mu, variance = moments(original, g, df)
                    divisor = 'sample' if df == n-1 else 'population'
                    for mode in MODES:
                        focus = (g.measure=='BKBSIN' and c==5 and df==n-1 and mode=='nearest')
                        value, examples = solve(g, n, df, m, d, mode, full=focus)
                        if focus:
                            bkb_counts[n, g.label] = value[5]
                        totals, pairs, parity, bounded, alone, solutions, exact, status = value
                        mean_ok = sd_ok = both = ''
                        if g.label == 'released':
                            mean_ok = int(shown(mu, m, mode))
                            sd_ok = int(shown(variance, d, mode, True))
                            both = mean_ok * sd_ok
                            assert not mean_ok or totals
                            assert not sd_ok or alone
                            assert not both or solutions
                            if both and solutions == 1:
                                assert original == examples[0]
                        prefix = [n, g.measure, g.label, c, row['condition']]
                        records.append([*prefix, g.step, g.low, g.high, *labels, divisor,
                                        mode, *value, mean_ok, sd_ok, both])
                        if g.measure in ['SOUNDQUALITY', 'DIFFICULTY']:
                            crosscheck[n, df, m, d, mode] = solutions
                        counters = dict(cells=1, mean=int(totals > 0), sd=alone,
                                        square=int(pairs>0), parity=int(parity>0),
                                        bounded=int(bounded>0), feasible=int(solutions>0),
                                        unique=int(solutions==1), multiple=int(solutions>=2))
                        if g.label == 'released':
                            counters.update(csv_mean=mean_ok, csv_sd=sd_ok, csv_both=both)
                            summaries[n, 'ALL', g.label, divisor, mode].update(counters)
                        summaries[n, g.measure, g.label, divisor, mode].update(counters)
                        if mode == 'nearest' and df == n-1:
                            tried, steps, v = transfer_search(g, n, df, m, d)
                            assert not v or examples
                            dist = (sum(abs(x-y) for x, y in zip(*examples))
                                    if len(examples) == 2 else '')
                            assert dist == '' or dist > 0
                            repairs.append([*prefix, *labels, tried, steps, int(bool(v)),
                                            sum(v) if v else '', sum(y*y for y in v) if v else '',
                                            status, solutions, exact, dist])
    bkb = list(bkb_control(bkb_counts))
    controls = test(crosscheck, bkb)
    write(out / 'grid_bkb.csv', 'n grid multisets min_mode_count max_mode_count '
          'multisets_with_10_or_more_tied', bkb)
    write(out / 'grid_trials.csv', 'n measure trials code condition printed_mean printed_sd '
          'nearest_correct_total abs_gap_pp mean_exact_scores mean_0.01 joint_0.01 '
          'mean_0.1 joint_0.1 mean_1 joint_1', trial_sensitivity())
    assert len(records) == 2 * (len(RELEASE)+len(OTHER)) * 6 * 2 * len(MODES)
    write(out / 'grid.csv', 'n measure grid code condition tick min_ticks max_ticks mean sd '
          'divisor rule sums square_pairs parity_pairs bounded_pairs sd_possible multisets '
          'count_exact joint csv_mean csv_sd csv_both', records)
    fields = 'cells mean sd square parity bounded feasible unique multiple csv_mean csv_sd csv_both'
    write(out / 'grid_summary.csv', 'n measure grid divisor rule ' + fields,
          ([*k, *(v.get(key, '') for key in fields.split())] for k,v in summaries.items()))
    write(out / 'sprite.csv', 'n measure grid code condition mean sd sums_tried moves '
          'found synthetic_sum_ticks synthetic_sum_squares_ticks joint multisets '
          'count_exact witness_L1_ticks', repairs)
    write(out / 'grid_controls.csv', 'check cases mismatches', controls)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python -B integrity/grid.py SCORES.csv OUTDIR')
    os.environ['BERG_CSV'] = sys.argv[1]
    output = Path(sys.argv[2])
    output.mkdir(parents=True, exist_ok=True)
    run(inputs.load(), output)
