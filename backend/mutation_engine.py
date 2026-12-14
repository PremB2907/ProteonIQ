"""
ProteonIQ - Educational Amino Acid Physicochemical Change Simulator
Computes an uncalibrated, dimensionless Amino Acid Physicochemical Change Score.
NOT a thermodynamic (ΔΔG) or clinical pathogenicity prediction model.
"""

from typing import Dict, Any, Optional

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
        {"position": 175, "wt": "R", "mut": "H", "disease": "Li-Fraumeni Syndrome / Multi-Cancer Risk", "impact": "DNA Binding Domain structural disruption"},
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
}


class MutationSimulatorEngine:
    """Computes an educational, dimensionless Amino Acid Physicochemical Change Score."""

    @staticmethod
    def simulate_mutation(
        protein_symbol: str,
        position: int,
        wt_aa: str,
        mut_aa: str,
        reference_sequence: Optional[str] = None,
    ) -> Dict[str, Any]:
        wt_clean = wt_aa.strip().upper()
        mut_clean = mut_aa.strip().upper()

        if wt_clean not in AMINO_ACID_PROPERTIES:
            return {"valid": False, "error": f"Unsupported wild-type amino acid: '{wt_aa}'"}
        if mut_clean not in AMINO_ACID_PROPERTIES:
            return {"valid": False, "error": f"Unsupported mutant amino acid: '{mut_aa}'"}
        if not isinstance(position, int) or position < 1:
            return {"valid": False, "error": f"Invalid residue position: {position}. Must be >= 1."}

        if reference_sequence is not None:
            if not reference_sequence:
                return {"valid": False, "error": "Reference protein sequence is unavailable."}
            if position > len(reference_sequence):
                return {
                    "valid": False,
                    "error": f"Position {position} exceeds sequence length ({len(reference_sequence)}).",
                }
            actual_wt = reference_sequence[position - 1].upper()
            if actual_wt != wt_clean:
                return {
                    "valid": False,
                    "error": f"Wild-type mismatch at position {position}: expected '{actual_wt}', got '{wt_clean}'.",
                    "expected_wt": actual_wt,
                }

        wt_info = AMINO_ACID_PROPERTIES[wt_clean]
        mut_info = AMINO_ACID_PROPERTIES[mut_clean]

        charge_delta = mut_info["charge"] - wt_info["charge"]
        hydrophobicity_delta = round(mut_info["hydrophobicity"] - wt_info["hydrophobicity"], 2)
        mass_delta = round(mut_info["mass"] - wt_info["mass"], 1)

        if wt_clean == mut_clean:
            score = 0.0
            classification = "Synonymous / Identical Substitution (No Physicochemical Change)"
            risk_color = "#34D399"
        else:
            is_charge_change = abs(charge_delta) > 0
            is_aromatic_change = ("Aromatic" in wt_info["type"]) != ("Aromatic" in mut_info["type"])
            is_proline = (wt_clean == "P") or (mut_clean == "P")
            score = 0.5 + abs(hydrophobicity_delta) * 0.45
            if is_charge_change:
                score += 1.2
            if is_aromatic_change:
                score += 0.9
            if is_proline:
                score += 1.5
            score = round(score, 2)

            if score > 2.5:
                classification = "High Physicochemical Divergence (Educational Heuristic)"
                risk_color = "#FB7185"
            elif score > 1.4:
                classification = "Moderate Physicochemical Divergence (Educational Heuristic)"
                risk_color = "#FBBF24"
            else:
                classification = "Low Physicochemical Divergence (Educational Heuristic)"
                risk_color = "#34D399"

        hotspot_match = None
        for item in KNOWN_HOTSPOTS.get(protein_symbol.strip().upper(), []):
            if item["position"] == position and item["wt"] == wt_clean and item["mut"] == mut_clean:
                hotspot_match = item
                break

        return {
            "valid": True,
            "protein": protein_symbol,
            "mutation": f"{wt_clean}{position}{mut_clean}",
            "position": position,
            "wt_amino_acid": wt_info,
            "mut_amino_acid": mut_info,
            "charge_delta": charge_delta,
            "hydrophobicity_delta": hydrophobicity_delta,
            "mass_delta": mass_delta,
            "physicochemical_change_score": score,
            "classification": classification,
            "risk_color": risk_color,
            "hotspot_match": hotspot_match,
            "is_calibrated": False,
            "disclaimer": "Educational, uncalibrated physicochemical heuristic only. Not a thermodynamic (ΔΔG) or clinical pathogenicity prediction.",
        }
