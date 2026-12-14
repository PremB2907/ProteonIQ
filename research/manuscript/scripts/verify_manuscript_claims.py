"""
ProteonIQ Phase 18 — Manuscript Claim & Numerical Consistency Verifier
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_VERIF = REPO_ROOT / "research/manuscript/verification"
OUT_TABLES = REPO_ROOT / "research/manuscript/tables"
OUT_VERIF.mkdir(parents=True, exist_ok=True)


def verify_all() -> Dict[str, Any]:
    with open(REPO_ROOT / "knowledge_base/manifest.json", "r", encoding="utf-8") as f:
        kb = json.load(f)
    with open(REPO_ROOT / "research/mutation_benchmark/results/run_manifest.json", "r", encoding="utf-8") as f:
        mut = json.load(f)
    with open(REPO_ROOT / "research/grounding_benchmark/results/run_manifest.json", "r", encoding="utf-8") as f:
        gnd = json.load(f)
    with open(REPO_ROOT / "research/statistical_analysis/results/run_manifest.json", "r", encoding="utf-8") as f:
        stats = json.load(f)

    # Check numerical consistency between tables and frozen manifests
    checks: List[Dict[str, Any]] = []
    with open(OUT_TABLES / "table_04_mutation_benchmark.csv", "r", encoding="utf-8", newline="") as f:
        t04 = {r["method"]: r for r in csv.DictReader(f)}
    for m in mut["metrics"]:
        row = t04.get(m["method"], {})
        ok = str(m["auroc"]) == str(row.get("auroc")) and str(m["n_total"]) == str(row.get("n_total"))
        checks.append({"check_id": f"MUT_{m['method']}", "expected": m["auroc"], "observed": row.get("auroc"), "status": "PASS" if ok else "FAIL"})

    with open(OUT_TABLES / "table_06_grounding_evaluation.csv", "r", encoding="utf-8", newline="") as f:
        t06 = {r["condition"]: r for r in csv.DictReader(f)}
    for row_m in gnd["summary"]:
        row_t = t06.get(row_m["condition"], {})
        ok = str(row_m["unsupported_pct"]) == str(row_t.get("response_required_token_failure_rate_pct"))
        checks.append({"check_id": f"GND_{row_m['condition']}", "expected": row_m["unsupported_pct"], "observed": row_t.get("response_required_token_failure_rate_pct"), "status": "PASS" if ok else "FAIL"})

    with open(OUT_TABLES / "table_12_reproducibility.csv", "r", encoding="utf-8", newline="") as f:
        t12 = list(csv.DictReader(f))[0]
    ok_hash = t12["deterministic_hash"] == stats["deterministic_hash"]
    checks.append({"check_id": "REPRO_HASH", "expected": stats["deterministic_hash"], "observed": t12["deterministic_hash"], "status": "PASS" if ok_hash else "FAIL"})

    with open(OUT_VERIF / "numerical_consistency_audit.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["check_id", "expected", "observed", "status"])
        w.writeheader()
        w.writerows(checks)

    claims = [
        {
            "claim_id": "CLM-01",
            "section": "4.3 Formal Reasoning",
            "claim_text": "Canonical symbolic engine achieved 1.0000 accuracy on Track A (n=200) and Track B (n=64) and 1.0000 consistency on Track C (n=40).",
            "supporting_artifact": "research/reasoning_benchmark/results/run_manifest.json",
            "metric_definition": "Exact conclusion/consistency match",
            "sample_size": "200 / 64 / 40",
            "uncertainty": "Post-fix evaluation; Track B overlaps 16-protein KB",
            "verification_status": "SUPPORTED_WITHIN_EVALUATED_SCOPE",
            "limitations": "Small rule base (3 canonical rules); not untouched held-out validation",
            "allowed_wording": "Within the evaluated formal and KB-derived cases, deterministic reasoning achieved 100% accuracy.",
            "prohibited_overinterpretation": "General biomedical reasoning superiority or formal soundness proof",
        },
        {
            "claim_id": "CLM-02",
            "section": "4.4 Mutation Benchmark",
            "claim_text": "Grantham distance achieved AUROC 0.7688 vs ProteonIQ heuristic 0.6759 and negative BLOSUM62 0.5613 (n=34, 8 proteins).",
            "supporting_artifact": "research/mutation_benchmark/results/run_manifest.json",
            "metric_definition": "ROC AUC on ClinVar binary labels",
            "sample_size": "34 (23+, 11-)",
            "uncertainty": "Grouped diff CI95 [-0.1111, +0.2934] includes 0",
            "verification_status": "PRELIMINARY",
            "limitations": "Small sample size, 8 protein clusters, ClinVar label agreement != clinical validation",
            "allowed_wording": "Grantham achieved the highest point AUROC; grouped bootstrap difference was not statistically significant.",
            "prohibited_overinterpretation": "Clinically validated pathogenicity predictor or superior performance",
        },
        {
            "claim_id": "CLM-03",
            "section": "4.6 Grounding Pilot",
            "claim_text": "G0/G1/G2 response-level required-token failure rates were 80%, 65%, and 60% (n=20; Holm p>=0.375).",
            "supporting_artifact": "research/grounding_benchmark/results/run_manifest.json",
            "metric_definition": "Response-level required-token failure rate",
            "sample_size": "20 paired questions",
            "uncertainty": "Holm-adjusted McNemar p = 0.50, 1.00, 0.375",
            "verification_status": "EXPLORATORY",
            "limitations": "Single model (openai/gpt-oss-120b), max_tokens=256 (8 truncated, 1 empty), non-significant",
            "allowed_wording": "Exploratory pilot showed directional reduction in required-token failure without statistical significance.",
            "prohibited_overinterpretation": "Statistically significant hallucination reduction",
        },
        {
            "claim_id": "CLM-04",
            "section": "4.7 Ablation Pilot",
            "claim_text": "A0-A7 ablation completed 4/20 matched 8-condition cases (61 raw records, 16 rate-limited).",
            "supporting_artifact": "research/statistical_analysis/results/ablation_missingness_matrix.csv",
            "metric_definition": "Sentence-level proxy & automated token coverage",
            "sample_size": "4 complete / 20 planned",
            "uncertainty": "Severe non-random missingness",
            "verification_status": "INCONCLUSIVE",
            "limitations": "A3 deterministic template scored higher proxy than A0; small unequal n",
            "allowed_wording": "Exploratory ablation was incomplete due to provider rate limits and remains inconclusive.",
            "prohibited_overinterpretation": "Component superiority or causal ablation proof",
        },
        {
            "claim_id": "CLM-05",
            "section": "4.11 Human Study",
            "claim_text": "Human usability (SUS), learning gain, and expert clarity were not evaluated.",
            "supporting_artifact": "research/statistical_analysis/results/scientific_claim_register.csv",
            "metric_definition": "Human participant study metrics",
            "sample_size": "0",
            "uncertainty": "Not applicable",
            "verification_status": "NOT_EVALUATED",
            "limitations": "No participant study conducted",
            "allowed_wording": "Human participant evaluation remains future work.",
            "prohibited_overinterpretation": "Any educational or usability claim",
        },
    ]
    with open(OUT_VERIF / "claim_evidence_register.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(claims[0].keys()))
        w.writeheader()
        w.writerows(claims)

    return {"checks": checks, "all_passed": all(c["status"] == "PASS" for c in checks), "kb_version": kb["version"]}


if __name__ == "__main__":
    print(json.dumps(verify_all(), indent=2))

