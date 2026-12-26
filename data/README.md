# Input dictionary

[PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) and [OSF data](https://osf.io/grhsu/).

* The [endpoints](endpoints.csv) follow Table III column order. Letters refer to the condition sections. All r and p labels come from III.H. The overall r and p were −.33 and .001.
* [Table III](table3.csv) records each published mean followed by its sample SD, separated by one space. Condition codes follow the numbered list in the procedures and the figure legends. Apical, middle, basal and all refer to progressively different **locations** of blurring. Number 6 is the image-guided electrode selection program.
* [Coefficient labels](coefficients.csv) transcribe all explicit coefficient, interval and p tuples from III.A–G in reading order. En dashes between limits are separators. We store the visible magnitude of the second limit and test both signs where the typography could obscure a minus. No unreported regression coefficients are imputed. A printed less-than sign is retained. IGCIPx5 denotes the all-blurred interaction with the number of deactivations.
* In the external CSV, PARTICIPANT and CONDITION jointly identify a record. MBAR, AID and IGCIP index distance, insertion angle and number of deactivations. The file contains one outcome per task and program. We use the archived global rating z scores only for the labelled sensitivity runs. Participant data are external.
