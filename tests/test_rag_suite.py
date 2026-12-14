from backend.rag import (
    AblationCondition,
    CitationRecord,
    CitationStatus,
    NeuroSymbolicRAGPipeline,
    validate_citations,
)


def test_rag_corpus_and_lexical_retrieval():
    pipe = NeuroSymbolicRAGPipeline()
    assert len(pipe.docs) == 176  # 16 proteins + 160 ClinVar variants
    res = pipe.run("P04637 TP53", ablation=AblationCondition.A3_NO_LLM)
    assert res.abstained is False
    assert len(res.citations) >= 1
    assert res.llm_invoked is False
    assert res.graph_context_used is True


def test_rag_ablation_isolation():
    pipe = NeuroSymbolicRAGPipeline()
    # A2: No Graph
    a2 = pipe.run("TP53", ablation=AblationCondition.A2_NO_GRAPH)
    assert a2.graph_context_used is False
    # A3: No LLM (even if llm_fn provided)
    a3 = pipe.run("TP53", ablation=AblationCondition.A3_NO_LLM, llm_fn=lambda q, c: "SHOULD_NOT_RUN")
    assert a3.llm_invoked is False
    assert "SHOULD_NOT_RUN" not in a3.answer
    # A5: No Trace
    a5 = pipe.run("TP53", ablation=AblationCondition.A5_NO_TRACE)
    assert a5.symbolic_trace_used is False
    # A7: LLM Only (no retrieval, no graph, no symbolic)
    a7 = pipe.run("TP53", ablation=AblationCondition.A7_LLM_ONLY, llm_fn=lambda q, c: "LLM_ONLY")
    assert a7.citations == []
    assert a7.graph_context_used is False
    assert a7.symbolic_trace_used is False
    assert a7.llm_invoked is True


def test_rag_abstention_on_no_evidence():
    pipe = NeuroSymbolicRAGPipeline()
    res = pipe.run("NONEXISTENT_PROTEIN_XYZ_999", ablation=AblationCondition.A0_FULL)
    assert res.abstained is True
    assert res.abstention_reason == "INSUFFICIENT_EVIDENCE"


def test_citation_validation_cases():
    reg = {
        "S1": CitationRecord(
            citation_id="S1",
            doc_id="DOC-UNIPROT-P04637",
            source_provider="UniProtKB",
            source_record_id="P04637",
            entity_ids=["P04637", "TP53"],
        )
    }
    res = validate_citations(["S1", "S99"], reg, expected_entity="TP53")
    assert res["S1"] == CitationStatus.VALID_REFERENCE
    assert res["S99"] == CitationStatus.UNKNOWN_REFERENCE

    mismatch = validate_citations(["S1"], reg, expected_entity="BRCA1")
    assert mismatch["S1"] == CitationStatus.ENTITY_MISMATCH

