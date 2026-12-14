# ProteonIQ 2.0 — Results and Discussion Package

This standalone document compiles the verified Results (`sections/07_results.md`), Discussion (`sections/08_discussion.md`), Limitations (`sections/09_limitations.md`), and Threats to Validity (`sections/10_threats_to_validity.md`) grounded in `research/manuscript/tables/consolidated_tables.md` and `research/manuscript/verification/claim_evidence_register.csv`.

## Summary of Key Quantitative Findings
- **Knowledge Base & Graph:** 16 UniProtKB proteins, 16 HGNC genes, 160 ClinVar variants, 16 evidence records, 3 canonical rules (`KB-R001`..`KB-R003`), 211 KG nodes, 176 KG edges, 176 RAG documents, 49 PubMed publications.
- **Variant Mapping (`N=160`):** 58/160 (`36.25%`) overall verified; 58/60 (`96.67%`) missense verified.
- **Formal Reasoning (Post-Fix):** Track A (`n=200`): `1.0000` acc; Track B (`n=64`, KB overlap): `1.0000` acc / rule F1; Track C (`n=40`): `1.0000` consistency.
- **Mutation Benchmark (`n=34`, `8` proteins):** Grantham AUROC `0.7688` > ProteonIQ `0.6759` > Neg BLOSUM62 `0.5613` (grouped diff CI95 `[−0.1111, +0.2934]`, non-significant).
- **Literature Pilot (`n=5` queries):** `P@5 = 0.8000`, `R@10 = 0.8178`, `MRR = 1.0000`.
- **Grounding Pilot (`n=20`, `openai/gpt-oss-120b`, `max_tokens=256`):** Response-level required-token failure rate `80%` (G0) -> `65%` (G1) -> `60%` (G2); Holm-adjusted McNemar $p \ge 0.375$ (non-significant).
- **Ablation Pilot (`A0`–`A7`):** `4/20` complete matched cases (`Q01`–`Q04`), `16` rate-limited; inconclusive.
- **Human Study:** `NOT_EVALUATED`.
- **Reproducibility:** `49` verified artifacts, `0` errors, deterministic hash `3ea58391c7a397a4`.

