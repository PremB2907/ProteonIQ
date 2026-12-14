from unittest.mock import MagicMock, patch
import requests
from backend.pubmed import PubMedClient
from backend.provenance import AvailabilityStatus, ValidationStatus


def test_pubmed_success():
    client = PubMedClient()
    esearch = MagicMock(status_code=200)
    esearch.json.return_value = {"esearchresult": {"idlist": ["12345"]}}
    esummary = MagicMock(status_code=200)
    esummary.json.return_value = {
        "result": {
            "12345": {
                "title": "Real Study Title",
                "authors": [{"name": "Doe J"}],
                "source": "Nature",
                "pubdate": "2024",
            }
        }
    }
    with patch("backend.pubmed.requests.get", side_effect=[esearch, esummary]):
        res = client.search_literature_with_status("TP53")
    assert res.availability == AvailabilityStatus.LIVE
    assert res.validation == ValidationStatus.VERIFIED
    assert len(res.data) == 1
    assert res.data[0]["pmid"] == "12345"


def test_pubmed_empty_vs_unavailable():
    client = PubMedClient()
    empty_resp = MagicMock(status_code=200)
    empty_resp.json.return_value = {"esearchresult": {"idlist": []}}
    with patch("backend.pubmed.requests.get", return_value=empty_resp):
        res = client.search_literature_with_status("NONEXISTENTXYZ")
    assert res.availability == AvailabilityStatus.LIVE
    assert res.error == "NO_RESULTS"
    assert res.data == []

    with patch("backend.pubmed.requests.get", side_effect=requests.Timeout("timeout")):
        res2 = client.search_literature_with_status("TP53")
    assert res2.availability == AvailabilityStatus.UNAVAILABLE
    assert "PROVIDER_UNAVAILABLE" in res2.error
    assert res2.data == []

