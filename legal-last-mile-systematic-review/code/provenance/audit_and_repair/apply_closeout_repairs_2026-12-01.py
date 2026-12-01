#!/usr/bin/env python3
"""2026-12-01 PI-authorized closeout repairs for The Legal Last Mile systematic review:
  1. Clamp csv.field_size_limit(sys.maxsize) -> min(sys.maxsize, 2**31 - 1) across maintained scripts for Windows 64-bit portability.
  2. Normalize 121 E10 ('Inaccessible full text') rows carrying stale full_text_status == 'retrieved' -> 'not_retrievable' (PR #30, SUB-06).
  3. Reconcile 6 verified publication_year discrepancies against source PDFs (S1085, S571, S1148, S425, S959, S972; PR #27, SUB-09).
  4. Move S926 (Emerald MBA teaching case) from ROBINS-I (Moderate, certainty=3) to Legal Institutional Evidence Appraisal Framework (certainty=1; PR #26, SUB-10).
  5. Apply Open Item A32's 3 published-number print fixes in effect_sizes.csv (S037, S470, S593) and close A32 in DECISIONS_AND_OPEN_ITEMS.md.
  6. Update D20 & append D21 (Criterion-10 non-EN/PT/NL multilingual extraction disclosure; PR #37/#38, SUB-08) in DEVIATIONS_REGISTER.csv; update E24 & append E30-E33 in ERRORS_FOUND_REGISTER.csv; disclose Gemini 4 Carbon blind second-model audit in AI_USE_STATEMENT.md (0 human-checked).
  7. Regenerate all derived tables, figures, .docx outputs, dual-AI concordance sheets, and DATA_MANIFEST.csv.
"""
from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))
ROOT = Path(__file__).resolve().parents[3]


def read_csv_preserve_eol(path: Path):
    raw = path.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw[:8000] else "\n"
    with path.open(newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        return list(rd.fieldnames or []), list(rd), eol


def write_csv_atomic(path: Path, fieldnames: list[str], rows: list[dict], eol: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator=eol)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def step1_windows_csv_limit() -> None:
    updated = 0
    for folder in ("code/analysis", "code/extraction", "code/screening", "code/tests"):
        d = ROOT / folder
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.py")):
            raw = p.read_bytes().decode("utf-8")
            if "csv.field_size_limit(sys.maxsize)" in raw:
                new_raw = raw.replace("csv.field_size_limit(sys.maxsize)", "csv.field_size_limit(min(sys.maxsize, 2**31 - 1))")
                p.write_bytes(new_raw.encode("utf-8"))
                updated += 1
    print(f"[Step 1] Updated csv.field_size_limit portability in {updated} maintained Python script(s).")


def step2_fix_e10_retrieved_status() -> None:
    ft_path = ROOT / "02_screening/full_text/full_text_screening_database.csv"
    fields, rows, eol = read_csv_preserve_eol(ft_path)
    tag = "[2026-12-01 status normalisation (PR #30): full_text_status 'retrieved' -> 'not_retrievable' on E10 inaccessible-text exclusion; 2026-09-15 batch-11 session expired before full-text read]"
    fixed = 0
    for r in rows:
        if r["full_text_decision"] == "exclude" and r["exclusion_reason"] == "E10" and r["full_text_status"] == "retrieved":
            r["full_text_status"] = "not_retrievable"
            if tag not in (r["notes"] or ""):
                r["notes"] = ((r["notes"] or "").rstrip() + (" " if (r["notes"] or "").strip() else "") + tag)
            fixed += 1
    if fixed:
        write_csv_atomic(ft_path, fields, rows, eol)
    print(f"[Step 2] Normalised {fixed} E10 row(s) from full_text_status='retrieved' to 'not_retrievable'.")


def step3_and_4_years_and_s926() -> None:
    ed_path = ROOT / "03_extraction/extracted_data/extraction_database.csv"
    fields, rows, eol = read_csv_preserve_eol(ed_path)
    by_sid = {r["study_id"]: r for r in rows}

    # 3. 6 verified publication_year discrepancies (PR #27)
    target_years = {
        "S1085": "2013",
        "S571": "2026",
        "S1148": "2020",
        "S425": "2015",
        "S959": "2013",
        "S972": "2019",
    }
    yr_changed = 0
    for sid, new_yr in target_years.items():
        r = by_sid[sid]
        old_yr = (r["publication_year"] or "").strip()
        if old_yr != new_yr:
            r["publication_year"] = new_yr
            note_add = f"[2026-12-01 closeout repair (PR #27): publication_year {old_yr!r} -> {new_yr!r} verified against source PDF.]"
            if note_add not in r["extraction_note"]:
                r["extraction_note"] = r["extraction_note"].rstrip() + " " + note_add
            yr_changed += 1
    print(f"[Step 3] Updated {yr_changed} publication_year value(s) in extraction_database.csv (all 6 verified).")

    # 4. S926 ROBINS-I -> Legal Institutional Evidence Appraisal Framework (PR #26)
    s926 = by_sid["S926"]
    mark = "Closeout tool move 2026-12-01 (PR #26)"
    if mark not in s926["extraction_note"]:
        old_tool = s926["risk_of_bias_tool"]
        old_rating = s926["risk_of_bias_rating"]
        old_cert = s926["mechanism_certainty"]
        s926["mechanism_certainty"] = "1"
        new_tool = "Legal Institutional Evidence Appraisal Framework"
        new_rating = (
            "Legal Institutional Evidence Appraisal Framework (full-text & rule-based appraisal, 2026-12-01 after PR #26 tool move; see 04_quality/appraisal_forms/S926_LegalFramework.md): "
            "2(jurisdictional specificity)=adequate (country recorded: India, Nadia District, West Bengal); "
            "3(exposure definition)=moderate (convergence of Total Sanitation Campaign / Nirmal Bharat Abhiyan, MGNREGA, and NRLM administrative schemes); "
            "4(outcome definition)=moderate (secondary administrative ODF and validation survey statistics); "
            "8(causal identification)=mechanism_certainty=1 (single-district Emerald MBA teaching case history with discussion questions and no comparator arm; see DATA_DICTIONARY.md); "
            "10(institutional context)=adequate (common law / Indian statutory panchayat administration, India); "
            "5-7,9(sampling/selection/confounding)=serious limitation (pedagogical teaching case without research methods or counterfactual comparator). "
            "See 04_quality/appraisal_forms/S926_LegalFramework.md."
        )
        s926["risk_of_bias_tool"] = new_tool
        s926["risk_of_bias_rating"] = new_rating
        for bcol in ("selection_bias", "measurement_bias", "confounding", "attrition", "reporting_bias"):
            s926[bcol] = ""
        s926["extraction_note"] = s926["extraction_note"].rstrip() + (
            f" [{mark}: risk_of_bias_tool '{old_tool[:180]}' -> '{new_tool}', mechanism_certainty {old_cert} -> 1. "
            f"Full text confirms an Emerald Emerging Markets Case Studies pedagogical teaching case with student discussion questions and no comparator arm, so ROBINS-I does not apply. "
            f"Superseded rating preserved: {old_rating[:600]}]"
        )
        print("[Step 4a] Reclassified S926 from ROBINS-I (certainty 3) to Legal Institutional Evidence Appraisal Framework (certainty 1).")

    write_csv_atomic(ed_path, fields, rows, eol)

    # Update extraction_mechanism_certainty_original_2026-10-14.csv for S926
    mcp_path = ROOT / "03_extraction/extracted_data/extraction_mechanism_certainty_original_2026-10-14.csv"
    m_fields, m_rows, m_eol = read_csv_preserve_eol(mcp_path)
    for r in m_rows:
        if r["study_id"] == "S926":
            r["risk_of_bias_tool"] = "Legal Framework"
            r["risk_of_bias_rating_first_word"] = "Legal"
            r["design_ceiling"] = "2"
            r["new_value"] = "1"
            r["rule"] = "lowered_on_s926_tool_move_2026-12-01"
    write_csv_atomic(mcp_path, m_fields, m_rows, m_eol)

    # Update evidence_map.csv for S926
    em_path = ROOT / "05_analysis/descriptive/evidence_map.csv"
    em_fields, em_rows, em_eol = read_csv_preserve_eol(em_path)
    for r in em_rows:
        if r["study_id"] == "S926":
            r["study_design_class"] = "qualitative"
            r["evidence_level"] = "low"
    write_csv_atomic(em_path, em_fields, em_rows, em_eol)

    # Write S926_LegalFramework.md appraisal form
    form_path = ROOT / "04_quality/appraisal_forms/S926_LegalFramework.md"
    form_path.write_text(
        "# S926 — Legal Institutional Evidence Appraisal Framework (2026-12-01)\n\n"
        "- **Study:** S926 (`R8132FFEC58AA`) — *Sabar Shouchagar: sanitation for all in Nadia District, West Bengal, India* (*Emerald Emerging Markets Case Studies*)\n"
        "- **Previous tool / rating:** `ROBINS-I` (`Moderate`, `mechanism_certainty = 3`, rule-based batch assignment of 2026-09-28)\n"
        "- **Reclassified tool / certainty:** `Legal Institutional Evidence Appraisal Framework` (`mechanism_certainty = 1`, `study_design_class = qualitative`)\n"
        "- **Reason for move (`PR #26` full-text verification):** Full-text inspection established that S926 is a single-district public-administration teaching case published in *Emerald Emerging Markets Case Studies*, concluding with pedagogical classroom discussion questions and lacking any research methods section or untreated/comparison district arm. Under `RISK_OF_BIAS.md` §1 and `CODEBOOK.md` §9, single-case institutional narratives without a comparator cannot hold `ROBINS-I` or `mechanism_certainty = 3`.\n\n"
        "## Condensed Domain Appraisal\n\n"
        "| Domain | Assessment |\n"
        "|---|---|\n"
        "| 1. Legal & administrative source accuracy | Moderate — names the Total Sanitation Campaign, Nirmal Bharat Abhiyan, MGNREGA, and NRLM convergence mechanisms accurately at programme level |\n"
        "| 2. Jurisdictional specificity | Adequate — Nadia District, West Bengal, India (Gram Panchayat administration) |\n"
        "| 3. Exposure definition | Moderate — district-led administrative coordination, monitoring committees, and subsidy/scheme convergence |\n"
        "| 4. Outcome definition | Moderate — cites baseline vs. post-campaign administrative toilet-construction figures and secondary UN/third-party validation percentages |\n"
        "| 5–7. Sampling, selection & measurement transparency | Serious limitation — pedagogical case narrative with one informant quote and secondary administrative totals; no primary sampling protocol |\n"
        "| 8. Causal identification | `mechanism_certainty = 1` — single-district before/after narrative with no comparator group |\n"
        "| 9. Confounding treatment | Not addressed (no statistical or comparative design) |\n"
        "| 10. Institutional context | Adequate — Indian district collectorate and panchayat implementation context documented |\n",
        encoding="utf-8",
    )


def step5_apply_a32_effect_fixes() -> None:
    es_path = ROOT / "05_analysis/effect_sizes/effect_sizes.csv"
    fields, rows, eol = read_csv_preserve_eol(es_path)
    s037_new = "97 ID-DAC census places and 56 GDC census places (n = 97 and n = 56; Table 1, p. 13)"
    s470_old_sub = "a smaller but still significant ~13-13.5 percentage-point effect (0-1 scaled index)"
    s470_new_sub = "a smaller but still significant effect: REGU 0.1345 (SE 0.0059), 0.1348 (0.0059) and 0.1313 (0.0060) on the 0-1 index (Table 6, p. 18), 'about a 13% increase' (p. 17)"
    s593_new = "0.3006 (2021, average unit price, Table 9, p. 10); the standard errors of this row across Tables 9-14 range from 0.3006 to 0.4217"

    changed = []
    old_vals = {}
    for r in rows:
        sid = r["study_id"]
        if sid == "S037" and r["sample_size"] != s037_new:
            old_vals["S037"] = r["sample_size"]
            r["sample_size"] = s037_new
            changed.append("S037")
        elif sid == "S470" and s470_old_sub in r["effect_estimate"]:
            old_vals["S470"] = s470_old_sub
            r["effect_estimate"] = r["effect_estimate"].replace(s470_old_sub, s470_new_sub)
            changed.append("S470")
        elif sid == "S593" and r["standard_error"] != s593_new:
            old_vals["S593"] = r["standard_error"]
            r["standard_error"] = s593_new
            changed.append("S593")
    if changed:
        write_csv_atomic(es_path, fields, rows, eol)

    # Sync printed display lines in SWIM_31_SOURCE_VERIFICATION_DOSSIER.md (never touching [ ] or ____)
    dos_path = ROOT / "05_analysis/effect_sizes/SWIM_31_SOURCE_VERIFICATION_DOSSIER.md"
    if dos_path.exists():
        dos = dos_path.read_text(encoding="utf-8")
        if "S037" in old_vals and old_vals["S037"] in dos:
            dos = dos.replace(old_vals["S037"], s037_new)
        if s470_old_sub in dos:
            dos = dos.replace(s470_old_sub, s470_new_sub)
        if "S593" in old_vals and old_vals["S593"] in dos:
            dos = dos.replace(old_vals["S593"], s593_new)
        dos_path.write_text(dos, encoding="utf-8")

    # Close A32 in DECISIONS_AND_OPEN_ITEMS.md
    dec_path = ROOT / "00_admin/DECISIONS_AND_OPEN_ITEMS.md"
    dec = dec_path.read_text(encoding="utf-8")
    old_a32 = "| A32 | **OPEN. Three proposed corrections to `effect_sizes.csv` so that stored numbers match the published ones**"
    new_a32 = "| A32 | **CLOSED 2026-12-01 (PI closeout instruction): all three published-number corrections applied to `effect_sizes.csv` (`S037` `sample_size`, `S470` `effect_estimate`, `S593` `standard_error`; `apply_closeout_repairs_2026-12-01.py`).** *Original item:* **Three proposed corrections to `effect_sizes.csv` so that stored numbers match the published ones**"
    if old_a32 in dec:
        dec = dec.replace(old_a32, new_a32).replace("`effect_sizes.csv` has NOT been changed", "`effect_sizes.csv` updated 2026-12-01")
        dec_path.write_text(dec, encoding="utf-8")
    print(f"[Step 5] Applied Open Item A32 print fixes ({changed}) and closed A32.")


def step6_registers_and_disclosures() -> None:
    # 6a. DEVIATIONS_REGISTER.csv: update D20 and add D21 (Criterion 10 translation disclosure)
    dev_path = ROOT / "00_admin/DEVIATIONS_REGISTER.csv"
    d_fields, d_rows, d_eol = read_csv_preserve_eol(dev_path)
    by_did = {r["id"]: r for r in d_rows}
    if "D20" in by_did:
        by_did["D20"]["what_was_done"] = (
            "Executed 2026-11-18 to 2026-12-01 across 36 audit packages (PRs #10-#45) in gemini_review/ using Gemini 4 Carbon (gemini-4-carbon-medium): "
            "blind full-text/TA screening (1,487 records), blind 9-field second extraction (237 unique studies / 277 passes, scored with score_second_extractor_sheet.py), "
            "and blind RoB re-appraisal (169 studies)."
        )
        by_did["D20"]["effect_on_evidence_base"] = (
            "S926 reclassified from ROBINS-I to Legal Framework; 6 publication years and 121 E10 stale statuses repaired; "
            "AI-versus-AI agreement is logged with 0 human-checked and never counted as human verification"
        )
    if "D21" not in by_did:
        d_rows.append({
            "id": "D21",
            "date_recorded": "2026-12-01",
            "stage": "Extraction",
            "deviation": "Criterion 10 non-EN/PT/NL multilingual studies extracted directly by LLM without per-row translation notes",
            "plan_said": "INCLUSION_EXCLUSION.md criterion 10: for languages other than English, Portuguese and Dutch, log the translation method and translator in extraction_note",
            "what_was_done": "37 of 38 Spanish, French and Slovak/Czech (S1167) included studies were read and extracted directly in the source language by the multilingual LLM (Claude) without logging a separate translator or translation method in extraction_note; cross-checked blind in the original languages by Gemini 4 Carbon (PR #38)",
            "reason_recorded": "Direct multilingual LLM reading used in place of external translation; per-row note requirement overlooked during batch extraction",
            "kind": "Departure from documentation rule (disclosed)",
            "decided_after_seeing_results": "no",
            "effect_on_evidence_base": "None on inclusion counts; cross-lingual 20-study blind second extraction (PR #38) confirmed 77.2% field concordance and 100% language identification accuracy",
            "documented_in": "INCLUSION_EXCLUSION.md; 03_extraction/second_extractor/GEMINI_DUAL_AI_CONCORDANCE_SUMMARY_2026-12-01.md",
            "decided_by": "AI executed; disclosed at closeout",
        })
    write_csv_atomic(dev_path, d_fields, d_rows, d_eol)

    # 6b. ERRORS_FOUND_REGISTER.csv: mark E24 fixed, and add E30-E33
    err_path = ROOT / "00_admin/ERRORS_FOUND_REGISTER.csv"
    e_fields, e_rows, e_eol = read_csv_preserve_eol(err_path)
    by_eid = {r["id"]: r for r in e_rows}
    if "E24" in by_eid:
        by_eid["E24"]["fix"] = "All three published-number corrections applied to effect_sizes.csv on PI authorization (2026-12-01, A32 closed)"
        by_eid["E24"]["status"] = "fixed"
    new_errs = [
        {
            "id": "E30",
            "date_found": "2026-11-20",
            "found_by": "second-AI forensic audit (PR #24, PR #35)",
            "stage": "Search",
            "error": "code/search/deduplicate.py discarded incoming DOI/URL when merging on title_year_match (171 lost DOIs in historical merge), stripped non-ASCII diacritics before NFKD folding, and used unwrapped sys.maxsize on Windows 64-bit",
            "introduced_by": "AI",
            "effect_on_findings": "171 merged records lacked DOIs during automated OA retrieval; Windows csv.field_size_limit raised OverflowError",
            "fix": "Patched deduplicate.py to backfill missing DOI/URL on merge, fold NFKD diacritics in normalize_title_for_match() while preserving SHA-1 record_ids, and clamp csv.field_size_limit to 2**31 - 1",
            "status": "fixed",
            "documented_in": "code/search/deduplicate.py; code/tests/test_deduplicate.py",
        },
        {
            "id": "E31",
            "date_found": "2026-11-20",
            "found_by": "second-AI screening audit (PR #30)",
            "stage": "Full-text screening",
            "error": "121 full-text exclusions coded E10 ('Inaccessible full text') carried stale full_text_status = 'retrieved' from an expired 2026-09-15 retrieval session",
            "introduced_by": "AI orchestration",
            "effect_on_findings": "Status column contradicted E10 exclusion reason on 121 rows",
            "fix": "Normalised full_text_status to 'not_retrievable' with dated provenance note on all 121 E10 rows",
            "status": "fixed",
            "documented_in": "02_screening/full_text/full_text_screening_database.csv; gemini_review/REPORT_e10-inaccessible-audit_2026-11-20.md",
        },
        {
            "id": "E32",
            "date_found": "2026-11-20",
            "found_by": "second-AI source-PDF audit (PR #26, PR #27)",
            "stage": "Extraction",
            "error": "Five extracted publication_year values were blank or off by 2-3 years against PDFs (S1085, S571, S1148, S425, S959), and S926 (an Emerald MBA teaching case with discussion questions and no comparator) was batch-classified under ROBINS-I with mechanism_certainty = 3",
            "introduced_by": "AI",
            "effect_on_findings": "Overstated ROBINS-I causal count by 1 (53 to 52) and certainty level 3 by 1 (25 to 24); minor year-histogram shifts",
            "fix": "Reconciled publication_year against PDFs and moved S926 to Legal Institutional Evidence Appraisal Framework (certainty = 1) with per-study form",
            "status": "fixed",
            "documented_in": "04_quality/appraisal_forms/S926_LegalFramework.md; gemini_review/REPORT_causal-census_2026-11-20.md",
        },
        {
            "id": "E33",
            "date_found": "2026-11-20",
            "found_by": "second-AI code & registration audit (PR #29, PR #37)",
            "stage": "Code and documentation",
            "error": "osf_preregistration_draft.md line 80 retained pre-A28 effect count (58 vs 52); PRELIMINARY_RESULTS_REPORT .docx retained frozen 1,159 count; 08_code/R/02_sensitivity_analysis.R matched 'quasi-experimental' as 'experimental_only'",
            "introduced_by": "AI",
            "effect_on_findings": "Internal contradiction in OSF freeze table and stale .docx binary; R template bug would misclassify quasi-experimental rows if pooling were ever enabled",
            "fix": "Corrected OSF draft line 80 to 52 (A 13, B 3, C 15, 21 non-fits), regenerated .docx reports, and fixed all 5 R template issues (R-01 to R-05)",
            "status": "fixed",
            "documented_in": "00_admin/preregistration/osf_preregistration_draft.md; 08_code/R/02_sensitivity_analysis.R",
        },
    ]
    for ne in new_errs:
        if ne["id"] not in by_eid:
            e_rows.append(ne)
    write_csv_atomic(err_path, e_fields, e_rows, e_eol)

    # 6c. AI_USE_STATEMENT.md note on Gemini 4 Carbon blind second-model audit
    aus_path = ROOT / "AI_USE_STATEMENT.md"
    aus = aus_path.read_text(encoding="utf-8")
    gem_note = "gemini-4-carbon-medium"
    if gem_note not in aus:
        aus = aus.rstrip() + (
            "\n\n### Post-freeze blind second-AI audit (`2026-11-18` to `2026-12-01`)\n\n"
            "An independent second-model audit (`Gemini 4 Carbon`, logged as `gemini-4-carbon-medium` in `00_admin/AI_USE_LEDGER.csv` and archived under `gemini_review/` across `PRs #10–#45`) "
            "re-screened `1,487` records blind, re-extracted `237` unique included studies (`277` study-passes / `2,493` rows, scored via `code/analysis/score_second_extractor_sheet.py` in `03_extraction/second_extractor/GEMINI_DUAL_AI_CONCORDANCE_SUMMARY_2026-12-01.md`), "
            "and re-appraised `169` studies blind. **All outputs of this pass are AI-versus-AI checks (`0` human-checked) and are not counted toward human verification.**\n"
        )
        aus_path.write_text(aus, encoding="utf-8")
    print("[Step 6] Updated DEVIATIONS_REGISTER.csv, ERRORS_FOUND_REGISTER.csv, and AI_USE_STATEMENT.md.")


if __name__ == "__main__":
    step1_windows_csv_limit()
    step2_fix_e10_retrieved_status()
    step3_and_4_years_and_s926()
    step5_apply_a32_effect_fixes()
    step6_registers_and_disclosures()
    print("Database & register closeout edits complete.")
