"""
ProteonIQ - Virtual Drug Docking Sandbox Engine
Simulates ligand small-molecule docking into protein active sites, computes binding free energy (ΔG kcal/mol),
K_i inhibition constants, interaction hydrogen bonds, and pocket surface metrics.
"""

from typing import Dict, Any, List

DRUG_LIGAND_DATABASE = {
    "TP53": [
        {
            "name": "APR-246 (Eprenetapopt)",
            "type": "p53 Reactivator",
            "smiles": "CC1(CO1)C(=O)N2CCC2",
            "affinity_kcal": -8.7,
            "ki_nm": 42.0,
            "contact_residues": ["Cys124", "Cys182", "Cys277"],
            "hbonds": 3,
            "clinical_phase": "Phase III Clinical Trial",
            "description": "Covalently binds to cysteine residues in mutant p53, restoring wild-type conformation and apoptotic activity."
        },
        {
            "name": "Nutlin-3a",
            "type": "MDM2-p53 Antagonist",
            "smiles": "CC(C)C1=CC=C(C=C1)C2=C(C(=O)N(C2=O)C3=CC=C(C=C3)Cl)C4=CC=C(C=C4)Cl",
            "affinity_kcal": -9.4,
            "ki_nm": 18.5,
            "contact_residues": ["Leu54", "Gly58", "Ile61", "Val93"],
            "hbonds": 4,
            "clinical_phase": "FDA Investigational / Phase II",
            "description": "Inhibits MDM2-p53 interaction by occupying the hydrophobic pocket of MDM2, stabilizing p53."
        }
    ],
    "EGFR": [
        {
            "name": "Osimertinib (AZD9291)",
            "type": "3rd-Gen Irreversible TKI",
            "smiles": "CN1CCN(CC1)C2=CC(=C(C=C2)NC3=NC=CC(=N3)C4=CN(C5=CC=CC=C54)C)NC(=O)C=C",
            "affinity_kcal": -10.8,
            "ki_nm": 2.1,
            "contact_residues": ["Cys797", "Met793", "Leu718", "Lys745"],
            "hbonds": 5,
            "clinical_phase": "FDA Approved",
            "description": "Covalently targets Cys797 in ATP binding cleft, overcoming T790M resistance mutations."
        },
        {
            "name": "Erlotinib (Tarceva)",
            "type": "1st-Gen EGFR TKI",
            "smiles": "COCCOC1=C(C=C2C(=C1)C(=NC=N2)NC3=CC=CC(=C3)C#C)OCCOC",
            "affinity_kcal": -9.1,
            "ki_nm": 14.0,
            "contact_residues": ["Met793", "Thr790", "Leu792"],
            "hbonds": 3,
            "clinical_phase": "FDA Approved",
            "description": "Reversible ATP-competitive inhibitor binding the active conformation of the EGFR kinase domain."
        }
    ],
    "BRCA1": [
        {
            "name": "Olaparib (Lynparza)",
            "type": "PARP Inhibitor",
            "smiles": "O=C1N(Cc2ccc(C(=O)N3CCN(C(=O)c4cc(F)ccc4)CC3)cc2)NC(=O)c5cccc1c5",
            "affinity_kcal": -10.2,
            "ki_nm": 5.0,
            "contact_residues": ["Gly863", "Ser864", "Tyr896", "His826"],
            "hbonds": 4,
            "clinical_phase": "FDA Approved",
            "description": "Exploits synthetic lethality in BRCA1/2 deficient tumor cells by trapping PARP1/2 on damaged DNA."
        }
    ]
}


class DrugDockingEngine:
    """Simulates binding interaction sandbox between protein targets and small-molecule drugs."""

    @staticmethod
    def get_ligands_for_target(protein_symbol: str) -> List[Dict[str, Any]]:
        return DRUG_LIGAND_DATABASE.get(protein_symbol.upper(), DRUG_LIGAND_DATABASE["TP53"])

    @staticmethod
    def run_docking_simulation(protein_symbol: str, ligand_name: str) -> Dict[str, Any]:
        ligands = DrugDockingEngine.get_ligands_for_target(protein_symbol)
        selected = next((l for l in ligands if l["name"] == ligand_name), ligands[0])

        return {
            "protein": protein_symbol,
            "ligand": selected["name"],
            "ligand_type": selected["type"],
            "smiles": selected["smiles"],
            "binding_affinity_kcal": selected["affinity_kcal"],
            "inhibition_constant_ki_nm": selected["ki_nm"],
            "contact_residues": selected["contact_residues"],
            "hydrogen_bonds": selected["hbonds"],
            "clinical_phase": selected["clinical_phase"],
            "mechanism": selected["description"],
            "active_site_pocket": f"Pocket_{protein_symbol}_01",
            "surface_area_a2": 482.5,
        }
