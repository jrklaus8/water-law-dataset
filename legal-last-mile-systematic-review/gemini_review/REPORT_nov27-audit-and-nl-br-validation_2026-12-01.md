# Report: Forensic Audit of Claude's Nov 26–27 Branch (`origin/claude/optimistic-archimedes-t2w8qa`) & Blind `Gemini 4 Carbon` Validation Across `260` Dutch & Brazilian Decisions (`PR #45`)

*AI-generated second-model output. Not human verification.*

---

## 1. Six Critical Code & Data Findings on `origin/claude/optimistic-archimedes-t2w8qa`

| ID | Severity | File / Target | Finding & Exact Fix |
|---|---|---|---|
| **`NOV27-01`** | **`CRITICAL`** | `validation/brazil_outcomes/disposition_audit.py` (L19–20) & `README.md` | **Negation Inversion (`1,122` Lost Appeals Counted as `PROVIDO` Wins!):** `DESP` checks `recurso\s+n[aã]o\s+provido` only, so `"apelo não provido"`, `"apelação não provida"`, `"agravo interno não provido"`, and `"sentença mantida. Não provido"` fall through to `PROV` (`\bprovid[oa]s?\b`)! Out of Claude's `1,517` reported `"provido (appeal succeeded)"` rows, **`1122` (`74.0%`) are actually negated `NÃO PROVIDO` losses** (verified `15/15` = `100.0%` `LOSS` on blind reading!), plus `198` cross-appeal tails contain both `provido` and `desprovido`. Fixing `DESP` to include `\bn[aã]o\s+provid[oa]s?\b|\bsem\s+provimento\b` shifts `unclear` appeal wins from `1,517` (`46.9%` of decided) down to **`~395` (`12.2%`)**! |
| **`NOV27-02`** | **`CRITICAL`** | Harvard Dataverse `water_law_global_coded.csv` (file `13765568`) vs. `v0.3.0` Repo | **Stale `v0.2.x` Deposit Audited as `v0.3.0`:** Dataverse file `13765568` still holds the pre-`v0.3.0` (`v0.2.x`) labels (`other_water = 57,695`, `not_water_related = 15,589`), NOT `v0.3.0` (`other_water = 6,904`, `not_water_related = 67,703`). Claude's Nov 26–27 `DATA_QUALITY_REPORT_2026-11-27.md` and `nl_outcomes/README.md` (`"50,883 of 68,654 Dutch rows sit in other_water"`) audited the stale `v0.2.x` file without realizing `v0.3.0` `utils/jurimetric_coding.py` had already reclassified ~`50,791` of those rows into `not_water_related`! Refresh Dataverse & Zenodo with the `v0.3.0` output! |
| **`NOV27-03`** | **`HIGH`** | `utils/nl_outcome_coding.py` (L54, L58, L141, L150) | **Ancillary Damages Rejection Flipping `WIN` -> `LOSS`:** `CLAUSES` L54 maps `wijst ... verzoek ... af` / `wijst af` to `"dismissed"` (`merits`), and L150 takes `last = merits[-1]`. When a Dutch court upholds an appeal (`verklaart het beroep gegrond`) and at the end of the *Beslissing* rejects an ancillary damages claim (`wijst het verzoek om schadevergoeding af`), L150 flips a `WIN` to `LOSS`! Also L58 duplicates `wijst\s+af\b` (dead code), and L141 `multi_step` misses `inadmissible` after `upheld`+`annul`. |
| **`NOV27-04`** | **`HIGH`** | `utils/nl_appellant_coding.py` (L23–24) & Missing Respondent Coder | L24 (`UTILITY`) lumps electricity/gas grid operators (`liander|stedin|enexis|netbeheerder`) with drinking-water utilities, L23 (`STATE_BODY`) matches private companies containing `dienst`/`agentschap`, and respondent (`verweerder`/`wederpartij`) is uncoded. Our respondent coder + blind validation (`N = 180`) unlocks respondent distributions (`{'STATE_BODY': 11, 'PROVINCE': 19, 'MUNICIPALITY': 28, 'WATER_BOARD': 20, 'PRIVATE_ANONYMISED': 4}`). |
| **`NOV27-05`** | **`MEDIUM`** | `utils/merge_national.py` (L41–45) & `utils/jurimetric_coding.py` (L49–51) | Proves the `1,884` `"Tribunal de Justiça do "` rows are `TJSP` records lacking `estado`/`num_processo`/`ano`, AND identifies `18` pure electricity cases (*Enel/Light/Celpe*) misclassified as water `connection_refusal` because `legal_area = "Direito à Água / Saneamento"` was concatenated into `_text`! |
| **`NOV27-06`** | **`LOW`** | `origin/claude/nice-dijkstra-w0o1fr` (`d1af001`) | Superseded first-draft branch of `nl_outcome_coding.py`; delete/close `nice-dijkstra-w0o1fr` and repair `optimistic-archimedes-t2w8qa` before opening a PR. |

---

## 2. Blind `Gemini 4 Carbon` Second-Coder Validation (`180` NL + `80` BR = `260` Decisions; `1/26` Flips; `752/752 = 100.00%` Quotes Verified)

| Validation Benchmark | Evaluable `N` | Cohen's $\kappa$ (`95% CI`) | Exact Agreement |
|---|---:|---|---|
| **NL `Beslissing` Outcome (`utils/nl_outcome_coding.py` vs. Blind Gemini)** | `166` | **`0.702`** (`[0.607, 0.791]`) | **`83.7%`** |
| **NL Appellant Identity (`utils/nl_appellant_coding.py` vs. Blind Gemini)** | `140` | **`0.741`** (`[0.647, 0.831]`) | **`82.9%`** |
| **BR `NÃO PROVIDO` Bug Stratum (`Claude = PROVIDO` vs. Blind Gemini `LOSS`)** | `15` | — | **`15 / 15` (`100.0%`) confirmed `LOSS`!** |

### Brazil `FUTURE_WORK.md` Priority 2 Validation (`N = 50`: `25 connection_refusal + 25 informal_settlement`)
- **Deposited `win_loss` distribution (`N = 50`):** `{'unclear': 39, 'utility_wins': 5, 'mixed': 5, 'user_wins': 1}` (vast majority left `unclear` by the regex coder)
- **Blind `Gemini 4 Carbon` `user_wins` vs. `utility_wins` resolution (`N = 50`):** `{'unclear': 6, 'user_wins': 7, 'utility_wins': 8, 'not_applicable': 28, 'partial': 1}`
- **Blind Water Relevance on Priority-2 Rows (`N = 50`):** `{'WATER_SERVICE_ACCESS': 22, 'NOT_WATER_RELATED': 23, 'WATER_RESOURCE_OR_ENV': 5}` (exposing non-water / electricity / real-estate contamination inside `connection_refusal` and `informal_settlement`)

### Dutch Full-Text Water Relevance by Stratum (`N = 180` Rechtspraak.nl XMLs)
- **`other_water_kw_neg` (`n = 15`):** `{'NOT_WATER_RELATED': 13, 'WATER_RESOURCE_OR_ENV': 2}`
- **`other_water_kw_pos` (`n = 45`):** `{'WATER_RESOURCE_OR_ENV': 14, 'NOT_WATER_RELATED': 31}`
- **`specific_access_quality_tariff` (`n = 13`):** `{'WATER_RESOURCE_OR_ENV': 12, 'NOT_WATER_RELATED': 1}`
- **`specific_connection_refusal` (`n = 12`):** `{'NOT_WATER_RELATED': 8, 'WATER_RESOURCE_OR_ENV': 4}`
- **`specific_flood_env_permit` (`n = 45`):** `{'WATER_RESOURCE_OR_ENV': 9, 'NOT_WATER_RELATED': 36}`
- **`specific_sanitation_sewage` (`n = 25`):** `{'WATER_SERVICE_ACCESS': 3, 'WATER_RESOURCE_OR_ENV': 17, 'NOT_WATER_RELATED': 5}`
- **`specific_waterboard_groundwater` (`n = 25`):** `{'WATER_RESOURCE_OR_ENV': 21, 'NOT_WATER_RELATED': 4}`
