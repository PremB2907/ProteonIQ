"""
ProteonIQ - Canonical Variant Analysis Service
"""

import re
from typing import Optional
from backend.mutation_engine import MutationSimulatorEngine
from backend.variants.models import VariantAnalysisResult, VariantConsequence, VariantMappingStatus
from backend.variants.physicochemical import AA3_TO_1, blosum62_score, grantham_distance

HGVS_P_RE = re.compile(r"^(?:p\.)?([A-Za-z]{3})(\d+)([A-Za-z]{3})$")
SHORT_MUT_RE = re.compile(r"^([A-Za-z])(\d+)([A-Za-z])$")


class VariantAnalysisService:
    """Canonical service for variant normalization, reference validation, and baseline scoring."""

    def analyze_substitution(
        self,
        protein_symbol: str,
        position: int,
        wt_aa: str,
        mut_aa: str,
        reference_sequence: Optional[str] = None,
    ) -> VariantAnalysisResult:
        wt_c = AA3_TO_1.get(wt_aa.strip().upper(), wt_aa.strip().upper())
        mut_c = AA3_TO_1.get(mut_aa.strip().upper(), mut_aa.strip().upper())

        sim = MutationSimulatorEngine.simulate_mutation(
            protein_symbol=protein_symbol,
            position=position,
            wt_aa=wt_c,
            mut_aa=mut_c,
            reference_sequence=reference_sequence,
        )
        if not sim.get("valid", False):
            status = VariantMappingStatus.REFERENCE_MISMATCH if "mismatch" in sim.get("error", "").lower() else VariantMappingStatus.UNVERIFIED
            return VariantAnalysisResult(
                valid=False,
                protein_symbol=protein_symbol,
                mutation_notation=f"{wt_c}{position}{mut_c}",
                position=position,
                wt_aa=wt_c,
                mut_aa=mut_c,
                mapping_status=status,
                error=sim.get("error"),
            )

        consequence = VariantConsequence.SYNONYMOUS if wt_c == mut_c else VariantConsequence.MISSENSE
        mapping_status = VariantMappingStatus.VERIFIED if reference_sequence else VariantMappingStatus.UNVERIFIED

        return VariantAnalysisResult(
            valid=True,
            protein_symbol=protein_symbol,
            mutation_notation=f"{wt_c}{position}{mut_c}",
            position=position,
            wt_aa=wt_c,
            mut_aa=mut_c,
            consequence=consequence,
            mapping_status=mapping_status,
            grantham_distance=grantham_distance(wt_c, mut_c),
            blosum62_score=blosum62_score(wt_c, mut_c),
            physicochemical_change_score=sim.get("physicochemical_change_score"),
            limitations=[
                "Grantham distance, BLOSUM62, and physicochemical score are substitution baselines, not clinical pathogenicity predictions."
            ],
        )


variant_service = VariantAnalysisService()

