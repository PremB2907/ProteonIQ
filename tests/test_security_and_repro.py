from unittest.mock import patch
from scripts.verify_research_artifacts import verify_all
from research.statistical_analysis.scripts.run_statistical_analysis import main as run_stats
from backend.knowledge_base_loader import kb_loader
from backend.symbolic_reasoning import ExpertSystemEngine, TerminationStatus
from backend.graph import KnowledgeGraphService


def test_offline_network_isolation_reproduction():
    """Verifies frozen-data reasoning, graph, artifact verification, and stats work with network blocked."""
    with patch("requests.Session.get", side_effect=RuntimeError("Network blocked")), \
         patch("requests.get", side_effect=RuntimeError("Network blocked")), \
         patch("requests.post", side_effect=RuntimeError("Network blocked")):
        fs = kb_loader.populate_fact_store()
        rs = kb_loader.load_rule_store()
        fwd = ExpertSystemEngine(fs, rs).forward_chain()
        assert fwd.termination_status == TerminationStatus.FIXED_POINT

        snap = KnowledgeGraphService(enabled=True).get_snapshot()
        assert snap is not None and snap.node_count == 211

        art = verify_all()
        assert art["errors"] == 0

        run_stats()

