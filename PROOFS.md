# What the Lean proofs establish

For the 11-listener reconstruction, the public BKB-SIN scores imply a Pearson correlation strictly between −0.168337 and −0.168336. Under the conventional Pearson null reference, the **two-sided probability is between .60 and .64**. The corresponding SRT probability stays below .006. Those statements follow from exact inequalities over the real numbers. The discrepancy for BKB-SIN remains even if floating-point arithmetic and the choice of numerical distribution library are taken out of the calculation.

[Lean proofs](formal/Audit.lean) · [Axiom queries](formal/Check.lean) · [Build checks](verification/formal.sh) · [Verified record](verification/lean.txt) · [Link to the data](verification/check_moments.py)

## Seven endpoint checks

Use the condition numbering in the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11693204/) and the exclusion stated before Table III. The differences are baseline minus all blurred and IGES minus baseline. For each outcome multiply both differences by the positive scale below to get integers. The five inputs to each `pearson11` call are the sums of x, y, x², y² and xy in that order. The [OSF source](https://osf.io/grhsu/) is checked separately using exact rational arithmetic. The two rating rows use the unstandardized columns. A common affine transformation of a rating across all records with nonzero slope gives the same r. Listener-specific or condition-specific standardization can change it.

The intervals below are **strict arithmetic bounds**. They contain the computed statistic for one specified input and model. They do not measure sampling uncertainty. Probabilities are unadjusted.

|Outcome|Scale|Reported r (III.H)|Lean bound on r|Reported p|Lean bound on p|
|---|---:|---:|---:|---:|---:|
|BKB-SIN|10|−.76|(−.168337, −.168336)|.006|(.60, .64)|
|SRT|1|−.80|(−.771169, −.771168)|.003|(.005, .006)|
|Vowels|100|−.46|(−.061766, −.061765)|.138|(.84, .87)|
|Consonants|100|−.26|(−.319097, −.319096)|.424|(.33, .35)|
|EasyQSMD|100|−.45|(−.353450, −.353449)|.144|(.28, .30)|
|Sound quality|1|.19|0 exactly|.546|1 exactly|
|Difficulty|1|−.13|(−.726549, −.726548)|.690|(.011, .012)|

`allSeven` proves that every computed r is more than .01 away from its counterpart in III.H. This allows a full unit at the last displayed place, covering both ordinary rounding and truncation of the final statistic. It does not bound undisclosed changes to the source values. The proof concerns the seven endpoint-specific pairs. It leaves the analysis pooled across measures open.

## From a finite sample to analytical probability bounds

For a common set of n rows, write C(x,y) = n Σxy − Σx Σy. The theorem `centeredCross` shows that this is n times the centered cross-product. Normalize by √[C(x,x)C(y,y)] with positive marginal sums of squares. The theorem `corrFromSums` links this normalization to the five-input calculation for n = 11. For BKB-SIN the scaled inputs are −1090, −195, 116750, 8775 and 18175. They imply C(x,x) = 96150, C(y,y) = 58500 and C(x,y) = −12625. The negative sign is established before squaring in `negativeBounds`.

The distributional premise is the [classical Pearson null law](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html#notes) for independent pairs from a bivariate normal population with zero correlation. Its density is proportional to (1 − z²) raised to the power n/2 − 2. At n = 11 this is 7/2. By symmetry, the two-sided probability is the integral from |r| to 1 divided by the integral from 0 to 1. Lean defines that ratio as `tail11`. The probability law is an assumption. It is especially worth questioning for bounded rating scales, ties and small samples.

Here is how the numerical exclusions work without a floating-point integral. Set t = 1 − z² for z between 0 and 1. For any positive q, the theorem `bracket` proves and integrates these polynomial bounds.

$$
\frac{3q^2 t^4-t^5}{2q^3}
\;\le\; t^{7/2}
\;\le\; \frac{t^4+q^2 t^3}{2q}.
$$

After putting y = √t and clearing positive denominators, the two nonnegative remainders are y⁷(y − q)²(y + 2q) and y⁶(y − q)². The theorems `int3`, `int4` and `int5` verify polynomial antiderivatives. The denominator lies strictly between .426 and .432. Different positive q values tighten each numerator bound. The theorem `tailBracket` handles the uncertainty left by enclosing |r|. Each endpoint theorem checks both inequalities using rational constants. No normality test, multiplicity decision or claim of statistical independence is inferred from these computations.

## What the sign and model checks mean

- **Orientation.** For thresholds where smaller is better, a larger loss and a larger benefit can both be coded positively by reversing both study differences. Theorems `corrScale` and `reverseBoth` show that the correlation is unchanged. A negative correlation therefore associates larger losses with *smaller* benefits under those definitions. Reversing just one difference would change the sign.
- **Shared baseline.** The theorem `sharedBaseline` gives C(B − A, I − B) = C(B,I) − C(A,I) + C(A,B) − C(B,B). If the three off-diagonal terms vanish, positive baseline variation forces a negative cross-product. A baseline-only error orthogonal to both error-free differences subtracts its own scaled variance under `baselineError`. The shared baseline can contribute a negative association. Its actual error variance is unknown.
- **Balanced additive fit.** With identical participant terms, common rows and equal residual totals across conditions, `balancedFit` equates the fitted contrast to the raw difference of means. The theorem `compoundScore` gives one sufficient score equation argument under a common inverse covariance with one diagonal value and one distinct off-diagonal value. Interactions, unequal observation sets or different covariance structures require separate checks.
- **Displayed intervals.** Under a centered interval with nonnegative half-width, `displayedWald` rules out the III.G estimate +6.79 with upper endpoint +0.53 and the III.F estimate −6.61 with lower endpoint −2.71, even allowing .01 error on each displayed value. This check does not identify the intended endpoint, rating scale or estimate.

## Replay and boundaries

From the repository root, with the pinned Lean toolchain and mathlib dependencies provisioned, run the following in Bash. Set `BERG_CSV` to the external CSV path before running the first check.

```bash
set -o pipefail
python3 -BS verification/check_moments.py
bash verification/formal.sh | cmp - verification/lean.txt
```

The first command requires an exported `BERG_CSV` and checks the file hash, the complete 12 × 6 key grid and all 35 scaled sums after the exclusion. The second command can run without participant data. It builds the 41 theorems with Lean 4.36.0, checks the list of queries and each theorem's dependencies, then accepts the BKB-SIN tail above .05 and requires a failure when that inequality is reversed. The only reported axioms are `propext`, `Classical.choice` and `Quot.sound`. See the [pinned dependencies](formal/lake-manifest.json).

Lean verifies the implications of the supplied constants and mathematical premises. File identity, the selection rule, correspondence to the authors' actual analysis, transcription from the published report and applicability of the reference distribution all remain external to the kernel. The checks give no evidence about author intent.

## Extension for the BKB-SIN ceiling

Three additional results in [Audit.lean](formal/Audit.lean) address one specific interpretation of the [full-blur score distribution](integrity/GRID.md). Suppose x is the nonnegative integer deficit in half-dB steps below 23.5 dB. Write S = Σ x and Q = Σ x². Converting the mean and sample SD into constraints on integers is a manual modeling step, independently checked by the [grid solver](integrity/grid.py).

- The mean is 23.5 − S/(2n). Rounding to 23.3 implies 3n < 10S ≤ 5n with positive half-ties rounded up.
- The sample variance is (nQ − S²)/(4n(n−1)). An SD rounding to 0.8 lies between 0.75 and 0.85. At n = 11 the lower bound gives 4(11Q−S²) ≥ 990. At n = 12 even the relaxed closed bounds give 297 ≤ 12Q−S² ≤ 381.48.
- `tickBound` proves Q ≤ bS when every deficit is at most b. `capEleven` proves S = 5, Q = 25 and exactly one nonzero deficit under the stated integer inequalities. `capTwelve` proves inconsistency at 12 even with inclusive boundaries.

This implication depends on the 23.5 ceiling. It does not apply to an upper limit of 26 for adult SNR loss. The [224 distributions under that reading](integrity/results/grid_bkb.csv) are counted computationally. The formal proof does not infer the scoring convention, data provenance, participant identity or actual trial responses.
