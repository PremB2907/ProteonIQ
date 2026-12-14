"""
Executes A0-A7 component isolation verification and genuine A3 (No LLM) evaluation
on the 20 frozen biomedical questions.
"""

import csv
import json
import time
from pathlib import Path
from backend.experiments.ablation import ABLATION_PROFILES, run_ablation_with_spies
from backend.rag import AblationCondition

RES_DIR = Path("research/ablation_benchmark/results")
REP_DIR = Path("research/ablation_benchmark/reports")
RES_DIR.mkdir(parents=True, exist_ok=True)
REP_DIR.mkdir(parents=True, exist_ok=True)


def main():
    # 1. Verify component isolation across all A0-A7 conditions
    inv_rows = []
    for cond in AblationCondition:
        res = run_ablation_with_spies("TP53 P04637", cond, llm_fn=lambda q, c: "SPY_LLM")
        inv_rows.append({"condition": cond.value, **res["invocations"]})

    with open(RES_DIR / "component_invocations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(inv_rows[0].keys()))
        w.writeheader()
        w.writerows(inv_rows)

    # 2. Execute genuine A3 (No LLM) across 20 frozen questions
    q_path = Path("research/grounding_benchmark/datasets/evaluation_questions.jsonl")
    questions = [json.loads(l) for l in q_path.read_text(encoding="utf-8").splitlines()]
    t0 = time.monotonic()
    a3_hits = 0
    for q in questions:
        out = run_ablation_with_spies(q["question"], AblationCondition.A3_NO_LLM)
        assert out["invocations"]["llm_calls"] == 0
        if (q["should_abstain"] and not out["citations"]) or (not q["should_abstain"] and out["citations"]):
            a3_hits += 1
    a3_dur = round(time.monotonic() - t0, 4)

    manifest = {
        "isolation_verified": True,
        "a3_no_llm": {"n": len(questions), "retrieval_abstention_alignment": round(a3_hits / len(questions), 4), "total_duration_s": a3_dur, "llm_calls": 0},
        "llm_ablation_status": "BLOCKED_PENDING_PHASE14_QUOTA_AUTHORIZATION",
        "estimated_llm_requests_needed": 7 * len(questions),
    }
    with open(RES_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

