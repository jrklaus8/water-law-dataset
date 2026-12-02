# Claude's check of the Gemini audit on `main` (2026-12-01)

*Written by Claude. AI check of an AI audit; nothing here is human verification. Everything below is what I actually ran or read; items I did not check are listed at the end.*

## What I ran

- Synced to `origin/main` (`00277d3`) and ran `code/analysis/verify_repository.py`: **204 checks passed, 0 failed** (the xlsx check is skipped without `openpyxl`).
- Read the Gemini reports for the tier-3 (50 records) and tier-2 (102 records plus 48 decoys) blind screens, the run log for tier 3, one raw call file, and the dual-AI second-extraction concordance summary.
- Counted the `QUOTE_VERIFICATION_*.csv` result columns across the 18 files in `gemini_review/`.
- Spot-checked one paper against the PDF text in the PI's Drive (Bond 2013, `R0299C96CF472`).

## What holds up

- **Blinding and logging were done as the brief asked.** The tier-3 run log gives the SHA-256 of the brief (`988b522f…`, the committed brief), the blind input file and the criteria file; each raw call file carries `brief_sha256`, `prompt_sha256` and a PDF or text hash; 50 records have a run-1 file, 10 have a run-2 rerun.
- **Quotes mostly verify.** In the verification files the failing share is small: for example tier-3 260 verified, 1 not found, 4 with no quotes; tier-2 684 verified, 4 not found. The two largest "not found" counts are in `swim-4d-and-cata-closure` (10) and `sparse-records-audit` (9) out of several hundred each. Quotes that fail to verify should be treated as unsupported.
- **The AI-use ledger already lists the Gemini audit** (row "Blind second-AI audit", label `gemini_review/ (PRs #10-#45)`, 0 human-checked), and `AI_USE_STATEMENT.md` has a paragraph on it. The verifier passes with it in place.
- **The tier-3 and tier-2 counts in the Gemini reports match my own recount** from the screening CSVs (tier 3: 20 include, 26 exclude, 4 cannot_tell; tier 2: 72 exclude, 3 include, 27 cannot_tell under the narrow reading; 12 more include under the plain wording).

## What does not hold up, or is thinner than it looks

1. **Model identity is the IDE session label, not an API response.** The run log says so itself: the model is taken from the Antigravity settings event (`Gemini 4 Carbon (Medium)`), because subagents run through Google's internal planner and expose no API `modelVersion`. That meets the brief only partly. Treat the model name as the label the IDE showed, not as verified.
2. **The funding and competing-interests statement is out of date.** `00_admin/disclosures/FUNDING_AND_COMPETING_INTERESTS_TEMPLATE.md` still says Gemini runs used `gemini-3.1-flash-lite` on the author's free-tier API key. The 2026-11 to 2026-12 audit used `Gemini 4 Carbon` through Antigravity; who paid for it, and under what terms, is not stated anywhere I read. Also not yet disclosed: the Legal Data Hunter academic credits. Both are statements for the PI to word (see `drafts/DRAFT_FUNDING_DISCLOSURE_UPDATE_2026-12-01.md`).
3. **`CURRENT_FIGURES.md` does not count the Gemini passes.** Its "blind-re-screened by a second AI model" row counts only the Codex-labelled `reviewer_2` rows (112). The Gemini results live in `gemini_review/` and are not in the screening database, which is consistent with "0 human-checked" but means a reader of the figures file alone would not see them.
4. **A model that disagrees is not a model that is right.** Gemini excluded 26 of 50 tier-3 includes and flagged 22 of 41 readable random S201+ includes. These are AI-versus-AI disagreements on a reading (the narrow 2026-10-13 criterion 2) that is itself a post-hoc ruling. Only a human read of the contested records says who is right.

## Spot check: Bond 2013 (`R0299C96CF472`, S647)

Claude included it; Gemini excluded it E05 as a normative essay. I read the Drive text version of the PDF (61,710 characters). It has no methods section, no interviews, no sample, no tables of data; it reports one secondary city-survey statistic ("65 per cent of the population use communal standpipes") and otherwise argues about rights-talk, commons and the Mazibuko litigation. **Gemini's E05 reading looks right.** Claude's extraction row for S647 cites "household service-type breakdown tables" and "documentary/case-law analysis"; I could not find tables in the text version, though a text extraction can drop tables and figures, so I would check the PDF pages 125-143 by eye before concluding the extraction invented them. This is one paper out of 50; it does not show Gemini is right about the others.

## Not checked

- The other 49 tier-3 verdicts and all tier-2 verdicts against the papers.
- Whether the three `NOT FOUND` rates differ by workstream for a reason.
- The 237-study second-extraction scoring (I did not re-run `score_second_extractor_sheet.py` on the merged sheets).
- Whether the OSF draft quotes figures that predate the Gemini audit. The verifier passes, but it checks only the documents it lists.
