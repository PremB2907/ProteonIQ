# ProteonIQ 2.0 — Supervisor Review Package

## 1. Original Manuscript & Supervisor Feedback Status
- **Original Files (`ProteonIQ Journal Manuscript Draft.docx`, `Discussion.docx`, `RAJI draft.pdf`, `SLA Stage 3_41,42.pdf`):** Not found in `/home/prem/Prem Projects/ProteonIQ`; preserved untouched externally.
- **Supervisor Priority Addressed:** *"First work on Results, i have added one table for result so try to fill that result, once we have proper results will modify manuscript accordingly."* — All 13 results tables (`research/manuscript/tables/table_01..13.csv`) and `verification/original_table_completion_matrix.csv` have been populated strictly from frozen experimental artifacts.

## 2. Populated Results Summary & Honest Statistical Interpretation
| Original Table | Populated Result | Status | Required Methodological Note |
| --- | --- | --- | --- |
| Rule Evaluation | Track A `1.0000` ($n=200$), Track B `1.0000` ($n=64$), Track C `1.0000` ($n=40$) | `ACTUAL_VALUE_AVAILABLE` | Post-fix verification; Track B overlaps 16-protein KB |
| Grounding Evaluation | Token failure rate: G0 `80%`, G1 `65%`, G2 `60%` ($n=20$); Holm $p \ge 0.375$ | `METRIC_DEFINITION_CHANGED` | Lexical required-token failure rate, not atomic hallucination; non-significant |
| Mutation Benchmark | Grantham `0.7688`, ProteonIQ `0.6759`, Neg BLOSUM62 `0.5613` ($n=34$) | `ACTUAL_VALUE_AVAILABLE` | Grouped CI95 `[−0.1111, +0.2934]` includes 0 (non-significant) |
| A0–A7 Ablation | `4/20` complete cases (`Q01`–`Q04`), `61` raw records (`16` rate-limited) | `INSUFFICIENT_EVIDENCE` | Inconclusive due to API rate limits; `A3` template > `A0` on proxy |
| User Study | No participant study conducted | `NOT_EVALUATED` | Moved to Future Work; zero fabricated participant metrics |

## 3. Publication Figures & Reproducibility
- **9 Vector Figures Generated** (`SVG`, `PDF`, `300-DPI PNG` in `research/manuscript/figures/`); **Figure 9** (`figure_09_structural_case_study`) marked `UNAVAILABLE_RAW_COORDINATES` (no local `.pdb`/`.cif` file).
- **Offline Reproducibility:** `49` verified artifacts, `0` errors, deterministic hash `3ea58391c7a397a4`, `0` new LLM calls.

## 4. Author Decisions Required
See `research/manuscript/verification/author_decisions_required.md` (title selection, target journal, declarations, unverified DOIs, git push of `research/`, and `LICENSE` selection).

