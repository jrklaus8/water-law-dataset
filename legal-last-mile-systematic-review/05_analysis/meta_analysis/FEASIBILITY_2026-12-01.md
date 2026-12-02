# Meta-analysis feasibility, checkpoint 3 (2026-12-01)

*Produced by Claude (Anthropic) under the frozen amendment `META_ANALYSIS_PROTOCOL_AMENDMENT_2026-12-01.md` (commit e7790dc). Database only: no full text was checked, so every classification below is AI-made and unverified. No effect size, confidence interval, p-value or direction was used to select studies, and no pooled number has been computed.*

## Result

**No question meets the stopping rule (at least 3 independent studies) on the database alone.** Q1 is closest: two eligible quasi-experimental studies, and three more that could qualify once their full texts are checked. Q2 and Q3 have two eligible studies each; Q2's are observational only.

| Question | Candidates screened | Eligible, primary design | Eligible, secondary (observational) | Pending full text | Not convertible | Decision now |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 Recognition of tenure or settlement and household water access | 131 | 2 (S765, S398) | 0 | 3 primary (S121, S169, S908); 1 secondary (S129) | 5 (S1122 hazard ratio, S142 incidence rate ratio, S353, S360 and S483 also excluded) | Do not pool yet. Passes if at least one of S121, S169 or S908 qualifies |
| Q2 Private vs public ownership and price | 57 | 0 | 2 (S539, S749) | 1 primary (S413); 1 secondary (S117) | 1 | Do not pool. A secondary-only pool needs S117 or S413; no primary analysis is possible |
| Q3 Procedural assistance or connection subsidy and connection | 109 | 2 (S085, S057) | 0 | none plausible | 2 | Do not pool. Report the two trials side by side |

"Candidates screened" counts every quantitative-eligible study whose mechanism and outcome flags matched the question. Most were ruled out for design (qualitative, doctrinal, jurimetric) or because the recorded exposure or outcome differs from the PECO. Studies marked `unlikely_pending_full_text` (Q1 75, Q2 34, Q3 65) match on flags but had no effect row extracted for a legal mechanism. An eligible estimate in them is unlikely but has not been ruled out by reading the paper.

## What the author needs to do

1. **Supply five PDFs** so their full texts can be checked against the PECO: S121 (Feler & Henderson 2008), S169 (Pulgarín-Franco 2024), S908 (Alzahrani 2019) and S129 (Bichir 2009) for Q1, and S413 (Oliveira & Lima 2015) for Q2. S117 (Pinheiro et al. 2016) would also help Q2.
2. **Decide on the unlikely group.** Checking 174 flag-matched studies in full text is a large job. The amendment allows the database-only result to stand if the author records that decision.
3. **Confirm the classifications** of the six eligible studies (S765, S398, S539, S749, S085, S057).

## Notes

- S526 and S539 were flagged in advance as probably sharing a US utility sample. S526 is ineligible for Q2 anyway, because its outcome is tariff progressivity, not the price level.
- S1122 (zoning, Ouagadougou) and S142 (municipal incorporation, US) match Q1's exposure but report a hazard ratio and an incidence rate ratio. Rule 5 excludes these metrics. The decision was taken on the metric type alone.
- S413 and S117 were missed by the flag rule and added to Q2 on title review. This is recorded in `CANDIDATES_Q2.csv`.
- Lists: `CANDIDATES_Q1.csv`, `CANDIDATES_Q2.csv`, `CANDIDATES_Q3.csv`. Every row is labelled `Claude-AI-meta-2026-12-01`, with `full_text_checked = no`.
