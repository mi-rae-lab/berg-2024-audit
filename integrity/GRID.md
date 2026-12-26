# What Table III can tell us about the scores

**All 42 mean and SD pairs are possible at the precision of the released scores.** With 11 listeners and direct rounding, 41 pairs admit at least two different score distributions. Only difficulty under full blurring has a unique distribution on the assumed integer scale. In contrast, five of twelve phoneme pairs fail when each percentage must come from exactly the trial count in the methods. The difference comes from the scoring assumptions. [Summary](results/grid_summary.csv) · [Cell tests](results/grid.csv) · [Measurement rules](MEASUREMENT.md)

We use [Table III](../data/table3.csv) and the exclusion at the start of [Berg et al., §III](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/). The main calculation uses 11 observations per cell, an unweighted mean, sample SD and rounding to the nearest tenth with ties away from zero. A distribution here is an **unordered** collection of scores. Permutations of the same scores count once. Even a unique distribution leaves the assignments to listeners and their changes across programs unresolved.

## Can a fixed number of trials produce these percentages?

Each trial contributes one binary result. If everyone completed exactly k scored trials, the mean must be 100S/(nk) for an integer total S of correct responses. The table counts cells for which the **same collection of scores** reproduces the printed mean and SD. Each row covers six conditions.

| Outcome and denominator | 11 listeners | Failed cells at 11 | 12 listeners |
|---|---:|---|---:|
| Vowels, stated 36 | 3/6 | Baseline, middle, IGES | 0/6 |
| Consonants, stated 60 | 4/6 | All blurred, IGES | 5/6 |
| Vowels, alternative 24 | 5/6 | Basal | 1/6 |
| Consonants, alternative 24 | 6/6 | None | 1/6 |

Each failure in this table already occurs at the mean. All the SDs are possible on their own. For baseline vowels, 11 × 36 gives 396 trials. The closest total to a mean of 71.6% is 284, or 71.7172%. Even the closest total misses by more than 0.05 percentage point. The 24-trial alternative comes from the [score pattern](MEASUREMENT.md) and is exploratory. Other denominators and scoring rules can produce similar increments.

Rounding an individual's percentage **before** averaging is a separate operation. [Exact checks on these rounded supports](results/grid_trials.csv) show that rounding each score to 0.01 percentage point leaves all five failures at the stated trial counts. At 0.1 point both consonant pairs become possible and all three vowel failures remain. At whole percentage points all twelve pairs become possible. The released percentages retain decimals, so whole-point rounding would require an additional processing step. Under 24 trials, rounding to 0.1 makes the basal vowel mean possible but the joint pair still fails. These are checks of possible inputs to the table. They cannot establish the actual number of trials or the scoring routine.

## Why the BKB-SIN upper limit matters

The paper describes SNR loss. The [reference scoring equations, §1.5](https://www.interacoustics.com/images/guides/bkb-sin/D-0140604-A%202024%2008%20Instructions%20for%20Use%20BKB-SIN.pdf#page=8) imply half-dB steps. For standard list pairs 1–8 the range is −5 to 26 dB for adult loss and −7.5 to 23.5 dB for the intermediate SNR-50. We test both readings of the **same printed numbers**. The study's list IDs, scoring sheets and software settings are unavailable.

For full blurring the published pair is 23.3 and 0.8 dB. On the adult loss scale there are [224 compatible distributions](results/grid_bkb.csv) at n = 11. The largest group of equal scores can contain 3 to 10 listeners. With 23.5 as the upper limit, **one distribution is possible and ten scores must tie at that limit**. The observed tie count then follows from the published pair and the scoring rule. At n = 12 the respective counts are 422 and zero. Counts of possible distributions carry no probability weights.

This can be checked by hand and with [Lean](../PROOFS.md). Under the 23.5 ceiling let each deficit be twice the difference between the ceiling and a score, in half-dB ticks. Write R for the sum of deficits and H for their sum of squares. The SD requires H − R²/n to lie in the half-open interval from 4(n−1) × 0.75² up to 4(n−1) × 0.85².

- At n = 11 the mean permits R = 4 or 5. The required interval is [22.5, 28.9). With R = 4, H is at most 16. With R = 5, splitting the deficit across at least two scores limits H to 17. Only a single nonzero deficit works, since 25 − 25/11 lies in the interval.
- At n = 12 the mean permits R from 4 through 6. The interval is [24.75, 31.79). Even a concentrated deficit of 5 falls short. At R = 6, splitting gives at most 26 − 36/12 = 23, and concentrating gives 36 − 36/12 = 33. Neither works.

## Does the actual score file reproduce the table?

A feasible distribution is only an existence result. We also apply the same rules to the [external scores](../SOURCES.md). Each entry counts matching cells out of 42. [All settings](results/grid_summary.csv) · [Unrounded statistics](../results/table3.csv)

| Listeners | SD divisor | Display rule | Means | SDs | Both |
|---:|---|---|---:|---:|---:|
| 11 | n−1 | Nearest | 42 | 40 | 40 |
| 11 | n−1 | Nearest, ties to even | 42 | 40 | 40 |
| 11 | n−1 | Truncate toward zero | 19 | 18 | 9 |
| 11 | n−1 | Round SDs twice | 42 | 40 | 40 |
| 11 | n−1 | Round means and SDs twice | 39 | 40 | 37 |
| 11 | n | Nearest | 42 | 4 | 4 |
| 12 | n−1 | Nearest | 5 | 11 | 2 |
| 12 | n−1 | Nearest, ties to even | 6 | 11 | 3 |

Double rounding to hundredths then tenths, with exact halfway cases rounded away from zero, can explain the two EasyQSMD discrepancies **in isolation**. The apical and IGES SDs go from 5.64819 and 4.54541 through 5.65 and 4.55 to 5.7 and 4.6. The identical operation changes apical vowel SD 21.04689 to 21.1 and baseline consonant SD 18.44679 to 18.5. Table III reports 21.0 and 18.4. No uniform rule tested reproduces all 84 numbers. The earlier 17 matches for 12 listeners allowed either direction at exact half-tenths. Choosing away from zero gives 16, while ties to even gives 17.

## What the algorithm proves

[Code](grid.py) · [Controls](results/grid_controls.csv) · [Constructive search](results/sprite.csv)

The methods draw on [Brown and Heathers' GRIM](https://doi.org/10.1177/1948550616673876), [Anaya's GRIMMER preprint](https://doi.org/10.7287/peerj.preprints.2400v1) and [Heathers et al.'s SPRITE preprint](https://doi.org/10.7287/peerj.preprints.26968v1). The implementations here use exact integer constraints and a separate deterministic version of the [iterative reconstruction idea](https://sites.google.com/view/jamesheathers/sprite). We did not run those authors' software.

**Applicability.** Each score must be an integer number of ticks of size h, on a specified support. The released-file scenarios use 1 dB for SRT, 0.5 dB for BKB-SIN, 0.01 percentage point for phonemes, 0.01 dB for EasyQSMD, and integers from 0 through 10 for raw ratings. Percentages are bounded by 0 and 100. No further limits are imposed on dB readings in that scenario. Alternative scenarios add the BKB-SIN bounds above, half-dB SRT steps from averaging four even levels, and fixed phoneme denominators. These are necessary arithmetic constraints under those models. A fitted EasyQSMD threshold has no known intrinsic 0.01 dB step. Finer grids and low display precision leave little power to detect inconsistency. Missing scores, unequal denominators, weighting, transformed ratings, fitted model summaries or different rounding can change the answer.

**Exact checks.** Let S and Q be the sum and sum of squares of integer ticks. The mean is hS/n and the variance is h²(nQ−S²)/(nf), with f equal to n−1 or n. The code inverts each decimal display interval, preserving the open or closed endpoints. It counts every possible integer S for GRIM, then every candidate (S,Q) pair by squaring the nonnegative SD interval. Parity requires Q and S to have the same remainder modulo two. The smallest Q at fixed sum distributes the ticks as evenly as possible. The largest pushes all except at most one observation to the endpoints. Both bounds follow by transferring one tick between two scores. Even without explicit endpoints, Cauchy–Schwarz implies (nx−S)² ≤ (n−1)(nQ−S²) for each tick value x, giving a finite search.

The solver tries scores in sorted order, subtracts each score and its square, and reapplies the bounds to the remaining scores. No branch that could supply a solution is removed. For SD alone, it ignores the reported mean and checks all allowed sums as necessary. On unbounded grids one sum per remainder modulo n suffices because a common translation preserves the SD. For pre-rounded percentages a bit set tracks attainable sums for every suffix of the discrete support and remaining sample size. The search checks squares on this possibly uneven support.

**Iterative reconstruction.** For each candidate sum, start with the most even scores. Move t ticks from a lower score a to a higher score b. This preserves the sum and increases Q by 2t(b−a+t). Choose the largest attainable increase within the bounds and SD limit, trying another sum if the search stalls. Independently check every successful vector by forward rounding from its exact mean and variance. The search found all 78 feasible scenarios at n = 11 and all 66 at n = 12 out of 84 each, including alternative grids, for direct nearest rounding and sample SD. Only exhaustive search supports a negative conclusion. Candidate vectors stay in memory.

**Reading the files.** In [grid.csv](results/grid.csv), `sums`, `square_pairs`, `parity_pairs` and `bounded_pairs` are successive candidate counts. `sd_possible` ignores the mean. `joint` identifies the first failed constraint or reports a unique or multiple solution. A zero in `count_exact` means the search stopped at two distinct distributions. Ratings and the focused full-blur BKB-SIN comparison have complete counts, cross-checked by direct enumeration. In [sprite.csv](results/sprite.csv), the synthetic moments are from the transfer search and `witness_L1_ticks` sums the absolute differences of the first two sorted vectors from the exact search. The [controls](results/grid_controls.csv) also check signed rounding boundaries and toy data on integers 0 through 4, including a pair passing parity and bounds yet having no solution.

The `inclusive` rule accepts either halfway direction. The `even` and `double_even` rules use ties to even at each step. The `double` and `sd_double` rules use ties away from zero, the latter rounding only SDs twice. Blank CSV-match fields indicate hypothetical grids. From the repository root run `python -B integrity/grid.py SCORES.csv OUTDIR` with the external file and a destination directory.
