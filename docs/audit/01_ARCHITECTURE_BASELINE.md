# ProteonIQ 2.0 — Current Architecture Baseline

## 1. High-Level Architecture

ProteonIQ is a single-process **Streamlit** web application (`app.py`) organized into:
- **Presentation Layer (`frontend/`):** 13 Streamlit views (`frontend/views/*.py`), 4 reusable components (`frontend/components/*.py`), and a dark glassmorphic CSS theme (`frontend/theme.py`, `frontend/styles.css`).
- **Domain & Integration Layer (`backend/`):** 13 modules handling external APIs (`uniprot.py`, `alphafold.py`, `pubmed.py`, `llm.py`), local computation (`mutation_engine.py`, `docking_engine.py`, `expert_system.py`, `knowledge_graph.py`, `reasoning.py`), orchestration (`search.py`), persistence (`database.py`), and exports (`report_generator.py`, `spatial_exporter.py`).
- **Knowledge & Data Layer (`knowledge_base/`, `data/`):** Static JSON files (`facts.json`, `rules.json`, `graph_schema.json`) and a local SQLite database (`data/proteoniq.db`).

## 2. Data Flow Diagram

```mermaid
flowchart TD
    User["User (Browser)"] --> App["app.py (Streamlit Router)"]
    App --> Views["frontend/views/* (13 Pages)"]
    Views --> SC["backend/search.py (SearchCoordinator)"]
    SC --> DB["backend/database.py (data/proteoniq.db)"]
    SC --> UP["backend/uniprot.py (UniProt REST API)"]
    SC --> AF["backend/alphafold.py (AlphaFold DB API)"]
    SC --> PM["backend/pubmed.py (NCBI PubMed eUtils)"]
    UP -.->|Fallback| Facts["knowledge_base/facts.json"]
    Views --> Mut["backend/mutation_engine.py (Heuristic ΔΔG)"]
    Views --> Dock["backend/docking_engine.py (Static Dict)"]
    Views --> ES["backend/expert_system.py (Forward/Backward Chaining)"]
    ES --> Rules["knowledge_base/rules.json"]
    Views --> LLM["backend/llm.py (Groq API)"]
    Views --> Viewer["frontend/components/protein_viewer.py (3Dmol.js)"]
```

