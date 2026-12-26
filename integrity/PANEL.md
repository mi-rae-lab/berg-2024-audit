# Repeated measurements, digits and dependence

[Protocol](PROTOCOL.md) · [Scoring evidence](MEASUREMENT.md) · [Python](panel.py) · [Independent R](check.R) · [Model comparisons](MODELS.md)

## What was compared

We treated the public file as a complete rectangular panel. Check all 72 participant–program keys, five fixed participant descriptors, 504 outcome fields and 144 derived fields. Each cell in the seven outcome columns is numeric, finite and exactly representable in hundredths. The two z columns use additional digits. The [column audit](results/precision.csv) and [standardization check](results/standardization.csv) support treating them as derivatives of quality and difficulty. Including them as distinct outcomes would count the ratings twice. The main panel follows the article's exclusion. The 12-listener panel tests sensitivity and covers every released row.

The [matching census](results/matches.csv) counts unordered pairs. A row has seven scores, a test profile six scores across programs and a full profile 42 scores. For a pair to match after removing offsets, the difference must be constant across the six programs, separately for each outcome. We also count pairs one or two positions short and record the maximum number equal. No rescaling or tolerance is applied to these exact comparisons.

| Search, all 12 listeners | Pairs | Identical | Most equal |
|---|---:|---:|---:|
| Any two rows | 2,556 | 0 | 5/7 |
| Two rows from one listener | 180 | 0 | 3/7 |
| Two listeners under the same program | 396 | 0 | 5/7 |
| Different listeners and different programs | 1,980 | 0 | 4/7 |
| Full profiles | 66 | 0 | 12/42 |
| Full profiles after removing offsets | 66 | 0 | 4/42 |

There were two row pairs with five equal outcomes, both within the same program. There were no exact six-score profile copies among the 462 listener pairs across seven tests, including after subtracting an offset. The largest same-program row agreement and largest full-profile agreement both fall within the central 95% of the endpoint shuffles below. Exact similarity can arise from shared ceilings or scales. Even a true copy with later changes could escape an exact match.

## Repeated changes and residuals

For each test, [changes.csv](results/changes.csv) considers all 15 unordered program contrasts in the same direction for each person. Count the number of equal nonzero differences between two listeners for the same contrast. Separate two zero changes, which can arise at a bound. At n = 11 each test has 825 comparison opportunities. The counts of equal nonzero changes range from 2 for EasyQSMD to 110 for quality. Neither sample contains a six-position arithmetic progression, including flat sequences, in any outcome. This last check concerns a file pattern only. The labels encode treatments and cannot reconstruct time.

For outcome x, use the additive projection on listener and program. Multiply the residual in hundredths by 6n to compare it exactly using integers.

    Rᵢⱼ = 6n xᵢⱼ − n Σⱼ xᵢⱼ − 6 Σᵢ xᵢⱼ + Σᵢⱼ xᵢⱼ

Count equal residuals for pairs of people in each program. This also tests ties between person-centered values, since the remaining program constant is common. None of the equal-change, equal-residual or repeated-score counts passes the Holm screen below. For example, five consonant residual ties at n = 11 give unadjusted p = .0065 and adjusted p = .4355. These are counts with dependent pairs. The shuffles operate on panels.

## Digits and a targeted follow-up

The [histogram](results/digits.csv) takes the final digit of the absolute value at fixed precision. We use units for the ratings and SRT, tenths for BKB-SIN and hundredths for both identification tasks and EasyQSMD. On a half-dB grid only 0 and 5 occur at tenths. Fractions with a common denominator can yield frequent 0, 3 or 7 at hundredths. The histogram and [decimal-place counts](results/precision.csv) address different questions. Neither a uniform last-digit model nor a first-digit law is justified for these bounded measurements.

EasyQSMD has 84 same-digit pairs out of 165 within listeners, versus a shuffled mean of 68.02. The two-sided estimate is .0004, Holm .0296. At n = 12 it is .0008, Holm .056. This diagnostic is close to a decision boundary after adjusting for multiplicity and varies with sample and Monte Carlo error. Of the 84 matches, **81 are two zero hundredths digits**. A zero can mean coarser reporting or a true multiple of a tenth. It does not expose the editing history.

Three [post hoc checks](results/precision_test.csv) examine the source of the concentration. The first restricts the analysis to pairs with both thresholds below 22 dB and permutes only those eligible scores within each program. There are 47 ties in 106 eligible pairs versus 32.12 expected, p = .0016. Thus 22 and 23 alone do not explain it. In the second check, keep every zero position fixed and reshuffle the remaining digits within each program. We see 84 versus 83.65 expected, p = 1. The third combines the restrictions and yields 47 versus 46.65, p = 1. The last two checks have conditioned away most of the pattern. They localize it to the zero positions and offer little power for the remaining digits. Possible causes include varying export precision, fitted thresholds and special codes. These six follow-ups use 19,999 shuffles with seed 1226 + n. They are descriptive and outside the 80-test family.

## Covariance and reference panels

[Pairwise covariance and correlation](results/covariance.csv) use the signs in the [endpoint dictionary](../data/endpoints.csv) so better performance is positive. Covariances use products of original units. Each matrix has 21 distinct off-diagonal entries. The descriptive sample divisor is the number of rows in that representation minus one. We display four representations.

- **Pooled** uses all person–program rows. Shared full-blur deterioration can produce correlation.
- **Aligned** subtracts the program means and retains between-listener differences.
- **Between** correlates listeners' six-program averages.
- **Residual** removes both person and program means and restores the grand mean. This retains program-specific departures from the additive fit.

The [randomization file](results/randomization.csv) reports 40 summaries per sample. Exact margins, score grids and ties are preserved throughout. Generate 19,999 panels per reference and sample, using NumPy's default generator with seed 20261226 + n. Each replicated set of shuffles is reused across its own summaries.

1. Independently shuffle people within each program, moving a person's seven outcomes together. This keeps the program-specific joint distribution and breaks alignment across programs. For each outcome compare within-listener digit ties, score ties, equal nonzero changes, equal residuals and the mean of 15 cross-program Pearson correlations. The last statistic is `profile_r`.
2. Independently shuffle people within each test, moving each six-score trajectory together. This keeps stable listener effects within each test and breaks alignment across tests. Compare the maximum agreement across 42 values, the maximum agreement across seven within-program values, and the three mean off-diagonal correlations for aligned, between and residual matrices.

For each statistic report the shuffled mean, central empirical 95% interval and both inclusive tails L and U. The two-sided estimate is min(1, 2 × (1 + min(L,U)) / 20,000). A tolerance of 10⁻¹⁰ handles floating-point ties. The two confidence columns describe binomial Monte Carlo uncertainty for the observed smaller tail, prior to doubling. They are pointwise and ignore tail selection. Apply Holm across all 80 estimates including both overlapping samples. The exact menu and .05 screening level are retrospective. Near-boundary results deserve little weight. Rates for fitted generators are reported separately without adding them to this family.

The mean cross-program correlations for consonants (.588) and EasyQSMD (.766) stand out in both samples. Vowels also align across programs (Holm .0365 and .0432). The aligned cross-test mean gives Holm .0432 and .056 respectively. The mean cross-test residual correlation is .183 in 11 and .154 in 12, both with Holm .008. Listener-specific responses to the programs can affect several tasks together. These results weigh against independent assignment of scores under the specified shuffles. They do not rule out a generator with listener effects, dependence or common scoring conventions. Conversely, measurement noise and range restriction can conceal genuine alignment. No independent-observation p values are attached to the pooled rows.
