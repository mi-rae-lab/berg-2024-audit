# Reanalysis methods

The [protocol](PROTOCOL.md) records what was already known. This is a retrospective audit. We report the tests that help the article as well as those that raise questions. Comparisons of new estimators and search results are exploratory. No clinical threshold or equivalence margin was chosen after seeing the scores.

## Units and subtraction

One independent unit is a listener. The data form a complete 12 × 6 panel keyed by participant and condition. The primary reconstruction retains 11 after the stated exclusion. A second analysis keeps all 12. The condition order in II.D is also checked against all assignments using a tolerance of half a last decimal unit on each of 84 labels. Only the selected mapping is used for inference. Conditions are not parallel treatment arms.

Let B denote baseline, A all electrodes blurred and I image-guided electrode selection. Section III specifies X = B − A, Y = I − B. Higher scores are better for vowels, consonants and sound quality. Lower scores are better for both noise thresholds, EasyQSMD and difficulty. Let s equal +1 in the first group and −1 in the second. Loss = sX and gain = sY. Pearson r is unchanged because both columns receive the same sign. All seven tasks thus predict a **positive** sign for the particular interpretation “more loss accompanies more gain.” This convention matters more than whether a single two-sided test crosses .05.

[Paired contrasts](results/paired.csv) retain program minus baseline on the original scale. Figures B, C and E display change toward better performance as positive. Counts of better and worse use strict inequalities. Ties complete the row to 11. Differences in means and correlations of changes answer separate questions.

## Pearson checks and assignment tests

[Endpoint estimates](results/correlations.csv) include ordinary two-sided Pearson p under independent bivariate-normal pairs with zero correlation, approximate pointwise 95% Fisher intervals and rank agreement with asymptotic Spearman p. Fisher standard error is 1/√(n−3) on the atanh scale. Ties, small samples and bounds make the nominal approximations uncertain. The [display test](results/display.csv) takes the full range of p allowed by |r| ± .005 and checks intersection with the printed p ± .0005 at each n. This treats half-unit ties generously. It does not require the scores. The [exact-moment path](PROOFS.md) independently bounds the 11-person statistics.

The [endpoint permutation tests](results/endpoint_permutation.csv) reassign the whole Y column to X at fixed marginal distributions. The statistic is |r|. All 11! labelled permutations count, including ties and the observed allocation. With integer scores after rescaling, centered sums of products order the possible correlations exactly. Split 11 rows into 5 and 6, enumerate which 5 columns go left, compute all two sets of partial sums and count pairs in both tails by binary search. A second [subset recursion](analysis/sensitivity.py) verifies the [counts for four tasks](results/permutation.csv). The split algorithm is also tested against direct enumeration with ties. The reference requires exchangeability under independence. Common-baseline noise can violate that null even in the absence of meaningful response heterogeneity.

For each [pooled calculation](results/poolcheck.csv), reassign a listener's **entire seven-task Y vector** as one block. This preserves dependence across outcomes and counts 11! or 12! assignments. For grand-centered matrices U and V, the reassigned r is the sum of selected entries of UVᵀ divided by the product of Frobenius norms. Its permutation mean can differ from zero because each task retains its offset. The preferred two-sided tail uses distance from that permutation mean. We also supply the absolute-r tail and an intentionally naive independent-row p. Counts from floating-point matrices agree across tolerances 10⁻¹⁴ to 10⁻¹². Endpoint counts use integer arithmetic.

| Construction, 11 listeners | r | Naive p | Block p around assignment mean |
|---|---:|---:|---:|
|Stack raw differences | −.05545 | .63194 | .21301 |
|Replace ratings with deposited Z columns | −.06170 | .59400 | .21815 |
|Orient raw differences for loss and gain | −.15295 | .18418 | .21301 |
|Standardize each change separately within task and stack | −.34291 | .00227 | .00351 |
|Orient standardized changes and average within listener | −.32836 | .32420 | .33707 |

In row four, equal sample sizes make r the arithmetic mean of seven correlations. Row five correlates two composite scores with one pair per listener. Fixed units and weights would need prior justification. [Initial pooling diagnostics](results/pool.csv) hold scales fixed when deleting a listener. The final [refitted diagnostics](results/poolcheck.csv) recompute change standardizations in each retained sample. Deposited rating Z values remain fixed by definition.

## Condition effects and uncertainty

- Paired means use paired t intervals and two-sided tests with 10 df. They assume independent listeners and approximately normal differences. The [sign-flip check](results/signs.csv) uses the absolute sum over all 2,048 sign patterns. It is repeated with integer arithmetic. It assumes sign symmetry or a valid exchangeable assignment under the null. The actual randomization log is unavailable. The deletion columns refit the paired t test after each single removal.
- Holm adjustments sort the p values, multiply by the number of hypotheses remaining, take cumulative maxima and truncate at one. Families are seven endpoint correlations per method, seven contrasts for one program, 35 baseline comparisons per method, three regional gap contrasts, or 105 condition-by-moderator coefficients. These are distinct sensitivity choices. They do not adjust all analyses in this repository jointly or describe a multiplicity plan used in the paper. All intervals shown are pointwise.
- To compare tasks directly, compute vowel minus consonant percentage points for the same listener under each regional program, then subtract two such gaps. This [paired interaction](results/regional.csv) avoids interpreting a difference between individual significance decisions as evidence of different effects. Different task difficulties, ceiling effects and scoring rules constrain interpretation.

## Reconstructing the mixed models

The paper names lme4, condition, age, sex and three modifiers. Details of random terms, estimator, scaling, tests and inferential software are incomplete. We implement a balanced Gaussian random-intercept model with independent homogeneous residuals, restricted maximum likelihood (REML), baseline reference and age and binary sex as fixed effects. The additive fit has no interactions. The combined fit includes main effects and condition interactions for all three modifiers, centered at retained means. The dose-only fit includes only the planned deactivation count as a modifier. Coding is additive in the continuous predictors. These are working models. No claim of recovering the original fit is made.

For n listeners and k = 6 programs, H contains an intercept and centered modifiers. F adds age and sex. Decompose each outcome matrix into its row means multiplied by √k and its row-centered residuals. On the first space regress on F. On the second regress on H with k−1 independent Helmert directions. If F and H have f and h columns, divide residual sums of squares by n−f and (n−h)(k−1) respectively to obtain between and within eigenvalues. The random-intercept variance equals (between − within)/k. When this is negative, set it to zero and pool both sums of squares and degrees of freedom. The [Python implementation](analysis/models.py) checks the coefficients against direct dense generalized least squares.

The variance of each baseline contrast for a given term is 2 times the within eigenvalue times the corresponding diagonal of (HᵀH)⁻¹. We report normal 95% Wald limits and two-sided t tests using the within df when interior. For the combined difficulty fit the pooled t(40) is an approximate boundary diagnostic. R omits those five inferential comparisons. No variance-component selection uncertainty is included. Centering yields raw mean contrasts in this complete design. The [separate R model matrix](results/r_models.csv) includes uncentered fits where condition main effects are evaluated at zero distance, angle and count, well outside the design.

[Model contrasts](results/models.csv) · [REML estimates](results/reml.csv) · [Age and sex](results/covariates.csv) · [Interaction grid](results/interactions.csv) · [Dose in raw units](results/dose.csv) · [Rescaling and deletions](results/scaled_dose.csv)

Age is displayed per year and per sample SD across the 66 retained rows. The latter is a scaling hypothesis, with only 11 independent listeners. The additive sex slope compares code 2 with 1. Between-person t tests use n−3 df. For deactivation count we report both a per-electrode estimate and a multiple of the repeated-row SD. Rescaling a predictor changes the coefficient and SE by the same factor.

## Coupling, perturbation and prediction

The [covariance decomposition](results/decomposition.csv) follows by bilinearity. The two changes share a baseline with opposite signs. To illustrate the identification problem, treat the empirical covariance matrix V of (B,A,I) as fixed. Suppose only B contains independent additive error with variance h. The residual covariance V − h e₁e₁ᵀ must be positive semidefinite. For positive definite V the largest permissible h is 1/(V⁻¹)₁₁, also the residual sample variance of B regressed on A and I with denominator n−1. Both calculations agree. Use the [scenario curve](results/coupling.csv)

    r(h) = (Cov(X,Y) + h) / sqrt((Var(X) − h)(Var(Y) − h)).

These are hypothetical moment constraints. They estimate neither test reliability nor an error-free population correlation. Correlated errors, uncertain moments and condition-dependent noise can change the range.

The [perturbation bounds](results/rounding.csv) allow every original B, A and I score to move by at most δ in its units. Centering is a contraction. Each centered difference vector can move by at most 2√n δ in Euclidean norm. If this radius is below the vector norm, the maximum angular change is bounded by arcsin(radius/norm). Add both changes to form a conservative interval about arccos(r), clip to [0,π] and take cosine. Otherwise return the full range. These numerical outer bounds may include unattainable values. For the two EasyQSMD SDs we [enumerate all corners](results/precision.csv) because the sample SD is a convex norm of centered observations and a maximum over a box occurs at a corner.

[Prediction checks](results/prediction.csv) leave out one person at a time, fit ordinary least squares on the other ten and predict signed IGES gain. Benchmarks are zero, the training mean, loss alone, baseline alone and both predictors. Positive agreement means binary agreement for gain strictly above zero versus all other values. A rank-deficient training fold suppresses the entire model score. We report RMSE and MAE without choosing a metric after model selection. With only 11 cases, strongly overlapping training sets and a target containing baseline, this is an internal diagnostic. Clinical prediction requires a separate cohort, a defined utility threshold and an independent target measurement.
