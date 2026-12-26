# Checking the calculations in Excel

Open [Independent_Verification.xlsx](Independent_Verification.xlsx) in a spreadsheet application with automatic recalculation and `BETA.DIST`. The workbook is self-contained. It uses aggregate statistics from the [OSF dataset](https://osf.io/grhsu/) and numbers transcribed from [Berg et al. (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/). It contains no individual records, macros or links to local files.

## Follow one result

1. Open **Summary** at row 11. For BKB-SIN, the article reports *r* = −0.76 and *p* = .006. The stated exclusion and paired differences give *r* = −0.168337 and *p* = .620761. The last column compares only the decisions at the threshold in **Guide**. Check **Pearson** rows 19–25 for comparisons at publication precision.
2. In **Moments**, rows 26, 30 and 31 hold the three sums and sums of squares. Row 59 holds the paired cross-products. **Coupling** row 11 centers these quantities. **Pearson** row 11 uses them to compute the two changes and their correlation. The grouping matters because the condition means and SDs alone cannot recover the pairing.
3. In **Reported**, row 59 holds the corresponding article values. **TableIII** independently checks 42 means and 42 sample SDs. All means and 40 SDs round as printed. The exceptions are EasyQSMD in the apical and IGES conditions. These small rounding differences require separate consideration of the precision of the archived scores.
4. **Intervals** tests six selected coefficients against the printed lower endpoint and both signs of the upper magnitude. Rows 8 and 10 fail containment either way. A midpoint check assumes a symmetric interval. The raw mean contrast in column H is comparable with the coefficient only under a common scale and suitable model specification. This sheet does not fit a mixed model.

## Assumptions and controls

The main sample follows the first paragraph of Results. The builder pairs all six conditions within each listener and applies the stated exclusion. Codes 1 through 6 denote baseline, apical, middle, basal, all blurred and IGES. The main calculation uses *X* = baseline − all blurred and *Y* = IGES − baseline. On each outcome, stronger loss and greater benefit point in the same numerical direction. Reversing both signs leaves *r* unchanged.

The two-sided Pearson test uses the regularized incomplete beta function at 1 − *r*² with parameters (*n* − 2)/2 and 1/2. Its usual null model assumes independent bivariate normal pairs with zero population correlation. Each test is unadjusted. The workbook does not pool the seven measures as independent observations.

The builder checks that the two archived rating Z columns equal global standardization using the sample SD across all 72 rows per outcome within 10⁻¹². That common affine transformation preserves the two correlations in each sample. Standardization within each listener could give different results. The archived scores alone cannot establish which transformations entered the published models.

Use a copy to edit yellow cells. The original sample sizes in **Guide** C8 and C9 are fixed by the aggregate inputs. A blank or incompatible input can return `n.a.` or `Review`. The checks detect selected errors and cannot validate arbitrary replacement data.

- Set **Guide** C10 to .001. The BKB-SIN threshold decisions now agree, while the estimates stay unchanged. Restore .05.
- Set **Guide** C11 to zero. **Sensitivity** I22 returns the main BKB-SIN correlation. At 1 the variance constraint fails. Restore .10.
- **Sensitivity** uses an illustrative independent baseline error with variance *q* times the observed baseline variance. Subtract this amount from both change variances and add it to their covariance. The largest feasible *q* equals the residual fraction of baseline variance after linear projection on the other two conditions. This checks positive semidefiniteness of the three-condition covariance matrix. No reliability estimate or adjusted significance test follows from this exercise.
- The full-sample correlations in **Moments** F56:F62 are fixed inputs calculated at build time from all twelve listeners. The workbook recalculates their probabilities. It omits full-sample totals so subtracting main-sample totals cannot recover the extra record.

## Verify or rebuild

**Checks** compares 120 formula results with fixed references computed directly from paired scores. These include the 84 descriptive statistics, seven each of main correlations, main probabilities, full probabilities and main covariances, two baseline error scenarios, and six mean differences. The direct probability calculation integrates powers of sine by recurrence. Both routes share the source file and assumptions. Agreement checks implementation only. At the original values **Checks** E129 should be zero and G129 should be 120 at an absolute tolerance of 10⁻⁶.

Rebuilding requires Node.js and the OpenAI artifact runtime. This build used Node 24.24.0 and `@oai/artifact-tool` 2.8.268. That package is private. The distributed workbook can be inspected and recalculated without it. With the runtime available and a local copy of the archived CSV, run the following from the repository root.

```sh
node workbook/build.mjs /path/to/speech.csv ../workbook-replay
```

The builder verifies the CSV SHA-256 digest, complete paired design and score fields. It writes to the requested directory, reopens the saved workbook, checks the formulas, changes 12 inputs or settings in memory and restores each one. Set `AUDIT_PREVIEWS` to a directory for rendered worksheet previews. Compare values and formulas across builds because spreadsheet package metadata can vary. Reopening and recalculation were tested with the artifact runtime and LibreOffice Calc. Native Microsoft Excel was not tested.
