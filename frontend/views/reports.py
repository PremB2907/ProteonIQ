"""
ProteonIQ - Academic PDF Report Generator View Component
"""

import streamlit as st
from backend.export_sanitizer import build_provenance_json_export, export_sanitized_csv
from backend.report_generator import pdf_report_generator
from backend.search import search_coordinator
from backend.expert_system import FactBase, forward_engine
from backend.pubmed import pubmed_client
from frontend.components.disclaimer import render_disclaimer
from frontend.components.research_artifacts import get_research_snapshot


def render_reports_page() -> None:
    """Renders the PDF report generation portal."""
    render_disclaimer(compact=True)

    selected_protein = st.session_state.get("selected_protein", "TP53")

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">📄 Academic & Clinical PDF Report Generator</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Generate publication-grade PDF reports compiling protein profiles, AlphaFold confidence statistics, symbolic expert rule inference traces, and PubMed citations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Report Configuration Form Card
    st.markdown(
        """
        <div class="glass-card">
            <h3 style="color: #00F2FE; margin-top: 0; font-weight: 700;">⚙️ Report Configuration Settings</h3>
        """,
        unsafe_allow_html=True,
    )

    if "report_protein_select" not in st.session_state:
        st.session_state["report_protein_select"] = "TP53"

    col1, col2 = st.columns(2)
    with col1:
        target_protein = st.selectbox(
            "Select Target Protein for Report",
            options=["TP53", "CFTR", "BRCA1", "EGFR", "ACE2", "INS", "APP", "TNF"],
            key="report_protein_select",
        )

    with col2:
        report_title = st.text_input("Custom Report Header Title", value=f"ProteonIQ Analysis Report - {target_protein}")

    st.markdown("<h4 style='color: #F1F5F9; margin-top: 14px;'>Include Report Sections</h4>", unsafe_allow_html=True)
    inc_col1, inc_col2 = st.columns(2)

    with inc_col1:
        inc_profile = st.checkbox("Protein Profile & Sequence Metadata", value=True)
        inc_af = st.checkbox("AlphaFold pLDDT Model Confidence Metrics", value=True)

    with inc_col2:
        inc_rules = st.checkbox("Symbolic Expert System Fired Rules Trace", value=True)
        inc_pubmed = st.checkbox("Peer-Reviewed PubMed Citations", value=True)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    if st.button("🚀 Generate PDF Clinical Report", width="stretch"):
        with st.spinner(f"Compiling PDF report for {target_protein}..."):
            profile = search_coordinator.search(target_protein)

            # Fact base inference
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

            traces, inferred_facts = forward_engine.run(fb)
            fired_rules = [t.rule.__dict__ for t in traces]
            literature = pubmed_client.search_literature(f"{profile.symbol} {profile.gene}")

            pdf_bytes = pdf_report_generator.generate_pdf(
                profile_data=profile.to_dict(),
                inferred_facts=inferred_facts,
                fired_rules=fired_rules,
                literature=literature,
            )

        st.success(f"PDF Report for {target_protein} generated successfully! Size: {len(pdf_bytes) // 1024} KB")

        st.download_button(
            label=f"📥 Download {target_protein}_ProteonIQ_Report.pdf",
            data=pdf_bytes,
            file_name=f"{target_protein}_ProteonIQ_Report.pdf",
            mime="application/pdf",
            width="stretch",
        )

        snapshot = get_research_snapshot()
        kb_version = str((snapshot.get("kb_manifest") or {}).get("version") or "unavailable")
        repro_hash = str((snapshot.get("stats_manifest") or {}).get("deterministic_hash") or "unavailable")
        json_export = build_provenance_json_export(
            payload={
                "report_title": report_title,
                "profile": profile.to_dict(),
                "inferred_facts": inferred_facts,
                "fired_rules": fired_rules,
                "literature_count": len(literature) if isinstance(literature, list) else 0,
            },
            provenance={
                "kb_version": kb_version,
                "reproducibility_hash": repro_hash,
                "uniprot_id": profile.uniprot_id,
                "offline_mode": bool(st.session_state.get("offline_mode", False)),
            },
        )
        csv_export = export_sanitized_csv(
            rows=[
                {
                    "symbol": profile.symbol,
                    "uniprot_id": profile.uniprot_id,
                    "gene": profile.gene,
                    "fired_rules_count": len(fired_rules),
                    "inferred_facts": str(inferred_facts),
                }
            ]
        )
        ex_c1, ex_c2 = st.columns(2)
        with ex_c1:
            st.download_button(
                label=f"📥 Download {target_protein}_Provenance.json",
                data=json_export,
                file_name=f"{target_protein}_Provenance.json",
                mime="application/json",
            )
        with ex_c2:
            st.download_button(
                label=f"📥 Download {target_protein}_Summary.csv",
                data=csv_export,
                file_name=f"{target_protein}_Summary.csv",
                mime="text/csv",
            )
