"""
ProteonIQ - Scientific Literature Intelligence Models
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class FullTextStatus(str, Enum):
    METADATA_ONLY = "METADATA_ONLY"
    ABSTRACT_AVAILABLE = "ABSTRACT_AVAILABLE"
    FULL_TEXT_AVAILABLE = "FULL_TEXT_AVAILABLE"
    LICENSE_RESTRICTED = "LICENSE_RESTRICTED"


class RetractionStatus(str, Enum):
    RETRACTION_REPORTED = "RETRACTION_REPORTED"
    CORRECTION_REPORTED = "CORRECTION_REPORTED"
    NO_FLAG_IN_RETRIEVED_METADATA = "NO_FLAG_IN_RETRIEVED_METADATA"
    STATUS_UNKNOWN = "STATUS_UNKNOWN"


class CitationVerificationState(str, Enum):
    REFERENCE_EXISTS = "REFERENCE_EXISTS"
    REFERENCE_NOT_FOUND = "REFERENCE_NOT_FOUND"
    ENTITY_MISMATCH = "ENTITY_MISMATCH"
    EVIDENCE_SPAN_MISMATCH = "EVIDENCE_SPAN_MISMATCH"
    SUPPORT_NOT_ESTABLISHED = "SUPPORT_NOT_ESTABLISHED"
    SUPPORTS_CLAIM = "SUPPORTS_CLAIM"
    CONTRADICTS_CLAIM = "CONTRADICTS_CLAIM"
    INDETERMINATE = "INDETERMINATE"


class PublicationRecord(BaseModel):
    pmid: str
    doi: Optional[str] = None
    pmcid: Optional[str] = None
    title: str
    authors: str = "Unknown"
    journal: str = "Unknown"
    pub_date: str = "Unknown"
    pub_types: List[str] = Field(default_factory=list)
    abstract: Optional[str] = None
    full_text_status: FullTextStatus = FullTextStatus.METADATA_ONLY
    retraction_status: RetractionStatus = RetractionStatus.NO_FLAG_IN_RETRIEVED_METADATA
    source_provider: str = "NCBI PubMed"
    source_url: str
    limitations: List[str] = Field(default_factory=list)

