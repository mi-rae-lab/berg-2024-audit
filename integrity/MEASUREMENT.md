# Which scores can these tests produce?

The strongest constraint comes from the **number of scored responses** in the two identification tasks. For BKB-SIN, a score of 23.5 has two different interpretations. For EasyQSMD, the limits on the stimuli do not set limits on fitted thresholds. Distinguishing these cases changes which repetitions need an explanation.

The primary specification is [Berg et al., §§II.C–E and opening of III](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/). Counts below concern [deposited scores](https://osf.io/grhsu/) for 11 retained listeners × 6 conditions, with all 12 as a sensitivity check. A rule can constrain the arithmetic while leaving many possible response histories. The files give no run-level history.

## Vowels and consonants

Under §§II.E.5–6, every category appears three times. For one equally weighted binary score per trial, the only possible percentages are

| Task | Categories | Trials | Exact score for integer correct count k | Step in percentage points |
|---|---:|---:|---|---:|
| Vowels | 12 | 36 | 100k/36, k from 0 to 36 | 2.7778… |
| Consonants | 20 | 60 | 100k/60, k from 0 to 60 | 1.6667… |

Averaging the **unrounded** accuracies of equally represented categories or of three equally sized passes gives the same arithmetic. Changing the number of talkers, allowing guessing, or changing the difficulty changes response probabilities while leaving these increments intact.

Even allowing ±0.5 percentage point for every score, [34/66 vowels and 31/66 consonants](../results/trials.csv) fall outside those grids. With all 12 listeners the counts are 35/72 and 34/72. At ±0.05 point, [63/66 vowels and 66/66 consonants](../results/grid.csv) fit 100k/24. These tolerances are in percentage points and treat ties generously. A fixed 24-trial score is one candidate. Multiples of 24 contain the same values. Twenty-four trials could balance two presentations of each vowel but could not give equal repetitions of 20 consonants. A trial limit, sampled subset, different software preset, weighting, repeat runs, intermediate rounding, transcription or a mismatched methods description could be checked against the actual export. The number of response buttons alone does not identify the denominator.

The paper cites [TeamHearing](https://teamhearing.org/) with an access date of 22 February 2024. We could not establish the exact build or experiment configuration. The decisive evidence would be the settings, scored trials per run, omissions, restarts, scoring weights and unrounded percent export. A present-day default would be insufficient.

## Spondee SRT

Section II.E.3 specifies four choices, a 24 dB SNR start, −2 dB per correct and +6 dB per incorrect response. The drift −2p + 6(1−p) vanishes at p = .75, consistent with [Kaernbach's weighted staircase](https://doi.org/10.3758/BF03214307). This identifies the target of the step rule. It does not fix a short run's stopping time or estimator.

* Every presented level is even under those fixed steps. A mean of four reversal levels is a multiple of 0.5 dB. It need not be even. All scores meet the half-dB condition, all are integral, and 65/66 are even (67/72 with all listeners). A raw single-level output alone would miss the odd values. The distribution of residues depends on the staircase, response probabilities, boundary handling and rounding.
* Four successive errors all request upward moves. That run can contain at most one change of direction. Four initial errors would end the stated procedure without four reversals. A prior history can supply the necessary reversals, so this is an incomplete rule for some paths. It does not prove any such path occurred.
* The starting level is not specified as a maximum. A 24 dB cap, a value assigned when the target cannot be reached, rounding or a different reversal estimator are sensitivity assumptions. A dated staircase log should show presented levels, answers, reversal flags, bounds, stopping reason and the exported threshold.

## BKB-SIN

Section II.E.7 specifies one A/B pair per condition and describes the unit as dB SNR loss. The [2011 Minimum Speech Test Battery score sheets](https://www.auditorypotential.com/MSTBfiles/MSTBScoreSheet2011-06-20%20.pdf#page=21) show the intermediate SNR-50 pair average. The [Interacoustics instructions D-0140604-A, August 2024, §1.5, Table 2 and Appendix B](https://www.interacoustics.com/images/guides/bkb-sin/D-0140604-A%202024%2008%20Instructions%20for%20Use%20BKB-SIN.pdf#page=8) distinguish that intermediate result from adult SNR loss. This edition postdates the deposit. It supplies a reference protocol, without identifying the edition or equipment used by Berg et al.

An [online scoring guide](https://interacoustics.com/product-support/affinity/bkb-sin) from the same manufacturer also gives the adult conversion. For standard recordings let C be the sum of correct keywords on both lists. One correct keyword earns one point, with four keywords in the first sentence and three in each remaining sentence. At a +21 dB start and 3 dB steps, 21 + 1.5 + 1 gives the 23.5 constant.

| Assumed output | Formula in dB | Pairs 1–8, 31 keys per list | Pairs 9–18, 25 keys per list |
|---|---|---:|---:|
| Pair SNR-50 | 23.5 − C/2 | −7.5 to 23.5 | −1.5 to 23.5 |
| Adult SNR loss | SNR-50 − (−2.5) = 26 − C/2 | −5 to 26 | 1 to 26 if the same reference is used |

The loss calculation uses the adult normal-hearing reference for adult CI users, following the explicit equation and worked example in §1.5. A brief instruction near the front of the same manual reverses the verbal subtraction order. Table 2 labels the norms for pairs 1–8. Section 1.4.3 also permits the shorter pairs for CI users. These are arithmetic ranges, without a claim of equally reliable estimates near the ends. Correct counts cannot be negative. Two completed lists with no correct keywords yield 23.5 SNR-50 or 26 adult loss. A missing or aborted run would need its own rule.

**The same value of 23.5 means zero correct keywords across both lists under SNR-50 and exactly five under adult loss.** All released BKB-SIN scores fit both half-dB grids. In the all-blurred condition 10/11 scores equal 23.5 (11/12 with all listeners). Under the intermediate score, severe impairment could yield a pile-up at the limit. Under the article's stated loss scale, the value is inside the range. Clipping at 23.5 on that scale would require an additional convention. The cluster alone cannot decide between the two. Adding a common 2.5 dB to all values changes levels but cancels in differences, SDs and correlations of changes. Censoring, mixed conventions or condition-specific substitutions can affect them.

Three details affect interpretation.

1. [Sections 1.3–1.5](https://www.interacoustics.com/images/guides/bkb-sin/D-0140604-A%202024%2008%20Instructions%20for%20Use%20BKB-SIN.pdf#page=6) describe split tracks, including a shifted start or manually controlled SNR. The paper reports direct input into one test processor. This does not identify the recordings, relative channel settings or use of a reference offset.
2. [Goehring et al. (2021), speech-in-noise procedure](https://pmc.ncbi.nlm.nih.gov/articles/PMC8128897/), cited as the comparison study, used British BKB lists of 15 sentences, 20-talker babble and adaptive 2 dB steps starting at 4 dB SNR for a 50% sentence threshold. Shared BKB materials do not establish the same scoring algorithm.
3. [Section 1.8, Table 5](https://www.interacoustics.com/images/guides/bkb-sin/D-0140604-A%202024%2008%20Instructions%20for%20Use%20BKB-SIN.pdf#page=15) gives a 95% individual critical difference above 4.4 dB for adult CI users with one pair per condition. The reference setup differs from the paper's direct input. This benchmark concerns individual repeatability. It supplies neither a group test nor a clinical benefit threshold.

Pair IDs, list-level counts, scoring worksheets, reference subtraction, no-response codes and any truncation would resolve the scale question without releasing test sentences.

## EasyQSMD

Section II.E.4 describes a three-interval task at 1 cycle/octave, with 12 trials at each of 10, 11, 13, 14 and 16 dB. The five raw proportions would each be k/12. The reported variable is the modulation depth at which a fitted curve predicts 70% correct. Under an illustrative logistic curve with log odds a + b × depth, that estimate is [log(7/3) − a]/b for b ≠ 0. Small slopes can put the estimate far outside the test range. A guessing floor, lapse rate, alternative link, weighting, slope constraint, rounding or fallback value would change the result.

* In the retained panel, 8 values fall below 10 dB and 37 above 16 dB. The total outside the presented depths is 45/66 (49/72 in the full panel). If they are fitted crossings, they require extrapolation. Twelve equal 22 dB and two equal 23 dB (13 and two in the full panel). A universal hard upper bound of 22 dB is inconsistent with the 23s. Either value as a special code is a hypothesis.
* The [software authors' validation](https://pmc.ncbi.nlm.nih.gov/articles/PMC6776705/) and [EasyQSMD 1.0 page](https://www.ear-lab.org/easyqsmd.html) describe the tool. The validation used two rates, 0.5 and 1 cycle/octave, and six trials per rate and depth. This also gives 60 trials, with 12 per depth only after pooling rates. It reported percent correct. A [later CI study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13253172/) used separate logistic fits at 75%. Neither reference identifies the 2024 fit.
* Obtain counts by depth and rate, the exact fit and target, extrapolation limits, fit failures, rounding and any replacement codes. There is no justified uniform increment for the thresholds. The [earlier SD precision check](../results/precision.csv) tests the released decimal representation separately from the psychometric fit.

## Sound quality and difficulty

Section II.E.8 describes one spoken rating per task after the passage. Quality increases with better sound and difficulty increases with greater effort. The PMC rendering calls the scale ten-point, shows quality endpoints 0 and 10 and prints 1010 at the high end of difficulty. Treating both as 0–10 is an explicit working interpretation. With integer responses this allows 11 values. All raw ratings fit the interpretation, so ties are expected. A copy of the handout would clarify the intended increments and labels.

The [archived z columns](results/standardization.csv) agree to within 6 × 10⁻¹⁵ with each raw column centered and divided by its sample SD across all 72 rows. That transformation preserves ties and individual differences in scale use. The export alone cannot identify when standardization was performed for publication, whether it was recomputed after exclusion or which columns entered a given model.

## Earlier report and notice search

The [2023 ARO MidWinter Meeting abstract book](https://aro.org/wp-content/uploads/2026/02/Abstract_Book_COMBINED_2.20.23.pdf#page=141) lists the same five investigators, six MED-EL adults with 20 anticipated, six program types and four speech outcomes. Search the book for “Effects of Manipulating Channel Interaction on Speech Perception”. This supports an earlier report of a closely related experiment. The preliminary abstract contains no case linkage, final scoring rules or binding analysis plan. Its present archive URL includes 2026.

A title and DOI search for corrections, errata and corrigenda on 26 December 2026 UTC found no linked notice in the accessible [PubMed listing](https://pubmed.ncbi.nlm.nih.gov/39740049/) or [PMC record](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/). The preserved [Crossref record](https://api.crossref.org/works/10.1121/10.0034603) indexed 6 January 2026 has an empty relation field and no update link to a notice. Direct inspection of the [publisher page](https://pubs.aip.org/jasa/article/156/6/4289/3328941/The-relationship-between-channel-interaction) and Crossmark dialog was unavailable in this check. A later or unlinked correction remains possible.
