"""
ProteonIQ Phase 15 — Canonical Frozen-Data Statistical Analysis
Zero external API calls. Reproduces and audits all frozen experimental artifacts.
"""

import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import numpy as np
from research.mutation_benchmark.scripts.run_benchmark import compute_ap, compute_auroc

OUT_DIR = Path("research/statistical_analysis")
MAN_DIR = OUT_DIR / "manifests"
RES_DIR = OUT_DIR / "results"
REP_DIR = OUT_DIR / "reports"
for d in (MAN_DIR, RES_DIR, REP_DIR):
    d.mkdir(parents=True, exist_ok=True)


def exact_mcnemar_p(b: int, c: int) -> float:
    """Two-sided exact binomial test for McNemar discordant pairs (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p_one_tail = sum(math.comb(n, i) * (0.5 ** n) for i in range(k + 1))
    return round(min(1.0, 2.0 * p_one_tail), 6)


def holm_bonferroni(pvals: list) -> list:
    m = len(pvals)
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_idx, p) in enumerate(indexed):
        val = min(1.0, (m - rank) * p)
        running_max = max(running_max, val)
        adj[orig_idx] = round(running_max, 6)
    return adj


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def inventory_artifacts():
    rows = []
    for p in sorted(Path("research").rglob("*")):
        if p.is_file() and "statistical_analysis" not in p.parts:
            rows.append({
                "path": str(p),
                "size_bytes": p.stat().st_size,
                "sha256": sha256_file(p)[:16],
            })
    with open(MAN_DIR / "artifact_inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["path", "size_bytes", "sha256"])
        w.writeheader()
        w.writerows(rows)
    return rows


def analyze_mutation_benchmark():
    with open("research/mutation_benchmark/datasets/evaluation_features.csv", encoding="utf-8") as f:
        feats = list(csv.DictReader(f))
    with open("research/mutation_benchmark/datasets/evaluation_labels.csv", encoding="utf-8") as f:
        labels = {r["clinvar_id"]: int(r["label"]) for r in csv.DictReader(f)}

    y = np.array([labels[r["clinvar_id"]] for r in feats], dtype=int)
    proteins = [r["uniprot_id"] for r in feats]
    uniq_prots = sorted(set(proteins))
    g_scores = np.array([float(r["grantham"]) for r in feats])
    b_scores = np.array([float(r["neg_blosum62"]) for r in feats])
    p_scores = np.array([float(r["proteoniq_heuristic"]) for r in feats])

    # Protein-grouped bootstrap (8 clusters, 1000 resamples, seed=42)
    rng = np.random.default_rng(42)
    prot_to_idx = {pr: [i for i, p in enumerate(proteins) if p == pr] for pr in uniq_prots}
    diffs_gp = []
    for _ in range(1000):
        sampled = rng.choice(uniq_prots, size=len(uniq_prots), replace=True)
        idx = [i for pr in sampled for i in prot_to_idx[pr]]
        yt = y[idx]
        if len(np.unique(yt)) < 2:
            continue
        diffs_gp.append(compute_auroc(yt, g_scores[idx]) - compute_auroc(yt, p_scores[idx]))

    res = {
        "n": len(y),
        "n_proteins": len(uniq_prots),
        "grantham_auroc": round(compute_auroc(y, g_scores), 4),
        "proteoniq_auroc": round(compute_auroc(y, p_scores), 4),
        "neg_blosum62_auroc": round(compute_auroc(y, b_scores), 4),
        "diff_grantham_minus_proteoniq": round(compute_auroc(y, g_scores) - compute_auroc(y, p_scores), 4),
        "grouped_ci95_low": round(float(np.percentile(diffs_gp, 2.5)), 4),
        "grouped_ci95_high": round(float(np.percentile(diffs_gp, 97.5)), 4),
        "valid_grouped_resamples": len(diffs_gp),
    }
    with open(RES_DIR / "mutation_comparisons.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(res.keys()))
        w.writeheader()
        w.writerow(res)
    return res


def analyze_grounding_paired():
    q_path = Path("research/grounding_benchmark/datasets/evaluation_questions.jsonl")
    questions = {q["qid"]: q for q in (json.loads(l) for l in q_path.read_text(encoding="utf-8").splitlines())}
    raw = [json.loads(l) for l in Path("research/grounding_benchmark/results/raw_responses.jsonl").read_text(encoding="utf-8").splitlines()]

    passed = {}
    for r in raw:
        q = questions[r["qid"]]
        low = (r.get("text") or "").lower()
        if q["should_abstain"]:
            ok = any(c in low for c in ("insufficient", "cannot determine", "not available", "no evidence", "abstain", "unable to", "not found", "do not have"))
        else:
            hits = sum(1 for tok in q["expected_tokens"] if tok.lower() in low)
            ok = (hits / len(q["expected_tokens"])) >= 0.5
        passed[(r["qid"], r["condition"])] = ok

    pairs = [("G1", "G0"), ("G2", "G1"), ("G2", "G0")]
    comp_rows = []
    pvals = []
    for c_new, c_old in pairs:
        b = sum(1 for qid in questions if passed[(qid, c_new)] and not passed[(qid, c_old)])
        c = sum(1 for qid in questions if not passed[(qid, c_new)] and passed[(qid, c_old)])
        p = exact_mcnemar_p(b, c)
        pvals.append(p)
        comp_rows.append({"comparison": f"{c_new}_vs_{c_old}", "n": len(questions), "improved_b": b, "worsened_c": c, "mcnemar_p_unadj": p})

    adj = holm_bonferroni(pvals)
    for row, ap in zip(comp_rows, adj):
        row["holm_adjusted_p"] = ap

    with open(RES_DIR / "grounding_paired_comparisons.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(comp_rows[0].keys()))
        w.writeheader()
        w.writerows(comp_rows)
    return comp_rows


def analyze_ablation_missingness():
    q_path = Path("research/grounding_benchmark/datasets/evaluation_questions.jsonl")
    qids = [json.loads(l)["qid"] for l in q_path.read_text(encoding="utf-8").splitlines()]
    conds = ["A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7"]
    raw = [json.loads(l) for l in Path("research/ablation_benchmark/results/raw_responses.jsonl").read_text(encoding="utf-8").splitlines()]

    status_map = {}
    for r in raw:
        status_map[(r["qid"], r["condition"])] = r["status"]

    matrix_rows = []
    for qid in qids:
        row = {"qid": qid}
        for c in conds:
            row[c] = status_map.get((qid, c), "NOT_ATTEMPTED")
        matrix_rows.append(row)

    with open(RES_DIR / "ablation_missingness_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["qid"] + conds)
        w.writeheader()
        w.writerows(matrix_rows)

    complete_all = sum(1 for r in matrix_rows if all(r[c] == "SUCCESS" for c in conds))
    return {"total_questions": len(qids), "complete_8cond_cases": complete_all, "raw_records": len(raw)}


def main():
    inv = inventory_artifacts()
    mut = analyze_mutation_benchmark()
    grd = analyze_grounding_paired()
    abl = analyze_ablation_missingness()

    claims = [
        {"claim_id": "CLM-01", "claim": "Symbolic reasoning engine achieves 1.00 accuracy on Track A (n=200) and Track B (n=64).", "status": "FORMAL_LOGIC_VERIFIED"},
        {"claim_id": "CLM-02", "claim": "Grantham (AUROC 0.7688) outperforms ProteonIQ heuristic (0.6759) on n=34 ClinVar missense variants.", "status": "EXPLORATORY"},
        {"claim_id": "CLM-03", "claim": "Retrieved + symbolic context reduces G0 required-token failure rate from 80% to 60% (n=20).", "status": "EXPLORATORY_PILOT"},
        {"claim_id": "CLM-04", "claim": "Human clarity, learning gain, and SUS scores.", "status": "NOT_EVALUATED"},
    ]
    with open(RES_DIR / "scientific_claim_register.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["claim_id", "claim", "status"])
        w.writeheader()
        w.writerows(claims)

    manifest = {
        "zero_new_api_calls": True,
        "artifact_count": len(inv),
        "mutation_comparison": mut,
        "grounding_paired": grd,
        "ablation_missingness": abl,
    }
    man_hash = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()[:16]
    manifest["deterministic_hash"] = man_hash
    with open(RES_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

