# Brazil `unclear` outcomes: disposition audit (updated 2026-12-01)

Scope: diagnosis only. No `win_loss` value in the dataset was changed and no user/utility label was assigned.

> **2026-12-01 bugfix note (`PR #45`):** The initial 2026-11-27 version of `disposition_audit.py` matched only `recurso não provido` in `DESP`, causing `1,122` rows phrased *"Recurso conhecido e não provido"* or *"Apelação não provida"* to fall through to `\bprovido\b` (`PROVIDO`). Adding `\bn[aã]o\s+provid[oa]s?\b` and `\bsem\s+provimento\b` to `DESP` (plus `CROSS_APPEAL_MIXED` when opposing appeals have opposite outcomes in the same tail) restores the true Brazilian appellate affirmance rate below.

Of 11,724 Brazilian rows, 7,243 (61.8%) are `unclear`. Reading the last 700 characters of each `unclear` summary:

| Disposition found in the tail | Rows | Share |
|---|---:|---:|
| none recognised (`NONE`) | 3,796 | 52.4% |
| `DESPROVIDO` — desprovido / improvido / não provido / negado provimento (appeal failed) | 2,477 | 34.2% |
| `PROVIDO` — provido / dado provimento (appeal succeeded) | 663 | 9.2% |
| `PARTIAL_PROVIDO` — parcialmente provido / provido em parte | 133 | 1.8% |
| `NAO_CONHECIDO` — não conhecido / deserto | 79 | 1.1% |
| `CROSS_APPEAL_MIXED` — dual appeals with opposite dispositions (`provido` + `não provido`) | 95 | 1.3% |

So 47.6% of the `unclear` rows (3,447) state whether the appeal succeeded, with appellate affirmances (`DESPROVIDO`, 2,477 rows = 71.9% of recognised dispositions) substantially outnumbering reversals (`PROVIDO`, 663 rows = 19.2%).

**Why this does not become a user/utility label automatically.** "Provido" means the appellant won. The label the dataset needs is whether the water user or the utility won, so the appellant must be known. Among `unclear` rows, a utility is named as appellant in 557 rows, an appellant role word without a utility appears in 1,543, and no appellant role word appears in 5,143.

Files: `disposition_audit.py` (rebuilds the CSV from the coded dataset) and `../../legal-last-mile-systematic-review/gemini_review/` (`PR #45` 260-case blind validation of NL and BR outcomes).
