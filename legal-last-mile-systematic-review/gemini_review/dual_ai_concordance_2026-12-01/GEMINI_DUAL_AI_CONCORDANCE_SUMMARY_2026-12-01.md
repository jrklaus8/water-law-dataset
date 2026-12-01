# Dual-AI Second-Extraction Concordance Report (`277` Study-Passes / `237` Unique Studies)

> **Transparency & AI-Provenance Disclosure:** Every second-extraction value scored here was produced **blind** to `extraction_database.csv` and `effect_sizes.csv` by `Gemini 4 Carbon (Medium)` across `PRs #14, #20, #23, #26, #31, #38, #40` and scored with the repository's official `code/analysis/score_second_extractor_sheet.py`. **This is an AI-versus-AI check (`0` human-verified); it does not substitute for human second extraction.**

## 1. Per-Sheet Concordance Summary (`score_second_extractor_sheet.py`)

| Sheet | Cohort / Workstream | Studies | Total Rows | Scored (`Y`/`N`) | Skipped (`cannot_tell`) | Agree (`Y`) | Disagree (`N`) | Disagreement Rate (Wilson 95% CI) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **PR #14** | Task C (S001-S200 Official Sample) | 60 | 540 | 378 | 162 | 309 (81.7%) | 69 | **18.3%** (14.7%-22.5%) |
| **PR #20** | Task K (S201-S1169 Stratified Sample) | 60 | 540 | 495 | 45 | 399 (80.6%) | 96 | **19.4%** (16.2%-23.1%) |
| **PR #23** | Workstream O (All 63 Sparse-Audit Studies) | 63 | 567 | 394 | 173 | 312 (79.2%) | 82 | **20.8%** (17.1%-25.1%) |
| **PR #26** | Workstream R (Remaining 47 Causal RoB2/ROBINS-I Studies) | 47 | 423 | 394 | 29 | 286 (72.6%) | 108 | **27.4%** (23.2%-32.0%) |
| **PR #31** | Workstream W (Remaining 13 SWiM Core Studies incl. S1169 OCR) | 13 | 117 | 108 | 9 | 96 (88.9%) | 12 | **11.1%** (6.5%-18.4%) |
| **PR #38** | Workstream AD (20 Criterion-10 Non-EN/PT/NL Multilingual Studies) | 20 | 180 | 180 | 0 | 139 (77.2%) | 41 | **22.8%** (17.3%-29.4%) |
| **PR #40** | Deep-OA & Recovered-DOI Rescue (14 Newly Rescued Studies) | 14 | 126 | 104 | 22 | 78 (75.0%) | 26 | **25.0%** (17.7%-34.1%) |
| **ALL 7 (RAW)** | **All 7 blind sheets combined** | **277** | **2,493** | **2,053** | **440** | **1,619 (78.9%)** | **434** | **21.1%** (19.4%-23.0%) |
| **POOLED UNIQUE** | **Deduplicated extracted corpus (`22.1%` of `1,072` studies)** | **237** | **2,133** | **1,796** | **337** | **1,413 (78.7%)** | **383** | **21.3%** (19.5%-23.3%) |

## 2. Field-by-Field Concordance (`237` Unique Extracted Studies / `2,133` Rows)

| Field | Scored (`n`) | Skipped (`cannot_tell`) | Agree (`Y`) | Disagree (`N`) | Agreement % | Disagreement % | Wilson 95% CI (Disagreement) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `publication_year` | 200 | 37 | 185 | 15 | 92.5% | **7.5%** | 4.6%–12.0% |
| `country` | 200 | 37 | 195 | 5 | 97.5% | **2.5%** | 1.1%–5.7% |
| `sample_size` | 200 | 37 | 121 | 79 | 60.5% | **39.5%** | 33.0%–46.4% |
| `study_design` | 200 | 37 | 175 | 25 | 87.5% | **12.5%** | 8.6%–17.8% |
| `effect_estimate` | 200 | 37 | 172 | 28 | 86.0% | **14.0%** | 9.9%–19.5% |
| `risk_of_bias_tool` | 198 | 39 | 115 | 83 | 58.1% | **41.9%** | 35.3%–48.9% |
| `mechanism_certainty` | 198 | 39 | 89 | 109 | 44.9% | **55.1%** | 48.1%–61.8% |
| `outcome_flags` | 200 | 37 | 177 | 23 | 88.5% | **11.5%** | 7.8%–16.7% |
| `mechanism_flags` | 200 | 37 | 184 | 16 | 92.0% | **8.0%** | 5.0%–12.6% |
| **ALL 9 FIELDS** | **1,796** | **337** | **1,413** | **383** | **78.7%** | **21.3%** | **19.5%–23.3%** |

## 3. Verbatim `score_second_extractor_sheet.py` Output (Pooled `237` Unique Studies)

```text
field                     n disagree   rate   95% CI
publication_year        200       15   7.5%   5-12%
country                 200        5   2.5%   1-6%
sample_size             200       79  39.5%   33-46%
study_design            200       25  12.5%   9-18%
effect_estimate         200       28  14.0%   10-19%
risk_of_bias_tool       198       83  41.9%   35-49%
mechanism_certainty     198      109  55.1%   48-62%
outcome_flags           200       23  11.5%   8-17%
mechanism_flags         200       16   8.0%   5-13%
ALL FIELDS             1796      383  21.3%   19-23%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  AMSTAR 2                       54        8  14.8%
  CASP                           90       10  11.1%
  CASP Qualitative              306       61  19.9%
  JBI                            63       11  17.5%
  JBI Cross-Sectional           225       36  16.0%
  Legal Framework               324       85  26.2%
  MMAT                          250       42  16.8%
  ROBINS-I                      439      126  28.7%
  RoB 2                          45        4   8.9%
studies with at least one disagreement: 181 of 237; rows skipped (blank or cannot_tell): 337

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

## 4. Verbatim `score_second_extractor_sheet.py` Outputs by Individual Sheet

### PR #14 — Task C (S001-S200 Official Sample)

```text
field                     n disagree   rate   95% CI
publication_year         42        1   2.4%   0-12%
country                  42        0   0.0%   0-8%
sample_size              42        9  21.4%   12-36%
study_design             42        6  14.3%   7-28%
effect_estimate          42        7  16.7%   8-31%
risk_of_bias_tool        42       17  40.5%   27-56%
mechanism_certainty      42       23  54.8%   40-69%
outcome_flags            42        3   7.1%   2-19%
mechanism_flags          42        3   7.1%   2-19%
ALL FIELDS              378       69  18.3%   15-22%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  AMSTAR 2                       27        1   3.7%
  CASP Qualitative               72       16  22.2%
  JBI Cross-Sectional            72       10  13.9%
  Legal Framework                72       17  23.6%
  MMAT                           72       13  18.1%
  ROBINS-I                       45       10  22.2%
  RoB 2                          18        2  11.1%
studies with at least one disagreement: 37 of 60; rows skipped (blank or cannot_tell): 162

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #20 — Task K (S201-S1169 Stratified Sample)

```text
field                     n disagree   rate   95% CI
publication_year         55        3   5.5%   2-15%
country                  55        1   1.8%   0-10%
sample_size              55       22  40.0%   28-53%
study_design             55        5   9.1%   4-20%
effect_estimate          55       10  18.2%   10-30%
risk_of_bias_tool        55       19  34.5%   23-48%
mechanism_certainty      55       24  43.6%   31-57%
outcome_flags            55        8  14.5%   8-26%
mechanism_flags          55        4   7.3%   3-17%
ALL FIELDS              495       96  19.4%   16-23%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  AMSTAR 2                       27        7  25.9%
  CASP                           90       10  11.1%
  JBI                            63       11  17.5%
  Legal Framework               117       31  26.5%
  MMAT                           99       14  14.1%
  ROBINS-I                       72       21  29.2%
  RoB 2                          27        2   7.4%
studies with at least one disagreement: 47 of 60; rows skipped (blank or cannot_tell): 45

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #23 — Workstream O (All 63 Sparse-Audit Studies)

```text
field                     n disagree   rate   95% CI
publication_year         44        3   6.8%   2-18%
country                  44        1   2.3%   0-12%
sample_size              44       24  54.5%   40-68%
study_design             44        5  11.4%   5-24%
effect_estimate          44        7  15.9%   8-29%
risk_of_bias_tool        43       14  32.6%   20-47%
mechanism_certainty      43       17  39.5%   26-54%
outcome_flags            44        9  20.5%   11-35%
mechanism_flags          44        2   4.5%   1-15%
ALL FIELDS              394       82  20.8%   17-25%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  CASP Qualitative              180       32  17.8%
  JBI Cross-Sectional            36        8  22.2%
  Legal Framework                81       23  28.4%
  MMAT                           61       13  21.3%
  ROBINS-I                       27        5  18.5%
  RoB 2                           9        1  11.1%
studies with at least one disagreement: 40 of 63; rows skipped (blank or cannot_tell): 173

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #26 — Workstream R (Remaining 47 Causal RoB2/ROBINS-I Studies)

```text
field                     n disagree   rate   95% CI
publication_year         44        9  20.5%   11-35%
country                  44        3   6.8%   2-18%
sample_size              44       16  36.4%   24-51%
study_design             44       10  22.7%   13-37%
effect_estimate          44        6  13.6%   6-27%
risk_of_bias_tool        43       27  62.8%   48-76%
mechanism_certainty      43       31  72.1%   57-83%
outcome_flags            44        2   4.5%   1-15%
mechanism_flags          44        4   9.1%   4-21%
ALL FIELDS              394      108  27.4%   23-32%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  Legal Framework                 9        2  22.2%
  ROBINS-I                      367      104  28.3%
  RoB 2                          18        2  11.1%
studies with at least one disagreement: 43 of 47; rows skipped (blank or cannot_tell): 29

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #31 — Workstream W (Remaining 13 SWiM Core Studies incl. S1169 OCR)

```text
field                     n disagree   rate   95% CI
publication_year         12        0   0.0%   0-24%
country                  12        0   0.0%   0-24%
sample_size              12        0   0.0%   0-24%
study_design             12        0   0.0%   0-24%
effect_estimate          12        0   0.0%   0-24%
risk_of_bias_tool        12        1   8.3%   1-35%
mechanism_certainty      12       10  83.3%   55-95%
outcome_flags            12        0   0.0%   0-24%
mechanism_flags          12        1   8.3%   1-35%
ALL FIELDS              108       12  11.1%   6-18%  (fields are not independent within a study)
studies with at least one disagreement: 10 of 13; rows skipped (blank or cannot_tell): 9

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #38 — Workstream AD (20 Criterion-10 Non-EN/PT/NL Multilingual Studies)

```text
field                     n disagree   rate   95% CI
publication_year         20        0   0.0%   0-16%
country                  20        0   0.0%   0-16%
sample_size              20       10  50.0%   30-70%
study_design             20        2  10.0%   3-30%
effect_estimate          20        1   5.0%   1-24%
risk_of_bias_tool        20       12  60.0%   39-78%
mechanism_certainty      20       10  50.0%   30-70%
outcome_flags            20        3  15.0%   5-36%
mechanism_flags          20        3  15.0%   5-36%
ALL FIELDS              180       41  22.8%   17-29%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  CASP Qualitative               81       19  23.5%
  Legal Framework                81       20  24.7%
  MMAT                            9        1  11.1%
  ROBINS-I                        9        1  11.1%
studies with at least one disagreement: 19 of 20; rows skipped (blank or cannot_tell): 0

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```

### PR #40 — Deep-OA & Recovered-DOI Rescue (14 Newly Rescued Studies)

```text
field                     n disagree   rate   95% CI
publication_year         12        1   8.3%   1-35%
country                  12        1   8.3%   1-35%
sample_size              12        8  66.7%   39-86%
study_design             12        4  33.3%   14-61%
effect_estimate          12        0   0.0%   0-24%
risk_of_bias_tool        10        4  40.0%   17-69%
mechanism_certainty      10        8  80.0%   49-94%
outcome_flags            12        0   0.0%   0-24%
mechanism_flags          12        0   0.0%   0-24%
ALL FIELDS              104       26  25.0%   18-34%  (fields are not independent within a study)

by stratum (the sample was stratified by appraisal tool or extraction type; small cells are noisy):
  CASP Qualitative               18        2  11.1%
  JBI Cross-Sectional            45       11  24.4%
  MMAT                           25        7  28.0%
  ROBINS-I                       16        6  37.5%
studies with at least one disagreement: 12 of 14; rows skipped (blank or cannot_tell): 22

NOTE: the sample was drawn from S001-S200 only (76% published 2020 or later, against 42% of all 1,072 extracted studies). The disagreement rate describes the AI's extraction of those 200 studies; applying it to the later batches (S201-S1164) is an assumption, not a measurement.
```
