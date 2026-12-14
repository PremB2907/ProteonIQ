"""
ProteonIQ - Reproducible Knowledge Base Acquisition & Snapshot Builder
Usage: .venv/bin/python -m scripts.knowledge_base.build --max-proteins 10 --max-variants 3
"""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from backend.uniprot import uniprot_client
from backend.providers.clinvar import clinvar_client

KB_DIR = Path(__file__).resolve().parent.parent.parent / "knowledge_base"

HUMAN_CORE_PANEL = [
    ("TP53", "P04637"), ("BRCA1", "P38398"), ("BRCA2", "P51587"), ("EGFR", "P00533"),
    ("KRAS", "P01116"), ("BRAF", "P15056"), ("PTEN", "P60484"), ("CFTR", "P13569"),
    ("ACE2", "Q9BYF1"), ("INS", "P01308"), ("APP", "P05067"), ("TNF", "P01375"),
    ("SOD1", "P00441"), ("LDLR", "P01130"), ("HBB", "P68871"), ("ATM", "Q13315"),
]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def build_snapshot(max_proteins: int = 12, max_variants_per_gene: int = 3) -> Dict[str, Any]:
    (KB_DIR / "entities").mkdir(parents=True, exist_ok=True)
    (KB_DIR / "rules").mkdir(parents=True, exist_ok=True)
    (KB_DIR / "evidence").mkdir(parents=True, exist_ok=True)

    proteins: List[Dict[str, Any]] = []
    genes: List[Dict[str, Any]] = []
    variants: List[Dict[str, Any]] = []
    evidence_records: List[Dict[str, Any]] = []
    failed: List[str] = []

    for symbol, acc in HUMAN_CORE_PANEL[:max_proteins]:
        res = uniprot_client.fetch_by_accession_result(acc)
        if res.data and res.data.get("sequence"):
            proteins.append(res.data)
            genes.append({
                "gene_id": f"HGNC:{symbol}",
                "symbol": symbol,
                "organism": res.data.get("organism", "Homo sapiens"),
                "taxon_id": res.data.get("taxon_id", 9606),
                "associated_proteins": [acc],
            })
            evidence_records.append({
                "evidence_id": f"EV-UNIPROT-{acc}",
                "source_provider": "UniProtKB",
                "source_record_id": acc,
                "source_url": res.source_url,
                "evidence_type": "CURATED_DATABASE",
                "retrieval_timestamp": res.retrieved_at_utc,
                "validation_status": res.validation.value,
            })
        else:
            failed.append(f"UniProt:{acc}")

        cv = clinvar_client.search_variants(symbol, max_results=max_variants_per_gene)
        if cv.data:
            variants.extend(cv.data)

    p_path = KB_DIR / "entities" / "proteins.json"
    g_path = KB_DIR / "entities" / "genes.json"
    v_path = KB_DIR / "entities" / "variants.json"
    e_path = KB_DIR / "evidence" / "evidence_records.json"
    r_path = KB_DIR / "rules" / "biomedical_rules.json"

    for path, payload in [(p_path, proteins), (g_path, genes), (v_path, variants), (e_path, evidence_records)]:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

    if not r_path.exists():
        rules_payload = [
            {
                "rule_id": "KB-R001",
                "name": "Reviewed Human Protein Sequence Consistency",
                "version": "1.0",
                "priority": 100,
                "antecedents": [{"subject": "$p", "predicate": "has_sequence_length", "operator": "gt", "value": 0}],
                "consequents": [{"subject": "$p", "predicate": "has_valid_sequence_length", "value": True}],
                "evidence_refs": ["UniProtKB"],
                "scope": "protein",
                "validation_status": "VERIFIED",
                "enabled": True,
                "limitations": ["Sequence length > 0 does not imply structural or clinical completeness."],
            }
        ]
        with open(r_path, "w", encoding="utf-8") as f:
            json.dump(rules_payload, f, indent=2)

    manifest = {
        "version": "2.0.0-alpha",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "counts": {
            "proteins": len(proteins),
            "genes": len(genes),
            "variants": len(variants),
            "evidence_records": len(evidence_records),
            "failed_resolutions": len(failed),
        },
        "hashes": {
            "proteins.json": _sha256_file(p_path),
            "genes.json": _sha256_file(g_path),
            "variants.json": _sha256_file(v_path),
            "evidence_records.json": _sha256_file(e_path),
            "biomedical_rules.json": _sha256_file(r_path),
        },
        "failed": failed,
    }
    with open(KB_DIR / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-proteins", type=int, default=12)
    parser.add_argument("--max-variants", type=int, default=3)
    args = parser.parse_args()
    m = build_snapshot(args.max_proteins, args.max_variants)
    print(json.dumps(m["counts"], indent=2))

