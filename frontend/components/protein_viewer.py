"""
ProteonIQ - 3Dmol.js Interactive Protein Structure Viewer Component
Renders 3D PDB structures in HTML iframe with customizable style and pLDDT color schemes.
"""

import streamlit as st


def render_3dmol_viewer(pdb_id: str, pdb_url: str = "", height: int = 480) -> None:
    """Embeds an interactive 3Dmol.js WebGL canvas displaying the protein structure."""
    if not pdb_id:
        pdb_id = "AF-P04637-F1"

    # HTML string embedding 3Dmol.js CDN
    html_code = f"""
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <div id="gmol" style="width: 100%; height: {height}px; position: relative; border-radius: 12px; border: 1px solid rgba(0, 242, 254, 0.2); background-color: #0B0F19;">
        <div style="position: absolute; top: 10px; left: 10px; z-index: 100; background: rgba(18, 26, 43, 0.85); backdrop-filter: blur(8px); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 8px; padding: 6px 12px; display: flex; gap: 8px;">
            <button onclick="setStyle('cartoon')" style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 4px; padding: 4px 10px; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Cartoon</button>
            <button onclick="setStyle('sphere')" style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 4px; padding: 4px 10px; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Sphere</button>
            <button onclick="setStyle('stick')" style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 4px; padding: 4px 10px; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Sticks</button>
            <button onclick="setStyle('surface')" style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 4px; padding: 4px 10px; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Surface</button>
            <button onclick="viewer.zoomTo()" style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 4px; padding: 4px 10px; font-size: 0.78rem; font-weight: 600; cursor: pointer;">Reset View</button>
        </div>
    </div>

    <script>
        let viewer = $3Dmol.createViewer("gmol", {{
            backgroundColor: "0x0B0F19"
        }});

        let pdbUri = "{pdb_url}" || "https://alphafold.ebi.ac.uk/files/{pdb_id}-model_v4.pdb";

        $3Dmol.download("url:" + pdbUri, viewer, {{multimodel: false, frames: false}}, function() {{
            viewer.setStyle({{}}, {{cartoon: {{color: 'spectrum'}}}});
            viewer.zoomTo();
            viewer.render();
        }});

        function setStyle(styleType) {{
            viewer.removeAllSurfaces();
            if (styleType === 'cartoon') {{
                viewer.setStyle({{}}, {{cartoon: {{color: 'spectrum'}}}});
            }} else if (styleType === 'sphere') {{
                viewer.setStyle({{}}, {{sphere: {{scale: 0.3, color: 'spectrum'}}}});
            }} else if (styleType === 'stick') {{
                viewer.setStyle({{}}, {{stick: {{radius: 0.15, color: 'spectrum'}}}});
            }} else if (styleType === 'surface') {{
                viewer.setStyle({{}}, {{cartoon: {{color: 'spectrum'}}}});
                viewer.addSurface($3Dmol.SurfaceType.VDW, {{opacity: 0.65, color: 'spectrum'}});
            }}
            viewer.render();
        }}
    </script>
    """

    st.html(html_code)
