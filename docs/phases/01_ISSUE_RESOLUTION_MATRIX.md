# ProteonIQ 2.0 — Phase 01 Issue Resolution Matrix

| Issue ID | Original Problem | Modified Files | Status | Test Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **SCI-001** | Synthetic sinusoidal pLDDT & `n_res=350` fallback | `backend/alphafold.py` | **RESOLVED** | `tests/test_alphafold.py` |
| **SCI-002** | Hardcoded `mean_plddt=88.5` on empty scores | `backend/alphafold.py` | **RESOLVED** | `tests/test_alphafold.py::test_alphafold_empty_and_invalid_confidence` |
| **SCI-003** | Synthetic TP53-prefix sequence fallback | `backend/uniprot.py`, `backend/search.py` | **RESOLVED** | `tests/test_uniprot.py` |
| **SCI-004** | Fabricated citation title on PMID `34433607` | `backend/pubmed.py` | **RESOLVED** | `tests/test_pubmed.py` |
| **SCI-005** | Unvalidated ΔΔG (`kcal/mol`) & pathogenicity labels | `backend/mutation_engine.py`, `frontend/views/mutation_simulator.py` | **RESOLVED** | `tests/test_mutation_engine.py` |
| **SCI-006** | Hardcoded docking affinities & target mismatches | `backend/docking_engine.py` | **RESOLVED** | `tests/test_docking_engine.py` |
| **SCI-007** | Synthetic poly-ALA helix & `1TUP` default | `frontend/components/protein_viewer.py` | **RESOLVED** | `tests/test_protein_viewer.py` |
| **SCI-008** | Generic LLM fallback templates presented as facts | `backend/llm.py` | **RESOLVED** | `tests/test_llm.py` |

