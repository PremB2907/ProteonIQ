from unittest.mock import patch
from backend.rcsb import RCSBClient
from backend.provenance import AvailabilityStatus, ResponseStatus


def test_rcsb_valid_and_invalid():
    client = RCSBClient()
    bad = client.fetch_entry("INVALID")
    assert bad.response_status == ResponseStatus.VALIDATION_FAILED
    assert bad.availability == AvailabilityStatus.UNAVAILABLE

    mock_payload = {
        "struct": {"title": "Crystal structure of p53"},
        "exptl": [{"method": "X-RAY DIFFRACTION"}],
        "rcsb_entry_info": {"resolution_combined": [2.2], "polymer_entity_count": 2},
        "rcsb_accession_info": {"initial_release_date": "1994-07-15"},
    }
    with patch("backend.rcsb.http_client.get_json", return_value=(ResponseStatus.SUCCESS, mock_payload, None, "req1")):
        ok = client.fetch_entry("1TUP")
    assert ok.availability == AvailabilityStatus.LIVE
    assert ok.data["pdb_id"] == "1TUP"
    assert ok.data["resolution_angstrom"] == 2.2

