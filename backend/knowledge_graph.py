"""
ProteonIQ - Knowledge Graph Engine (NetworkX & Plotly Visualizer)
Constructs structured entity-relationship graphs:
Protein -> Gene -> Biological Function -> Disease -> Symptoms -> Diagnostic Tests -> Treatment -> References
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
import networkx as nx
import plotly.graph_objects as go

SCHEMA_PATH = Path(__file__).parent.parent / "knowledge_base" / "graph_schema.json"
RULES_PATH = Path(__file__).parent.parent / "knowledge_base" / "rules.json"


class KnowledgeGraphBuilder:
    """Builds and visualizes NetworkX knowledge graphs for biological entity networks."""

    def __init__(self):
        self.schema = self._load_schema()
        self.rules_data = self._load_rules()

    def _load_schema(self) -> Dict[str, Any]:
        if SCHEMA_PATH.exists():
            with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _load_rules(self) -> List[Dict[str, Any]]:
        if RULES_PATH.exists():
            with open(RULES_PATH, "r", encoding="utf-8") as f:
                return json.load(f).get("rules", [])
        return []

    def build_graph_for_protein(self, protein_symbol: str, profile_data: Optional[Dict[str, Any]] = None) -> nx.DiGraph:
        """Constructs a NetworkX DiGraph for a specific protein entity network."""
        G = nx.DiGraph()
        sym = protein_symbol.upper()

        # 1. Main Protein Node
        G.add_node(
            sym,
            label=f"Protein: {sym}",
            category="Protein",
            color="#00F2FE",
            shape="ellipse",
            size=28,
            desc=profile_data.get("name", f"{sym} Protein") if profile_data else f"{sym} Target Protein",
        )

        # 2. Gene Node
        gene_name = profile_data.get("gene", sym) if profile_data else sym
        gene_node = f"Gene_{gene_name}"
        G.add_node(gene_node, label=f"Gene: {gene_name}", category="Gene", color="#4FACFE", shape="box", size=20, desc=f"Human gene encoding {sym}")
        G.add_edge(sym, gene_node, relation="ENCODED_BY")

        # 3. Biological Function Node
        func_text = profile_data.get("biological_function", "Enzymatic & cellular regulatory role")[:40] + "..." if profile_data else "Cellular Function"
        func_node = f"Func_{sym}"
        G.add_node(func_node, label=f"Function: {func_text}", category="Function", color="#38EF7D", shape="dot", size=18, desc=profile_data.get("biological_function", "") if profile_data else "")
        G.add_edge(sym, func_node, relation="PERFORMS_FUNCTION")

        # 4. Find matching Expert System rules to extract Diseases, Symptoms, Tests, Treatments, References
        matched_rule = None
        for r in self.rules_data:
            for cond in r.get("conditions", []):
                if cond.get("attribute") == "protein_symbol" and cond.get("value", "").upper() == sym:
                    matched_rule = r
                    break
            if matched_rule:
                break

        if matched_rule:
            concls = {c["attribute"]: c["value"] for c in matched_rule.get("conclusions", [])}

            # Disease Node
            disease_name = concls.get("disease_association", "Associated Pathophysiology")
            disease_node = f"Disease_{sym}"
            G.add_node(
                disease_node,
                label=f"Disease: {disease_name[:30]}",
                category="Disease",
                color="#FF4B4B",
                shape="diamond",
                size=24,
                desc=concls.get("disease_mechanism", disease_name),
            )
            G.add_edge(sym, disease_node, relation="ASSOCIATED_WITH")

            # Diagnostic Tests Nodes
            tests = concls.get("suggested_tests", [])
            if isinstance(tests, list):
                for idx, t in enumerate(tests):
                    test_node = f"Test_{sym}_{idx}"
                    G.add_node(test_node, label=f"Test: {t[:25]}", category="Test", color="#9D50BB", shape="star", size=16, desc=t)
                    G.add_edge(disease_node, test_node, relation="EVALUATED_BY")

            # Symptoms Node
            symptom_text = concls.get("prognosis_insight", "Clinical Manifestations")[:35]
            symp_node = f"Symptom_{sym}"
            G.add_node(symp_node, label=f"Symptom: {symptom_text}", category="Symptom", color="#FF9F43", shape="triangle", size=16, desc=concls.get("prognosis_insight", ""))
            G.add_edge(disease_node, symp_node, relation="MANIFESTS_SYMPTOM")

            # Literature Reference Nodes
            pmids = matched_rule.get("pmids", ["34433607"])
            for pmid in pmids:
                ref_node = f"PMID_{pmid}"
                G.add_node(ref_node, label=f"Ref: PMID {pmid}", category="Reference", color="#A8C0FF", shape="square", size=14, desc=f"PubMed ID: {pmid}")
                G.add_edge(disease_node, ref_node, relation="EVIDENCED_BY")

        return G

    def render_graph_plotly(self, G: nx.DiGraph, selected_categories: Optional[List[str]] = None) -> go.Figure:
        """Generates an interactive Plotly 2D layout figure for the knowledge graph."""
        if selected_categories:
            # Subgraph filtering
            nodes_to_keep = [n for n, d in G.nodes(data=True) if d.get("category") in selected_categories]
            G = G.subgraph(nodes_to_keep)

        if len(G.nodes) == 0:
            fig = go.Figure()
            fig.update_layout(title="No graph nodes match current category filter.")
            return fig

        pos = nx.spring_layout(G, k=1.4, seed=42)

        # Build Edges
        edge_x = []
        edge_y = []
        edge_hover = []

        for edge in G.edges(data=True):
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            rel = edge[2].get("relation", "LINKED_TO")
            edge_hover.append(f"{edge[0]} --[{rel}]--> {edge[1]}")

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            line=dict(width=1.5, color="rgba(255, 255, 255, 0.2)"),
            hoverinfo="none",
            mode="lines",
        )

        # Build Nodes
        node_x = []
        node_y = []
        node_colors = []
        node_sizes = []
        node_labels = []
        hover_texts = []

        for node in G.nodes(data=True):
            x, y = pos[node[0]]
            node_x.append(x)
            node_y.append(y)
            attr = node[1]
            node_colors.append(attr.get("color", "#00F2FE"))
            node_sizes.append(attr.get("size", 18))
            node_labels.append(attr.get("label", node[0]))
            hover_texts.append(f"<b>{attr.get('label', node[0])}</b><br/>Category: {attr.get('category')}<br/>{attr.get('desc', '')}")

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_labels,
            textposition="top center",
            hovertext=hover_texts,
            hoverinfo="text",
            marker=dict(
                color=node_colors,
                size=node_sizes,
                line=dict(width=2, color="#FFFFFF"),
            ),
        )

        fig = go.Figure(data=[edge_trace, node_trace])
        fig.update_layout(
            title=dict(
                text="Biological Entity Knowledge Representation Graph",
                font=dict(color="#F1F5F9", size=16, family="Inter"),
            ),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(18, 26, 43, 0.5)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            margin=dict(l=20, r=20, t=50, b=20),
            height=520,
        )

        return fig

    def get_graph_metrics(self, G: nx.DiGraph) -> Dict[str, Any]:
        """Calculates graph summary metrics."""
        num_nodes = len(G.nodes)
        num_edges = len(G.edges)
        density = nx.density(G) if num_nodes > 1 else 0.0

        centrality = nx.degree_centrality(G) if num_nodes > 0 else {}
        sorted_centrality = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
        top_hub = sorted_centrality[0][0] if sorted_centrality else "N/A"

        return {
            "num_nodes": num_nodes,
            "num_edges": num_edges,
            "density": round(density, 3),
            "top_hub": top_hub,
        }


knowledge_graph_builder = KnowledgeGraphBuilder()
