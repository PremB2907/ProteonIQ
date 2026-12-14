"""
Phase 17 automated frontend, export sanitization, and AppTest verification suite.
Zero external LLM API requests are made.
"""

from __future__ import annotations

import json
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")

from backend.export_sanitizer import (
    build_provenance_json_export,
    export_sanitized_csv,
    sanitize_csv_cell,
)
from frontend.components.research_artifacts import (
    get_research_snapshot,
    load_csv_artifact,
    load_json_artifact,
)


def test_csv_formula_injection_sanitization():
    assert sanitize_csv_cell("=CMD|' /C calc'!A0") == "'=CMD|' /C calc'!A0"
    assert sanitize_csv_cell("+1+1") == "'+1+1"
    assert sanitize_csv_cell("-2+3") == "'-2+3"
    assert sanitize_csv_cell("@SUM(1,2)") == "'@SUM(1,2)"
    assert sanitize_csv_cell("TP53") == "TP53"
    assert sanitize_csv_cell(42) == "42"
    assert sanitize_csv_cell(None) == ""

    csv_text = export_sanitized_csv(
        [{"symbol": "=EVIL()", "note": "safe"}],
        fieldnames=["symbol", "note"],
    )
    assert "'=EVIL()" in csv_text


def test_provenance_json_export_structure():
    raw = build_provenance_json_export(
        payload={"symbol": "TP53"},
        provenance={"kb_version": "2.0.0-alpha", "reproducibility_hash": "3ea58391c7a397a4"},
    )
    parsed = json.loads(raw)
    assert parsed["schema_version"] == "proteoniq-export-2.0"
    assert parsed["provenance"]["kb_version"] == "2.0.0-alpha"
    assert parsed["provenance"]["reproducibility_hash"] == "3ea58391c7a397a4"
    assert len(parsed["limitations"]) >= 1
    assert parsed["data"]["symbol"] == "TP53"


def test_research_artifact_loader_handles_valid_and_missing():
    assert load_json_artifact("research/nonexistent_file_xyz.json") is None
    assert load_csv_artifact("research/nonexistent_file_xyz.csv") == []
    snap = get_research_snapshot()
    assert snap["kb_manifest"]["counts"]["proteins"] == 16
    h = snap["stats_manifest"]["deterministic_hash"]
    assert len(h) == 16 and all(c in "0123456789abcdef" for c in h)


def test_apptest_home_and_research_benchmarks():
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception

    # Navigate to Research Benchmarks
    at.radio(key="sidebar_radio_selection").set_value("📊 Research Benchmarks").run()
    assert not at.exception
    markdown_text = "\n".join(m.value for m in at.markdown)
    assert "Research Benchmarks & Frozen Evidence Explorer" in markdown_text


def test_apptest_core_canonical_pages_render_without_exception():
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()
    assert not at.exception

    for label in [
        "🧠 AI Reasoning",
        "🌐 Knowledge Graph",
        "⚡ Mutation Simulator",
        "📰 Live Literature",
    ]:
        at.radio(key="sidebar_radio_selection").set_value(label).run()
        assert not at.exception, f"Page {label} raised exception: {at.exception}"
