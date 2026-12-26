# Reproduction guide

Run commands at the repository root in Bash on Linux. Use a clean checkout. The verifier compares a complete SHA-256 inventory before and after execution. Put downloads, logs and environments **outside** the checkout. It ignores .git, .lake, .venv and Python cache directories. The verifier makes no data requests. Lake needs its dependencies provisioned. The [reference environment](verification/environment.txt) identifies tested versions.

## 1. Aggregate checks without downloads

```bash
python3 -BS verify.py --core
```

Python 3.12 or later is sufficient. This checks file integrity, internal Markdown destinations, evidence rows, seven moment identities, trigonometric Pearson tails, permutation totals, and the stored workbook against aggregate inputs. It uses the identity obtained by substituting z = sin(θ) into the integral in [the proof notes](PROOFS.md). The core reads released summaries and formula caches. It cannot validate the source scores or run Lean.

## 2. Score-level reanalysis

Install CPython 3.14.4, R 4.5.2 with Rscript, Git and a standard Linux shell environment. Use the pinned numerical and plotting packages. The [version 1 score file](https://osf.io/download/56rfj/) is held separately. Follow the source provider's terms and protect participant information. A file saved through a spreadsheet editor may change bytes.

```bash
set -eu
python3.14 -m venv ../berg-env
. ../berg-env/bin/activate
python -m pip install -r requirements.txt
mkdir -p ../berg-input
curl --fail --location https://osf.io/download/56rfj/ -o ../berg-input/speech.csv
export BERG_CSV="$(realpath ../berg-input/speech.csv)"
python -B verify.py --csv "$BERG_CSV"
```

The verifier checks the pinned byte hash before analysis. It runs Python and R in a temporary working directory. All 302 values from the independent R computation must agree with Python within absolute 10⁻¹⁰ or relative 10⁻⁹ tolerance, along with label checks and model comparisons. Main-sample summaries are published. Temporary n = 12 totals used in comparison are excluded. The script regenerates 37 results files and 37 figure assets and compares bytes. Other architectures, libraries or fonts may change numerical strings or renderer output. Inspect differences before attributing them to a statistical cause.

## 3. Source collation, Lean and live workbook

For the complete reference run, place the external documents under their exact filenames in [data/sources.csv](data/sources.csv). Each row gives the source URL. Save the article's PMC HTML rendition as `archived.html`, including the tables and figure links. Use authorized source pages. Access interstitials are not article copies. The listed HTML and JSON hashes describe the audit snapshots. The comparison uses semantic fields for these changing resources and byte hashes for the score file and five JPEGs. New markup or an updated registry will need review. The scoring, proofs and workbook can be verified without the external article bundle by omitting `--sources`.

With elan installed, provision the [pinned project](formal/lake-manifest.json) and the mathlib cache. Provide a working `soffice` executable. The reference run used pre-provisioned, revision-matched mathlib and dependency caches in a fresh local Lean project. A first installation may require network access.

```bash
(cd formal && lake exe cache get)
python -B verify.py --csv "$BERG_CSV" --sources ../berg-input --full --office
```

Each optional flag has a specific scope.

| Option | Additional verification |
|---|---|
| `--sources DIR` | Check [source text, metadata and registry](verification/source.txt). If no CSV is supplied, use speech.csv in DIR. |
| `--full` | Run the [Lean build](verification/formal.sh), inspect every dependency report, require a true example to elaborate and its reversed inequality to fail. Compare the [Lean transcript](verification/lean.txt). |
| `--office` | Clear formula caches on nine disposable copies and force recalculation. Check the [spreadsheet transcript](verification/workbook.txt) including eight input challenges. |

For a proof-only test use `bash verification/formal.sh`. For a spreadsheet-only test use `python3 -BS analysis/check_workbook.py --office`. The workbook can be recalculated with public software. Its optional authoring script requires a private rendering package. No native Microsoft Excel test was performed. See [workbook controls](workbook/WORKBOOK.md).

## What to inspect when a check fails

| Component | Generated evidence |
|---|---|
| [inputs](analysis/inputs.py), [audit](analysis/audit.py) | Key grid, exclusion, Table III matching, integer moments, endpoint correlations, paired tests, regional comparisons, alternative conditions and scoring precision |
| [sensitivity](analysis/sensitivity.py), [pooling](analysis/poolcheck.py) | Assignment counts, sign orientation, shared variance, perturbations, prediction, two pooling deletion conventions and person-specific standardization |
| [models](analysis/models.py), [diagnostics](analysis/diagnostics.py) | REML, interval readings, covariates, deletion ranges, grid checks, leverage and second sign-flip computation |
| [R](analysis/independent.R), [comparison](analysis/compare.py) | Separate transcription and analysis, numeric bridge for n = 11 and 12, fixed effects and uncertainty checks |
| [controls](analysis/controls.py) | Reordering and relabeling invariance, malformed panels and fields, altered file hash, changed r, p, measure and sum |
| [figure generator](analysis/atlas.py) | Nine sets of PNG, SVG, PDF, CSV plus one combined PDF |
| [exact sum bridge](verification/check_moments.py) | CSV to the 35 Lean literals via exact decimal fractions, with independent file and key checks |

[Claims](claims.csv) use D for provenance and scoring, H for correlation interpretation, A for outcome-level conclusions, R for the seven endpoint checks and I for the geometry of 39 printed intervals. An I-row verdict concerns centering and containment only. One matching midpoint does not establish that a p value or model is correct. Each row points to an evidence file. Language and interpretation remain reviewable judgments.

Do not use `--manifest` when verifying a release. It is a maintainer action that explicitly replaces the local checksum list after a reviewed change. For publication, use a new clone, run the three optional checks together, run `git fsck --full`, and require an empty `git status --porcelain`. Cite the Git revision alongside the source file hash.

## Independence and limitations

This audit was produced with OpenAI Codex, including parallel coding and critical review. Independent implementation here means separate code paths, direct CSV imports and separate transcription where documented. The programs share the same data and statistical questions. No independent human review, contact with the study authors, clinical validation or endorsement by the journal is implied. The [protocol](PROTOCOL.md) records prior exposure to the discrepancies and the [counterreview](COUNTERREVIEW.md) includes plausible explanations favorable to the paper. Corrected versions should retain the versioned evidence and explain which conclusions changed.

## Reference clean run

The [clean-clone transcript](verification/clean.txt) ends with the revision tested. That revision contains the analysis and deliverables before this transcript was attached. The run used a fresh checkout with no built Audit module, an empty home directory except for a font-cache directory, the shared toolchain and pinned mathlib cache, an external source directory and all three optional checks. Git object verification passed and the working tree remained clean. Attaching the transcript and updating its documentation and manifest do not change the numerical or formal artifacts.
