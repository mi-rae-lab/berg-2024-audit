# Independent aggregate checks using base R and the standard stats package.
# Run from the repository root with arguments SCORES.csv and integrity/results.
# No simulation reruns. The tail arithmetic is conditional on the saved hit counts.
args <- commandArgs(trailingOnly = TRUE)
stopifnot("Expected source CSV and result directory" = length(args) == 2)
raw <- read.csv(args[1], fileEncoding = "UTF-8-BOM", colClasses = "character")
read_result <- function(name) {
    read.csv(file.path(args[2], paste0(name, ".csv")), stringsAsFactors = FALSE)
}
ticks <- c(SRT=1, VOWELS=100, CONS=100, BKBSIN=10, QSMD=100, SOUNDQUALITY=1, DIFFICULTY=1)
direction <- c(-1, 1, 1, -1, -1, 1, -1)
outcomes <- names(ticks)
zcols <- c("ZSOUNDQUALITY", "ZDIFFICULTY")
raw <- raw[order(as.numeric(raw$CONDITION), as.numeric(raw$PARTICIPANT)), ]
id <- as.numeric(raw$PARTICIPANT)
program <- as.numeric(raw$CONDITION)
stopifnot("Incomplete or duplicate panel" = nrow(raw) == 72 &&
          all(program == rep(1:6, each=12)) && all(id == rep(1:12, 6)))
values <- sapply(raw[c(outcomes, zcols)], as.numeric)
units <- sweep(values[,outcomes], 2, ticks, "*")
stopifnot("Invalid or off-grid scores" = all(is.finite(values)) &&
          all(abs(units - round(units)) < 1e-9))

# Compare by unique semantic key. Integer counts are exact. Other columns
# accommodate decimal serialization and floating-point evaluation.
verify <- function(label, actual, expected, key, tol = 6e-11) {
    tag <- function(d) do.call(paste, c(d[key], sep = "|"))
    a <- tag(actual)
    b <- tag(expected)
    if (anyDuplicated(a) || anyDuplicated(b) || !setequal(a,b))
        stop(label, " key mismatch")
    for (field in setdiff(names(expected), key)) {
        x <- actual[[field]][match(b,a)]
        y <- expected[[field]]
        if (is.null(x) || !identical(is.na(x), is.na(y)))
            stop(label, " missing value mismatch in ", field)
        ok <- !is.na(y)
        same <- if (is.numeric(y) && any(y[ok] != round(y[ok]))) {
            abs(x[ok] - y[ok]) <= tol * pmax(1, abs(y[ok]))
        } else x[ok] == y[ok]
        if (!all(same)) stop(label, " mismatch in ", field)
    }
}
# Exercise the checker itself on a changed aggregate.
toy <- data.frame(k=1:2, count=c(5,8))
bad <- transform(toy, count=count+1)
stopifnot("Mutation went unnoticed" =
          inherits(try(verify("toy", bad, toy, "k"), silent=TRUE), "try-error"))
rows <- function(xs) do.call(rbind, xs)
places <- function(s) ifelse(grepl(".", s, fixed=TRUE), nchar(sub("^[^.]*[.]", "", s)), 0)
precision <- rows(lapply(colnames(values), function(m) {
    p <- places(raw[[m]])
    data.frame(column=m, fields=length(p), missing=sum(raw[[m]]==""),
               unique=length(unique(values[,m])), integers=sum(p==0),
               one_decimal=sum(p==1), two_decimals=sum(p==2), longer=sum(p>2), max_places=max(p))
}))
verify("precision", read_result("precision"), precision, "column")
standard <- rows(lapply(zcols, function(m) {
    z <- values[,m]
    v <- values[,substring(m,2)]
    v <- v - mean(v)
    data.frame(field=m, max_error_population=max(abs(z-v/sqrt(mean(v^2)))),
               max_error_sample=max(abs(z-v/sd(v))))
}))
stopifnot("Unexpected standardization" = all(standard$max_error_sample < 1e-12) &&
          all(standard$max_error_population > .01))
verify("standardization", read_result("standardization"), standard, "field", 1e-12)

# Equal unordered pairs from frequency counts, independent of ordering.
ties <- function(x) sum(choose(as.numeric(table(x)), 2))
average_r <- function(x) mean(cor(x)[upper.tri(cor(x))])
matches <- changes <- digits <- observed <- covariance <- followup <- denominators <- NULL
summarize_matches <- function(n, m, panel, equal, width) {
    data.frame(n=n, outcome=m, panel=panel, comparisons=length(equal), length=width,
               exact=sum(equal==width), short_one=sum(equal==width-1),
               short_two=sum(equal==width-2), max_equal=max(equal))
}
stats_rows <- function(n, m, v) {
    data.frame(n=n, shuffle=if(m=="joint") "endpoint" else "program",
               outcome=m, statistic=names(v), observed=unname(v))
}
for (n in 11:12) {
    take <- id <= n
    person <- id[take]
    condition <- program[take]
    x <- round(100 * values[take,outcomes])
    ij <- combn(nrow(x), 2)
    same <- rowSums(x[ij[1,],] == x[ij[2,],])
    same_id <- person[ij[1,]] == person[ij[2,]]
    same_program <- condition[ij[1,]] == condition[ij[2,]]
    groups <- list(all_rows=same, same_person=same[same_id],
                   other_person_same_program=same[same_program],
                   other_person_other_program=same[!same_id & !same_program])
    for (g in names(groups))
        matches <- rbind(matches, summarize_matches(n,"joint",g,groups[[g]],7))

    ab <- combn(n, 2)
    equal <- shifted <- numeric(ncol(ab))
    for (m in outcomes) {
        v <- matrix(x[,m], nrow=n)
        gap <- v[ab[1,],] - v[ab[2,],]
        exact <- rowSums(gap == 0)
        # Subtracting the mean gap removes a constant listener offset.
        centered <- rowSums(gap == rowMeans(gap))
        equal <- equal + exact
        shifted <- shifted + centered
        matches <- rbind(matches, summarize_matches(n,m,"test_profile",exact,6),
                         summarize_matches(n,m,"minus_offset",centered,6))
        d <- combn(6, 2, function(j) v[,j[2]] - v[,j[1]])
        nonzero <- sum(apply(d, 2, function(z) ties(z[z!=0])))
        flat <- apply(v, 1, function(z) length(unique(z))==1)
        linear <- apply(v, 1, function(z) length(unique(diff(z)))==1)
        changes <- rbind(changes, data.frame(n=n,outcome=m,within_pairs=length(d),
            across_pairs=choose(n,2)*ncol(d), zero_change=sum(d==0),
            paired_zero=sum(choose(colSums(d==0), 2)),equal_nonzero=nonzero,
            linear_profiles=sum(linear), flat_profiles=sum(flat)))
        digit <- abs(round(v*ticks[[m]]/100)) %% 10
        counts <- setNames(as.list(tabulate(digit+1, nbins=10)), paste0("d",0:9))
        digits <- rbind(digits, data.frame(n=n,outcome=m,ticks_per_unit=ticks[[m]],counts))
        # For any fixed program the two-way residuals differ from the
        # person-centered scores by a common constant. Multiply by 6 to avoid ties lost to roundoff.
        obs <- c(digit_tie=sum(apply(digit,1,ties)), score_tie=sum(apply(v,1,ties)),
                 equal_nonzero_change=nonzero, equal_residual=sum(apply(6*v-rowSums(v),2,ties)),
                 profile_r=average_r(v))
        observed <- rbind(observed, stats_rows(n,m,obs))
        if (m=="QSMD") {
            cut <- c(sum(v<1000),sum(v>1600),sum(v==2200),sum(v==2300))
            stopifnot("QSMD tail counts" = all(cut == if(n==11) c(8,37,12,2) else c(8,41,13,2)))
            for (rule in c("below22","fixed_zero","fixed_zero_below22")) {
                keep <- v<2200 | !grepl("below22",rule)
                draw <- keep & (digit!=0 | !grepl("fixed",rule))
                z <- digit
                z[!keep] <- NA
                followup <- rbind(followup, data.frame(n=n,rule=rule,points=sum(keep),
                    shuffled=sum(draw),eligible_pairs=sum(choose(rowSums(keep),2)),
                    ties=sum(apply(z,1,ties)),both_zero=sum(choose(rowSums(z==0,na.rm=TRUE),2))))
            }
        }
        if (m %in% c("VOWELS","CONS")) {
            # Compare each score to every possible integer success count.
            # Errors are scaled by 100*d for exact inclusive half-unit tests.
            p <- places(raw[[m]][take])
            for (d in 1:120) {
                err <- apply(abs(outer(as.vector(v)*d,10000*(0:d),"-")),1,min)
                denominators <- rbind(denominators, data.frame(n=n,measure=m,trials=d,
                    points=length(err), hits_005pp=sum(2*err<=d), hits_05pp=sum(err<=5*d),
                    hits_as_written=sum(err*10^p<=50*d), hits_half_pp=sum(err<=50*d),
                    max_gap_pp=max(err)/(100*d)))
            }
        }
    }
    matches <- rbind(matches, summarize_matches(n,"joint","whole_panel",equal,42),
                     summarize_matches(n,"joint","whole_panel_minus_offsets",shifted,42))
    # Independent least-squares projections for the aligned and residual matrices.
    y <- sweep(x,2,direction,"*")
    levels_y <- list(pooled=y, aligned=residuals(lm(y ~ factor(condition))),
                     between=rowsum(y,person)/6,
                     residual=residuals(lm(y ~ factor(person)+factor(condition))))
    for (level in names(levels_y)) {
        z <- levels_y[[level]]
        pair <- which(upper.tri(cov(z)),arr.ind=TRUE)
        covariance <- rbind(covariance, data.frame(n=n,level=level,first=outcomes[pair[,1]],
            second=outcomes[pair[,2]],covariance=cov(z)[pair]/10000,pearson=cor(z)[pair]))
    }
    obs <- c(near42=max(equal), near7=max(same[same_program]),
             aligned_r=average_r(levels_y$aligned), between_r=average_r(levels_y$between),
             residual_r=average_r(levels_y$residual))
    observed <- rbind(observed,stats_rows(n,"joint",obs))
}
verify("matches",read_result("matches"),matches,c("n","outcome","panel"))
verify("changes",read_result("changes"),changes,c("n","outcome"))
verify("digits",read_result("digits"),digits,c("n","outcome"))
verify("covariance",read_result("covariance"),covariance,c("n","level","first","second"))
verify("denominators",read_result("denominators"),denominators,c("n","measure","trials"))
random <- read_result("randomization")
test <- read_result("precision_test")
verify("randomization",random,observed,c("n","shuffle","outcome","statistic"))
verify("precision_test",test,followup,c("n","rule"))
for (r in list(random,test)) {
    hits <- pmin(r$lower_hits,r$upper_hits)
    p <- pmin(1,2*(1+hits)/(1+r$draws))
    stopifnot("Tail arithmetic" = all(r$draws==19999) && all(abs(r$p_two-p)<1e-12))
    if ("holm80" %in% names(r)) {
        ci <- vapply(hits,function(h) binom.test(h,19999)$conf.int,numeric(2))
        stopifnot("Holm adjustment" = all(abs(p.adjust(p,"holm")-r$holm80)<1e-12),
                  "Tail intervals" = max(abs(ci-rbind(r$smaller_tail_cp_lo,r$smaller_tail_cp_hi)))<6e-11)
    }
}

# Table III forward checks. Snap near-integer and near-halfway intermediates
# before applying the display rule to avoid roundoff at exact decimal ties.
display_ok <- function(value, target, rule, is_sd) {
    if (rule=="inclusive") return(abs(value-target) <= .05+1e-10)
    if (rule=="truncate") return(sign(value)*floor(abs(value)*10+1e-10)==round(10*target))
    round_units <- function(x) {
        u <- round(x,10)
        if (rule %in% c("even","double_even")) round(u) else sign(u)*floor(abs(u)+.5)
    }
    if (rule %in% c("double","double_even") || (rule=="sd_double" && is_sd))
        value <- round_units(value*100)/100
    round_units(value*10)==round(target*10)
}
published <- read.csv("data/table3.csv",stringsAsFactors=FALSE)
grid <- subset(read_result("grid"),grid=="released")
expected <- NULL
for (n in 11:12) for (m in outcomes) for (j in 1:6) {
    score <- values[id<=n & program==j,m]
    target <- scan(text=published[[m]][published$code==j],quiet=TRUE)
    for (divisor in c("sample","population")) {
        s <- sd(score) * if(divisor=="sample") 1 else sqrt((n-1)/n)
        for (rule in c("nearest","even","inclusive","truncate","double","sd_double","double_even")) {
            a <- display_ok(mean(score),target[1],rule,FALSE)
            b <- display_ok(s,target[2],rule,TRUE)
            expected <- rbind(expected,data.frame(n=n,measure=m,code=j,divisor=divisor,rule=rule,
                mean=target[1],sd=target[2],csv_mean=as.integer(a),csv_sd=as.integer(b),
                csv_both=as.integer(a && b)))
        }
    }
}
verify("grid",grid,expected,c("n","measure","code","divisor","rule"))

# BKB-SIN full blur. Work in integer deficits u = 47 - 2*score.
# 23.3 +/- .05 and .8 +/- .05 imply mean deficit in (.3,.5],
# SD in [1.5,1.7) and sum(u^2) < 2.89*(n-1)+.25*n < 35.
# Enumerate frequency vectors for nonzero deficits and fill the remainder with zeros.
stopifnot("BKB-SIN target changed" = published$BKBSIN[published$code==5]=="23.3 0.8")
histograms <- data.frame(k=0,s=0,q=0,mode=0,negative=FALSE)
for (u in c(-5:-1,5:1)) {
    histograms <- rows(lapply(0:min(12,floor(34/u^2)),function(f) {
        h <- histograms[histograms$k+f<=12 & histograms$q+f*u^2<=34,]
        transform(h,k=k+f,s=s+f*u,q=q+f*u^2,mode=pmax(mode,f),
                  negative=negative | (f>0 & u<0))
    }))
}
bkb <- NULL
for (n in 11:12) {
    h <- subset(histograms,k<=n & 10*s>3*n & 2*s<=n &
                100*(n*q-s^2)>=225*n*(n-1) & 100*(n*q-s^2)<289*n*(n-1))
    for (g in c("released","CI_loss","SNR50")) {
        modes <- with(h,pmax(mode,n-k)[!negative | g!="SNR50"])
        bkb <- rbind(bkb,data.frame(n=n,grid=g,multisets=length(modes),
            min_mode_count=if(length(modes)) min(modes) else NA_real_,
            max_mode_count=if(length(modes)) max(modes) else NA_real_,
            multisets_with_10_or_more_tied=sum(modes>=10)))
    }
}
verify("grid_bkb",read_result("grid_bkb"),bkb,c("n","grid"))

# Explicitly enumerate the five count columns. A finite increasing logistic
# fit requires at least one success below a failure at a higher depth.
# For each sufficient pair, fit a representative vector using R's GLM routines.
fit_support <- function() {
    depth <- c(10,11,13,14,16)
    counts <- as.matrix(expand.grid(rep(list(0:12),5)))
    positive <- as.vector(counts %*% (5*depth-sum(depth)))>0
    v <- counts[positive,]
    finite <- rep(FALSE,nrow(v))
    for (j in 2:5)
        finite <- finite | (rowSums(v[,1:(j-1),drop=FALSE])>0 & v[,j]<12)
    key <- 1000*rowSums(v)+as.vector(v %*% depth)
    distinct <- !duplicated(key)
    design <- cbind(1,depth-mean(depth))
    linear <- vapply(which(distinct),function(i) {
        b <- lm.fit(design,v[i,]/12)$coefficients
        mean(depth)+(.7-b[1])/b[2]
    },numeric(1))
    family <- binomial()
    logistic <- vapply(which(distinct & finite),function(i) {
        y <- v[i,]
        fit <- glm.fit(design,cbind(y,12-y),family=family,
                       control=glm.control(epsilon=1e-12,maxit=100))
        b <- fit$coefficients
        stopifnot("Logistic fit failed" = fit$converged && b[2]>0)
        mean(depth)+(qlogis(.7)-b[1])/b[2]
    },numeric(1))
    list(linear=list(values=linear,count=nrow(v)),logistic=list(values=logistic,count=sum(finite)))
}
support <- fit_support()
qsmd <- NULL
for (method in names(support)) for (n in 11:12) {
    fit <- support[[method]]
    v <- values[id<=n,"QSMD"]
    gap <- vapply(v,function(z) min(abs(fit$values-z)),numeric(1))
    eps <- list(hundredth=.005,tenth=.05,as_written=.5/10^places(raw$QSMD[id<=n]))
    for (tol in names(eps)) {
        hit <- gap<=eps[[tol]]+1e-9
        qsmd <- rbind(qsmd,data.frame(n=n,method=method,tolerance=tol,count_vectors=13^5,
            increasing_finite=fit$count,sufficient_pairs=length(fit$values),points=length(v),
            outside_10_16=sum(v<10 | v>16),at_least22=sum(v>=22),below10=sum(v<10),above16=sum(v>16),at22=sum(v==22),at23=sum(v==23),hits=sum(hit),
            hits_below22=sum(hit & v<22),max_gap=max(gap)))
    }
}
verify("qsmd",read_result("qsmd"),qsmd,c("n","method","tolerance"),1e-8)
cat(sprintf(paste0("Base R OK: %d observed statistics, %d match, %d change, %d digit, ",
                   "%d covariance, %d precision, %d standardization, %d follow-up, ",
                   "%d denominator, %d QSMD fit, %d Table III display and %d BKB-SIN rows.\n"),
            nrow(observed),nrow(matches),nrow(changes),nrow(digits),nrow(covariance),
            nrow(precision),nrow(standard),nrow(followup),nrow(denominators),nrow(qsmd),
            nrow(expected),nrow(bkb)))

impact <- read_result("impact")
stopifnot(nrow(impact)==44)
for (i in seq_len(nrow(impact))) {
    item <- impact[i,]
    col <- match(item$measure,outcomes)
    mat <- matrix(values[,col],nrow=12)[1:item$n,c(1,5,6)]
    rule <- item$scenario
    y <- mat
    if (grepl("^nearest_[0-9]+$",rule)) {
        base <- as.numeric(sub("nearest_","",rule))
        y <- 100*round(mat*base/100)/base
    } else if (rule=="nearest_2dB") y <- 2*round(mat/2)
    else if (rule=="plus_2.5") y <- mat+2.5
    else if (grepl("^landmark_to_",rule)) y[mat==23.5] <- as.numeric(sub("landmark_to_","",rule))
    else if (rule=="remove_landmark") y[mat==23.5] <- NA
    else if (rule=="omit_22_23") y[mat>=22] <- NA
    else if (rule=="omit_extrapolated") y[mat<10 | mat>16] <- NA
    else if (rule=="limit_to_depths") y <- pmin(pmax(mat,10),16)
    else stopifnot(rule=="unchanged")
    nobs <- function(z) sum(is.finite(z))
    keep <- function(z) if (nobs(z)>=4) mean(z,na.rm=TRUE) else NA_real_
    l <- direction[col]*(y[,1]-y[,2])
    b <- direction[col]*(y[,3]-y[,1])
    rho <- if (nobs(l+b)>=4) cor(l,b,use="complete.obs") else NA_real_
    stopifnot(item$changed==sum(abs(y-mat)>1e-10,na.rm=TRUE), item$omitted==sum(is.na(y)),
              item$n_loss==nobs(l),item$n_benefit==nobs(b),item$n_r==nobs(l+b),
              isTRUE(all.equal(c(item$mean_loss,item$mean_benefit,item$r),
                               c(keep(l),keep(b),rho),tolerance=1e-9)))
}
cat("All 44 rescoring scenarios agree.\n")
