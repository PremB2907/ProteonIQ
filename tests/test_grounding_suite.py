from backend.rag import NeuroSymbolicRAGPipeline
from backend.rag.model_gateway import GatewayResponse, ModelResponseStatus
from research.grounding_benchmark.scripts.run_grounding_benchmark import (
    build_prompt_for_condition,
    compute_grounding_rates,
)


def test_g0_g1_g2_strict_isolation():
    pipe = NeuroSymbolicRAGPipeline()
    g0 = build_prompt_for_condition("G0", "What is TP53?", pipe)
    assert g0["retrieved_docs"] == [] and g0["symbolic_trace"] is False

    g1 = build_prompt_for_condition("G1", "What is TP53?", pipe)
    assert len(g1["retrieved_docs"]) >= 1 and g1["symbolic_trace"] is False

    g2 = build_prompt_for_condition("G2", "What is TP53?", pipe)
    assert len(g2["retrieved_docs"]) >= 1 and g2["symbolic_trace"] is True


def test_grounding_rates_and_gateway_status():
    rates = compute_grounding_rates(["SUPPORTED", "SUPPORTED", "UNSUPPORTED_BY_REFERENCE_EVIDENCE", "CONTRADICTED"])
    assert rates["n_claims"] == 4
    assert rates["supported_rate"] == 0.5
    assert rates["unsupported_rate"] == 0.25
    assert rates["contradicted_rate"] == 0.25

    gw = GatewayResponse(provider="Groq", model_id="llama-3.3-70b-versatile", status=ModelResponseStatus.MODEL_UNAVAILABLE)
    assert gw.status == ModelResponseStatus.MODEL_UNAVAILABLE


def test_phase13_1_grounding_artifacts_valid():
    import json
    with open("research/grounding_benchmark/results/run_manifest.json", encoding="utf-8") as f:
        m = json.load(f)
    assert m["model"] == "openai/gpt-oss-120b"
    assert m["n_questions"] == 20
    assert len(m["summary"]) == 3
    for row in m["summary"]:
        assert row["n"] == 20

