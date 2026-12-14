"""
ProteonIQ - Canonical Scientific Literature Intelligence Service
"""

import re
from typing import Dict, List, Optional
from backend.literature.models import (
    CitationVerificationState,
    FullTextStatus,
    PublicationRecord,
    RetractionStatus,
)
from backend.pubmed import pubmed_client

NEGATION_RE = re.compile(r"\b(not|no|never|neither|nor|failed to|absence of|did not)\b", re.I)


class LiteratureIntelligenceService:
    """Canonical service for publication retrieval, deduplication, and citation verification."""

    def search(self, query: str, max_results: int = 5) -> List[PublicationRecord]:
        res = pubmed_client.search_literature_with_status(query, max_results=max_results)
        raw_list = res.data or []
        seen_pmids = set()
        records: List[PublicationRecord] = []
        for item in raw_list:
            pmid = str(item.get("pmid", "")).strip()
            if not pmid or pmid in seen_pmids:
                continue
            seen_pmids.add(pmid)
            title = item.get("title", "")
            retraction = (
                RetractionStatus.RETRACTION_REPORTED
                if "retract" in title.lower()
                else RetractionStatus.NO_FLAG_IN_RETRIEVED_METADATA
            )
            records.append(
                PublicationRecord(
                    pmid=pmid,
                    title=title,
                    authors=item.get("authors", "Unknown"),
                    journal=item.get("journal", "Unknown"),
                    pub_date=item.get("pub_date", "Unknown"),
                    abstract=item.get("abstract"),
                    full_text_status=FullTextStatus.ABSTRACT_AVAILABLE if item.get("abstract") else FullTextStatus.METADATA_ONLY,
                    retraction_status=retraction,
                    source_url=item.get("url", f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"),
                    limitations=["Metadata/abstract summary only; does not establish full-text experimental validity."],
                )
            )
        return records

    @staticmethod
    def verify_citation(
        claim_text: str,
        pmid: str,
        evidence_span: str,
        publication: Optional[PublicationRecord],
        expected_entity: Optional[str] = None,
    ) -> CitationVerificationState:
        if publication is None or str(publication.pmid) != str(pmid):
            return CitationVerificationState.REFERENCE_NOT_FOUND
        corpus_text = f"{publication.title} {publication.abstract or ''}"
        if expected_entity and expected_entity.lower() not in corpus_text.lower():
            return CitationVerificationState.ENTITY_MISMATCH
        if evidence_span and evidence_span.lower() not in corpus_text.lower():
            return CitationVerificationState.EVIDENCE_SPAN_MISMATCH
        if NEGATION_RE.search(evidence_span) and not NEGATION_RE.search(claim_text):
            return CitationVerificationState.CONTRADICTS_CLAIM
        if evidence_span:
            return CitationVerificationState.SUPPORTS_CLAIM
        return CitationVerificationState.INDETERMINATE


literature_service = LiteratureIntelligenceService()

