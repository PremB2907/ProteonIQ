import json
from backend.evidence import (
    ConflictCategory,
    DimensionState,
    EvidenceRecord,
    ResponseDisposition,
    UncertaintyCategory,
    evaluate_claim,
)
from backend.symbolic_reasoning.models import Polarity, SupportStatus, TerminationStatus


def test_evidence_case01_supported_and_case03_abstention():
    ev = EvidenceRecord(
        evidence_id="EV1",
        subject="UniProt:P04637",
        predicate="has_symbol",
        obj="TP53",
        source_provider="UniProtKB",
        source_record_id="P04637",
    )
    res = evaluate_claim("UniProt:P04637", "has_symbol", "TP53", [ev])
    assert res.logical_support_status == SupportStatus.SUPPORTED
    assert res.response_disposition == ResponseDisposition.ANSWER_WITH_EVIDENCE

    abstain = evaluate_claim("UniProt:UNKNOWN", "has_symbol", "XYZ", [])
    assert abstain.logical_support_status == SupportStatus.INSUFFICIENT_EVIDENCE
    assert abstain.response_disposition == ResponseDisposition.ABSTAIN_INSUFFICIENT_EVIDENCE


def test_evidence_case02_conflict_and_case08_context_difference():
    s = EvidenceRecord(evidence_id="E1", subject="V1", predicate="sig", obj="Pathogenic", polarity=Polarity.POSITIVE, source_provider="ClinVar", source_record_id="1", context={"disease": "Cancer"})
    c_same = EvidenceRecord(evidence_id="E2", subject="V1", predicate="sig", obj="Pathogenic", polarity=Polarity.NEGATIVE, source_provider="ClinVar", source_record_id="2", context={"disease": "Cancer"})
    res_same = evaluate_claim("V1", "sig", "Pathogenic", [s, c_same])
    assert res_same.logical_support_status == SupportStatus.CONFLICTING_EVIDENCE
    assert res_same.conflicts[0]["category"] == ConflictCategory.DIRECT_CONTRADICTION.value
    assert res_same.response_disposition == ResponseDisposition.REPORT_CONFLICT

    c_diff = EvidenceRecord(evidence_id="E3", subject="V1", predicate="sig", obj="Pathogenic", polarity=Polarity.NEGATIVE, source_provider="ClinVar", source_record_id="3", context={"disease": "Other"})
    res_diff = evaluate_claim("V1", "sig", "Pathogenic", [s, c_diff])
    assert res_diff.conflicts[0]["category"] == ConflictCategory.CONTEXT_DEPENDENT_DIFFERENCE.value


def test_evidence_case04_dependency_grouping_and_case05_unverified_mapping():
    r1 = EvidenceRecord(evidence_id="E1", subject="P1", predicate="fn", obj="X", source_provider="UniProt", source_record_id="1", publication_ids=["PMID:999"])
    r2 = EvidenceRecord(evidence_id="E2", subject="P1", predicate="fn", obj="X", source_provider="Reactome", source_record_id="2", publication_ids=["PMID:999"])
    res = evaluate_claim("P1", "fn", "X", [r1, r2])
    assert res.dependent_evidence_groups["PMID:999"] == ["E1", "E2"]

    unv = EvidenceRecord(evidence_id="E3", subject="V1", predicate="eff", obj="LOF", source_provider="ClinVar", source_record_id="3", mapping_status="UNVERIFIED")
    res_unv = evaluate_claim("V1", "eff", "LOF", [unv])
    assert UncertaintyCategory.ENTITY_MAPPING_UNCERTAINTY in res_unv.uncertainty_categories
    assert res_unv.response_disposition == ResponseDisposition.ABSTAIN_INVALID_MAPPING


def test_evidence_case07_incomplete_and_case12_missing_provenance():
    ev = EvidenceRecord(evidence_id="E1", subject="P1", predicate="fn", obj="X", source_provider="UniProt", source_record_id=None)
    res = evaluate_claim("P1", "fn", "X", [ev], reasoning_completeness=TerminationStatus.INCOMPLETE_REASONING)
    assert UncertaintyCategory.PROVENANCE_UNCERTAINTY in res.uncertainty_categories
    assert UncertaintyCategory.INFERENCE_INCOMPLETENESS in res.uncertainty_categories
    assert res.evidence_profile["source_traceability"] == DimensionState.PARTIAL


def test_evidence_policy_json_valid():
    with open("knowledge_base/policies/evidence_policy.json") as f:
        pol = json.load(f)
    assert pol["policy_version"] == "1.0.0"
    assert pol["allow_arbitrary_weighted_scores"] is False

