# Key Findings (`v0.3.1`)

Summary of jurimetric analysis across **83,596 scraped judicial decisions (2016–2026)** isolating **9,403 genuine water-governance decisions** — Brazil (`8,152` of `11,724`), Netherlands (`990` of `68,654`), and Canada (`261` of `3,218`).  
Dataset DOI: [10.5281/zenodo.19836413](https://doi.org/10.5281/zenodo.19836413) · **Version: `v0.3.1` (December 2026)**

> **Looking for the systematic review?** These are results from the court-decisions dataset. The AI-assisted systematic review and its interactive Atlas are on the [[Systematic Review]] page.

---

## Brazil — Administrative Gatekeeping in Action (`8,152` Water Cases of `11,724` Scraped)

| Category | Count | % of Water Cases (`8,152`) | % of Raw (`11,724`) |
|---|---:|---:|---:|
| Tariff disputes (`tariff_dispute`) | 5,425 | 66.5% | 46.3% |
| Connection refusal (`connection_refusal`) | 1,158 | 14.2% | 9.9% |
| Other water (`other_water` residual) | 853 | 10.5% | 7.3% |
| Sanitation / sewage (`sanitation_sewage`) | 247 | 3.0% | 2.1% |
| Pipe leak / damage (`pipe_leak_damage`) | 189 | 2.3% | 1.6% |
| Infrastructure / PPP contract | 73 | 0.9% | 0.6% |
| Water quality (`water_quality`) | 44 | 0.5% | 0.4% |
| **Informal settlement / REURB (`informal_settlement`)** | **27** | **0.33%** | **0.23%** |
| Remaining 9 water categories combined | 136 | 1.7% | 1.2% |
| *Filtered non-water (`not_water_related`)* | *3,572* | — | *30.5%* |

- **Administrative Ghost confirmed:** Even after adding post-2017 land-regularization terms (`Lei 13.465/2017`: `REURB`, *núcleo urbano informal*) and filtering out pure electricity disputes, informal settlement water litigation represents just **27 of 8,152 water decisions (0.33%)**, whereas tariff disputes (**66.5%**) and connection/cutoff disputes among metered users (**14.2%**) dominate.
- **Outcomes & framing:** Among 4,033 summary-coded outcomes (after repairing F-08/F-09 `indevido` vs. `devido` patterns), users prevail in **37.5%** (`1,512`), utilities in **28.1%** (`1,132`), and **34.4%** (`1,389`) are mixed (`0%` user wins in `informal_settlement`). Right-to-water framing (`hr_language`) appears in **201 water decisions (2.5%)**, Ministério Público participation in **240 (2.9%)**, and across **5,194** dated water decisions (`2,292` before vs. `2,902` on/after the 15 July 2020 *Marco Legal do Saneamento*, `Lei 14.026/2020`), tariff disputes stay at ~73–74% while `informal_settlement` remains near zero (`0.65%` pre-reform vs. `0.38%` post-reform, `0%` user wins in both).

---

## Netherlands — Pre-Litigation Absorption & Administrative Outcomes (`990` Water Cases of `68,654` Scraped)

| Category | Count | % of Water Cases (`990`) | % of Raw (`68,654`) |
|---|---:|---:|---:|
| Other water (`other_water` residual) | 338 | 34.1% | 0.49% |
| Flood protection (`flood_protection`) | 212 | 21.4% | 0.31% |
| Spatial planning / *watertoets* (`spatial_planning_water`) | 98 | 9.9% | 0.14% |
| Waterboard governance (`waterboard_governance`) | 79 | 8.0% | 0.12% |
| Riparian / waterway (`riparian_waterway`) | 76 | 7.7% | 0.11% |
| Flooding / *waterschade* (`flooding`) | 73 | 7.4% | 0.11% |
| Environmental / Natura 2000 | 32 | 3.2% | 0.05% |
| Groundwater (`groundwater`) | 29 | 2.9% | 0.04% |
| Sanitation / *riolering* (`sanitation_sewage`) | 23 | 2.3% | 0.03% |
| **Connection refusal (`connection_refusal`)** | **8** | **0.8%** | **0.012%** |
| Remaining 5 water categories combined | 22 | 2.2% | 0.03% |
| *Filtered non-water (`not_water_related`)* | *67,664* | — | *98.56%* |

- **Complete XML outcome & party coding (`n = 990`, 0 fetch failures):** Across **845 merits-decided challenges**, **24.3%** (`205 / 845`: `184 WIN` + `21 PARTIAL`, 95% Wilson CI `21.5%–27.3%`) are upheld in full or in part, while **75.7%** (`640`) are dismissed (`45 INADMISSIBLE`, `27 INTERIM`, `1 REMAND`, `71 UNCLASSIFIED`, `1 NO_TEXT`).
- **Who wins in Dutch water litigation:** Corporate appellants (`COMPANY`, `33.7%`, `n = 101`), water boards (`33.3%`, `n = 15`), municipalities (`29.2%`, `n = 24`), and NGOs/foundations (`28.8%`, `n = 80`) succeed more often than anonymised `[naam]` appellants (`19.1%`, `n = 451`, 95% CI `15.7%–22.9%`), while household tariff disputes (0) and informal settlement disputes (0) are completely absent.

---

## Canada — Fragmented Opacity & Indigenous Water Recovery (`261` Water Cases of `3,218` Scraped)

| Category | Count | % of Water Cases (`261`) | % of Raw (`3,218`) |
|---|---:|---:|---:|
| Other water (`other_water` residual) | 73 | 28.0% | 2.27% |
| Sanitation / wastewater (`sanitation_sewage`) | 42 | 16.1% | 1.31% |
| Riparian / waterway (`riparian_waterway`) | 42 | 16.1% | 1.31% |
| Irrigation / agricultural (`irrigation_agricultural`) | 38 | 14.6% | 1.18% |
| Flooding (`flooding`) | 12 | 4.6% | 0.37% |
| Tariff / utility rate (`tariff_dispute`) | 11 | 4.2% | 0.34% |
| Environmental protection | 11 | 4.2% | 0.34% |
| Regulatory / Water Act permit | 10 | 3.8% | 0.31% |
| Connection refusal (`connection_refusal`) | 4 | 1.5% | 0.12% |
| Remaining 7 water categories combined | 18 | 6.9% | 0.56% |
| *Filtered non-water (`not_water_related`)* | *2,957* | — | *91.89%* |

- **Indigenous water recovery via A2AJ full texts (`v0.3.1`):** Enriching **549** Canadian federal, appellate, and superior court citations via `api.a2aj.ca` increased confirmed `indigenous_water` cases from **1** (title-only) to **34 (13.0% of Canadian water decisions)**, demonstrating that First Nations water governance litigation frequently appears under constitutional or party captions that omit the word "water" from the title.

---

## Comparative Summary (`v0.3.1`)

| Dimension | Brazil | Canada | Netherlands |
|---|---|---|---|
| Scraped / Genuine water cases | 11,724 / **8,152** | 3,218 / **261** | 68,654 / **990** |
| Dominant water dispute | Tariff (66.5%) | Sanitation & riparian (32.2%) | Flood & spatial planning (31.3%) |
| Connection refusal | 1,158 (14.2%) | 4 (1.5%) | 8 (0.8%) |
| Informal settlement (incl. REURB) | 27 (0.33%) | 1 (0.4%) | 0 (0%) |
| Right-to-water framing | 201 (2.5%) | 4 (1.5%) | 0 (0%) |
| Indigenous water rights | 1 (<0.1%) | **34 (13.0%)** | 0 (0%) |
| Challenger / user success | 37.5% user wins (of 4,033) | Not coded | 24.3% upheld/partial (of 845) |
| Legal Last Mile model | Rights-declared, administration-deficient | Fragmented opacity | Pre-litigation absorption |

---

*Dataset `v0.3.1` · December 2026*
