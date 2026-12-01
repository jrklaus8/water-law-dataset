# Dataset Overview

## Scope

The Global Water Law Judicial Decisions Dataset is a comparative jurimetric corpus covering:

- **Time period:** 2016–2026 (primary) + 200 historical TJSP decisions 1997–2015 (included in the Brazil total)
- **Countries:** Brazil, Canada, Netherlands
- **Total cases:** **83,596** scraped decisions (**9,403** genuine water-governance cases: Brazil 8,152 of 11,724 · Netherlands 990 of 68,654 · Canada 261 of 3,218)
- **Version:** 0.3.1 (December 2026)
- **Variables:** 11 jurimetric variables (including `post_marco_legal` and NL XML outcome/party fields), with a 21-value governance category (see [[Jurimetric Coding]])
- **Water relevance:** 74,193 decisions are coded `not_water_related` (99.77%–99.79% population-weighted filter precision), reducing genuine `other_water` to 1,264 (1.51%); see [[Validation]]

## Data Sources

### Brazil

| Court | State | Method | Cases |
|-------|-------|--------|-------|
| TJDFT | Brasília (DF) | Elasticsearch REST API | 8,421 |
| TJSC | Santa Catarina | ESAJ AJAX | 1,224 |
| TJRJ | Rio de Janeiro | ASP.NET WebForms | 1,219 |
| TJSP | São Paulo | ESAJ POST | 574 |
| TJRR | Roraima | ESAJ POST | 21 |
| TJAC | Acre | ESAJ POST | 33 |
| TJPI | Piauí | Rails GET | 15 |
| TJTO | Tocantins | PHP+Solr GET | 17 |
| TJSP (historical) | São Paulo | Hand-coded 1997–2015 | 200 |

**Search queries used:**
- Primary: `água abastecimento fornecimento saneamento`
- Secondary: `corte suspensão fornecimento água`
- Tertiary: `proteção manancial recursos hídricos ambiental`

### Canada

| Source | Method | Cases |
|--------|--------|-------|
| CanLII REST API (main) | Keyword search | 228 |
| CanLII Extra (113 databases) | Extended keyword search | 157 |
| Superior/appellate courts | Expanded keyword run | 2,833 |

**Total: 3,218 cases.** In v0.3.1, all **549** resolvable federal, appellate, and superior court citations (`ONCA`, `BCSC`, `BCCA`, `NSSC`, `FC`, `FCA`, `NSCA`, `SCC`, `TCC`, `CHRT`, `SST`) are enriched with full decision texts and public URLs from the open Access to Administrative Justice (`api.a2aj.ca`) corpus, recovering **261 confirmed water-governance decisions** and **34 Indigenous water-rights decisions** (up from 1 under title-only matching).

### Netherlands

| Source | Method | Cases |
|--------|--------|-------|
| Appellate courts (RvS + CBb + GHARL) | Expanded crawler (`rechtspraak_expanded.py`) | 50,871 |
| District courts (all 11 Rechtbanken) | Rechtspraak API (`rechtspraak_scraper.py`) | 17,783 |
| **Total** | | **68,654** |

Data collected via the [Rechtspraak Open Data API](https://data.rechtspraak.nl/) — fully open, no authentication required.

## Unified Schema

Every case in the merged CSV/XLSX has these columns:

| Column | Description |
|--------|-------------|
| `country` | Brazil / Canada / Netherlands |
| `tribunal` | Court abbreviation (e.g., TJDFT, CanLII, RvS) |
| `court_name` | Full court name |
| `case_id` | Process number / ECLI / CanLII citation |
| `title` | Case title (Canada/NL) |
| `date` | Decision date (YYYY-MM-DD) |
| `year` | Decision year |
| `case_type` | Procedural class (e.g., Apelação Cível) |
| `chamber` | Chamber/panel name |
| `judge` | Reporting judge (relator) |
| `legal_area` | Legal domain (rechtsgebied) |
| `summary` | Case summary / ementa / inhoudsindicatie |
| `url` | Source URL |

## Deduplication

Cases are deduplicated per country using:
- **Brazil:** `num_processo` (unique process number)
- **Canada:** `citation` (CanLII citation string)
- **Netherlands:** `ecli` (European Case Law Identifier)

## Known limitations

- **Outcome coding.** Brazil carries summary-level `win_loss` coding (3,907 coded outcomes) plus a tail-disposition appellate audit, and in v0.3.1 **100% of genuine Dutch water decisions (990 of 990)** carry XML `Beslissing` outcome (`nl_outcome`) and party (`nl_appellant_type`, `nl_respondent_type`) coding (24.3% upheld/partial across 845 decided challenges). Both are rule/AI-coded; human completion of the blind validation sheets remains recommended. Canada carries no outcome coding.
- **Canada coverage.** The Canadian sub-dataset concentrates on reported decisions from CanLII and omits unreported tribunal decisions (for example Environmental Review Tribunal and Licence Appeal Tribunal), which may carry a disproportionate share of access-to-water disputes.
- **Brazil coverage.** Nineteen of 27 state courts were blocked or untestable (CAPTCHAs, SPAs without public APIs, TLS errors, timeouts); the Brazilian corpus covers eight courts. See [[Scrapers]].

## Related project

The AI-assisted systematic review of the research literature on the same question is described on [[Systematic Review]]; it is a separate evidence base and does not use this dataset's court decisions.
