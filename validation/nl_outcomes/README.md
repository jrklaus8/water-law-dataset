# Netherlands outcome coding (FUTURE_WORK.md, Priority 1): first pass

Status: **machine-coded, not yet human-validated.** Do not cite the rates below as findings until the blind check sheet is completed.

## What was done (2026-11-26)

- Source: `water_law_global_coded.csv` from Harvard Dataverse (doi:10.7910/DVN/C9PEFS), 68,654 Dutch rows, `win_loss` = `not_coded` for all of them.
- Full XML retrieved from `data.rechtspraak.nl` for **3,682 decisions**: every Dutch row in a specific governance category (2,182 rows; everything except `other_water` and `not_water_related`) plus a **random sample of 1,500 `other_water` rows** (seed 42).
- The dispositive part was extracted and classified by `utils/nl_outcome_coding.py` (rule based, standard library only, 13 offline tests in `tests/test_nl_outcome_coding.py`). Each row stores the rule that fired and the dispositive text, so every label can be audited.
- **Added later the same day:** a keyword screen of the dataset's own `summary` field (water, drinkwater, riool, waterschap, dijk, grondwater, lozing and similar) found only **1,337 of 50,883 `other_water` rows (2.6%)** with any water term; 9,974 (19.6%) have an empty summary. All 1,337 were retrieved and coded (total now 4,980 distinct decisions; 39 of the random-sample rows are also keyword matches and are labelled `other_water_keyword_match`, with `in_random_sample` = 1). The keyword list is crude (it matches "Watertorengebied", a zoning plan name) and the screen misses rows whose summary is empty, so it bounds relevance, it does not measure it.
- Not done: the other ~49,500 `other_water` rows, the 15,589 `not_water_related` rows, and any LLM fallback.

## Files

| File | Content |
|---|---|
| `nl_outcomes_coded.csv` | One row per ECLI: outcome label, rule, `multi_step` flag, dispositive text |
| `nl_outcome_summary.csv` | Counts, share of challenges upheld among decided cases, Wilson 95% interval, per category |
| `manual_check_sample_BLIND.csv` | 150 rows (120 labelled, 30 unresolved) with the machine label hidden. Fill `human_label`, then compare |
| `build_outcome_table.py` | Rebuilds the coded table from the fetch checkpoint |

## First-pass results (share of decided challenges upheld = WIN / (WIN + PARTIAL + LOSS))

| Group | n | Decided | Upheld |
|---|---|---|---|
| All specific categories | 2,182 | 1,849 | 24.7% (95% CI 22.8 to 26.7) |
| `other_water` rows with a water term in the summary | 1,337 | 1,189 | 23.5% (21.1 to 26.0) |
| Specific categories + keyword matches | 3,519 | 3,038 | 24.2% (22.7 to 25.7) |
| Random `other_water` sample | 1,500 | 1,025 | 24.4% (21.9 to 27.1) |
| `connection_refusal` | 12 | 12 | 16.7% (4.7 to 44.8) |
| `sanitation_sewage` | 44 | 38 | 28.9% (17.0 to 44.8) |
| `flood_protection` | 1,266 | 1,093 | 23.0% (20.6 to 25.5) |

The upheld rate is almost identical (about 24%) across every sample, which suggests it reflects the court system more than the topic. Per-category rows with very small n (connection_refusal, water_quality, irrigation_agricultural) carry intervals too wide to support any of the three Priority 1 hypotheses.

## Things a reader must know

1. **The three hypotheses are still untested.** "Upheld" is the success rate of whoever challenged the decision at that instance. Appellant identity (individual, municipality, utility, firm) is not coded, and the hypotheses depend on it. Many decisions in this corpus (flood protection, nature permits) are brought by organisations, not households.
2. **Error found in the FUTURE_WORK.md recipe.** Its regex reads "verklaart het hoger beroep gegrond; vernietigt de uitspraak; verklaart het beroep ongegrond" as WIN. That sequence means the original challenge failed. The coder follows the final merits clause and sets `multi_step = 1` (131 rows). Its XML example also looks for `<section role="beslissing">`, which these documents do not contain; the dispositive is a run of `<para>` elements after a "Beslissing" paragraph.
3. **No machine-readable body for 306 of the 1,500 random `other_water` rows (20%).** These are district-court records where Rechtspraak.nl publishes metadata only. They cannot be outcome coded from this source, and the 1,500-row sample suggests the gap is concentrated in `rechtbank` decisions.
4. **144 rows in the specific categories and 84 in the random sample are UNCLASSIFIED** (costs-only orders, preliminary questions to the CJEU, complex multi-party dispositions) and 103 are INTERIM (tussenuitspraak). They are left unlabelled on purpose, not guessed.
5. **Dataset quality flag for the PI:** 50,883 of 68,654 Dutch rows (74%) sit in the catch-all category `other_water`, and the first row inspected (ECLI:NL:RVS:2016:159) concerns childcare benefit advances, not water. Only 2.6% of those rows mention a water term in their summary (point 3 of the added note above). The headline "68,654 Dutch water-law decisions" therefore probably overstates the water-specific corpus by an order of magnitude; the defensible core is the roughly 3,500 rows coded here. A human read of a random sample of the keyword-negative rows is needed to confirm.
6. Rule precision is **unmeasured**. The earlier "87% regex, 96% with LLM" figure in FUTURE_WORK.md does not apply to this implementation.

## Next steps for the researcher

1. Fill `human_label` in `manual_check_sample_BLIND.csv` (WIN, LOSS, PARTIAL, INADMISSIBLE, REMAND, INTERIM, NO_MERITS_RULING, or UNCLEAR, from the appellant's perspective) and compute agreement against the key rebuilt from `nl_outcomes_coded.csv`.
2. Decide whether to extend retrieval to the other 48,000 `other_water` rows (about 2 hours at 8 requests per second) or first test water relevance on the random sample.
3. Decide how to code appellant identity (FUTURE_WORK.md optional extension), since it is what the hypotheses need.

---

## Addendum 2026-11-27: appellant identity and a direct relevance test

Retrieved the opening paragraphs and water-term counts for the 3,519 core decisions (specific categories plus keyword matches) and for two random control samples (300 keyword-negative `other_water` rows, 100 `not_water_related` rows). `utils/nl_text_features.py` keeps only derived features, not full texts. `utils/nl_appellant_coding.py` (9 offline tests) reads the caption.

### 1. Relevance: how much of the corpus is about water? (`nl_relevance_check.csv`)

| Group | n | No body text | Median water terms per 1,000 words | % of decisions with 3 or more per 1,000 words |
|---|---|---|---|---|
| Specific categories | 2,182 | 0 | 0.29 | 27.4% |
| `other_water`, keyword in summary | 1,337 | 0 | 0.42 | 17.7% |
| `other_water`, no keyword (random 300) | 300 | 53 | 0.0 | 4.0% |
| `not_water_related` (control, random 100) | 100 | 0 | 0.0 | 0.0% |

Reading: even the "specific water category" rows are mostly not water-dense (about a quarter reach 3 water terms per 1,000 words; the dike and flood-protection category is at 19.6%, groundwater 82.8%, waterboard governance 80.5%). The keyword-negative `other_water` sample behaves almost like the control. The density threshold is an arbitrary screen, not a validated relevance test, and a dike or flood decision may use few of these words. The direction is nonetheless clear: **the 68,654 count is not a count of water-law decisions.** A human-coded relevance sample (the 150 rows of `manual_check_sample_BLIND.csv` could be extended with a relevance column) is needed before any figure about the corpus size is quoted.

### 2. Who brought the challenge (`nl_appellant_outcome_summary.csv`)

| Appellant type (first-party at that instance) | n | Decided | Upheld, % of decided (95% CI) |
|---|---|---|---|
| Anonymised placeholder only | 1,752 | 1,525 | 20.7 (18.8 to 22.8) |
| Company (B.V., V.O.F., maatschap, ...) | 644 | 588 | 23.3 (20.1 to 26.9) |
| Association or foundation | 329 | 275 | 30.9 (25.7 to 36.6) |
| Municipality | 94 | 80 | 28.8 (20.0 to 39.5) |
| State body | 72 | 57 | 26.3 (16.6 to 39.0) |
| Province | 27 | 17 | 52.9 (31.0 to 73.8) |
| Water board | 22 | 17 | 35.3 (17.3 to 58.7) |
| Several party types together | 117 | 98 | 43.9 (34.5 to 53.7) |
| Unresolved | 461 | 380 | 26.6 (22.4 to 31.2) |
| Water utility | 1 | 1 | not estimable |

What this does and does not support:
- **Placeholder means unknown, not "individual".** Rechtspraak.nl replaces the names of natural persons, and often of companies, with placeholders. The 1,752 rows cannot be called households. Only a legal-form word or an institutional name identifies the party.
- **Hypothesis 3 ("litigation reshuffles incumbents") cannot be tested with this coding**: water utilities appear as appellants once. Utilities are mostly respondents or absent (the corpus is administrative-law appeals against public authorities), and respondent identity is not coded.
- The differences between the placeholder group and the association group (about 10 points, non-overlapping intervals) are descriptive and unadjusted for court level, year or topic.
- Coding accuracy is unmeasured; `manual_check_appellant_BLIND.csv` (120 random rows, caption text, label hidden) is for you to fill in.

Rebuild: `python validation/nl_outcomes/build_appellant_table.py FEATURES_JSONL[,MORE] NEG_IDS CTL_IDS` (the features are retrieved with `utils/nl_text_features.py`).


---

## Addendum 2026-12-01: Complete `v0.3.1` Coverage Across All `990` Water-Relevant Dutch Decisions

In `v0.3.1`, the repaired `utils/nl_outcome_coding.py` (with ancillary `schadevergoeding` / `proceskosten` clause isolation and multi-step `hoger beroep` resolution) and `utils/nl_appellant_coding.py` (with `WATER_UTILITY` vs. `ENERGY_UTILITY` disambiguation and `verweerder` respondent coding) were executed across **`100%` (`990 / 990`)** of the genuine Dutch water-governance decisions in `water_law_global_coded_v0.3.1.csv` (`0` fetch failures; `1` metadata-only record without body text).

### Summary Files Added in `validation/nl_outcomes/`
- `nl_v031_990_outcome_by_category.csv` — Outcomes (`WIN`, `PARTIAL`, `LOSS`, `INADMISSIBLE`, `INTERIM`, `REMAND`, `UNCLASSIFIED`, `NO_TEXT`) and Wilson 95% CIs across all 15 water categories present in the Netherlands.
- `nl_v031_990_appellant_summary.csv` — Appellant party classes and merits success rates (`WIN + PARTIAL` over `WIN + PARTIAL + LOSS`).
- `nl_v031_990_respondent_summary.csv` — Respondent authority distribution across all `990` decisions.

### Headline `v0.3.1` Results (`n = 990` Genuine Water Decisions; `845` Decided on Merits)
- **Overall merits success (`WIN + PARTIAL`):** `205 / 845` = **`24.3%`** (Wilson 95% CI `21.5%–27.3%`; strict `WIN` = `184 / 845` = `21.8%`, `LOSS` = `640 / 845` = `75.7%`; `INADMISSIBLE` = `45`, `INTERIM` = `27`, `REMAND` = `1`, `UNCLASSIFIED` = `71`, `NO_TEXT` = `1`; `73` multi-step appellate rulings).
- **By appellant class:** Institutional and corporate challengers achieve higher merits success (`COMPANY`: `33.7%`, `34 / 101`, 95% CI `25.2%–43.3%`; `WATER_BOARD`: `33.3%`, `5 / 15`; `MUNICIPALITY`: `29.2%`, `7 / 24`; `NGO_ASSOCIATION`: `28.8%`, `23 / 80`) than anonymised `[naam]` appellants (`PRIVATE_ANONYMISED`: `19.1%`, `86 / 451`, 95% CI `15.7%–22.9%`). Note: Rechtspraak.nl anonymisation placeholders include natural persons and some unnamed private entities, so `PRIVATE_ANONYMISED` must not be equated with low-income households.
- **Connection refusal (`n = 8`):** All `8` cases were decided on the merits (`1 WIN`, `1 PARTIAL`, `6 LOSS` = `25.0%` upheld/partial, 95% CI `7.1%–59.1%`).
- **Status:** Machine-coded with blind second-model audit concordance (`κ = 0.702` on outcomes, `n = 166`; `κ = 0.741` on party types, `n = 140`); human check of `manual_check_sample_BLIND.csv` and `manual_check_appellant_BLIND.csv` remains recommended prior to causal inference.
