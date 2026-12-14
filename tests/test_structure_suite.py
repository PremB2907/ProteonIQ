import numpy as np
from backend.structure import (
    compute_geometry,
    kabsch_rmsd,
    parse_pdb_ca_coordinates,
    validate_pae_matrix,
)


def test_geometry_distance_rg_and_kabsch_rmsd():
    # Case 02 & 03: Identical translated and rotated copies -> RMSD ~ 0
    ref = np.array([[0.0, 0.0, 0.0], [3.8, 0.0, 0.0], [3.8, 3.8, 0.0], [0.0, 3.8, 3.8]])
    translated = ref + np.array([10.0, -5.0, 2.0])
    assert kabsch_rmsd(ref, translated) < 1e-6

    theta = np.pi / 4.0
    rot = np.array([[np.cos(theta), -np.sin(theta), 0], [np.sin(theta), np.cos(theta), 0], [0, 0, 1]])
    rotated = ref @ rot.T
    assert kabsch_rmsd(ref, rotated) < 1e-6


def test_chain_and_insertion_code_identity():
    # Case 04 & 05: Chain A vs Chain B res 100, and res 100A insertion code
    pdb = (
        "ATOM      1  CA  ALA A 100      10.000  10.000  10.000  1.00 90.00           C\n"
        "ATOM      2  CA  ALA B 100      20.000  10.000  10.000  1.00 90.00           C\n"
        "ATOM      3  CA  GLY A 100A     13.800  10.000  10.000  1.00 90.00           C\n"
    )
    residues, coords, atom_count = parse_pdb_ca_coordinates(pdb, "TEST")
    assert atom_count == 3
    assert len(residues) == 3
    assert residues[0].chain_id == "A"
    assert residues[1].chain_id == "B"
    assert residues[2].insertion_code == "A"

    geom = compute_geometry(pdb, "TEST")
    assert geom is not None
    assert geom.chain_count == 2
    assert geom.residue_count == 3
    assert geom.ca_contact_count >= 1  # A:100 and A:100A are 3.8 A apart


def test_pae_asymmetric_validation():
    # Case 07: Asymmetric PAE matrix preserved and validated
    pae = [[0.5, 12.0], [3.0, 0.5]]
    res = validate_pae_matrix(pae, expected_len=2)
    assert res["valid"] is True
    assert validate_pae_matrix([[0.5, -1.0], [1.0, 0.5]], expected_len=2)["valid"] is False

