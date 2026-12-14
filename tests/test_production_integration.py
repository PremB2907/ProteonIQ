from pathlib import Path
from streamlit.testing.v1 import AppTest
from backend.app_services import (
    get_evidence_evaluator,
    get_graph_service,
    get_kb_loader,
    get_rag_pipeline,
)
from backend.rag import AblationCondition


def test_app_services_composition_root():
    snap = get_graph_service(enabled=True).get_snapshot()
    assert snap is not None
    assert snap.node_count == 211
    assert snap.edge_count == 176

    rag = get_rag_pipeline()
    res = rag.run("TP53", ablation=AblationCondition.A3_NO_LLM)
    assert res.abstained is False
    assert len(res.citations) >= 1

    assert get_kb_loader().load_manifest()["counts"]["proteins"] == 16
    assert callable(get_evidence_evaluator())


def test_streamlit_app_renders_cleanly():
    app_path = Path(__file__).parent.parent / "app.py"
    at = AppTest.from_file(str(app_path), default_timeout=15)
    at.run()
    assert not at.exception
