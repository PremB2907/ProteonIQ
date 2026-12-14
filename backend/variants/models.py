"""
ProteonIQ - Validated Variant Analysis Models
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class VariantConsequence(str, Enum):
    MISSENSE = "MISSENSE"
    SYNONYMOUS = "SYNONYMOUS"
    NONSENSE = "NONSENSE"
    FRAMESHIFT = "FRAMESHIFT"
    UNKNOWN = "UNKNOWN"


class VariantMappingStatus(str, Enum):
    VERIFIED = "VERIFIED"
    REFERENCE_MISMATCH = "REFERENCE_MISMATCH"
    ISOFORM_MISMATCH = "ISOFORM_MISMATCH"
    UNSUPPORTED_CONSEQUENCE = "UNSUPPORTED_CONSEQUENCE"
    UNVERIFIED = "UNVERIFIED"


class VariantAnalysisResult(BaseModel):
    valid: bool
    protein_symbol: str
    mutation_notation: str
    position: Optional[int] = None
    wt_aa: Optional[str] = None
    mut_aa: Optional[str] = None
    consequence: VariantConsequence = VariantConsequence.UNKNOWN
    mapping_status: VariantMappingStatus = VariantMappingStatus.UNVERIFIED
    grantham_distance: Optional[int] = None
    blosum62_score: Optional[int] = None
    physicochemical_change_score: Optional[float] = None
    error: Optional[str] = None
    limitations: List[str] = Field(default_factory=list)

