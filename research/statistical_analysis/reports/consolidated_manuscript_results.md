# ProteonIQ 2.0 — Consolidated Manuscript Results Package (Phase 15)

**Deterministic Hash:** `655415e4a8a61673` | **Zero New API Requests:** `True` | **Artifacts Inventoried:** `39`

1. **Knowledge Base & Graph:** `16` UniProtKB proteins, `16` genes, `160` ClinVar variants (`58` verified missense mappings), `3` canonical rules, `211` graph nodes, `176` graph edges, `49` PubMed publications.
2. **Mutation Benchmark (`n=34`, `8` proteins):** Grantham AUROC `0.7688`, ProteonIQ Heuristic `0.6759`, -BLOSUM62 `0.5613`; protein-grouped diff `Grantham - ProteonIQ = +0.0929` (95% CI: `-0.1111` to `+0.2934`).
3. **Literature Retrieval (`n=5` developer-annotated queries):** `Precision@5 = 0.8000`, `Recall@10 = 0.8178`, `MRR = 1.0000`.
4. **Formal & Biomedical Reasoning:** Track A (`n=200`): `1.0000` acc; Track B (`n=64`): `1.0000` acc, `System-Reference Kappa = 1.0000`; Track C (`n=40`): `1.0000` consistency.
5. **Grounding Pilot (`n=20` paired, `openai/gpt-oss-120b`):** Response required-token failure rate `G0=80%`, `G1=65%`, `G2=60%` (`G2 vs G0` exact McNemar $p=0.125$, Holm $p=0.375$).
6. **Ablation Pilot (`A0`–`A7`, `max_tokens=1024`):** `4` complete 8-condition cases (`Q01`–`Q04`); rate-limited by Groq free-tier TPM (`n=4..6` per condition).
7. **Human Evaluation:** `Clarity (1–5)`, `Learning gain`, `SUS`, and human inter-annotator agreement remain `NOT_EVALUATED`.

