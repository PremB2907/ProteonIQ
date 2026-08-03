"""
ProteonIQ - Home Landing Page View
"""

import streamlit as st
from frontend.components.disclaimer import render_disclaimer


def render_home_page() -> None:
    """Renders the ProteonIQ home hero banner, system statistics, and feature overview."""

    # Top Clinical Disclaimer Banner
    render_disclaimer(compact=True)

    # Hero Banner Card
    st.markdown(
        """
        <div class="glass-card" style="padding: 36px; background: linear-gradient(135deg, rgba(18, 26, 43, 0.9) 0%, rgba(157, 80, 187, 0.15) 100%);">
            <div style="max-width: 800px;">
                <div style="display: flex; gap: 8px; margin-bottom: 12px;">
                    <span class="badge-pill badge-blue">Next-Gen Bio-AI Platform</span>
                    <span class="badge-pill badge-purple">Symbolic AI + LLM</span>
                    <span class="badge-pill badge-cyan">AlphaFold Integrated</span>
                </div>
                <h1 style="font-size: 2.8rem; font-weight: 800; margin: 0 0 12px 0; line-height: 1.15;" class="gradient-title">
                    From Protein Structure to Explainable Clinical Insights.
                </h1>
                <p style="font-size: 1.15rem; color: #94A3B8; margin-bottom: 24px; line-height: 1.6;">
                    ProteonIQ is an educational protein intelligence platform. It bridges the gap between atomic-level AlphaFold 3D predictions, UniProt functional annotations, rule-based expert systems, and explainable AI for students and researchers.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick Statistics Grid
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            """
            <div class="glass-metric">
                <div class="glass-metric-val">200M+</div>
                <div class="glass-metric-lbl">AlphaFold Structures</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="glass-metric">
                <div class="glass-metric-val">Forward & Backward</div>
                <div class="glass-metric-lbl">Inference Engines</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            """
            <div class="glass-metric">
                <div class="glass-metric-val">Multi-Persona</div>
                <div class="glass-metric-lbl">Gemini Explainability</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            """
            <div class="glass-metric">
                <div class="glass-metric-val">Interactive</div>
                <div class="glass-metric-lbl">3Dmol.js Viewer</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Core AI Features Grid
    st.markdown(
        "<h3 style='color: #F1F5F9; font-weight: 700;'>🧠 Core AI & Bio-Intelligence Features</h3>",
        unsafe_allow_html=True,
    )

    feat_col1, feat_col2, feat_col3 = st.columns(3)

    with feat_col1:
        st.markdown(
            """
            <div class="glass-card" style="height: 100%;">
                <h4 style="color: #00F2FE; margin-top: 0; font-weight: 700;">🧬 AlphaFold & UniProt Search</h4>
                <p style="color: #94A3B8; font-size: 0.9rem; line-height: 1.5;">
                    Instantly query protein sequences, atomic pLDDT confidence scores, subcellular locations, and full 3D interactive structural visualizations.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with feat_col2:
        st.markdown(
            """
            <div class="glass-card" style="height: 100%;">
                <h4 style="color: #9D50BB; margin-top: 0; font-weight: 700;">⚡ Expert System Inference</h4>
                <p style="color: #94A3B8; font-size: 0.9rem; line-height: 1.5;">
                    Rule-based inference engine supporting both <strong>Forward Chaining</strong> (deriving clinical states) and <strong>Backward Chaining</strong> (verifying clinical hypotheses).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with feat_col3:
        st.markdown(
            """
            <div class="glass-card" style="height: 100%;">
                <h4 style="color: #4FACFE; margin-top: 0; font-weight: 700;">🌐 Visual Knowledge Graph</h4>
                <p style="color: #94A3B8; font-size: 0.9rem; line-height: 1.5;">
                    Structured NetworkX network illustrating exact relationships across: 
                    <code>Protein → Gene → Function → Disease → Symptoms → Tests → Treatments</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Popular Proteins Quick Selector
    st.markdown(
        "<h3 style='color: #F1F5F9; font-weight: 700;'>🔥 Explore Popular Curated Proteins</h3>",
        unsafe_allow_html=True,
    )

    pop_col1, pop_col2, pop_col3, pop_col4 = st.columns(4)

    proteins_meta = [
        ("TP53", "P04637", "Tumor Suppressor p53", "Li-Fraumeni / Oncology"),
        ("CFTR", "P13569", "Cl- Channel Conductance", "Cystic Fibrosis"),
        ("BRCA1", "P38398", "DNA Double-Strand Repair", "HBOC Breast/Ovarian Cancer"),
        ("ACE2", "Q9BYF1", "Angiotensin Cleavage", "COVID-19 Receptor"),
    ]

    cols = [pop_col1, pop_col2, pop_col3, pop_col4]

    for idx, (sym, uid, desc, disease) in enumerate(proteins_meta):
        with cols[idx]:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 16px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="font-weight: 800; color: #00F2FE; font-size: 1.2rem;">{sym}</span>
                        <span class="badge-pill badge-purple">{uid}</span>
                    </div>
                    <div style="font-size: 0.85rem; color: #F1F5F9; font-weight: 600;">{desc}</div>
                    <div style="font-size: 0.78rem; color: #94A3B8; margin-top: 4px;">Associated: {disease}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Analyze {sym}", key=f"btn_home_{sym}"):
                st.session_state["selected_protein"] = sym
                st.session_state["current_page"] = "Protein Analysis"
                st.session_state["sidebar_radio_selection"] = "🧬 Protein Analysis"
                st.rerun()
