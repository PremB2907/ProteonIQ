from unittest.mock import MagicMock, patch
import requests
from backend.alphafold import AlphaFoldClient
from backend.provenance import AvailabilityStatus, ValidationStatus


def test_alphafold_valid_plddt():
    client = AlphaFoldClient()
    pdb_text = (
        "ATOM      1  CA  ALA A   1      10.000  10.000  10.000  1.00 95.00           C\n"
        "ATOM      2  CA  GLY A   2      12.000  12.000  12.000  1.00 75.00           C\n"
    )
    meta_resp = MagicMock(status_code=200)
    meta_resp.json.return_value = [{"entryId": "AF-P04637-F1", "uniprotAccession": "P04637", "pdbUrl": "https://example.org/p.pdb"}]
    pdb_resp = MagicMock(status_code=200, text=pdb_text)

    with patch("backend.alphafold.requests.get", side_effect=[meta_resp, pdb_resp]):
        res = client.fetch_structure_metadata("P04637")

    assert res["availability"] == AvailabilityStatus.LIVE.value
    assert res["validation"] == ValidationStatus.VERIFIED.value
    assert res["is_synthetic"] is False
    assert res["plddt_scores"] == [95.0, 75.0]
    assert res["metrics"]["mean_plddt"] == 85.0
    assert res["metrics"]["num_residues"] == 2


def test_alphafold_empty_and_invalid_confidence():
    client = AlphaFoldClient()
    scores = client._extract_plddt_from_pdb(
        "ATOM      1  CA  ALA A   1      10.000  10.000  10.000  1.00 150.00           C\n"
        "ATOM      2  CA  ALA A   2      10.000  10.000  10.000  1.00 -5.00           C\n"
    )
    assert scores == []
    metrics = client._calculate_confidence_metrics(scores)
    assert metrics["mean_plddt"] is None
    assert metrics["very_high_pct"] is None
    assert metrics["num_residues"] == 0


def test_alphafold_timeout_and_http_failure_no_synthetic():
    client = AlphaFoldClient()
    with patch("backend.alphafold.requests.get", side_effect=requests.Timeout("timeout")):
        res = client.fetch_structure_metadata("P04637")
    assert res["availability"] == AvailabilityStatus.UNAVAILABLE.value
    assert res["is_synthetic"] is False
    assert res["plddt_scores"] == []
    assert res["metrics"]["mean_plddt"] is None
    assert res["metrics"]["num_residues"] == 0

    fail_resp = MagicMock(status_code=503)
    with patch("backend.alphafold.requests.get", return_value=fail_resp):
        res2 = client.fetch_structure_metadata("P04637")
    assert res2["availability"] == AvailabilityStatus.UNAVAILABLE.value
    assert res2["pdb_id"] is None

