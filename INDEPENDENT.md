# Independent R check of Berg et al. (2024)

The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) identifies the [OSF project](https://doi.org/10.17605/OSF.IO/GRHSU) as its data source. This check uses the posted speech CSV, article Sections II.D–E and III, and an independent transcription of Table III and Section III.H. It does not require the authors’ analysis code or any third-party R packages.

## Reproduction

From the repository root, set `BERG_CSV` to the external original CSV and run `Rscript analysis/independent.R`. Tested with R 4.5.2. The script sorts by participant and condition, checks complete pairing, and writes aggregate results only.

| File | Contents |
|---|---|
| `results/r.csv` | 151 main-sample estimates from 302 comparisons in temporary storage. Each key gives the analysis, sample size, condition if applicable, outcome and statistic if applicable. |
| `results/r_checks.csv` | Main-sample printed entries and rounding comparisons for Table III and Section III.H, including alternative scoring of ratings and two possible pooling rules. |
| `results/r_alternatives.csv` | Rounding bounds, covariance decomposition, single-deletion ranges, and additional scoring and pooling checks. |
| `results/r_models.csv` | All 35 nonbaseline raw-scale contrasts for the main sample, 24 printed coefficients, and model sensitivities. |

## Sample and score mapping

The file contains 12 complete sets of six conditions. Section III excludes the participant with the deepest insertion. The code checks that this is a single participant and evaluates the 11 retained cases first. The 12-person analysis is a sensitivity check. Codes 1–6 follow the order in II.D, from baseline through apical, middle, basal and all-channel blurring to IGES. The table strongly supports this mapping.

Using raw means and sample SDs, **82 of 84** entries agree within a half-unit of the last decimal printed at n = 11, versus **17 of 84** at n = 12, allowing ties in either direction. All 42 means match at n = 11. The two exceptions are EasyQSMD SDs for apical blurring (5.64819 versus 5.7) and IGES (4.54541 versus 4.6). Double rounding via hundredths and then rounding half up gives both printed values. The [uniform-rule check](integrity/GRID.md) identifies two other SDs that would then disagree. Perturbing each stored score by up to 0.005 can bridge the apical boundary. The maximum possible IGES SD at this precision is 4.54967, just short of 4.55.

## Section III.H

Let B, A and I denote baseline, all blurred and IGES. The table gives ordinary two-sided Pearson results for X = B − A and Y = I − B, keeping each pair within person and outcome. The two Z columns equal the corresponding rating standardized over all 72 rows to within 10⁻¹². Global standardization rescales both differences by the same positive constant, leaving each endpoint correlation unchanged.

| Outcome | Printed r, p | Recomputed at n = 11 | Recomputed at n = 12 |
|---|---:|---:|---:|
| SRT | −.80, .003 | −.7712, .00545 | −.8116, .00135 |
| Vowels | −.46, .138 | −.0618, .85684 | −.0832, .79720 |
| Consonants | −.26, .424 | −.3191, .33883 | −.4155, .17922 |
| BKB-SIN | −.76, .006 | −.1683, .62076 | −.2281, .47576 |
| EasyQSMD | −.45, .144 | −.3534, .28629 | −.3786, .22491 |
| Sound quality | .19, .546 | .0000, 1.00000 | −.0768, .81242 |
| Difficulty | −.13, .690 | −.7265, .01133 | −.7784, .00286 |

The SRT result retains its nominal significance. The second nominal association at n = 11 concerns difficulty, in contrast to the reported BKB-SIN finding. These are unadjusted post hoc comparisons. The numerical differences do not establish a label swap. Simply interchanging those two labels fails to reproduce the pairs. Even allowing *any* single exclusion, BKB-SIN ranges from −.540 to −.048 and difficulty from −.918 to −.726. Standardizing separately within each participant across the six ratings gives r = −.480 for quality and −.701 for difficulty at n = 11. This alternative does not resolve the discrepancy.

A second check uses only the printed r and p. Under the two-sided Pearson test, the absolute t statistic is |r|√[(n − 2)/(1 − r²)] with n − 2 degrees of freedom. Allowing ±.005 for r and ±.0005 for p, only SRT and BKB-SIN are internally compatible at n = 11. At n = 12, consonants, EasyQSMD and both ratings are compatible. Vowels narrowly misses at n = 12 because the maximum possible p is .137215. This check assumes rounding to nearest and a conventional two-sided test. It cannot identify what analysis generated the reported numbers.

## Pooling and direction

The paper reports r = −.33, p = .001 across measures but does not specify the pooling operation. These checks show why the choice matters.

| Candidate with 11 participants | r | p |
|---|---:|---:|
| Stack all seven raw outcomes | −.05545 | .63194 |
| Stack with both file Z ratings replacing raw ratings | −.06170 | .59400 |
| Stack after orienting both differences toward greater loss and gain | −.15295 | .18418 |
| Standardize each difference across people within outcome, then stack | −.34291 | .00227 |
| Orient, standardize and average the seven differences for each person on each axis | −.32836 | .32420 |

The last approach reproduces the rounded r only. The first four p values treat 77 pairs as independent for arithmetic comparison. Seven outcomes from the same listener can be dependent, and raw units differ across tasks. For any r rounding to −.33, the conventional two-sided independent-pair p range would be .00290–.00393 at 77 pairs or .00184–.00256 at 84 pairs. Neither includes a value rounding to .001. The across-measures analysis remains underdefined.

For accuracy and quality, larger X indicates a larger loss under blurring and larger Y indicates a larger IGES gain. For lower-is-better endpoints, including SRT and BKB-SIN, larger loss and gain correspond to *more negative* X and Y. Reversing both signs preserves the endpoint correlation. Under either convention a larger loss accompanying a larger gain points to **positive** association. Reversing just one difference would change the sign and would require a different scoring description.

The differences also share baseline with opposite signs. The identity

    Cov(X,Y) = Cov(B,I) − Var(B) − Cov(A,I) + Cov(A,B)

holds without a model. For SRT at n = 11, the total is −47.20 and the −Var(B) term is −81.16 in squared score units. The full baseline variance includes true between-person variation, so it cannot simply be subtracted as measurement error. As an illustration, with common underlying ability, fixed condition effects and independent equal-variance errors in each visit, the population correlation of these differences would be −.5 even without individual response variation. The example does not estimate the actual error variance. Independent baseline replicates or a justified measurement model would help separate these effects.

## Model sensitivity

The paper does not fully specify the model formula, centering or random effects. The checks assume a participant random intercept and independent homogeneous residuals. The additive model includes condition, age and sex. The expanded model adds mean electrode distance, angular insertion depth and deactivation count plus their interactions with condition. Centered predictors use the selected sample. The uncentered variant uses original units. In that variant, a condition main effect is evaluated at zero for the three modifiers and may extrapolate far from the sample.

For this complete balanced panel, the fixed-effect design separates into participant means and within-participant contrasts. Random-intercept generalized least squares therefore yields the ordinary least-squares point estimates. The script checks the equivalence at a nonzero variance ratio. With centered interactions or the additive model, condition coefficients equal paired mean differences. `beta` keys include raw and Z scales. The model file also gives raw-scale additive Wald intervals and two-sided t tests based on the within-participant residual mean square, with 50 degrees of freedom for the additive model and 35 for the expanded model. For difficulty the expanded fit reaches the variance boundary, so its t approximation is omitted.

* Apical vowels have printed β = −8.71, interval [−18.82, 1.39] and p < .001. The additive reconstruction gives β = −8.716, Wald interval [−18.814, 1.381] and p = .0969. The centered expanded model gives p = .0708. A different test, such as an omnibus test, would need to be distinguished from the individual contrast.
* Basal sound quality has printed β = −6.61, which also appears for all-channel blurring. Subtracting each printed coefficient from the corresponding observed condition mean would imply a common raw baseline near 8.06 for middle, all and IGES, but 13.25 for basal on a 0–10 scale. That calculation assumes raw mean contrasts. The reconstructed basal contrast is −1.455 raw or −.512 in file Z units.
* All-blurred difficulty has printed β = 6.79 alongside [−2.22, .53], also given for IGES. The additive reconstruction gives β = 6.818 raw with Wald interval [5.444, 8.192]. The file Z contrast is 2.171.

These checks distinguish discrepancies within the printed results from differences contingent on model choice. They cannot establish how the article’s analyses were run or which source values, if any, should be replaced.
