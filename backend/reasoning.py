"""
ProteonIQ - Visual Reasoning Graph Generator & Explanation Engine
"""

from typing import List, Dict, Any
import networkx as nx
import plotly.graph_objects as go
from backend.expert_system import InferenceStepTrace


class VisualReasoningGraph:
    """Constructs visual reasoning flowcharts from inference traces."""

    def build_trace_graph(self, trace_history: List[InferenceStepTrace]) -> go.Figure:
        """Converts step traces into a Plotly graph figure showing IF -> RULE -> THEN flow."""
        G = nx.DiGraph()

        if not trace_history:
            fig = go.Figure()
            fig.update_layout(
                title="No Rules Fired in Current Fact Base state.",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            return fig

        pos = {}
        node_colors = []
        node_texts = []
        node_labels = []
        hover_texts = []

        layer_y = 0

        for step in trace_history:
            rule = step.rule
            rule_node_id = f"RULE_{rule.rule_id}"

            # Rule Node
            G.add_node(rule_node_id, label=f"⚡ {rule.rule_id}", type="rule", title=rule.name)

            # Condition Nodes (IF)
            for idx, cond_str in enumerate(step.matched_conditions):
                cond_node_id = f"COND_{rule.rule_id}_{idx}"
                G.add_node(cond_node_id, label=cond_str[:25], type="condition", title=cond_str)
                G.add_edge(cond_node_id, rule_node_id)

            # Conclusion Nodes (THEN)
            for conc_key, conc_val in step.new_facts.items():
                conc_node_id = f"CONC_{rule.rule_id}_{conc_key}"
                display_val = str(conc_val)[:25] if not isinstance(conc_val, list) else f"{len(conc_val)} items"
                G.add_node(conc_node_id, label=f"🎯 {conc_key}: {display_val}", type="conclusion", title=f"{conc_key} = {conc_val}")
                G.add_edge(rule_node_id, conc_node_id)

        pos = nx.spring_layout(G, k=1.2, seed=42)

        edge_x = []
        edge_y = []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            line=dict(width=1.5, color="rgba(255, 255, 255, 0.25)"),
            hoverinfo="none",
            mode="lines",
        )

        node_x = []
        node_y = []
        colors = []
        symbols = []

        for node in G.nodes(data=True):
            x, y = pos[node[0]]
            node_x.append(x)
            node_y.append(y)
            ntype = node[1].get("type", "condition")
            node_labels.append(node[1].get("label", node[0]))
            hover_texts.append(node[1].get("title", node[0]))

            if ntype == "condition":
                colors.append("#00F2FE")
                symbols.append("circle")
            elif ntype == "rule":
                colors.append("#9D50BB")
                symbols.append("diamond")
            else:
                colors.append("#38EF7D")
                symbols.append("square")

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_labels,
            textposition="top center",
            hovertext=hover_texts,
            hoverinfo="text",
            marker=dict(
                color=colors,
                size=22,
                symbol=symbols,
                line=dict(width=2, color="#FFFFFF"),
            ),
        )

        fig = go.Figure(data=[edge_trace, node_trace])
        fig.update_layout(
            title=dict(
                text="Inference Reasoning Flowchart (Fact -> Rule -> Conclusion)",
                font=dict(color="#F1F5F9", size=16, family="Inter"),
            ),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(18, 26, 43, 0.5)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            margin=dict(l=20, r=20, t=50, b=20),
            height=420,
        )

        return fig


visual_reasoning_graph = VisualReasoningGraph()
