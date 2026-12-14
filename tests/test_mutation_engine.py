from backend.mutation_engine import MutationSimulatorEngine


def test_mutation_valid_and_identical():
    res = MutationSimulatorEngine.simulate_mutation("TP53", 175, "R", "H", reference_sequence="A" * 174 + "R" + "A" * 10)
    assert res["valid"] is True
    assert "predicted_ddg" not in res
    assert res["is_calibrated"] is False
    assert res["hotspot_match"] is not None

    same = MutationSimulatorEngine.simulate_mutation("TP53", 1, "M", "M", reference_sequence="MA")
    assert same["valid"] is True
    assert same["physicochemical_change_score"] == 0.0
    assert "Synonymous" in same["classification"]


def test_mutation_validation_rejections():
    assert MutationSimulatorEngine.simulate_mutation("TP53", 0, "R", "H")["valid"] is False
    assert MutationSimulatorEngine.simulate_mutation("TP53", 1, "X", "H")["valid"] is False
    assert MutationSimulatorEngine.simulate_mutation("TP53", 1, "R", "H", reference_sequence="")["valid"] is False
    assert MutationSimulatorEngine.simulate_mutation("TP53", 5, "R", "H", reference_sequence="AAA")["valid"] is False
    mismatch = MutationSimulatorEngine.simulate_mutation("TP53", 1, "R", "H", reference_sequence="MAA")
    assert mismatch["valid"] is False
    assert mismatch["expected_wt"] == "M"

