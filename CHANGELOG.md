# Changelog

All notable changes to the repository root (the court-decision dataset tools and documentation) are recorded here. The systematic review keeps its own, much more detailed log in [`legal-last-mile-systematic-review/CHANGELOG.md`](legal-last-mile-systematic-review/CHANGELOG.md).

The format follows [Keep a Changelog](https://keepachangelog.com/); versions follow the numbers in `pyproject.toml` and `CITATION.cff`. History before version 0.3.0 is **not reconstructed here**: it is in Git history and in the version list of the Zenodo record `10.5281/zenodo.19836413`. No entry below was written from memory.

## [0.3.1] — 2026-12-01

### Added
- **24-column `v0.3.1` coded dataset (`water_law_global_coded_v0.3.1.csv`, SHA-256 `e12bb28c48d8ec2ebcc19ba88ea7654136d41fe4c67df371985175e11366e5d5`):** Adds `post_marco_legal` (Brazil 15 July 2020 *Lei* 14.026/2020 split), `nl_outcome`, `nl_appellant_type`, and `nl_respondent_type` across **100% (`990 / 990`)** of genuine Dutch water-governance decisions (`0` fetch failures; `24.3%` upheld/partial across `845` merits-decided challenges). Summary tables archived in `validation/nl_outcomes/nl_v031_990_*.csv` and `validation/V0_3_1_RELEASE_MANIFEST_2026-12-01.md`.
- **Pre/post-*Marco Legal do Saneamento* empirical analysis (`utils/post_marco_legal_analysis.py`):** Refactored to pure Python standard library and executed across `5,194` dated water-relevant Brazilian decisions (`2,292` pre-reform vs. `2,902` post-reform; `validation/brazil_outcomes/POST_MARCO_LEGAL_ANALYSIS_2026-12-01.md`).
- **Canadian `A2AJ` full-text enrichment:** Enriches `549` federal, appellate, and superior court citations via `api.a2aj.ca`, recovering `261` confirmed Canadian water decisions and `34` `indigenous_water` decisions (up from `1` under title-only matching).
- **Shared scraper infrastructure & Schema.org identity layer:** Adds `scrapers/base.py` (`BaseScraper`, retry/backoff, `RecordSchema`, atomic JSON writes, `--dry-run`), refactors `scrapers/brazil/tjsc_scraper.py`, adds `identity/entity.json` + `utils/entity_identity.py` (Schema.org JSON-LD graph in `docs/index.html`), and expands the stdlib offline test suite to **116 passing tests (`0` expected failures)**.

### Changed & Fixed
- **Audit findings `F-01`, `F-02`, `F-03`, `F-08`, `F-09`, `F-17` resolved:**
  - `F-08` & `F-09` (`utils/jurimetric_coding.py`): Fixed truncated `indevid\b` / `ileg[ií]t\b` stems, anchored `\bdevid[oa]s?\b` and `\bleg[ií]tim[oa]s?\b` with negative lookbehinds so `corte indevido` and `suspensão indevida` no longer match utility-win patterns, and fixed `caebs -> caesb` (`536` Brazilian rows corrected: `user_wins = 1,512` [`37.5%`], `utility_wins = 1,132` [`28.1%`], `mixed = 1,389` [`34.4%`]).
  - `F-01`, `F-02`, `F-03`: Restored verified default TLS contexts across all scrapers, replaced browser-spoofing and placeholder-email `User-Agent` headers with transparent project identification, and replaced hardcoded `C:\Users\...` fallback paths with `./data` (`OUTPUT_DIR` / `DATA_DIR`).
  - `F-17`: Removed AI tools from `authors:` in `CITATION.cff` per COPE/ICMJE standards (retaining Claudio Klaus with ORCID and Erasmus School of Law affiliation).
- **Dataset & coding hygiene repairs:** Repaired `1,884` `TJSP` rows with blank `tribunal` in `utils/merge_national.py`, excluded synthetic `legal_area` labels and pure electricity utility disputes (*energia elétrica*) from `utils/jurimetric_coding.py` (reducing genuine `other_water` from `69.0%` in `v0.2.x` to `1.5%`, `1,264` rows), fixed negated *não provido* inversion in `validation/brazil_outcomes/disposition_audit.py`, and fixed ancillary *schadevergoeding* rejections in `utils/nl_outcome_coding.py`.
- **Documentation, dashboard & preprint sync:** Updated `arxiv/main.tex`, `docs/index.html`, `README.md`, `FUTURE_WORK.md`, and all `wiki/*.md` pages to `v0.3.1`.

## [Unreleased] — 2026-11-27, appellant identity, relevance test, data-quality checks

### Added
- `utils/nl_text_features.py` and `utils/nl_appellant_coding.py` with 9 offline tests: caption-based coding of who brought the challenge for 3,519 Dutch decisions, plus a water-term density test against random control samples. Results and caveats in `validation/nl_outcomes/README.md` (addendum). Not human-validated.
- `validation/DATA_QUALITY_REPORT_2026-11-27.md`: missing-field and consistency audit of the deposited coded dataset (Brazil court unidentified for 1,884 rows; Canada text empty for all rows; documents that disagree with the file).
- `validation/canada_ldh/`: coverage test of Legal Data Hunter for the Canadian rows (143 citations): full text for BC courts only, about 10% of the set.
- `validation/brazil_outcomes/`: audit of the 61.8% `unclear` Brazil outcomes. Diagnosis only; no labels changed.

## [Unreleased] — 2026-11-26, Netherlands outcome coding (first pass)

### Added
- `utils/nl_outcome_coding.py`: resumable Rechtspraak.nl retrieval and rule-based outcome classifier (FUTURE_WORK.md Priority 1). Each label records the rule that fired; unresolved cases stay UNCLASSIFIED.
- `tests/test_nl_outcome_coding.py`: 13 offline tests, including the multi-step disposition that the recipe in FUTURE_WORK.md mislabels.
- `validation/nl_outcomes/`: 4,980 machine-coded decisions (2,182 specific-category, 1,337 keyword-matched `other_water`, plus a random `other_water` sample), per-category summary with Wilson intervals, a 150-row blind check sheet for a human coder, and a README stating the limits. **Not human-validated.**

### Changed
- `FUTURE_WORK.md`: status note on Priority 1 recording two defects in its recipe.

## [Unreleased] — 2026-10-27, open-research and reproducibility audit

This entry records changes made while auditing the repository; see [`docs/audit-report.md`](docs/audit-report.md). Nothing here changes the collected data, the scrapers' behaviour or the coding rules.

### Added
- `tests/`: offline characterisation tests for helper functions of the scrapers, `utils/merge_national.py` and `utils/jurimetric_coding.py` (synthetic fixtures; no network), and repository-hygiene tests (credential patterns, environment-variable documentation, versions agree, Python 3.8 syntax, links, required files). Known defects are encoded as expected failures. `tests/_safe_load.py` loads functions from scripts that run collection code at import time without executing that code.
- `docs/`: `audit-report.md`, `findings-register.csv`, `standards-matrix.md`, `release-checklist.md`, `research-protocol.md`, `data-management.md`, `source-register.md`, `ai-use-and-disclosure.md`, `reproducibility.md`, `limitations.md`.
- `CONTRIBUTING.md`, `SECURITY.md` and this changelog.
- CI step running the offline tests (`.github/workflows/python-package.yml`).

### Changed
- `.env.example`: documents the variables the code reads (`OUTPUT_DIR`, `DATA_DIR`, `CANLII_API_KEY`, `LDH_API_KEY`, `CODED_CSV`); the unused name `LEGAL_DATA_HUNTER_API_KEY` was removed.
- `README.md`: the claim that all scrapers use only the standard library now names the one exception; the mention of `merge_all_countries.py` says that file is not in the repository.
- `requirements.txt`: comments corrected to say what is required (no versions were added).
- Workflows `pylint.yml`, `python-package.yml`, `verify-review-repository.yml`: explicit `permissions: contents: read`.
- `CITATION.cff` (root and review): removed an empty `orcid: ""`, which made both files fail validation against the Citation File Format 1.2.0 schema.

### Not changed on purpose
- Scrapers (TLS verification, User-Agent strings, default paths), the coding engine (win/loss patterns), data, licences and authorship statements. These affect collection or results or are the researcher's decisions; they are listed as findings F-01 to F-03, F-08, F-09, F-17 and F-18 awaiting approval.

## [0.3.0] — 2026-05-15

Per `CITATION.cff` and `pyproject.toml`: adds the `validation/` folder (residual audit, Cohen's kappa calculator, transformer classifier) and an improved false-positive filter for the coding engine. Details: `SUPERVISOR_REPORT_v0.3.0.md` and Git history.
