"""
ProteonIQ Phase 18 — End-to-End Manuscript Package Builder (0 LLM API calls)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from research.manuscript.scripts.build_manuscript_tables import build_all_tables
from research.manuscript.scripts.generate_publication_figures import generate_all_figures
from research.manuscript.scripts.verify_manuscript_claims import verify_all

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_MAN = REPO_ROOT / "research/manuscript/manifests"
OUT_MAN.mkdir(parents=True, exist_ok=True)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_package() -> dict:
    tables = build_all_tables()
    figures = generate_all_figures()
    verif = verify_all()

    source_paths = [
        "knowledge_base/manifest.json",
        "research/mutation_benchmark/results/run_manifest.json",
        "research/mutation_benchmark/results/development_mapping_summary.json",
        "research/literature_benchmark/results/run_manifest.json",
        "research/reasoning_benchmark/results/run_manifest.json",
        "research/grounding_benchmark/results/run_manifest.json",
        "research/ablation_benchmark/results/run_manifest.json",
        "research/statistical_analysis/results/run_manifest.json",
        "research/reproducibility/manifests/frozen_input_manifest.json",
    ]
    source_manifest = {
        "zero_new_llm_calls": True,
        "sources": [{"path": p, "sha256": _sha256(REPO_ROOT / p)} for p in source_paths],
    }
    (OUT_MAN / "manuscript_source_manifest.json").write_text(json.dumps(source_manifest, indent=2), encoding="utf-8")

    build_manifest = {
        "zero_new_llm_calls": True,
        "tables_built": tables,
        "figures": figures,
        "verification": verif,
    }
    (OUT_MAN / "manuscript_build_manifest.json").write_text(json.dumps(build_manifest, indent=2), encoding="utf-8")
    return build_manifest


if __name__ == "__main__":
    print(json.dumps(build_package(), indent=2))

