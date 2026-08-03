"""
ProteonIQ - In-Silico 3D Mutation Impact Simulator Engine
Computes amino acid substitution property changes, hydrophobic delta, side-chain clash indices,
predicted free energy stability (ΔΔG kcal/mol), and functional impact scores.
"""

from typing import Dict, Any, List

AMINO_ACID_PROPERTIES = {
    "A": {"name": "Alanine", "type": "Non-polar", "charge": 0, "hydrophobicity": 1.8, "mass": 89.1},
    "R": {"name": "Arginine", "type": "Basic Positive", "charge": 1, "hydrophobicity": -4.5, "mass": 174.2},
    "N": {"name": "Asparagine", "type": "Polar Uncharged", "charge": 0, "hydrophobicity": -3.5, "mass": 132.1},
    "D": {"name": "Aspartate", "type": "Acidic Negative", "charge": -1, "hydrophobicity": -3.5, "mass": 133.1},
    "C": {"name": "Cysteine", "type": "Polar Uncharged", "charge": 0, "hydrophobicity": 2.5, "mass": 121.2},
    "E": {"name": "Glutamate", "type": "Acidic Negative", "charge": -1, "hydrophobicity": -3.5, "mass": 147.1},
    "Q": {"name": "Glutamine", "type": "Polar Uncharged", "charge": 0, "hydrophobicity": -3.5, "mass": 146.1},
    "G": {"name": "Glycine", "type": "Non-polar", "charge": 0, "hydrophobicity": -0.4, "mass": 75.1},
    "H": {"name": "Histidine", "type": "Basic Positive", "charge": 0.5, "hydrophobicity": -3.2, "mass": 155.2},
    "I": {"name": "Isoleucine", "type": "Non-polar", "charge": 0, "hydrophobicity": 4.5, "mass": 131.2},
    "L": {"name": "Leucine", "type": "Non-polar", "charge": 0, "hydrophobicity": 3.8, "mass": 131.2},
    "K": {"name": "Lysine", "type": "Basic Positive", "charge": 1, "hydrophobicity": -3.9, "mass": 146.2},
    "M": {"name": "Methionine", "type": "Non-polar", "charge": 0, "hydrophobicity": 1.9, "mass": 149.2},
    "F": {"name": "Phenylalanine", "type": "Aromatic Non-polar", "charge": 0, "hydrophobicity": 2.8, "mass": 165.2},
    "P": {"name": "Proline", "type": "Rigid Cyclic", "charge": 0, "hydrophobicity": -1.6, "mass": 115.1},
    "S": {"name": "Serine", "type": "Polar Uncharged", "charge": 0, "hydrophobicity": -0.8, "mass": 105.1},
    "T": {"name": "Threonine", "type": "Polar Uncharged", "charge": 0, "hydrophobicity": -0.7, "mass": 119.1},
    "W": {"name": "Tryptophan", "type": "Aromatic Non-polar", "charge": 0, "hydrophobicity": -0.9, "mass": 204.2},
    "Y": {"name": "Tyrosine", "type": "Aromatic Polar", "charge": 0, "hydrophobicity": -1.3, "mass": 181.2},
    "V": {"name": "Valine", "type": "Non-polar", "charge": 0, "hydrophobicity": 4.2, "mass": 117.1},
}

KNOWN_HOTSPOTS = {
    "TP53": [
        {"position": 175, "wt": "R", "mut": "H", "disease": "Li-Fraumeni Syndrome / Multi-Cancer Risk", "impact": "High Structural Disruption (DNA Binding Domain)"},
        {"position": 248, "wt": "R", "mut": "Q", "disease": "Li-Fraumeni Syndrome", "impact": "Direct Contact DNA Binding Loss"},
        {"position": 273, "wt": "R", "mut": "H", "disease": "Li-Fraumeni & Colorectal Cancer", "impact": "Electrostatic Contact Salt-Bridge Rupture"},
    ],
    "BRCA1": [
        {"position": 61, "wt": "C", "mut": "G", "disease": "Hereditary Breast & Ovarian Cancer", "impact": "RING Finger Domain Zinc-Coordinating Disruption"},
        {"position": 1708, "wt": "A", "mut": "E", "disease": "Ovarian Cancer Risk", "impact": "BRCT Domain Phospho-Serine Binding Pocket Collapse"},
    ],
    "EGFR": [
        {"position": 858, "wt": "L", "mut": "R", "disease": "Non-Small Cell Lung Cancer (NSCLC)", "impact": "Kinase Activation Loop Constitutive Hyperactivation"},
        {"position": 790, "wt": "T", "mut": "M", "disease": "Gefitinib/Erlotinib Resistance", "impact": "Gatekeeper Steric Hindrance Clash"},
    ],
    "CFTR": [
        {"position": 508, "wt": "F", "mut": "DEL", "disease": "Cystic Fibrosis (Autosomal Recessive)", "impact": "NBD1 Domain Misfolding & Proteasomal Degradation"},
        {"position": 551, "wt": "G", "mut": "D", "disease": "Severe Gating Defect Cystic Fibrosis", "impact": "ATP-Dependent Channel Opening Failure"},
    ],
    "ACE2": [
        {"position": 31, "wt": "K", "mut": "E", "disease": "Altered Pathogen Interaction", "impact": "Disrupts SARS-CoV-2 Spike RBD Electrostatic Interface"},
        {"position": 353, "wt": "K", "mut": "A", "disease": "Receptor Binding Alteration", "impact": "Loss of Critical Hydrophobic Contact with Viral Spike"},
    ],
    "INS": [
        {"position": 89, "wt": "R", "mut": "C", "disease": "Neonatal Diabetes Mellitus", "impact": "Disrupts Proinsulin Processing & Disulfide Bond Formation"},
    ],
    "APP": [
        {"position": 717, "wt": "V", "mut": "I", "disease": "Early-Onset Familial Alzheimer's Disease", "impact": "Increases Abeta-42/40 Toxic Amyloid Peptide Ratio"},
        {"position": 693, "wt": "E", "mut": "Q", "disease": "Dutch-type Cerebral Amyloid Angiopathy", "impact": "Accelerates Vascular Amyloid Fibril Aggregation"},
    ],
    "TNF": [
        {"position": 29, "wt": "L", "mut": "P", "disease": "Severe Inflammatory Response Syndrome", "impact": "Alters Trimer Interface Stability"},
    ]
}


class MutationSimulatorEngine:
    """Predicts in-silico structural and thermodynamic impacts of amino acid mutations."""

    @staticmethod
    def simulate_mutation(protein_symbol: str, position: int, wt_aa: str, mut_aa: str) -> Dict[str, Any]:
        wt_info = AMINO_ACID_PROPERTIES.get(wt_aa.upper(), AMINO_ACID_PROPERTIES["A"])
        mut_info = AMINO_ACID_PROPERTIES.get(mut_aa.upper(), AMINO_ACID_PROPERTIES["G"])

        # Compute metric deltas
        charge_delta = mut_info["charge"] - wt_info["charge"]
        hydrophobicity_delta = round(mut_info["hydrophobicity"] - wt_info["hydrophobicity"], 2)
        mass_delta = round(mut_info["mass"] - wt_info["mass"], 1)

        # Estimate Steric Clash and ΔΔG (kcal/mol)
        is_charge_change = abs(charge_delta) > 0
        is_aromatic_change = ("Aromatic" in wt_info["type"]) != ("Aromatic" in mut_info["type"])
        is_proline = (wt_aa.upper() == "P") or (mut_aa.upper() == "P")

        # ΔΔG calculation heuristic (positive = destabilizing)
        ddg_score = 0.5 + abs(hydrophobicity_delta) * 0.45
        if is_charge_change:
            ddg_score += 1.2
        if is_aromatic_change:
            ddg_score += 0.9
        if is_proline:
            ddg_score += 1.5

        ddg_score = round(ddg_score, 2)

        # Pathogenicity Risk Determination
        if ddg_score > 2.5:
            classification = "Highly Pathogenic (De-stabilizing)"
            risk_color = "#FB7185"
        elif ddg_score > 1.4:
            classification = "Moderately Pathogenic (Variant of Uncertain Significance)"
            risk_color = "#FBBF24"
        else:
            classification = "Benign / Neutral Substitution"
            risk_color = "#34D399"

        # Check if known clinical hotspot
        hotspot_match = None
        for item in KNOWN_HOTSPOTS.get(protein_symbol.upper(), []):
            if item["position"] == position:
                hotspot_match = item
                break

        return {
            "protein": protein_symbol,
            "mutation": f"{wt_aa.upper()}{position}{mut_aa.upper()}",
            "position": position,
            "wt_amino_acid": wt_info,
            "mut_amino_acid": mut_info,
            "charge_delta": charge_delta,
            "hydrophobicity_delta": hydrophobicity_delta,
            "mass_delta": mass_delta,
            "predicted_ddg": ddg_score,
            "classification": classification,
            "risk_color": risk_color,
            "hotspot_match": hotspot_match,
            "steric_clash_index": min(100, int(ddg_score * 32)),
        }
