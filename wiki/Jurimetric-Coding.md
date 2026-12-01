# Jurimetric Coding (`v0.3.1`)

The dataset includes **11 jurimetric variables** (plus 13 standardized metadata columns = 24 columns total) coded by `utils/jurimetric_coding.py` (pure Python standard library), `utils/nl_outcome_coding.py`, and `utils/nl_appellant_coding.py` across Portuguese, English, Dutch and French. All figures below are for **Release `v0.3.1`** (83,596 scraped decisions; **9,403 genuine water-governance decisions**: Brazil 8,152 · Netherlands 990 · Canada 261). Full country tables are on [[Key Findings]]; the multi-coder audit is on [[Validation]].

---

## Variables

### 1. `hr_language` — Human rights / right-to-water framing
**Definition:** whether a water-relevant decision treats water access as a fundamental right rather than a commercial service dispute (matched on summary/full-text body, never synthetic `legal_area` tags).

| Country | Water-Relevant (`n`) | HR language | % of Water Cases |
|---------|---------------------:|------------:|-----------------:|
| Brazil | 8,152 | 201 | 2.47% |
| Canada | 261 | 4 | 1.53% |
| Netherlands | 990 | 0 | 0.00% |

### 2. `sust_language` — Sustainability / environmental framing
**Definition:** whether a water-relevant decision invokes sustainability, environmental protection or intergenerational equity: **228 cases globally** (Brazil 155 · Canada 51 · Netherlands 22).

### 3. `governance_cat` — Governance category (21 values)
**Definition:** primary dispute type across 19 substantive categories plus 2 residual/filter classes:

| Group | Categories |
|-------|-----------|
| Household service | `tariff_dispute` (5,436), `connection_refusal` (1,170), `sanitation_sewage` (312), `pipe_leak_damage` (190), `water_infrastructure_contract` (73), `water_quality` (58), `informal_settlement` (28, incl. post-2017 REURB), `water_theft_fraud` (25) |
| Resource & infrastructure | `riparian_waterway` (142), `irrigation_agricultural` (41), `groundwater` (39), `hydroelectric_dam` (26), `regulatory_permit` (22), `fisheries_water` (8) |
| Environment, flood & planning | `flood_protection` (213), `flooding` (110), `spatial_planning_water` (98), `waterboard_governance` (79), `environmental_protection` (69) |
| Residual & filter | `other_water` (**1,264 decisions = 1.51%**, down from 69.0% in v0.2.x), `not_water_related` (**74,193 decisions = 88.75%**) |

### 4. `win_loss` — Summary-level litigation outcome *(Brazil)*
- `user_wins`: **1,512** (37.5% of 4,033 coded outcomes, after repairing F-08/F-09 `indevido` vs. `devido` patterns)
- `utility_wins`: **1,132** (28.1%)
- `mixed`: **1,389** (34.4%)
- `unclear`: **7,691** (especially administrative docket headers in TJDFT; a tail-disposition appellate parser in `validation/brazil_outcomes/` confirms 71.9% affirmances `DESPROVIDO` vs. 19.2% reversals `PROVIDO`).

### 5. `mp_involvement` — Ministério Público *(Brazil)*
Public-interest participation by the Ministério Público or *ação civil pública* in water-relevant cases: **240 cases** (2.9% of Brazilian water decisions).

### 6. `indigenous_water` — Indigenous / First Nations water rights
**Result in `v0.3.1`: 35 cases globally (34 in Canada = 13.0% of Canadian water cases; 1 in Brazil).** Enriching 549 Canadian citations with full texts from the open Access to Administrative Justice (`api.a2aj.ca`) corpus increased detected Canadian Indigenous water cases from 1 (under title-only matching) to 34.

### 7. `public_interest` — Collective / public-interest framing
Collective action or diffuse/public-interest water litigation: **1,665 cases** (Brazil 1,612 · Canada 53).

### 8. `post_marco_legal` — Post-*Marco Legal do Saneamento* (`Lei 14.026/2020`, Brazil)
Binary indicator (`1` for decisions dated on or after 15 July 2020, `0` before): **5,066** post-reform vs. **3,555** pre-reform (3,103 unparseable/missing date).

### 9–11. `nl_outcome`, `nl_appellant_type`, `nl_respondent_type` — Dutch XML Outcome & Party Coding (`n = 990`)
Populated across **100% (`990 / 990`)** of genuine Dutch water decisions via Rechtspraak Open Data XML:
- `nl_outcome`: `LOSS` 640 · `WIN` 184 · `PARTIAL` 21 · `INADMISSIBLE` 45 · `INTERIM` 27 · `REMAND` 1 · `UNCLASSIFIED` 71 · `NO_TEXT` 1 (`24.3%` upheld/partial across `845` merits-decided challenges).
- `nl_appellant_type`: `PRIVATE_ANONYMISED` 524 · `COMPANY` 115 · `NGO_ASSOCIATION` 91 · `MUNICIPALITY` 27 · `MIXED` 24 · `STATE_BODY` 23 · `WATER_BOARD` 18 · `PROVINCE`/`UTILITY` 6 · `UNKNOWN` 162.
- `nl_respondent_type`: public authorities account for 99.5% of 422 explicitly parsed captions (`MUNICIPALITY` 179 · `STATE_BODY` 123 · `PROVINCE` 44 · `MIXED` 38 · `WATER_BOARD` 36 · `PRIVATE_ANONYMISED` 2; `UNKNOWN` 568).

---

> **Separate from the systematic review.** The systematic review ([[Systematic Review]]) codes empirical studies, not court decisions, with its own 92-field extraction codebook.
