"""Berg score diagnostics. Run from the project root with scores.csv and output directory."""
import argparse
import csv
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.special import betaincinv, expit, ndtr, ndtri, roots_legendre
from scipy.stats import betabinom, binom

HASH = '12e5319b4c31b07854dcf3688103b7fcffd8bac5cf0a1234049d2900f2adff3e'
B, SEED = 20_000, 20241231
RHOS = (0, .3, .6, .9)
# Targets are observed or hypothetical landmarks, not all physical bounds.
LANDMARK = dict(SRT=24, VOWELS=0, CONS=0, BKBSIN=23.5, QSMD=22, SOUNDQUALITY=0, DIFFICULTY=10)
MODELS = dict(SRT=['half_dB', 'whole_dB', 'mixed_cap24'],
              VOWELS=['normal24', 'count24', 'count36'],
              CONS=['normal24', 'count24', 'count60'],
              BKBSIN=['normal23.5', 'normal26', 'keywords23.5', 'keywords26'],
              QSMD=['hundredth', 'code22_23'],
              SOUNDQUALITY=['ordinal'], DIFFICULTY=['ordinal'])
METRICS = ['between_ties', 'between_ties_other', 'max_multiplicity', 'within_ties',
           'listener_fraction', 'blur_landmark']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_panel(path):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == HASH, 'Unexpected score file')
    with path.open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    keys = {(int(r['PARTICIPANT']), int(r['CONDITION'])): r for r in rows}
    require(len(rows) == len(keys) == 72, 'Unexpected panel dimensions')
    return {m: np.array([[float(keys[i, j][m]) for j in range(1, 7)]
                         for i in range(1, 13)]) for m in MODELS}


def write(path, fields, rows):
    def fmt(x):
        return f'{x:.11g}' if isinstance(x, (float, np.floating)) else x
    with path.open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields)
        for row in rows:
            require(len(row) == len(fields), 'Column count')
            w.writerow(map(fmt, row))


def moments(x, p):
    mu = np.sum(x*p)
    return mu, np.sqrt(np.sum(p * (x-mu)**2))


def normal_margin(name, mean, sd):
    """Fit pre-rounding parameters so the discretized law has the target moments."""
    def law(x, loc, scale):
        cuts = ((x[1:] + x[:-1])/2 - loc) / scale
        return np.diff(ndtr(cuts), prepend=0, append=1)

    def pmf(a):
        m, s = a[0], np.exp(a[1])
        if name == 'mixed_cap24':
            x = np.arange(-200., 25.)
            p = .15 * law(x, m, s)
            p[::2] += .85 * law(x[::2], m, s)
        elif name == 'code22_23':
            x = np.r_[np.arange(2201)/100, 23.]
            p = np.r_[law(x[:-1], m, s), 0.]
            p[-2:] = p[-2] * np.array([.9, .1])
        else:
            x = dict(half_dB=np.arange(-400, 401)/2, whole_dB=np.arange(-200., 201.),
                     ordinal=np.arange(11.), normal24=np.arange(25)*100/24,
                     hundredth=np.arange(10001)/100,
                     **{'normal26': np.arange(-10, 53)/2,
                        'normal23.5': np.arange(-15, 48)/2})[name]
            p = law(x, m, s)
        return x, p

    def residual(a):
        return (np.asarray(moments(*pmf(a))) - [mean, sd]) / sd
    fit = least_squares(residual, [mean, np.log(sd)], gtol=1.e-13, ftol=1.e-13, xtol=1.e-13)
    require(np.max(np.abs(fit.fun)) < 1.e-7, 'Moment calibration failed')
    loc, scale = fit.x[0], np.exp(fit.x[1])
    x, p = pmf(fit.x)
    if name in ('half_dB', 'whole_dB', 'mixed_cap24'):
        require((loc + 200)/scale > 8, 'Lower numerical cutoff')
    if name in ('half_dB', 'whole_dB', 'hundredth'):
        require((x[-1]-loc)/scale > 8, 'Upper numerical cutoff')
    return x, p, loc, scale, ''


def count_margin(name, mean, sd):
    """Fit a binomial or beta-binomial on the score's count scale."""
    if name.startswith('count'):
        trials = int(name[5:])
        offset, step = 0., 100/trials
    else:
        trials = 62
        offset, step = float(name[8:]), -.5
    prob = (mean - offset) / (step*trials)
    base = trials*prob*(1-prob)
    icc = max(0., (sd**2 / (step**2*base) - 1)/(trials-1))
    require(0. < prob < 1. and icc < 1., 'Invalid count parameters')
    k = np.arange(trials + 1)
    x = offset + step*k
    if icc == 0:
        p = binom.pmf(k, trials, prob)
    else:
        t = 1/icc - 1
        p = betabinom.pmf(k, trials, t*prob, t*(1-prob))
    order = np.argsort(x)
    return x[order], p[order], prob, icc, int(sd**2 < step**2*base)


def margin(name, mean, sd):
    if name.startswith(('count', 'keywords')):
        raw = count_margin(name, mean, sd)
    else:
        raw = normal_margin(name, mean, sd)
    x, p, a, b, flag = raw
    require(abs(p.sum()-1.) < 1.e-8 and min(p) >= 0, 'Invalid probability mass')
    x100 = np.rint(x * 100).astype(np.int32)
    p = p/p.sum()
    # Filter numerically negligible Gaussian tails before inverse-CDF sampling.
    keep = p > 1.e-15
    require(p[~keep].sum() < 1.e-11, 'Excess tail truncation')
    mass = p[keep]/p[keep].sum()
    cuts = ndtri(np.minimum(1., np.cumsum(mass)[:-1]))
    return x100, p, a, b, flag, x100[keep], cuts


def ties(x):
    """Count tied pairs and largest multiplicity over groups in a batch."""
    s = np.sort(x, axis=2)
    total = np.zeros(s.shape[:2], dtype=np.int32)
    run = np.zeros_like(total)
    longest = np.zeros_like(total)
    for j in range(1, s.shape[2]):
        run = (run + 1) * (s[:, :, j] == s[:, :, j-1])
        total += run
        longest = np.maximum(longest, run)
    return total.sum(axis=1), longest.max(axis=1) + 1


def features(x, target, sd):
    between, largest = ties(x.transpose(0, 2, 1))
    within, _ = ties(x)
    hits = (x == target).sum(axis=1)
    other = between - ((hits * (hits-1))//2).sum(axis=1)
    z = (x - x.mean(axis=1, keepdims=True)) / sd
    num = (z.sum(axis=2)**2).sum(axis=1)
    den = x.shape[2] * (z**2).sum(axis=(1, 2))
    require(np.all(den > 0), 'All six conditions constant')
    return (between, other, largest, within, num/den, hits[:, 4])


def agreement_control():
    """Compare vectorized features to direct pair enumeration on artificial inputs."""
    x = np.array([[1, 2, 1, 4, 2, 2], [1, 2, 3, 4, 1, 6], [1, 2, 1, 3, 2, 2]])
    target = 2
    for mutate in (False, True):
        if mutate:
            x[1, :] = x[0, :]
        got = [a[0] for a in features(x[None], target, np.ones(6))]
        pairs = [a for col in x.T for i, a in enumerate(col) for b in col[:i] if a == b]
        rowpairs = [a for row in x for i, a in enumerate(row) for b in row[:i] if a == b]
        counts = max(list(col).count(a) for col in x.T for a in col)
        expected = [len(pairs), len(pairs)-pairs.count(target), counts, len(rowpairs),
                    x.mean(axis=1).var()/x.var(axis=0).mean(), sum(x[:, 4] == target)]
        require(np.allclose(got, expected), 'Tied-pair or concordance control')
        if mutate:
            require(got[0] > original, 'Artificial row copy not detected')
        original = got[0]


def weights(m, n, total, concentration):
    """Unnormalized exact integer weights for a single deficit count."""
    if concentration == 'homogeneous':
        return [math.comb(m, k) for k in range(m+1)]
    den = n*m
    a = concentration*total
    b = concentration*(den-total)
    def rising(u, k):
        return math.prod(u+i*den for i in range(k))
    w = [math.comb(m, k)*rising(a, k)*rising(b, m-k) for k in range(m+1)]
    g = math.gcd(*w)
    return [v//g for v in w]


def coefficient(w, n, total):
    """Coefficient of z^total in (sum_k w_k z^k)^n."""
    if total < 0 or n*(len(w)-1) < total:
        return 0
    p = [1]
    for _ in range(n):
        q = [0]*(min(total+1, len(p) + len(w)-1))
        for i, val in enumerate(p):
            for j in range(min(len(q)-i, len(w))):
                q[i+j] += val*w[j]
        p = q
    return p[total]


def conditional(w, n, total, k0, threshold):
    """Given the total, count high multiplicity at k0 and at any single value."""
    require(threshold > n/2, 'Events can overlap')
    den = coefficient(w, n, total)
    any_count = target_count = 0
    for k in range(min(len(w), total//threshold + 1)):
        rest = w.copy()
        rest[k] = 0
        count = sum(math.comb(n, j)*w[k]**j*coefficient(rest, n-j, total-j*k)
                    for j in range(threshold, n+1))
        if k == k0:
            target_count = count
        any_count += count
    require(0 <= target_count <= any_count <= den, 'Coefficient error')
    return target_count, any_count, den


def fixed_total(n, measure, blur):
    target = LANDMARK[measure]
    r = int(sum(blur == target))
    scales = [('rating', 10, 10, 1)] if measure == 'DIFFICULTY' else [
        (name, m, top, .5) for name, top in [('SNR50', 23.5), ('loss', 26.)] for m in (62, 50)]
    for scale, m, top, step in scales:
        deficits = (top - blur)/step
        require(np.all(deficits == deficits.astype(int)) and np.all((0 <= deficits) &
                (deficits <= m)), 'Count support error')
        total = int(deficits.sum())
        k0 = int((top - target)/step)
        for concentration in ('homogeneous', 100, 10, 1):
            w = weights(m, n, total, concentration)
            hits, any_hits, den = conditional(w, n, total, k0, r)
            if concentration == 'homogeneous':
                require(den == math.comb(n*m, total), 'Vandermonde check')
                if k0 == 0 and r == n-1:
                    require(hits == n*math.comb(m, total), 'One-listener formula')
            yield [n, measure, scale, m, top, target, k0, total, r, concentration,
                   hits/den, any_hits/den]


def keyword_pmf(opportunities, logistic_scale, person_sd, shared, goal, order):
    """Two lists, logistic item performance and a shared Gaussian listener threshold."""
    sizes = [4] + [3] * ((opportunities//2 - 4)//3)
    levels = 21. - 3*np.arange(len(sizes))
    nodes, weights = roots_legendre(order)
    nodes *= 11.
    weights = 11.*weights*np.exp(-nodes**2/2)/np.sqrt(2*np.pi)
    def probs(threshold):
        return expit((levels - person_sd*nodes[:, None] - threshold)/logistic_scale)
    def residual(threshold):
        return np.sum(2*weights[:, None]*probs(threshold)*sizes) - goal
    threshold = brentq(residual, -100, 100)
    answer = np.ones((order, 1))
    for m, p in zip(sizes, probs(threshold).T):
        factors = [(1-shared)*math.comb(m, j)*p**j*(1-p)**(m-j) for j in range(m+1)]
        factors[0] += shared * (1-p)
        factors[-1] += shared * p
        for _ in range(2):  # one sentence per SNR in each list
            nxt = np.zeros((order, answer.shape[1]+m))
            for j, q in enumerate(factors):
                nxt[:, j:j+answer.shape[1]] += q[:, None]*answer
            answer = nxt
    pmf = np.sum(weights[:, None]*answer, axis=0)
    mean, sd = moments(np.arange(opportunities+1), pmf)
    require(abs(pmf.sum()-1.) < 1.e-10 and abs(mean - goal) < 1.e-9, 'Keyword moments')
    return threshold, pmf, sd/2


def bkb_sensitivity(panel):
    # Only the mean of the fully blurred condition is fitted, independently at each setting.
    for n in (11, 12):
        y = panel['BKBSIN'][:n, 4]
        r = int(sum(y == 23.5))
        for scale, top in [('SNR50', 23.5), ('loss', 26.)]:
            k = int(2*(top - 23.5))
            total = int(2*(top - y).sum())
            for m in (62, 50):
                for s in (1., 3.):
                    for person_sd in (0., 1.6, 3.2):
                        for shared in (0., .5):
                            args = (m, s, person_sd, shared, total/n)
                            _, coarse, _ = keyword_pmf(*args, 256)
                            loc, p, sd = keyword_pmf(*args, 512)
                            require(np.max(abs(p-coarse)) < 1.e-9, 'Quadrature convergence')
                            hits, any_hits, den = conditional(p.tolist(), n, total, k, r)
                            yield [n, scale, m, s, person_sd, shared, loc, sd, r, p[k],
                                   binom.sf(r-1, n, p[k]), hits/den, any_hits/den]


def simulation(panel):
    marks, fits, exact = [], [], []
    for n in (11, 12):
        for i, (measure, models) in enumerate(MODELS.items()):
            original = panel[measure][:n]
            if measure in ('BKBSIN', 'DIFFICULTY'):
                exact.extend(fixed_total(n, measure, original[:, 4]))
            x = np.rint(100*original).astype(np.int32)
            require(np.max(abs(x-100*original)) < 1.e-8, 'More than two decimals')
            target = int(100*LANDMARK[measure])
            sd = original.std(axis=0, ddof=1)
            obs = [a[0] for a in features(x[None], target, sd)]
            rng = np.random.default_rng([SEED, n, i])
            person = rng.standard_normal((B, n, 1))
            errors = rng.standard_normal((B, n, 6))
            for name in models:
                margins = []
                for j, col in enumerate(original.T):
                    result = margin(name, col.mean(), sd[j])
                    levels, p, a, b, flag, codes, cuts = result
                    margins.append((codes, cuts))
                    hit_prob = p[levels == target].sum()
                    f_mean, f_sd = moments(levels/100, p)
                    off_grid = sum(~np.isin(x[:, j], levels))
                    fits.append([n, measure, name, j+1, col.mean(), sd[j], f_mean, f_sd,
                                 a, b, flag, off_grid, target/100, int(sum(x[:, j] == target)),
                                 hit_prob, math.comb(n, 2)*sum(p*p)])
                    if j == 4:
                        analytic = binom.sf(obs[5]-1, n, hit_prob)
                for rho in RHOS:
                    z = math.sqrt(rho)*person + math.sqrt(1-rho)*errors
                    y = np.empty(z.shape, dtype=np.int32)
                    for j, (codes, cuts) in enumerate(margins):
                        y[:, :, j] = codes[np.searchsorted(cuts, z[:, :, j])]
                    simulated = features(y, target, sd)
                    for j, (key, observed, draws) in enumerate(zip(METRICS, obs, simulated)):
                        quantiles = np.quantile(draws, [.025, .5, .975], method='inverted_cdf')
                        lo, hi = int(np.sum(draws <= observed)), int(np.sum(draws >= observed))
                        if key == 'blur_landmark':
                            require(abs(hi/B - analytic) <= 7*math.sqrt(analytic*(1-analytic)/B) +
                                    8/B, 'Marginal binomial check')
                        marks.append([n, measure, name, rho, key, observed, B, *quantiles,
                                      analytic if key == 'blur_landmark' else '', lo, hi])
    return marks, fits, exact


def intervals(rows):
    """Clopper-Pearson intervals for both tails, pointwise and simultaneous."""
    total = 2*len(rows)
    hits = np.array([row[-2:] for row in rows])
    bands = []
    for a in (.05, .05/total):
        lower = np.zeros(hits.shape)
        upper = np.ones(hits.shape)
        k = hits[hits > 0]
        lower[hits > 0] = betaincinv(k, B+1-k, a/2)
        k = hits[hits < B]
        upper[hits < B] = betaincinv(k+1, B-k, 1-a/2)
        bands.extend([lower, upper])
    for i, row in enumerate(rows):
        record = list(row)
        for j in (0, 1):
            record.extend([hits[i, j]/B, *(band[i, j] for band in bands)])
        yield record


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('scores', type=Path)
    ap.add_argument('outdir', type=Path)
    args = ap.parse_args()
    panel = read_panel(args.scores)
    agreement_control()
    marks, fits, exact = simulation(panel)
    args.outdir.mkdir(parents=True, exist_ok=True)
    fields = 'n measure model rho metric observed draws q025 median q975 analytic_ge hits_le hits_ge'.split()
    fields += [tail + suffix for tail in ('le', 'ge')
               for suffix in ('', '_lo95', '_hi95', '_lo95_all', '_hi95_all')]
    write(args.outdir/'generative.csv', fields, intervals(marks))
    write(args.outdir/'calibration.csv', ('n measure model condition observed_mean observed_sd '
          'fitted_mean fitted_sd parameter1 parameter2 binomial_floor off_support landmark '
          'n_landmark model_landmark_probability expected_tied_pairs').split(), fits)
    write(args.outdir/'ceiling.csv', ('n measure scale opportunities upper landmark landmark_deficit '
          'total_deficit observed_multiplicity concentration conditional_ge_landmark '
          'conditional_ge_any').split(), exact)
    sensitivity = list(bkb_sensitivity(panel))
    write(args.outdir/'bkb_sensitivity.csv', ('n scale opportunities logistic_scale listener_sd '
          'shared_probability fitted_location fitted_sd observed_multiplicity '
          'model_landmark_probability marginal_ge_landmark conditional_ge_landmark '
          'conditional_ge_any').split(), sensitivity)
    print(f'PASS {len(marks)} diagnostics, {len(fits)} margins, {len(exact)} conditional checks, {len(sensitivity)} BKB sensitivities')


if __name__ == '__main__':
    main()
