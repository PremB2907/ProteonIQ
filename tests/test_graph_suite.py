import json
from backend.graph import EvidenceGraphBuilder, KnowledgeGraphService, RelationType


def test_real_kb_graph_construction_and_determinism():
    b = EvidenceGraphBuilder()
    g1, s1 = b.build()
    g2, s2 = b.build()

    assert s1.semantic_hash == s2.semantic_hash
    assert s1.node_count == 211  # 16 proteins + 16 genes + 160 variants + 16 evidence + 3 rules
    assert s1.edge_count == 176  # 16 ENCODES + 160 VARIANT_OF_GENE
    assert s1.edge_type_counts.get(RelationType.MAPS_TO_PROTEIN.value, 0) == 0


def test_graph_service_neighbourhood_and_disabled_ablation():
    svc = KnowledgeGraphService(enabled=True)
    nb = svc.get_neighbourhood("hgnc:TP53", max_nodes=5)
    assert nb["enabled"] is True
    assert len(nb["nodes"]) == 5
    assert nb["truncated"] is True

    disabled = KnowledgeGraphService(enabled=False)
    assert disabled.get_snapshot() is None
    nb_off = disabled.get_neighbourhood("hgnc:TP53")
    assert nb_off["enabled"] is False
    assert nb_off["nodes"] == []


def test_graph_export_json():
    svc = KnowledgeGraphService(enabled=True)
    raw = svc.export_json()
    data = json.loads(raw)
    assert data["snapshot"]["node_count"] == 211
    assert len(data["edges"]) == 176

