"""
ProteonIQ - Application Composition Root
Centralizes initialization of canonical scientific services.
"""

from functools import lru_cache
from backend.evidence import evaluate_claim
from backend.graph import KnowledgeGraphService
from backend.knowledge_base_loader import kb_loader
from backend.literature import LiteratureIntelligenceService, literature_service
from backend.rag import NeuroSymbolicRAGPipeline
from backend.structure import StructuralAnalysisService, structural_service
from backend.variants import VariantAnalysisService, variant_service


@lru_cache(maxsize=1)
def get_graph_service(enabled: bool = True) -> KnowledgeGraphService:
    return KnowledgeGraphService(enabled=enabled)


@lru_cache(maxsize=1)
def get_rag_pipeline() -> NeuroSymbolicRAGPipeline:
    return NeuroSymbolicRAGPipeline()


def get_kb_loader():
    return kb_loader


def get_evidence_evaluator():
    return evaluate_claim


def get_structural_service() -> StructuralAnalysisService:
    return structural_service


def get_variant_service() -> VariantAnalysisService:
    return variant_service


def get_literature_service() -> LiteratureIntelligenceService:
    return literature_service

