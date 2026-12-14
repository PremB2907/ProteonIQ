<div align="center">

# 🧬 ProteonIQ

### *Explainable Protein Intelligence & In-Silico Structural Bioinformatics Platform*

[![Python 3.11](https://img.shields.io/badge/Python-3.11-00F2FE?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![AlphaFold DB](https://img.shields.io/badge/AlphaFold-EBI%20API-38BDF8?style=for-the-badge&logo=google&logoColor=white)](https://alphafold.ebi.ac.uk)
[![LLM Engine](https://img.shields.io/badge/LLM-Groq%20%7C%20Gemini-C084FC?style=for-the-badge&logo=openai&logoColor=white)](https://groq.com)

</div>

---

## ⚡ Overview

**ProteonIQ 2.0** is an evidence-grounded neuro-symbolic biomedical research platform integrating curated UniProtKB/ClinVar/PubMed records, formal forward/backward symbolic reasoning, NetworkX evidence graphs, uncertainty-aware abstention, and reproducible frozen benchmarks (see [REPRODUCIBILITY.md](REPRODUCIBILITY.md)).

ProteonIQ preserves a Streamlit workspace with 14 modular views including the **Research Benchmarks** explorer, **AI Reasoning** evidence inspector, **Knowledge Graph**, **Mutation Simulator**, **Live Literature**, and **PDF/CSV/JSON Reports**.

---

## 🔥 Key Features

### 1. 🧬 In-Silico 3D Mutation Impact Simulator
- **Residue Substitution Engine**: Select any wild-type residue and target amino acid mutation (e.g. `TP53 R273H`).
- **Thermodynamic Predictor**: Computes free energy shifts ($\Delta\Delta G$ kcal/mol), hydrophobic deltas, and side-chain steric clash scores.
- **Clinical Hotspot Mapping**: Detects known pathogenic mutation hotspots (e.g. `EGFR T790M`, `BRCA1 C61G`) with real-time risk indicators.
- **3D Mutant Viewer**: Visualizes target residue positions directly on 3Dmol.js WebGL structures.

### 2. 💊 Virtual Drug Docking Sandbox
- **Ligand-Target Interface**: Dock FDA-approved drugs and small molecules (e.g. *Erlotinib*, *Olaparib*, *Nutlin-3a*, *APR-246*) into active site binding pockets.
- **Affinity & Kinetics Engine**: Computes binding free energy ($\Delta G$ kcal/mol), inhibition constants ($K_i$ in nM), hydrogen bond counts, and interacting contact residue maps.
- **SMILES & Active Site Data**: Real-time small-molecule structure visualization and binding pocket metrics.

### 3. 🎙️ Voice-Activated AI Lab Assistant
- **Web Speech API**: Hands-free voice recognition allowing users to speak queries directly into the microphone.
- **Command Engine**: Preset voice commands (*"Summarize TP53"*, *"Explain drug targets"*, *"Mutation hotspots"*).
- **Text-to-Speech (TTS)**: Built-in SpeechSynthesis audio engine for spoken AI explanations.

### 4. 📰 Live PubMed & bioRxiv Literature Stream
- **NCBI Entrez eUtils Integration**: Live querying of 2026 biomedical peer-reviewed papers.
- **LLM Abstract Summarizer**: Single-click paper summarizer deriving core findings, biological significance, and clinical relevance.

### 5. 🥽 AR / 3D Spatial Model Exporter
- **Wavefront `.OBJ` Mesh Generator**: Exports 3D macromolecular structures into `.OBJ` files ready for Apple Vision Pro, Meta Quest, WebAR, and 3D printing.

### 6. 🧠 Symbolic AI Expert System & Reasoning Engine
- **Dual Rule Engines**: 
  - **Forward Chaining**: Data-driven inference deriving clinical manifestations from biological facts.
  - **Backward Chaining**: Goal-driven recursive hypothesis prover verifying target pathological states.
- **Interactive Trace Visualizer**: Step-by-step logical proof flowcharts detailing rule evaluations and conflict resolutions.

### 7. 🌐 Interactive Knowledge Graph
- **NetworkX & PyVis Graph**: Interactive entity-relationship graph linking `Protein → Gene → Function → Disease → Symptoms → Drugs`.

### 8. 🤖 Persona-Driven Explainable AI (Groq & Gemini)
- Dynamic prompt adaptations grounded in real data across 4 personas:
  - 🎓 **Beginner**: Relatable everyday analogies (security guards, lock & key).
  - 📚 **College Student**: Molecular domains and secondary structure kinetics.
  - 🩺 **Medical Student**: Clinical pathophysiology, diagnostic panels, and variant phenotypes.
  - 🔬 **Researcher**: Residue dynamics, pLDDT confidence regions, and drug targetability.

### 9. 📄 Publication-Grade PDF Reports
- Automated **ReportLab PDF Generator** creating downloadable executive summary reports.

---

## 🎨 Design System (`biotx.ai` & `Pixl.bio` Aesthetics)

- **Background**: Deep space obsidian theme (`#060813` to `#0B0F19`).
- **Accent Palette**: Glowing Neon Cyan (`#00F2FE`), Matrix Green (`#34D399`), Electric Violet (`#C084FC`), and Amber Gold (`#FBBF24`).
- **DNA Sequence Strips**: Continuous horizontal ATGC background overlay (`0.50` opacity) with vertical alignment and letter glow.
- **Typography**: Monospace data fonts (`Space Grotesk`, `JetBrains Mono`) paired with modern headings (`Outfit`, `Plus Jakarta Sans`).

---

## 🏗️ System Architecture

```
ProteonIQ/
├── app.py                     # Streamlit application router & main entrypoint
├── requirements.txt           # Project dependencies
├── .gitignore                 # Version control exclusions
│
├── backend/                   # Core Computational Engine & APIs
│   ├── mutation_engine.py     # In-silico 3D mutation predictor (ΔΔG, steric clash)
│   ├── docking_engine.py      # Small-molecule virtual drug docking sandbox
│   ├── spatial_exporter.py    # Wavefront .OBJ 3D spatial mesh exporter for AR/VR
│   ├── llm.py                 # Multi-provider LLM client (Groq LLaMA-3.3 & Gemini)
│   ├── pubmed.py              # NCBI PubMed eUtils live literature API client
│   ├── alphafold.py           # AlphaFold DB API client (3D PDB & pLDDT metrics)
│   ├── uniprot.py             # UniProt REST API client (Sequences & domains)
│   ├── expert_system.py       # Forward & Backward Chaining symbolic rule engine
│   ├── knowledge_graph.py     # NetworkX & PyVis entity graph builder
│   ├── report_generator.py    # ReportLab publication PDF generator
│   ├── database.py            # SQLite local cache manager
│   └── search.py              # Unified multi-database search coordinator
│
├── frontend/                  # Modern UI Layer & Styling System
│   ├── styles.css             # Glassmorphism dark CSS theme & Biotx components
│   ├── theme.py               # Custom CSS & ATGC DNA background injector
│   ├── components/            # Reusable Streamlit widgets
│   │   ├── sidebar.py         # Modern sidebar navigation
│   │   ├── protein_viewer.py  # 3Dmol.js WebGL 3D viewer component
│   │   ├── charts.py          # Plotly confidence distribution & radar charts
│   │   └── disclaimer.py      # Research disclaimer warning banner
│   └── views/                 # 13 Modular Interactive Pages
│       ├── home.py            # Dashboard landing hero & metrics
│       ├── protein_analysis.py# 3D structure, FASTA sequence, & 3D OBJ exporter
│       ├── mutation_simulator.py# 3D In-silico mutation predictor
│       ├── drug_docking.py    # Virtual drug docking sandbox
│       ├── voice_assistant.py # Web Speech API voice AI lab assistant
│       ├── live_literature.py # Live PubMed feed & LLM paper summarizer
│       ├── disease_insights.py# Disease mechanisms & diagnostic panels
│       ├── ai_reasoning.py    # Symbolic rule inference trace visualizer
│       ├── graph_view.py      # Fullscreen interactive Knowledge Graph
│       ├── comparison.py      # Side-by-side protein comparison viewer
│       ├── llm_assistant.py   # Multi-persona AI Q&A assistant
│       ├── reports.py         # PDF Report generator portal
│       └── settings.py        # System configuration & cache controls
│
└── knowledge_base/            # Declarative Ontologies
    ├── rules.json             # IF-THEN clinical inference rules
    ├── facts.json             # Protein-disease biological facts
    └── graph_schema.json      # Node and edge entity relationship taxonomy
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure **Python 3.10+** and **Git** are installed.

### 2. Clone Repository & Install Dependencies
```bash
git clone https://github.com/PremB2907/ProteonIQ.git
cd ProteonIQ
pip install -r requirements.txt
```

### 3. Environment Setup (Optional)
Set API keys for LLM reasoning engines (Groq or Gemini):

```bash
# Windows PowerShell
$env:GROQ_API_KEY="your_groq_api_key"
$env:GEMINI_API_KEY="your_gemini_api_key"

# Linux / macOS
export GROQ_API_KEY="your_groq_api_key"
export GEMINI_API_KEY="your_gemini_api_key"
```
*(Note: ProteonIQ includes built-in offline deterministic fallbacks if no API keys are provided).*

### 4. Launch Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🛡️ Research Scope, Limitations & Publication Status

> **DISCLAIMER**: ProteonIQ 2.0 is a biomedical research framework. It is **NOT** intended for clinical disease diagnosis, variant pathogenicity classification, or treatment planning.

- **Evaluated Scope:** Deterministic symbolic reasoning (`Track A n=200`, `Track B n=64`, `Track C n=40`); ClinVar missense baseline (`n=34`, Grantham `0.7688` > ProteonIQ `0.6759`, non-significant); exploratory literature (`n=5`); exploratory grounding (`n=20`, `response_required_token_failure_rate` `80%→60%`, Holm $p \ge 0.375$); exploratory A0–A7 ablation (`4/20` complete cases, `sentence_level_proxy_unsupported_pct`). Human evaluation is `NOT_EVALUATED`.
- **Offline Reproduction:** Run `PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py` (see [REPRODUCIBILITY.md](REPRODUCIBILITY.md)).
- **Repository Publication Status:** `PENDING_REPOSITORY_PUBLICATION` (Phase 03–19 `research/` and `knowledge_base/` artifacts exist locally; `origin/main` is at `da335c2`).

---

## 📄 License

`NO_LICENSE_FILE` — No open-source software license has been selected yet (`LICENSE` file pending author decision). Third-party biomedical data (UniProtKB, ClinVar, AlphaFold DB, RCSB PDB, PubMed) remain subject to their respective source terms.

<div align="center">
  <b>Built for Modern Bioinformatics & Structural Biology Research 🧬</b>
</div>
