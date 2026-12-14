import json
from research.statistical_analysis.scripts.run_statistical_analysis import (
    exact_mcnemar_p,
    holm_bonferroni,
)


def test_exact_mcnemar_and_holm_bonferroni():
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(4, 0) == 0.125
    assert exact_mcnemar_p(3, 0) == 0.25

    adj = holm_bonferroni([0.125, 0.25, 1.0])
    assert adj == [0.375, 0.5, 1.0]


def test_phase15_manifest_deterministic():
    with open("research/statistical_analysis/results/run_manifest.json", encoding="utf-8") as f:
        m = json.load(f)
    assert m["zero_new_api_calls"] is True
    assert len(m["deterministic_hash"]) == 16
    assert m["mutation_comparison"]["n"] == 34
    assert m["ablation_missingness"]["complete_8cond_cases"] == 4

