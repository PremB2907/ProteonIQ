from unittest.mock import patch
from backend.app_services import get_literature_service
from backend.literature import (
    CitationVerificationState,
    PublicationRecord,
    RetractionStatus,
)
from backend.provenance import AvailabilityStatus, ScientificResult, ValidationStatus


def test_literature_service_deduplication_and_retraction():
    svc = get_literature_service()
    mock_res = ScientificResult(
        data=[
            {"pmid": "111", "title": "TP53 structural study", "journal": "Nature", "pub_date": "2024"},
            {"pmid": "111", "title": "TP53 structural study", "journal": "Nature", "pub_date": "2024"},
            {"pmid": "222", "title": "Retracted: TP53 claim", "journal": "Science", "pub_date": "2023"},
        ],
        availability=AvailabilityStatus.LIVE,
        validation=ValidationStatus.VERIFIED,
        provider="NCBI PubMed",
    )
    with patch("backend.literature.service.pubmed_client.search_literature_with_status", return_value=mock_res):
        pubs = svc.search("TP53")
    assert len(pubs) == 2
    assert pubs[0].retraction_status == RetractionStatus.NO_FLAG_IN_RETRIEVED_METADATA
    assert pubs[1].retraction_status == RetractionStatus.RETRACTION_REPORTED


def test_citation_verification_states():
    svc = get_literature_service()
    pub = PublicationRecord(
        pmid="111",
        title="TP53 binds DNA in human cells",
        abstract="TP53 does not bind MDM2 in mutant R175H.",
        source_url="https://pubmed.ncbi.nlm.nih.gov/111/",
    )
    assert svc.verify_citation("TP53 binds DNA", "999", "TP53", pub) == CitationVerificationState.REFERENCE_NOT_FOUND
    assert svc.verify_citation("BRCA1 binds DNA", "111", "TP53", pub, expected_entity="BRCA1") == CitationVerificationState.ENTITY_MISMATCH
    assert svc.verify_citation("TP53 binds DNA", "111", "nonexistent span", pub) == CitationVerificationState.EVIDENCE_SPAN_MISMATCH
    assert svc.verify_citation("TP53 binds MDM2", "111", "TP53 does not bind MDM2", pub) == CitationVerificationState.CONTRADICTS_CLAIM
    assert svc.verify_citation("TP53 binds DNA", "111", "TP53 binds DNA", pub) == CitationVerificationState.SUPPORTS_CLAIM

