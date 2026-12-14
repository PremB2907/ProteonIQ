"""
Acquires an independent ClinVar missense benchmark dataset (disjoint from KB genes),
validates against UniProtKB canonical sequences, and evaluates Grantham, -BLOSUM62,
and ProteonIQ Physicochemical Heuristic.
"""

import csv
import hashlib
import json
import re
import time
from pathlib import Path
import numpy as np
from backend.config import config
from backend.http_client import http_client
from backend.uniprot import uniprot_client
from backend.variants.physicochemical import AA3_TO_1, blosum62_score, grantham_distance
from backend.mutation_engine import MutationSimulatorEngine

P_HGVS_RE = re.compile(r"\(p\.([A-Za-z]{3})(\d+)([A-Za-z]{3})\)")
CFG_PATH = Path("research/mutation_benchmark/configs/primary_protocol.json")
DATA_DIR = Path("research/mutation_benchmark/datasets")
RES_DIR = Path("research/mutation_benchmark/results")
DATA_DIR.mkdir(parents=True, exist_ok=True)
RES_DIR.mkdir(parents=True, exist_ok=True)


def compute_auroc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    wins = 0.0
    for p in pos:
        wins += np.sum(p > neg) + 0.5 * np.sum(p == neg)
    return float(wins / (len(pos) * len(neg)))


def compute_ap(y_true: np.ndarray, y_score: np.ndarray) -> float:
    order = np.argsort(-y_score, kind="mergesort")
    y_sorted = y_true[order]
    n_pos = int(np.sum(y_true))
    if n_pos == 0:
        return float("nan")
    tp = np.cumsum(y_sorted == 1)
    precisions = tp / np.arange(1, len(y_sorted) + 1)
    return float(np.sum(precisions[y_sorted == 1]) / n_pos)


def bootstrap_ci(y_true: np.ndarray, y_score: np.ndarray, metric_fn, n_boot: int = 1000, seed: int = 42):
    rng = np.random.default_rng(seed)
    n = len(y_true)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yt, ys = y_true[idx], y_score[idx]
        if len(np.unique(yt)) < 2:
            continue
        vals.append(metric_fn(yt, ys))
    if not vals:
        return None, None
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def main():
    with open(CFG_PATH, encoding="utf-8") as f:
        cfg = json.load(f)

    # Load KB variant IDs for exclusion
    with open("knowledge_base/entities/variants.json", encoding="utf-8") as f:
        dev_ids = {str(v["clinvar_id"]) for v in json.load(f)}

    rows = []
    seen_subs = set()

    for gene, acc in cfg["independent_genes"]:
        up = uniprot_client.fetch_by_accession(acc)
        if not up or not up.get("sequence"):
            continue
        seq = up["sequence"]

        for label_val, prop_q in [(1, '"clinsig pathogenic"[Properties]'), (0, '"clinsig benign"[Properties]')]:
            term = f"{gene}[gene] AND {prop_q}"
            st, data, _, _ = http_client.get_json(
                "ClinVarBench", config.pubmed_esearch_url,
                params={"db": "clinvar", "term": term, "retmode": "json", "retmax": 40},
            )
            time.sleep(0.35)
            if st.value != "SUCCESS" or not data:
                continue
            ids = [i for i in data.get("esearchresult", {}).get("idlist", []) if str(i) not in dev_ids]
            if not ids:
                continue
            st2, sdata, _, _ = http_client.get_json(
                "ClinVarBench", config.pubmed_esummary_url,
                params={"db": "clinvar", "id": ",".join(ids), "retmode": "json"},
            )
            time.sleep(0.35)
            if st2.value != "SUCCESS" or not sdata:
                continue
            rmap = sdata.get("result", {})
            for vid in ids:
                doc = rmap.get(vid)
                if not isinstance(doc, dict):
                    continue
                title = doc.get("title", "")
                m = P_HGVS_RE.search(title)
                if not m:
                    continue
                wt3, pos_s, mut3 = m.group(1).upper(), m.group(2), m.group(3).upper()
                if wt3 not in AA3_TO_1 or mut3 not in AA3_TO_1:
                    continue
                wt1, mut1, pos = AA3_TO_1[wt3], AA3_TO_1[mut3], int(pos_s)
                if wt1 == mut1 or pos < 1 or pos > len(seq) or seq[pos - 1].upper() != wt1:
                    continue
                sub_key = (acc, wt1, pos, mut1)
                if sub_key in seen_subs:
                    continue
                seen_subs.add(sub_key)

                gd = grantham_distance(wt1, mut1)
                b62 = blosum62_score(wt1, mut1)
                heur = MutationSimulatorEngine.simulate_mutation(gene, pos, wt1, mut1, reference_sequence=seq)
                if gd is None or b62 is None or not heur.get("valid"):
                    continue

                rows.append({
                    "clinvar_id": str(vid),
                    "gene": gene,
                    "uniprot_id": acc,
                    "substitution": f"{wt1}{pos}{mut1}",
                    "wt_aa": wt1,
                    "position": pos,
                    "mut_aa": mut1,
                    "label": label_val,
                    "grantham": gd,
                    "neg_blosum62": -b62,
                    "proteoniq_heuristic": heur["physicochemical_change_score"],
                })

    if not rows:
        print("NO_ELIGIBLE_VARIANTS_FOUND")
        return

    with open(DATA_DIR / "evaluation_features.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["clinvar_id", "gene", "uniprot_id", "substitution", "wt_aa", "position", "mut_aa", "grantham", "neg_blosum62", "proteoniq_heuristic"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})

    with open(DATA_DIR / "evaluation_labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["clinvar_id", "label"])
        w.writeheader()
        for r in rows:
            w.writerow({"clinvar_id": r["clinvar_id"], "label": r["label"]})

    y_true = np.array([r["label"] for r in rows], dtype=int)
    metrics_rows = []
    for name, col in [("Grantham", "grantham"), ("Neg_BLOSUM62", "neg_blosum62"), ("ProteonIQ_Heuristic", "proteoniq_heuristic")]:
        y_score = np.array([r[col] for r in rows], dtype=float)
        auroc = compute_auroc(y_true, y_score)
        ap = compute_ap(y_true, y_score)
        lo, hi = bootstrap_ci(y_true, y_score, compute_auroc, cfg["bootstrap_resamples"], cfg["random_seed"])
        metrics_rows.append({
            "method": name,
            "n_total": len(rows),
            "n_pos": int(np.sum(y_true == 1)),
            "n_neg": int(np.sum(y_true == 0)),
            "n_proteins": len({r["uniprot_id"] for r in rows}),
            "coverage": 1.0,
            "auroc": round(auroc, 4),
            "auroc_ci95_low": round(lo, 4) if lo is not None else None,
            "auroc_ci95_high": round(hi, 4) if hi is not None else None,
            "average_precision": round(ap, 4),
        })

    with open(RES_DIR / "classification_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics_rows[0].keys()))
        w.writeheader()
        w.writerows(metrics_rows)

    d_hash = hashlib.sha256(json.dumps([r["clinvar_id"] for r in rows]).encode()).hexdigest()[:16]
    manifest = {
        "dataset_hash": d_hash,
        "n_total": len(rows),
        "n_pos": int(np.sum(y_true == 1)),
        "n_neg": int(np.sum(y_true == 0)),
        "n_proteins": len({r["uniprot_id"] for r in rows}),
        "metrics": metrics_rows,
    }
    with open(RES_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

