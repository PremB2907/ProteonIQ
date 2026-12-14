"""
ProteonIQ - Evidence-Aware Knowledge Graph Models
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    PROTEIN = "PROTEIN"
    GENE = "GENE"
    VARIANT = "VARIANT"
    DISEASE = "DISEASE"
    PATHWAY = "PATHWAY"
    PUBLICATION = "PUBLICATION"
    EVIDENCE_RECORD = "EVIDENCE_RECORD"
    SCIENTIFIC_CLAIM = "SCIENTIFIC_CLAIM"
    INFERENCE_RULE = "INFERENCE_RULE"
    DERIVED_CONCLUSION = "DERIVED_CONCLUSION"


class RelationType(str, Enum):
    ENCODES = "ENCODES"
    VARIANT_OF_GENE = "VARIANT_OF_GENE"
    MAPS_TO_PROTEIN = "MAPS_TO_PROTEIN"
    SUPPORTED_BY = "SUPPORTED_BY"
    CONTRADICTED_BY = "CONTRADICTED_BY"
    DERIVED_FROM = "DERIVED_FROM"
    DERIVED_USING_RULE = "DERIVED_USING_RULE"
    PARTICIPATES_IN_PATHWAY = "PARTICIPATES_IN_PATHWAY"
    ASSOCIATED_WITH_DISEASE = "ASSOCIATED_WITH_DISEASE"
    REFERENCES_PUBLICATION = "REFERENCES_PUBLICATION"


class AssertionOrigin(str, Enum):
    SOURCE_ASSERTED = "SOURCE_ASSERTED"
    LOGICALLY_DERIVED = "LOGICALLY_DERIVED"
    COMPUTATIONALLY_PREDICTED = "COMPUTATIONALLY_PREDICTED"
    UNVERIFIED_LEGACY = "UNVERIFIED_LEGACY"


class GraphNode(BaseModel):
    node_id: str
    node_type: NodeType
    label: str
    namespace: str
    source_id: str
    validation_status: str = "UNVERIFIED"
    metadata: Dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    assertion_id: str
    source_id: str
    target_id: str
    relation: RelationType
    origin: AssertionOrigin = AssertionOrigin.SOURCE_ASSERTED
    source_provider: str
    evidence_ids: List[str] = Field(default_factory=list)
    validation_status: str = "UNVERIFIED"
    mapping_status: str = "VERIFIED"
    context: Dict[str, Any] = Field(default_factory=dict)
    limitations: List[str] = Field(default_factory=list)


class GraphSnapshot(BaseModel):
    schema_version: str = "2.0.0"
    kb_version: str = "2.0.0-alpha"
    semantic_hash: str
    node_count: int
    edge_count: int
    node_type_counts: Dict[str, int] = Field(default_factory=dict)
    edge_type_counts: Dict[str, int] = Field(default_factory=dict)

