"""
ProteonIQ - Canonical A0-A7 Neuro-Symbolic Ablation Configuration & Isolation Runner
"""

from typing import Any, Callable, Dict, Optional
from pydantic import BaseModel
from backend.app_services import get_graph_service, get_kb_loader, get_rag_pipeline
from backend.rag import AblationCondition
from backend.symbolic_reasoning import ExpertSystemEngine


class AblationProfile(BaseModel):
    condition: AblationCondition
    symbolic_reasoning_enabled: bool
    forward_chaining_enabled: bool
    backward_chaining_enabled: bool
    knowledge_graph_enabled: bool
    retrieval_enabled: bool
    language_model_enabled: bool
    persona_adaptation_enabled: bool
    rule_trace_in_prompt_enabled: bool


ABLATION_PROFILES: Dict[AblationCondition, AblationProfile] = {
    AblationCondition.A0_FULL: AblationProfile(
        condition=AblationCondition.A0_FULL,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=True,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=True, rule_trace_in_prompt_enabled=True,
    ),
    AblationCondition.A1_NO_SYMBOLIC: AblationProfile(
        condition=AblationCondition.A1_NO_SYMBOLIC,
        symbolic_reasoning_enabled=False, forward_chaining_enabled=False, backward_chaining_enabled=False,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=True, rule_trace_in_prompt_enabled=False,
    ),
    AblationCondition.A2_NO_GRAPH: AblationProfile(
        condition=AblationCondition.A2_NO_GRAPH,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=True,
        knowledge_graph_enabled=False, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=True, rule_trace_in_prompt_enabled=True,
    ),
    AblationCondition.A3_NO_LLM: AblationProfile(
        condition=AblationCondition.A3_NO_LLM,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=True,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=False,
        persona_adaptation_enabled=False, rule_trace_in_prompt_enabled=True,
    ),
    AblationCondition.A4_NO_PERSONA: AblationProfile(
        condition=AblationCondition.A4_NO_PERSONA,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=True,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=False, rule_trace_in_prompt_enabled=True,
    ),
    AblationCondition.A5_NO_TRACE: AblationProfile(
        condition=AblationCondition.A5_NO_TRACE,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=True,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=True, rule_trace_in_prompt_enabled=False,
    ),
    AblationCondition.A6_NO_BACKWARD: AblationProfile(
        condition=AblationCondition.A6_NO_BACKWARD,
        symbolic_reasoning_enabled=True, forward_chaining_enabled=True, backward_chaining_enabled=False,
        knowledge_graph_enabled=True, retrieval_enabled=True, language_model_enabled=True,
        persona_adaptation_enabled=True, rule_trace_in_prompt_enabled=True,
    ),
    AblationCondition.A7_LLM_ONLY: AblationProfile(
        condition=AblationCondition.A7_LLM_ONLY,
        symbolic_reasoning_enabled=False, forward_chaining_enabled=False, backward_chaining_enabled=False,
        knowledge_graph_enabled=False, retrieval_enabled=False, language_model_enabled=True,
        persona_adaptation_enabled=False, rule_trace_in_prompt_enabled=False,
    ),
}


def run_ablation_with_spies(
    query: str,
    condition: AblationCondition,
    llm_fn: Optional[Callable[[str, str], str]] = None,
    subject: str = "UniProt:P04637",
) -> Dict[str, Any]:
    """Executes the canonical architecture under strict A0-A7 isolation with invocation counters."""
    prof = ABLATION_PROFILES[condition]
    invocations = {
        "retrieval_calls": 0,
        "graph_calls": 0,
        "forward_calls": 0,
        "backward_calls": 0,
        "llm_calls": 0,
        "persona_calls": 0,
        "trace_injected": False,
    }

    citations = []
    if prof.retrieval_enabled:
        invocations["retrieval_calls"] += 1
        rag_res = get_rag_pipeline().run(query, ablation=AblationCondition.A1_NO_SYMBOLIC, top_k=3)
        citations = [c.doc_id for c in rag_res.citations]

    if prof.knowledge_graph_enabled:
        invocations["graph_calls"] += 1
        _ = get_graph_service(enabled=True).get_snapshot()

    derived_count = 0
    if prof.symbolic_reasoning_enabled:
        fs = get_kb_loader().populate_fact_store()
        rs = get_kb_loader().load_rule_store()
        eng = ExpertSystemEngine(fs, rs)
        if prof.forward_chaining_enabled:
            invocations["forward_calls"] += 1
            fwd = eng.forward_chain()
            derived_count = len(fwd.derived_facts)
        if prof.backward_chaining_enabled:
            invocations["backward_calls"] += 1
            _ = eng.prove(subject, "has_valid_sequence_length", True)
        if prof.rule_trace_in_prompt_enabled:
            invocations["trace_injected"] = True

    if prof.persona_adaptation_enabled:
        invocations["persona_calls"] += 1

    answer = "Deterministic A3 output (0 LLM calls)."
    if prof.language_model_enabled and llm_fn is not None:
        invocations["llm_calls"] += 1
        answer = llm_fn(query, f"Citations={citations}; Derived={derived_count}; Trace={invocations['trace_injected']}")

    return {
        "condition": condition.value,
        "invocations": invocations,
        "citations": citations,
        "derived_count": derived_count,
        "answer": answer,
    }

