# Global Water Law Judicial Decisions Dataset — `v0.3.1` Release Manifest (`2026-12-01`)

## 1. Deposit File & Cryptographic Checksum

| Field | Value |
|---|---|
| **Local Deposit Path** | `data/water_law_global_coded_v0.3.1.csv` (git-ignored; ready for Harvard Dataverse `10.7910/DVN/C9PEFS` & Zenodo `10.5281/zenodo.19836413` upload) |
| **Total Decisions** | **83,596** (`Brazil`: 11,724; `Canada`: 3,218; `Netherlands`: 68,654) |
| **File Size (bytes)** | `69,964,200` |
| **SHA-256** | `2ae49b8ace98005ae0701783efb2ecdcc77a615614b813a17c5979b142a59715` |
| **Columns (21)** | `country, tribunal, court_name, case_id, title, date, year, case_type, chamber, judge, legal_area, summary, url, hr_language, sust_language, governance_cat, win_loss, mp_involvement, indigenous_water, public_interest, post_marco_legal` |

## 2. Improvements Over `v0.2.x` (Currently on Harvard Dataverse File `13765568`) and `v0.3.0`

1. **Global Water-Core False-Positive Filter (`not_water_related`):** Reclassifies `74,193` non-water keyword-scrape false positives (`88.8%` of the raw corpus), reducing the genuine `other_water` residual from `57,695` (`69.0%` in `v0.2.x`) to **`1,264` (`1.5%`)**.
2. **Brazil `TJSP` Metadata Repair (`PR #44`):** Restores `tribunal = 'TJSP'` and `court_name = 'Tribunal de Justiça de São Paulo'` on all **`1,884`** São Paulo rows that previously carried blank `tribunal` and `'Tribunal de Justiça do '` (`TJSP` total: `2,084`).
3. **Brazil Pure-Electricity Guard (`PR #42`):** Excludes synthetic macro `legal_area` (`'Direito à Água / Saneamento'`) from `_text` and routes pure electricity disputes (`energia elétrica` / `CPFL` / `Enel` / `Light` with zero water/sewage terms) to `not_water_related` instead of `connection_refusal`.
4. **Post-REURB (`Lei 13.465/2017`) & `post_marco_legal` (`Lei 14.026/2020`) Coding (`PR #2`):** Adds post-2017 `núcleo urbano informal` / `REURB` patterns to `informal_settlement` and adds the `post_marco_legal` binary indicator (`1` on/after 15 July 2020; `0` before).
5. **Canadian `A2AJ` Full-Text Enrichment (`PR #43`):** Applies direct full-text screening via the free public `api.a2aj.ca` corpus across **`549`** Canadian decisions (`ONCA, BCSC, BCCA, NSSC, FC, FCA, NSCA, SCC, TCC, CHRT, SST`), resolving title-only keyword ambiguity (`other_water` in Canada drops from `58` title-only to `73`).

## 3. Global & Per-Country Governance Distribution (`v0.3.1`)

| Category | Global (`83,596`) | Brazil (`11,724`) | Canada (`3,218`) | Netherlands (`68,654`) |
|---|---:|---:|---:|---:|
| `not_water_related` | 74,193 (88.75%) | 3,572 | 2,957 | 67,664 |
| `tariff_dispute` | 5,436 (6.50%) | 5,425 | 11 | 0 |
| `other_water` | 1,264 (1.51%) | 853 | 73 | 338 |
| `connection_refusal` | 1,170 (1.40%) | 1,158 | 4 | 8 |
| `sanitation_sewage` | 312 (0.37%) | 247 | 42 | 23 |
| `flood_protection` | 213 (0.25%) | 0 | 1 | 212 |
| `pipe_leak_damage` | 190 (0.23%) | 189 | 1 | 0 |
| `riparian_waterway` | 142 (0.17%) | 24 | 42 | 76 |
| `flooding` | 110 (0.13%) | 25 | 12 | 73 |
| `spatial_planning_water` | 98 (0.12%) | 0 | 0 | 98 |
| `waterboard_governance` | 79 (0.09%) | 0 | 0 | 79 |
| `water_infrastructure_contract` | 73 (0.09%) | 73 | 0 | 0 |
| `environmental_protection` | 69 (0.08%) | 26 | 11 | 32 |
| `water_quality` | 58 (0.07%) | 44 | 3 | 11 |
| `irrigation_agricultural` | 41 (0.05%) | 2 | 38 | 1 |
| `groundwater` | 39 (0.05%) | 8 | 2 | 29 |
| `informal_settlement` | 28 (0.03%) | 27 | 1 | 0 |
| `hydroelectric_dam` | 26 (0.03%) | 16 | 5 | 5 |
| `water_theft_fraud` | 25 (0.03%) | 25 | 0 | 0 |
| `regulatory_permit` | 22 (0.03%) | 9 | 10 | 3 |
| `fisheries_water` | 8 (0.01%) | 1 | 5 | 2 |

## 4. Secondary Jurimetric Indicators (`v0.3.1`, Water-Relevant Cases Only)

| Indicator | Brazil | Canada | Netherlands | Global |
|---|---:|---:|---:|---:|
| Human rights / right-to-water (`hr_language`) | 201 | 4 | 0 | 205 |
| Sustainability / environmental (`sust_language`) | 155 | 51 | 22 | 228 |
| Ministério Público (`mp_involvement`) | 240 | 0 | 0 | 240 |
| Indigenous water rights (`indigenous_water`) | 1 | 34 | 0 | 35 |
| Collective / public interest (`public_interest`) | 1,612 | 53 | 0 | 1,665 |
