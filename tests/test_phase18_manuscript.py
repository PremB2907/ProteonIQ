"""
Phase 18 automated manuscript package, numerical consistency, and artifact preservation tests.
Zero external LLM API requests are made.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from research.manuscript.scripts.build_manuscript_package import build_package

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_manuscript_package_build_and_numerical_consistency():
    manifest = build_package()
    assert manifest["zero_new_llm_calls"] is True
    assert manifest["verification"]["all_passed"] is True
    assert len(manifest["tables_built"]) == 13
    assert manifest["tables_built"]["table_08"] == 8

    # Verify human evaluation table is strictly NOT_EVALUATED
    with open(REPO_ROOT / "research/manuscript/tables/table_13_human_evaluation_status.csv", "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 5
    assert all(r["status"] == "NOT_EVALUATED" for r in rows)

    # Verify grounding metric naming correction
    with open(REPO_ROOT / "research/manuscript/tables/table_06_grounding_evaluation.csv", "r", encoding="utf-8") as f:
        header = next(csv.reader(f))
    assert "response_required_token_failure_rate_pct" in header
    assert "hallucination_rate" not in header

    # Verify figure manifest & unavailable raw coordinates honesty
    with open(REPO_ROOT / "research/manuscript/verification/figure_data_manifest.csv", "r", encoding="utf-8") as f:
        figs = {r["figure"]: r["status"] for r in csv.DictReader(f)}
    assert figs["figure_09_structural_case_study"] == "UNAVAILABLE_RAW_COORDINATES"
    assert figs["figure_03_mutation_benchmark"] == "GENERATED"
    assert (REPO_ROOT / "research/manuscript/figures/figure_03_mutation_benchmark.svg").exists()
    assert (REPO_ROOT / "research/manuscript/figures/figure_03_mutation_benchmark.pdf").exists()
    assert (REPO_ROOT / "research/manuscript/figures/figure_03_mutation_benchmark.png").exists()

    # Verify frozen statistical hash is valid 16-hex and matches table_12
    with open(REPO_ROOT / "research/statistical_analysis/results/run_manifest.json", "r", encoding="utf-8") as f:
        stats = json.load(f)
    h = stats["deterministic_hash"]
    assert len(h) == 16 and all(c in "0123456789abcdef" for c in h)
    with open(REPO_ROOT / "research/manuscript/tables/table_12_reproducibility.csv", "r", encoding="utf-8") as f:
        t12 = list(csv.DictReader(f))[0]
    assert t12["deterministic_hash"] == h
