"""
ProteonIQ - 3Dmol.js Interactive Protein Structure Viewer Component
Renders 3D PDB structures in HTML iframe with customizable style and pLDDT color schemes.
"""

import streamlit.components.v1 as components


def render_3dmol_viewer(pdb_id: str, pdb_url: str = "", height: int = 480) -> None:
    """Embeds an interactive 3Dmol.js WebGL canvas displaying the protein structure."""
    if not pdb_id:
        pdb_id = "AF-P04637-F1"

    # HTML string embedding 3Dmol.js CDN
    html_code = f"""
    <! contamination HTML>
    <html>
    <head>
        <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
        <style>
            body {{
                margin: 0;
                padding: 0;
                background-color: #0B0F19;
                color: #F1F5F9;
                font-family: 'Inter', sans-serif;
                overflow: hidden;
            }}
            #gmol {{
                width: 100%;
                height: {height}px;
                position: relative;
                border-radius: 12px;
                border: 1px solid rgba(0, 242, 254, 0.2);
            }}
            .controls {{
                position: absolute;
                top: 10px;
                left: 10px;
                z-index: 100;
                background: rgba(18, 26, 43, 0.85);
                backdrop-filter: blur(8px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 6px 12px;
                display: flex;
                gap: 8px;
            }}
            button {{
                background: rgba(0, 242, 254, 0.15);
                color: #00F2FE;
                border: 1px solid rgba(0, 242, 254, 0.3);
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 0.78rem;
                font-weight: 600;
                cursor: pointer;
            }}
            button:hover {{
                background: rgba(0, 242, 254, 0.3);
            }}
        </style>
    </head>
    <body>
        <div id="gmol">
            <div class="controls">
                <button onclick="setStyle('cartoon')">Cartoon</button>
                <button onclick="setStyle('sphere')">Sphere</button>
                <button onclick="setStyle('stick')">Sticks</button>
                <button onclick="setStyle('surface')">Surface</button>
                <button onclick="viewer.zoomTo()">Reset View</button>
            </div>
        </div>

        <script>
            let viewer = $3Dmol.createViewer("gmol", {{
                backgroundColor: "0x0B0F19"
            }});

            let pdbUri = "{pdb_url}" || "https://alphafold.ebi.ac.uk/files/{pdb_id}-model_v4.pdb";

            // Load PDB file from AlphaFold DB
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
    </body>
    </html>
    """

    components.html(html_code, height=height + 10)
