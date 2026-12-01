# Validation — Multi-Coder Residual, Precision & Outcome Audits (`v0.3.1`)

This page summarises the validation suite in [`validation/`](https://github.com/jrklaus8/water-law-dataset/tree/main/validation), including [`RESIDUAL_AUDIT.md`](https://github.com/jrklaus8/water-law-dataset/blob/main/validation/RESIDUAL_AUDIT.md), [`V0_3_1_RELEASE_MANIFEST_2026-12-01.md`](https://github.com/jrklaus8/water-law-dataset/blob/main/validation/V0_3_1_RELEASE_MANIFEST_2026-12-01.md), and [`second_coder_protocol.md`](https://github.com/jrklaus8/water-law-dataset/blob/main/validation/second_coder_protocol.md).

---

## 1. Evolution from `v0.2.x` and `v0.3.0` to `v0.3.1`

Under `v0.2.x`, 57,695 of 83,596 scraped decisions (69.0%) sat in `other_water`. `v0.3.0` added a global water-core vocabulary filter, and `v0.3.1` removed synthetic `legal_area` leakage (`"Direito à Água / Saneamento"` / `"Water Law"`), excluded pure electricity utility disputes (*energia elétrica*), repaired 1,884 `TJSP` metadata rows, and enriched 549 Canadian citations with full decision texts from `api.a2aj.ca`:

| Jurisdiction | `v0.2.x` `other_water` | `v0.3.0` `not_water_related` | `v0.3.0` `other_water` | `v0.3.1` `not_water_related` | `v0.3.1` `other_water` | `v0.3.1` Substantive |
|---|---:|---:|---:|---:|---:|---:|
| Brazil (`11,724`) | 4,015 | 38 | 3,769 | 3,572 | 853 | 7,299 |
| Netherlands (`68,654`) | 50,883 | 67,665 | 338 | 67,664 | 338 | 652 |
| Canada (`3,218`) | 2,797 | 0 | 2,797 | 2,957 | 73 | 188 |
| **Total (`83,596`)** | **57,695 (69.0%)** | **67,703 (81.0%)** | **6,904 (8.3%)** | **74,193 (88.8%)** | **1,264 (1.5%)** | **8,139 (9.7%)** |

---

## 2. Three-Coder `not_water_related` Precision & Reliability (`n = 207`)

Across a 207-decision stratified sample coded independently by the human author, a first LLM coder (Claude), and a blind second LLM coder (Gemini 4 Carbon):

- **Population-weighted `not_water_related` filter precision:** **99.79%** against the human gold standard (**99.77%** against the blind second-model replication), with zero household connection-refusal or informal-settlement cases lost to the filter.
- **91-case reproducibility subsample (documented São Paulo *mananciais* rule applied):** Author–Claude agreement **90.1%**, **Cohen's κ = 0.832** (95% CI `0.721–0.926`); binary `WATER`/`NOT_WATER` **κ = 0.932** (`n = 59`, excluding `UNCERTAIN`).
- **Full 207-case blind second-model replication:** 3-label **κ = 0.836**; binary `WATER`/`NOT_WATER` **κ = 0.873**.

---

## 3. Netherlands XML Outcome & Party Validation (`n = 990` Water Cases)

`utils/nl_outcome_coding.py` (with ancillary *schadevergoeding*/*proceskosten* isolation and multi-step *hoger beroep* ordering) and `utils/nl_appellant_coding.py` (separating `WATER_UTILITY` vs. `ENERGY_UTILITY` and coding respondent `verweerder` authorities) were validated against blind LLM review and run across all **990** genuine Dutch water decisions (`validation/nl_outcomes/`):

- **Blind concordance:** **κ = 0.702** (`n = 166`) on 9-class administrative outcomes; **κ = 0.741** (`n = 140`) on appellant party classes.
- **Complete `v0.3.1` coverage:** `990 / 990` XML records retrieved (`0` fetch failures; `845` merits-decided challenges: `184 WIN`, `21 PARTIAL`, `640 LOSS` = **24.3%** upheld/partial, 95% Wilson CI `21.5%–27.3%`). Blind human check sheets (`manual_check_sample_BLIND.csv`, `manual_check_appellant_BLIND.csv`) remain open for human verification.

---

## 4. Brazilian Appellate Disposition & Canadian A2AJ Benchmarks

- **Brazil (`validation/brazil_outcomes/disposition_audit.py`):** After repairing negated *não provido* and cross-appeal patterns across `unclear` Brazilian summaries, appellate affirmances (`DESPROVIDO`, **2,477**, 71.9% of recognized dispositions) outnumber reversals (`PROVIDO`, **663**, 19.2%) nearly 4-to-1.
- **Canada (`api.a2aj.ca`):** Blind full-text coding of 150 Canadian citations demonstrated substantial undercounting under title-only metadata; applying A2AJ full texts across all **549** resolvable federal/appellate rows in `v0.3.1` expanded confirmed Canadian water cases from 163 to **261** and `indigenous_water` cases from 1 to **34**.
