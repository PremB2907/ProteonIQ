"""
ProteonIQ - Deterministic Evidence Evaluator, Dependency Tracker & Abstention Engine
"""

import hashlib
from typing import Any, Dict, List
from backend.evidence.models import (
    ConflictCategory,
    DimensionState,
    EvidenceRecord,
    ResponseDisposition,
    ScientificConclusion,
    UncertaintyCategory,
)
from backend.symbolic_reasoning.models import Polarity, SupportStatus, TerminationStatus


def group_evidence_dependencies(records: List[EvidenceRecord]) -> Dict[str, List[str]]:
    """Groups evidence IDs sharing publication_ids or source_record_id."""
    groups: Dict[str, List[str]] = {}
    for rec in records:
        keys = rec.publication_ids or ([f"SRC:{rec.source_record_id}"] if rec.source_record_id else [f"IND:{rec.evidence_id}"])
        for k in keys:
            groups.setdefault(k, [])
            if rec.evidence_id not in groups[k]:
                groups[k].append(rec.evidence_id)
    return groups


def evaluate_claim(
    subject: str,
    predicate: str,
    obj: Any,
    evidence_records: List[EvidenceRecord],
    reasoning_completeness: TerminationStatus = TerminationStatus.FIXED_POINT,
    kb_version: str = "2.0.0-alpha",
    policy_version: str = "1.0.0",
) -> ScientificConclusion:
    """Evaluates a scientific claim deterministically without arbitrary weighted scores."""
    claim_str = f"{subject}.{predicate} == {obj}"
    claim_id = "CLM-" + hashlib.sha256(claim_str.encode("utf-8")).hexdigest()[:12]

    supporting = [r for r in evidence_records if r.polarity == Polarity.POSITIVE]
    contradicting = [r for r in evidence_records if r.polarity == Polarity.NEGATIVE]

    uncertainties: List[UncertaintyCategory] = []
    missing: List[str] = []
    limitations: List[str] = []
    conflicts: List[Dict[str, Any]] = []

    if reasoning_completeness == TerminationStatus.INCOMPLETE_REASONING:
        uncertainties.append(UncertaintyCategory.INFERENCE_INCOMPLETENESS)

    if not evidence_records:
        uncertainties.append(UncertaintyCategory.MISSING_DATA)
        missing.append("No applicable evidence records found.")
        return ScientificConclusion(
            claim_id=claim_id,
            claim=claim_str,
            subject=subject,
            predicate=predicate,
            obj=obj,
            logical_support_status=SupportStatus.INSUFFICIENT_EVIDENCE,
            reasoning_completeness=reasoning_completeness,
            evidence_applicability=DimensionState.UNESTABLISHED,
            uncertainty_categories=uncertainties,
            missing_prerequisites=missing,
            response_disposition=ResponseDisposition.ABSTAIN_INSUFFICIENT_EVIDENCE,
            deterministic_explanation=f"Claim: {claim_str}\nStatus: INSUFFICIENT_EVIDENCE\nDisposition: ABSTAIN_INSUFFICIENT_EVIDENCE",
            knowledge_base_version=kb_version,
            evaluation_policy_version=policy_version,
        )

    unverified_mappings = [r for r in evidence_records if r.mapping_status != "VERIFIED"]
    if unverified_mappings:
        uncertainties.append(UncertaintyCategory.ENTITY_MAPPING_UNCERTAINTY)
        limitations.append("One or more evidence records have unverified entity/sequence mappings.")

    missing_prov = [r for r in evidence_records if not r.source_record_id]
    if missing_prov:
        uncertainties.append(UncertaintyCategory.PROVENANCE_UNCERTAINTY)
        limitations.append("One or more evidence records lack an original source_record_id.")

    if supporting and contradicting:
        uncertainties.append(UncertaintyCategory.CONFLICTING_EVIDENCE)
        sup_ctx = {tuple(sorted(r.context.items())) for r in supporting}
        con_ctx = {tuple(sorted(r.context.items())) for r in contradicting}
        cat = ConflictCategory.DIRECT_CONTRADICTION if (sup_ctx & con_ctx) else ConflictCategory.CONTEXT_DEPENDENT_DIFFERENCE
        conflicts.append({"category": cat.value, "supporting_count": len(supporting), "contradicting_count": len(contradicting)})
        support_status = SupportStatus.CONFLICTING_EVIDENCE
        disposition = ResponseDisposition.REPORT_CONFLICT
    elif contradicting:
        support_status = SupportStatus.CONTRADICTED
        disposition = ResponseDisposition.ANSWER_WITH_LIMITATIONS if uncertainties else ResponseDisposition.ANSWER_WITH_EVIDENCE
    else:
        support_status = SupportStatus.SUPPORTED
        if len(unverified_mappings) == len(supporting):
            disposition = ResponseDisposition.ABSTAIN_INVALID_MAPPING
        elif uncertainties:
            disposition = ResponseDisposition.ANSWER_WITH_LIMITATIONS
        else:
            disposition = ResponseDisposition.ANSWER_WITH_EVIDENCE

    if reasoning_completeness == TerminationStatus.INCOMPLETE_REASONING and disposition == ResponseDisposition.ANSWER_WITH_EVIDENCE:
        disposition = ResponseDisposition.ABSTAIN_INCOMPLETE_REASONING

    deps = group_evidence_dependencies(evidence_records)
    profile = {
        "source_traceability": DimensionState.PARTIAL if missing_prov else DimensionState.ESTABLISHED,
        "entity_identity": DimensionState.UNESTABLISHED if len(unverified_mappings) == len(evidence_records) else (
            DimensionState.PARTIAL if unverified_mappings else DimensionState.ESTABLISHED
        ),
        "consistency": DimensionState.UNESTABLISHED if (supporting and contradicting) else DimensionState.ESTABLISHED,
    }

    explanation = (
        f"Claim: {claim_str}\n"
        f"Logical Status: {support_status.value}\n"
        f"Supporting Evidence: {len(supporting)} | Contradictory Evidence: {len(contradicting)}\n"
        f"Uncertainties: {[u.value for u in uncertainties]}\n"
        f"Disposition: {disposition.value}"
    )

    return ScientificConclusion(
        claim_id=claim_id,
        claim=claim_str,
        subject=subject,
        predicate=predicate,
        obj=obj,
        logical_support_status=support_status,
        reasoning_completeness=reasoning_completeness,
        evidence_applicability=profile["entity_identity"],
        supporting_evidence=supporting,
        contradictory_evidence=contradicting,
        dependent_evidence_groups=deps,
        evidence_profile=profile,
        uncertainty_categories=uncertainties,
        conflicts=conflicts,
        missing_prerequisites=missing,
        response_disposition=disposition,
        deterministic_explanation=explanation,
        scientific_limitations=limitations,
        knowledge_base_version=kb_version,
        evaluation_policy_version=policy_version,
    )

