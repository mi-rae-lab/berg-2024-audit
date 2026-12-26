# Retrospective audit protocol

26 December 2026. Study DOI [10.1121/10.0034603](https://doi.org/10.1121/10.0034603). The question is whether acute spectral blurring identifies listeners who benefit from image-guided electrode selection (IGES), and what remains of the separate condition and electrode-placement claims. The study used six programs in the same participants.

## Knowledge before this record

This is a post-publication investigation. The screening that motivated selection already revealed mismatched coefficients and intervals, a sign question, data for 12 listeners, and discrepant correlations including BKB-SIN near −.168 instead of −.76. We had seen the article, the OSF release, matching noise-task moments and both 11- and 12-person noise-task checks. Parallel work had begun on the ledger, Excel design, Lean, and an independently implemented R reconstruction. First-pass R summaries and exact moments were already known. This protocol records scope before integration and further sensitivity analyses. It carries no claim of blind selection or preregistration.

## Estimands

1. Verify the deposited CSV by SHA-256. Require complete unique person-by-condition keys. Infer the condition order from all 720 assignments against Table III. Study analysis excludes participant 12 as in the opening of §III. Keep its sensitivity analysis separate. Never commit the participant file.
2. B represents baseline, A full spectral blurring and I the IGES condition. Recompute all seven Pearson correlations of B−A with I−B from the matched scores, with two-sided p values. Compare the published pairs with displayed precision. Check the scale of the two subjective ratings and possible pooled calculations. Treat the person as the independent unit. Report both strong results and failures to reproduce.
3. Estimate separate within-person changes and distinguish a loss under blurring from a gain under IGES. Reconstruct models whose design is specified, state any extra assumptions, separate additive from moderated effects and test plausible alternatives. Check regression signs, interval centers, tests, scale and multiplicity. A difference from one working model does not identify the authors' implementation.
4. Examine omissions, alternative definitions, common-baseline coupling, measurement error, validation and uncertainty. Additional searches, corrections and models are exploratory. Do not optimize a contrast and then treat its test as planned.
5. Separate published evidence, conditional inferences, exact arithmetic and unknowns. Require independent programming in Python and R, executable counterchecks, a Lean build with axiom reporting and a negative control, formula checks, graphic regeneration and clean-clone replay. Release code and aggregates only. Record failed checks, corrections and irreducible uncertainties.

The study and its authors are entitled to alternative explanations. No inference about intent, misconduct or clinical programming decisions is part of this work. See [method precedents](PRECEDENTS.md).
