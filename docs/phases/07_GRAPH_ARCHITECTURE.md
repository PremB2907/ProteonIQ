# ProteonIQ 2.0 — Phase 07 Evidence-Aware Knowledge Graph Architecture

- **Package:** `backend/graph/` (`models.py`, `builder.py`, `service.py`, `__init__.py`)
- **Engine:** `networkx.MultiDiGraph` preserving multiple assertions and contexts.
- **Strict Variant Mapping Policy:** `VARIANT -> VARIANT_OF_GENE -> GENE` created for all 160 ClinVar variants; `MAPS_TO_PROTEIN` is NOT created for `UNVERIFIED` mappings.
- **Ablation Support:** `KnowledgeGraphService(enabled=False)` disables graph construction and context retrieval.

