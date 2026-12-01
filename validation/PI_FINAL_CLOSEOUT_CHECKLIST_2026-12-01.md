# Principal Investigator (`CK`) Final Closeout Checklist (`2026-12-01`)

All autonomous code repairs, multi-model validation scoring, `v0.3.1` dataset compilation, scraper hardening (`116/116` tests passing, **`0` expected failures**), systematic-review verification (`206/206` checks passing), and repository documentation/wiki/dashboard updates are complete on `main`.

Below are the **only remaining human-only actions** (requiring your credentials, institutional accounts, or personal `CK` researcher sign-off), with every local upload bundle already built and ready on your machine.

---

## 1. Ready-to-Upload Local Files (`v0.3.1` Deposit, `arXiv`, & `PyPI`)

| Target Platform | Local File Ready on Disk | Size & SHA-256 / Notes | Action |
|---|---|---|---|
| **Harvard Dataverse** (`10.7910/DVN/C9PEFS`) & **Zenodo** (`10.5281/zenodo.19836413`) & **DANS / OSF** | `data/water_law_global_coded_v0.3.1.csv` | `70,327,607` bytes · `24` cols · SHA-256: `e12bb28c48d8ec2ebcc19ba88ea7654136d41fe4c67df371985175e11366e5d5` | Upload new version `0.3.1` replacing `v0.2.x` (`13765568`) / `v0.3.0`. Copy release notes from `validation/V0_3_1_RELEASE_MANIFEST_2026-12-01.md`. |
| **arXiv Preprint** | `data/arxiv_v0.3.1_submission.zip` | Contains `main.tex` + `references.bib` (verified brace/citation parity) | Upload directly at https://arxiv.org/submit (`cs.CY` / `stat.AP` / socio-legal cross-list). |
| **PyPI (`water-law-dataset` `0.3.1`)** | `dist/water_law_dataset-0.3.1.tar.gz` & `dist/water_law_dataset-0.3.1-py3-none-any.whl` | Built from `pyproject.toml` `0.3.1` | Publish via GitHub Release tag `v0.3.1` (triggers `.github/workflows/python-publish.yml` Trusted Publisher) or `twine upload dist/*`. |

---

## 2. Ten-Second GitHub Web UI Edit (Turns `Python package` Badge Green)

Because your local CLI OAuth token lacks the `workflow` scope, GitHub requires `.github/workflows/*` edits to be saved in the browser:
1. Open: https://github.com/jrklaus8/water-law-dataset/edit/main/.github/workflows/python-package.yml
2. Change line 15 from:
   ```yaml
   python-version: ["3.8", "3.9", "3.10", "3.11", "3.12"]
   ```
   to:
   ```yaml
   python-version: ["3.10", "3.11", "3.12", "3.13"]
   ```
3. Click **Commit changes** (Ubuntu 26.04 dropped EOL Python 3.8/3.9; Python 3.10–3.12 already pass all 116 tests on `main`).

---

## 3. Systematic Review (`legal-last-mile-systematic-review/`) — Human Sign-Off Items

1. **Retrospective OSF Preregistration:** Submit `legal-last-mile-systematic-review/06_outputs/osf_preregistration_draft.md` on OSF (`https://osf.io/admrq`) and paste the resulting registration DOI into `PROTOCOL.md` and `CITATION.cff`.
2. **SWiM Core Direction Human Confirmation (`SUB-11`, `n = 31` studies):** Complete your `ck_*` human verification column on the 31 SWiM synthesis studies (`00_admin/AUTHOR_DIRECTION_CONFIRMATION_PACKET.md`). Once filled, `verify_post_adjudication_submission_readiness.py` will advance from `11/12` to `12/12`.
3. **76 Blind AI-vs-AI Screening Conflicts (`PI_ADJUDICATION_QUEUE.csv`):** Record your `CK` ruling (`include` / `exclude`) on the 76 full-text conflicts in `gemini_review/master_synthesis_2026-11-21/PI_ADJUDICATION_QUEUE.csv`.
4. **Optional Human Second-Coder Sheets (Before Socio-Legal Journal Submission):**
   - Dataset filter & NL outcomes: `validation/coder2_labels_template.csv` (`n = 91`), `validation/nl_outcomes/manual_check_sample_BLIND.csv` (`n = 150`), and `validation/nl_outcomes/manual_check_appellant_BLIND.csv` (`n = 120`).
   - Institutional legal database exports (if desired beyond the closed 2026-09-28 search): run the 12 copy-paste SSRN / Westlaw / Lexis+ strings in `gemini_review/search_gap_strings_2026-11-18/`.
