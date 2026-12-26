# What can the public Berg scores establish?

[Study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) · [OSF project](https://osf.io/grhsu/) · [Retrospective protocol](PROTOCOL.md) · [Original analysis](../README.md) · [Reproduction](../REPRODUCIBILITY.md) · [Verified run](../verification/integrity.txt)

**The score file gives no basis for attributing manipulation or random generation to the investigators.** There is a reproducible mismatch between several scores and the simplest reading of the stated scoring rules. There is also evidence of coherent repeated measurements. The public data stop at one score per listener, program and outcome. They cannot authenticate individual trials or identify how an unexplained value entered the file.

The analysis covers all 12 listeners, 6 programs, 7 outcomes and two derived columns. We use 11 listeners for the article's stated analysis, then include everyone. No individual records, fitted responses, reconstructed score vectors or replacements are distributed. The additional tests were chosen after the original audit. Passing a check means consistency under named assumptions. Failing one identifies a constraint or model that does not fit.

![Score grid compatibility, mean correlations and the importance of the BKB-SIN scoring rule](results/overview.png)

[Vector graphic](results/overview.svg) · [A. Grid counts](results/denominators.csv) · [B. Listener shuffles](results/randomization.csv) · [C. Conditional BKB-SIN model ranges](results/bkb_sensitivity.csv)

## What deserves the most weight?

**The clearest discrepancy concerns the identification percentages.** On an equal-weight interpretation of the stated 36 vowel and 60 consonant trials, 34/66 and 31/66 scores miss their grids even with ±0.5 percentage point tolerance. Independently, five of the twelve printed means cannot follow from exact percentages on those grids at n = 11. The mismatch is too large for ordinary rounding of each final percentage alone. Other denominators, omitted trials, weighting, intermediate rounding or a different export could change the constraints. Twenty-four trials approximate many scores, but do not establish what was administered.

**The most striking repetition depends on the BKB-SIN scale.** Under full blurring 10/11 values equal 23.5 dB. On the intermediate SNR-50 scale this is the upper endpoint. The published mean and SD force those ties there. On the article's stated adult SNR loss interpretation, 23.5 is internal to the scale. Standard sentence models struggle to reproduce that concentration under the latter interpretation. A common reference shift cannot explain the [reported change correlation](../results/correlations.csv). The published r is −.76 and the score-level result is −.168. Missing list totals and no-response conventions matter more here than further tests of decimal digits.

**The data retain listener structure.** No identical seven-score rows or 42-score listener profiles were found. Repeated-listener associations, especially consonants and EasyQSMD, are difficult to reproduce by independent draws with fitted program margins. A shared listener component makes comparable alignment plausible. This distinguishes two simple mechanisms. A correlated synthetic process could do the same. The label shuffles cannot assign a probability to either origin.

**Reported precision and fitted thresholds deserve separate checks.** The 84 within-listener EasyQSMD terminal-digit ties include 81 pairs ending in zero hundredths. Conditioning on the positions of the zeros leaves ordinary agreement among other digits. A regression threshold can extend beyond the tested depths. Of 66 thresholds, 45 do. The inferred changes depend on treating these extrapolations as numerical observations. SRT scores meet a necessary half-dB constraint, but almost all are even integers. The simulated staircase needs further assumptions about how a run ends and how its threshold is recorded.

## Ten checks and where to inspect them

| Question | Evidence | Main limit |
|---|---|---|
| 1. GRIM mean feasibility | [Integer sums](GRID.md) and [prior rounding](results/grid_trials.csv) | Requires a specified trial grid |
| 2. GRIMMER-style variance and joint feasibility | [2,352 combinations](results/grid.csv) and [controls](results/grid_controls.csv) | SD convention and rounding matter |
| 3. SPRITE-style reconstruction | [Independent iterative search](results/sprite.csv) and [BKB-SIN counts](results/grid_bkb.csv) | 41 of 42 pairs on the released grids admit multiple distributions at n = 11 |
| 4. Copies and near matches | [Pair census](results/matches.csv) | Cannot exclude edited copies |
| 5. Last digits | [Histograms](results/digits.csv) and [precision follow-ups](results/precision_test.csv) | Limited by score steps, zeros and clipping |
| 6. Increments and residuals | [Changes](results/changes.csv) and [panel tests](PANEL.md) | No chronological sequence is available |
| 7. Covariance | [Within-program, between-listener and residual results](results/covariance.csv) | Few independent listeners |
| 8. Generating mechanisms | [Assumptions and counterexamples](MODELS.md) and [simulation tails](results/generative.csv) | Fitted margins and retrospective selection |
| 9. File integrity and history | [Version check](history.py), [precision](results/precision.csv) and [derived fields](results/standardization.csv) | No pre-upload trail |
| 10. Actual test constraints | [Methods and manuals](MEASUREMENT.md), [fitted and adaptive tasks](SCORING.md) and [effect sensitivity](results/impact.csv) | Missing software configuration and trial logs |

## Source chain

On 26 December 2026 UTC the [project metadata](https://api.osf.io/v2/nodes/grhsu/), [storage listing](https://api.osf.io/v2/nodes/grhsu/files/osfstorage/), [version endpoint](https://api.osf.io/v2/files/66045581eb56f001738a3c36/versions/) and [public activity log](https://api.osf.io/v2/nodes/grhsu/logs/) yielded a single OSF Storage CSV, one file version and four visible activity entries. All events below have the same date, 27 March 2024, in UTC.

| Time | Public record |
|---|---|
| 17:15:46 | Project created |
| 17:21:05 | File added |
| 17:22:29 | Project made public |
| 17:22:45 | External identifiers added |

The [current download](https://osf.io/download/56rfj/) and [version 1 request](https://osf.io/download/56rfj/?version=1) returned the same 6,210 bytes. The SHA-256 matched the OSF listing and the [prior audit](../SOURCES.md). A download service could ignore the version parameter. The provider history is an additional check. The visible upload precedes manuscript receipt on 20 May 2024. It cannot date the measurements, recover edits before deposit or serve as a prospective analysis plan. See the [registration assessment](../REGISTRATION.md) and [earlier abstract comparison](MEASUREMENT.md).

The file contains numerical fields, no formulas and no spreadsheet object model. It cannot reveal workbook properties, hidden sheets, recalculation, software random seeds or response timing. No raw audio, randomization records or participant-level trial logs were inferred. The [audit workbook](../workbook/WORKBOOK.md) is our independent check of the original analysis. It is separate from the source file and from these additional diagnostics.

## Evidence that could resolve the open questions

The most informative existing records would be per-task scored denominators and exclusions, software build and export precision, BKB-SIN list IDs and correct counts, SRT tracks with reversal and stopping flags, EasyQSMD counts by depth and fitting rules, and the analyzed differences used in §III.H. Aggregate scoring documentation or an executable transformation could resolve several questions without releasing new participant identifiers. This review used public records only.
