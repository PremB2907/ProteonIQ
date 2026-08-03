"""
ProteonIQ - Protein Search & Analysis Detailed View
"""

import json
import streamlit as st
from backend.search import search_coordinator
from frontend.components.disclaimer import render_disclaimer
from frontend.components.protein_viewer import render_3dmol_viewer
from frontend.components.charts import render_plddt_chart, render_plddt_gauge, render_amino_acid_bar


def render_protein_analysis_page() -> None:
    """Renders the comprehensive Protein Analysis & Search view."""
    render_disclaimer(compact=True)

    # Search Header Section
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">🧬 Protein Search & Structural Analysis</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Retrieve sequence metadata, subcellular localization, AlphaFold 3D model confidence metrics, and functional descriptions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Search Bar Row
    search_col1, search_col2 = st.columns([4, 1])

    current_target = st.session_state.get("selected_protein", "TP53")

    # Keep search text input in sync if target changed via sidebar or home page
    if "protein_search_text_input" not in st.session_state or st.session_state.get("_last_synced_protein_target") != current_target:
        st.session_state["protein_search_text_input"] = current_target
        st.session_state["_last_synced_protein_target"] = current_target

    with search_col1:
        query_input = st.text_input(
            "Search Protein by Symbol, UniProt ID, or Gene Name",
            placeholder="e.g. TP53, P04637, CFTR, BRCA1, EGFR, ACE2...",
            key="protein_search_text_input",
            label_visibility="collapsed",
        )

    with search_col2:
        search_button = st.button("🔍 Search", width="stretch")

    # Execute Search
    target_query = query_input.strip() if query_input else current_target
    if target_query != current_target:
        st.session_state["selected_protein"] = target_query
        st.session_state["_last_synced_protein_target"] = target_query

    with st.spinner(f"Querying UniProt & AlphaFold databases for '{target_query}'..."):
        profile = search_coordinator.search(target_query)

    # --- Top Metadata Summary Glass Card ---
    st.markdown(
        f"""
        <div class="glass-card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 16px;">
                <div>
                    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 6px;">
                        <h1 style="margin: 0; font-size: 2.2rem; color: #00F2FE; font-weight: 800;">{profile.symbol}</h1>
                        <span class="badge-pill badge-purple">{profile.uniprot_id}</span>
                        <span class="badge-pill badge-cyan">PDB: {profile.pdb_id}</span>
                    </div>
                    <h3 style="margin: 0 0 8px 0; color: #F1F5F9; font-weight: 600; font-size: 1.2rem;">{profile.name}</h3>
                    <div style="color: #94A3B8; font-size: 0.9rem;">
                        <strong>Gene:</strong> {profile.gene} | 
                        <strong>Organism:</strong> <em>{profile.organism}</em> | 
                        <strong>Length:</strong> {profile.sequence_length} aa
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.78rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.05em;">Source DB</div>
                    <div style="font-size: 0.95rem; color: #38EF7D; font-weight: 600;">{profile.source}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- 2 Column Layout for Key Specifications & Confidence ---
    col_left, col_right = st.columns([3, 2])

    with col_left:
        # Biological Function Card
        st.markdown(
            f"""
            <div class="glass-card">
                <h3 style="color: #00F2FE; margin-top: 0; font-size: 1.15rem; font-weight: 700;">⚙️ Biological Function</h3>
                <p style="color: #F1F5F9; line-height: 1.6; font-size: 0.95rem; margin-bottom: 0;">
                    {profile.biological_function}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Subcellular Location Card
        st.markdown(
            f"""
            <div class="glass-card">
                <h3 style="color: #9D50BB; margin-top: 0; font-size: 1.15rem; font-weight: 700;">📍 Subcellular Localization</h3>
                <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                    <span class="badge-pill badge-blue">{profile.subcellular_location}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        # Confidence Metrics Gauge & Metrics Grid
        af_metrics = profile.af_metrics
        mean_score = af_metrics.get("mean_plddt", 88.5)

        st.markdown(
            """
            <div class="glass-card" style="padding: 16px;">
                <h4 style="color: #4FACFE; margin-top: 0; font-size: 1.1rem; font-weight: 700;">📊 AlphaFold Model Confidence</h4>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(render_plddt_gauge(mean_score), width="stretch")

        m_col1, m_col2 = st.columns(2)
        with m_col1:
            st.markdown(
                f"""
                <div class="glass-metric">
                    <div class="glass-metric-val" style="font-size: 1.3rem; color: #38EF7D;">{af_metrics.get('very_high_pct', 70)}%</div>
                    <div class="glass-metric-lbl">Very High (>90)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with m_col2:
            st.markdown(
                f"""
                <div class="glass-metric">
                    <div class="glass-metric-val" style="font-size: 1.3rem; color: #FF9F43;">{af_metrics.get('low_pct', 5)}%</div>
                    <div class="glass-metric-lbl">Low (<70)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # --- Plotly pLDDT Residue Profile Chart ---
    st.markdown("<br/>", unsafe_allow_html=True)
    st.plotly_chart(
        render_plddt_chart(profile.plddt_scores, symbol=profile.symbol),
        width="stretch",
    )

    # --- 3D Structure & Sequence Tabs ---
    st.markdown("<br/>", unsafe_allow_html=True)
    tab_3d, tab_seq, tab_aa = st.tabs(["🧊 Interactive 3Dmol Viewer", "🧬 FASTA Sequence Viewer", "📊 Amino Acid Composition"])

    with tab_3d:
        st.markdown(
            f"""
            <div style="margin-bottom: 8px; font-size: 0.88rem; color: #94A3B8;">
                AlphaFold 3D Structure Model for <code>{profile.symbol}</code> (PDB ID: <code>{profile.pdb_id}</code>). Drag to rotate, scroll to zoom.
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_3dmol_viewer(pdb_id=profile.pdb_id, pdb_url=profile.pdb_url, height=450)

    with tab_seq:
        st.markdown(
            f"""
            <div style="margin-bottom: 10px; font-size: 0.88rem; color: #94A3B8;">
                Header: <code>>{profile.uniprot_id}|{profile.symbol} {profile.name} (Length: {profile.sequence_length} aa)</code>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.code(profile.sequence, language="text")

    with tab_aa:
        st.plotly_chart(
            render_amino_acid_bar(profile.sequence), width="stretch"
        )

    # --- Data Export & Download Actions ---
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown(
        "<h4 style='color: #F1F5F9; font-weight: 700;'>💾 Download Data Artifacts & 3D Spatial Assets</h4>",
        unsafe_allow_html=True,
    )

    from backend.spatial_exporter import Spatial3DExporter
    obj_mesh_data = Spatial3DExporter.generate_obj_mesh(profile.sequence, profile.symbol)

    down_col1, down_col2, down_col3 = st.columns(3)

    with down_col1:
        json_data = json.dumps(profile.to_dict(), indent=2)
        st.download_button(
            label="📥 Download JSON Profile",
            data=json_data,
            file_name=f"{profile.symbol}_proteoniq_profile.json",
            mime="application/json",
            width="stretch",
        )

    with down_col2:
        st.download_button(
            label="🥽 Download 3D .OBJ Mesh (AR/VR)",
            data=obj_mesh_data,
            file_name=f"{profile.symbol}_spatial_3d_mesh.obj",
            mime="text/plain",
            width="stretch",
        )

    with down_col3:
        st.link_button(
            label="🌐 Download AlphaFold PDB File",
            url=profile.pdb_url or f"https://alphafold.ebi.ac.uk/entry/{profile.uniprot_id}",
            width="stretch",
        )
