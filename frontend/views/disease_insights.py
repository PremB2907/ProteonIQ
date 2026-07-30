"""
ProteonIQ - Disease Insights & Educational Clinical View
"""

import streamlit as st
from backend.search import search_coordinator
from backend.expert_system import rule_base, FactBase, forward_engine
from backend.pubmed import pubmed_client
from frontend.components.disclaimer import render_disclaimer


def render_disease_insights_page() -> None:
    """Renders the Disease Insights, Mechanisms, Diagnostic Test Suggestions, and Research References page."""
    render_disclaimer(compact=False)

    selected_protein = st.session_state.get("selected_protein", "TP53")

    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">🩺 Disease Insights & Educational Clinical References</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Target Protein: <strong style="color: #00F2FE;">{selected_protein}</strong> | Educational biological mechanisms, evidence levels, and diagnostic reference pathways.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    profile = search_coordinator.search(selected_protein)

    # Execute Forward Chaining to extract inferred clinical facts for selected protein
    fb = FactBase()
    fb.assert_fact("protein_symbol", profile.symbol)

    if profile.symbol == "TP53":
        fb.assert_fact("functional_state", "Loss of Function")
    elif profile.symbol == "CFTR":
        fb.assert_fact("mutation_type", "F508del")
    elif profile.symbol == "BRCA1":
        fb.assert_fact("functional_state", "Homologous Recombination Deficiency")
    elif profile.symbol == "EGFR":
        fb.assert_fact("mutation_type", "L858R")
    elif profile.symbol == "ACE2":
        fb.assert_fact("pathogen_interaction", "SARS-CoV-2 Spike RBD")
    elif profile.symbol == "INS":
        fb.assert_fact("functional_state", "Insulin Deficiency")
    elif profile.symbol == "APP":
        fb.assert_fact("cleavage_pathway", "Beta-Gamma Secretase")
    elif profile.symbol == "TNF":
        fb.assert_fact("expression_level", "Hyper-Elevated")

    traces, inferred_facts = forward_engine.run(fb)

    # Extract clinical facts
    disease_assoc = inferred_facts.get("disease_association", f"Clinical association noted for {profile.symbol} alterations.")
    mechanism = inferred_facts.get("disease_mechanism", profile.biological_function)
    severity = inferred_facts.get("severity", "High")
    suggested_tests = inferred_facts.get("suggested_tests", ["Targeted Variant Sequencing", "Functional Biomarker Panel"])
    prognosis = inferred_facts.get("prognosis_insight", "Requires regular monitoring and multidisciplinary biological evaluation.")
    evidence_level = inferred_facts.get("evidence_level", "Level 1A (Clinical Consensus)")

    # --- Top Disease Association Overview Card ---
    st.markdown(
        f"""
        <div class="glass-card" style="border-left: 4px solid #FF4B4B;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px; margin-bottom: 12px;">
                <div>
                    <span class="badge-pill badge-danger">Associated Condition</span>
                    <span class="badge-pill badge-purple">{evidence_level}</span>
                    <span class="badge-pill badge-warning">Severity: {severity}</span>
                </div>
                <div style="font-size: 0.85rem; color: #94A3B8;">
                    Symbol: <strong style="color: #00F2FE;">{profile.symbol}</strong> ({profile.uniprot_id})
                </div>
            </div>
            <h2 style="color: #F1F5F9; margin: 0 0 10px 0; font-size: 1.8rem; font-weight: 700;">
                {disease_assoc}
            </h2>
            <p style="color: #94A3B8; font-size: 1rem; line-height: 1.6; margin-bottom: 0;">
                {mechanism}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- 2 Column Layout for Diagnostic Tests & Educational Prognosis ---
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="glass-card" style="height: 100%;">
                <h3 style="color: #9D50BB; margin-top: 0; font-size: 1.2rem; font-weight: 700;">📋 Educational Diagnostic Test Suggestions</h3>
                <p style="color: #94A3B8; font-size: 0.85rem; margin-bottom: 14px;">
                    Standard molecular assays and biomarker tests associated with evaluating this biological state:
                </p>
            """,
            unsafe_allow_html=True,
        )

        if isinstance(suggested_tests, list):
            for test in suggested_tests:
                st.markdown(
                    f"""
                    <div style="padding: 10px 14px; background: rgba(157, 80, 187, 0.1); border: 1px solid rgba(157, 80, 187, 0.25); border-radius: 8px; margin-bottom: 8px; font-weight: 600; color: #F1F5F9;">
                        🧪 {test}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(
            f"""
            <div class="glass-card" style="height: 100%;">
                <h3 style="color: #4FACFE; margin-top: 0; font-size: 1.2rem; font-weight: 700;">📈 Educational Prognosis Overview</h3>
                <p style="color: #94A3B8; font-size: 0.85rem; margin-bottom: 14px;">
                    Pathophysiological progression and biological trajectory:
                </p>
                <div style="padding: 14px; background: rgba(79, 172, 254, 0.08); border: 1px solid rgba(79, 172, 254, 0.2); border-radius: 8px; color: #F1F5F9; line-height: 1.6; font-size: 0.95rem;">
                    {prognosis}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- Live PubMed Peer-Reviewed Literature Citations ---
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='color: #F1F5F9; font-weight: 700;'>📚 Peer-Reviewed Literature & PubMed References</h3>",
        unsafe_allow_html=True,
    )

    literature = pubmed_client.search_literature(f"{profile.symbol} {profile.gene}")

    for paper in literature:
        st.markdown(
            f"""
            <div class="glass-card" style="padding: 18px; margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;">
                    <div>
                        <span class="badge-pill badge-blue">PMID: {paper['pmid']}</span>
                        <span class="badge-pill badge-cyan">{paper['journal']} ({paper['pub_date']})</span>
                        <h4 style="margin: 8px 0 4px 0; color: #F1F5F9; font-size: 1.05rem; font-weight: 600;">{paper['title']}</h4>
                        <div style="color: #94A3B8; font-size: 0.85rem;">Authors: {paper['authors']}</div>
                    </div>
                    <div>
                        <a href="{paper['url']}" target="_blank" style="text-decoration: none;">
                            <button style="background: rgba(0, 242, 254, 0.15); color: #00F2FE; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 6px; padding: 6px 14px; font-weight: 600; cursor: pointer;">
                                View PubMed ↗
                            </button>
                        </a>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
