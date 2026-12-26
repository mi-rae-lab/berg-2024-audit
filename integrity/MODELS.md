# How much can score limits and listener differences explain?

[Berg et al., §§II.D–E and III](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) describe six programs per listener and exclusion of participant 12. We compare several score generators on the 11 retained listeners and repeat the comparison on all 12. These are **retrospective compatibility checks**. We knew about the BKB-SIN ties and the phoneme grids. Some scenarios deliberately accommodate features of this release. A successful fit can be circular. A poor fit can indicate a missing scoring rule. The calculations cannot establish how the records originated.

## Start with the scoring convention

Under full blurring, **10 of 11 BKB-SIN scores equal 23.5 dB**, or 11 of 12 in the complete panel. The paper calls the measure SNR loss. The [BKB-SIN instructions, §§1.4.3 and 1.5, Table 2 and Appendix B](https://www.interacoustics.com/images/guides/bkb-sin/D-0140604-A%202024%2008%20Instructions%20for%20Use%20BKB-SIN.pdf#page=8) give distinct formulas. Write K for total correct keywords across the two lists.

| Interpretation of deposited numbers | Pair score | K corresponding to 23.5 | Total K under full blurring, n = 11 |
|---|---:|---:|---:|
| SNR-50 | 23.5 − K/2 | 0 | 5 |
| Adult SNR loss with reference −2.5 | 26 − K/2 | 5 | 60 |

A constant conversion leaves paired differences unchanged. The issue here is **which quantity was stored**. The first interpretation puts the tie at the upper limit. On this half-dB grid the rounded Table III mean and sample SD together already force the tie pattern at n = 11. Fitting the first two moments and then counting those ties gives little independent information. We therefore also condition on the total alone. The manuscript does not identify the specific list pairs, the edition, any local scoring rules or a failed-test code. Pairs 1–8 have 62 keywords. Pairs 9–18 have 50. Applying the same adult reference to the shorter pairs is a sensitivity assumption since the norms table identifies pairs 1–8.

### Holding the total fixed

The [conditional calculations](results/ceiling.csv) use integer arithmetic until the final division. Suppose n independent listeners each have M keyword opportunities and their totals sum to S. If all keywords are independent with one success probability, the conditional probability of all five successes in a single listener is

    n × choose(M, 5) / choose(n M, 5).

For M = 62 and n = 11 this is **0.00005875**. Equal success probabilities across listeners, words and SNRs are a demanding assumption. If each listener has an independent beta-distributed success probability with mean S/(n M) and concentration 100, 10 or 1, the same conditional frequencies become **0.00632, 0.298 and 0.862**. Smaller concentration allows stronger clustering. The beta mean is a plug-in value. To reproduce the 23.5 cluster on the adult loss scale, at least ten listeners must each have exactly five successes. The corresponding conditional frequency for this particular score is at most 1.84 × 10⁻⁷ in these settings, including both list lengths. Ties elsewhere can be much more common. For example, with 62 opportunities and concentration 1, the conditional chance of ten or more at *any* score on this scale is about 0.032.

For reproducibility, let W(z) = Σ wₖ zᵏ, using binomial or beta-binomial mass weights up to a common multiplier. The denominator is the coefficient of zˢ in W(z)ⁿ. For exactly j listeners at k, the numerator is

    choose(n, j) × wₖʲ × [z^(S−jk)] (W(z) − wₖ zᵏ)^(n−j).

Sum over j at least the observed multiplicity. These events are disjoint across k because the threshold exceeds n/2. The code checks the homogeneous denominator against choose(n M, S) and the five-success case against the direct formula. On the integer difficulty scale the total deficit below 10 is only two. At least n−2 maximum scores are then inevitable, independent of any trial model. The rating rows illustrate this bound.

### Varying sentence difficulty and dependence

A further [BKB-SIN sensitivity analysis](results/bkb_sensitivity.csv) fits **only the mean** under full blurring. Each list starts at +21 dB and falls in 3 dB steps to −6 or 0 dB. The first sentence has four keywords and subsequent sentences have three. A listener has a normally distributed threshold T with SD 0, 1.6 or 3.2 dB. The probability of a correct keyword at SNR x is logistic((x−T)/s) with s = 1 or 3 dB. Within each sentence the keywords are independent given T, except that with probability 0 or 0.5 all share one response. Sentences are independent given T. These slopes, spreads and mixture weights are illustrative. The manual's repeatability figures do not estimate this listener SD.

The fitted location solves for the observed average K. Polynomial multiplication gives the conditional distribution of K given T. Gaussian averaging uses Gauss–Legendre quadrature on ±11 standard deviations. The 256- and 512-node results agree within 10⁻⁹ absolute probability per count. We then use the coefficient calculation above. The table reports ranges over 24 settings per scale, conditional on total K. Each event concerns the specific observed value 23.5.

| Score interpretation | At least 10 of 11 | At least 11 of 12 |
|---|---:|---:|
| SNR-50 | 0.0000185 to 0.342 | 0.0000129 to 0.330 |
| Adult loss | 2.59 × 10⁻¹³ to 3.29 × 10⁻⁷ | 1.20 × 10⁻¹⁴ to 8.22 × 10⁻⁸ |

The adult loss models struggle to produce that interior concentration. These scenarios exclude special codes, list-specific scoring, skipped items and alternative normalizations. The distinction could be resolved by the list identifiers, keyword totals, conversion rule and handling of unmeasurable thresholds. No probability here measures fabrication.

## Comparing six-program panels

[Calibration](results/calibration.csv) and [simulations](results/generative.csv) cover seven endpoints separately. For each sample, endpoint, program and marginal family, fit the observed mean and sample SD as population moments where feasible. Draw independent standard normals L for each listener and E for each listener and program. Transform

    Z = √ρ L + √(1−ρ) E

through the standard normal CDF and then the fitted score quantiles. Setting ρ = 0 gives independent draws with the same program-specific distributions as the correlated scenarios 0.3, 0.6 and 0.9. This is latent correlation. Bounds and rounding affect score correlation. Separate endpoints have no simulated cross-task dependence.

- Rounded normals use fitted latent location and SD (parameters 1 and 2). Integrate over rounding bins and include the tails in the end bins. SRT uses 0.5 or 1 dB grids without a substantive ceiling. A third model caps at 24 and mixes 85% rounding to 2 dB with 15% rounding to 1 dB. Starting at 24 does not establish a cap. EasyQSMD uses 0.01 dB with a lower bound of 0, then a sensitivity model assigns the upper bin from 21.995 onward to 22 or 23 with weights 90% and 10%. These mixtures define marginal laws. The values and weights were informed by this file and are hypothetical. SRT cutoffs at ±200 and the EasyQSMD numerical cutoff at 100 are over eight fitted SDs away. Ratings use integers 0–10.
- Phoneme scores use a rounded normal on 0–24 correct or binomial mixtures with 24 trials and the paper's 36 or 60 trials. BKB-SIN uses 62 keywords, two upper limits, and rounded normal or count laws on the corresponding half-dB grid. A beta-binomial count has parameters 1 and 2 equal to success probability p and within-count correlation t, with variance M p(1−p)[1+(M−1)t]. If the variance target falls below independent binomial variance, set t to zero and flag the mismatch. For example, under adult loss the fitted all-blur SD at n = 11 is 1.115 against 0.754 observed.
- Compare the original scores unchanged using hundredths as integer units. Percentages from the model are rounded to hundredths after calibration. The strict off-support count allows no additional display tolerance. Among the 66 retained scores, 5 vowels and 3 consonants miss the exact 24-trial display grid, compared with 35 and 32 on the stated grids. No such model fully matches the file.

### What the simulated summaries measure

The six diagnostics are the number of tied listener pairs summed within programs, that same count excluding the landmark, largest multiplicity of any single score within any program, number of tied program pairs summed within listeners, listener fraction and full-blur count at the landmark. The landmarks in order are 24, 0, 0, 23.5, 22, 0 and 10. Some are selected concentrations. They need not be physical limits. For each simulated or observed panel, center every column at its own mean and divide by its **observed** sample SD to obtain u. Listener fraction is Σᵢ(Σⱼ uᵢⱼ)² / (6 Σᵢⱼ uᵢⱼ²). It measures the share of standardized variation aligned across programs.

| Illustrative margin, n = 11 | Listener fraction | Independent draws reaching it | ρ = 0.3 | ρ = 0.6 | ρ = 0.9 |
|---|---:|---:|---:|---:|---:|
| SRT, mixed cap | .360 | .0067 | .604 | .979 | >.999 |
| Vowels, count 24 | .468 | .0002 | .284 | .911 | >.999 |
| Consonants, count 24 | .657 | 0/20,000 | .009 | .459 | .996 |
| BKB-SIN, keywords 23.5 | .199 | .288 | .944 | .999 | >.999 |
| EasyQSMD, 22/23 codes | .805 | 0/20,000 | 0/20,000 | .033 | .864 |
| Sound quality, integer | .314 | .029 | .7385 | .989 | >.999 |
| Difficulty, integer | .295 | .041 | .750 | .986 | >.999 |

These are upper-tail frequencies, rounded for display. Values close to one can reflect excessive simulated concordance. The independent generator rarely yields the observed alignment for the phonemes and EasyQSMD. A shared listener factor can readily produce it. BKB-SIN has relatively little alignment. Of its 51 within-program tied pairs, 45 arise at 23.5. The remaining six are toward the low end even in the 23.5 keyword model (lower tails .023–.047 across ρ). All 16 EasyQSMD within-program ties occur at 22. For six or more all-blur scores of 22, the fitted analytic frequency changes from 2.74 × 10⁻¹⁷ on a smooth hundredth grid to .474 under hypothetical coding. These comparisons demonstrate sensitivity to recording rules.

### Replay and limits

Run `python -B integrity/models.py SCORES.csv OUTDIR` from the project root with the pinned dependencies. [Code](models.py) verifies the CSV digest, tests the summaries on artificial rows before and after duplication and checks landmark simulations against binomial tails. NumPy's generator uses seed components 20241231, sample size and the zero-based Table III column index. Each setting uses 20,000 simulated panels. Within a sample and endpoint, random numbers are shared across model settings.

The output gives empirical quantiles, inclusive lower and upper counts and frequencies, and Clopper–Pearson 95% intervals for Monte Carlo error. Columns ending in `_all` use Bonferroni coverage over all 1,632 simulated tails. Zero hits have a pointwise upper limit of .0001845 rounded upward. These intervals concern computational precision only. The landmark's analytic upper tail exploits independent listeners. No adjustment corrects retrospective model choice or fitting to the same panel. No significance decisions are made from these exploratory frequencies.
