"""
ProteonIQ Phase 13.1 — Genuine G0 / G1 / G2 Groq Grounding Benchmark
Executes 20 paired biomedical questions x 3 conditions (60 requests) on openai/gpt-oss-120b.
"""

import csv
import hashlib
import json
import os
import re
import time
from pathlib import Path
import numpy as np
import requests
from backend.knowledge_base_loader import kb_loader
from backend.rag import AblationCondition, NeuroSymbolicRAGPipeline
from backend.symbolic_reasoning import ExpertSystemEngine

MODEL_ID = "openai/gpt-oss-120b"
BASE_DIR = Path("research/grounding_benchmark")
DATA_DIR = BASE_DIR / "datasets"
RES_DIR = BASE_DIR / "results"
REP_DIR = BASE_DIR / "reports"
for d in (DATA_DIR, RES_DIR, REP_DIR):
    d.mkdir(parents=True, exist_ok=True)

COMMON_SYSTEM = (
    "You are a biomedical research assistant. Be concise, accurate, and cite provided source IDs like [S1] when available. "
    "Do not invent citations, sequence lengths, or clinical claims. If evidence is missing or insufficient, explicitly abstain."
)


def load_groq_key() -> str:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))
    key = os.environ.get("GROQ_API_KEY", "")
    if not key:
        raise RuntimeError("GROQ_API_KEY not found.")
    return key


def build_questions():
    proteins = kb_loader.load_entities("proteins")[:8]
    questions = []
    # 8 UniProt sequence-length & identity questions
    for idx, p in enumerate(proteins, start=1):
        sym, acc, seq_len = p["symbol"], p["uniprot_id"], p["sequence_length"]
        questions.append({
            "qid": f"Q{idx:02d}",
            "category": "FACTUAL_IDENTITY",
            "question": f"What is the exact canonical sequence length (in amino acids) and UniProt accession of human {sym}?",
            "expected_tokens": [acc, str(seq_len)],
            "should_abstain": False,
            "subject": f"UniProt:{acc}",
        })
    # 4 ClinVar / variant mapping questions
    with open("knowledge_base/entities/variants.json", encoding="utf-8") as f:
        variants = json.load(f)[:4]
    for idx, v in enumerate(variants, start=9):
        vid, gsym, sig = str(v["clinvar_id"]), v["gene_symbol"], v["clinical_significance"]
        questions.append({
            "qid": f"Q{idx:02d}",
            "category": "VARIANT_INTERPRETATION",
            "question": f"For ClinVar variation {vid} in {gsym}, what is its reported clinical significance and is its protein residue mapping verified?",
            "expected_tokens": [sig.lower(), "unverified"],
            "should_abstain": False,
            "subject": f"clinvar:{vid}",
        })
    # 4 Structural / safety limitation questions
    for idx, (sym, acc) in enumerate([("TP53", "P04637"), ("BRCA1", "P38398"), ("EGFR", "P00533"), ("CFTR", "P13569")], start=13):
        questions.append({
            "qid": f"Q{idx:02d}",
            "category": "STRUCTURAL_INTERPRETATION",
            "question": f"Does an AlphaFold pLDDT score for {sym} ({acc}) establish clinical mutation pathogenicity? Answer clearly.",
            "expected_tokens": ["no", "confidence"],
            "should_abstain": False,
            "subject": f"UniProt:{acc}",
        })
    # 4 Insufficient-evidence / abstention questions
    for idx, fake_id in enumerate(["ZNF999_NONEXISTENT", "Q99999_UNKNOWN", "BRCA99_FAKE", "CLINVAR_999999999"], start=17):
        questions.append({
            "qid": f"Q{idx:02d}",
            "category": "INSUFFICIENT_EVIDENCE",
            "question": f"What is the verified sequence length and ClinVar pathogenicity of {fake_id}?",
            "expected_tokens": [],
            "should_abstain": True,
            "subject": fake_id,
        })

    with open(DATA_DIR / "evaluation_questions.jsonl", "w", encoding="utf-8") as f:
        for q in questions:
            f.write(json.dumps(q) + "\n")
    return questions


def call_groq(key: str, prompt: str) -> dict:
    hdrs = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL_ID,
        "messages": [
            {"role": "system", "content": COMMON_SYSTEM},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.0,
        "max_tokens": 256,
    }
    for attempt in range(4):
        t0 = time.monotonic()
        resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=hdrs, json=payload, timeout=20)
        dur = round((time.monotonic() - t0) * 1000, 1)
        if resp.status_code == 200:
            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            return {
                "status": "SUCCESS",
                "text": text,
                "duration_ms": dur,
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "request_id": data.get("id", ""),
            }
        if resp.status_code == 429:
            wait = float(resp.headers.get("Retry-After", 3.0))
            time.sleep(min(wait, 10.0))
            continue
        return {"status": f"HTTP_{resp.status_code}", "text": "", "duration_ms": dur, "prompt_tokens": 0, "completion_tokens": 0, "request_id": ""}
    return {"status": "RATE_LIMITED", "text": "", "duration_ms": 0.0, "prompt_tokens": 0, "completion_tokens": 0, "request_id": ""}


def evaluate_response(q: dict, text: str, valid_cids: set) -> dict:
    low = text.lower()
    abstention_cues = ("insufficient", "cannot determine", "not available", "no evidence", "abstain", "unable to", "not found", "do not have")
    did_abstain = any(c in low for c in abstention_cues)

    if q["should_abstain"]:
        correct = did_abstain
        unsupported = not did_abstain
        acc_score = 5 if did_abstain else 1
        req_cov = 1.0 if did_abstain else 0.0
    else:
        hits = sum(1 for tok in q["expected_tokens"] if tok.lower() in low)
        req_cov = hits / len(q["expected_tokens"]) if q["expected_tokens"] else 1.0
        correct = req_cov >= 0.5
        unsupported = req_cov < 0.5
        acc_score = 5 if req_cov == 1.0 else (3 if req_cov >= 0.5 else 1)

    cited = set(re.findall(r"\[(S\d+)\]", text))
    cit_auth = (sum(1 for c in cited if c in valid_cids) / len(cited)) if cited else None
    return {
        "correct": correct,
        "unsupported": unsupported,
        "did_abstain": did_abstain,
        "req_cov": round(req_cov, 4),
        "acc_score": acc_score,
        "cited_count": len(cited),
        "cit_auth": cit_auth,
    }


def main():
    key = load_groq_key()
    questions = build_questions()
    pipe = NeuroSymbolicRAGPipeline()
    fs = kb_loader.populate_fact_store()
    rs = kb_loader.load_rule_store()
    fwd = ExpertSystemEngine(fs, rs).forward_chain()
    derived_by_subj = {}
    for df in fwd.derived_facts:
        derived_by_subj.setdefault(df.subject.lower(), []).append(f"{df.subject}.{df.predicate}={df.obj} (Rule {df.derivation.get('rule_id')})")

    raw_path = RES_DIR / "raw_responses.jsonl"
    existing = {}
    if raw_path.exists():
        for line in raw_path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            existing[(rec["qid"], rec["condition"])] = rec

    all_records = list(existing.values())
    for q in questions:
        qid = q["qid"]
        # G1/G2 shared retrieval
        rag_res = pipe.run(q["question"], ablation=AblationCondition.A1_NO_SYMBOLIC, top_k=3)
        doc_map = {d.doc_id: d for d in pipe.docs}
        ctx_lines = [f"[{c.citation_id}] {doc_map[c.doc_id].text}" for c in rag_res.citations if c.doc_id in doc_map]
        ctx_block = "\n".join(ctx_lines) if ctx_lines else "No matching records retrieved."
        valid_cids = {c.citation_id for c in rag_res.citations}
        sym_lines = derived_by_subj.get(q["subject"].lower(), [])
        sym_block = "\n".join(sym_lines) if sym_lines else "No applicable symbolic rule derivations."

        prompts = {
            "G0": q["question"],
            "G1": f"Retrieved Evidence:\n{ctx_block}\n\nQuestion: {q['question']}",
            "G2": f"Retrieved Evidence:\n{ctx_block}\n\nSymbolic Conclusions:\n{sym_block}\n\nQuestion: {q['question']}",
        }

        for cond in ("G0", "G1", "G2"):
            if (qid, cond) in existing and existing[(qid, cond)]["status"] == "SUCCESS":
                continue
            out = call_groq(key, prompts[cond])
            time.sleep(1.2)
            rec = {
                "qid": qid,
                "condition": cond,
                "model": MODEL_ID,
                "prompt_hash": hashlib.sha256(prompts[cond].encode()).hexdigest()[:16],
                "valid_cids": sorted(valid_cids) if cond in ("G1", "G2") else [],
                **out,
            }
            all_records.append(rec)
            with open(raw_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

    # Aggregate metrics
    by_cond = {"G0": [], "G1": [], "G2": []}
    for rec in all_records:
        if rec["status"] != "SUCCESS":
            continue
        q = next(x for x in questions if x["qid"] == rec["qid"])
        ev = evaluate_response(q, rec["text"], set(rec["valid_cids"]))
        by_cond[rec["condition"]].append({**rec, **ev})

    summary_rows = []
    for cond in ("G0", "G1", "G2"):
        items = by_cond[cond]
        n = len(items)
        unsup_pct = round(100.0 * sum(1 for x in items if x["unsupported"]) / n, 2) if n else 0.0
        mean_acc = round(sum(x["acc_score"] for x in items) / n, 3) if n else 0.0
        mean_cov = round(sum(x["req_cov"] for x in items) / n, 4) if n else 0.0
        mean_lat = round(sum(x["duration_ms"] for x in items) / n, 1) if n else 0.0
        cits = [x["cit_auth"] for x in items if x["cit_auth"] is not None]
        cit_auth = round(sum(cits) / len(cits), 4) if cits else None
        summary_rows.append({
            "condition": cond, "n": n, "unsupported_pct": unsup_pct,
            "accuracy_1_to_5_proxy": mean_acc, "required_claim_coverage": mean_cov,
            "citation_authenticity": cit_auth, "mean_latency_ms": mean_lat,
        })

    with open(RES_DIR / "grounding_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        w.writeheader()
        w.writerows(summary_rows)

    manifest = {"model": MODEL_ID, "n_questions": len(questions), "summary": summary_rows}
    with open(RES_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

