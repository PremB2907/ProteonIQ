from backend.experiments.ablation import run_ablation_with_spies
from backend.rag import AblationCondition


def test_a0_to_a7_component_isolation_spies():
    spy_llm = lambda q, c: "MOCK_LLM"

    a0 = run_ablation_with_spies("TP53", AblationCondition.A0_FULL, llm_fn=spy_llm)
    assert all(a0["invocations"][k] == 1 for k in ("retrieval_calls", "graph_calls", "forward_calls", "backward_calls", "llm_calls", "persona_calls"))
    assert a0["invocations"]["trace_injected"] is True

    a1 = run_ablation_with_spies("TP53", AblationCondition.A1_NO_SYMBOLIC, llm_fn=spy_llm)
    assert a1["invocations"]["forward_calls"] == 0 and a1["invocations"]["backward_calls"] == 0 and a1["invocations"]["trace_injected"] is False

    a2 = run_ablation_with_spies("TP53", AblationCondition.A2_NO_GRAPH, llm_fn=spy_llm)
    assert a2["invocations"]["graph_calls"] == 0 and a2["invocations"]["forward_calls"] == 1

    a3 = run_ablation_with_spies("TP53", AblationCondition.A3_NO_LLM, llm_fn=spy_llm)
    assert a3["invocations"]["llm_calls"] == 0

    a4 = run_ablation_with_spies("TP53", AblationCondition.A4_NO_PERSONA, llm_fn=spy_llm)
    assert a4["invocations"]["persona_calls"] == 0

    a5 = run_ablation_with_spies("TP53", AblationCondition.A5_NO_TRACE, llm_fn=spy_llm)
    assert a5["invocations"]["forward_calls"] == 1 and a5["invocations"]["trace_injected"] is False

    a6 = run_ablation_with_spies("TP53", AblationCondition.A6_NO_BACKWARD, llm_fn=spy_llm)
    assert a6["invocations"]["forward_calls"] == 1 and a6["invocations"]["backward_calls"] == 0

    a7 = run_ablation_with_spies("TP53", AblationCondition.A7_LLM_ONLY, llm_fn=spy_llm)
    assert a7["invocations"]["retrieval_calls"] == 0 and a7["invocations"]["graph_calls"] == 0
    assert a7["invocations"]["forward_calls"] == 0 and a7["invocations"]["llm_calls"] == 1


def test_phase14_1_ablation_artifacts_valid():
    import json
    with open("research/ablation_benchmark/results/run_manifest.json", encoding="utf-8") as f:
        m = json.load(f)
    assert m["model"] == "openai/gpt-oss-120b"
    assert m["max_tokens"] == 1024
    assert m["attempts_used"] <= 160
    assert len(m["summary"]) == 8

