# 1. Introduction

Computational protein analysis routinely spans multiple heterogeneous evidence modalities, including amino acid sequences, predicted or experimental three-dimensional structures, clinical variant repositories, curated functional annotations, and biomedical literature. Integrating these modalities in a transparent, scientifically defensible manner remains challenging because public records vary in completeness, isoform alignment, and experimental support, and conflicting assertions frequently arise across sources.

Large language models (LLMs) offer flexible natural-language interfaces for biomedical synthesis, yet standalone LLMs lack explicit provenance tracking, struggle with open-world uncertainty, and can produce plausible-sounding statements that are ungrounded in verifiable records. Conversely, purely symbolic rule engines provide deterministic inference traces and explicit abstention when evidence is missing or contradictory, but are brittle when confronted with unstructured literature or open-ended user queries.

To investigate how structured symbolic reasoning and provenance-tracked knowledge can be coupled with language model generation, we developed **ProteonIQ 2.0**, an evidence-aware neuro-symbolic biomedical research framework. Rather than treating LLM output as authoritative, ProteonIQ 2.0 separates validated source retrieval, categorical evidence evaluation, deterministic forward and backward symbolic chaining, and grounded language generation.

This study addresses the following central research question:

> *Can evidence-aware symbolic reasoning, biomedical knowledge graphs and grounded language models improve factual reliability, explainability and hypothesis evaluation in protein intelligence systems compared with standalone language models?*

We treat this as an empirical research question rather than an established conclusion. Within this scope, ProteonIQ 2.0 provides six implemented engineering and methodological contributions:
1. **C1 — Evidence-aware biomedical knowledge representation with explicit provenance:** Structured separation of `LIVE`, `CACHED`, `UNAVAILABLE`, and `DEMO` availability alongside `VERIFIED`, `UNVERIFIED`, and `INVALID` validation states.
2. **C2 — Formal symbolic reasoning with open-world semantics, conflict handling, and inference traces:** Deterministic forward and backward chaining with cycle termination, dependency grouping, and explicit abstention.
3. **C3 — Integration of structured biomedical knowledge and language model grounding:** Coupling a 211-node NetworkX MultiDiGraph, 176-document lexical corpus, and citation validator with a bounded LLM gateway.
4. **C4 — Validated protein identity and variant analysis workflows with scientific abstention:** Sequence-consistency verification of ClinVar missense variants against canonical UniProtKB sequences and transparent physicochemical scoring baselines.
5. **C5 — Exploratory evaluation of grounding, reasoning, retrieval, and component ablation:** Frozen-data evaluations explicitly distinguishing verified deterministic results from exploratory or inconclusive LLM pilots.
6. **C6 — Frozen-data reproducibility infrastructure:** Offline artifact hashing (`49` artifacts, deterministic hash `3ea58391c7a397a4`), automated consistency checks, and zero-API-call table/figure regeneration.

