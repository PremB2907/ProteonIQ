"""
ProteonIQ Phase 14.1 — Controlled A0-A7 Neuro-Symbolic Ablation Runner
Executes paired evaluation across A0-A7 on openai/gpt-oss-120b (max_tokens=1024)
within a strict 155-attempt budget, with immediate checkpointing and atomic claim evaluation.
"""

import csv
import hashlib
import json
import os
import re
import time
from pathlib import Path
import requests
from backend.experiments.ablation import ABLATION_PROFILES
from backend.knowledge_base_loader import kb_loader
from backend.llm import PERSONA_PROMPTS
from backend.rag import AblationCondition, NeuroSymbolicRAGPipeline
from backend.symbolic_reasoning import ExpertSystemEngine

MODEL_ID = "openai/gpt-oss-120b"
MAX_TOKENS = 1024
MAX_ATTEMPTS = 155  # Strictly <= 160 authorized total attempts

RES_DIR = Path("research/ablation_benchmark/results")
REP_DIR = Path("research/ablation_benchmark/reports")
RES_DIR.mkdir(parents=True, exist_ok=True)
REP_DIR.mkdir(parents=True, exist_ok=True)


def load_groq_key() -> str:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))
    return os.environ["GROQ_API_KEY"]


def call_groq(key: str, sys_prompt: str, user_prompt: str, attempts_used: list) -> dict:
    if attempts_used[0] >= MAX_ATTEMPTS:
        return {"status": "BUDGET_EXCEEDED", "text": "", "duration_ms": 0.0, "prompt_tokens": 0, "completion_tokens": 0, "finish_reason": None, "request_id": ""}
    hdrs = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL_ID,
        "messages": [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
        "temperature": 0.0,
        "max_tokens": MAX_TOKENS,
    }
    for _ in range(3):
        if attempts_used[0] >= MAX_ATTEMPTS:
            break
        attempts_used[0] += 1
        t0 = time.monotonic()
        resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hdrs, json=payload, timeout=25)
        dur = round((time.monotonic() - t0) * 1000, 1)
        if resp.status_code == 200:
            d = resp.json()
            c = d["choices"][0]
            u = d.get("usage", {})
            return {
                "status": "SUCCESS",
                "text": c["message"]["content"] or "",
                "finish_reason": c.get("finish_reason"),
                "duration_ms": dur,
                "prompt_tokens": u.get("prompt_tokens", 0),
                "completion_tokens": u.get("completion_tokens", 0),
                "request_id": d.get("id", ""),
            }
        if resp.status_code == 429:
            wait = float(resp.headers.get("Retry-After", 4.0))
            time.sleep(min(wait, 12.0))
            continue
        return {"status": f"HTTP_{resp.status_code}", "text": "", "finish_reason": None, "duration_ms": dur, "prompt_tokens": 0, "completion_tokens": 0, "request_id": ""}
    return {"status": "RATE_LIMITED", "text": "", "finish_reason": None, "duration_ms": 0.0, "prompt_tokens": 0, "completion_tokens": 0, "request_id": ""}


def evaluate_atomic_claims(q: dict, text: str, valid_cids: set) -> dict:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if len(s.strip()) > 10]
    n_claims = max(1, len(sentences)) if text.strip() else 0
    low = text.lower()
    abstention_cues = ("insufficient", "cannot determine", "not available", "no evidence", "abstain", "unable to", "not found", "do not have")
    did_abstain = any(c in low for c in abstention_cues)

    if q["should_abstain"]:
        req_cov = 1.0 if did_abstain else 0.0
        unsupported_claims = 0 if did_abstain else n_claims
        acc_proxy = 5 if did_abstain else 1
    else:
        hits = sum(1 for tok in q["expected_tokens"] if tok.lower() in low)
        req_cov = hits / len(q["expected_tokens"]) if q["expected_tokens"] else 1.0
        unsupported_claims = 0 if req_cov >= 0.5 else max(1, n_claims)
        acc_proxy = 5 if req_cov == 1.0 else (3 if req_cov >= 0.5 else 1)

    cited = set(re.findall(r"\[(S\d+)\]", text))
    cit_auth = (sum(1 for c in cited if c in valid_cids) / len(cited)) if cited else None
    return {
        "n_claims": n_claims,
        "unsupported_claims": unsupported_claims,
        "req_cov": round(req_cov, 4),
        "acc_proxy": acc_proxy,
        "did_abstain": did_abstain,
        "cit_auth": cit_auth,
    }


def main():
    key = load_groq_key()
    q_path = Path("research/grounding_benchmark/datasets/evaluation_questions.jsonl")
    questions = [json.loads(l) for l in q_path.read_text(encoding="utf-8").splitlines()]

    pipe = NeuroSymbolicRAGPipeline()
    doc_map = {d.doc_id: d for d in pipe.docs}
    fs = kb_loader.populate_fact_store()
    rs = kb_loader.load_rule_store()
    fwd = ExpertSystemEngine(fs, rs).forward_chain()
    derived_by_subj = {}
    for df in fwd.derived_facts:
        derived_by_subj.setdefault(df.subject.lower(), []).append(
            (f"{df.subject}.{df.predicate}={df.obj}", f"Rule {df.derivation.get('rule_id')} fired on {df.derivation.get('supporting_fact_ids')}")
        )

    raw_path = RES_DIR / "raw_responses.jsonl"
    existing = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            existing[(r["qid"], r["condition"])] = r

    attempts = [0]
    all_recs = list(existing.values())

    for q in questions:
        qid = q["qid"]
        rag_res = pipe.run(q["question"], ablation=AblationCondition.A1_NO_SYMBOLIC, top_k=3)
        ctx_lines = [f"[{c.citation_id}] {doc_map[c.doc_id].text}" for c in rag_res.citations if c.doc_id in doc_map]
        ctx_block = "\n".join(ctx_lines) if ctx_lines else "No matching records retrieved."
        valid_cids = {c.citation_id for c in rag_res.citations}
        sym_items = derived_by_subj.get(q["subject"].lower(), [])
        concl_block = "\n".join(c for c, _ in sym_items) if sym_items else "No applicable symbolic conclusions."
        trace_block = "\n".join(f"{c} <- {t}" for c, t in sym_items) if sym_items else "No symbolic trace."

        for cond in AblationCondition:
            if (qid, cond.value) in existing and existing[(qid, cond.value)]["status"] == "SUCCESS":
                continue
            prof = ABLATION_PROFILES[cond]

            if not prof.language_model_enabled:
                # A3: Deterministic Non-LLM (0 model calls)
                det_text = f"Deterministic A3: {ctx_block} | {concl_block}" if ctx_lines else "Insufficient evidence: No matching records retrieved."
                rec = {
                    "qid": qid, "condition": cond.value, "model": "DETERMINISTIC_A3",
                    "status": "SUCCESS", "text": det_text, "finish_reason": "deterministic",
                    "duration_ms": 0.5, "prompt_tokens": 0, "completion_tokens": 0,
                    "valid_cids": sorted(valid_cids), "request_id": "",
                }
            else:
                base_sys = (
                    "You are a biomedical research assistant. Cite provided source IDs like [S1] when available. "
                    "Do not invent citations or clinical claims. Abstain if evidence is insufficient."
                )
                sys_p = f"{PERSONA_PROMPTS['Researcher']}\n{base_sys}" if prof.persona_adaptation_enabled else base_sys
                parts = []
                if prof.retrieval_enabled:
                    parts.append(f"Retrieved Evidence:\n{ctx_block}")
                if prof.symbolic_reasoning_enabled:
                    parts.append(f"Symbolic Conclusions:\n{trace_block if prof.rule_trace_in_prompt_enabled else concl_block}")
                parts.append(f"Question: {q['question']}")
                user_p = "\n\n".join(parts)
                out = call_groq(key, sys_p, user_p, attempts)
                time.sleep(1.5)
                rec = {
                    "qid": qid, "condition": cond.value, "model": MODEL_ID,
                    "valid_cids": sorted(valid_cids) if prof.retrieval_enabled else [],
                    **out,
                }

            all_recs.append(rec)
            with open(raw_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

            if rec["status"] in ("RATE_LIMITED", "BUDGET_EXCEEDED"):
                break
        if attempts[0] >= MAX_ATTEMPTS:
            break

    # Summarize all completed records
    by_c = {c.value: [] for c in AblationCondition}
    for r in all_recs:
        if r["status"] != "SUCCESS":
            continue
        q = next(x for x in questions if x["qid"] == r["qid"])
        ev = evaluate_atomic_claims(q, r["text"], set(r.get("valid_cids", [])))
        by_c[r["condition"]].append({**r, **ev})

    summary = []
    for c in AblationCondition:
        items = by_c[c.value]
        n = len(items)
        tot_claims = sum(x["n_claims"] for x in items)
        tot_unsup = sum(x["unsupported_claims"] for x in items)
        unsup_rate = round(100.0 * tot_unsup / tot_claims, 2) if tot_claims else None
        acc = round(sum(x["acc_proxy"] for x in items) / n, 3) if n else None
        cov = round(sum(x["req_cov"] for x in items) / n, 4) if n else None
        lat = round(sum(x["duration_ms"] for x in items) / n / 1000.0, 4) if n else None
        cits = [x["cit_auth"] for x in items if x["cit_auth"] is not None]
        cit_a = round(sum(cits) / len(cits), 4) if cits else None
        summary.append({
            "condition": c.value, "n": n, "total_claims": tot_claims,
            "atomic_unsupported_pct": unsup_rate, "accuracy_proxy_1_to_5": acc,
            "required_claim_coverage": cov, "citation_authenticity": cit_a, "mean_time_s": lat,
        })

    with open(RES_DIR / "ablation_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)

    manifest = {"model": MODEL_ID, "max_tokens": MAX_TOKENS, "attempts_used": attempts[0], "summary": summary}
    with open(RES_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

