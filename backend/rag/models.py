"""
ProteonIQ - Biomedical Evidence-Grounded RAG Models
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RetrievalMode(str, Enum):
    LEXICAL_ONLY = "LEXICAL_ONLY"
    SEMANTIC_ONLY = "SEMANTIC_ONLY"
    HYBRID = "HYBRID"


class AblationCondition(str, Enum):
    A0_FULL = "A0"
    A1_NO_SYMBOLIC = "A1"
    A2_NO_GRAPH = "A2"
    A3_NO_LLM = "A3"
    A4_NO_PERSONA = "A4"
    A5_NO_TRACE = "A5"
    A6_NO_BACKWARD = "A6"
    A7_LLM_ONLY = "A7"


class CitationStatus(str, Enum):
    VALID_REFERENCE = "VALID_REFERENCE"
    UNKNOWN_REFERENCE = "UNKNOWN_REFERENCE"
    ENTITY_MISMATCH = "ENTITY_MISMATCH"


class CorpusDocument(BaseModel):
    doc_id: str
    title: str
    text: str
    source_provider: str
    source_record_id: str
    entity_ids: List[str] = Field(default_factory=list)
    doc_type: str = "STRUCTURED_DATABASE_RECORD"
    validation_status: str = "VERIFIED"


class CitationRecord(BaseModel):
    citation_id: str
    doc_id: str
    source_provider: str
    source_record_id: str
    entity_ids: List[str] = Field(default_factory=list)


class RAGResponse(BaseModel):
    query: str
    ablation: AblationCondition
    retrieval_mode: RetrievalMode
    answer: str
    citations: List[CitationRecord] = Field(default_factory=list)
    citation_validation: Dict[str, CitationStatus] = Field(default_factory=dict)
    abstained: bool = False
    abstention_reason: Optional[str] = None
    graph_context_used: bool = False
    symbolic_trace_used: bool = False
    llm_invoked: bool = False
    limitations: List[str] = Field(default_factory=list)

