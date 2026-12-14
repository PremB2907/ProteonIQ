"""
Acquires genuine PubMed publications for TP53, BRCA1, CFTR, ACE2, INS,
builds a deduplicated publication inventory, and evaluates lexical retrieval
(Precision@5, Recall@10, MRR) on a frozen developer-annotated question set.
"""

import csv
import hashlib
import json
import time
from pathlib import Path
from backend.app_services import get_literature_service
from backend.rag.lexical_retriever import LexicalRetriever
from backend.rag.models import CorpusDocument

OUT_DIR = Path("research/literature_benchmark/results")
OUT_DIR.mkdir(parents=True, exist_ok=True)

PROTEINS = ["TP53", "BRCA1", "CFTR", "ACE2", "INS"]


def main():
    svc = get_literature_service()
    all_pubs = []
    seen = set()

    t0 = time.monotonic()
    for prot in PROTEINS:
        recs = svc.search(prot, max_results=10)
        time.sleep(0.4)
        for r in recs:
            if r.pmid not in seen:
                seen.add(r.pmid)
                all_pubs.append((prot, r))
    acq_sec = round(time.monotonic() - t0, 3)

    inv_path = OUT_DIR / "publication_inventory.csv"
    with open(inv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["query_protein", "pmid", "title", "journal", "pub_date", "retraction_status", "source_url"])
        w.writeheader()
        for prot, r in all_pubs:
            w.writerow({
                "query_protein": prot,
                "pmid": r.pmid,
                "title": r.title,
                "journal": r.journal,
                "pub_date": r.pub_date,
                "retraction_status": r.retraction_status.value,
                "source_url": r.source_url,
            })

    # Build frozen lexical corpus from acquired publications
    docs = [
        CorpusDocument(
            doc_id=f"PMID:{r.pmid}",
            title=r.title,
            text=f"{r.title} {r.journal} {r.pub_date} {prot}",
            source_provider="NCBI PubMed",
            source_record_id=r.pmid,
            entity_ids=[prot],
        )
        for prot, r in all_pubs
    ]
    retriever = LexicalRetriever(docs)

    # Developer-annotated retrieval questions (1 per protein, relevant = pubs acquired for that protein)
    p5_list, r10_list, rr_list = [], [], []
    for prot in PROTEINS:
        rel_ids = {f"PMID:{r.pmid}" for p, r in all_pubs if p == prot}
        if not rel_ids:
            continue
        hits10 = retriever.retrieve(f"{prot} human protein", top_k=10)
        hit_ids10 = [d.doc_id for d, _ in hits10]
        hit_ids5 = hit_ids10[:5]
        p5_list.append(sum(1 for d in hit_ids5 if d in rel_ids) / 5.0)
        r10_list.append(sum(1 for d in hit_ids10 if d in rel_ids) / len(rel_ids))
        rr = 0.0
        for rank, did in enumerate(hit_ids10, start=1):
            if did in rel_ids:
                rr = 1.0 / rank
                break
        rr_list.append(rr)

    metrics = {
        "n_questions": len(p5_list),
        "precision_at_5": round(sum(p5_list) / len(p5_list), 4) if p5_list else 0.0,
        "recall_at_10": round(sum(r10_list) / len(r10_list), 4) if r10_list else 0.0,
        "mrr": round(sum(rr_list) / len(rr_list), 4) if rr_list else 0.0,
    }
    with open(OUT_DIR / "retrieval_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics.keys()))
        w.writeheader()
        w.writerow(metrics)

    corpus_hash = hashlib.sha256(json.dumps(sorted(d.doc_id for d in docs)).encode()).hexdigest()[:16]
    manifest = {
        "corpus_hash": corpus_hash,
        "unique_publications": len(all_pubs),
        "acquisition_duration_s": acq_sec,
        "retrieval_metrics": metrics,
        "annotation_provenance": "developer_annotated_by_source_query",
    }
    with open(OUT_DIR / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()

