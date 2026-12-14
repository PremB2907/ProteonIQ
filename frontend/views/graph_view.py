"""
ProteonIQ - Knowledge Representation Graph View Component
"""

import streamlit as st
from backend.app_services import get_graph_service
from backend.knowledge_graph import knowledge_graph_builder
from backend.search import search_coordinator
from frontend.components.disclaimer import render_disclaimer


def render_graph_page() -> None:
    """Renders the fullscreen Knowledge Graph visualization and entity metric inspector."""
    render_disclaimer(compact=True)

    selected_protein = st.session_state.get("selected_protein", "TP53")

    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">🌐 Biological Knowledge Representation Graph</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Target Protein: <strong style="color: #00F2FE;">{selected_protein}</strong> | Visualizing multi-level biological relationships across Proteins, Genes, Functions, Diseases, Symptoms, Tests, and References.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    profile = search_coordinator.search(selected_protein)
    canon_snapshot = get_graph_service(enabled=True).get_snapshot()
    if canon_snapshot:
        st.caption(
            f"Canonical Knowledge Graph Snapshot `{canon_snapshot.semantic_hash}` | "
            f"Nodes: **{canon_snapshot.node_count}** | Edges: **{canon_snapshot.edge_count}**"
        )
    G = knowledge_graph_builder.build_graph_for_protein(selected_protein, profile.to_dict())
    metrics = knowledge_graph_builder.get_graph_metrics(G)

    # Top Metric Bar
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val">{metrics['num_nodes']}</div>
                <div class="glass-metric-lbl">Total Graph Nodes</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val">{metrics['num_edges']}</div>
                <div class="glass-metric-lbl">Relationship Edges</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val">{metrics['density']}</div>
                <div class="glass-metric-lbl">Network Density</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val" style="font-size: 1.2rem; color: #00F2FE;">{metrics['top_hub']}</div>
                <div class="glass-metric-lbl">Central Entity Hub</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Filter & Graph Layout
    filter_col, graph_col = st.columns([1, 3])

    with filter_col:
        st.markdown(
            """
            <div class="glass-card" style="padding: 16px;">
                <h4 style="color: #4FACFE; margin-top: 0; font-size: 1.05rem;">🏷️ Entity Filter</h4>
                <p style="font-size: 0.8rem; color: #94A3B8;">Select node categories to render:</p>
            """,
            unsafe_allow_html=True,
        )

        all_categories = ["Protein", "Gene", "Function", "Disease", "Symptom", "Test", "Reference"]
        selected_cats = []

        for cat in all_categories:
            if st.checkbox(cat, value=True, key=f"kg_cb_{cat}"):
                selected_cats.append(cat)

        st.markdown("</div>", unsafe_allow_html=True)

    with graph_col:
        fig = knowledge_graph_builder.render_graph_plotly(G, selected_categories=selected_cats)
        st.plotly_chart(fig, width="stretch")
