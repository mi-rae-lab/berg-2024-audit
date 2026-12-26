#!/usr/bin/env Rscript
# Independent aggregate check of Berg et al. (2024), DOI 10.1121/10.0034603.
# From the repository root, with BERG_CSV pointing outside the repository:
# Rscript analysis/independent.R
# Uses only R and its standard packages. No observations are written.
options(contrasts = c("contr.treatment", "contr.poly"), OutDec = ".", digits = 15)
infile <- Sys.getenv("BERG_CSV")
if (!nzchar(infile) || !file.exists(infile))
    stop("Set BERG_CSV to the original downloaded CSV before running.")
d <- read.csv(infile, fileEncoding = "UTF-8-BOM")
outcomes <- c("SRT","VOWELS","CONS","BKBSIN","QSMD","SOUNDQUALITY","DIFFICULTY")
z_names <- c("ZSOUNDQUALITY","ZDIFFICULTY")
measures <- c(outcomes, z_names)
traits <- c("AGE","SEX","MBAR","IGCIP","AID")
stopifnot(all(c("PARTICIPANT","CONDITION",traits,measures) %in% names(d)),
          all(vapply(d, is.numeric, logical(1))), all(is.finite(as.matrix(d))),
          nrow(d) == 72L, setequal(d$CONDITION, 1:6),
          all(table(d$CONDITION, d$PARTICIPANT) == 1L),
          nrow(unique(d[c("PARTICIPANT",traits)])) == 12L,
          sum(d$AID == max(d$AID)) == 6L,
          all(d$PARTICIPANT[d$AID == max(d$AID)] == max(d$PARTICIPANT)))
for (z in z_names) {
    stopifnot(max(abs(d[[z]] - scale(d[[substring(z,2L)]]))) < 1e-12)
}
d <- d[order(d$PARTICIPANT, d$CONDITION), ]

# Independent transcription. Table III is in the order baseline, apical,
# middle, basal, all blurred, IGES (II.D). Columns follow outcomes above.
tab_mean <- rbind(
    c(-3.8, 71.6, 69.7, 13.4, 16.1, 8.1, 3.0),
    c( 0.4, 62.9, 68.9, 13.9, 15.1, 7.7, 3.0),
    c( 0.9, 50.4, 68.6, 19.4, 16.8, 5.6, 6.1),
    c(-3.4, 75.3, 58.3, 12.5, 16.3, 6.6, 4.5),
    c(21.1, 23.5, 28.4, 23.3, 18.7, 1.5, 9.8),
    c(-3.8, 71.6, 69.3, 11.6, 15.7, 8.1, 2.2))
tab_sd <- rbind(
    c(9.0, 11.3, 18.4, 2.8, 5.1, 1.2, 1.5),
    c(9.8, 21.0, 22.1, 3.3, 5.7, 1.3, 1.3),
    c(10.1, 13.2, 15.9, 2.7, 4.1, 2.2, 2.3),
    c(7.0, 11.3, 13.4, 4.4, 4.9, 2.3, 2.7),
    c(4.1, 8.8, 14.5, 0.8, 5.2, 1.0, 0.4),
    c(3.4, 20.5, 14.5, 2.9, 4.6, 1.4, 1.1))
# Section III.H. The final element is the reported across-measures value.
reported <- cbind(r = c(-.80, -.46, -.26, -.76, -.45, .19, -.13, -.33),
                  p = c(.003, .138, .424, .006, .144, .546, .690, .001))
rownames(reported) <- c(outcomes, "pooled")

# Condition coefficients stated in Sections III.A-G. Missing entries were
# not given numerically. Rows correspond to condition codes 2 through 6.
published_beta <- rbind(
    c(NA, -8.71, NA, NA, NA, NA, -.03),
    c(NA, -21.21, NA, 6.04, NA, -2.43, 3.07),
    c(NA, 3.71, -10.97, NA, NA, -6.61, 1.43),
    c(24.82, -48.11, -40.90, 9.95, 2.53, -6.61, 6.79),
    c(-.09, .0007, .02, -1.73, -.46, .03, -.84))
colnames(published_beta) <- outcomes
primary <- checks <- extra <- models <- list()
add <- function(key, value, ref = NULL, digits = NULL) {
    stopifnot(is.finite(value), length(value) == 1L, is.null(primary[[key]]))
    primary[[key]] <<- unname(value)
    if (!is.null(ref)) {
        # Include either rounding convention at an exact half-unit tie.
        matched <- abs(value - ref) <= .5 * 10^(-digits) + 1e-12
        checks[[key]] <<- data.frame(key, printed = sprintf("%.*f", digits, ref),
                                     computed = unname(value), matched)
    }
}
record <- function(tag, x) {
    stopifnot(!anyDuplicated(names(x)), all(is.finite(x)))
    keys <- paste(tag, names(x), sep = ".")
    stopifnot(!any(keys %in% names(extra)))
    extra[keys] <<- as.list(unname(x))
}
pair <- function(a,b) {
    z <- cor.test(as.vector(a), as.vector(b), method = "pearson",
                  alternative = "two.sided")
    c(r = unname(z$estimate), p = z$p.value)
}
# Range of two-sided Pearson p values allowed by a rounded printed r.
compatibility <- function(label, size) {
    r <- abs(reported[label,"r"])
    p <- reported[label,"p"]
    pv <- function(z) 2 * pt(-z * sqrt((size - 2)/(1 - z^2)), df = size - 2)
    lo <- pv(r + .005)
    hi <- pv(r - .005)
    c(pmin = lo, pmax = hi, possible = as.numeric(lo <= p+.0005 && hi >= p-.0005))
}

for (n in c(11L,12L)) {
    s <- if (n == 11L) subset(d, AID < max(AID)) else d
    stopifnot(nrow(s) == 6L*n)
    # The participant key controls pairing even if file rows are shuffled.
    get_scores <- function(k) {
        idx <- s$CONDITION == k
        stopifnot(identical(s$PARTICIPANT[idx], s$PARTICIPANT[s$CONDITION == 1L]))
        as.matrix(s[idx, measures])
    }
    for (k in 1:6) {
        level <- get_scores(k)
        for (j in seq_along(outcomes)) {
            tag <- paste("table", n, k, outcomes[j], sep = ".")
            add(paste0(tag,".mean"), mean(level[,j]), tab_mean[k,j], 1)
            add(paste0(tag,".sd"), sd(level[,j]), tab_sd[k,j], 1)
        }
    }
    B <- get_scores(1L)
    A <- get_scores(5L)
    I <- get_scores(6L)
    X <- B - A
    Y <- I - B
    for (label in c(measures, "pooled", "pooled_z")) {
        cols <- switch(label, pooled = outcomes, pooled_z = c(outcomes[1:5], z_names), label)
        rp <- pair(X[,cols], Y[,cols])
        original <- switch(label, pooled_z = "pooled", sub("^Z", "", label))
        for (stat in c("r","p")) {
            add(paste("cor", n, label, stat, sep = "."), rp[stat],
                reported[original,stat], if (stat == "r") 2 else 3)
        }
        if (label == original)
            record(paste("round", n, label, sep = "."),
                   compatibility(original, n * length(cols)))
    }
    for (m in outcomes) {
        # Identities apply to the observed scores. They do not estimate
        # reliability or identify latent person-specific treatment effects.
        b <- B[,m]
        a <- A[,m]
        i <- I[,m]
        decomposed <- c(bi = cov(b,i), minus_bb = -var(b),
                        minus_ai = -cov(a,i), ab = cov(a,b))
        stopifnot(abs(sum(decomposed) - cov(X[,m],Y[,m])) < 1e-10)
        record(paste("cov", n, m, sep = "."),
               c(decomposed, total = sum(decomposed)))
        if (n == 12L) {
            leave <- vapply(seq_len(n), function(j) cor(X[-j,m],Y[-j,m]), numeric(1))
            record(paste("delete_one",m,sep = "."),
                   c(min_r = min(leave), max_r = max(leave),
                     count_r_matches = sum(abs(leave - reported[m,"r"]) <= .005)))
        }
    }
    # Alternate pooling choices. Each ordinary pooled p treats pairs as
    # independent for numerical comparison only. No clustered test is implied.
    x <- X[,outcomes]
    y <- Y[,outcomes]
    orient <- function(u) sweep(u, 2L, c(-1,1,1,-1,-1,1,-1), "*")
    record(paste0("oriented.",n), pair(orient(x), orient(y)))
    record(paste0("scaled_changes.",n), pair(scale(x), scale(y)))
    record(paste0("person_average.",n),
           pair(rowMeans(scale(orient(x))), rowMeans(scale(orient(y)))))
    # Sensitivity to within-person rating standardization, unlike file Z.
    for (m in outcomes[6:7]) {
        within_sd <- tapply(s[[m]], s$PARTICIPANT, sd)
        stopifnot(all(within_sd > 0))
        record(paste("within_person_z", n, m, sep = "."),
               pair(x[,m]/within_sd, y[,m]/within_sd))
    }

    # With a balanced panel, the space spanned by this design splits into
    # participant means and within-participant contrasts. Hence GLS with
    # a random intercept and homogeneous independent residuals has the
    # same fixed effects as OLS. Check numerically at nonzero variance ratio.
    continuous <- c("AGE","MBAR","AID","IGCIP")
    s$condition <- factor(s$CONDITION, levels = 1:6)
    D_raw <- model.matrix(~ condition * (MBAR + AID + IGCIP) + AGE + factor(SEX), s)
    D_add <- model.matrix(~ condition + AGE + factor(SEX), s)
    s[continuous] <- scale(s[continuous])
    D <- model.matrix(~ condition * (MBAR + AID + IGCIP) + AGE + factor(SEX), s)
    obs <- as.matrix(s[measures])
    fit <- lm.fit(D, obs)
    raw_fit <- lm.fit(D_raw, obs)
    add_fit <- lm.fit(D_add, obs)
    # Compute additive random-intercept REML standard errors directly.
    # In this balanced panel, between and within sums of squares separate.
    # The between eigenvalue exceeds the within estimate on the main sample,
    # so no boundary estimate or fallback inference is needed for this check.
    if (n == 11L) {
        R <- add_fit$residuals
        for (m in outcomes) {
            res <- matrix(R[,m], nrow = 6L)
            df_within <- 5L * (n - 1L)
            within <- sum(sweep(res, 2L, colMeans(res))^2) / df_within
            between <- 6 * sum(colMeans(res)^2) / (n - 3L)
            stopifnot(between > within)
            se <- sqrt(2 * within / n)
            # Full model has three more between-subject columns and
            # three extra coefficients for each within-subject contrast.
            # Suppress its t approximation at a zero-variance boundary.
            res_full <- matrix(fit$residuals[,m], nrow = 6L)
            df_full <- 5L * (n - 4L)
            within_full <- sum(sweep(res_full, 2L, colMeans(res_full))^2) / df_full
            between_full <- 6 * sum(colMeans(res_full)^2) / (n - 6L)
            interior <- between_full > within_full
            se_full <- if (interior) sqrt(2 * within_full / n) else NA_real_
            for (k in 2:6) {
                term <- paste0("condition", k)
                b <- unname(add_fit$coefficients[term,m])
                # mean(condition) - published beta is an implied common
                # baseline only if the beta is a raw mean difference.
                printed <- published_beta[k-1L,m]
                implied <- mean(get_scores(k)[,m]) - printed
                models[[paste(m,k)]] <- data.frame(
                    measure = m, condition = k, published = printed,
                    implied_baseline = implied, file_baseline = mean(B[,m]),
                    additive = b, additive_se = se, additive_df = df_within,
                    additive_p = 2*pt(-abs(b/se),df_within),
                    additive_wald_lo = b - qnorm(.975)*se,
                    additive_wald_hi = b + qnorm(.975)*se,
                    centered = fit$coefficients[term,m],
                    centered_interior = interior, centered_se = se_full,
                    centered_df = if (interior) df_full else NA_integer_,
                    centered_p = 2 * pt(-abs(b/se_full), df_full),
                    uncentered = raw_fit$coefficients[term,m])
            }
        }
    }
    U <- model.matrix(~ 0 + factor(PARTICIPANT), s)
    W <- diag(nrow(s)) - tcrossprod(U) / 7 # inverse of I + U U'
    gls <- solve(crossprod(D, W %*% D), crossprod(D, W %*% obs))
    stopifnot(fit$rank == ncol(D), max(abs(gls - fit$coefficients)) < 1e-8)
    for (k in 2:6) {
        delta <- colMeans(get_scores(k) - B)
        for (m in measures) {
            estimate <- fit$coefficients[paste0("condition", k), m]
            term <- paste0("condition", k)
            stopifnot(abs(estimate - delta[m]) < 1e-8,
                      abs(estimate - add_fit$coefficients[term,m]) < 1e-8)
            add(paste("beta", n, k, m, sep = "."), estimate)
        }
    }
}
as_rows <- function(items)
    data.frame(key = names(items), value = unlist(items, use.names = FALSE))
dir.create("results", showWarnings = FALSE)
# The audit compares all quantities in scratch space. Keep alternative means
# and differences out of the release to limit recoverability from subtraction.
bridge <- Sys.getenv("BERG_BRIDGE")
if (nzchar(bridge)) write.csv(as_rows(primary), bridge, row.names = FALSE, quote = FALSE)
main <- function(x) x[grepl("[.]11[.]", names(x))]
stopifnot(length(primary)==302L, length(main(primary))==151L,
 sum(vapply(checks[grepl("^table[.]12",names(checks))], function(f) f$matched, logical(1)))==17L)
write.csv(as_rows(main(primary)), "results/r.csv", row.names = FALSE, quote = FALSE)
write.csv(do.call(rbind, main(checks)), "results/r_checks.csv", row.names = FALSE, quote = FALSE)
write.csv(as_rows(extra[!grepl("^cov[.]12",names(extra))]), "results/r_alternatives.csv", row.names = FALSE, quote = FALSE)
write.csv(do.call(rbind, models), "results/r_models.csv", row.names = FALSE, quote = FALSE)
message("R ", getRversion(), " computed ", length(primary), " estimates, ",
        length(checks), " comparisons and ", length(extra), " diagnostic entries.")
