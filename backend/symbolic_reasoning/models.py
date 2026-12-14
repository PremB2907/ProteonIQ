"""
ProteonIQ - Formal Symbolic Reasoning Data Models
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Polarity(str, Enum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"


class OriginType(str, Enum):
    ASSERTED = "ASSERTED"
    CURATED = "CURATED"
    RETRIEVED = "RETRIEVED"
    DERIVED = "DERIVED"


class ConditionTruth(str, Enum):
    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"


class SupportStatus(str, Enum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    CONFLICTING_EVIDENCE = "CONFLICTING_EVIDENCE"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class TerminationStatus(str, Enum):
    FIXED_POINT = "FIXED_POINT"
    PROVEN = "PROVEN"
    UNPROVEN = "UNPROVEN"
    INCOMPLETE_REASONING = "INCOMPLETE_REASONING"


class Fact(BaseModel):
    fact_id: str
    subject: str
    predicate: str
    obj: Any
    polarity: Polarity = Polarity.POSITIVE
    evidence_refs: List[str] = Field(default_factory=list)
    source_provider: str = "User"
    validation_status: str = "UNVERIFIED"
    origin: OriginType = OriginType.ASSERTED
    created_at_utc: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    derivation: Optional[Dict[str, Any]] = None
    context: Dict[str, Any] = Field(default_factory=dict)


class Antecedent(BaseModel):
    subject: str
    predicate: str
    operator: str
    value: Any = None
    polarity: Polarity = Polarity.POSITIVE


class Consequent(BaseModel):
    subject: str
    predicate: str
    value: Any
    polarity: Polarity = Polarity.POSITIVE


class Rule(BaseModel):
    rule_id: str
    name: str
    description: str = ""
    version: str = "1.0"
    priority: int = 100
    antecedents: List[Antecedent]
    consequents: List[Consequent]
    evidence_refs: List[str] = Field(default_factory=list)
    scope: str = "general"
    validation_status: str = "UNVERIFIED"
    enabled: bool = True
    limitations: List[str] = Field(default_factory=list)


class InferenceStep(BaseModel):
    step_number: int
    rule_id: str
    rule_name: str
    rule_version: str
    bindings: Dict[str, str] = Field(default_factory=dict)
    supporting_fact_ids: List[str] = Field(default_factory=list)
    derived_fact_ids: List[str] = Field(default_factory=list)
    evidence_refs: List[str] = Field(default_factory=list)
    duration_ms: float = 0.0


class ProofNode(BaseModel):
    goal: str
    status: SupportStatus
    rule_id: Optional[str] = None
    supporting_fact_ids: List[str] = Field(default_factory=list)
    children: List["ProofNode"] = Field(default_factory=list)
    cycle_detected: bool = False


class ReasoningConfig(BaseModel):
    max_steps: int = 500
    max_derived_facts: int = 1000
    max_proof_depth: int = 20
    max_explored_goals: int = 500
    enable_forward: bool = True
    enable_backward: bool = True
    enable_trace: bool = True


class ForwardResult(BaseModel):
    initial_fact_count: int
    derived_facts: List[Fact] = Field(default_factory=list)
    activated_rules: List[str] = Field(default_factory=list)
    trace: List[InferenceStep] = Field(default_factory=list)
    contradictions: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    termination_status: TerminationStatus = TerminationStatus.FIXED_POINT
    metrics: Dict[str, Any] = Field(default_factory=dict)


class BackwardResult(BaseModel):
    hypothesis: Dict[str, Any]
    support_status: SupportStatus
    supporting_evidence: List[Fact] = Field(default_factory=list)
    contradictory_evidence: List[Fact] = Field(default_factory=list)
    proof_tree: Optional[ProofNode] = None
    missing_evidence: List[str] = Field(default_factory=list)
    explored_goals: int = 0
    warnings: List[str] = Field(default_factory=list)
    termination_status: TerminationStatus = TerminationStatus.PROVEN
    metrics: Dict[str, Any] = Field(default_factory=dict)

