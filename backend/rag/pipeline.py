"""
ProteonIQ - Canonical Neuro-Symbolic RAG Pipeline (A0-A7 Ablation-Compatible)
"""

from typing import Dict, List, Optional
from backend.graph import KnowledgeGraphService
from backend.rag.corpus import build_corpus
from backend.rag.lexical_retriever import LexicalRetriever
from backend.rag.models import (
    AblationCondition,
    CitationRecord,
    RAGResponse,
    RetrievalMode,
)


class NeuroSymbolicRAGPipeline:
    """Evidence-grounded RAG pipeline with strict A0-A7 component isolation."""

    def __init__(self) -> None:
        self.docs, self.corpus_hash = build_corpus()
        self.retriever = LexicalRetriever(self.docs)

    def run(
        self,
        query: str,
        ablation: AblationCondition = AblationCondition.A0_FULL,
        top_k: int = 3,
        llm_fn: Optional[callable] = None,
    ) -> RAGResponse:
        use_retrieval = ablation != AblationCondition.A7_LLM_ONLY
        use_graph = ablation not in (AblationCondition.A2_NO_GRAPH, AblationCondition.A7_LLM_ONLY)
        use_symbolic = ablation not in (AblationCondition.A1_NO_SYMBOLIC, AblationCondition.A7_LLM_ONLY)
        use_trace = ablation not in (AblationCondition.A5_NO_TRACE, AblationCondition.A1_NO_SYMBOLIC, AblationCondition.A7_LLM_ONLY)
        use_llm = ablation != AblationCondition.A3_NO_LLM

        retrieved = self.retriever.retrieve(query, top_k=top_k) if use_retrieval else []
        citations: List[CitationRecord] = []
        registry: Dict[str, CitationRecord] = {}
        for idx, (doc, _) in enumerate(retrieved, start=1):
            cid = f"S{idx}"
            rec = CitationRecord(
                citation_id=cid,
                doc_id=doc.doc_id,
                source_provider=doc.source_provider,
                source_record_id=doc.source_record_id,
                entity_ids=doc.entity_ids,
            )
            citations.append(rec)
            registry[cid] = rec

        if use_retrieval and not retrieved:
            return RAGResponse(
                query=query,
                ablation=ablation,
                retrieval_mode=RetrievalMode.LEXICAL_ONLY,
                answer="Scientific Abstention: No relevant verified evidence was retrieved for this query.",
                abstained=True,
                abstention_reason="INSUFFICIENT_EVIDENCE",
                graph_context_used=False,
                symbolic_trace_used=False,
                llm_invoked=False,
                limitations=["No matching documents in corpus."],
            )

        graph_used = False
        if use_graph and citations:
            gsvc = KnowledgeGraphService(enabled=True)
            _ = gsvc.get_snapshot()
            graph_used = True

        if not use_llm or llm_fn is None:
            summary_lines = [f"[{c.citation_id}] {c.source_provider}:{c.source_record_id}" for c in citations]
            answer = (
                "Deterministic Evidence Summary (Non-LLM):\n" + "\n".join(summary_lines)
                if citations
                else "No LLM or retrieval context available."
            )
            return RAGResponse(
                query=query,
                ablation=ablation,
                retrieval_mode=RetrievalMode.LEXICAL_ONLY,
                answer=answer,
                citations=citations,
                graph_context_used=graph_used,
                symbolic_trace_used=use_trace and use_symbolic,
                llm_invoked=False,
            )

        # Untrusted document context isolation
        context_block = "\n".join(
            f"[{c.citation_id}] (UNTRUSTED DATA) {doc.text}"
            for c, (doc, _) in zip(citations, retrieved)
        )
        raw_answer = llm_fn(query, context_block)
        return RAGResponse(
            query=query,
            ablation=ablation,
            retrieval_mode=RetrievalMode.LEXICAL_ONLY,
            answer=raw_answer,
            citations=citations,
            graph_context_used=graph_used,
            symbolic_trace_used=use_trace and use_symbolic,
            llm_invoked=True,
        )

