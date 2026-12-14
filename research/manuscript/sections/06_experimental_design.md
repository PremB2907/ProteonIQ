# 4. Experimental Design & Production-Benchmark Equivalence

## 4.1 Evaluation Tracks
All experiments were frozen prior to Phase 18 with zero new external LLM requests (`0` Groq/Gemini calls):
1. **Variant Mapping Audit:** Complete inventory of all `160` KB ClinVar variants (`development_mapping_summary.json`).
2. **Formal Reasoning Benchmark:** Track A (`n=200` synthetic formal logic cases), Track B (`n=64` KB-derived biomedical cases), Track C (`n=40` order/noise perturbation cases), and rule-scaling latency (`10, 25, 50, 100, 250` rules).
3. **Mutation Classification Benchmark:** `n=34` ClinVar missense variants (`23` pathogenic/likely pathogenic, `11` benign/likely benign) across `8` protein clusters, evaluated via AUROC, Average Precision (AP), and grouped protein-cluster bootstrap (`996` valid resamples).
4. **Literature Retrieval Pilot:** `n=5` developer-annotated queries over `49` PubMed publications (`Precision@5`, `Recall@10`, `MRR`).
5. **LLM Grounding Pilot (G0–G2):** `n=20` paired questions (`60` requests) on Groq `openai/gpt-oss-120b` (`temperature=0.0`, `max_tokens=256`) comparing G0 (standalone LLM), G1 (LLM + retrieved context), and G2 (LLM + retrieved context + symbolic trace), analyzed with exact McNemar tests and Holm-Bonferroni correction.
6. **Exploratory A0–A7 Ablation Pilot:** `8` conditions (`A0` Full through `A7` Standalone LLM) planned across `20` questions (`160` cells) on `openai/gpt-oss-120b` (`max_tokens=1024`, budget `155` attempts, `128` attempts used).

## 4.2 Production-Benchmark Equivalence Audit
- **Symbolic Reasoning & Knowledge Graph:** Benchmarks invoke the canonical `backend/symbolic_reasoning/` and `backend/graph/` implementations directly.
- **Mutation Scoring:** `evaluation_features.csv` uses the canonical `backend/variants/physicochemical.py` functions.
- **LLM Grounding & Ablation Runners:** `run_grounding_benchmark.py` and `run_phase14_1.py` wrap canonical `NeuroSymbolicRAGPipeline` and `ExpertSystemEngine` components with benchmark-specific prompt templates, `max_tokens` caps (`256` / `1024`), and deterministic token/sentence proxy scorers; therefore, benchmark proxy scores do not measure end-to-end Streamlit UI user experience.

