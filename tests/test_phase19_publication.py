"""
Phase 19 final publication readiness, metric naming, license/secret, and report export tests.
Zero external LLM API requests are made.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from backend.export_sanitizer import build_provenance_json_export, export_sanitized_csv
from backend.report_generator import pdf_report_generator

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_ablation_table_corrected_terminology_and_no_inherited_rule_f1():
    with open(REPO_ROOT / "research/manuscript/tables/table_09_ablation_results.csv", "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 8
    for r in rows:
        assert "sentence_level_proxy_unsupported_pct" in r
        assert r["condition_specific_rule_f1"] in ("NOT_EVALUATED", "NOT_APPLICABLE")
        assert r["condition_specific_hypothesis_accuracy"] in ("NOT_EVALUATED", "NOT_APPLICABLE")


def test_publication_manifest_and_data_availability_honesty():
    manifest = json.loads(
        (REPO_ROOT / "research/publication/manifests/publication_candidate_manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["license_status"] == "NO_LICENSE_FILE"
    assert manifest["zero_new_llm_calls"] is True
    assert manifest["author_confirmation_status"] == "AUTHOR_CONFIRMATION_REQUIRED"

    da_cur = (REPO_ROOT / "research/publication/drafts/data_availability_current.md").read_text(encoding="utf-8")
    assert "PENDING_REPOSITORY_PUBLICATION" in da_cur


def test_readme_no_false_mit_license_and_corrected_metrics():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "Distributed under the **MIT License**" not in readme
    assert "NO_LICENSE_FILE" in readme
    assert "response_required_token_failure_rate" in readme
    assert "sentence_level_proxy_unsupported_pct" in readme


def test_pdf_csv_json_report_generation_and_sanitization():
    pdf_bytes = pdf_report_generator.generate_pdf(
        profile_data={"symbol": "TP53", "uniprot_id": "P04637", "gene": "TP53", "organism": "Homo sapiens", "sequence_length": 393},
        inferred_facts={"tumor_suppressor": True},
        fired_rules=[{"rule_id": "KB-R001", "description": "Canonical TP53 rule"}],
        literature=[],
    )
    assert pdf_bytes.startswith(b"%PDF-")
    csv_out = export_sanitized_csv([{"symbol": "TP53", "formula": "=SUM(A1:A2)"}])
    assert "'=SUM(A1:A2)" in csv_out
    json_out = build_provenance_json_export({"symbol": "TP53"}, {"kb_version": "2.0.0-alpha"})
    assert "proteoniq-export-2.0" in json_out

