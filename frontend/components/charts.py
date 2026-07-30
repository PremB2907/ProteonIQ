"""
ProteonIQ - Plotly Chart Visualization Components
"""

from collections import Counter
from typing import List
import plotly.graph_objects as go
import plotly.express as px


def render_plddt_chart(plddt_scores: List[float], symbol: str = "Target Protein") -> go.Figure:
    """Generates an interactive Plotly area chart for per-residue AlphaFold pLDDT confidence scores."""
    if not plddt_scores:
        # Fallback dummy data if list is empty
        plddt_scores = [85.0] * 100

    residues = list(range(1, len(plddt_scores) + 1))

    fig = go.Figure()

    # Add line/area trace
    fig.add_trace(
        go.Scatter(
            x=residues,
            y=plddt_scores,
            mode="lines",
            name="pLDDT Score",
            line=dict(color="#00F2FE", width=2),
            fill="tozeroy",
            fillcolor="rgba(0, 242, 254, 0.12)",
            hovertemplate="<b>Residue %{x}</b><br/>pLDDT Confidence: <b>%{y:.1f}</b><extra></extra>",
        )
    )

    # Threshold horizontal reference line at 90 (Very High) and 70 (Confident)
    fig.add_hline(
        y=90,
        line_dash="dash",
        line_color="#38EF7D",
        annotation_text="Very High (>90)",
        annotation_position="top right",
    )
    fig.add_hline(
        y=70,
        line_dash="dash",
        line_color="#FF9F43",
        annotation_text="Confident (>70)",
        annotation_position="bottom right",
    )

    fig.update_layout(
        title=dict(
            text=f"AlphaFold Per-Residue pLDDT Confidence Profile ({symbol})",
            font=dict(color="#F1F5F9", size=16, family="Inter"),
        ),
        xaxis=dict(
            title=dict(text="Residue Index", font=dict(color="#F1F5F9")),
            gridcolor="rgba(255,255,255,0.05)",
            tickfont=dict(color="#94A3B8"),
        ),
        yaxis=dict(
            title=dict(text="pLDDT Score (0 - 100)", font=dict(color="#F1F5F9")),
            range=[0, 105],
            gridcolor="rgba(255,255,255,0.05)",
            tickfont=dict(color="#94A3B8"),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18, 26, 43, 0.5)",
        margin=dict(l=40, r=40, t=50, b=40),
        height=340,
    )

    return fig


def render_plddt_gauge(mean_plddt: float) -> go.Figure:
    """Generates a Plotly gauge indicator chart for overall model confidence."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=mean_plddt,
            title={"text": "Mean Model pLDDT", "font": {"color": "#F1F5F9", "size": 14}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#94A3B8"},
                "bar": {"color": "#00F2FE"},
                "steps": [
                    {"range": [0, 50], "color": "rgba(255, 75, 75, 0.3)"},
                    {"range": [50, 70], "color": "rgba(255, 159, 67, 0.3)"},
                    {"range": [70, 90], "color": "rgba(79, 172, 254, 0.3)"},
                    {"range": [90, 100], "color": "rgba(56, 239, 125, 0.3)"},
                ],
            },
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#F1F5F9", "family": "Inter"},
        margin=dict(l=20, r=20, t=40, b=20),
        height=220,
    )

    return fig


def render_amino_acid_bar(sequence: str) -> go.Figure:
    """Generates a horizontal bar chart of amino acid composition frequency."""
    if not sequence:
        sequence = "ACDEFGHIKLMNPQRSTVWY"

    counts = Counter(sequence)
    sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    aa_names = [item[0] for item in sorted_items]
    freqs = [item[1] for item in sorted_items]

    fig = px.bar(
        x=aa_names,
        y=freqs,
        labels={"x": "Amino Acid Residue", "y": "Frequency Count"},
        color=freqs,
        color_continuous_scale="Viridis",
    )

    fig.update_layout(
        title=dict(
            text="Amino Acid Composition Frequency",
            font=dict(color="#F1F5F9", size=14, family="Inter"),
        ),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", tickfont=dict(color="#94A3B8")),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", tickfont=dict(color="#94A3B8")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18, 26, 43, 0.5)",
        coloraxis_showscale=False,
        margin=dict(l=30, r=30, t=40, b=30),
        height=240,
    )

    return fig
