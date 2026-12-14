"""
ProteonIQ - Formal Evidence, Uncertainty & Abstention Models
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from backend.symbolic_reasoning.models import Polarity, SupportStatus, TerminationStatus


class DimensionState(str, Enum):
    ESTABLISHED = "ESTABLISHED"
    PARTIAL = "PARTIAL"
    UNESTABLISHED = "UNESTABLISHED"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    UNKNOWN = "UNKNOWN"


class UncertaintyCategory(str, Enum):
    MISSING_DATA = "MISSING_DATA"
    ENTITY_MAPPING_UNCERTAINTY = "ENTITY_MAPPING_UNCERTAINTY"
    CONTEXT_UNCERTAINTY = "CONTEXT_UNCERTAINTY"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    METHODOLOGICAL_UNCERTAINTY = "METHODOLOGICAL_UNCERTAINTY"
    MODEL_UNCERTAINTY = "MODEL_UNCERTAINTY"
    TEMPORAL_UNCERTAINTY = "TEMPORAL_UNCERTAINTY"
    INFERENCE_INCOMPLETENESS = "INFERENCE_INCOMPLETENESS"
    PROVENANCE_UNCERTAINTY = "PROVENANCE_UNCERTAINTY"


class ConflictCategory(str, Enum):
    DIRECT_CONTRADICTION = "DIRECT_CONTRADICTION"
    CONTEXT_DEPENDENT_DIFFERENCE = "CONTEXT_DEPENDENT_DIFFERENCE"
    TEMPORAL_DIFFERENCE = "TEMPORAL_DIFFERENCE"
    METHODOLOGICAL_DIFFERENCE = "METHODOLOGICAL_DIFFERENCE"
    CLASSIFICATION_CONFLICT = "CLASSIFICATION_CONFLICT"
    POTENTIAL_CONFLICT = "POTENTIAL_CONFLICT"
    NOT_COMPARABLE = "NOT_COMPARABLE"


class ResponseDisposition(str, Enum):
    ANSWER_WITH_EVIDENCE = "ANSWER_WITH_EVIDENCE"
    ANSWER_WITH_LIMITATIONS = "ANSWER_WITH_LIMITATIONS"
    REPORT_CONFLICT = "REPORT_CONFLICT"
    ABSTAIN_INSUFFICIENT_EVIDENCE = "ABSTAIN_INSUFFICIENT_EVIDENCE"
    ABSTAIN_INVALID_MAPPING = "ABSTAIN_INVALID_MAPPING"
    ABSTAIN_INCOMPLETE_REASONING = "ABSTAIN_INCOMPLETE_REASONING"
    ABSTAIN_UNSUPPORTED_CLAIM = "ABSTAIN_UNSUPPORTED_CLAIM"
    ABSTAIN_OUT_OF_SCOPE = "ABSTAIN_OUT_OF_SCOPE"


class EvidenceRecord(BaseModel):
    evidence_id: str
    subject: str
    predicate: str
    obj: Any
    polarity: Polarity = Polarity.POSITIVE
    source_provider: str
    source_record_id: Optional[str] = None
    evidence_type: str = "CURATED_DATABASE"
    publication_ids: List[str] = Field(default_factory=list)
    mapping_status: str = "VERIFIED"
    context: Dict[str, Any] = Field(default_factory=dict)
    limitations: List[str] = Field(default_factory=list)


class ScientificConclusion(BaseModel):
    claim_id: str
    claim: str
    subject: str
    predicate: str
    obj: Any
    logical_support_status: SupportStatus
    reasoning_completeness: TerminationStatus
    evidence_applicability: DimensionState
    supporting_evidence: List[EvidenceRecord] = Field(default_factory=list)
    contradictory_evidence: List[EvidenceRecord] = Field(default_factory=list)
    dependent_evidence_groups: Dict[str, List[str]] = Field(default_factory=dict)
    evidence_profile: Dict[str, DimensionState] = Field(default_factory=dict)
    uncertainty_categories: List[UncertaintyCategory] = Field(default_factory=list)
    conflicts: List[Dict[str, Any]] = Field(default_factory=list)
    missing_prerequisites: List[str] = Field(default_factory=list)
    response_disposition: ResponseDisposition
    deterministic_explanation: str = ""
    scientific_limitations: List[str] = Field(default_factory=list)
    knowledge_base_version: str = "2.0.0-alpha"
    evaluation_policy_version: str = "1.0.0"

