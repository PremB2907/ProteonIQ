import json
from research.reasoning_benchmark.scripts.run_reasoning_benchmark import cohens_kappa


def test_cohens_kappa_known_fixture():
    po, pe, k = cohens_kappa(["A", "B", "A", "B"], ["A", "B", "A", "B"], ["A", "B"])
    assert po == 1.0 and k == 1.0


def test_reasoning_benchmark_artifacts_valid():
    with open("research/reasoning_benchmark/results/run_manifest.json", encoding="utf-8") as f:
        m = json.load(f)
    assert m["track_a_formal"]["n"] == 200
    assert m["track_a_formal"]["accuracy"] == 1.0
    assert m["track_b_biomedical"]["n"] == 64
    assert m["track_b_biomedical"]["accuracy"] == 1.0
    assert m["track_c_robustness"]["consistency_rate"] == 1.0

