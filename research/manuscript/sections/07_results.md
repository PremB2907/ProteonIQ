# 5. Results

## 5.1 Biomedical Knowledge Base Characteristics
The frozen knowledge base (`2.0.0-alpha`) contains **16** UniProtKB proteins, **16** HGNC genes, **160** ClinVar variants, **16** evidence records, and **3** canonical biomedical rules (`KB-R001`..`KB-R003`). The derived NetworkX `MultiDiGraph` contains **211** nodes and **176** edges, and the lexical RAG corpus indexes **176** documents (Table 1).

## 5.2 Variant Mapping and Data Quality
Across `N=160` ClinVar variants, `60` (`37.50%`) are missense, `5` (`3.12%`) are nonsense, `2` (`1.25%`) are other consequences, and `93` (`58.12%`) are non-missense or unknown. Sequence-consistency verification succeeded for `58` variants (`58/160 = 36.25%` overall coverage; `58/60 = 96.67%` of missense variants), while `2` had reference mismatches, `7` had unsupported consequences, and `93` lacked sufficient metadata (Table 2, Figure 4).

## 5.3 Formal Reasoning Evaluation
Within post-fix evaluation, the canonical symbolic engine achieved **1.0000** accuracy, **1.0000** macro-F1, **1.0000** Cohen's $\kappa$, and **1.0000** trace validity on Track A (`n=200` synthetic formal cases); **1.0000** accuracy, **1.0000** macro-F1, and **1.0000** rule precision/recall/F1 on Track B (`n=64` KB-derived cases); and **1.0000** consistency across `40` perturbation cases on Track C (Table 3). Track B overlaps the 16-protein development KB and reflects post-fix verification after correcting a backward-chaining operator defect.

## 5.4 Mutation Classification Benchmark
On `n=34` ClinVar missense variants (`23` pathogenic/likely pathogenic, `11` benign/likely benign; `8` proteins), **Grantham distance** achieved AUROC **0.7688** (95% CI [0.5768, 0.9341], AP **0.8848**), outperforming the **ProteonIQ heuristic** (AUROC **0.6759**, 95% CI [0.4916, 0.8580], AP **0.8258**) and **negative BLOSUM62** (AUROC **0.5613**, 95% CI [0.4545, 0.6790], AP **0.6840**) (Table 4, Figure 3). In grouped protein-cluster bootstrap (`996` valid resamples), the difference (Grantham minus ProteonIQ = **+0.0929**, 95% CI **[−0.1111, +0.2934]**) included zero and was not statistically significant.

## 5.5 Literature Retrieval Evaluation
In an exploratory pilot over `49` PubMed publications and `5` developer-annotated queries, lexical retrieval achieved `Precision@5 = 0.8000`, `Recall@10 = 0.8178`, and `MRR = 1.0000` (Table 5).

## 5.6 Grounding Pilot (G0–G2)
Across `20` paired questions (`60` Groq `openai/gpt-oss-120b` requests, `max_tokens=256`), the **response-level required-token failure rate** (corrected from `unsupported_pct`) was **80.0%** (G0), **65.0%** (G1), and **60.0%** (G2), while the automated accuracy proxy (1–5 scale) was **1.80** (G0), **2.40** (G1), and **2.40** (G2) (Table 6, Figure 6). Raw response audit identified `1` empty response and `8` responses reaching the `256`-token cap. Exact McNemar comparisons yielded non-significant Holm-adjusted p-values: G1 vs G0 ($p_{\text{raw}}=0.25$, $p_{\text{Holm}}=0.50$), G2 vs G1 ($p_{\text{raw}}=1.00$, $p_{\text{Holm}}=1.00$), and G2 vs G0 ($p_{\text{raw}}=0.125$, $p_{\text{Holm}}=0.375$) (Table 7).

## 5.7 Exploratory Ablation Analysis (A0–A7)
Of `160` planned question-condition pairs (`20` questions × `8` conditions), `61` raw records were collected (`45` `SUCCESS`, `16` `RATE_LIMITED`, `128` API attempts), yielding only **4 complete eight-condition cases (`Q01`–`Q04`)** (Table 10, Figure 7). Because `n` varied across conditions (`n=4` to `6`), results are strictly exploratory: `A3` (deterministic template, `0` LLM calls) scored the highest automated proxy (`3.667`, `0.00%` proxy unsupported) compared with `A0` (`2.333`, `33.33%`), while `A5` (`2.667`) and `A7` (`3.000`, `n=4`) also exceeded `A0` on the incomplete subset (Table 9, Figure 8). Rule F1 (`1.0000`) in prior summaries reflects inherited Phase 12 benchmark performance rather than independent per-condition rule evaluation.

## 5.8 Computational Performance & 5.9 Reproducibility
Canonical forward-chaining latency across `10, 25, 50, 100, 250` synthetic rules measured `0.927, 7.007, 43.398, 306.811, 4442.258` ms, respectively (Table 11, Figure 5). Offline reproducibility verification (`scripts/reproduce_research.py`) confirmed **49** frozen artifacts with `0` integrity errors and deterministic hash `3ea58391c7a397a4` under `0` external LLM calls (Table 12, Figure 10).

## 5.10 Structural Case Study & 5.11 Human Evaluation
Verified AlphaFold `AF-P04637-F1` (TP53 `P04637`) metrics recorded `393` residues, `3060` atoms, centroid `[2.226, 0.941, -6.644]`, $R_g = 33.601$ Å, `1063` C-alpha contacts ($\le 8.0$ Å), mean pLDDT `75.05`, and median pLDDT `91.62`; raw coordinate files are not cached locally, so Figure 9 is marked `UNAVAILABLE_RAW_COORDINATES`. All human evaluation metrics (`N`, learning gain, SUS, expert clarity, inter-annotator agreement) are `NOT_EVALUATED` (Table 13).

