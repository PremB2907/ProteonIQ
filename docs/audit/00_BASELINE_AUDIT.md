# ProteonIQ 2.0 — Phase 00 Baseline Audit

**Audit Date:** 2026-12-14  
**Target Directory:** `/home/prem/Prem Projects/ProteonIQ`  
**Phase:** Phase 00 — Repository Audit and Baseline Preservation  
**Status:** COMPLETE (with environment blockers noted for runtime smoke test)

---

## 1. Repository & Environment Baseline

| Property | Observed Value |
| :--- | :--- |
| **Working Directory** | `/home/prem/Prem Projects/ProteonIQ` |
| **Git Repository** | NOT PRESENT (`fatal: not a git repository`) |
| **Git Branch / Commit / Remotes** | NOT VERIFIED (no `.git` directory) |
| **OS** | Linux `7.0.0-48-generic #48-Ubuntu SMP PREEMPT_DYNAMIC x86_64` |
| **Python Version** | `Python 3.14.4` (`/usr/bin/python3`) |
| **SQLite Version** | `3.46.1` |
| **Streamlit Version** | NOT INSTALLED (`ModuleNotFoundError: No module named 'streamlit'`) |
| **CPU / Memory** | 12 cores / 14 GiB RAM (8.2 GiB available) |
| **GPU (`nvidia-smi`)** | NOT DETECTED (`No devices were found` / `No nvidia-smi`) |

---

## 2. Source Code Inventory Summary

Total Python files: **32** (`app.py`, 13 `backend/*.py`, 4 `frontend/components/*.py`, 1 `frontend/theme.py`, 13 `frontend/views/*.py`).  
Total Knowledge Base JSON files: **3** (`facts.json`, `rules.json`, `graph_schema.json`).  
Total SQLite databases: **1** (`data/proteoniq.db`).  
Automated tests: **0** (no `tests/` directory or test files found).

---

## 3. Data Provenance Classification

| Data Source | Provider / Endpoint | Cache | Fallback Behaviour | Provenance Class |
| :--- | :--- | :--- | :--- | :--- |
| **Protein Metadata & Sequence** | UniProt REST API (`https://rest.uniprot.org/uniprotkb`) | SQLite `protein_cache` | `backend/uniprot.py` checks `_local_facts` first in `search_by_query` and generates dummy TP53-prefix repeated sequence in `_get_fallback` | `PARTIALLY_VERIFIED` (API) / `SYNTHETIC` (fallback) |
| **3D Structure & pLDDT** | AlphaFold DB EBI API (`https://alphafold.ebi.ac.uk/api/prediction`) | SQLite `protein_cache` + `_PDB_CACHE` | `backend/alphafold.py` generates synthetic oscillating pLDDT; `protein_viewer.py` generates 44-res poly-ALA helix or defaults to `1TUP` | `PARTIALLY_VERIFIED` (API) / `SYNTHETIC` (fallback) |
| **Literature Citations** | NCBI PubMed eUtils (`esearch.fcgi`, `esummary.fcgi`) | SQLite `protein_cache` | `backend/pubmed.py` returns hardcoded citations or fabricated title with PMID `34433607` | `PARTIALLY_VERIFIED` (API) / `SYNTHETIC` (fallback) |
| **Mutation ΔΔG & Pathogenicity** | Local heuristic (`backend/mutation_engine.py`) | None | N/A | `SYNTHETIC` |
| **Drug Docking (ΔG, Ki, Contacts)** | Local hardcoded dict (`backend/docking_engine.py`) | None | N/A | `SYNTHETIC` |
| **LLM Explanations** | Groq API (`https://api.groq.com/openai/v1/chat/completions`) | None | `backend/llm.py` returns generic templated explanations | `UNVERIFIED` (API) / `SYNTHETIC` (fallback) |

---

## 4. Symbolic AI & Knowledge Base Audit

- **FactBase (`backend/expert_system.py`):** Stores attribute-value pairs in a flat dict (`_facts`). `assert_fact` overwrites existing values, so contradictory facts cannot coexist. `has_fact` only supports `==`, `!=`, `in`, `contains` (no numeric comparisons).
- **ForwardChainingEngine:** Fires unfired rules sorted by condition count descending. Terminates via `fired_rule_ids` set.
- **BackwardChainingEngine:** `prove_hypothesis` has **no cycle detection** (can hit `RecursionError` on cyclic rules) and treats unprovable hypotheses as `False` (closed-world assumption).
- **Knowledge Base Counts:**
  - `knowledge_base/facts.json`: **8** proteins (`TP53`, `CFTR`, `BRCA1`, `EGFR`, `ACE2`, `INS`, `APP`, `TNF`).
  - `knowledge_base/rules.json`: **8** rules.
  - `knowledge_base/graph_schema.json`: **8** node types, **7** edge relations.

---

## 5. Database Audit (`data/proteoniq.db`)

- **Integrity Check:** `PRAGMA integrity_check;` -> `ok`.
- **Tables:**
  - `protein_cache`: **3** rows (no TTL/expiration column).
  - `search_history`: **85** rows.
  - `settings`: **0** rows.
  - `sqlite_sequence`: **1** row.

---

## 6. Research Readiness Assessment

The repository currently has **no** independent evaluation datasets, ground truth annotations, benchmark scripts, ablation configurations, evaluation metrics, random seed management, or experiment outputs. It is **NOT READY** for reproducible research publication without addressing the P0 scientific integrity issues and adding an evaluation suite.

