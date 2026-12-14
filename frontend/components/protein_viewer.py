"""
ProteonIQ - 3Dmol.js Interactive Protein Structure Viewer Component
Renders genuine 3D PDB structures only. Never silently falls back to synthetic helices or unrelated proteins.
"""

import json
from typing import Optional
import requests
import streamlit as st
import streamlit.components.v1 as components

_PDB_CACHE: dict[str, str] = {}


def fetch_pdb_content_backend(clean_id: str, pdb_url: str = "") -> Optional[str]:
    """Fetches genuine PDB file text on the Python backend. Returns None if unavailable."""
    if not clean_id:
        return None
    if clean_id in _PDB_CACHE:
        return _PDB_CACHE[clean_id]

    urls_to_try = []
    if pdb_url:
        urls_to_try.append(pdb_url)
    if clean_id.startswith("AF-"):
        urls_to_try.append(f"https://alphafold.ebi.ac.uk/files/{clean_id}-model_v4.pdb")

    for url in urls_to_try:
        try:
            resp = requests.get(url, timeout=6)
            if resp.status_code == 200 and "ATOM" in resp.text:
                _PDB_CACHE[clean_id] = resp.text
                return resp.text
        except Exception:
            continue

    return None


def render_3dmol_viewer(pdb_id: Optional[str], pdb_url: str = "", height: int = 480) -> None:
    """Embeds an interactive 3Dmol.js WebGL canvas or displays an explicit unavailable state."""
    clean_id = pdb_id.strip().upper() if pdb_id else ""
    pdb_string = fetch_pdb_content_backend(clean_id, pdb_url) if clean_id else None

    if not pdb_string:
        st.info(
            f"3D structure is currently unavailable for `{clean_id or 'selected protein'}`. "
            "No synthetic or unrelated fallback structure will be displayed."
        )
        return

    pdb_json_str = json.dumps(pdb_string)
    html_code = f"""
    <div id="container-3dmol" style="width: 100%; height: {height}px; position: relative; background: #0f172a; border-radius: 12px;"></div>
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <script>
      var viewer = $3Dmol.createViewer("container-3dmol", {{backgroundColor: "#0f172a"}});
      viewer.addModel({pdb_json_str}, "pdb");
      viewer.setStyle({{}}, {{cartoon: {{color: "spectrum"}}}});
      viewer.zoomTo();
      viewer.render();
    </script>
    """
    components.html(html_code, height=height + 10)
