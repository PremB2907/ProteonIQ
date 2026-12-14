from unittest.mock import patch
from backend.expert_system import FactBase, forward_engine, backward_engine
from backend.knowledge_base_loader import kb_loader
from backend.providers.clinvar import ClinVarClient
from backend.provenance import AvailabilityStatus, ResponseStatus
from backend.symbolic_reasoning import ExpertSystemEngine, TerminationStatus


def test_expert_system_facade_delegates_to_canonical():
    fb = FactBase({"protein_symbol": "TP53", "mutation_type": "loss_of_function"})
    traces, facts = forward_engine.run(fb)
    assert isinstance(traces, list)
    assert isinstance(facts, dict)
    proven, log = backward_engine.prove_hypothesis("protein_symbol", "TP53", fb)
    assert proven is True
    assert len(log) >= 1


def test_kb_loader_and_forward_chaining():
    manifest = kb_loader.load_manifest()
    assert manifest["counts"]["proteins"] >= 1
    fs = kb_loader.populate_fact_store()
    rs = kb_loader.load_rule_store()
    res = ExpertSystemEngine(fs, rs).forward_chain()
    assert res.termination_status == TerminationStatus.FIXED_POINT
    assert len(res.derived_facts) == manifest["counts"]["proteins"] * len(rs.get_enabled_rules())


def test_clinvar_provider_mocked():
    client = ClinVarClient()
    esearch = (ResponseStatus.SUCCESS, {"esearchresult": {"idlist": ["12345"]}}, None, "r1")
    esummary = (
        ResponseStatus.SUCCESS,
        {
            "result": {
                "12345": {
                    "accession": "VCV000012345",
                    "title": "NM_000546.6(TP53):c.524G>A (p.Arg175His)",
                    "germline_classification": {"description": "Pathogenic", "review_status": "criteria provided, multiple submitters"},
                }
            }
        },
        None,
        "r2",
    )
    with patch("backend.providers.clinvar.http_client.get_json", side_effect=[esearch, esummary]):
        res = client.search_variants("TP53", max_results=1)
    assert res.availability == AvailabilityStatus.LIVE
    assert len(res.data) == 1
    assert res.data[0]["clinical_significance"] == "Pathogenic"

