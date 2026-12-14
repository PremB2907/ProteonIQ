<div align="center">

<img src="docs/assets/readme/proteoniq_banner.svg" alt="ProteonIQ 2.0 — Evidence-Aware Neuro-Symbolic Protein Intelligence" width="100%"/>

<h3>ProteonIQ: An Evidence-Aware Neuro-Symbolic Framework for Explainable Protein Intelligence and Grounded Biomedical Reasoning</h3>

<p>
  <img src="https://img.shields.io/badge/Python-3.11-0B1120?style=flat-square&logo=python&logoColor=22D3EE" alt="Python 3.11"/>
  <img src="https://img.shields.io/badge/Streamlit-1.32%2B-0B1120?style=flat-square&logo=streamlit&logoColor=22D3EE" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/Architecture-Neuro--Symbolic-0F172A?style=flat-square" alt="Neuro-Symbolic Architecture"/>
  <img src="https://img.shields.io/badge/Local%20Tests-73%20passed%20locally-14B8A6?style=flat-square" alt="73 tests passed locally"/>
  <img src="https://img.shields.io/badge/Frozen%20Artifacts-153%20verified-0284C7?style=flat-square" alt="153 verified artifacts"/>
  <img src="https://img.shields.io/badge/License-NO__LICENSE__FILE-64748B?style=flat-square" alt="No software license file selected"/>
  <img src="https://img.shields.io/badge/Status-Ready%20for%20Author%20Review-F59E0B?style=flat-square" alt="Ready for Author Review"/>
</p>

<p>
  <a href="#research-overview">Overview</a> •
  <a href="#system-architecture">Architecture</a> •
  <a href="#scientific-evaluation">Evaluation</a> •
  <a href="#installation-and-quick-start">Installation</a> •
  <a href="#testing-and-reproducibility">Reproducibility</a> •
  <a href="#manuscript-and-publication-package">Manuscript Package</a> •
  <a href="#scientific-limitations">Limitations</a>
</p>

</div>

> [!IMPORTANT]
> **Research Disclaimer:** ProteonIQ 2.0 is a research-oriented computational framework. It is **not** a clinically validated diagnostic, variant pathogenicity prediction, therapeutic, or medical decision-support system. All outputs require independent scientific and clinical verification.

---

## Table of Contents

- [Research Overview](#research-overview)
- [Motivation and Research Question](#motivation-and-research-question)
- [Research Contributions](#research-contributions)
- [System Architecture](#system-architecture)
- [End-to-End Scientific Workflow](#end-to-end-scientific-workflow)
- [Technology Stack](#technology-stack)
- [Biomedical Data Sources](#biomedical-data-sources)
- [Core Intelligence Modules](#core-intelligence-modules)
- [Research Workspace](#research-workspace)
- [Feature Capability Matrix](#feature-capability-matrix)
- [Scientific Evaluation](#scientific-evaluation)
- [Scientific Figures](#scientific-figures)
- [Installation and Quick Start](#installation-and-quick-start)
- [Environment Configuration and Offline Operation](#environment-configuration-and-offline-operation)
- [Testing and Reproducibility](#testing-and-reproducibility)
- [Research Artifact Navigation](#research-artifact-navigation)
- [Manuscript and Publication Package](#manuscript-and-publication-package)
- [Repository Structure](#repository-structure)
- [Software Security and Scientific Integrity](#software-security-and-scientific-integrity)
- [Scientific Limitations](#scientific-limitations)
- [Data Availability, License, and Citation](#data-availability-license-and-citation)
- [Contributing, Future Research, and Project Status](#contributing-future-research-and-project-status)
- [References and Acknowledgments](#references-and-acknowledgments)

---

## Research Overview

**ProteonIQ 2.0** is an evidence-aware neuro-symbolic biomedical AI research framework integrating scientific data provenance, deterministic symbolic reasoning, biomedical knowledge graphs, structural geometry metrics, sequence-aware variant analysis, literature retrieval, and grounded language model generation.

Biomedical protein analysis requires synthesizing heterogeneous records across sequences, 3D structures, clinical variants, and peer-reviewed abstracts. Standalone large language models (LLMs) lack explicit provenance, frequently omit uncertainty, and may generate unsupported statements when evidence is incomplete or conflicting. ProteonIQ 2.0 separates data retrieval (`LIVE`, `CACHED`, `UNAVAILABLE`, `DEMO`), scientific validation (`VERIFIED`, `UNVERIFIED`, `INVALID`), open-world symbolic inference, and bounded language generation with explicit scientific abstention.

---

## Motivation and Research Question

Heterogeneous biomedical repositories differ in curation depth, isoform alignment, and clinical evidence levels. Without explicit provenance and conflict detection, automated pipelines risk conflating transport success (e.g., HTTP 200) with biological validity, or substituting heuristic scores for clinical truth.

**Central Research Question:**

> *Can evidence-aware symbolic reasoning, biomedical knowledge graphs, and grounded language models improve factual reliability, explainability, and hypothesis evaluation in protein intelligence systems compared with standalone language models?*

ProteonIQ 2.0 treats this as an **empirically investigated research question**, not an established conclusion. As detailed in [Scientific Evaluation](#scientific-evaluation), current exploratory LLM grounding and ablation pilots do not conclusively establish superiority over standalone or template baselines.

---

## Research Contributions

1. **Provenance-Aware Biomedical Data Acquisition** (`backend/http_client.py`, `backend/provenance.py`, `backend/providers/`): Separates availability status from validation state with SQLite cache quarantine.
2. **Formal Symbolic Reasoning with Open-World Semantics** (`backend/symbolic_reasoning/`): Deterministic forward and backward chaining with predicate indexing, cycle termination, and explicit inference traces.
3. **Categorical Evidence Evaluation and Uncertainty** (`backend/evidence/`): Dependency grouping, context-aware conflict detection, and explicit scientific abstention without fabricated probability scores.
4. **Biomedical Knowledge Graph Construction** (`backend/graph/`): Deterministic NetworkX `MultiDiGraph` linking proteins, genes, variants, evidence records, and rules.
5. **Evidence-Grounded Lexical Retrieval and Gateway** (`backend/rag/`): Entity-token-preserving lexical retriever, citation registry, and bounded LLM gateway.
6. **Protein Structural Intelligence** (`backend/structure/`): Chain-aware coordinate parsing, radius of gyration, C-alpha contacts, Kabsch RMSD, and pLDDT/PAE validation.
7. **Sequence-Aware Variant Analysis** (`backend/variants/`): Canonical UniProt sequence-consistency verification alongside Grantham (1974), subset BLOSUM62, and dimensionless heuristic baselines.
8. **Biomedical Literature Intelligence** (`backend/literature/`): PubMed metadata normalization, deduplication, retraction-flag checks, and citation verification.
9. **Controlled Grounding and Ablation Evaluation** (`research/grounding_benchmark/`, `research/ablation_benchmark/`): Paired G0–G2 and A0–A7 exploratory protocols with raw response preservation.
10. **Frozen-Data Statistical Reproducibility** (`scripts/verify_research_artifacts.py`, `scripts/reproduce_research.py`): SHA-256 verification and zero-API-call metric recalculation.
11. **Interactive Scientific Research Workspace** (`app.py`, `frontend/`): 14-view Streamlit interface exposing canonical services, provenance badges, and sanitized CSV/JSON/PDF exports.
12. **Publication-Oriented Artifact Package** (`research/manuscript/`, `research/publication/`): Reproducible tables, vector figures, claim-to-evidence register, and readiness audits.

---

## System Architecture

The diagram below distinguishes canonical production components (solid), benchmark/evaluation pipelines (dashed), and optional external LLM providers.

```mermaid
flowchart TB
    Sources["Biomedical Sources<br/>(UniProtKB, AlphaFold DB, RCSB PDB, ClinVar, PubMed)"]
    HTTP["Provider & SafeHTTPClient Layer<br/>(Allowlist, Timeouts, SQLite Cache Quarantine)"]
    Prov["Validation & Provenance Contract<br/>(LIVE/CACHED/UNAVAILABLE/DEMO × VERIFIED/UNVERIFIED/INVALID)"]
    KB["Canonical Knowledge Base<br/>(16 Proteins, 16 Genes, 160 Variants, 16 Evidence, 3 Rules)"]
    Evid["Evidence & Uncertainty Engine<br/>(Open-World Policy, Conflicts, Abstention)"]
    Sym["Symbolic Reasoning Engine<br/>(Forward & Backward Chaining + Traces)"]
    KG["Biomedical Knowledge Graph<br/>(NetworkX MultiDiGraph: 211 Nodes / 176 Edges)"]
    RAG["Lexical RAG Pipeline<br/>(176 Docs, Citation Validator)"]
    LLM["Optional Model Gateway<br/>(Groq API / Offline Deterministic Fallback)"]
    UI["Streamlit Research Workspace (14 Views)<br/>(app.py, Evidence Inspector, Research Benchmarks, Sanitized Exports)"]
    Bench["Frozen Benchmarks & Reproducibility<br/>(153 Verified Artifacts, Hash 022c24a784a0cc59)"]

    Sources --> HTTP --> Prov --> KB
    KB --> Evid --> Sym
    KB --> KG
    Sym --> RAG
    KG --> RAG
    RAG -.->|Optional| LLM
    Sym --> UI
    KG --> UI
    RAG --> UI
    KB -.->|Frozen Snapshots| Bench
    Bench -.->|Read-Only| UI
```

---

## End-to-End Scientific Workflow

```mermaid
flowchart LR
    Q["Scientific Query"] --> E["Entity Identification<br/>(UniProt / HGNC)"]
    E -->|Invalid ID| AB1["Abstain: INVALID_ENTITY"]
    E --> R["Source / KB Retrieval"]
    R -->|Provider Error / Offline| AB2["Mark UNAVAILABLE / CACHED"]
    R --> V["Data Validation & Sequence Check"]
    V -->|Mismatch| AB3["Mark INVALID / UNVERIFIED"]
    V --> F["Fact & Evidence Construction"]
    F --> S["Symbolic Reasoning + KG Context"]
    S -->|Missing Antecedents| AB4["Abstain: INSUFFICIENT_EVIDENCE"]
    S -->|Opposing Assertions| AB5["Abstain: CONFLICTING_EVIDENCE"]
    S -->|Supported| G["Grounded Response / Deterministic Summary"]
    G --> C["Citation & Provenance Verification"]
    C --> OUT["Scientific Output + Trace + Limitations"]
```

---

## Technology Stack

Only dependencies actually present in [`requirements.txt`](requirements.txt) and [`requirements-dev.txt`](requirements-dev.txt) are listed below.

| Category | Technology | Scope / Notes |
| --- | --- | --- |
| Language | Python `3.11` | Verified in `.venv` (`3.11.18`) |
| Application Framework | `streamlit>=1.32.0` | 14-view interactive research workspace |
| Data & Numerics | `pandas>=2.2.0`, `pydantic>=2.6.0` | Tabular processing & typed domain models |
| Graph Infrastructure | `networkx>=3.2.1`, `pyvis>=0.3.2` | MultiDiGraph knowledge graph & visualization |
| HTTP & Providers | `requests>=2.31.0` | Shared `SafeHTTPClient` with timeouts & retries |
| Visualization & Reports | `plotly>=5.18.0`, `reportlab>=4.1.0` | Interactive plots & PDF report generation |
| Optional LLM Clients | `google-genai>=0.1.1`, Groq REST (`requests`) | Optional; `0` calls in offline/repro mode |
| Testing | `pytest>=8.0.0` (`requirements-dev.txt`) | Unit, integration, AppTest, & consistency suites |

---

## Biomedical Data Sources

| Source | Scientific Purpose | Identifier Format | Provenance & Redistribution Notes |
| --- | --- | --- | --- |
| [UniProtKB](https://www.uniprot.org/) | Canonical protein sequences & annotations | UniProt Accession (e.g., `P04637`) | CC BY 4.0; attribution required |
| [AlphaFold DB](https://alphafold.ebi.ac.uk/) | Predicted 3D coordinates & pLDDT/PAE | `AF-<ACC>-F1` | CC BY 4.0; no raw PDB/CIF bundled in repo |
| [RCSB PDB](https://www.rcsb.org/) | Experimental macromolecular metadata | 4-char PDB ID (e.g., `1TUP`) | Metadata queries only; no raw PDB bundled |
| [NCBI ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) | Variant clinical assertions | ClinVar Variation ID | Public domain / NCBI usage policy; not diagnostic |
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) | Biomedical publication metadata & abstracts | PMID | NCBI E-utilities terms; abstracts subject to publisher copyright |

---

## Core Intelligence Modules

- **Canonical Knowledge Base (`knowledge_base/`):** Version `2.0.0-alpha` containing **16** UniProtKB proteins, **16** HGNC genes, **160** ClinVar variants, **16** evidence records, and **3** canonical biomedical rules (`KB-R001`–`KB-R003`). Synthetic scaling rules (`10`–`250`) are strictly isolated to performance benchmarks.
- **Data Provenance (`backend/provenance.py`):** Distinguishes availability (`LIVE`, `CACHED`, `UNAVAILABLE`, `DEMO`) from validation (`VERIFIED`, `UNVERIFIED`, `INVALID`). Live HTTP retrieval never implies independent biological truth.
- **Symbolic Reasoning (`backend/symbolic_reasoning/`):** Triple-based facts, structured rules (`==`, `!=`, `in`, `contains`, `>`, `<`, `>=`, `<=`), predicate indexing, cycle-safe forward/backward chaining, and open-world conclusion states (`SUPPORTED`, `CONTRADICTED`, `CONFLICTING_EVIDENCE`, `INSUFFICIENT_EVIDENCE`).
- **Evidence & Uncertainty (`backend/evidence/`):** Dependency-grouped evaluation and categorical uncertainty dispositions triggering abstention rather than arbitrary weighted clinical scores.
- **Knowledge Graph (`backend/graph/`):** Deterministic NetworkX `MultiDiGraph` with **211** nodes and **176** edges. Note: standalone evidence and rule nodes without direct entity links remain isolated in the current snapshot.
- **Retrieval-Augmented Generation (`backend/rag/`):** Indexes **176** normalized documents using a domain-token-preserving `LexicalRetriever` (semantic/hybrid embedding retrieval is not implemented). Citation presence does not establish semantic entailment.
- **Structural Intelligence (`backend/structure/`):** Chain- and insertion-code-aware geometry (`centroid`, unweighted $R_g$, C-alpha contacts, Kabsch RMSD, pLDDT/PAE validation). pLDDT reflects local structural confidence, not biological function or pathogenicity.
- **Variant Intelligence (`backend/variants/`):** Sequence-consistency verification against canonical UniProtKB sequences plus Grantham (1974), subset BLOSUM62 (diagonal + 8 symmetric pairs, defaulting others to `-1`), and a dimensionless ProteonIQ heuristic (not $\Delta\Delta G$ kcal/mol and not a calibrated pathogenicity probability).
- **Literature Intelligence (`backend/literature/`):** PubMed metadata normalization, deduplication, retraction-flag checks, and citation verification (abstracts only; full-text publications are not retrieved).
- **Model Gateway (`backend/rag/model_gateway.py`, `backend/llm.py`):** Optional Groq (`openai/gpt-oss-120b` evaluated in pilots) and Gemini configuration with offline deterministic fallbacks.

---

## Research Workspace

Defined in [`app.py`](app.py) and [`frontend/components/sidebar.py`](frontend/components/sidebar.py) (**14** views):

| View | Purpose | Scientific Boundary |
| --- | --- | --- |
| `Home` | Live KB/KG/RAG counts & readiness matrix | Distinguishes verified vs exploratory/unverified |
| `Research Benchmarks` | Read-only frozen benchmark explorer (7 tabs) | Zero live LLM calls; displays corrected metrics |
| `Protein Analysis` | UniProt/AlphaFold/RCSB profile & 3Dmol.js | Marks missing structures `UNAVAILABLE` (no fake helix) |
| `Mutation Simulator` | Sequence-consistency check & physicochemical scores | Dimensionless heuristic; not clinical pathogenicity |
| `AI Reasoning` | Forward/backward chaining & Evidence Inspector | Open-world abstention on missing/conflicting facts |
| `Knowledge Graph` | Interactive NetworkX/PyVis neighbourhood explorer | Reflects current 211-node / 176-edge snapshot |
| `Live Literature` | PubMed metadata search & retraction-flag display | Abstracts/metadata only; not full-text review |
| `LLM Assistant` | Grounded RAG QA with A3 deterministic mode | Requires optional API key for live LLM generation |
| `Protein Comparison` | Side-by-side sequence & structural metadata | Descriptive comparison only |
| `Disease Insights` | Curated gene-disease context | Not for clinical diagnosis |
| `Drug Docking` | Educational ligand-target demonstration mode | Explicitly labeled `DEMO` / `UNAVAILABLE`; not experimental docking |
| `Voice Assistant` | Browser speech interface wrapper | Optional UI utility; no independent evaluation |
| `Reports` | PDF, sanitized CSV, & provenance JSON exports | Neutralizes CSV formula injection (`=`, `+`, `-`, `@`) |
| `Settings` | Offline mode & diagnostic status | Credential-safe configuration view |

---

## Feature Capability Matrix

| Capability | Implementation Status | Evaluation Status | Scientific Limitation |
| --- | --- | --- | --- |
| Biomedical Retrieval & Provenance | `IMPLEMENTED` | `EVALUATED` | Live API availability depends on external hosts |
| Symbolic Reasoning (Forward/Backward) | `IMPLEMENTED` | `EVALUATED` | 3 canonical rules; Track B overlaps 16-protein KB |
| Evidence Evaluation & Abstention | `IMPLEMENTED` | `EVALUATED` | Categorical dispositions; no calibrated probabilities |
| Knowledge Graph (`MultiDiGraph`) | `IMPLEMENTED` | `PARTIALLY_EVALUATED` | 211 nodes / 176 edges; some evidence/rule nodes isolated |
| Lexical Retrieval (`LexicalRetriever`) | `IMPLEMENTED` | `EXPLORATORY` | 5 developer-annotated queries; 49 PubMed records |
| Semantic / Hybrid Retrieval | `NOT_IMPLEMENTED` | `NOT_EVALUATED` | Planned future work |
| Protein Structure Geometry | `IMPLEMENTED` | `PARTIALLY_EVALUATED` | TP53 descriptive case study; raw PDB not cached |
| Variant Mapping & Scoring | `IMPLEMENTED` | `EVALUATED` | `n=34` ClinVar missense; Grantham > ProteonIQ heuristic |
| Grounded LLM Generation (`G0`–`G2`) | `IMPLEMENTED` | `EXPLORATORY` | Single model; `n=20`; Holm $p \ge 0.375$ (non-significant) |
| Component Ablation (`A0`–`A7`) | `IMPLEMENTED` | `EXPLORATORY` | Only 4/20 complete cases due to API rate limits |
| Offline Reproduction & Sanitized Exports | `IMPLEMENTED` | `EVALUATED` | Clean fresh-machine install not independently verified |
| Human Usability / Learning Study | `NOT_IMPLEMENTED` | `NOT_EVALUATED` | No participant or expert study conducted |
| Clinical Diagnostic Validation | `NOT_IMPLEMENTED` | `NOT_EVALUATED` | Explicitly out of scope; not a medical device |

---

## Scientific Evaluation

All metrics below are derived from frozen artifacts under `research/` with **zero** new external LLM calls.

<details>
<summary><strong>1. Dataset Characteristics & Variant Mapping (N = 160 ClinVar Variants)</strong></summary>

- **Knowledge Base (`2.0.0-alpha`):** `16` UniProtKB proteins, `16` HGNC genes, `160` ClinVar variants, `16` evidence records, `3` canonical rules, `211` KG nodes, `176` KG edges, `176` RAG documents, `49` PubMed publications ([`table_01_dataset_characteristics.csv`](research/manuscript/tables/table_01_dataset_characteristics.csv)).
- **Variant Mapping (`N = 160`):** `60` missense (`37.50%`), `5` nonsense (`3.12%`), `2` other (`1.25%`), `93` non-missense/unknown (`58.12%`). Sequence-consistency checks succeeded for `58` variants: **overall coverage `58 / 160 = 36.25%`**, **missense mapping success `58 / 60 = 96.67%`**, with `2` reference mismatches, `7` unsupported consequences, and `93` insufficient metadata ([`table_02_variant_mapping.csv`](research/manuscript/tables/table_02_variant_mapping.csv)). Sequence consistency is not authoritative transcript/isoform mapping.

</details>

<details>
<summary><strong>2. Formal Reasoning & Computational Scaling</strong></summary>

- **Track A (Synthetic Formal Logic, `n = 200`):** Accuracy `1.0000`, Macro-F1 `1.0000`, Cohen's $\kappa$ `1.0000`, Trace Validity `1.0000`.
- **Track B (KB Biomedical Cases, `n = 64`):** Accuracy `1.0000`, Macro-F1 `1.0000`, Rule Precision/Recall/F1 `1.0000` (post-fix verification; overlaps the 16-protein, 3-rule development KB).
- **Track C (Perturbation Robustness, `n = 40`):** Consistency `1.0000` ([`table_03_reasoning_evaluation.csv`](research/manuscript/tables/table_03_reasoning_evaluation.csv)).
- **Scaling Latency (Synthetic Rules):** Baseline vs optimized (`50` rules: `49.51` ms vs `43.40` ms; `100` rules: `356.16` ms vs `306.81` ms; `250` rules: `5149.23` ms vs `4442.26` ms) via predicate indexing and dirty-predicate agenda updates ([`table_11_performance_results.csv`](research/manuscript/tables/table_11_performance_results.csv)).

</details>

<details>
<summary><strong>3. Mutation Classification Benchmark (n = 34 ClinVar Missense, 8 Proteins)</strong></summary>

| Method | AUROC (95% CI) | Average Precision |
| --- | --- | --- |
| **Grantham Distance** | **0.7688** (`[0.5768, 0.9341]`) | **0.8848** |
| **ProteonIQ Heuristic** | **0.6759** (`[0.4916, 0.8580]`) | **0.8258** |
| **Negative BLOSUM62** | **0.5613** (`[0.4545, 0.6790]`) | **0.6840** |

- Dataset: `23` pathogenic/likely pathogenic, `11` benign/likely benign across `8` protein clusters.
- **Grouped Protein-Cluster Bootstrap (`996` resamples):** Grantham minus ProteonIQ $= +0.0929$ (`95% CI [−0.1111, +0.2934]`). The interval includes zero; statistical superiority is **not** established, and classical Grantham achieved the highest observed AUROC ([`table_04_mutation_benchmark.csv`](research/manuscript/tables/table_04_mutation_benchmark.csv)).

</details>

<details>
<summary><strong>4. Literature Retrieval Pilot (Exploratory, n = 5 Queries)</strong></summary>

- Evaluated over `49` PubMed records with `5` developer-annotated queries using lexical retrieval: `Precision@5 = 0.8000`, `Recall@10 = 0.8178`, `MRR = 1.0000` ([`table_05_literature_retrieval.csv`](research/manuscript/tables/table_05_literature_retrieval.csv)). Semantic and hybrid retrieval were not evaluated.

</details>

<details>
<summary><strong>5. LLM Grounding Pilot (Exploratory, n = 20 Paired Questions, openai/gpt-oss-120b)</strong></summary>

| Condition | Response-Level Required-Token Failure Rate | Automated Accuracy Proxy (1–5) |
| --- | --- | --- |
| `G0` (Standalone LLM) | **80.0%** | `1.80` |
| `G1` (Retrieved Context) | **65.0%** | `2.40` |
| `G2` (Retrieved Context + Symbolic Trace) | **60.0%** | `2.40` |

- **Metric Definition:** `response_required_token_failure_rate` measures missing required ground-truth tokens under `max_tokens=256` (`1` empty response, `8` reaching `256` tokens) — it is **not** an atomic hallucination rate or biomedical entailment score.
- **Paired Statistics:** Exact McNemar Holm-adjusted $p$-values (`G1 vs G0` $p=0.50$, `G2 vs G1` $p=1.00$, `G2 vs G0` $p=0.375$) are all **non-significant** ([`table_07_grounding_statistics.csv`](research/manuscript/tables/table_07_grounding_statistics.csv)).

</details>

<details>
<summary><strong>6. Exploratory A0–A7 Ablation Pilot (4/20 Complete Matched Cases)</strong></summary>

| Condition | Description | N Observed | Sentence-Level Unsupported-Claim Proxy | Automated Accuracy Proxy (1–5) | Condition-Specific Rule F1 |
| --- | --- | --- | --- | --- | --- |
| `A0` | Full ProteonIQ | `6` | `33.33%` | `2.333` | `NOT_EVALUATED` |
| `A1` | No symbolic reasoning | `6` | `83.33%` | `1.667` | `NOT_APPLICABLE` |
| `A2` | No knowledge graph | `6` | `30.00%` | `2.333` | `NOT_EVALUATED` |
| `A3` | No LLM (deterministic template) | `6` | `0.00%` | `3.667` | `NOT_EVALUATED` |
| `A4` | No persona adaptation | `6` | `50.00%` | `2.000` | `NOT_EVALUATED` |
| `A5` | No inference trace in prompt | `6` | `20.00%` | `2.667` | `NOT_EVALUATED` |
| `A6` | No backward chaining | `5` | `42.86%` | `1.800` | `NOT_EVALUATED` |
| `A7` | Standalone LLM | `4` | `0.00%` | `3.000` | `NOT_APPLICABLE` |

- Out of `160` planned cells (`20` questions × `8` conditions), `61` raw records were collected (`45` `SUCCESS`, `16` `RATE_LIMITED`, `128` attempts), leaving only **4 complete cases (`Q01`–`Q04`)**. The raw `atomic_unsupported_pct` field is reported as `sentence_level_proxy_unsupported_pct`, and inherited Phase 12 Rule F1 (`1.0000`) is excluded as not independently measured per condition ([`table_09_ablation_results.csv`](research/manuscript/tables/table_09_ablation_results.csv)).

</details>

<details>
<summary><strong>7. TP53 Structural Case Study & Human Evaluation Status</strong></summary>

- **TP53 (`P04637`, `AF-P04637-F1`):** Descriptive metadata from Phase 09 records `393` residues, `3060` atoms, unweighted $R_g = 33.601$ Å, `1063` C-alpha contacts ($\le 8.0$ Å), mean pLDDT `75.05`, and median pLDDT `91.62`. Raw PDB/CIF coordinates are not cached locally (`Figure 9: UNAVAILABLE_RAW_COORDINATES`).
- **Human Evaluation:** Accuracy, clarity, learning gain, System Usability Scale (SUS), inter-annotator agreement, and clinical validation are all **`NOT_EVALUATED`** ([`table_13_human_evaluation_status.csv`](research/manuscript/tables/table_13_human_evaluation_status.csv)).

</details>

---

## Scientific Figures

All figures below were generated directly from frozen artifacts in vector `SVG`/`PDF` and 300-DPI `PNG` formats via [`generate_publication_figures.py`](research/manuscript/scripts/generate_publication_figures.py). Figure 9 (`figure_09_structural_case_study`) is omitted because raw coordinates are unavailable (`UNAVAILABLE_RAW_COORDINATES`).

<p align="center">
  <img src="research/manuscript/figures/figure_03_mutation_benchmark.png" alt="ClinVar Missense ROC Comparison (n=34)" width="48%"/>
  <img src="research/manuscript/figures/figure_06_grounding_evaluation.png" alt="Grounding Pilot G0-G2 Response-Level Required-Token Failure Rate" width="48%"/>
</p>

| Figure | Description | Files |
| --- | --- | --- |
| Figure 1 | Implemented Neuro-Symbolic Architecture | [PNG](research/manuscript/figures/figure_01_system_architecture.png) • [SVG](research/manuscript/figures/figure_01_system_architecture.svg) • [PDF](research/manuscript/figures/figure_01_system_architecture.pdf) |
| Figure 2 | Evidence Evaluation & Abstention Workflow | [PNG](research/manuscript/figures/figure_02_evidence_reasoning_workflow.png) • [SVG](research/manuscript/figures/figure_02_evidence_reasoning_workflow.svg) • [PDF](research/manuscript/figures/figure_02_evidence_reasoning_workflow.pdf) |
| Figure 3 | ClinVar Missense ROC Benchmark (`n=34`) | [PNG](research/manuscript/figures/figure_03_mutation_benchmark.png) • [SVG](research/manuscript/figures/figure_03_mutation_benchmark.svg) • [PDF](research/manuscript/figures/figure_03_mutation_benchmark.pdf) |
| Figure 4 | Variant Mapping Coverage (`N=160`) | [PNG](research/manuscript/figures/figure_04_variant_mapping.png) • [SVG](research/manuscript/figures/figure_04_variant_mapping.svg) • [PDF](research/manuscript/figures/figure_04_variant_mapping.pdf) |
| Figure 5 | Canonical Reasoning Scaling (`10..250` rules) | [PNG](research/manuscript/figures/figure_05_reasoning_scaling.png) • [SVG](research/manuscript/figures/figure_05_reasoning_scaling.svg) • [PDF](research/manuscript/figures/figure_05_reasoning_scaling.pdf) |
| Figure 6 | Grounding Pilot (`G0`–`G2`, `n=20`) | [PNG](research/manuscript/figures/figure_06_grounding_evaluation.png) • [SVG](research/manuscript/figures/figure_06_grounding_evaluation.svg) • [PDF](research/manuscript/figures/figure_06_grounding_evaluation.pdf) |
| Figure 7 | Ablation Missingness Heatmap (`Q01`–`Q20`) | [PNG](research/manuscript/figures/figure_07_ablation_missingness.png) • [SVG](research/manuscript/figures/figure_07_ablation_missingness.svg) • [PDF](research/manuscript/figures/figure_07_ablation_missingness.pdf) |
| Figure 8 | Exploratory A0–A7 Accuracy Proxy | [PNG](research/manuscript/figures/figure_08_ablation_results.png) • [SVG](research/manuscript/figures/figure_08_ablation_results.svg) • [PDF](research/manuscript/figures/figure_08_ablation_results.pdf) |
| Figure 9 | TP53 Structural Case Study | `UNAVAILABLE_RAW_COORDINATES` (not fabricated) |
| Figure 10 | Offline Reproducibility Workflow | [PNG](research/manuscript/figures/figure_10_reproducibility_workflow.png) • [SVG](research/manuscript/figures/figure_10_reproducibility_workflow.svg) • [PDF](research/manuscript/figures/figure_10_reproducibility_workflow.pdf) |

*(Application UI screenshots are omitted as no standalone screenshot artifacts exist in the repository.)*

---

## Installation and Quick Start

**Requirements:** Linux (tested on Ubuntu), Python `3.11`, `git`. *(Fresh clean-machine installation from scratch is `CLEAN_INSTALLATION_NOT_VERIFIED`; verified in `.venv`.)*

```bash
git clone https://github.com/PremB2907/ProteonIQ.git
cd ProteonIQ
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
# Optional development/test dependency:
python -m pip install -r requirements-dev.txt
```

**Launch Existing Workspace:**

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

Default local URL: `http://localhost:8501`.

---

## Environment Configuration and Offline Operation

Variables defined in [`.env.example`](.env.example):

| Variable | Purpose | Required | Default | Security Notes |
| --- | --- | --- | --- | --- |
| `GROQ_API_KEY` | Optional Groq LLM gateway key | No | Unset | Store only in `.env` (git-ignored); never commit |
| `PROTEONIQ_OFFLINE` | Enforces offline mode (`1` = block network) | No | `0` | Prevents external API calls |
| `PROTEONIQ_CONTACT_EMAIL` | Polite contact header for NCBI/EBI APIs | No | `researcher@example.org` | Non-secret metadata |

**Offline Capabilities:** The frozen knowledge base, symbolic reasoning, knowledge graph, lexical retrieval, `A3` deterministic assistant, `Research Benchmarks` explorer, statistical analysis, and frozen-data reproduction run completely offline. Live UniProt/AlphaFold/RCSB/PubMed lookups and live LLM calls require network access and provider availability.

---

## Testing and Reproducibility

```bash
# Local test suite & dependency check
.venv/bin/python -m pytest -v
.venv/bin/python -m pip check

# Frozen-data verification & reproduction (0 external LLM calls)
PYTHONPATH=. .venv/bin/python scripts/verify_research_artifacts.py
PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py
```

- **Latest Local Verification:** **`73 passed, 0 failed`** (`pytest -v`), `pip check` clean, **`153` verified research artifacts** (`0` errors), deterministic reproduction hash **`022c24a784a0cc59`**.
- **Makefile Targets:** `test`, `verify-artifacts`, `reproduce`, `run` (see [`Makefile`](Makefile)).
- **Scope Note:** Offline reproduction verifies frozen metrics, tables, and figures deterministically; it does **not** regenerate non-deterministic external LLM responses or reacquire external datasets. See [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

---

## Research Artifact Navigation

| Directory | Purpose & Contents |
| --- | --- |
| [`research/mutation_benchmark/`](research/mutation_benchmark/) | ClinVar variant mapping audit (`N=160`) & missense benchmark (`n=34`) |
| [`research/literature_benchmark/`](research/literature_benchmark/) | `49` PubMed records & `n=5` exploratory retrieval metrics |
| [`research/reasoning_benchmark/`](research/reasoning_benchmark/) | Track A (`n=200`), Track B (`n=64`), Track C (`n=40`), & scaling latencies |
| [`research/grounding_benchmark/`](research/grounding_benchmark/) | `G0`–`G2` pilot (`n=20`, `openai/gpt-oss-120b`, `60` raw responses) |
| [`research/ablation_benchmark/`](research/ablation_benchmark/) | Exploratory `A0`–`A7` pilot (`61` raw records, `4` complete cases) |
| [`research/statistical_analysis/`](research/statistical_analysis/) | Grouped bootstrap, McNemar/Holm tests, missingness, & claim register |
| [`research/reproducibility/`](research/reproducibility/) | Frozen SHA-256 input manifests & verification outputs |
| [`research/manuscript/`](research/manuscript/) | 14 sections, 13 tables, 9 figures, scripts, & supervisor review package |
| [`research/publication/`](research/publication/) | Readiness audits, checklists, file inventory (`478` files), & templates |

---

## Manuscript and Publication Package

- **Drafts:** [`ProteonIQ_Manuscript_v2.md`](research/manuscript/drafts/ProteonIQ_Manuscript_v2.md), [`ProteonIQ_Results_and_Discussion.md`](research/manuscript/drafts/ProteonIQ_Results_and_Discussion.md), [`ProteonIQ_Supervisor_Review_Package.md`](research/manuscript/drafts/ProteonIQ_Supervisor_Review_Package.md) *(DOCX generation is `DOCX_GENERATION_BLOCKED` as `python-docx` is not installed)*.
- **Tables & Verification:** [`consolidated_tables.md`](research/manuscript/tables/consolidated_tables.md), [`claim_evidence_register.csv`](research/manuscript/verification/claim_evidence_register.csv), [`original_table_completion_matrix.csv`](research/manuscript/verification/original_table_completion_matrix.csv).
- **Publication Audits:** [`final_publication_readiness.md`](research/publication/reports/final_publication_readiness.md), [`final_project_summary.md`](research/publication/reports/final_project_summary.md), [`peer_review_readiness.md`](research/publication/reports/peer_review_readiness.md).

---

## Repository Structure

```text
ProteonIQ/
├── app.py
├── backend/
│   ├── evidence/
│   ├── experiments/
│   ├── graph/
│   ├── literature/
│   ├── providers/
│   ├── rag/
│   ├── structure/
│   ├── symbolic_reasoning/
│   └── variants/
├── frontend/
│   ├── components/
│   └── views/
├── knowledge_base/
├── research/
│   ├── ablation_benchmark/
│   ├── grounding_benchmark/
│   ├── literature_benchmark/
│   ├── manuscript/
│   ├── mutation_benchmark/
│   ├── publication/
│   ├── reasoning_benchmark/
│   ├── reproducibility/
│   └── statistical_analysis/
├── scripts/
├── tests/
├── docs/
├── .github/workflows/
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── Makefile
├── REPRODUCIBILITY.md
└── README.md
```

---

## Software Security and Scientific Integrity

- **Security Safeguards:** `.env` and `.streamlit/secrets.toml` excluded by `.gitignore` (`0` secret hits in redacted scan); `SafeHTTPClient` allowlisted hosts and timeouts; CSV formula-injection neutralization (`backend/export_sanitizer.py`); provenance-preserving JSON exports. *(Not a formal security certification.)*
- **Scientific Integrity Policy:** ProteonIQ does not fabricate sequences, structural confidence values, binding affinities, citations, or human evaluation metrics. Missing or conflicting evidence triggers explicit `UNAVAILABLE`, `INSUFFICIENT_EVIDENCE`, or `CONFLICTING_EVIDENCE` states.

---

## Scientific Limitations

- Small curated KB (`16` proteins, `3` canonical rules) and Track B overlap with the development KB (`n=64`, post-fix).
- Small mutation benchmark (`n=34`, `8` proteins) where classical Grantham (`0.7688`) outperformed the ProteonIQ heuristic (`0.6759`) with wide, non-significant CI (`[−0.1111, +0.2934]`); subset BLOSUM62 implementation.
- Exploratory literature pilot (`n=5` developer-annotated queries, lexical only; no semantic/hybrid retrieval).
- Single evaluated LLM (`openai/gpt-oss-120b`), small grounding sample (`n=20`), `256`-token truncation (`8` responses), and lexical required-token / sentence-level proxies rather than human semantic entailment.
- Rate-limit-induced ablation missingness (`4/20` complete cases; `16` rate-limited).
- `NOT_EVALUATED`: human usability (SUS), learning gain, independent expert annotation, and clinical validation.
- Unavailable raw TP53 coordinates (`Figure 9: UNAVAILABLE_RAW_COORDINATES`), `3` unverified external database DOIs (`REFERENCE_UNVERIFIED`), `CLEAN_INSTALLATION_NOT_VERIFIED`, and `NO_LICENSE_FILE`.

---

## Data Availability, License, and Citation

- **Data Availability (`PENDING_REPOSITORY_PUBLICATION`):** Frozen datasets and manifests (`153` artifacts) exist locally; `origin/main` is currently at commit `da335c2` (`0` `research/` files published remotely yet). See [`data_availability_current.md`](research/publication/drafts/data_availability_current.md).
- **License (`NO_LICENSE_FILE`):** No project-level open-source software license has been selected yet (see [`software_license_decision.md`](research/publication/checklists/software_license_decision.md)). Third-party biomedical datasets and LLM outputs remain governed by their respective provider terms.
- **Provisional Citation:** Author list, ORCIDs, target journal, and release DOI are `AUTHOR_CONFIRMATION_REQUIRED` (see [`author_declarations_template.md`](research/publication/drafts/author_declarations_template.md)).

---

## Contributing, Future Research, and Project Status

- **Project Status (19-Phase Cycle Completed):** Engineering: `READY_FOR_AUTHOR_REVIEW` | Scientific Validation: `PARTIALLY_READY` | Manuscript & Supervisor Review: `READY_FOR_AUTHOR_REVIEW` / `READY_FOR_SUPERVISOR_REVIEW` | Public Artifact Publication & Journal Submission: `BLOCKED` (awaiting author decisions).
- **Contributing:** Reproducible bug reports, provenance fixes, verified reference additions, and test-backed improvements on `main` are welcome (see repository policy).
- **Future Research:** Expand curated rules and transcript mapping; benchmark on large protein-disjoint / DMS datasets (e.g., ProteinGym); evaluate semantic/hybrid retrieval; complete matched multi-model A0–A7 and grounding studies with human entailment and IRB-approved usability evaluations.

---

## References and Acknowledgments

- **Verified Foundational References:**
  - Grantham, R. (1974). *Amino acid difference formula to help explain protein evolution*. Science, 185(4154), 862–864. DOI: `10.1126/science.185.4154.862`.
  - Henikoff, S., & Henikoff, J. G. (1992). *Amino acid substitution matrices from protein blocks*. PNAS, 89(22), 10915–10919. DOI: `10.1073/pnas.89.22.10915` *(diagonal + subset pairs implemented locally)*.
  - Complete reference verification & unverified database entries: [`reference_verification.csv`](research/manuscript/references/reference_verification.csv), [`verified_references.bib`](research/manuscript/references/verified_references.bib).
- **Acknowledgments:** Public biomedical data resources (UniProtKB, AlphaFold DB, RCSB PDB, NCBI ClinVar, PubMed) and open Python scientific libraries (`Streamlit`, `NetworkX`, `ReportLab`, `Pandas`, `Pydantic`, `Plotly`, `Pytest`).

---

<div align="center">
  <sub><strong>ProteonIQ 2.0</strong> — Evidence-Aware Neuro-Symbolic Biomedical Intelligence | <a href="https://github.com/PremB2907/ProteonIQ">GitHub Repository</a> • <a href="REPRODUCIBILITY.md">Reproducibility Guide</a></sub>
</div>
