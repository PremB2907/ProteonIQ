import csv
import json
import numpy as np
from research.mutation_benchmark.scripts.run_benchmark import bootstrap_ci, compute_ap, compute_auroc


def test_auroc_ap_and_bootstrap_known_fixtures():
    y = np.array([1, 1, 0, 0])
    s = np.array([0.9, 0.8, 0.2, 0.1])
    assert compute_auroc(y, s) == 1.0
    assert compute_ap(y, s) == 1.0
    lo, hi = bootstrap_ci(y, s, compute_auroc, n_boot=50, seed=42)
    assert lo == 1.0 and hi == 1.0

    # Single-class AUROC returns NaN
    assert np.isnan(compute_auroc(np.array([1, 1]), np.array([0.5, 0.6])))


def test_benchmark_dataset_no_label_leakage():
    with open("research/mutation_benchmark/datasets/evaluation_features.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert "label" not in reader.fieldnames
        rows = list(reader)
        assert len(rows) == 34

    with open("research/mutation_benchmark/results/run_manifest.json", encoding="utf-8") as f:
        m = json.load(f)
        assert m["n_total"] == 34
        assert m["n_pos"] == 23
        assert m["n_neg"] == 11

