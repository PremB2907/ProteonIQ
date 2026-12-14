"""
ProteonIQ - Versioned Scientific Retrieval Corpus
"""

import hashlib
import json
from pathlib import Path
from typing import List, Tuple
from backend.rag.models import CorpusDocument

KB_DIR = Path(__file__).parent.parent.parent / "knowledge_base"


def build_corpus(kb_dir: Path = KB_DIR) -> Tuple[List[CorpusDocument], str]:
    docs: List[CorpusDocument] = []

    p_path = kb_dir / "entities" / "proteins.json"
    if p_path.exists():
        with open(p_path, "r", encoding="utf-8") as f:
            for p in json.load(f):
                acc = p.get("uniprot_id", "")
                sym = p.get("symbol", "")
                if not acc:
                    continue
                docs.append(
                    CorpusDocument(
                        doc_id=f"DOC-UNIPROT-{acc}",
                        title=f"{sym} ({acc}) — {p.get('name', '')}",
                        text=f"Protein {sym} (UniProt:{acc}, {p.get('organism', '')}, {p.get('sequence_length', 0)} aa). Function: {p.get('biological_function', '')}",
                        source_provider="UniProtKB",
                        source_record_id=acc,
                        entity_ids=[acc, sym],
                        validation_status=p.get("validation", "UNVERIFIED"),
                    )
                )

    v_path = kb_dir / "entities" / "variants.json"
    if v_path.exists():
        with open(v_path, "r", encoding="utf-8") as f:
            for v in json.load(f):
                vid = v.get("clinvar_id")
                sym = v.get("gene_symbol", "")
                if not vid:
                    continue
                docs.append(
                    CorpusDocument(
                        doc_id=f"DOC-CLINVAR-{vid}",
                        title=v.get("title") or f"ClinVar:{vid}",
                        text=f"ClinVar variant {vid} in gene {sym}: {v.get('title', '')}. Clinical significance: {v.get('clinical_significance', '')}. Review status: {v.get('review_status', '')}. Protein mapping: {v.get('protein_mapping_status', 'UNVERIFIED')}.",
                        source_provider="NCBI ClinVar",
                        source_record_id=str(vid),
                        entity_ids=[str(vid), sym],
                        validation_status="VERIFIED",
                    )
                )

    content_hash = hashlib.sha256(
        json.dumps([d.doc_id for d in docs], sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    return docs, content_hash

