"""
Safe, read-only cached loader for frozen ProteonIQ knowledge base and research artifacts.
Never fabricates missing counts or metrics.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


@st.cache_data(show_spinner=False)
def load_json_artifact(relative_path: str) -> Optional[Dict[str, Any]]:
    """Loads a JSON artifact relative to repository root, returning None if missing/invalid."""
    path = REPO_ROOT / relative_path
    if not path.exists() or not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {"items": data}
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def load_csv_artifact(relative_path: str) -> List[Dict[str, str]]:
    """Loads a CSV artifact relative to repository root, returning [] if missing/invalid."""
    path = REPO_ROOT / relative_path
    if not path.exists() or not path.is_file():
        return []
    try:
        with open(path, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            return [dict(row) for row in reader]
    except Exception:
        return []


def get_research_snapshot() -> Dict[str, Any]:
    """Collects frozen manifests from knowledge_base/ and research/ without fabrication."""
    return {
        "kb_manifest": load_json_artifact("knowledge_base/manifest.json"),
        "mutation_manifest": load_json_artifact("research/mutation_benchmark/results/run_manifest.json"),
        "literature_manifest": load_json_artifact("research/literature_benchmark/results/run_manifest.json"),
        "reasoning_manifest": load_json_artifact("research/reasoning_benchmark/results/run_manifest.json"),
        "grounding_manifest": load_json_artifact("research/grounding_benchmark/results/run_manifest.json"),
        "ablation_manifest": load_json_artifact("research/ablation_benchmark/results/run_manifest.json"),
        "stats_manifest": load_json_artifact("research/statistical_analysis/results/run_manifest.json"),
        "frozen_repro_manifest": load_json_artifact("research/reproducibility/manifests/frozen_input_manifest.json"),
    }

