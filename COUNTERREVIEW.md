# Counterarguments and limits

The most consequential question is whether sensitivity to spectral blurring identifies people who benefit from IGES. The strongest evidence supporting a genuine effect in these data concerns full blurring. The main challenges to the predictive interpretation are the sign convention, the deposited BKB-SIN scores and the common baseline. We tested the following competing explanations.

## 1. An analysis set or a label could have changed

The primary exclusion follows the opening of III. The abstract, Table III and the figures serve different purposes. An n = 12 label can describe an illustration. It cannot establish how a test was run. Nevertheless, [retaining everyone](results/correlations.csv) gives BKB-SIN r = −.2281 and p = .4758. In [all 12 one-case exclusions](results/omissions.csv), it ranges from −.540 to −.048, far from −.76. One exclusion can reproduce the displayed SRT r. The six other displayed correlations have zero such matches. Swapping the BKB-SIN and difficulty labels does not recover either pair.

We tried all 120 ways of assigning three distinct condition codes to the roles B, A and I in each sample. Some isolated coincidences occur, including BKB-SIN in the 11-person sample. For [any one common assignment](results/labels.csv), even allowing a different sign reversal per outcome, at most one of seven r magnitudes matches within .005. Each row in that file encodes the three roles in order. [Task-specific counts](results/alternatives.csv) and [regional alternatives](results/regional_correlations.csv) are descriptive searches only. Different files or task-specific preprocessing remain possible.

## 2. Rounding and transformations can matter

At ±0.25 dB per original BKB-SIN score the [outer bound](results/rounding.csv) is approximately [−.546, .237] after outward rounding. The displayed −.76 remains out of reach. At ±0.50 dB the bound becomes too broad to exclude it. We do not assume all uncertainty comes from rounding. Half-up rounding at hundredths followed by tenths can explain each Table III SD exception individually. Applying it to every SD creates [two new exceptions](integrity/GRID.md).

Standardizing each person's six observations **within that person for every task** yields [BKB-SIN r = −.871](results/within_person.csv). This demonstrates that another scoring rule can produce a strong negative relation. The rule uses the IGES outcome in both denominators, differs from the deposited global Z scores and is unspecified for thresholds. It fails to reproduce the printed pair. Within-person standardization of the two ratings gives −.480 and −.701. The two deposited global Z columns preserve their raw correlations exactly in principle.

The [trial grid](results/trials.csv) is an independent scoring question. Under simple equal-weight percent correct, 34 of 66 vowel scores and 31 of 66 consonant scores miss the stated 36- and 60-trial grids even at a tolerance of half a percentage point. At ±0.05 points, a [24-trial grid](results/grid.csv) fits 63 and 66 entries. Multiples 48 and 72 fit as well. This does not identify a denominator. Averaging, exclusions or software-specific scoring would change the grid. The test does not apply to regression-derived EasyQSMD thresholds.

## 3. The negative association might survive a suitable pooled test

It does under one defensible definition. Averaging the seven task correlations gives −.34291. Permuting complete response vectors gives 140,222 of 39,916,800 assignments at least as extreme, p = .003513. All single listener deletions with refitted scales remain negative. Correlating listener averages instead gives −.32836, which rounds to the published r, but p = .33707 by the same block principle. See [the full comparison](results/poolcheck.csv).

A negative association can be real for the *measured changes* while their interpretation is reversed. Under III, a listener whose threshold deteriorates more has a more negative B − A. A listener with more IGES improvement has a more negative I − B. These move together under the stated hypothesis. One reversed subtraction in the actual analysis could resolve the direction, though it would leave the magnitude issue. The authors' code would decide this.

## 4. Conditioning on baseline may change the question

[Partial correlations](results/partial.csv) controlling for B are +.364 for SRT and +.800 for BKB-SIN. These examine residual association at a fixed observed baseline, a different estimand. For BKB-SIN the [fully blurred scores](results/leverage.csv) have only two distinct values. Ten of eleven are tied. The design containing intercept, baseline and full blurring has maximum leverage one. Removing one case destroys full rank. This makes a favorable partial result difficult to generalize.

Under the narrow [baseline-error scenario](results/coupling.csv), the BKB-SIN sign changes at 15.09% of baseline variance. SRT remains negative down to the largest feasible correction, with r near −.465 at 43.95%. We therefore cannot attribute every observed association to that error model. The observed −Var(B) term includes true variation too. Independent repeat baselines and reliability estimates are needed.

For SRT, [held-out RMSE](results/prediction.csv) is 2.960 dB from baseline alone, 5.333 from loss alone and 3.007 from both. MAE slightly favors both over baseline (2.531 vs 2.572). For BKB-SIN, baseline yields 2.373 and loss 2.721 dB. The combined fit fails in one fold. Neither task provides stable evidence here for added predictive utility. A future model could still succeed with a different outcome, independent measurements or adaptation.

## 5. The article may have used a more efficient model

Pooling residual variance can improve or reduce precision. For BKB-SIN, 9 improved with IGES, 1 tied and 1 worsened. The estimated benefit is 1.773 dB, pointwise paired 95% CI [0.223, 3.322], paired p = .02889 and sign-flip p = .03516. The paired p ranges from .0030 to .0622 after single deletions. Holm across seven IGES contrasts gives .2022. The additive random-intercept fit gives p = .1368, close to the printed .146. For EasyQSMD under full blurring the paired test gives .0561 while the additive fit gives .0174, close to .018. These differences reflect uncertainty assumptions. An absence of a rejection does not demonstrate equivalence.

For the planned number of deactivations interacting with full blurring, the [combined EasyQSMD fit](results/scaled_dose.csv) gives 2.586 per electrode. Multiplying by the SD across the retained 66 rows gives **3.213 [0.805, 5.622], p = .01308**, close to 3.23 [0.81, 5.64], p = .013. The raw slope stays positive on deletion, while p spans .0051–.1547. This is the only nominally significant coefficient in the reconstructed 105-term interaction family, with Holm p = 1. This family is deliberately broad. A specifically planned test could justify a narrower family. The count was selected from anatomy. No causal effect of increasing dose follows. Nonsignificant distance and angle terms cannot establish absence of their effects.

## 6. Typography, scales and test labels could explain reporting inconsistencies

The [interval check](results/intervals.csv) tests both possible signs for an ambiguous second limit, retaining increasing intervals. A 95% Wald interval is centered on its estimate up to rounding. Of 39 coefficient sets, 36 admit a center under at least one reading. Six require reading the second endpoint as negative. The hypothetical normal p column uses the width alone and has no inferential meaning when the interval is incompatible. Asymmetric intervals need different checks.

- **III.D, sex.** The BKB-SIN coefficient −1.89 lies inside the interval but neither second-limit sign yields a centered interval. The additive estimate −1.895 and p = .0791 are close to the reported −1.89 and .076.
- **III.F, basal sound quality.** The estimate −6.61 is below the lower limit −2.71 and recurs for all blurred. The [implied raw baseline](results/r_models.csv) would be 13.25 for basal versus about 8.06 for middle, all and IGES. An additive model gives −1.455 for basal, p = .0301. The paired p is .0998. In IV the discussion first denies a regional decrease in sound quality and then describes decreases under middle and basal blurring. Identifying the intended contrast would reconcile these passages.
- **III.G, all-blurred difficulty.** The estimate +6.79 exceeds +.53. The same limits appear for the IGES estimate −.84. The raw additive fit supports a large increase, +6.818. Both containment failures persist if the second limit changes sign. A common rescaling would leave containment unchanged. Separate transformations of estimates and intervals could matter.
- **III.B, apical vowels.** The centered reading [−18.82, +1.39] implies a normal two-sided p near .091 for β = −8.71. The printed p < .001 could belong to another test, such as the overall condition effect. The additive, centered combined and paired tests give .0969, .0708 and .0540. These do not establish a separate apical deficit at .05. The [direct apical-versus-basal task gap](results/regional.csv) is nevertheless supported.

The term labels, test statistic, scale and covariance method are essential. An updated typeset version, original output and transformation script could resolve these issues. A display problem alone would not invalidate raw-score evidence.

## Information that would settle the main question

The minimum request is a versioned analysis script with inclusion masks and subtraction directions for III.H, the specific pooling operation and its independent units, plus the coefficient tables for III.B, D, F and G with scale and contrast labels. A shareable score derivation, anonymized sufficient statistics if needed, and a dated protocol would clarify the remaining uncertainties. None of these discrepancies establishes intent. No author response is assumed.
