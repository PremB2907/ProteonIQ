"""
ProteonIQ - Side-by-Side Protein Comparison View
"""

import streamlit as st
import plotly.graph_objects as go
from backend.search import search_coordinator
from frontend.components.disclaimer import render_disclaimer


def render_comparison_page() -> None:
    """Renders side-by-side comparative analysis matrix and pLDDT confidence radar charts for two proteins."""
    render_disclaimer(compact=True)

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">⚖️ Side-by-Side Protein Comparison Matrix</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Compare structural metrics, sequence lengths, cellular locations, biological functions, and disease associations between two target proteins.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Protein Selectors Row
    col_sel_a, col_sel_b = st.columns(2)

    if "comp_protein_a_select" not in st.session_state:
        st.session_state["comp_protein_a_select"] = "TP53"
    if "comp_protein_b_select" not in st.session_state:
        st.session_state["comp_protein_b_select"] = "BRCA1"

    with col_sel_a:
        protein_a_sym = st.selectbox(
            "Select Protein A Target",
            options=["TP53", "CFTR", "BRCA1", "EGFR", "ACE2", "INS", "APP", "TNF"],
            key="comp_protein_a_select",
        )

    with col_sel_b:
        protein_b_sym = st.selectbox(
            "Select Protein B Target",
            options=["TP53", "CFTR", "BRCA1", "EGFR", "ACE2", "INS", "APP", "TNF"],
            key="comp_protein_b_select",
        )

    with st.spinner(f"Fetching comparative data for {protein_a_sym} vs {protein_b_sym}..."):
        prof_a = search_coordinator.search(protein_a_sym)
        prof_b = search_coordinator.search(protein_b_sym)

    # --- Side by Side Summary Cards ---
    col_card_a, col_card_b = st.columns(2)

    with col_card_a:
        st.markdown(
            f"""
            <div class="glass-card" style="border-top: 4px solid #00F2FE;">
                <span class="badge-pill badge-blue">PROTEIN A</span>
                <h2 style="color: #00F2FE; margin: 6px 0 2px 0;">{prof_a.symbol} ({prof_a.uniprot_id})</h2>
                <h4 style="color: #F1F5F9; margin: 0 0 10px 0;">{prof_a.name}</h4>
                <div style="color: #94A3B8; font-size: 0.88rem;">
                    <strong>Gene:</strong> {prof_a.gene} | <strong>Length:</strong> {prof_a.sequence_length} aa<br/>
                    <strong>Location:</strong> {prof_a.subcellular_location}<br/>
                    <strong>Mean pLDDT:</strong> <span style="color: #38EF7D;">{prof_a.af_metrics.get('mean_plddt', 88)}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_card_b:
        st.markdown(
            f"""
            <div class="glass-card" style="border-top: 4px solid #9D50BB;">
                <span class="badge-pill badge-purple">PROTEIN B</span>
                <h2 style="color: #9D50BB; margin: 6px 0 2px 0;">{prof_b.symbol} ({prof_b.uniprot_id})</h2>
                <h4 style="color: #F1F5F9; margin: 0 0 10px 0;">{prof_b.name}</h4>
                <div style="color: #94A3B8; font-size: 0.88rem;">
                    <strong>Gene:</strong> {prof_b.gene} | <strong>Length:</strong> {prof_b.sequence_length} aa<br/>
                    <strong>Location:</strong> {prof_b.subcellular_location}<br/>
                    <strong>Mean pLDDT:</strong> <span style="color: #38EF7D;">{prof_b.af_metrics.get('mean_plddt', 88)}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # --- Plotly Radar Chart Comparing Confidence Metrics ---
    st.markdown(
        "<h3 style='color: #F1F5F9; font-weight: 700;'>📊 Model Confidence Metrics Radar Comparison</h3>",
        unsafe_allow_html=True,
    )

    categories = ["Very High (>90)", "Confident (70-90)", "Low (50-70)", "Very Low (<50)"]
    m_a = prof_a.af_metrics
    m_b = prof_b.af_metrics

    vals_a = [m_a.get("very_high_pct", 70), m_a.get("confident_pct", 20), m_a.get("low_pct", 8), m_a.get("very_low_pct", 2)]
    vals_b = [m_b.get("very_high_pct", 70), m_b.get("confident_pct", 20), m_b.get("low_pct", 8), m_b.get("very_low_pct", 2)]

    fig_radar = go.Figure()

    fig_radar.add_trace(
        go.Scatterpolar(
            r=vals_a,
            theta=categories,
            fill="toself",
            name=f"Protein A ({prof_a.symbol})",
            line_color="#00F2FE",
            fillcolor="rgba(0, 242, 254, 0.25)",
        )
    )

    fig_radar.add_trace(
        go.Scatterpolar(
            r=vals_b,
            theta=categories,
            fill="toself",
            name=f"Protein B ({prof_b.symbol})",
            line_color="#9D50BB",
            fillcolor="rgba(157, 80, 187, 0.25)",
        )
    )

    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(color="#94A3B8")),
            angularaxis=dict(tickfont=dict(color="#F1F5F9")),
            bgcolor="rgba(18, 26, 43, 0.5)",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(font=dict(color="#F1F5F9")),
        height=380,
    )

    st.plotly_chart(fig_radar, width="stretch")

    # --- Comprehensive Comparison Table ---
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("<h3 style='color: #F1F5F9; font-weight: 700;'>📋 Detailed Feature Comparison Matrix</h3>", unsafe_allow_html=True)

    table_html = f"""
    <table style="width: 100%; border-collapse: collapse; background: rgba(18, 26, 43, 0.7); border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.08);">
        <thead>
            <tr style="background: rgba(0, 242, 254, 0.1); color: #00F2FE; text-align: left;">
                <th style="padding: 14px;">Attribute</th>
                <th style="padding: 14px;">Protein A: {prof_a.symbol}</th>
                <th style="padding: 14px;">Protein B: {prof_b.symbol}</th>
            </tr>
        </thead>
        <tbody style="color: #F1F5F9; font-size: 0.9rem;">
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td style="padding: 12px; font-weight: 600; color: #94A3B8;">UniProt Accession</td>
                <td style="padding: 12px;">{prof_a.uniprot_id}</td>
                <td style="padding: 12px;">{prof_b.uniprot_id}</td>
            </tr>
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td style="padding: 12px; font-weight: 600; color: #94A3B8;">Gene Symbol</td>
                <td style="padding: 12px;">{prof_a.gene}</td>
                <td style="padding: 12px;">{prof_b.gene}</td>
            </tr>
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td style="padding: 12px; font-weight: 600; color: #94A3B8;">Sequence Length</td>
                <td style="padding: 12px;">{prof_a.sequence_length} aa</td>
                <td style="padding: 12px;">{prof_b.sequence_length} aa</td>
            </tr>
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td style="padding: 12px; font-weight: 600; color: #94A3B8;">Subcellular Location</td>
                <td style="padding: 12px;">{prof_a.subcellular_location}</td>
                <td style="padding: 12px;">{prof_b.subcellular_location}</td>
            </tr>
            <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                <td style="padding: 12px; font-weight: 600; color: #94A3B8;">Biological Function</td>
                <td style="padding: 12px; line-height: 1.5;">{prof_a.biological_function[:180]}...</td>
                <td style="padding: 12px; line-height: 1.5;">{prof_b.biological_function[:180]}...</td>
            </tr>
        </tbody>
    </table>
    """

    st.markdown(table_html, unsafe_allow_html=True)
