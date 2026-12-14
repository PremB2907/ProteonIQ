from unittest.mock import MagicMock, patch
import requests
from backend.http_client import SafeHTTPClient
from backend.provenance import ResponseStatus


def test_http_client_success_and_disallowed_url():
    client = SafeHTTPClient()
    status, data, err, _ = client.get_json("Test", "https://evil.example.com/data.json")
    assert status == ResponseStatus.CONFIGURATION_ERROR
    assert "Disallowed" in err

    ok_resp = MagicMock(status_code=200, content=b'{"ok": true}', headers={"Content-Type": "application/json"})
    ok_resp.json.return_value = {"ok": True}
    with patch.object(client.session, "get", return_value=ok_resp):
        status, data, err, _ = client.get_json("UniProtKB", "https://rest.uniprot.org/uniprotkb/P04637.json")
    assert status == ResponseStatus.SUCCESS
    assert data == {"ok": True}


def test_http_client_retries_and_failures():
    client = SafeHTTPClient()
    r404 = MagicMock(status_code=404)
    with patch.object(client.session, "get", return_value=r404) as m:
        status, _, _, _ = client.get_json("UniProtKB", "https://rest.uniprot.org/uniprotkb/BAD.json", max_retries=2)
    assert status == ResponseStatus.NOT_FOUND
    assert m.call_count == 1  # No retry on 404

    r503 = MagicMock(status_code=503, headers={})
    r200 = MagicMock(status_code=200, content=b"{}", headers={"Content-Type": "application/json"})
    r200.json.return_value = {}
    with patch.object(client.session, "get", side_effect=[r503, r200]), patch("backend.http_client.time.sleep"):
        status, _, _, _ = client.get_json("UniProtKB", "https://rest.uniprot.org/uniprotkb/P04637.json", max_retries=2)
    assert status == ResponseStatus.SUCCESS

    with patch.object(client.session, "get", side_effect=requests.Timeout("t")), patch("backend.http_client.time.sleep"):
        status, _, _, _ = client.get_json("UniProtKB", "https://rest.uniprot.org/uniprotkb/P04637.json", max_retries=1)
    assert status == ResponseStatus.TIMEOUT

