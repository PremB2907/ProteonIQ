"""
ProteonIQ - Coordinate-Derived Structural Geometry & Kabsch Superposition
"""

import math
from typing import Dict, List, Optional, Tuple
import numpy as np
from backend.structure.models import ResidueIdentity, StructureGeometry


def parse_pdb_ca_coordinates(pdb_content: str, structure_id: str = "PDB") -> Tuple[List[ResidueIdentity], np.ndarray, int]:
    """Extracts unique C-alpha coordinates, chain/insertion-aware ResidueIdentity, and total ATOM count."""
    residues: List[ResidueIdentity] = []
    coords: List[List[float]] = []
    seen = set()
    atom_count = 0

    for line in pdb_content.splitlines():
        if not line.startswith("ATOM  "):
            continue
        atom_count += 1
        atom_name = line[12:16].strip()
        if atom_name != "CA":
            continue
        try:
            chain_id = line[21].strip() or "A"
            resnum = int(line[22:26].strip())
            icode = line[26].strip()
            resname = line[17:20].strip()
            x = float(line[30:38].strip())
            y = float(line[38:46].strip())
            z = float(line[46:54].strip())
            if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(z)):
                continue
        except (ValueError, IndexError):
            continue

        key = (chain_id, resnum, icode)
        if key in seen:
            continue
        seen.add(key)
        residues.append(
            ResidueIdentity(
                structure_id=structure_id,
                chain_id=chain_id,
                author_resnum=resnum,
                insertion_code=icode,
                resname=resname,
            )
        )
        coords.append([x, y, z])

    arr = np.array(coords, dtype=float) if coords else np.empty((0, 3), dtype=float)
    return residues, arr, atom_count


def compute_geometry(pdb_content: str, structure_id: str = "PDB", contact_threshold: float = 8.0) -> Optional[StructureGeometry]:
    residues, coords, atom_count = parse_pdb_ca_coordinates(pdb_content, structure_id)
    if len(coords) == 0:
        return None

    centroid = coords.mean(axis=0)
    diffs = coords - centroid
    rg = float(np.sqrt(np.mean(np.sum(diffs ** 2, axis=1))))

    # Bounded C-alpha contact count (|i - j| >= 2)
    n = len(coords)
    contacts = 0
    if n <= 2000:
        dmat = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
        iu, ju = np.triu_indices(n, k=2)
        contacts = int(np.sum(dmat[iu, ju] <= contact_threshold))

    chains = {r.chain_id for r in residues}
    return StructureGeometry(
        atom_count=atom_count,
        residue_count=len(residues),
        chain_count=len(chains),
        centroid=[round(float(v), 3) for v in centroid],
        unweighted_rg_angstrom=round(rg, 3),
        ca_contact_count=contacts,
        contact_threshold_angstrom=contact_threshold,
    )


def kabsch_rmsd(ref_coords: np.ndarray, mob_coords: np.ndarray) -> float:
    """Computes Kabsch-aligned RMSD in Angstroms between corresponding coordinate arrays."""
    if ref_coords.shape != mob_coords.shape or len(ref_coords) < 3:
        raise ValueError("Corresponding coordinate arrays of shape (N, 3) with N >= 3 required.")
    p = ref_coords - ref_coords.mean(axis=0)
    q = mob_coords - mob_coords.mean(axis=0)
    h = q.T @ p
    u, _, vt = np.linalg.svd(h)
    d = np.linalg.det(vt.T @ u.T)
    r = vt.T @ np.diag([1.0, 1.0, d]) @ u.T
    q_aligned = q @ r.T
    return round(float(np.sqrt(np.mean(np.sum((p - q_aligned) ** 2, axis=1)))), 4)


def validate_pae_matrix(pae: List[List[float]], expected_len: int) -> Dict[str, object]:
    """Validates PAE matrix dimensions, finiteness, and non-negativity without symmetrizing."""
    if not pae or len(pae) != expected_len:
        return {"valid": False, "error": "PAE row count mismatch."}
    for row in pae:
        if len(row) != expected_len:
            return {"valid": False, "error": "PAE column count mismatch."}
        for val in row:
            if not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
                return {"valid": False, "error": "Invalid PAE value."}
    return {"valid": True, "dimensions": (expected_len, expected_len)}

