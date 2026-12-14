"""
ProteonIQ - Educational Molecular Interaction Explorer
Replaces unverified hardcoded docking affinities with explicit demonstration/relationship metadata.
Genuine molecular docking is not executed in this phase.
"""

from typing import Dict, Any, List
from backend.provenance import AvailabilityStatus, ValidationStatus, utc_now_iso

EDUCATIONAL_INTERACTIONS: Dict[str, List[Dict[str, Any]]] = {
    "TP53": [
        {
            "name": "APR-246 (Eprenetapopt)",
            "relationship_type": "Direct Covalent Reactivator (Investigational)",
            "direct_target": "TP53",
            "clinical_phase": "Phase III Clinical Trial",
            "source_id": "NCI-APR246",
            "validation_status": ValidationStatus.UNVERIFIED.value,
            "description": "Reported to covalently modify cysteine residues in mutant p53.",
        },
        {
            "name": "Nutlin-3a",
            "relationship_type": "Indirect Pathway Modulator (Targets MDM2, not TP53)",
            "direct_target": "MDM2",
            "clinical_phase": "Investigational",
            "source_id": "CHEMBL191334",
            "validation_status": ValidationStatus.UNVERIFIED.value,
            "description": "Inhibits MDM2 to prevent p53 degradation; does not directly bind TP53.",
        },
    ],
    "EGFR": [
        {
            "name": "Osimertinib (AZD9291)",
            "relationship_type": "Direct Irreversible Kinase Inhibitor",
            "direct_target": "EGFR",
            "clinical_phase": "FDA Approved",
            "source_id": "CHEMBL3353410",
            "validation_status": ValidationStatus.UNVERIFIED.value,
            "description": "Targets Cys797 in the EGFR ATP-binding cleft.",
        },
    ],
    "BRCA1": [
        {
            "name": "Olaparib (Lynparza)",
            "relationship_type": "Synthetic Lethality (Targets PARP1/2, not BRCA1)",
            "direct_target": "PARP1/PARP2",
            "clinical_phase": "FDA Approved",
            "source_id": "CHEMBL521686",
            "validation_status": ValidationStatus.UNVERIFIED.value,
            "description": "Inhibits PARP1/2 in BRCA1-deficient tumors; does not directly bind BRCA1.",
        },
    ],
    "ACE2": [
        {
            "name": "Nirmatrelvir (Paxlovid Component)",
            "relationship_type": "Pathway / Disease Context (Targets SARS-CoV-2 Mpro, not ACE2)",
            "direct_target": "SARS-CoV-2 Mpro",
            "clinical_phase": "FDA Approved",
            "source_id": "CHEMBL4802135",
            "validation_status": ValidationStatus.UNVERIFIED.value,
            "description": "Inhibits SARS-CoV-2 main protease; does not directly bind human ACE2.",
        },
    ],
}


class DrugDockingEngine:
    """Educational Molecular Interaction Explorer. Does not execute molecular docking."""

    @staticmethod
    def get_ligands_for_protein(protein_symbol: str, demonstration_mode: bool = False) -> Dict[str, Any]:
        """Returns educational interaction records only when demonstration_mode is explicitly enabled."""
        if not demonstration_mode:
            return {
                "availability": AvailabilityStatus.UNAVAILABLE.value,
                "validation": ValidationStatus.UNVERIFIED.value,
                "is_synthetic": False,
                "docking_executed": False,
                "records": [],
                "message": "Genuine molecular docking is not available. Enable Demonstration Mode to view educational interaction examples.",
                "retrieved_at_utc": utc_now_iso(),
            }

        records = EDUCATIONAL_INTERACTIONS.get(protein_symbol.strip().upper(), [])
        return {
            "availability": AvailabilityStatus.DEMO.value,
            "validation": ValidationStatus.UNVERIFIED.value,
            "is_synthetic": True,
            "docking_executed": False,
            "records": records,
            "message": "DEMONSTRATION MODE: Educational interaction metadata only. No docking simulation was executed.",
            "retrieved_at_utc": utc_now_iso(),
        }
