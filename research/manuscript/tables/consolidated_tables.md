# ProteonIQ 2.0 — Consolidated Manuscript Tables (Artifact-Derived)


## table_01_dataset_characteristics

| entity_or_component | count | category | source_artifact | snapshot_or_version |
| --- | --- | --- | --- | --- |
| UniProtKB Proteins | 16 | canonical_kb | knowledge_base/manifest.json | 2.0.0-alpha |
| HGNC Genes | 16 | canonical_kb | knowledge_base/manifest.json | 2.0.0-alpha |
| ClinVar Variants | 160 | canonical_kb | knowledge_base/manifest.json | 2.0.0-alpha |
| Evidence Records | 16 | canonical_kb | knowledge_base/manifest.json | 2.0.0-alpha |
| Canonical Biomedical Rules | 3 | canonical_rules_only | knowledge_base/rules/biomedical_rules.json | 2.0.0-alpha |
| Knowledge Graph Nodes | 211 | canonical_kg | backend/graph/builder.py | 118b8b6f1c45e271 |
| Knowledge Graph Edges | 176 | canonical_kg | backend/graph/builder.py | 118b8b6f1c45e271 |
| Indexed RAG Corpus Documents | 176 | canonical_rag | backend/rag/corpus.py | 2.0.0-alpha |
| PubMed Literature Corpus | 49 | literature_benchmark | research/literature_benchmark/results/run_manifest.json | 430f159f456768f2 |

## table_02_variant_mapping

| metric | count | denominator | percentage | notes |
| --- | --- | --- | --- | --- |
| Total ClinVar Variants | 160 | 160 | 100.0 | Development KB variant inventory |
| Missense Variants | 60 | 160 | 37.5 | Eligible for single-residue sequence consistency check |
| Nonsense Variants | 5 | 160 | 3.12 | Excluded from missense mapping |
| Other Consequence | 2 | 160 | 1.25 | Excluded from missense mapping |
| Non-Missense or Unknown | 93 | 160 | 58.12 | Insufficient HGVS/consequence metadata |
| Verified Sequence-Consistent Mappings (Overall) | 58 | 160 | 36.25 | Overall KB variant coverage (58/160) |
| Verified Sequence-Consistent Mappings (Missense) | 58 | 60 | 96.67 | Missense mapping success (58/60) |
| Reference Mismatch | 2 | 160 | 1.25 | Wild-type residue did not match canonical UniProt sequence |
| Unsupported Consequence | 7 | 160 | 4.38 | Nonsense + Other consequences |
| Insufficient Metadata | 93 | 160 | 58.12 | Missing protein position/residue metadata |

## table_03_reasoning_evaluation

| track | n | accuracy | macro_f1 | cohens_kappa | rule_precision | rule_recall | rule_f1 | trace_validity_rate | scope_note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Track A (Synthetic Formal Logic) | 200 | 1.0 | 1.0 | 1.0 | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | 1.0 | Synthetic benchmark rules; post-fix verification |
| Track B (KB Biomedical Cases) | 64 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | NOT_EVALUATED | Development KB overlap (16 proteins, 3 canonical rules); post-fix |
| Track C (Robustness Perturbations) | 40 | 1.0 | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | Order/noise invariance consistency rate |

## table_04_mutation_benchmark

| method | n_total | n_pos | n_neg | n_proteins | coverage | auroc | auroc_ci95_low | auroc_ci95_high | average_precision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Grantham | 34 | 23 | 11 | 8 | 1.0 | 0.7688 | 0.5768 | 0.9341 | 0.8848 |
| Neg_BLOSUM62 | 34 | 23 | 11 | 8 | 1.0 | 0.5613 | 0.4545 | 0.679 | 0.684 |
| ProteonIQ_Heuristic | 34 | 23 | 11 | 8 | 1.0 | 0.6759 | 0.4916 | 0.858 | 0.8258 |

## table_05_literature_retrieval

| retrieval_type | corpus_size | n_queries | precision_at_5 | recall_at_10 | mrr | annotation_provenance | status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lexical (BM25/Token-Overlap) | 49 | 5 | 0.8 | 0.8178 | 1.0 | developer_annotated_by_source_query | EXPLORATORY |

## table_06_grounding_evaluation

| condition | model | n | response_required_token_failure_rate_pct | automated_accuracy_proxy_1_to_5 | required_claim_coverage | citation_authenticity | mean_latency_ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G0 | openai/gpt-oss-120b | 20 | 80.0 | 1.8 | 0.2 | NOT_APPLICABLE | 837.7 |
| G1 | openai/gpt-oss-120b | 20 | 65.0 | 2.4 | 0.35 | 1.0 | 812.1 |
| G2 | openai/gpt-oss-120b | 20 | 60.0 | 2.4 | 0.35 | 1.0 | 870.0 |

## table_07_grounding_statistics

| comparison | n_pairs | improved_b | worsened_c | exact_mcnemar_p | holm_adjusted_p |
| --- | --- | --- | --- | --- | --- |
| G1_vs_G0 |  | 3 | 0 |  | 0.5 |
| G2_vs_G1 |  | 2 | 1 |  | 1.0 |
| G2_vs_G0 |  | 4 | 0 |  | 0.375 |

## table_08_ablation_configurations

| condition | description | retrieval_calls | graph_calls | forward_calls | backward_calls | llm_calls | persona_calls | trace_injected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | Full ProteonIQ | 1 | 1 | 1 | 1 | 1 | 1 | True |
| A1 | No symbolic reasoning | 1 | 1 | 0 | 0 | 1 | 1 | False |
| A2 | No knowledge graph | 1 | 0 | 1 | 1 | 1 | 1 | True |
| A3 | No LLM (deterministic symbolic + graph) | 1 | 1 | 1 | 1 | 0 | 0 | True |
| A4 | No persona adaptation | 1 | 1 | 1 | 1 | 1 | 0 | True |
| A5 | No rule trace in prompt | 1 | 1 | 1 | 1 | 1 | 1 | False |
| A6 | No backward chaining | 1 | 1 | 1 | 0 | 1 | 1 | True |
| A7 | Standalone LLM (no retrieval, no graph, no symbolic) | 0 | 0 | 0 | 0 | 1 | 0 | False |

## table_09_ablation_results

| condition | n_observed | total_claims_proxy | sentence_level_proxy_unsupported_pct | automated_accuracy_proxy_1_to_5 | required_claim_coverage | condition_specific_rule_f1 | condition_specific_hypothesis_accuracy | citation_authenticity | mean_time_s | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | 6 | 9 | 33.33 | 2.333 | 0.3333 | NOT_EVALUATED | NOT_EVALUATED | 1.0 | 1.0294 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A1 | 6 | 6 | 83.33 | 1.667 | 0.1667 | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | 0.8163 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A2 | 6 | 10 | 30.0 | 2.333 | 0.3333 | NOT_EVALUATED | NOT_EVALUATED | NOT_APPLICABLE | 1.0114 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A3 | 6 | 198 | 0.0 | 3.667 | 0.6667 | NOT_EVALUATED | NOT_EVALUATED | 1.0 | 0.0005 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A4 | 6 | 8 | 50.0 | 2.0 | 0.25 | NOT_EVALUATED | NOT_EVALUATED | NOT_APPLICABLE | 1.1359 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A5 | 6 | 15 | 20.0 | 2.667 | 0.4167 | NOT_EVALUATED | NOT_EVALUATED | NOT_APPLICABLE | 1.3525 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A6 | 5 | 7 | 42.86 | 1.8 | 0.2 | NOT_EVALUATED | NOT_APPLICABLE | NOT_APPLICABLE | 0.8609 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |
| A7 | 4 | 8 | 0.0 | 3.0 | 0.5 | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | 1.1595 | Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded |

## table_10_ablation_missingness

| qid | A0 | A1 | A2 | A3 | A4 | A5 | A6 | A7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q01 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | RATE_LIMITED | NOT_ATTEMPTED |
| Q02 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS |
| Q03 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS |
| Q04 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS |
| Q05 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS |
| Q06 | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | SUCCESS | RATE_LIMITED |
| Q07 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q08 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q09 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q10 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q11 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q12 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q13 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q14 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q15 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q16 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q17 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q18 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q19 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |
| Q20 | RATE_LIMITED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED | NOT_ATTEMPTED |

## table_11_performance_results

| n_rules | derived_facts | duration_ms | implementation |
| --- | --- | --- | --- |
| 10 | 10 | 0.927 | optimized_indexed_canonical |
| 25 | 25 | 7.007 | optimized_indexed_canonical |
| 50 | 50 | 43.398 | optimized_indexed_canonical |
| 100 | 100 | 306.811 | optimized_indexed_canonical |
| 250 | 250 | 4442.258 | optimized_indexed_canonical |

## table_12_reproducibility

| total_verified_artifacts | integrity_errors | statistical_artifact_count | deterministic_hash | zero_new_api_calls | offline_reproduction_command |
| --- | --- | --- | --- | --- | --- |
| 153 | 0 | 145 | 022c24a784a0cc59 | True | PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py |

## table_13_human_evaluation_status

| metric | status | reason |
| --- | --- | --- |
| Participant Count (N) | NOT_EVALUATED | No human participant study conducted |
| Pre-test / Post-test / Learning Gain | NOT_EVALUATED | No educational intervention study conducted |
| System Usability Scale (SUS) | NOT_EVALUATED | No usability survey conducted |
| Human-Rated Scientific Clarity | NOT_EVALUATED | No independent domain expert rating conducted |
| Human Inter-Annotator Agreement | NOT_EVALUATED | No multi-annotator human study conducted |
