# 3. Methodology

## 3.1 System Architecture and Provenance Contract
ProteonIQ 2.0 is organized around a central composition root (`backend/app_services.py`) connecting biomedical providers (`UniProtKB`, `ClinVar`, `PubMed`, `AlphaFold DB`, `RCSB PDB`) through a shared `SafeHTTPClient` with SQLite cache quarantine. Every retrieved record carries an explicit availability state (`LIVE`, `CACHED`, `UNAVAILABLE`, `DEMO`) and an independent validation state (`VERIFIED`, `UNVERIFIED`, `INVALID`), ensuring that HTTP retrieval success is never conflated with scientific validity (Figure 1).

## 3.2 Knowledge Base and Knowledge Graph Construction
The canonical knowledge base (`knowledge_base/manifest.json`, version `2.0.0-alpha`) comprises 16 human UniProtKB proteins, 16 HGNC genes, 160 ClinVar variants, 16 evidence records, and 3 canonical biomedical rules (`KB-R001`..`KB-R003`). From these entities, `EvidenceGraphBuilder` (`backend/graph/builder.py`) constructs a deterministic NetworkX `MultiDiGraph` containing 211 nodes and 176 edges (`KnowledgeGraphService`). Notably, rule nodes and standalone evidence nodes without direct entity-edge mappings remain isolated in the current snapshot (`176` edges across `211` nodes), which is preserved transparently rather than masked.

## 3.3 Formal Symbolic Reasoning and Evidence Policy
The symbolic reasoning engine (`backend/symbolic_reasoning/`) represents facts as `(subject, predicate, object)` triples with provenance and validation metadata, and rules with structured antecedents, consequents, and operators (`==`, `!=`, `in`, `contains`, `>`, `<`, `>=`, `<=`). Forward chaining derives new facts up to a bounded iteration limit with cycle termination, while backward chaining recursively verifies target hypotheses and constructs explicit inference traces. Under open-world semantics (`backend/evidence/`), missing antecedents yield `INSUFFICIENT_EVIDENCE` and opposing verified assertions yield `CONFLICTING`, triggering explicit scientific abstention (Figure 2). No fabricated Bayesian posterior probabilities or calibrated confidence percentages are computed.

## 3.4 Variant Mapping and Physicochemical Scoring
ClinVar variant records undergo deterministic sequence-consistency checking against canonical UniProtKB sequences (`VERIFIED`, `REFERENCE_MISMATCH`, `UNSUPPORTED_CONSEQUENCE`, `INSUFFICIENT_METADATA`). For missense substitutions, `backend/variants/physicochemical.py` implements:
- **Grantham Distance (1974):** $D = \text{round}\big(50.723 \cdot \sqrt{1.833(c_1-c_2)^2 + 0.1018(p_1-p_2)^2 + 0.000399(v_1-v_2)^2}\big)$, where $c, p, v$ denote composition, polarity, and molecular volume.
- **Negative BLOSUM62:** Negated diagonal and subset pair scores from `backend/variants/physicochemical.py` (with non-listed pairs defaulting to `-1`, documented as a simplified implementation limitation).
- **ProteonIQ Dimensionless Heuristic:** A dimensionless physicochemical composite score (not a thermodynamic $\Delta\Delta G$ predictor in kcal/mol and not a calibrated pathogenicity probability).

## 3.5 Lexical Retrieval and Grounded Language Model Gateway
The production RAG pipeline (`backend/rag/pipeline.py`) indexes 176 normalized documents (`build_corpus()`) using a domain-token-preserving `LexicalRetriever` (preserving identifiers such as `P04637`, `TP53`, `1TUP`, `c.524G>A`). Semantic embedding and hybrid dense-sparse retrieval are not implemented. Prompts assemble retrieved citations (`S1`, `S2`, ...) and optional symbolic traces under strict A0–A7 ablation flags, routed through a bounded model gateway with citation validation.

## 3.6 Structural Case Study Methodology
For `P04637` (TP53, AlphaFold `AF-P04637-F1`), coordinate geometry and confidence summaries were computed from verified AlphaFold DB coordinates (`3060` atoms, `393` residues, `1` chain, centroid `[2.226, 0.941, -6.644]`, unweighted radius of gyration $R_g = 33.601$ Å, `1063` C-alpha contacts at $\le 8.0$ Å, mean pLDDT `75.05`, median pLDDT `91.62`). pLDDT is interpreted strictly as a per-residue local structure confidence metric, not experimental validation or clinical pathogenicity.

