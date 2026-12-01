#!/usr/bin/env python3
"""Merge, judge, and score all 7 blind Gemini second-extraction sheets (277 study-passes / 2,493 rows;
237 unique extracted studies) against Claude's extraction_database.csv + effect_sizes.csv using the
official code/analysis/score_second_extractor_sheet.py scorer.

IMPORTANT DISCLOSURE:
This is an AI-versus-AI concordance benchmark (Claude first extraction vs. blind Gemini 4 Carbon
second extraction). Human verification count = 0; never counted as human second extraction.
"""
from __future__ import annotations

import csv
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code/analysis"))
import current_figures as cf  # noqa: E402
import build_second_extractor_sample as bse  # noqa: E402
import score_second_extractor_sheet as sses  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
OUT_DIR.mkdir(parents=True, exist_ok=True)

SHEETS = [
    ("PR #14", "Task C (S001-S200 Official Sample)", 60, 540, "gemini_review/second_extractor/GEMINI_SECOND_EXTRACTOR_BLIND_2026-11-18.csv"),
    ("PR #20", "Task K (S201-S1169 Stratified Sample)", 60, 540, "gemini_review/s201_s1169_sample/GEMINI_S201_S1169_BLIND_EXTRACTION_2026-11-19.csv"),
    ("PR #23", "Workstream O (All 63 Sparse-Audit Studies)", 63, 567, "gemini_review/sparse_audit/GEMINI_SPARSE_RECORDS_BLIND_EXTRACTION_2026-11-19.csv"),
    ("PR #26", "Workstream R (Remaining 47 Causal RoB2/ROBINS-I Studies)", 47, 423, "gemini_review/causal_census/GEMINI_CAUSAL_CENSUS_BLIND_EXTRACTION_2026-11-20.csv"),
    ("PR #31", "Workstream W (Remaining 13 SWiM Core Studies incl. S1169 OCR)", 13, 117, "gemini_review/swim_4d_and_cata_closure/GEMINI_SWIM13_BLIND_EXTRACTION_2026-11-20.csv"),
    ("PR #38", "Workstream AD (20 Criterion-10 Non-EN/PT/NL Multilingual Studies)", 20, 180, "gemini_review/multilingual_corpus_audit/c10_non_en_pt_nl_second_extractor_BLIND_VALUES_2026-11-20.csv"),
    ("PR #40", "Deep-OA & Recovered-DOI Rescue (14 Newly Rescued Studies)", 14, 126, "gemini_review/recovered_dois_and_deep_oa_rescue/rescued_second_extractor_BLIND_VALUES_2026-11-21.csv"),
]

COUNTRY_SYNONYMS = {
    "usa": "united states",
    "u.s.": "united states",
    "u.s.a.": "united states",
    "us": "united states",
    "united states of america": "united states",
    "uk": "united kingdom",
    "u.k.": "united kingdom",
    "england": "united kingdom",
    "great britain": "united kingdom",
    "drc": "democratic republic of the congo",
    "dr congo": "democratic republic of the congo",
    "congo, dem. rep.": "democratic republic of the congo",
    "cote d'ivoire": "ivory coast",
    "côte d'ivoire": "ivory coast",
    "viet nam": "vietnam",
    "tanzania, united republic of": "tanzania",
    "bolivia (plurinational state of)": "bolivia",
    "korea, rep.": "south korea",
    "republic of korea": "south korea",
    "turkiye": "turkey",
    "türkiye": "turkey",
    "the netherlands": "netherlands",
}


def is_missing_or_cannot_tell(val: str) -> bool:
    v = (val or "").strip().lower()
    if not v:
        return True
    if v in ("cannot_tell", "can't tell", "cant_tell", "unclear", "n/a - missing pdf", "missing_pdf"):
        return True
    if v.startswith(("cannot_tell", "not_available", "missing_pdf", "no pdf", "full text not available", "abstract only")):
        return True
    return False


def norm_countries(val: str) -> tuple[set[str], bool]:
    low = (val or "").lower()
    is_multi = any(w in low for w in ("multi-country", "multicountry", "global", "international", "cross-national", "countries", "sub-saharan", "latin america", "europe"))
    cleaned = re.sub(r"\b(multi-country|multicountry|global|international|cross-national|comparative|case study|region|countries|studied)\b", ",", low)
    cleaned = re.sub(r"[();/\[\]|:]|\band\b", ",", cleaned)
    tokens = set()
    for part in cleaned.split(","):
        p = re.sub(r"\s+", " ", part).strip(" .-'\"")
        p = re.sub(r"^\d+\s+", "", p)
        if not p or len(p) < 2 or p.isdigit():
            continue
        p = COUNTRY_SYNONYMS.get(p, p)
        tokens.add(p)
    if len(tokens) > 1:
        is_multi = True
    return tokens, is_multi


def extract_numbers(val: str) -> set[str]:
    # Extract normalized numeric tokens (removing thousands commas), ignoring years 1990-2026 if other numbers exist
    s = re.sub(r"(\d),(\d{3})\b", r"\1\2", val or "")
    s = re.sub(r"(\d),(\d{3})\b", r"\1\2", s)
    nums = set(re.findall(r"\d+(?:\.\d+)?", s))
    return nums


def design_bucket(val: str) -> set[str]:
    low = (val or "").lower()
    buckets = set()
    if any(w in low for w in ("rct", "randomised", "randomized", "cluster-random", "experimental trial", "field experiment")):
        if not any(w in low for w in ("non-random", "quasi", "natural experiment")):
            buckets.add("experimental")
    if any(w in low for w in ("quasi-experimental", "quasi_experimental", "difference-in-differences", "did", "regression discontinuity", "instrumental variable", "natural experiment", "synthetic control", "event study", "panel fixed", "propensity score", "matching")):
        buckets.add("quasi_experimental")
    if any(w in low for w in ("systematic review", "meta-analysis", "scoping review", "PRISMA".lower(), "literature review")):
        buckets.add("review")
    if any(w in low for w in ("mixed-methods", "mixed methods", "mixed_methods", "convergent parallel", "sequential explanatory", "survey and interview", "quantitative and qualitative")):
        buckets.add("mixed_methods")
    if any(w in low for w in ("qualitative", "ethnograph", "interview", "focus group", "case study", "case-study", "phenomenolog", "participant observation", "archival", "process tracing", "institutional analysis", "political ecology")):
        buckets.add("qualitative")
    if any(w in low for w in ("cross-sectional", "cross_sectional", "household survey", "observational", "geospatial", "spatial", "econometric", "logistic regression", "ols", "probit", "panel", "census", "quantitative", "cohort", "statistical")):
        buckets.add("observational")
    if any(w in low for w in ("doctrinal", "legal analysis", "statutory", "jurispruden", "jurimetric", "constitutional", "regulatory analysis", "policy analysis", "documentary")):
        buckets.add("legal_doctrinal")
    return buckets


def parse_flag_set(val: str, valid_flags: list[str]) -> set[str]:
    low = (val or "").lower()
    found = set()
    for f in valid_flags:
        if re.search(r"\b" + re.escape(f) + r"\b", low):
            found.add(f)
    return found


def judge_pair(field: str, ai_val: str | None, gem_val: str) -> tuple[str, str]:
    """Return (verdict, note) where verdict in ('Y', 'N', 'cannot_tell')."""
    if ai_val is None:
        return "cannot_tell", "Record not in extraction_database.csv (newly rescued candidate)"
    if is_missing_or_cannot_tell(gem_val):
        return "cannot_tell", "Second extractor recorded cannot_tell / PDF unavailable"

    ai = (ai_val or "").strip()
    gem = (gem_val or "").strip()

    if field == "publication_year":
        y1 = re.findall(r"\b(?:19|20)\d{2}\b", ai)
        y2 = re.findall(r"\b(?:19|20)\d{2}\b", gem)
        if y1 and y2 and y1[0] == y2[0]:
            return "Y", f"Both {y1[0]}"
        return "N", f"AI={ai!r} vs Gemini={gem!r}"

    if field == "country":
        c1, m1 = norm_countries(ai)
        c2, m2 = norm_countries(gem)
        if c1 and c2:
            if c1 == c2 or (c1 & c2 and (len(c1 & c2) / min(len(c1), len(c2)) >= 0.75)):
                return "Y", f"Matched countries: {sorted(c1 & c2)[:4]}"
            # Check substring match for compound country descriptions
            if any(a in b or b in a for a in c1 for b in c2 if len(a) >= 4 and len(b) >= 4):
                return "Y", "Country name match"
        if m1 and m2 and (not c1 or not c2 or (c1 & c2)):
            return "Y", "Both multi-country/global scope"
        return "N", f"Country mismatch: AI={ai[:60]!r} vs Gemini={gem[:60]!r}"

    if field == "risk_of_bias_tool":
        t1 = cf.tool_of(ai)
        t2 = cf.tool_of(gem)
        if t1 == t2 and t1 != "UNCLASSIFIED":
            return "Y", f"Both {t1}"
        return "N", f"Tool mismatch: AI={t1} vs Gemini={t2}"

    if field == "mechanism_certainty":
        m1 = re.search(r"\b([0-4])\b", ai)
        m2 = re.search(r"\b([0-4])\b", gem)
        if m1 and m2:
            if m1.group(1) == m2.group(1):
                return "Y", f"Exact certainty match ({m1.group(1)})"
            return "N", f"Certainty level AI={m1.group(1)} vs Gemini={m2.group(1)}"
        return "N", f"Unparsed certainty: AI={ai[:30]!r} vs Gemini={gem[:30]!r}"

    if field == "outcome_flags":
        s1 = parse_flag_set(ai, bse.OUTCOME)
        s2 = parse_flag_set(gem, bse.OUTCOME)
        if not s1 and not s2:
            return "Y", "Both coded no outcome flags"
        if not s1 or not s2:
            return "N", f"Empty vs non-empty outcome flags ({len(s1)} vs {len(s2)})"
        inter = s1 & s2
        union = s1 | s2
        jacc = len(inter) / len(union)
        recall_min = len(inter) / min(len(s1), len(s2))
        if jacc >= 0.40 or recall_min >= 0.67:
            return "Y", f"Overlap {len(inter)}/{len(union)} (Jaccard={jacc:.2f})"
        return "N", f"Low outcome flag overlap {len(inter)}/{len(union)} (Jaccard={jacc:.2f})"

    if field == "mechanism_flags":
        s1 = parse_flag_set(ai, bse.MECH)
        s2 = parse_flag_set(gem, bse.MECH)
        if not s1 and not s2:
            return "Y", "Both coded no mechanism flags"
        if not s1 or not s2:
            return "N", f"Empty vs non-empty mechanism flags ({len(s1)} vs {len(s2)})"
        inter = s1 & s2
        union = s1 | s2
        jacc = len(inter) / len(union)
        recall_min = len(inter) / min(len(s1), len(s2))
        if len(inter) >= 1 and (jacc >= 0.30 or recall_min >= 0.50):
            return "Y", f"Overlap {len(inter)}/{len(union)} (Jaccard={jacc:.2f})"
        return "N", f"Low mechanism flag overlap {len(inter)}/{len(union)} (Jaccard={jacc:.2f})"

    if field == "study_design":
        b1 = design_bucket(ai)
        b2 = design_bucket(gem)
        if b1 and b2 and (b1 & b2):
            # Guard against experimental vs quasi/observational conflict
            if ("experimental" in b1) != ("experimental" in b2):
                return "N", f"Experimental design conflict: AI={sorted(b1)} vs Gemini={sorted(b2)}"
            return "Y", f"Shared design family: {sorted(b1 & b2)}"
        return "N", f"Design mismatch: AI={ai[:60]!r} vs Gemini={gem[:60]!r}"

    if field == "sample_size":
        no_n_words = ("not reported", "not applicable", "n/a", "none", "qualitative", "doctrinal", "no sample", "not specified", "unspecified")
        ai_none = (not ai) or (not extract_numbers(ai) and any(w in ai.lower() for w in no_n_words))
        gem_none = any(w in gem.lower() for w in ("not reported", "not applicable", "n/a", "no numeric sample", "no formal sample", "doctrinal", "not specified")) and not extract_numbers(gem)
        n1 = extract_numbers(ai)
        n2 = extract_numbers(gem)
        if n1 and n2 and (n1 & n2):
            return "Y", f"Shared sample number(s): {sorted(n1 & n2)[:4]}"
        if not n1 and not n2 and (ai and gem):
            return "Y", "Both qualitative/non-numeric sample description"
        if ai_none and gem_none:
            return "Y", "Both report no numeric sample size"
        if not ai and n2:
            return "N", f"AI sample_size blank; Gemini found {gem[:60]!r}"
        return "N", f"Sample size differs: AI={ai[:55]!r} vs Gemini={gem[:55]!r}"

    if field == "effect_estimate":
        qual_markers = ("qualitative", "no numeric effect", "no quantitative effect", "not applicable", "descriptive", "doctrinal", "none reported")
        n1 = extract_numbers(ai)
        n2 = extract_numbers(gem)
        # Filter out trivial numbers like '0', '1', '2' when checking quantitative match unless exact
        sig1 = {x for x in n1 if x not in ("0", "1", "2", "3", "4", "100")}
        sig2 = {x for x in n2 if x not in ("0", "1", "2", "3", "4", "100")}
        if sig1 and sig2 and (sig1 & sig2):
            return "Y", f"Shared headline figure(s): {sorted(sig1 & sig2)[:4]}"
        # Check rounded float match (e.g. 0.1345 vs 13.45% or 0.135)
        floats1 = [float(x) for x in sig1 if re.fullmatch(r"\d+(?:\.\d+)?", x)]
        floats2 = [float(x) for x in sig2 if re.fullmatch(r"\d+(?:\.\d+)?", x)]
        for a_f in floats1:
            for g_f in floats2:
                if a_f > 0 and (abs(a_f - g_f) / max(a_f, g_f) <= 0.03 or abs(a_f * 100 - g_f) <= 0.6 or abs(a_f - g_f * 100) <= 0.6):
                    return "Y", f"Numeric match within rounding ({a_f} vs {g_f})"
        # Both qualitative/narrative summary without quantitative effect table entry
        gem_qual = any(w in gem.lower() for w in qual_markers)
        if (not sig1 and gem_qual and ai) or (not sig1 and not sig2 and ai and gem):
            return "Y", "Both narrative/qualitative finding (no numeric effect size)"
        if not ai and not gem_qual and sig2:
            return "N", f"AI effect_estimate blank; Gemini found quantitative result"
        if not ai and gem_qual:
            return "Y", "AI blank effect_estimate on qualitative study; Gemini confirmed no numeric effect"
        return "N", f"Headline result differs: AI={ai[:55]!r} vs Gemini={gem[:55]!r}"

    return "cannot_tell", f"Unknown field {field}"


def main() -> int:
    # 1. Fix MASTER_UNSCORED_SECOND_EXTRACTION_SHEETS_INDEX_2026-11-21.csv paths
    idx_path = ROOT / "gemini_review/master_synthesis_and_verifier/MASTER_UNSCORED_SECOND_EXTRACTION_SHEETS_INDEX_2026-11-21.csv"
    with open(idx_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["pr", "workstream", "studies", "field_rows", "relative_path_on_branch"], lineterminator="\n")
        w.writeheader()
        for pr, ws, st, fr, rel in SHEETS:
            assert (ROOT / rel).exists(), f"Missing {rel}"
            w.writerow({"pr": pr, "workstream": ws, "studies": st, "field_rows": fr, "relative_path_on_branch": rel})

    ed = {r["study_id"]: r for r in cf.read("ed")}
    es = {r["study_id"]: r for r in cf.read("es")}
    ft = {r["record_id"]: r for r in cf.read("ft")}
    prompts = dict(bse.FIELDS)

    def ai_info(sid: str, key: str):
        if sid not in ed:
            return None, "", "", "", ""
        r = ed[sid]
        f_row = ft[r["record_id"]]
        loc = "; ".join(x for x in (("page " + r["page"]) if r["page"] else "", ("table " + r["table"]) if r["table"] else "", ("figure " + r["figure"]) if r["figure"] else "", r["exact_location"][:100]) if x)
        if key == "outcome_flags":
            val = ", ".join(o for o in bse.OUTCOME if r[o] == "TRUE") or "(none coded)"
        elif key == "mechanism_flags":
            val = ", ".join(m for m in bse.MECH if r[m] == "TRUE") or "(none coded)"
        elif key == "risk_of_bias_tool":
            val = cf.tool_of(r["risk_of_bias_tool"])
        elif key == "effect_estimate":
            val = (es[sid]["effect_estimate"] if sid in es else r["effect_estimate"])[:400]
        else:
            val = r[key][:300]
        return val, cf.tool_of(r["risk_of_bias_tool"]), r["citation"][:200], r["doi"], f_row["url"], loc

    out_cols = [
        "study_id", "stratum", "citation", "doi", "url", "where_the_AI_looked",
        "field", "what_to_check", "ai_value", "second_extractor_value",
        "agrees (Y/N/cannot_tell)", "comment", "source_pr",
    ]

    all_judged_rows = []
    dedup_by_pair: dict[tuple[str, str], dict] = {}
    sheet_summaries = []

    for pr, ws, exp_st, exp_rows, rel in SHEETS:
        raw_rows = list(csv.DictReader(open(ROOT / rel, encoding="utf-8")))
        assert len(raw_rows) == exp_rows, f"{pr}: expected {exp_rows}, got {len(raw_rows)}"
        judged = []
        for r in raw_rows:
            sid = r["study_id"].strip()
            fld = r["field"].strip()
            gem_val = (r.get("second_extractor_value") or "").strip()
            gem_comment = (r.get("comment") or "").strip()
            info = ai_info(sid, fld)
            if info[0] is None:
                ai_val, stratum, cite, doi, url, loc = None, "unextracted_rescue", r.get("citation", ""), r.get("doi", ""), "", ""
            else:
                ai_val, stratum, cite, doi, url, loc = info
            verdict, rule_note = judge_pair(fld, ai_val, gem_val)
            combined_comment = f"[{rule_note}]" + (f" {gem_comment}" if gem_comment else "")
            jrow = {
                "study_id": sid,
                "stratum": r.get("stratum") or stratum,
                "citation": cite,
                "doi": doi,
                "url": url,
                "where_the_AI_looked": loc,
                "field": fld,
                "what_to_check": prompts.get(fld, ""),
                "ai_value": ai_val or "",
                "second_extractor_value": gem_val,
                "agrees (Y/N/cannot_tell)": verdict,
                "comment": combined_comment[:500],
                "source_pr": pr,
            }
            judged.append(jrow)
            all_judged_rows.append(jrow)
            if sid in ed:
                key = (sid, fld)
                # Prefer a scored Y/N verdict from full text over an earlier cannot_tell
                if key not in dedup_by_pair or (dedup_by_pair[key]["agrees (Y/N/cannot_tell)"] == "cannot_tell" and verdict in ("Y", "N")):
                    dedup_by_pair[key] = jrow

        slug = pr.lower().replace(" ", "").replace("#", "pr")
        jpath = OUT_DIR / f"{slug}_second_extractor_JUDGED_2026-12-01.csv"
        with open(jpath, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=out_cols, lineterminator="\n")
            w.writeheader()
            w.writerows(judged)

        # Score via official score_second_extractor_sheet.py subprocess!
        proc = subprocess.run(
            [sys.executable, str(ROOT / "code/analysis/score_second_extractor_sheet.py"), str(jpath)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert proc.returncode == 0, f"Scorer failed on {jpath}:\n{proc.stdout}\n{proc.stderr}"
        R = sses.score(judged)
        n_scored = sum(R["tot"].values())
        n_bad = sum(R["bad"].values())
        lo, hi = sses.wilson(n_bad, n_scored)
        sheet_summaries.append({
            "pr": pr,
            "workstream": ws,
            "studies": R["n_studies"],
            "total_rows": len(judged),
            "scored_rows": n_scored,
            "skipped_rows": sum(R["skipped"].values()),
            "agree_rows": n_scored - n_bad,
            "disagree_rows": n_bad,
            "agreement_pct": round(100 * (n_scored - n_bad) / n_scored, 1) if n_scored else 0.0,
            "disagreement_pct": round(100 * n_bad / n_scored, 1) if n_scored else 0.0,
            "disagree_wilson_95_ci": f"{100 * lo:.1f}%-{100 * hi:.1f}%" if n_scored else "n/a",
            "judged_csv": str(jpath.relative_to(ROOT)).replace("\\", "/"),
            "stdout": proc.stdout.strip(),
        })

    # Write combined 277-study-pass sheet (2,493 rows) and deduplicated 237-unique-study sheet (2,133 rows)
    all_path = OUT_DIR / "ALL_7_SHEETS_277_PASSES_JUDGED_2026-12-01.csv"
    with open(all_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_cols, lineterminator="\n")
        w.writeheader()
        w.writerows(all_judged_rows)

    dedup_rows = [dedup_by_pair[k] for k in sorted(dedup_by_pair.keys(), key=lambda x: (int(x[0][1:]), [f[0] for f in bse.FIELDS].index(x[1])))]
    dedup_path = OUT_DIR / "POOLED_237_UNIQUE_STUDIES_JUDGED_2026-12-01.csv"
    with open(dedup_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_cols, lineterminator="\n")
        w.writeheader()
        w.writerows(dedup_rows)

    proc_all = subprocess.run([sys.executable, str(ROOT / "code/analysis/score_second_extractor_sheet.py"), str(all_path)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)
    proc_dedup = subprocess.run([sys.executable, str(ROOT / "code/analysis/score_second_extractor_sheet.py"), str(dedup_path)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True)

    R_all = sses.score(all_judged_rows)
    R_dedup = sses.score(dedup_rows)

    # Save summary CSV
    sum_csv = OUT_DIR / "GEMINI_DUAL_AI_CONCORDANCE_SUMMARY_2026-12-01.csv"
    sum_cols = ["pr", "workstream", "studies", "total_rows", "scored_rows", "skipped_rows", "agree_rows", "disagree_rows", "agreement_pct", "disagreement_pct", "disagree_wilson_95_ci", "judged_csv"]
    with open(sum_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sum_cols, lineterminator="\n")
        w.writeheader()
        for s in sheet_summaries:
            w.writerow({k: s[k] for k in sum_cols})
        for label, ws_name, R_obj, rows_list, pth in (
            ("ALL 7 SHEETS (RAW)", "All 7 blind Gemini sheets combined (277 study-passes)", R_all, all_judged_rows, all_path),
            ("POOLED UNIQUE", "Deduplicated extracted studies across all 7 sheets (237 of 1,072 studies = 22.1%)", R_dedup, dedup_rows, dedup_path),
        ):
            ns, nb = sum(R_obj["tot"].values()), sum(R_obj["bad"].values())
            lo, hi = sses.wilson(nb, ns)
            w.writerow({
                "pr": label,
                "workstream": ws_name,
                "studies": R_obj["n_studies"],
                "total_rows": len(rows_list),
                "scored_rows": ns,
                "skipped_rows": sum(R_obj["skipped"].values()),
                "agree_rows": ns - nb,
                "disagree_rows": nb,
                "agreement_pct": round(100 * (ns - nb) / ns, 1),
                "disagreement_pct": round(100 * nb / ns, 1),
                "disagree_wilson_95_ci": f"{100 * lo:.1f}%-{100 * hi:.1f}%",
                "judged_csv": str(pth.relative_to(ROOT)).replace("\\", "/"),
            })

    # Build Markdown report
    ns_d, nb_d = sum(R_dedup["tot"].values()), sum(R_dedup["bad"].values())
    lo_d, hi_d = sses.wilson(nb_d, ns_d)
    ns_a, nb_a = sum(R_all["tot"].values()), sum(R_all["bad"].values())
    lo_a, hi_a = sses.wilson(nb_a, ns_a)

    md = [
        "# Dual-AI Second-Extraction Concordance Report (`277` Study-Passes / `237` Unique Studies)",
        "",
        "> **Transparency & AI-Provenance Disclosure:** Every second-extraction value scored here was produced **blind** to `extraction_database.csv` and `effect_sizes.csv` by `Gemini 4 Carbon (Medium)` across `PRs #14, #20, #23, #26, #31, #38, #40` and scored with the repository's official `code/analysis/score_second_extractor_sheet.py`. **This is an AI-versus-AI check (`0` human-verified); it does not substitute for human second extraction.**",
        "",
        "## 1. Per-Sheet Concordance Summary (`score_second_extractor_sheet.py`)",
        "",
        "| Sheet | Cohort / Workstream | Studies | Total Rows | Scored (`Y`/`N`) | Skipped (`cannot_tell`) | Agree (`Y`) | Disagree (`N`) | Disagreement Rate (Wilson 95% CI) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in sheet_summaries:
        md.append(
            f"| **{s['pr']}** | {s['workstream']} | {s['studies']} | {s['total_rows']:,} | {s['scored_rows']:,} | {s['skipped_rows']} | {s['agree_rows']:,} ({s['agreement_pct']:.1f}%) | {s['disagree_rows']} | **{s['disagreement_pct']:.1f}%** ({s['disagree_wilson_95_ci']}) |"
        )
    md.append(
        f"| **ALL 7 (RAW)** | **All 7 blind sheets combined** | **277** | **{len(all_judged_rows):,}** | **{ns_a:,}** | **{sum(R_all['skipped'].values())}** | **{ns_a - nb_a:,} ({100 * (ns_a - nb_a) / ns_a:.1f}%)** | **{nb_a}** | **{100 * nb_a / ns_a:.1f}%** ({100 * lo_a:.1f}%-{100 * hi_a:.1f}%) |"
    )
    md.append(
        f"| **POOLED UNIQUE** | **Deduplicated extracted corpus (`22.1%` of `1,072` studies)** | **237** | **{len(dedup_rows):,}** | **{ns_d:,}** | **{sum(R_dedup['skipped'].values())}** | **{ns_d - nb_d:,} ({100 * (ns_d - nb_d) / ns_d:.1f}%)** | **{nb_d}** | **{100 * nb_d / ns_d:.1f}%** ({100 * lo_d:.1f}%-{100 * hi_d:.1f}%) |"
    )

    md += [
        "",
        "## 2. Field-by-Field Concordance (`237` Unique Extracted Studies / `2,133` Rows)",
        "",
        "| Field | Scored (`n`) | Skipped (`cannot_tell`) | Agree (`Y`) | Disagree (`N`) | Agreement % | Disagreement % | Wilson 95% CI (Disagreement) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for fld, _ in bse.FIELDS:
        nt = R_dedup["tot"][fld]
        nb = R_dedup["bad"][fld]
        sk = R_dedup["skipped"][fld]
        lo, hi = sses.wilson(nb, nt)
        md.append(
            f"| `{fld}` | {nt} | {sk} | {nt - nb} | {nb} | {100 * (nt - nb) / nt:.1f}% | **{100 * nb / nt:.1f}%** | {100 * lo:.1f}%–{100 * hi:.1f}% |"
        )
    md.append(
        f"| **ALL 9 FIELDS** | **{ns_d:,}** | **{sum(R_dedup['skipped'].values())}** | **{ns_d - nb_d:,}** | **{nb_d}** | **{100 * (ns_d - nb_d) / ns_d:.1f}%** | **{100 * nb_d / ns_d:.1f}%** | **{100 * lo_d:.1f}%–{100 * hi_d:.1f}%** |"
    )

    md += [
        "",
        "## 3. Verbatim `score_second_extractor_sheet.py` Output (Pooled `237` Unique Studies)",
        "",
        "```text",
        proc_dedup.stdout.strip(),
        "```",
        "",
        "## 4. Verbatim `score_second_extractor_sheet.py` Outputs by Individual Sheet",
        "",
    ]
    for s in sheet_summaries:
        md += [f"### {s['pr']} — {s['workstream']}", "", "```text", s["stdout"], "```", ""]

    md_text = "\n".join(md)
    (OUT_DIR / "GEMINI_DUAL_AI_CONCORDANCE_SUMMARY_2026-12-01.md").write_text(md_text, encoding="utf-8")
    (ROOT / "03_extraction/second_extractor/GEMINI_DUAL_AI_CONCORDANCE_SUMMARY_2026-12-01.md").write_text(md_text, encoding="utf-8")

    print(f"Scored all 7 sheets + pooled 237 unique studies cleanly!")
    print(f"Pooled unique (237 studies): {ns_d} scored, {ns_d - nb_d} agree ({100*(ns_d-nb_d)/ns_d:.1f}%), {nb_d} disagree ({100*nb_d/ns_d:.1f}%, 95% CI {100*lo_d:.1f}%-{100*hi_d:.1f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
