# Sources and sample reconstruction

The subject is Katelyn Berg, Ray Goldsworthy, Jack Noble, Benoit Dawant and René Gifford, “The relationship between channel interaction, electrode placement, and speech perception in adult cochlear implant users,” *Journal of the Acoustical Society of America* 156(6), 4289–4302 (2024). [DOI](https://doi.org/10.1121/10.0034603) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/39740049/) · [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) · [Crossref](https://api.crossref.org/works/10.1121/10.0034603)

## Evidence checked on 26 December 2026

- The numerical reference is the PMC HTML rendition, with its five linked JPEGs. We consulted the accessible text and used a saved PMC capture for deterministic extraction. The hash in the [source list](data/sources.csv) identifies that capture. A live page can have different navigation or markup. We did not independently collate the publisher's typeset PDF. A missing minus or a display defect could enter at several stages. Findings about typography refer specifically to PMC.
- The article reports receipt on 20 May 2024, revision on 5 November, acceptance on 18 November and a December issue. A title and DOI search and a check of the retrieved Crossref record did not identify a linked correction. The Crossref record itself had an index date of 6 January 2026. This limited search cannot rule out a later notice, correspondence or a corrected version elsewhere.
- The data availability statement points to the [OSF project](https://osf.io/grhsu/) ([DOI](https://doi.org/10.17605/OSF.IO/GRHSU)). The [public OSF Storage listing](https://api.osf.io/v2/nodes/grhsu/files/osfstorage/) returned one CSV. The [version history](https://api.osf.io/v2/files/66045581eb56f001738a3c36/versions/) showed version 1 dated 27 March 2024, 17:21:05 UTC, before manuscript receipt. The [download](https://osf.io/download/56rfj/) is **spectral blurring speech data.csv**, 6,210 bytes, UTF-8 with BOM. The downloaded SHA-256 agrees with the provider digest.

```text
12e5319b4c31b07854dcf3688103b7fcffd8bac5cf0a1234049d2900f2adff3e
```

The release contains participant-by-program scores. Individual trials, TeamHearing logs, psychometric fits, order assignments, CT inputs, programs, fitted objects and the authors’ analytic script were unavailable in that listing. We can recompute score-level effects and check internal constraints. We cannot reconstruct raw trial scoring, randomization, image processing or the latent perceptual effect. The OSF project metadata had no project license specified. Source files, contact details and individual records are excluded from this repository. Small-sample aggregates should still be treated with care. See the [registration comparison](REGISTRATION.md).

## Connecting the tables, data and graphics

| Source | Independent check | Implication |
|---|---|---|
| Tables I and II | Age, coded sex, mean electrode distance, insertion angle and deactivation count were compared across 12 cases. 59 of 60 fields agree to displayed precision. One insertion angle differs by 0.01°. | Consistent linkage with one precision issue. No CT reconstruction. |
| II.C–E | Tasks and conditions randomized according to the paper. Participants blinded, tester aware. Acute listening with no adaptation. | No trial-order column to check carryover or masking. |
| II.D and Fig. 1 | Programs 1–6 are baseline, apical, middle, basal, all blurred and IGES. The schematic groups electrodes 1–4, 5–8 and 9–12 and illustrates possible deactivations. | The numeral 12 in the schematic concerns electrodes. The abstract lists programs in a different order. |
| Opening of III | The report excludes participant 12 for very deep insertion before all analyses. Both the numbered case and the unique maximum angle give the same exclusion. | Main n = 11, sensitivity n = 12. The actual analytic subsets remain unconfirmed. |
| Table III | All 42 means and 40 of 42 sample SDs agree with the 11-case panel. At 12 cases 17 of 84 entries match allowing either direction on ties. Of 720 global condition assignments at n = 11 only the stated order attains 82, with 61 next. | Strong positive control for the sample and condition mapping. |
| Figs. 2–5 | Visual inspection found N = 12 in each A–G panel across the four figures. Fig. 2 displays the excluded case too. Figs. 3–5 concern distance, insertion angle and deactivation count. | Twelve cases could have been plotted for context while tests used fewer. A panel label cannot settle which rows entered a test. |
| III.A–H | All 39 printed coefficient sets, 8 correlation pairs and 84 Table III numbers were checked against markup. A separately written R analysis transcribed Table III, H and 24 printed condition coefficients. | Extraction tests the numbers. Assignment of terms and substantive interpretation still require reading. |

[Figure 1](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c452/11693204/29438c520bc1/JASMAN-000156-004289_1-g001.jpg) · [Figure 2](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c452/11693204/43e9890bb7f2/JASMAN-000156-004289_1-g002.jpg) · [Figure 3](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c452/11693204/1fc62c461eb0/JASMAN-000156-004289_1-g003.jpg) · [Figure 4](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c452/11693204/5a307a6a5e23/JASMAN-000156-004289_1-g004.jpg) · [Figure 5](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c452/11693204/57af019cc022/JASMAN-000156-004289_1-g005.jpg)

[Extraction code](analysis/source.py) · [Source log](verification/source.txt) · [Input dictionary](data/README.md) · [Machine-readable evidence](claims.csv)
