"""
ProteonIQ - One-Command Frozen-Data Reproduction Entrypoint
Zero external API calls. Verifies research artifacts and reproduces Phase 15 statistical results twice.
"""

import json
from scripts.verify_research_artifacts import verify_all
from research.statistical_analysis.scripts.run_statistical_analysis import main as run_stats


def main():
    art = verify_all()
    assert art["errors"] == 0, f"Artifact verification failed: {art}"
    run_stats()
    with open("research/statistical_analysis/results/run_manifest.json", encoding="utf-8") as f:
        m1 = json.load(f)
    run_stats()
    with open("research/statistical_analysis/results/run_manifest.json", encoding="utf-8") as f:
        m2 = json.load(f)
    assert m1["deterministic_hash"] == m2["deterministic_hash"], "Hash mismatch on repeat run!"
    print(f"REPRODUCTION_OK: total_artifacts={art['total_files']}, deterministic_hash={m1['deterministic_hash']}")


if __name__ == "__main__":
    main()

