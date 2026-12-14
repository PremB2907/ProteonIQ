# 2. Related Work

Research on explainable biomedical intelligence intersects protein information platforms, biomedical knowledge graphs, neuro-symbolic reasoning, retrieval-augmented generation (RAG), scientific provenance, and variant interpretation.

## 2.1 Protein Information Platforms and Variant Interpretation
Authoritative protein and variant resources—including UniProtKB (UniProt Consortium), AlphaFold Protein Structure Database (Varadi et al. / Jumper et al.), ClinVar (Landrum et al.), and PubMed/NCBI Entrez—provide foundational sequence, structural, and clinical assertion records. Classical physicochemical substitution metrics such as Grantham distance (Grantham, 1974) and BLOSUM62 substitution matrices (Henikoff & Henikoff, 1992) remain transparent baselines for amino acid substitution magnitude, distinct from calibrated clinical pathogenicity predictors.

## 2.2 Biomedical Knowledge Graphs and Neuro-Symbolic Reasoning
Biomedical knowledge graphs model multi-relational entities (proteins, genes, variants, diseases, publications), while rule-based expert systems provide deterministic forward and backward chaining with inspectable proof traces. ProteonIQ 2.0 combines an assertion-centric NetworkX `MultiDiGraph` with an open-world symbolic reasoning engine that explicitly surfaces `CONFLICTING` and `INSUFFICIENT_EVIDENCE` states rather than enforcing closed-world negation-as-failure.

## 2.3 Biomedical Retrieval-Augmented Generation and Provenance
Retrieval-augmented generation grounds LLM responses in retrieved documents to reduce unsupported statements, though lexical retrieval alone does not guarantee semantic entailment or citation correctness. ProteonIQ 2.0 enforces a strict separation between retrieved source identifiers (`S1`, `S2`, ...), deterministic symbolic traces, and model-generated prose, coupled with automated citation validation.

*Note on Reference Verification: Exact bibliographic metadata (DOIs, PMIDs, journal years) for external literature are tracked in `research/manuscript/references/verified_references.bib` and `reference_verification.csv`. Any external citation lacking verified metadata in local artifacts is explicitly marked `REFERENCE_UNVERIFIED` rather than fabricated.*

