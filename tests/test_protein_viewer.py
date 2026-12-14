from unittest.mock import patch
import requests
from frontend.components.protein_viewer import fetch_pdb_content_backend


def test_protein_viewer_no_synthetic_fallback():
    with patch("frontend.components.protein_viewer.requests.get", side_effect=requests.Timeout("timeout")):
        res = fetch_pdb_content_backend("UNKNOWN_PROTEIN_XYZ")
    assert res is None

