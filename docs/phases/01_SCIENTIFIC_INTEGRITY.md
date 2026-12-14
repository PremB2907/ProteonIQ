# ProteonIQ 2.0 — Phase 01 Scientific Integrity Reconstruction

**Date:** 2026-12-14  
**Branch:** `main`

## 1. Summary of Changes
- Introduced [backend/provenance.py](file:///home/prem/Prem%20Projects/ProteonIQ/backend/provenance.py) (`AvailabilityStatus`, `ValidationStatus`, `ScientificResult`) for typed provenance tracking.
- **AlphaFold (`backend/alphafold.py`):** Removed `_generate_fallback_structure` (sinusoidal pLDDT, hardcoded `n_res=350`, default `88.5`). Missing/invalid pLDDT scores now return `None` metrics and `UNAVAILABLE`.
- **UniProt (`backend/uniprot.py`):** Removed `_get_fallback` (repeated TP53 N-terminus sequence). Queries UniProt REST API first and returns `None` on failure.
- **PubMed (`backend/pubmed.py`):** Removed `_get_fallback_citations` (including fabricated title on PMID `34433607`). Distinguishes `LIVE` (`NO_RESULTS` vs articles) from `PROVIDER_UNAVAILABLE` and `INVALID_RESPONSE`.
- **Mutation Engine (`backend/mutation_engine.py`):** Replaced `predicted_ddg` (`kcal/mol`) and clinical pathogenicity labels with an explicitly dimensionless, uncalibrated `physicochemical_change_score`. Added strict input/sequence validation and full-variant hotspot matching.
- **Docking Engine (`backend/docking_engine.py`):** Removed hardcoded `affinity_kcal`, `ki_nm`, `contact_residues`, and `hbonds`. Clarified indirect/pathway targets (Nutlin-3a -> MDM2, Olaparib -> PARP1/2, Nirmatrelvir -> SARS-CoV-2 Mpro). Requires explicit `demonstration_mode=True`.
- **Protein Viewer (`frontend/components/protein_viewer.py`):** Removed synthetic poly-alanine helix fallback and `1TUP` default. Displays an explicit unavailable state when no genuine PDB is available.
- **LLM Client (`backend/llm.py`):** Removed generic biological templates. Distinguishes `LLM_GENERATED`, `DETERMINISTIC_SUMMARY`, and `UNAVAILABLE`.
- **Database Cache (`backend/database.py`):** Added idempotent `validation_status` column (default `UNVERIFIED`) to `protein_cache` to quarantine legacy unverified records while preserving `search_history` and `settings`.

