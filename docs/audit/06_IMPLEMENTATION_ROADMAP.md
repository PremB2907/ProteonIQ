# ProteonIQ 2.0 — Implementation Roadmap

1. **Phase 01 — Environment, Provenance & Critical Integrity Fixes:**
   - Set up isolated virtual environment and install/verify `requirements.txt`.
   - Remove all silent synthetic fallbacks (`alphafold.py`, `uniprot.py`, `pubmed.py`, `protein_viewer.py`) and replace with explicit `UNAVAILABLE` states and provenance metadata.
   - Fix XSS risks (`unsafe_allow_html=True` on dynamic LLM/API content) and session-scope `UnifiedLLMClient`.
   - Add `pytest` baseline test suite.
2. **Phase 02 — Scientific Engines & Data Integration:**
   - Replace/fix `docking_engine.py` target-ligand mappings and integrate real ChEMBL/BindingDB data.
   - Refactor `mutation_engine.py` to clearly separate heuristic estimates from validated ClinVar/FoldX/ESM-1v data.
3. **Phase 03 — Symbolic AI & Knowledge Base Upgrade:**
   - Add cycle detection, numeric operators, and three-valued logic (`TRUE`/`FALSE`/`UNKNOWN`) to `expert_system.py`.
   - Expand and provenance-tag `knowledge_base/`.
4. **Phase 04 — Research Readiness & Benchmarking:**
   - Add evaluation datasets, ground-truth benchmarks, and reproducible experiment scripts.

