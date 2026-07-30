# ProteonIQ 🧬⚡
> **"From Protein Structure to Explainable Clinical Insights."**

ProteonIQ is an educational, AI-powered protein intelligence platform engineered to bridge the gap between atomic-level AlphaFold 3D structures, UniProt biological annotations, symbolic rule-based expert systems, and explainable AI for students, medical learners, and bioinformatics researchers.

---

## 🎯 Academic & AI Concepts Demonstrated

ProteonIQ is designed as an **IEEE-quality academic project** demonstrating core Artificial Intelligence and Bioinformatics paradigms:

1. **Search**: Multi-domain unified search across UniProt KB, AlphaFold DB, and NCBI PubMed APIs with fuzzy symbol matching and SQLite caching.
2. **Knowledge Representation**: Structured JSON rule ontologies and NetworkX entity-relationship graphs modeling `Protein → Gene → Function → Disease → Symptoms → Diagnostic Tests → References`.
3. **Symbolic Expert System**:
   - **Fact Base**: Dynamic working memory managing biological attributes.
   - **Rule Base**: Declarative JSON rule definitions.
   - **Forward Chaining**: Data-driven inference deriving clinical states from initial facts.
   - **Backward Chaining**: Goal-driven recursive hypothesis prover verifying target clinical conditions.
   - **Conflict Resolution**: Prioritizes rules by condition specificity and evidence level.
   - **Explanation Engine**: Reconstructs human-readable logical trace flowcharts.
4. **Explainable AI & Large Language Models**: Integration with **Google Gemini 2.5 Flash** for non-hallucinating, context-grounded explanations across 4 educational personas:
   - 🎓 *Beginner* (Everyday analogies)
   - 🏫 *College Student* (Biochemistry level)
   - 🩺 *Medical Student* (Clinical pathophysiology)
   - 🔬 *Researcher* (Structural domain kinetics)
5. **3D Macromolecular Visualization**: Interactive WebGL rendering of AlphaFold PDB structure models via `3Dmol.js`.
6. **Publication-Grade PDF Reporting**: Automated ReportLab PDF generator compiling protein profiles, pLDDT metrics, inference traces, and PubMed citations.

---

## ⚠️ Educational Scope & Non-Diagnostic Disclaimer

> **IMPORTANT DISCLAIMER**: ProteonIQ is an educational research reference platform. It is **NOT** a clinical disease prediction or patient diagnostic system. It must never be used to diagnose patients. All generated insights, test suggestions, and prognosis details serve purely academic and instructional purposes.

---

## 🏗️ Technical Architecture

```
ProteonIQ/
├── app.py                     # Main Streamlit application entrypoint & router
├── requirements.txt           # Python dependencies
├── backend/                   # Pure Python computational logic & API integrations
│   ├── alphafold.py           # AlphaFold DB API client (3D PDB & pLDDT confidence scores)
│   ├── uniprot.py             # UniProt REST API client (Sequence, location, biological function)
│   ├── pubmed.py              # NCBI PubMed eUtils literature citation engine
│   ├── expert_system.py       # FactBase, RuleBase, Forward & Backward Chaining engine
│   ├── knowledge_graph.py     # NetworkX Knowledge Representation graph builder
│   ├── llm.py                 # Google Gemini API client with multi-persona prompts
│   ├── report_generator.py    # ReportLab publication-grade PDF report engine
│   ├── database.py            # SQLite database manager for local caching & history
│   └── search.py              # Unified search coordinator
├── knowledge_base/            # Declarative ontologies & clinical rules
│   ├── rules.json             # IF-THEN expert system rules
│   ├── facts.json             # Pre-seeded protein knowledge base
│   └── graph_schema.json      # Node and edge entity taxonomy
├── frontend/                  # Modern UI layer & custom styling
│   ├── styles.css             # Glassmorphic Dark Mode custom Streamlit CSS system
│   ├── theme.py               # CSS injection & styling helper
│   ├── components/            # Reusable UI widgets
│   │   ├── sidebar.py         # Modern sidebar navigation
│   │   ├── protein_viewer.py  # 3Dmol.js HTML interactive 3D protein viewer
│   │   ├── charts.py          # Plotly confidence distribution & radar charts
│   │   └── disclaimer.py      # Educational disclaimer warning banner
│   └── views/                 # Modular page views (9 full pages)
│       ├── home.py            # Landing hero, statistics, quick protein cards
│       ├── protein_analysis.py# 3D structure, UniProt sequence, subcellular location
│       ├── disease_insights.py# Disease mechanisms, symptoms, diagnostic tests, PubMed
│       ├── ai_reasoning.py    # Visual forward & backward chaining inference trace
│       ├── graph_view.py      # Fullscreen interactive Knowledge Graph viewer
│       ├── comparison.py      # Side-by-side Protein A vs Protein B comparison
│       ├── llm_assistant.py   # Gemini Explainable AI persona assistant & paper summarizer
│       ├── reports.py         # PDF Report generator UI & download portal
│       └── settings.py        # System configuration, API keys, cache manager
└── reports/                   # Generated PDF report artifacts
```

---

## 🛠️ Technology Stack

- **Frontend**: Streamlit, Custom Glassmorphic Dark CSS (`styles.css`), 3Dmol.js, Plotly.js.
- **Backend**: Python 3.10+, SQLite ORM, NetworkX, PyVis.
- **Symbolic AI**: Custom Rule-Based Inference Engine (Forward & Backward Chaining).
- **Generative AI**: Google Gemini API (`google-genai` SDK).
- **APIs**: AlphaFold DB API (EBI), UniProt REST API, NCBI PubMed Entrez eUtils API.
- **PDF Engine**: ReportLab.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure Python 3.10+ is installed on your system.

### 2. Clone & Install Dependencies
```bash
cd ProteonIQ
pip install -r requirements.txt
```

### 3. Configure Gemini API Key (Optional)
Optionally set your Gemini API key in your environment:
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"

# Linux / macOS
export GEMINI_API_KEY="your_api_key_here"
```
*(Note: ProteonIQ includes built-in offline fallbacks if no API key is specified).*

### 4. Launch Streamlit Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🎓 Course Outcome & IEEE Mapping

| AI Course Outcome | Implementation in ProteonIQ |
| :--- | :--- |
| **Search Strategies** | Unified fuzzy search across UniProt, AlphaFold, and PubMed APIs with local SQLite caching. |
| **Knowledge Representation** | NetworkX entity graph taxonomy (`Protein → Gene → Function → Disease → Symptoms → Tests → References`). |
| **Symbolic Reasoning** | Forward Chaining (data-driven) and Backward Chaining (goal-driven) expert rule engines. |
| **Explainable AI** | Step-by-step inference trace flowcharts and multi-persona Gemini explanation prompts. |
| **Macromolecular Visualization** | Real-time WebGL 3D structure rendering via 3Dmol.js with per-residue pLDDT metrics. |

---

## 🔮 Future Scope

- Integration with PyMOL / ChimeraX scripts for complex binding pocket docked ligand analysis.
- Multi-state ensemble structure predictions via ESMFold API.
- Graph Neural Network (GNN) embeddings for automated protein-disease association scoring.
