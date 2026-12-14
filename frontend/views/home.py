"""
ProteonIQ - Research Workspace Home & System Overview
"""

from __future__ import annotations

import streamlit as st

from backend.app_services import get_graph_service, get_rag_pipeline
from frontend.components.disclaimer import render_disclaimer
from frontend.components.research_artifacts import get_research_snapshot
from frontend.components.scientific_status import (
    format_status_badge_html,
    render_workspace_status_bar,
)


def render_home_page() -> None:
    """Renders the ProteonIQ 2.0 research workspace dashboard using live/frozen artifacts."""
    render_disclaimer(compact=True)

    snapshot = get_research_snapshot()
    kb = snapshot.get("kb_manifest") or {}
    kb_counts = kb.get("counts") or {}
    kb_version = str(kb.get("version") or "unavailable")
    stats = snapshot.get("stats_manifest") or {}
    repro_hash = str(stats.get("deterministic_hash") or "unavailable")

    render_workspace_status_bar(
        kb_version=kb_version,
        repro_hash=repro_hash,
        offline_mode=bool(st.session_state.get("offline_mode", False)),
    )

    st.markdown(
        """
        <div class="glass-card" style="padding: 28px; background: linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(22, 32, 51, 0.9) 100%);">
            <div style="max-width: 860px;">
                <div style="display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px;">
                    <span class="badge-pill badge-cyan">Evidence-Grounded Neuro-Symbolic AI</span>
                    <span class="badge-pill badge-blue">Provenance-Tracked</span>
                    <span class="badge-pill badge-purple">Abstention-Aware</span>
                </div>
                <h1 style="font-size: 2.3rem; font-weight: 800; margin: 0 0 10px 0; line-height: 1.18;" class="gradient-title">
                    ProteonIQ 2.0: Evidence-Aware Biomedical Research Workspace
                </h1>
                <p style="font-size: 1.02rem; color: #94A3B8; margin-bottom: 0; line-height: 1.55;">
                    Integrates curated UniProtKB/ClinVar/PubMed records, formal forward/backward symbolic reasoning,
                    NetworkX evidence graphs, uncertainty-aware abstention, and reproducible frozen benchmarks.
                    Unavailable or unevaluated capabilities are explicitly labeled rather than fabricated.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Live Canonical Service Snapshot (no hardcoded counts)
    graph_snap = get_graph_service().get_snapshot()
    rag_docs = len(get_rag_pipeline().docs)

    proteins_cnt = kb_counts.get("proteins", "N/A")
    variants_cnt = kb_counts.get("variants", "N/A")
    kg_nodes = graph_snap.node_count if graph_snap else "N/A"
    kg_edges = graph_snap.edge_count if graph_snap else "N/A"

    col1, col2, col3, col4 = st.columns(4)
    metrics = [
        (col1, f"{proteins_cnt}", "Verified KB Proteins"),
        (col2, f"{variants_cnt}", "ClinVar Variant Records"),
        (col3, f"{kg_nodes} / {kg_edges}", "KG Nodes / Edges"),
        (col4, f"{rag_docs}", "Indexed RAG Documents"),
    ]
    for col, val, lbl in metrics:
        with col:
            st.markdown(
                f"""
                <div class="glass-metric">
                    <div class="glass-metric-val">{val}</div>
                    <div class="glass-metric-lbl">{lbl}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Research Evaluation Status Matrix
    st.markdown("### Scientific Evaluation & Readiness Matrix")
    st.caption(
        "Statuses distinguish independently verified frozen benchmarks from exploratory pilots, "
        "unevaluated user studies, and blocked live LLM runs."
    )

    mut = snapshot.get("mutation_manifest") or {}
    reas = snapshot.get("reasoning_manifest") or {}
    lit = snapshot.get("literature_manifest") or {}
    gnd = snapshot.get("grounding_manifest") or {}
    abl = snapshot.get("ablation_manifest") or {}

    rows = [
        (
            "Mutation Benchmark",
            "VERIFIED",
            f"n={mut.get('n_total', 'N/A')} ClinVar missense ({mut.get('n_proteins', 'N/A')} proteins)",
            "Dataset hash d461a4e4fc09c51d; small sample size",
        ),
        (
            "Formal Symbolic Reasoning",
            "VERIFIED",
            f"Track A n={(reas.get('track_a_formal') or {}).get('n', 'N/A')}, "
            f"Track B n={(reas.get('track_b_biomedical') or {}).get('n', 'N/A')}, "
            f"Track C n={(reas.get('track_c_robustness') or {}).get('total', 'N/A')}",
            "Deterministic forward/backward chaining & abstention",
        ),
        (
            "Literature Retrieval Pilot",
            "EXPLORATORY",
            f"n={(lit.get('retrieval_metrics') or {}).get('n_questions', 'N/A')} queries; "
            f"{lit.get('unique_publications', 'N/A')} PubMed records",
            "Developer-annotated relevance judgments",
        ),
        (
            "Grounding Pilot (G0–G2)",
            "EXPLORATORY",
            f"n={gnd.get('n_questions', 'N/A')} questions; model={gnd.get('model', 'N/A')}",
            "max_tokens=256 pilot; non-significant Holm-adjusted p-values",
        ),
        (
            "Ablation Pilot (A0–A7)",
            "EXPLORATORY",
            f"complete={(stats.get('ablation_missingness') or {}).get('complete_8cond_cases', 'N/A')}/"
            f"{(stats.get('ablation_missingness') or {}).get('total_questions', 'N/A')} cases; "
            f"attempts={abl.get('attempts_used', 'N/A')}",
            "Incomplete due to provider quota/rate-limit truncation",
        ),
        (
            "Human Clinician / User Study",
            "NOT_EVALUATED",
            "No participant study conducted",
            "Explicitly unverified; no fabricated usability/clinical claims",
        ),
        (
            "Phase 17 New LLM Requests",
            "BLOCKED",
            "0 new Groq/Gemini requests authorized",
            "Read-only frozen artifacts & deterministic symbolic services only",
        ),
    ]

    table_html = [
        "<table style='width:100%;border-collapse:collapse;font-size:0.88rem;'>",
        "<thead><tr style='border-bottom:1px solid rgba(148,163,184,0.25);text-align:left;'>"
        "<th style='padding:8px;'>Component</th>"
        "<th style='padding:8px;'>Status</th>"
        "<th style='padding:8px;'>Observed Scope</th>"
        "<th style='padding:8px;'>Methodological Note</th>"
        "</tr></thead><tbody>",
    ]
    for name, status, scope, note in rows:
        badge = format_status_badge_html(status)
        table_html.append(
            f"<tr style='border-bottom:1px solid rgba(148,163,184,0.12);'>"
            f"<td style='padding:8px;font-weight:600;color:#F8FAFC;'>{name}</td>"
            f"<td style='padding:8px;'>{badge}</td>"
            f"<td style='padding:8px;color:#CBD5E1;'>{scope}</td>"
            f"<td style='padding:8px;color:#94A3B8;'>{note}</td>"
            f"</tr>"
        )
    table_html.append("</tbody></table>")
    st.markdown("".join(table_html), unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    # Quick Target Launchers
    st.markdown("### Explore Curated Targets")
    pop_col1, pop_col2, pop_col3, pop_col4 = st.columns(4)
    proteins_meta = [
        ("TP53", "P04637", "Tumor Suppressor p53", "Li-Fraumeni / Oncology"),
        ("CFTR", "P13569", "Cl- Channel Conductance", "Cystic Fibrosis"),
        ("BRCA1", "P38398", "DNA Double-Strand Repair", "HBOC Breast/Ovarian Cancer"),
        ("ACE2", "Q9BYF1", "Angiotensin Cleavage", "SARS-CoV-2 Entry Receptor"),
    ]
    cols = [pop_col1, pop_col2, pop_col3, pop_col4]
    for idx, (sym, uid, desc, disease) in enumerate(proteins_meta):
        with cols[idx]:
            st.markdown(
                f"""
                <div class="glass-card" style="padding: 16px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="font-weight: 800; color: #22D3EE; font-size: 1.15rem;">{sym}</span>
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
