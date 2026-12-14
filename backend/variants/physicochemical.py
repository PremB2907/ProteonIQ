"""
ProteonIQ - Grantham Distance (1974) & BLOSUM62 (1992) Baselines
"""

from typing import Dict, Optional, Tuple

AA3_TO_1: Dict[str, str] = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C",
    "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
    "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P",
    "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}

# Grantham (1974) amino acid composition, polarity, and molecular volume
_GRANTHAM_PARAMS: Dict[str, Tuple[float, float, float]] = {
    "S": (1.42, 9.2, 32.0), "R": (0.65, 10.5, 124.0), "L": (0.00, 4.9, 111.0),
    "P": (0.39, 8.0, 32.5), "T": (0.71, 8.6, 61.0), "A": (0.00, 8.1, 31.0),
    "V": (0.00, 5.9, 84.0), "G": (0.74, 9.0, 3.0), "I": (0.00, 5.2, 111.0),
    "F": (0.00, 5.2, 132.0), "Y": (0.20, 6.2, 136.0), "C": (2.75, 5.5, 55.0),
    "H": (0.58, 10.4, 96.0), "Q": (0.89, 10.5, 85.0), "N": (1.33, 11.6, 56.0),
    "K": (0.33, 11.3, 119.0), "D": (1.38, 13.0, 54.0), "E": (0.92, 12.3, 83.0),
    "M": (0.00, 5.7, 105.0), "W": (0.13, 5.4, 170.0),
}


def grantham_distance(aa1: str, aa2: str) -> Optional[int]:
    """Computes symmetric Grantham (1974) distance between two standard amino acids."""
    a1, a2 = aa1.strip().upper(), aa2.strip().upper()
    if a1 not in _GRANTHAM_PARAMS or a2 not in _GRANTHAM_PARAMS:
        return None
    if a1 == a2:
        return 0
    c1, p1, v1 = _GRANTHAM_PARAMS[a1]
    c2, p2, v2 = _GRANTHAM_PARAMS[a2]
    d = ((1.833 * (c1 - c2) ** 2) + (0.1018 * (p1 - p2) ** 2) + (0.000399 * (v1 - v2) ** 2)) ** 0.5
    return int(round(d * 50.723))


# Subset of standard BLOSUM62 diagonal + common substitutions (Henikoff & Henikoff, 1992)
_BLOSUM62_DIAG = {
    "A": 4, "R": 5, "N": 6, "D": 6, "C": 9, "Q": 5, "E": 5, "G": 6, "H": 8, "I": 4,
    "L": 4, "K": 5, "M": 5, "F": 6, "P": 7, "S": 4, "T": 5, "W": 11, "Y": 7, "V": 4,
}
_BLOSUM62_PAIRS: Dict[Tuple[str, str], int] = {
    ("R", "H"): 0, ("H", "R"): 0, ("R", "Q"): 1, ("Q", "R"): 1,
    ("L", "R"): -2, ("R", "L"): -2, ("T", "M"): -1, ("M", "T"): -1,
    ("C", "G"): -3, ("G", "C"): -3, ("A", "E"): -1, ("E", "A"): -1,
    ("V", "I"): 3, ("I", "V"): 3, ("D", "E"): 2, ("E", "D"): 2,
}


def blosum62_score(aa1: str, aa2: str) -> Optional[int]:
    a1, a2 = aa1.strip().upper(), aa2.strip().upper()
    if a1 not in _BLOSUM62_DIAG or a2 not in _BLOSUM62_DIAG:
        return None
    if a1 == a2:
        return _BLOSUM62_DIAG[a1]
    return _BLOSUM62_PAIRS.get((a1, a2), -1)

