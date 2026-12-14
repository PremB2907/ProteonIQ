# ProteonIQ 2.0 — Phase 08 RAG Architecture

- **Package:** `backend/rag/` (`models.py`, `corpus.py`, `lexical_retriever.py`, `citation_validator.py`, `pipeline.py`, `__init__.py`)
- **Corpus:** 176 documents (16 UniProtKB proteins + 160 NCBI ClinVar variants) with SHA-256 content hash.
- **Ablation Support:** `A0`–`A7` conditions with strict component isolation (`A2` disables graph, `A3` disables LLM, `A5` disables trace, `A7` disables retrieval/graph/symbolic).

