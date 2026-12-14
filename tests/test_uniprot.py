from unittest.mock import patch
from backend.uniprot import UniProtClient
from backend.provenance import ResponseStatus, ValidationStatus


def test_uniprot_valid_accession():
    client = UniProtClient()
    payload = {
        "primaryAccession": "P04637",
        "genes": [{"geneName": {"value": "TP53"}}],
        "proteinDescription": {"recommendedName": {"fullName": {"value": "Cellular tumor antigen p53"}}},
        "organism": {"scientificName": "Homo sapiens"},
        "sequence": {"value": "MEEPQ", "length": 5},
        "comments": [],
    }
    with patch("backend.uniprot.http_client.get_json", return_value=(ResponseStatus.SUCCESS, payload, None, "req1")):
        res = client.fetch_by_accession("P04637")
    assert res is not None
    assert res["uniprot_id"] == "P04637"
    assert res["sequence"] == "MEEPQ"
    assert res["validation"] == ValidationStatus.VERIFIED.value
    assert res["is_synthetic"] is False


def test_uniprot_sequence_length_mismatch():
    client = UniProtClient()
    payload = {
        "primaryAccession": "P04637",
        "sequence": {"value": "MEEPQ", "length": 10},
    }
    with patch("backend.uniprot.http_client.get_json", return_value=(ResponseStatus.SUCCESS, payload, None, "req2")):
        res = client.fetch_by_accession("P04637")
    assert res["validation"] == ValidationStatus.INVALID.value


def test_uniprot_timeout_returns_none_no_dummy_sequence():
    client = UniProtClient()
    with patch("backend.uniprot.http_client.get_json", return_value=(ResponseStatus.TIMEOUT, None, "Timeout", "req3")):
        assert client.fetch_by_accession("P04637") is None
        assert client.search_by_query("TP53") is None
