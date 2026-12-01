# Water Law Judicial Decisions Dataset

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19836413.svg)](https://doi.org/10.5281/zenodo.19836413)
[![Harvard Dataverse](https://img.shields.io/badge/Harvard%20Dataverse-doi%3A10.7910%2FDVN%2FC9PEFS-blue)](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/C9PEFS)
[![DANS](https://img.shields.io/badge/DANS%20SSH-doi%3A10.17026%2FSS%2FRVDBUF-orange)](https://ssh.datastations.nl/dataset.xhtml?persistentId=doi:10.17026/SS/RVDBUF)
[![OSF](https://img.shields.io/badge/OSF-osf.io%2Fadmrq-teal)](https://osf.io/admrq)
[![PyPI version](https://badge.fury.io/py/water-law-dataset.svg)](https://pypi.org/project/water-law-dataset/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Dashboard](https://img.shields.io/badge/Dashboard-Live%20Visualization-blueviolet)](https://jrklaus8.github.io/water-law-dataset/)

A collection of scrapers for building a comparative dataset of water law judicial decisions across Brazil (27 state courts), Canada (federal + provincial courts via CanLII), and the Netherlands (Raad van State + all 11 district courts via Rechtspraak.nl).

**Scope:** 2016–2026 | **Cases collected:** 83,596 decisions across Brazil, Canada, and Netherlands

### 📊 [Interactive Dashboard](https://jrklaus8.github.io/water-law-dataset/) · 🗺️ [Legal Last Mile Atlas (interactive preliminary results of the systematic review)](https://jrklaus8.github.io/water-law-dataset/atlas/) · 📄 [Preliminary Research PDF](docs/The_Legal_Last_Mile_Research.pdf) · 📋 [AI-Assisted Systematic Review (companion project)](legal-last-mile-systematic-review/README.md) · 🧭 [Start here for the review](legal-last-mile-systematic-review/START_HERE.md)

> **The Legal Last Mile** — Preliminary research examining administrative law, water access, and the limits of judicial inclusion across Brazil, Netherlands, and Canada. The Global Water Law Dataset is its empirical backbone.

This project traces back to a 2023 master's thesis comparing Brazilian and Canadian sanitation law under SDG 6/11. That thesis has been agentified with [Paper2Agent](https://github.com/jmiao24/Paper2Agent) and is now a queryable MCP server: see [`dissertation_agent/`](dissertation_agent/).

---

## Repository Structure

```
water-law-dataset/
├── scrapers/
│   ├── brazil/            # One scraper per accessible TJ court
│   │   ├── tjac_scraper.py   (TJAC – Acre,        ESAJ POST)
│   │   ├── tjdft_scraper.py  (TJDFT – Brasília,   Elasticsearch REST)
│   │   ├── tjpi_scraper.py   (TJPI – Piauí,       Rails GET)
│   │   ├── tjrj_scraper.py   (TJRJ – Rio de Janeiro, ASP.NET WebForms)
│   │   ├── tjrr_scraper.py   (TJRR – Roraima,     ESAJ POST)
│   │   ├── tjsc_scraper.py   (TJSC – Santa Catarina, ESAJ AJAX)
│   │   └── tjto_scraper.py   (TJTO – Tocantins,   PHP+Solr GET)
│   ├── canada/
│   │   ├── canlii_scraper.py          (CanLII REST API — requires free API key)
│   │   ├── canada_canlii_extra.py     (113 extra CanLII databases not in main scraper)
│   │   └── canada_ldh_scraper.py      (Legal Data Hunter semantic search — requires API key)
│   └── netherlands/
│       ├── rechtspraak_scraper.py     (Rechtspraak Open Data — no auth)
│       └── rechtspraak_expanded.py   (RvS/CBb/GHARL/HR extended crawl)
├── utils/
│   ├── merge_national.py           # Merges per-court JSON files into national CSV/XLSX
│   ├── make_progress_charts.py
│   ├── jurimetric_coding.py        # Regex-based coding engine (21 categories, 4 languages)
│   ├── nl_outcome_coding.py        # NL outcome coding pipeline (WIN/LOSS/.../UNCLEAR via regex + LLM fallback)
│   ├── post_marco_legal_analysis.py# Cross-tab connection_refusal/informal_settlement vs. Lei 14.026/2020 date split
│   ├── build_report.py             # Generate comparative DOCX report + 6 charts from coded CSV
│   └── integrate_dissertation.py   # Integrate dataset findings into a DOCX preliminary research
├── data/                      # Output directory (gitignored — add your JSON/CSV here)
├── .env.example
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/water-law-dataset.git
cd water-law-dataset
cp .env.example .env
# Edit .env and set OUTPUT_DIR and any API keys you need
```

### 2. Run a scraper

The court scrapers use only the Python standard library (Python 3.8+); `pip install` is not needed for them. The one exception is `scrapers/brazil/tjsp_transformation_loader.py`, which converts a hand-coded spreadsheet and needs `pandas` and `openpyxl`.

```bash
# Set output directory (or edit .env)
export OUTPUT_DIR=./data        # Linux/Mac
set OUTPUT_DIR=.\data           # Windows

# Run any scraper
python scrapers/brazil/tjsc_scraper.py
python scrapers/brazil/tjdft_scraper.py
python scrapers/netherlands/rechtspraak_scraper.py
```

Output is written to `$OUTPUT_DIR/<court>_cases_2016_2026.json`.

### 3. CanLII (Canada) — requires API key

```bash
# Register free at https://developer.canlii.org/
export CANLII_API_KEY=your_key_here
python scrapers/canada/canlii_scraper.py       # main CanLII keyword search
python scrapers/canada/canada_canlii_extra.py  # 113 additional CanLII databases
```

### 4. Legal Data Hunter (Canada, semantic search) — requires API key

The `canada_ldh_scraper.py` uses [Legal Data Hunter](https://legaldatahunter.com) to run semantic and keyword searches across the full CanLII corpus (94,502+ Canadian legal documents). This supplements the title-based CanLII API by surfacing cases where water law is the substance of the decision, not just the title.

```bash
export LDH_API_KEY=your_key_here
python scrapers/canada/canada_ldh_scraper.py
```

### 4. Merge into national dataset

```bash
pip install pandas openpyxl          # only needed for merge + charts
export DATA_DIR=./data
python utils/merge_national.py
python utils/make_progress_charts.py
```

---

## Brazilian Courts — Access Status

| UF | Court | Cases | Method | Status |
|----|-------|-------|--------|--------|
| SP | TJSP | 574 | ESAJ POST | ✅ Done |
| SC | TJSC | 1,224 | ESAJ AJAX | ✅ Done |
| RR | TJRR | 21 | ESAJ POST | ✅ Done |
| AC | TJAC | 33 | ESAJ POST | ✅ Done |
| PI | TJPI | 15 | Rails GET | ✅ Done |
| TO | TJTO | 17 | PHP+Solr GET | ✅ Done |
| DF | TJDFT | 8,421 | Elasticsearch REST | ✅ Done |
| RJ | TJRJ | 1,219 | ASP.NET WebForms | ✅ Done |
| SP | TJSP (1997–2015) | 200 | Hand-coded historical | ✅ Done |
| MG | TJMG | — | DWR + CAPTCHA | ❌ Blocked |
| BA | TJBA | — | GraphQL (server 500) | ❌ Blocked |
| PR | TJPR | — | Full-text too broad (334K results) | ❌ Blocked |
| CE | TJCE | — | ESAJ TLS error | ❌ Blocked |
| SE | TJSE | — | JSF + Turnstile CAPTCHA | ❌ Blocked |
| ES | TJES | — | JSF + Turnstile CAPTCHA | ❌ Blocked |
| AM | TJAM | — | CAS SSO required | ❌ Blocked |
| GO | TJGO | — | React SPA, no public API | ❌ Blocked |
| RO | TJRO | — | Angular SPA, no public API | ❌ Blocked |
| MT | TJMT | — | SPA, requires JS | ❌ Blocked |
| MS | TJMS | — | ESAJ timeout | ❌ Blocked |
| RS | TJRS | — | DNS/timeout | ❌ Blocked |
| PB | TJPB | — | Cloudflare 520 | ❌ Blocked |
| AP | TJAP | — | HTTP 403 | ❌ Blocked |
| RN | TJRN | — | HTTP 403 | ❌ Blocked |
| PE | TJPE | — | Timeout/DNS | ❌ Blocked |
| PA | TJPA | — | Timeout/DNS | ❌ Blocked |
| AL | TJAL | — | Timeout/DNS | ❌ Blocked |
| MA | TJMA | — | No jurisprudência endpoint | ❌ Blocked |

**Total collected:** 11,724 Brazilian cases — 11,524 from 8 courts (TJSP + TJSC + TJDFT + TJRJ + TJRR + TJAC + TJPI + TJTO) + 200 TJSP historical 1997–2015

**Netherlands total:** 68,654 cases — 50,871 appellate (RvS + CBb + GHARL, via rechtspraak_expanded.py) + 17,783 district courts (all 11 Rechtbanken, via rechtspraak_scraper.py)

**Canada total:** 3,218 cases — CanLII keyword search + CanLII extra databases + Legal Data Hunter semantic search + superior/appellate courts

**Grand total: 83,596 decisions**

---

## Search Queries Used

**Primary:** `água abastecimento fornecimento saneamento`  
**Secondary:** `corte suspensão fornecimento água`  
**Tertiary:** `proteção manancial recursos hídricos ambiental`

---

## Output JSON Schema

Each case record contains:

```json
{
  "tribunal": "TJSC",
  "estado": "SC",
  "num_processo": "0001234-56.2022.8.24.0001",
  "data_julgamento": "2022-03-15",
  "ano": 2022,
  "classe": "Apelação Cível",
  "camara_orgao": "1ª Câmara de Direito Público",
  "relator": "Des. João Silva",
  "ementa": "DIREITO À ÁGUA. Fornecimento. ...",
  "url": "https://..."
}
```

---

## Legal Note

These scrapers query publicly accessible jurisprudência portals. All decisions are public court records. This dataset is intended for academic comparative law research.

---

## Acknowledgements

### Scholarly Inspiration

I would like to acknowledge that this research was inspired by the work of LaDawn Haglund in comparative water law, water governance, and the judicialization of water and sanitation. Her scholarship, particularly Water Governance and Social Justice in São Paulo, Brazil, has shaped my understanding of the relationship between law, policy, and access to essential resources. Having had the opportunity to work with her as a research assistant, I remain especially grateful for her encouragement to study water law in Brazil through a comparative and global lens. Her research continues to serve as an important foundation and reference for this project

Selected publications:
- Haglund, L. (2014). [Water Governance and Social Justice in São Paulo, Brazil](https://ui.adsabs.harvard.edu/abs/2014WaPol..16S..78H/abstract). *Water Policy*, 16(S2), 78–97.
- Haglund, L. (2019). [Can Human Rights Challenge Neoliberal Logics? Evidence from Water and Sanitation Rulings in São Paulo, Brazil](https://www.cambridge.org/core/books/abs/economic-and-social-rights-in-a-neoliberal-world/can-human-rights-challenge-neoliberal-logics-evidence-from-water-and-sanitation-rulings-in-sao-paulo-brazil/CA46C96661D045816C8173F6CC6116DC). In *Economic and Social Rights in a Neoliberal World*. Cambridge University Press.
- Haglund, L. (2019). [Sustainable Urban Water Governance and Human Rights](https://www.mdpi.com/2071-1050/11/19/5314). *Sustainability*, 11(19), 5314.

---

### Tools and Platforms

**[Legal Data Hunter](https://legaldatahunter.com)** — semantic legal search across 18M+ decisions from 110+ countries. An outstanding tool for comparative legal research that goes well beyond keyword matching. The Canadian component of this dataset was significantly enriched through LDH's semantic search over the full CanLII corpus. If you're building a legal dataset or doing cross-jurisdictional research, Legal Data Hunter is genuinely worth checking out.

**[CanLII](https://www.canlii.org)** — the Canadian Legal Information Institute, whose free public API made systematic collection of Canadian case law possible.

**[Rechtspraak.nl](https://www.rechtspraak.nl)** — the Dutch courts' open data portal, which provides structured XML access to published decisions.

If you use it in your own work, please cite:

> Klaus, C. (2026). *Global Water Law Judicial Decisions Dataset* (v0.3.0). Zenodo. https://doi.org/10.5281/zenodo.19836413

Also archived at:
- Harvard Dataverse: https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/C9PEFS
- DANS Data Station SSH: https://ssh.datastations.nl/dataset.xhtml?persistentId=doi:10.17026/SS/RVDBUF
- OSF: https://osf.io/admrq

---

## AI Disclosure

This dataset was built with the assistance of **Claude** (Anthropic) and **Antigravity** (Google DeepMind), which served as AI assistants. Specifically, they assisted with:

- **Scraper development** — writing and debugging the web scrapers for Brazilian state courts (TJDFT, TJRJ, and others), CanLII (Canada), and Rechtspraak.nl (Netherlands), including handling authentication challenges, pagination logic, and anti-scraping measures (Claude)
- **Data pipeline** — developing the merge, deduplication, and normalization scripts (`merge_national.py`; an earlier `merge_all_countries.py` is not in this repository) (Claude)
- **Jurimetric coding engine** — designing and implementing the regex-based coding engine (`jurimetric_coding.py`) for all seven variables across four languages (Portuguese, English, Dutch, French) (Claude)
- **Repository and deposit workflows** — automating deposits to Zenodo, Harvard Dataverse, DANS, and OSF via their respective APIs (Claude)
- **Quality control** — identifying and filing issues with upstream legal data sources (worldwidelaw/legal-sources issues #74–77) (Claude)
- **Dataset Consistency** — performing an audit of possible contradictions and stale data in the repository, and correcting documentation discrepancies (Antigravity)

All research design decisions, methodological choices, variable definitions, and intellectual interpretations are those of the human researcher (Claudio Klaus Junior). Claude and Antigravity served as technical research infrastructure tools throughout the data collection and auditing phases.

---

## Known Limitations

### Outcome Coding Gap — Netherlands (68,654 cases)

The Netherlands sub-dataset classifies dispute *type* across 21 jurimetric categories but does not carry outcome coding. We know what was litigated; we do not know who won.

This means that claims about whether administrative litigation in the Netherlands *expands* water and sanitation access, *delays* it, or merely *reshuffles* permits among institutional and corporate actors remain inferential. The near-zero connection-refusal litigation finding (8 cases of 68,654) tells us the Dutch Awb absorbs disputes pre-litigation — but it does not tell us whether the small number of cases that do reach the Raad van State are decided in favour of access-seekers or incumbents.

**A ready-to-run path to closing this gap now exists:** `utils/nl_outcome_coding.py` retrieves each decision's full text from the rechtspraak.nl Open Data API, extracts the *Beslissing* (operative conclusion), and classifies it as `WIN`/`LOSS`/`PARTIAL`/`INADMISSIBLE`/`REMAND`/`UNCLEAR` via a validated regex pass (~87% accuracy) with an LLM fallback for the residue (~96% combined). See [`FUTURE_WORK.md`](./FUTURE_WORK.md) Priority 1 for the full methodology and runtime/checkpointing notes (~2 hours for all 68,654 cases).

**Future researchers:** see [`FUTURE_WORK.md`](./FUTURE_WORK.md) for a full methodological roadmap for adding outcome coding to this dataset, including decision-text retrieval via the Dutch rechtspraak.nl API and a validated regex + LLM classification protocol.

### Brazil Outcome Coding Audit

The Brazil sub-dataset carries outcome coding, but the coding was AI-assisted. A gold-standard validation has been partially executed: a stratified sample of 207 `not_water_related` decisions was hand-coded (author, May 2026), yielding a population-weighted filter precision of 99.79%. A full independent second-coder pass on the `informal_settlement` and `connection_refusal` subcategories is still recommended before downstream causal inference; a 91-decision kappa template (`validation/coder2_labels_template.csv`) is ready for distribution to a bilingual research assistant.

### Canada Coverage

The Ontario sub-dataset (3,218 cases) focuses on reported decisions from CanLII and does not include unreported Environmental Review Tribunal or Ontario Licence Appeal Tribunal decisions, which may carry a disproportionate share of access-to-water disputes.

---

## Companion Project: AI-Assisted Systematic Review

**➡️ [Read the full AI-assisted systematic review here](legal-last-mile-systematic-review/README.md)** · [How AI was used and what a human checked](legal-last-mile-systematic-review/AI_USE_STATEMENT.md)

[`legal-last-mile-systematic-review/`](legal-last-mile-systematic-review/) is a separate, companion research project in this repository: an **AI-assisted** systematic review (most screening, extraction, appraisal and synthesis drafting was done by a large language model under the researcher's direction; see its AI-use statement) (with contingent, restricted meta-analysis) of the *household-level* empirical literature on legal and administrative barriers to water and sanitation access. It is deliberately **not** merged with the judicial dataset above — litigation is a selected pathway, not a representative sample of administrative exclusion, so the two evidence bases are kept separate and only triangulated.

**Status as of 2026-09-28** (both the database search and full-text
retrieval are now closed by researcher decision — see below):

| Stage | Status |
|---|---|
| Search | Closed 2026-09-11; 34,594 raw records → 27,481 unique after deduplication |
| Title/abstract screening | Complete, double-reviewed: 3,659 include / 6 exclude, zero conflicts |
| Full-text retrieval/screening | **Closed 2026-09-28** (institutional access to further providers exhausted): 2,277 of 3,659 records actually screened (62.2%) — **1,072 include / 1,205 exclude** (after two duplicate records were merged and S356 excluded on full text, 2026-09-28); 1,382 permanently unretrieved (1,383 at the closure; the PI added two records and returned one on 2026-10-14) |
| Extraction (92-field codebook) | Fully caught up with the closed screening population: 1,072 studies extracted |
| Risk-of-bias appraisal | **Complete corpus-wide.** All 1,080 studies carry a correctly design-matched tool; all 1,072 to which one applies carry a completed rating (no study is now tagged NONE) — a disclosed, rule-based batch appraisal, not a signalling-question-level read of every source document |
| Evidence classification | Caught up with extraction: 225 studies quantitative-synthesis-eligible, 984 qualitative-synthesis-eligible |
| Quantitative synthesis | 59 effect-size rows extracted (62 at 2026-09-28; the PI's scope rulings of 2026-10-13 and 14 removed five and added two (S1166 and S1169)); **zero currently pooled** — a disclosed, expected result of a review that refuses to manufacture statistical comparability, not stalled work. Corpus-level feasibility judgment and all three structured (SWiM) syntheses are complete: no family clears the bar for meta-analysis |

This is an unusually large and comprehensive AI-assisted systematic review for its
fields (administrative law, comparative law, sociolegal studies), closed
on the researcher's own judgment that the corpus is sufficient — not a
claim of exhaustive retrieval. Every figure above, and every material
limitation and irregularity behind it — a caught-and-fixed multi-agent
data-corruption incident, an unusually high 99.8% inter-reviewer
agreement rate that was flagged and confirmed rather than treated as
routine, known duplicate-record cases from cross-database DOI-formatting
drift, a named systemic PDF-delivery-tool failure mode, and the exact
terms of both phase closures — is documented in full, without
simplification, in the project's own
[`README.md`](legal-last-mile-systematic-review/README.md). That document
is written as a standalone audit record for anyone continuing or
reviewing this work, not a summary for display, and is the place to start
before opening any other file in that folder.

---

## Transparency, audit and contribution documents

Written during an AI-assisted self-audit on 2026-10-27 (not an official university review, certification, ethics approval or legal opinion). Start with the [audit report](docs/audit-report.md): it lists what was checked, what was found and what still needs a decision.

| Document | What it covers |
|---|---|
| [`docs/audit-report.md`](docs/audit-report.md) · [`findings-register.csv`](docs/findings-register.csv) | Findings with severity, location, evidence and status; reproducibility and AI-transparency assessments; risk register; outstanding decisions |
| [`docs/research-protocol.md`](docs/research-protocol.md) | How the dataset was designed, collected, coded and validated, as far as the repository shows |
| [`docs/data-management.md`](docs/data-management.md) · [`docs/source-register.md`](docs/source-register.md) | Data held, storage, personal data, licences; every source and what is not known about its terms |
| [`docs/ai-use-and-disclosure.md`](docs/ai-use-and-disclosure.md) | Every AI tool and use the repository records, and what is not recorded |
| [`docs/reproducibility.md`](docs/reproducibility.md) · [`docs/limitations.md`](docs/limitations.md) | Commands and what to expect; what the work cannot support |
| [`docs/standards-matrix.md`](docs/standards-matrix.md) · [`docs/release-checklist.md`](docs/release-checklist.md) | Institutional and community requirements with status; what to settle before a release |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`CHANGELOG.md`](CHANGELOG.md) | How to contribute and report problems; change history |

Run the offline tests with `python3 -m unittest discover -s tests -v`.

---

## License

MIT
