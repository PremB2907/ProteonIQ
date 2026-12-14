# ProteonIQ: An Evidence-Aware Neuro-Symbolic Framework for Explainable Protein Intelligence and Grounded Biomedical Reasoning

*(Draft v2 — Assembled from verified Phase 18 sections; pending author title confirmation, declarations, and journal template)*

---

## Abstract
See `research/manuscript/sections/02_abstract.md` for both Structured and Concise Unstructured Abstracts.

## 1. Introduction
See `research/manuscript/sections/03_introduction.md`.

## 2. Related Work
See `research/manuscript/sections/04_related_work.md`.

## 3. Methodology & 4. Experimental Design
See `research/manuscript/sections/05_methodology.md` and `research/manuscript/sections/06_experimental_design.md`.

## 5. Results
See `research/manuscript/sections/07_results.md` and `research/manuscript/tables/consolidated_tables.md`.

### Figure Captions (All Frozen-Data Derived)
- **Figure 1 (`figure_01_system_architecture`):** Implemented ProteonIQ 2.0 neuro-symbolic architecture. Solid boundaries indicate canonical production modules (`backend/app_services.py`, `backend/symbolic_reasoning/`, `backend/graph/`, `app.py`); dashed boundaries indicate optional or exploratory RAG/LLM gateway components.
- **Figure 2 (`figure_02_evidence_reasoning_workflow`):** Formal evidence evaluation, forward/backward symbolic chaining, and open-world abstention workflow (`INSUFFICIENT_EVIDENCE`, `CONFLICTING`, `UNVERIFIED`).
- **Figure 3 (`figure_03_mutation_benchmark`):** ClinVar missense ROC curves ($n=34$, $23$ pathogenic/likely pathogenic, $11$ benign/likely benign across $8$ proteins). Grantham AUROC $0.7688$ (95% CI $[0.5768, 0.9341]$), ProteonIQ heuristic $0.6759$ ($[0.4916, 0.8580]$), negative BLOSUM62 $0.5613$ ($[0.4545, 0.6790]$). Grouped bootstrap difference (Grantham minus ProteonIQ $= +0.0929$, 95% CI $[-0.1111, +0.2934]$) is non-significant.
- **Figure 4 (`figure_04_variant_mapping`):** Development variant sequence-consistency mapping across $N=160$ ClinVar variants: $58$ `VERIFIED` ($36.25\%$ overall; $58/60 = 96.67\%$ of missense), $2$ `REFERENCE_MISMATCH`, $7$ `UNSUPPORTED_CONSEQUENCE`, and $93$ `INSUFFICIENT_METADATA`.
- **Figure 5 (`figure_05_reasoning_scaling`):** Measured canonical forward-chaining latency across $10, 25, 50, 100, 250$ synthetic rules ($0.927$ ms to $4442.258$ ms).
- **Figure 6 (`figure_06_grounding_evaluation`):** Exploratory Groq `openai/gpt-oss-120b` grounding pilot ($n=20$ paired questions, `max_tokens=256`). Panel A: response-level required-token failure rate ($80\% \to 65\% \to 60\%$). Panel B: automated accuracy proxy ($1.80 \to 2.40 \to 2.40$). All Holm-adjusted McNemar comparisons are non-significant ($p \ge 0.375$).
- **Figure 7 (`figure_07_ablation_missingness`):** Question (`Q01`–`Q20`) by condition (`A0`–`A7`) completion matrix ($61$ raw records, $45$ `SUCCESS`, $16$ `RATE_LIMITED`). Only `Q01`–`Q04` have complete 8-condition observations.
- **Figure 8 (`figure_08_ablation_results`):** Exploratory A0–A7 automated accuracy proxy with observed per-condition sample sizes ($n=4$ to $6$). `A3` uses deterministic templates ($0$ LLM calls). Not statistically comparable due to missingness.
- **Figure 9 (`figure_09_structural_case_study`):** `UNAVAILABLE_RAW_COORDINATES` — no cached PDB/CIF coordinate file exists locally; summary metrics for `AF-P04637-F1` ($393$ residues, $R_g = 33.601$ Å, mean pLDDT $75.05$) are reported in text only.
- **Figure 10 (`figure_10_reproducibility_workflow`):** Offline frozen-data reproducibility pipeline verifying $49$ artifacts (`0` errors, deterministic hash `3ea58391c7a397a4`) with `0` external LLM API calls.

## 6. Discussion, 7. Limitations, 8. Threats to Validity, 9. Future Work & 10. Conclusion
See `sections/08_discussion.md` through `sections/14_declarations_pending_confirmation.md`.

