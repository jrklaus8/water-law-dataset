# Global Water Law Judicial Decisions Dataset — `v0.3.1` Release Manifest (`2026-12-01`)

## 1. Deposit File & Cryptographic Checksum

| Field | Value |
|---|---|
| **Local Deposit Path** | `data/water_law_global_coded_v0.3.1.csv` (git-ignored; ready for Harvard Dataverse `10.7910/DVN/C9PEFS` & Zenodo `10.5281/zenodo.19836413` upload) |
| **Total Decisions** | **83,596** (`Brazil`: 11,724; `Canada`: 3,218; `Netherlands`: 68,654) |
| **File Size (bytes)** | `70,327,607` |
| **SHA-256** | `e12bb28c48d8ec2ebcc19ba88ea7654136d41fe4c67df371985175e11366e5d5` |
| **Columns (24)** | `country, tribunal, court_name, case_id, title, date, year, case_type, chamber, judge, legal_area, summary, url, hr_language, sust_language, governance_cat, win_loss, mp_involvement, indigenous_water, public_interest, post_marco_legal, nl_outcome, nl_appellant_type, nl_respondent_type` |

## 2. Improvements Over `v0.2.x` (Currently on Harvard Dataverse File `13765568`) and `v0.3.0`

1. **Global Water-Core False-Positive Filter (`not_water_related`):** Reclassifies `74,193` non-water keyword-scrape false positives (`88.8%` of the raw corpus), reducing the genuine `other_water` residual from `57,695` (`69.0%` in `v0.2.x`) to **`1,264` (`1.5%`)**.
2. **Brazil `TJSP` Metadata Repair (`PR #44`):** Restores `tribunal = 'TJSP'` and `court_name = 'Tribunal de Justiça de São Paulo'` on all **`1,884`** São Paulo rows that previously carried blank `tribunal` and `'Tribunal de Justiça do '` (`TJSP` total: `2,084`).
3. **Brazil Pure-Electricity Guard (`PR #42`):** Excludes synthetic macro `legal_area` (`'Direito à Água / Saneamento'`) from `_text` and routes pure electricity disputes (`energia elétrica` / `CPFL` / `Enel` / `Light` with zero water/sewage terms) to `not_water_related` instead of `connection_refusal`.
4. **Post-REURB (`Lei 13.465/2017`) & `post_marco_legal` (`Lei 14.026/2020`) Coding (`PR #2`):** Adds post-2017 `núcleo urbano informal` / `REURB` patterns to `informal_settlement` and adds the `post_marco_legal` binary indicator (`1` on/after 15 July 2020; `0` before).
5. **Canadian `A2AJ` Full-Text Enrichment (`PR #43`):** Applies direct full-text screening via the free public `api.a2aj.ca` corpus across **`549`** Canadian decisions (`ONCA, BCSC, BCCA, NSSC, FC, FCA, NSCA, SCC, TCC, CHRT, SST`), increasing confirmed Canadian water cases to `261` and `indigenous_water` cases from `1` to **`34`**.
6. **Complete Netherlands Water Outcome & Party Coding (`FUTURE_WORK.md` Priority 1):** Retrieves full XML from `data.rechtspraak.nl` and codes operative `Beslissing` outcomes (`nl_outcome`), appellant types (`nl_appellant_type`), and respondent types (`nl_respondent_type`) across **`100%` (`990 / 990`)** of genuine Dutch water-governance decisions (`0` fetch failures).
7. **Brazil `win_loss` Regex Repair (`F-08` & `F-09`) & Pre/Post-*Marco Legal* Analysis (`Priority 6`):** Anchors `\bdevid[oa]s?\b` and `\bleg[ií]tim[oa]s?\b` (so `corte indevido` and `suspensão indevida` no longer match `devido`/`legítima`), completes truncated stems (`indevid[oa]s?`, `ileg[ií]tim[oa]s?`), and fixes `caebs -> caesb`, correcting `536` Brazilian rows (`user_wins = 1,512` [`37.5%`], `utility_wins = 1,132` [`28.1%`], `mixed = 1,389` [`34.4%`] across `4,033` coded outcomes; `informal_settlement` user wins = `0`).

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

## 5. Netherlands Outcome & Party Coding (`n = 990` Water-Relevant Decisions)

- **Outcomes (`nl_outcome`):** `LOSS = 640` (`64.6%`), `WIN = 184` (`18.6%`), `PARTIAL = 21` (`2.1%`), `INADMISSIBLE = 45` (`4.5%`), `INTERIM = 27` (`2.7%`), `REMAND = 1` (`0.1%`), `UNCLASSIFIED = 71` (`7.2%`), `NO_TEXT = 1` (`0.1%`). Among **`845` merits-decided challenges** (`WIN + PARTIAL + LOSS`), challenges are upheld in full or in part in **`24.3%`** (`205 / 845`; Wilson 95% CI `21.5%–27.3%`; strict `WIN` `21.8%`, `184 / 845`).
- **Appellants (`nl_appellant_type`):** `PRIVATE_ANONYMISED = 524` (`52.9%`, upheld/partial `19.1%`), `COMPANY = 115` (`11.6%`, `33.7%`), `NGO_ASSOCIATION = 91` (`9.2%`, `28.8%`), `MUNICIPALITY = 27` (`2.7%`, `29.2%`), `MIXED = 24` (`2.4%`, `42.9%`), `STATE_BODY = 23` (`2.3%`, `25.0%`), `WATER_BOARD = 18` (`1.8%`, `33.3%`), `WATER_UTILITY = 2` (`0.2%`), `ENERGY_UTILITY = 2` (`0.2%`), `PROVINCE = 2` (`0.2%`), `UNKNOWN = 162` (`16.4%`, `26.6%`).
- **Respondents (`nl_respondent_type`):** Among the `422` captions naming the respondent authority, public bodies account for `99.5%` (`MUNICIPALITY = 179`, `STATE_BODY = 123`, `PROVINCE = 44`, `MIXED = 38`, `WATER_BOARD = 36`, `PRIVATE_ANONYMISED = 2`; `568` `UNKNOWN`).
