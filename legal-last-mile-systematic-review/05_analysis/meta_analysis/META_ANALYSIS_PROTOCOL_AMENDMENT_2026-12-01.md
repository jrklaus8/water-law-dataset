# Protocol amendment: exploratory meta-analysis feasibility (2026-12-01)

**Status:** frozen at commit (recorded in `00_admin/DEVIATIONS_REGISTER.csv`, row D23) before any candidate list, conversion or pooled model exists. Written by Claude (Anthropic) at the author's instruction; awaiting the author's approval at checkpoint 2. AI-drafted, not a human decision until he approves it.

**Classification:** exploratory and post hoc. The author and the AI have both seen the raw signs, substantive directions and stored estimates of the 31 studies in SWiM families A, B and C (`05_analysis/effect_sizes/effect_sizes.csv`, `SWIM_DIRECTION_CODING_2026-10-14.csv`). The candidate questions below were written with that knowledge. Any pooled result must carry this label in every sentence that reports it.

**Why this amendment exists:** `ANALYSIS_PLAN.md` §2 and the feasibility judgment (Supplementary File S13) found no family homogeneous enough to pool. That judgment stands for the families. This amendment asks a narrower question: can any tightly defined exposure, comparator, outcome and metric be assembled from the 225 quantitative-synthesis-eligible studies, regardless of family? A documented "no" is an acceptable result.

## 1. Candidate questions (PECO)

Selection for each question uses exposure, comparator, outcome, population, design and metric only. Effect sizes, directions and p-values are not used to decide eligibility.

### Q1. Formal recognition of tenure or settlement status and household water access

- **P:** households in urban, peri-urban or rural settings, any country.
- **E:** a formal legal status conferred on the household's land, dwelling or settlement: individual land title or registered tenure; notification, regularisation or recognition of an informal settlement; designation in a zoning category for low-income housing (for example ZEIS); incorporation into, or location inside, a municipality's legal boundary.
- **C:** comparable households or settlements without that status.
- **O:** household access to piped or improved drinking water, measured as a binary indicator or a proportion of households. Quantity, reliability, interruption and price outcomes are excluded from Q1.
- **Metric:** risk difference in percentage points (primary) or log odds ratio (secondary model only; not mixed with risk differences).

### Q2. Private versus public utility ownership and the price households pay

- **P:** water utilities serving residential customers.
- **E:** private or investor ownership of the utility (including private shareholding control of a mixed company).
- **C:** public, municipal or state ownership.
- **O:** residential water price, tariff or bill for a stated volume or a stated customer type.
- **Metric:** proportional difference (log ratio of means, or a coefficient from a log-price regression); standardised mean difference only where neither is available, in a secondary model.

### Q3. Procedural assistance, facilitation or connection subsidy and formal connection

- **P:** households seeking a water connection or a sanitation facility.
- **E:** an intervention that helps the household through the application, payment or connection procedure: bureaucratic or procedural assistance, facilitation, or a subsidy or credit for the connection or facility.
- **C:** no such help.
- **O:** obtaining a formal water connection, or acquiring or installing a sanitation facility, as a binary or proportion.
- **Metric:** risk difference in percentage points.

Questions may be added only if scoping finds a cluster not anticipated here. Any addition is dated, recorded in this file under a heading "Added after scoping", and treated as more exploratory than Q1 to Q3.

## 2. Eligible designs and choice of estimate

- **Primary analysis:** randomised trials, and quasi-experimental designs with a credible counterfactual (difference-in-differences, regression discontinuity, instrumental variables, matching with pre-treatment covariates, event-history models with time-varying exposure). Randomised and quasi-experimental estimates are reported in separate subgroups and pooled together only if both subgroups have at least 2 studies and the author approves.
- **Secondary analysis (labelled):** adjusted cross-sectional estimates. Never pooled with the primary analysis.
- **One estimate per study,** chosen in this order: the outcome the authors name as primary; the most adjusted model; the longest follow-up; the full sample. Where this leaves more than one estimate, the alternatives go to a sensitivity analysis.

## 3. Stopping rules

1. Pool a question only if **at least 3 independent studies** (distinct samples) remain after full-text checking and number verification.
2. With 3 or 4 studies: report as exploratory, use the Hartung-Knapp-Sidik-Jonkman adjustment, and interpret the prediction interval before the confidence interval.
3. With fewer than 3: no pooled estimate. Show study estimates side by side without a summary diamond.
4. Studies sharing a sample (same survey wave, same utilities, same trial) contribute once. S526 and S539 are flagged in advance as probably overlapping US utility samples.

## 4. Statistical model

- Random-effects model, REML estimator for tau², Hartung-Knapp-Sidik-Jonkman confidence intervals (R `metafor::rma(yi, vi, method = "REML", test = "knha")`, or the equivalent in Python if R is unavailable, with the difference stated).
- Report: pooled estimate, 95% CI, tau², I² with its confidence interval, Cochran's Q, 95% prediction interval.
- Sensitivity: leave-one-out; restriction to moderate or better risk of bias; exclusion of abstract-only and AI-checked-only extractions; common-effect model for comparison; alternative conversions and alternative estimate choices.
- No funnel-plot or small-study tests with fewer than 10 studies.
- GRADE for each pooled result: randomised evidence starts high, observational evidence starts low.

## 5. Conversion rules

- Two proportions: RD = p1 − p0; SE = sqrt(p1(1 − p1)/n1 + p0(1 − p0)/n0) unless the authors report an SE.
- Linear probability model on a binary outcome: the coefficient is the RD. SE as reported; otherwise b / t, or (upper − lower) / 3.92 from a 95% CI.
- Odds ratio: log scale; SE = (ln upper − ln lower) / 3.92. Conversion to RD only with a reported baseline risk, and only in a sensitivity analysis.
- Probit or logit coefficients: use reported marginal effects; otherwise "not convertible".
- p-values: SE derived only from an exact p-value with a stated test, never from thresholds.
- Hazard ratios and incidence rate ratios: excluded from Q1 and Q3 unless the outcome definition matches exactly; the reason is recorded.
- Prices (Q2): log ratio of group means where both are reported; log-price regression coefficients taken as proportional differences; otherwise Hedges' g with reported SDs (secondary model).
- Orientation: positive means better household access (Q1, Q3) or a higher price under private ownership (Q2). The original sign is stored beside the recoded value.

## 6. What the AI may and may not do

- Every extracted or converted number is labelled `Claude-AI-meta-2026-12-01` (or the date of extraction) and "AI-extracted, not human-verified" until the author checks it against the PDF.
- No `CK` confirmation is recorded without the author's explicit instruction.
- The full texts are not in the public repository; full-text checks need the author's PDFs. Until they are available, candidates are classified from the extraction database only, and every such classification is marked "database only, full text not checked".

## 7. Checkpoints

1. Repository verified (done: 206 checks passed at e51bcf5; figures match).
2. **This amendment:** the author approves or edits Q1 to Q3, the designs, the stopping rules and the model.
3. Scoping and feasibility tables: the author sees which questions pass before any pooled number exists.
4. Extraction, second extraction and verification packet: the author checks the numbers.
5. Analysis, sensitivity analyses, GRADE.
6. Draft manuscript text: the author reviews before anything enters the manuscript.

## Addendum A (2026-12-01, added after scoping): meta-analysis of extraction reliability

**Why it was added.** Scoping (`FEASIBILITY_2026-12-01.md`) found no question Q1 to Q3 with 3 independent studies. At the author's request the AI looked for data already in the repository that could be pooled, and found the seven blind second-extraction samples (`gemini_review/dual_ai_concordance_2026-12-01/`). They share one outcome on one scale: whether two models agreed on a field.

**Order of work, stated plainly.** A pilot of this analysis was run and its result (about 79.7% pooled agreement) shown to the author *before* this addendum was written. The model below is the one used in the pilot, unchanged, so the addendum fixes what was done; it was not chosen after comparing alternatives. Logged as deviation D24, decided after seeing results.

**Question.** Across independent audit samples, what share of extracted fields does a blind second model (Gemini) reproduce from the first extractor's (Claude's) studies, and how much does that share vary by kind of study? This is AI-versus-AI reliability, not accuracy, and not the water-access question.

**Units and outcome.** One effect per audit sample (pull requests #14, #20, #23, #26, #31, #38, #40): the logit of the share of scored fields that agree; "cannot_tell" is unscored.

**Variance.** Cluster-robust (studies as clusters, ratio estimator, factor k/(k − 1)), because the nine fields of one study are not independent; delta method to the logit scale.

**Model.** Random effects, REML tau², Hartung-Knapp-Sidik-Jonkman 95% CI with t(k − 1); 95% prediction interval with t(k − 1); I² from tau² and the typical within-sample variance; Cochran's Q.

**Sensitivity.** Leave-one-out; 23 studies scored in two samples kept only in the first; naive binomial variances; common-effect model. **By field:** the same model for each of the nine fields across samples (binomial variance, 0.5 continuity correction for all-agree samples).

**Code and outputs.** `code/analysis/meta/reliability_meta_analysis.py`; `05_analysis/meta_analysis/reliability/`; `06_outputs/figures/fig6_reliability_forest.*`; test `code/tests/test_reliability_meta_analysis.py`. Cross-checked against PyMARE 0.0.13 (REML). R was not available in the working environment.
