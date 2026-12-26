# Sensitivity to ordinary measurement and export rules

[Measurement specifications](MEASUREMENT.md) · [Reachability and staircase code](scoring.py) · [Rescoring code](impact.py) · [R checks](check.R)

## Identification percentages

The [denominator search](results/denominators.csv) checks 1 through 120 equally weighted binary trials. For each score x and denominator k use the smallest exact absolute gap to 100j/k for integer j. The four tolerances are 0.005, 0.05, half the last written place, and 0.5 percentage point, inclusive. Missing trailing zeros are ambiguous. “As written” allows more error for apparent integers, unlike the uniform tolerances. These are deterministic comparisons, without a statistical test over the denominators.

| Task and denominator | ±0.005 | ±0.05 | As written | ±0.5 |
|---|---:|---:|---:|---:|
| Vowels, 36 | 31 | 32 | 32 | 32 |
| Vowels, 24 | 61 | 63 | 62 | 65 |
| Consonants, 60 | 34 | 35 | 35 | 35 |
| Consonants, 24 | 63 | 66 | 65 | 66 |

Counts are out of 66. The earlier 63 and 66 for 24 trials use ±0.05. Treating every score as rounded to hundredths explains fewer. The [separate aggregate test](GRID.md) asks whether **any** set of scores could produce the table, including cases where the individual scores were rounded before summarization. Passing that test cannot validate the posted scores. Intermediate rounding to whole percentages permits the printed means and SDs for the stated trial counts at n = 11. The many noninteger entries show that a uniformly whole-percent export would differ from this file.

## What can a fitted threshold look like?

At 12 trials per depth, there are 13⁵ = 371,293 possible vectors of five correct counts. The [threshold test](results/qsmd.csv) examines two implementations at 70% correct. These are alternatives to an unspecified regression, unweighted linear regression on the five proportions and a grouped binomial logistic regression with intercept and slope. Neither fit imposes a guessing floor, lapse rate or upper threshold. Consider only positive, finite slopes and allow extrapolation.

For depth vector d = (10,11,13,14,16) and counts c, let S = Σc and T = Σdc. In both models a positive slope requires 5T > 64S. Linear inversion gives a crossing at 12.8 + (42−S) Σ(d−12.8)² / (5T−64S). The logistic score equations set the sums of predicted correct counts and their depth-weighted sum to S and T. At fixed S, the largest T fills the highest depths first. This boundary gives complete or quasi separation for a positive slope and is excluded from finite logistic fits. The search groups cases by sufficient statistics. The independently written R check enumerates all count vectors, then fits the distinct pairs with the standard linear and binomial functions.

| Increasing fit | Admissible vectors | Distinct (S,T) | Within ±0.005 dB | Within ±0.05 dB | As written |
|---|---:|---:|---:|---:|---:|
| Linear | 184,855 | 2,170 | 41/66 | 64/66 | 61/66 |
| Logistic | 184,796 | 2,111 | 39/66 | 66/66 | 61/66 |

As written uses half the last stored digit per number, including ±0.5 dB for integers. None of the 14 scores of 22 or 23 dB matches to ±0.005 dB in either model. All 66 estimates fall near *some* logistic crossing at the coarser fixed tolerance. This is a permissive comparison for a file containing hundredths. It does not establish the regression used, its fit quality, the probability of the required responses or whether intermediate output was rounded. The same file also shows [clustering of zero hundredths digits](PANEL.md) within listeners.

## SRT stopping and parity

All observed thresholds lie on the half-dB grid necessary for the mean of four even reversal levels. **65 of 66 are even integers**, including six 24s. The [staircase sensitivity](results/staircase.csv) illustrates how much the result depends on stopping and output conventions.

For each deposited SRT use that score as a provisional 75% point θ. Simulate 500 independent tracks per score per setting. Start at 24, use −2 for correct and +6 for incorrect, and set the probability of a correct response at x to 0.25 + 0.75 logistic((x−θ)/s + log 2). The scale s is 2 or 5 dB. Try an unbounded track and a cap of 24. A reversal is a change in requested direction, recorded at the level presented before the step, even when a requested step is blocked. The generator seed is 4711 + s + the cap indicator. The simulation limit of 300 trials is an audit choice.

| Stopping rule | Reached stop per 33,000 | With four reversals | Fractional among valid |
|---|---:|---:|---:|
| Four successive errors as described | 109–5,206 | 103–5,024 | 42.7–50.4% |
| Fourth reversal as a sensitivity | 33,000 | 33,000 | 18.1–26.5% |

The ranges span four settings at n = 11. The second rule is hypothetical. Terminating after a fourth reversal instead of four consecutive errors resolves the incomplete histories here, but averaging still generates half units. Rounding each average to a whole number with halfway ties to even gives 56.7–61.6% even values for the second rule. A two-dB export or a single last reversal yields only even numbers and misses the odd exceptions. The [mixed precision scenario](MODELS.md) allows both. Width, lapse, bounds, logging at a reversal, fallback and rounding remain unknown. The simulated θ values reuse the observations and the valid runs are selected. These frequencies illustrate possible behavior, without estimating the study's completion rate or an authenticity probability.

## Which findings move?

The [impact table](results/impact.csv) uses baseline B, all blurred A and IGES I. Orient each task so higher is better. Loss is B−A and benefit is I−B. This keeps both signs or reverses both signs together, preserving the correlations. Only these three programs enter the changed and omitted counts. Each mean uses its own complete pairs. Correlations require complete triples. Summaries with fewer than four cases are suppressed. All replacements are stress tests on copies. None is an asserted correction.

- Projecting to the nearest 24-trial fraction or the stated trial grid changes the average full-blur loss from 48.11 to 48.11 or 48.23 points for vowels and from 41.28 to 41.29 or 40.91 for consonants. The large losses survive these choices. The two original correlations of −.062 and −.319 remain within .02 of their starting values. The remaining SRT odd value at n = 11 lies outside these three conditions.
- Adding a uniform 2.5 dB leaves the BKB-SIN r at −.168. Recoding only 23.5 to a common value from 24 to 26 in half-dB steps moves r from −.131 to +.006. Removing the cluster leaves one complete triple. Neither operation supplies the published −.76.
- Constraining EasyQSMD to 10–16 dB reduces the mean full-blur difference from 2.60 to 0.90 dB and changes r from −.353 to +.011. Excluding the two highest codes leaves four complete triples. Excluding all extrapolations leaves none. Extrapolation is legitimate for some fitted curves. These transformations change the estimand or select the sample, so the contrast demonstrates sensitivity rather than a preferred estimate.

The primary [reanalysis](../README.md) continues to use the deposited scores unchanged.
