from backend.docking_engine import DrugDockingEngine
from backend.provenance import AvailabilityStatus


def test_docking_unavailable_by_default_and_demo_mode():
    res = DrugDockingEngine.get_ligands_for_protein("TP53", demonstration_mode=False)
    assert res["availability"] == AvailabilityStatus.UNAVAILABLE.value
    assert res["docking_executed"] is False
    assert res["records"] == []

    demo = DrugDockingEngine.get_ligands_for_protein("TP53", demonstration_mode=True)
    assert demo["availability"] == AvailabilityStatus.DEMO.value
    assert demo["is_synthetic"] is True
    assert demo["docking_executed"] is False
    assert "DEMONSTRATION" in demo["message"]

