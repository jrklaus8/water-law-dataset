# 02_sensitivity_analysis.R -- Phase 14 (sensitivity analysis)
#
# STATUS: template, not yet run against real data -- see ../README.md's
# "Status" section. Run 01_meta_analysis.R first; this script re-derives
# its own pooled dataset the same way rather than depending on 01's saved
# .rds files, so it can be re-run independently.
#
# ANALYSIS_PLAN.md S10 is explicit that each sensitivity analysis must
# answer a specific methodological question -- this script runs exactly
# the five it names, no more, and never "reflexively." If a family's data
# doesn't support one of the five (e.g. no risk_of_bias_rating recorded),
# that check is skipped and reported as skipped, not silently omitted.
#
# Input:  05_analysis/effect_sizes/effect_sizes.csv,
#         03_extraction/extracted_data/extraction_database.csv
# Output: 05_analysis/sensitivity/<family>_sensitivity.csv

library(metafor)
library(dplyr)

effect_sizes <- read.csv("05_analysis/effect_sizes/effect_sizes.csv", stringsAsFactors = FALSE)
extraction <- read.csv("03_extraction/extracted_data/extraction_database.csv", stringsAsFactors = FALSE)

effect_sizes <- effect_sizes %>%
  left_join(extraction %>% select(study_id, risk_of_bias_tool, risk_of_bias_rating, country, study_design),
            by = "study_id")

pooled <- effect_sizes %>% filter(included_in_pooled_estimate == TRUE)

# effect_sizes.csv keeps free text in effect_estimate / standard_error / CI columns for rows that are NOT pooled (e.g. "positive", "OR 1.4-2.1"), so R reads
# those columns as character. Coerce for the pooled rows only, and stop with a clear message if a pooled row has no usable number (found 2026-10-04: without
# this, rma() fails with "'yi' is not numeric" the first time any row is flagged for pooling).
pooled <- pooled %>%
  mutate(across(any_of(c("effect_estimate", "standard_error", "lower_CI", "upper_CI")),
                ~ suppressWarnings(as.numeric(.x))))
if (nrow(pooled) > 0 && any(is.na(pooled$effect_estimate) | is.na(pooled$standard_error))) {
  bad <- pooled$study_id[is.na(pooled$effect_estimate) | is.na(pooled$standard_error)]
  stop("Pooled rows need a numeric effect_estimate and standard_error (on the analysis scale, e.g. log OR); missing or non-numeric for: ",
       paste(bad, collapse = ", "), ". Derive the SE from the CI in a dated script before flagging the row for pooling.")
}

if (nrow(pooled) == 0) {
  stop("No pooled effects yet -- nothing to run sensitivity analysis on.")
}

fit_and_summarize <- function(data, label) {
  if (nrow(data) < 2) {
    return(data.frame(check = label, k = nrow(data), estimate = NA, ci_lb = NA, ci_ub = NA,
                       note = "fewer than 2 studies remain -- cannot fit"))
  }
  m <- tryCatch(rma(yi = data$effect_estimate, sei = data$standard_error, method = "REML"),
                error = function(e) NULL)
  if (is.null(m)) {
    return(data.frame(check = label, k = nrow(data), estimate = NA, ci_lb = NA, ci_ub = NA,
                       note = "model failed to fit"))
  }
  data.frame(check = label, k = m$k, estimate = m$b[1], ci_lb = m$ci.lb, ci_ub = m$ci.ub, note = "")
}

for (fam in unique(pooled$synthesis_family)) {

  fam_data <- pooled %>% filter(synthesis_family == fam)
  results <- list()

  if ("effect_measure_scale" %in% names(fam_data) && length(unique(na.omit(fam_data$effect_measure_scale))) > 1) {
    stop(sprintf("Family %s mixes incompatible effect_measure_scale values; harmonize to a common scale before sensitivity pooling.", fam))
  }
  if ("effect_measure" %in% names(fam_data) && length(unique(na.omit(fam_data$effect_measure))) > 1) {
    warning(sprintf("Family %s sensitivity rows span multiple effect_measure strings; verify common scale (e.g. log OR).", fam))
  }

  results[["full_sample"]] <- fit_and_summarize(fam_data, "full sample (baseline)")

  # 1. Risk of bias: exclude high-risk studies -- does the finding depend
  #    on weaker studies?
  if ("risk_of_bias_rating" %in% names(fam_data) && any(!is.na(fam_data$risk_of_bias_rating))) {
    # R-03: Match tool-specific high-risk rating prefixes explicitly so compound
    # certainty text (e.g. 'Moderate-high') is never misclassified and AMSTAR 2
    # 'Low' / 'Critically Low' are properly excluded alongside High/Serious/Critical.
    is_high_risk <- (
      (grepl("RoB 2", fam_data$risk_of_bias_tool, ignore.case = TRUE) & grepl("^High\\b", fam_data$risk_of_bias_rating, ignore.case = TRUE)) |
      (grepl("ROBINS-I", fam_data$risk_of_bias_tool, ignore.case = TRUE) & grepl("^(Serious|Critical)\\b", fam_data$risk_of_bias_rating, ignore.case = TRUE)) |
      (grepl("AMSTAR 2", fam_data$risk_of_bias_tool, ignore.case = TRUE) & grepl("^(Low|Critically Low)\\b", fam_data$risk_of_bias_rating, ignore.case = TRUE)) |
      grepl("^High concern\\b", fam_data$risk_of_bias_rating, ignore.case = TRUE)
    )
    low_risk_only <- fam_data[!is_high_risk, , drop = FALSE]
    results[["exclude_high_risk"]] <- fit_and_summarize(low_risk_only, "excluding high-risk-of-bias studies")
  } else {
    results[["exclude_high_risk"]] <- data.frame(
      check = "excluding high-risk-of-bias studies", k = NA, estimate = NA, ci_lb = NA, ci_ub = NA,
      note = "skipped: no risk_of_bias_rating recorded for this family yet")
  }

  # 2. Leave-one-out: is one study driving the result?
  loo_rows <- list()
  for (i in seq_len(nrow(fam_data))) {
    loo_data <- fam_data[-i, ]
    loo_result <- fit_and_summarize(loo_data, sprintf("leave-one-out: excluding %s", fam_data$study_id[i]))
    loo_rows[[i]] <- loo_result
  }
  results[["leave_one_out"]] <- do.call(rbind, loo_rows)

  # 3. Jurisdiction sensitivity: remove one major geographic group -- is
  #    the result dependent on one institutional context?
  if ("country" %in% names(fam_data)) {
    for (grp in unique(na.omit(fam_data$country))) {
      excl_data <- fam_data %>% filter(country != grp)
      results[[paste0("exclude_country_", grp)]] <-
        fit_and_summarize(excl_data, sprintf("excluding country=%s", grp))
    }
  }

  # 4. Study design: compare observational-only vs.
  #    observational+quasi-experimental vs. experimental evidence
  #    separately -- ANALYSIS_PLAN.md S10 asks for these as separate
  #    comparisons, not a single pooled re-fit with design as a covariate
  #    (that's meta-regression, already covered in 01_meta_analysis.R S8).
  if ("study_design" %in% names(fam_data)) {
    is_exp <- !grepl("quasi", fam_data$study_design, ignore.case = TRUE) &
              grepl("experiment|randomi|\\brct\\b", fam_data$study_design, ignore.case = TRUE)
    is_quasi <- grepl("quasi|difference.in.differences|discontinuity|instrumental|synthetic.control|event.study",
                      fam_data$study_design, ignore.case = TRUE)
    is_obs <- !is_exp & !is_quasi & grepl("observ|cross.sectional|cohort|survey|panel|regression|econometric",
                                          fam_data$study_design, ignore.case = TRUE)

    obs_only <- fam_data[is_obs, , drop = FALSE]
    results[["observational_only"]] <- fit_and_summarize(obs_only, "observational-only subset")

    obs_plus_quasi <- fam_data[is_obs | is_quasi, , drop = FALSE]
    results[["observational_plus_quasi"]] <- fit_and_summarize(obs_plus_quasi, "observational + quasi-experimental subset")

    exp_only <- fam_data %>% filter(!grepl("quasi", study_design, ignore.case = TRUE) & grepl("experiment|randomi", study_design, ignore.case = TRUE))
    results[["experimental_only"]] <- fit_and_summarize(exp_only, "experimental-only subset")
  }

  # 5. Alternative effect measures: only where substantively and
  #    mathematically defensible (ANALYSIS_PLAN.md S10) -- this script
  #    deliberately does NOT attempt an automatic measure conversion here.
  #    A blanket odds-ratio conversion is exactly what ANALYSIS_PLAN.md S4
  #    warns against ("do not automatically convert every measure").
  #    Decide case by case whether an alternative-measure comparison is
  #    defensible for this family, and if so, add it explicitly rather
  #    than through a generic loop.
  cat(sprintf(
    paste0(
      "Family %s: alternative-effect-measure sensitivity check NOT automated -- ",
      "ANALYSIS_PLAN.md S4/S10 require a case-by-case defensibility judgment, ",
      "add manually if applicable for this family.\n"),
    fam))

  fam_results <- do.call(rbind, results)
  dir.create("05_analysis/sensitivity", showWarnings = FALSE, recursive = TRUE)
  write.csv(fam_results, sprintf("05_analysis/sensitivity/%s_sensitivity.csv", fam), row.names = FALSE)
  cat(sprintf("Wrote %d sensitivity check row(s) for family %s.\n", nrow(fam_results), fam))
}
