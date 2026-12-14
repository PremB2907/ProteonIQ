"""
ProteonIQ - Deterministic Claim-Level Citation Validator
"""

from typing import Dict, List, Optional
from backend.rag.models import CitationRecord, CitationStatus


def validate_citations(
    cited_ids: List[str],
    registry: Dict[str, CitationRecord],
    expected_entity: Optional[str] = None,
) -> Dict[str, CitationStatus]:
    results: Dict[str, CitationStatus] = {}
    for cid in cited_ids:
        rec = registry.get(cid)
        if not rec:
            results[cid] = CitationStatus.UNKNOWN_REFERENCE
            continue
        if expected_entity and expected_entity.upper() not in [e.upper() for e in rec.entity_ids]:
            results[cid] = CitationStatus.ENTITY_MISMATCH
            continue
        results[cid] = CitationStatus.VALID_REFERENCE
    return results

