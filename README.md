# Does spectral blurring identify who benefits from electrode selection?

A score-level audit of [Berg et al. (2024)](https://doi.org/10.1121/10.0034603) in the *Journal of the Acoustical Society of America*. The study compared six cochlear implant programs in 12 adults. We followed its stated exclusion for the 11-person primary reconstruction and tested all 12 separately.

[Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) · [OSF data](https://osf.io/grhsu/) · [Nine figures in PDF](plates/atlas.pdf) · [Excel workbook](workbook/Independent_Verification.xlsx) · [Reproduce](REPRODUCIBILITY.md)

**Full blurring worsened performance on six of seven measures under both paired checks. The claim that greater loss predicts greater benefit from image-guided electrode selection (IGES) needs clarification.** For BKB-SIN the published correlation is −.76. The posted scores give **−.168**, with a wide interval that includes zero. For the other noise test, SRT, the strong negative association persists. The stated subtraction order gives the opposite sign from the proposed loss–benefit interpretation.

![BKB-SIN mean improvement of 1.77 dB and change correlation of minus 0.168 in the same eleven listeners](plates/C_BKBSIN.png)

The BKB-SIN **mean** improved by 1.77 dB. A paired test gives p = .029, rising to .202 after Holm adjustment over seven IGES comparisons. A random-intercept reconstruction gives p = .137, close to the paper's .146. That mean comparison cannot tell us which listeners improved most. [Figure C data](plates/C_BKBSIN.csv) · [Paired tests](results/paired.csv) · [Model estimates](results/models.csv)

## Score integrity review

The [extended audit](integrity/README.md) found no duplicate seven-score rows in 2,556 comparisons. Listener differences persist across programs. **The trial counts and scoring conventions need clarification.** Even allowing half a percentage point, 34 of 66 vowel scores and 31 of 66 consonant scores fall outside the stated equal-weight trial grids. Ten identical BKB-SIN scores under full blurring follow necessarily from the printed mean and SD if 23.5 is the upper limit. The adult loss interpretation has a different upper limit. These checks cannot determine how the records originated.

[Scoring evidence](integrity/MEASUREMENT.md) · [Exact tests](integrity/GRID.md) · [Duplicates and covariance](integrity/PANEL.md) · [Simulation](integrity/MODELS.md) · [Impact on estimates](integrity/SCORING.md) · [Figure](integrity/results/overview.png)

## Seven post hoc correlations

Section III specifies baseline minus all blurred and IGES minus baseline. Each row uses the same 11 listeners and one pair of differences per listener. Intervals are approximate 95% Fisher intervals. The Holm column adjusts the recomputed two-sided Pearson p values as a family of seven. The last column uses every labelled assignment of the 11 listeners, with no multiplicity adjustment.

| Outcome | Published r / p | Recomputed r | 95% interval | Pearson p | Holm p | Permutation p |
|---|---:|---:|---:|---:|---:|---:|
| Spondee SRT | −.80 / .003 | −.771 | [−.937, −.319] | .00545 | .03816 | .00559 |
| Vowels | −.46 / .138 | −.062 | [−.638, .558] | .85684 | 1 | .85314 |
| Consonants | −.26 / .424 | −.319 | [−.771, .348] | .33883 | 1 | .34659 |
| BKB-SIN | −.76 / .006 | −.168 | [−.698, .480] | .62076 | 1 | .62892 |
| EasyQSMD | −.45 / .144 | −.353 | [−.787, .313] | .28629 | 1 | .28683 |
| Sound quality | .19 / .546 | 0 | [−.600, .600] | 1 | 1 | 1 |
| Difficulty | −.13 / .690 | −.727 | [−.924, −.225] | .01133 | .06796 | .01310 |

None of the seven r values reproduces to printed precision under these definitions. Only SRT survives Holm adjustment at .05. No single omission from the original 12 restores the reported BKB-SIN value. The alternative explanation that all tasks were standardized **within each listener** gives a strong BKB-SIN correlation of −.871. Such a transformation would change the question and is unspecified for this task. [Estimates](results/correlations.csv) · [Permutation counts](results/endpoint_permutation.csv) · [Deletion tests](results/omissions.csv) · [Alternative scales](results/within_person.csv)

For lower-is-better thresholds, a greater loss makes baseline minus all blurred more negative. A greater benefit also makes IGES minus baseline more negative. More loss accompanying more benefit therefore implies **positive** r. Both differences also contain the same baseline with opposite signs. A pooled negative association survives one listener-level permutation analysis, but a different pooled statistic gives p = .337. The paper's overall r and p could not be jointly reconstructed under the pooling rules tested. [Pooling and shared baseline](METHODS.md)

## What holds up and what needs clarification

| Evidence | Audit finding |
|---|---|
| Score mapping | 42/42 means and 40/42 SDs match Table III. Double rounding can reproduce each SD exception but creates two others if applied uniformly. All 28 panels in Figs. 2–5 label 12 listeners. This leaves the sample for specific tests uncertain. |
| Regional effects | Vowel versus consonant changes differ between apical and basal and between middle and basal blurring. The separate apical vowel p < .001 is hard to reconcile with the stated interval or the reconstructed models. |
| Electrode selection | The EasyQSMD interaction with planned deactivations comes close to the reported estimate on a standardized predictor scale. It is sensitive to individual cases and the multiplicity family. |
| Reporting | Two estimates in III.F–G fall outside their printed intervals under either reading of the second sign. The article also gives conflicting descriptions of regional sound quality. |
| Study identity | An IRB identifier and grant match a broader trial record. Its design and outcome schedule differ. A prospective plan for this specific experiment remains unverified. |

## Inspect and reproduce

- [Protocol and prior knowledge](PROTOCOL.md) · [Ten methodological precedents](PRECEDENTS.md) · [Sources and sample](SOURCES.md) · [Registration review](REGISTRATION.md)
- [76 evidence records](claims.csv) · [Counterarguments](COUNTERREVIEW.md) · [Methods](METHODS.md) · [Independent R reconstruction](INDEPENDENT.md)
- [Figure guide and chart tables](PLATES.md) · [Workbook guide](workbook/WORKBOOK.md) · [41 Lean theorems and their limits](PROOFS.md)
- [Verification guide](REPRODUCIBILITY.md) · [Original clean run](verification/clean.txt) · [Checksums](SHA256SUMS) · [References](references.bib)

For an offline check with Python 3.12 or later, run `python3 -BS verify.py --core` in the repository root. The [full procedure](REPRODUCIBILITY.md) independently reads the external score file, compares Python and R, checks 35 exact Lean input sums, rebuilds the analysis and figures, and tests the proofs and workbook.

This is a retrospective, AI-assisted computational audit based on a public score file and the PMC text. No participant rows are redistributed. The original analysis scripts, trial logs and an independent comparison to the typeset PDF were unavailable. The calculations cannot establish the origin of a discrepancy, intent, or how an individual implant should be programmed.
