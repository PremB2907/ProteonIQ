"""
ProteonIQ Phase 13 G0 / G1 / G2 Grounding Benchmark Harness.
Enforces strict G0, G1, G2 context isolation and computes claim-level grounding metrics.
"""

import json
from pathlib import Path
from typing import Dict, List
from backend.rag import AblationCondition, NeuroSymbolicRAGPipeline


def build_prompt_for_condition(condition: str, question: str, pipe: NeuroSymbolicRAGPipeline) -> Dict[str, object]:
    """Builds strictly isolated prompts for G0, G1, and G2."""
    if condition == "G0":
        return {"condition": "G0", "question": question, "retrieved_docs": [], "symbolic_trace": False}
    if condition == "G1":
        res = pipe.run(question, ablation=AblationCondition.A1_NO_SYMBOLIC)
        return {
            "condition": "G1",
            "question": question,
            "retrieved_docs": [c.doc_id for c in res.citations],
            "symbolic_trace": False,
        }
    if condition == "G2":
        res = pipe.run(question, ablation=AblationCondition.A0_FULL)
        return {
            "condition": "G2",
            "question": question,
            "retrieved_docs": [c.doc_id for c in res.citations],
            "symbolic_trace": res.symbolic_trace_used,
        }
    raise ValueError(f"Unknown condition: {condition}")


def compute_grounding_rates(claim_statuses: List[str]) -> Dict[str, float]:
    n = len(claim_statuses)
    if n == 0:
        return {"n_claims": 0, "supported_rate": 0.0, "unsupported_rate": 0.0, "contradicted_rate": 0.0}
    sup = sum(1 for s in claim_statuses if s == "SUPPORTED")
    unsup = sum(1 for s in claim_statuses if s == "UNSUPPORTED_BY_REFERENCE_EVIDENCE")
    contra = sum(1 for s in claim_statuses if s == "CONTRADICTED")
    return {
        "n_claims": n,
        "supported_rate": round(sup / n, 4),
        "unsupported_rate": round(unsup / n, 4),
        "contradicted_rate": round(contra / n, 4),
    }

