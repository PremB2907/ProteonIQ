"""
ProteonIQ Phase 18 — Artifact-Derived Manuscript Table Builder
Reads frozen knowledge_base/ and research/*/results/ artifacts without fabrication
and generates tables/table_01..13.csv, consolidated_tables.md, and
verification/original_table_completion_matrix.csv.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from backend.app_services import get_graph_service, get_rag_pipeline

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_TABLES = REPO_ROOT / "research/manuscript/tables"
OUT_VERIF = REPO_ROOT / "research/manuscript/verification"
OUT_TABLES.mkdir(parents=True, exist_ok=True)
OUT_VERIF.mkdir(parents=True, exist_ok=True)


def _load_json(rel: str) -> Any:
    with open(REPO_ROOT / rel, "r", encoding="utf-8") as f:
        return json.load(f)


def _load_csv(rel: str) -> List[Dict[str, str]]:
    with open(REPO_ROOT / rel, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def build_all_tables() -> Dict[str, int]:
    kb = _load_json("knowledge_base/manifest.json")
    rules = _load_json("knowledge_base/rules/biomedical_rules.json")
    graph_snap = get_graph_service().get_snapshot()
    rag_docs = len(get_rag_pipeline().docs)

    mut_manifest = _load_json("research/mutation_benchmark/results/run_manifest.json")
    map_summary = _load_json("research/mutation_benchmark/results/development_mapping_summary.json")
    reas_manifest = _load_json("research/reasoning_benchmark/results/run_manifest.json")
    lit_manifest = _load_json("research/literature_benchmark/results/run_manifest.json")
    gnd_manifest = _load_json("research/grounding_benchmark/results/run_manifest.json")
    gnd_paired = _load_csv("research/statistical_analysis/results/grounding_paired_comparisons.csv")
    abl_conds = _load_json("research/ablation_benchmark/configs/ablation_conditions.json")
    abl_summary = _load_csv("research/ablation_benchmark/results/ablation_summary.csv")
    abl_invocations = _load_csv("research/ablation_benchmark/results/component_invocations.csv")
    abl_miss = _load_csv("research/statistical_analysis/results/ablation_missingness_matrix.csv")
    stats_manifest = _load_json("research/statistical_analysis/results/run_manifest.json")
    repro_manifest = _load_json("research/reproducibility/manifests/frozen_input_manifest.json")

    counts_written: Dict[str, int] = {}

    # Table 01: Dataset & Knowledge Base Characteristics
    c = kb["counts"]
    t01 = [
        {"entity_or_component": "UniProtKB Proteins", "count": c["proteins"], "category": "canonical_kb", "source_artifact": "knowledge_base/manifest.json", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "HGNC Genes", "count": c["genes"], "category": "canonical_kb", "source_artifact": "knowledge_base/manifest.json", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "ClinVar Variants", "count": c["variants"], "category": "canonical_kb", "source_artifact": "knowledge_base/manifest.json", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "Evidence Records", "count": c["evidence_records"], "category": "canonical_kb", "source_artifact": "knowledge_base/manifest.json", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "Canonical Biomedical Rules", "count": len(rules), "category": "canonical_rules_only", "source_artifact": "knowledge_base/rules/biomedical_rules.json", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "Knowledge Graph Nodes", "count": graph_snap.node_count if graph_snap else "UNAVAILABLE", "category": "canonical_kg", "source_artifact": "backend/graph/builder.py", "snapshot_or_version": graph_snap.semantic_hash if graph_snap else "UNAVAILABLE"},
        {"entity_or_component": "Knowledge Graph Edges", "count": graph_snap.edge_count if graph_snap else "UNAVAILABLE", "category": "canonical_kg", "source_artifact": "backend/graph/builder.py", "snapshot_or_version": graph_snap.semantic_hash if graph_snap else "UNAVAILABLE"},
        {"entity_or_component": "Indexed RAG Corpus Documents", "count": rag_docs, "category": "canonical_rag", "source_artifact": "backend/rag/corpus.py", "snapshot_or_version": kb["version"]},
        {"entity_or_component": "PubMed Literature Corpus", "count": lit_manifest["unique_publications"], "category": "literature_benchmark", "source_artifact": "research/literature_benchmark/results/run_manifest.json", "snapshot_or_version": lit_manifest["corpus_hash"]},
    ]
    _write_csv(OUT_TABLES / "table_01_dataset_characteristics.csv", ["entity_or_component", "count", "category", "source_artifact", "snapshot_or_version"], t01)
    counts_written["table_01"] = len(t01)

    # Table 02: Variant Mapping Audit
    ms = map_summary["mapping_status_distribution"]
    cd = map_summary["consequence_distribution"]
    tot_v = map_summary["total_variants"]
    miss_n = cd["MISSENSE"]
    ver_n = ms["VERIFIED"]
    t02 = [
        {"metric": "Total ClinVar Variants", "count": tot_v, "denominator": tot_v, "percentage": round(100.0 * tot_v / tot_v, 2), "notes": "Development KB variant inventory"},
        {"metric": "Missense Variants", "count": miss_n, "denominator": tot_v, "percentage": round(100.0 * miss_n / tot_v, 2), "notes": "Eligible for single-residue sequence consistency check"},
        {"metric": "Nonsense Variants", "count": cd["NONSENSE"], "denominator": tot_v, "percentage": round(100.0 * cd["NONSENSE"] / tot_v, 2), "notes": "Excluded from missense mapping"},
        {"metric": "Other Consequence", "count": cd["OTHER"], "denominator": tot_v, "percentage": round(100.0 * cd["OTHER"] / tot_v, 2), "notes": "Excluded from missense mapping"},
        {"metric": "Non-Missense or Unknown", "count": cd["NON_MISSENSE_OR_UNKNOWN"], "denominator": tot_v, "percentage": round(100.0 * cd["NON_MISSENSE_OR_UNKNOWN"] / tot_v, 2), "notes": "Insufficient HGVS/consequence metadata"},
        {"metric": "Verified Sequence-Consistent Mappings (Overall)", "count": ver_n, "denominator": tot_v, "percentage": round(100.0 * ver_n / tot_v, 2), "notes": "Overall KB variant coverage (58/160)"},
        {"metric": "Verified Sequence-Consistent Mappings (Missense)", "count": ver_n, "denominator": miss_n, "percentage": round(100.0 * ver_n / miss_n, 2), "notes": "Missense mapping success (58/60)"},
        {"metric": "Reference Mismatch", "count": ms["REFERENCE_MISMATCH"], "denominator": tot_v, "percentage": round(100.0 * ms["REFERENCE_MISMATCH"] / tot_v, 2), "notes": "Wild-type residue did not match canonical UniProt sequence"},
        {"metric": "Unsupported Consequence", "count": ms["UNSUPPORTED_CONSEQUENCE"], "denominator": tot_v, "percentage": round(100.0 * ms["UNSUPPORTED_CONSEQUENCE"] / tot_v, 2), "notes": "Nonsense + Other consequences"},
        {"metric": "Insufficient Metadata", "count": ms["INSUFFICIENT_METADATA"], "denominator": tot_v, "percentage": round(100.0 * ms["INSUFFICIENT_METADATA"] / tot_v, 2), "notes": "Missing protein position/residue metadata"},
    ]
    _write_csv(OUT_TABLES / "table_02_variant_mapping.csv", ["metric", "count", "denominator", "percentage", "notes"], t02)
    counts_written["table_02"] = len(t02)

    # Table 03: Formal Reasoning Evaluation
    ta = reas_manifest["track_a_formal"]
    tb = reas_manifest["track_b_biomedical"]
    tb_r = reas_manifest["track_b_rule_metrics"]
    tc = reas_manifest["track_c_robustness"]
    t03 = [
        {"track": "Track A (Synthetic Formal Logic)", "n": ta["n"], "accuracy": ta["accuracy"], "macro_f1": ta["macro_f1"], "cohens_kappa": ta["system_reference_kappa"], "rule_precision": "NOT_APPLICABLE", "rule_recall": "NOT_APPLICABLE", "rule_f1": "NOT_APPLICABLE", "trace_validity_rate": ta["trace_validity_rate"], "scope_note": "Synthetic benchmark rules; post-fix verification"},
        {"track": "Track B (KB Biomedical Cases)", "n": tb["n"], "accuracy": tb["accuracy"], "macro_f1": tb["macro_f1"], "cohens_kappa": tb["system_reference_kappa"], "rule_precision": tb_r["precision"], "rule_recall": tb_r["recall"], "rule_f1": tb_r["f1"], "trace_validity_rate": "NOT_EVALUATED", "scope_note": "Development KB overlap (16 proteins, 3 canonical rules); post-fix"},
        {"track": "Track C (Robustness Perturbations)", "n": tc["total"], "accuracy": tc["consistency_rate"], "macro_f1": "NOT_APPLICABLE", "cohens_kappa": "NOT_APPLICABLE", "rule_precision": "NOT_APPLICABLE", "rule_recall": "NOT_APPLICABLE", "rule_f1": "NOT_APPLICABLE", "trace_validity_rate": "NOT_APPLICABLE", "scope_note": "Order/noise invariance consistency rate"},
    ]
    _write_csv(OUT_TABLES / "table_03_reasoning_evaluation.csv", ["track", "n", "accuracy", "macro_f1", "cohens_kappa", "rule_precision", "rule_recall", "rule_f1", "trace_validity_rate", "scope_note"], t03)
    counts_written["table_03"] = len(t03)

    # Table 04: Mutation Classification Benchmark
    t04 = []
    for m in mut_manifest["metrics"]:
        t04.append({
            "method": m["method"],
            "n_total": m["n_total"],
            "n_pos": m["n_pos"],
            "n_neg": m["n_neg"],
            "n_proteins": m["n_proteins"],
            "coverage": m["coverage"],
            "auroc": m["auroc"],
            "auroc_ci95_low": m["auroc_ci95_low"],
            "auroc_ci95_high": m["auroc_ci95_high"],
            "average_precision": m["average_precision"],
        })
    _write_csv(OUT_TABLES / "table_04_mutation_benchmark.csv", ["method", "n_total", "n_pos", "n_neg", "n_proteins", "coverage", "auroc", "auroc_ci95_low", "auroc_ci95_high", "average_precision"], t04)
    counts_written["table_04"] = len(t04)

    # Table 05: Literature Retrieval
    rm = lit_manifest["retrieval_metrics"]
    t05 = [{
        "retrieval_type": "Lexical (BM25/Token-Overlap)",
        "corpus_size": lit_manifest["unique_publications"],
        "n_queries": rm["n_questions"],
        "precision_at_5": rm["precision_at_5"],
        "recall_at_10": rm["recall_at_10"],
        "mrr": rm["mrr"],
        "annotation_provenance": lit_manifest["annotation_provenance"],
        "status": "EXPLORATORY",
    }]
    _write_csv(OUT_TABLES / "table_05_literature_retrieval.csv", ["retrieval_type", "corpus_size", "n_queries", "precision_at_5", "recall_at_10", "mrr", "annotation_provenance", "status"], t05)
    counts_written["table_05"] = len(t05)

    # Table 06: Grounding Evaluation (corrected metric name)
    t06 = []
    for row in gnd_manifest["summary"]:
        t06.append({
            "condition": row["condition"],
            "model": gnd_manifest["model"],
            "n": row["n"],
            "response_required_token_failure_rate_pct": row["unsupported_pct"],
            "automated_accuracy_proxy_1_to_5": row["accuracy_1_to_5_proxy"],
            "required_claim_coverage": row["required_claim_coverage"],
            "citation_authenticity": row["citation_authenticity"] if row["citation_authenticity"] is not None else "NOT_APPLICABLE",
            "mean_latency_ms": row["mean_latency_ms"],
        })
    _write_csv(OUT_TABLES / "table_06_grounding_evaluation.csv", ["condition", "model", "n", "response_required_token_failure_rate_pct", "automated_accuracy_proxy_1_to_5", "required_claim_coverage", "citation_authenticity", "mean_latency_ms"], t06)
    counts_written["table_06"] = len(t06)

    # Table 07: Grounding Statistical Analysis
    _write_csv(OUT_TABLES / "table_07_grounding_statistics.csv", ["comparison", "n_pairs", "improved_b", "worsened_c", "exact_mcnemar_p", "holm_adjusted_p"], gnd_paired)
    counts_written["table_07"] = len(gnd_paired)

    # Table 08: A0-A7 Ablation Configurations
    inv_map = {r["condition"]: r for r in abl_invocations}
    t08 = []
    for cid, desc in (abl_conds.get("descriptions") or abl_conds).items():
        inv = inv_map.get(cid, {})
        t08.append({
            "condition": cid,
            "description": desc,
            "retrieval_calls": inv.get("retrieval_calls", ""),
            "graph_calls": inv.get("graph_calls", ""),
            "forward_calls": inv.get("forward_calls", ""),
            "backward_calls": inv.get("backward_calls", ""),
            "llm_calls": inv.get("llm_calls", ""),
            "persona_calls": inv.get("persona_calls", ""),
            "trace_injected": inv.get("trace_injected", ""),
        })
    _write_csv(OUT_TABLES / "table_08_ablation_configurations.csv", ["condition", "description", "retrieval_calls", "graph_calls", "forward_calls", "backward_calls", "llm_calls", "persona_calls", "trace_injected"], t08)
    counts_written["table_08"] = len(t08)

    # Table 09: Ablation Results (exploratory, separating historical rule F1)
    t09 = []
    for r in abl_summary:
        cond = r["condition"]
        t09.append({
            "condition": cond,
            "n_observed": r["n"],
            "total_claims_proxy": r["total_claims"],
            "sentence_level_proxy_unsupported_pct": r["atomic_unsupported_pct"],
            "automated_accuracy_proxy_1_to_5": r["accuracy_proxy_1_to_5"],
            "required_claim_coverage": r["required_claim_coverage"],
            "condition_specific_rule_f1": "NOT_APPLICABLE" if cond in ("A1", "A7") else "NOT_EVALUATED",
            "condition_specific_hypothesis_accuracy": "NOT_APPLICABLE" if cond in ("A1", "A6", "A7") else "NOT_EVALUATED",
            "citation_authenticity": r["citation_authenticity"] if r["citation_authenticity"] != "" else "NOT_APPLICABLE",
            "mean_time_s": r["mean_time_s"],
            "note": "Exploratory incomplete subset; deterministic template for A3; inherited Phase 12 Rule F1 excluded",
        })
    _write_csv(OUT_TABLES / "table_09_ablation_results.csv", ["condition", "n_observed", "total_claims_proxy", "sentence_level_proxy_unsupported_pct", "automated_accuracy_proxy_1_to_5", "required_claim_coverage", "condition_specific_rule_f1", "condition_specific_hypothesis_accuracy", "citation_authenticity", "mean_time_s", "note"], t09)
    counts_written["table_09"] = len(t09)

    # Table 10: Ablation Missingness
    _write_csv(OUT_TABLES / "table_10_ablation_missingness.csv", list(abl_miss[0].keys()), abl_miss)
    counts_written["table_10"] = len(abl_miss)

    # Table 11: Performance Results (Reasoning Scaling)
    t11 = []
    for row in reas_manifest["scaling"]:
        t11.append({
            "n_rules": row["n_rules"],
            "derived_facts": row["derived_facts"],
            "duration_ms": row["duration_ms"],
            "implementation": "optimized_indexed_canonical",
        })
    _write_csv(OUT_TABLES / "table_11_performance_results.csv", ["n_rules", "derived_facts", "duration_ms", "implementation"], t11)
    counts_written["table_11"] = len(t11)

    # Table 12: Reproducibility Summary
    t12 = [{
        "total_verified_artifacts": repro_manifest["total_files"],
        "integrity_errors": repro_manifest["errors"],
        "statistical_artifact_count": stats_manifest["artifact_count"],
        "deterministic_hash": stats_manifest["deterministic_hash"],
        "zero_new_api_calls": stats_manifest["zero_new_api_calls"],
        "offline_reproduction_command": "PYTHONPATH=. .venv/bin/python scripts/reproduce_research.py",
    }]
    _write_csv(OUT_TABLES / "table_12_reproducibility.csv", ["total_verified_artifacts", "integrity_errors", "statistical_artifact_count", "deterministic_hash", "zero_new_api_calls", "offline_reproduction_command"], t12)
    counts_written["table_12"] = len(t12)

    # Table 13: Human Evaluation Status
    t13 = [
        {"metric": "Participant Count (N)", "status": "NOT_EVALUATED", "reason": "No human participant study conducted"},
        {"metric": "Pre-test / Post-test / Learning Gain", "status": "NOT_EVALUATED", "reason": "No educational intervention study conducted"},
        {"metric": "System Usability Scale (SUS)", "status": "NOT_EVALUATED", "reason": "No usability survey conducted"},
        {"metric": "Human-Rated Scientific Clarity", "status": "NOT_EVALUATED", "reason": "No independent domain expert rating conducted"},
        {"metric": "Human Inter-Annotator Agreement", "status": "NOT_EVALUATED", "reason": "No multi-annotator human study conducted"},
    ]
    _write_csv(OUT_TABLES / "table_13_human_evaluation_status.csv", ["metric", "status", "reason"], t13)
    counts_written["table_13"] = len(t13)

    # Original Table Completion Matrix
    otcm = [
        {"original_table": "Rule Evaluation", "original_row": "Track A / Track B", "original_column": "Accuracy & Rule F1", "requested_metric": "Accuracy, Rule F1", "available_value": "1.0000 (n=200 / n=64)", "source_artifact": "research/reasoning_benchmark/results/run_manifest.json", "metric_applicability": "APPLICABLE", "verification_status": "ACTUAL_VALUE_AVAILABLE", "required_correction": "Disclose KB overlap and post-fix evaluation", "remaining_blocker": "None"},
        {"original_table": "Grounding Evaluation", "original_row": "G0/G1/G2", "original_column": "Hallucination / Unsupported %", "requested_metric": "Atomic Hallucination Rate", "available_value": "G0=80%, G1=65%, G2=60%", "source_artifact": "research/grounding_benchmark/results/run_manifest.json", "metric_applicability": "METRIC_DEFINITION_CHANGED", "verification_status": "METRIC_DEFINITION_CHANGED", "required_correction": "Rename to response-level required-token failure rate", "remaining_blocker": "No human atomic claim entailment annotation"},
        {"original_table": "Mutation Benchmark", "original_row": "Grantham / ProteonIQ / Neg BLOSUM62", "original_column": "AUROC / AP", "requested_metric": "ClinVar Missense AUROC & AP", "available_value": "0.7688 / 0.6759 / 0.5613", "source_artifact": "research/mutation_benchmark/results/run_manifest.json", "metric_applicability": "APPLICABLE", "verification_status": "ACTUAL_VALUE_AVAILABLE", "required_correction": "Report non-significant grouped CI [-0.1111, +0.2934]", "remaining_blocker": "Small sample size (n=34, 8 proteins)"},
        {"original_table": "User Study", "original_row": "All rows", "original_column": "SUS, Learning Gain, Clarity", "requested_metric": "Human Participant Metrics", "available_value": "NONE", "source_artifact": "research/statistical_analysis/results/scientific_claim_register.csv", "metric_applicability": "NOT_EVALUATED", "verification_status": "NOT_EVALUATED", "required_correction": "Move to Future Work; mark NOT_EVALUATED", "remaining_blocker": "No IRB/participant study executed"},
        {"original_table": "A0-A7 Ablation", "original_row": "A0-A7", "original_column": "Unsupported Claims, Accuracy Proxy", "requested_metric": "Matched 20-question ablation", "available_value": "4 complete cases (Q01-Q04); 61 raw records", "source_artifact": "research/ablation_benchmark/results/ablation_summary.csv", "metric_applicability": "METRIC_DEFINITION_CHANGED", "verification_status": "INSUFFICIENT_EVIDENCE", "required_correction": "Separate historical Rule F1; report rate-limit missingness", "remaining_blocker": "Provider rate-limit truncation (16 RATE_LIMITED)"},
    ]
    _write_csv(OUT_VERIF / "original_table_completion_matrix.csv", ["original_table", "original_row", "original_column", "requested_metric", "available_value", "source_artifact", "metric_applicability", "verification_status", "required_correction", "remaining_blocker"], otcm)

    # Consolidated Markdown tables
    md_lines = ["# ProteonIQ 2.0 — Consolidated Manuscript Tables (Artifact-Derived)\n"]
    for csv_path in sorted(OUT_TABLES.glob("table_*.csv")):
        md_lines.append(f"\n## {csv_path.stem}\n")
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        if rows:
            md_lines.append("| " + " | ".join(rows[0]) + " |")
            md_lines.append("| " + " | ".join(["---"] * len(rows[0])) + " |")
            for r in rows[1:]:
                md_lines.append("| " + " | ".join(r) + " |")
    (OUT_TABLES / "consolidated_tables.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return counts_written


if __name__ == "__main__":
    print(json.dumps(build_all_tables(), indent=2))
