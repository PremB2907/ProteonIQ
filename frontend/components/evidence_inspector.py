"""
ProteonIQ - Reusable Scientific Evidence Inspector Component
"""

import streamlit as st
from backend.evidence.models import ScientificConclusion


def render_evidence_inspector(conclusion: ScientificConclusion) -> None:
    """Renders structured evidence evaluation, uncertainties, and abstention disposition."""
    st.subheader(f"Evidence Evaluation: `{conclusion.claim}`")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Logical Status", conclusion.logical_support_status.value)
    with c2:
        st.metric("Disposition", conclusion.response_disposition.value)
    with c3:
        st.metric("Applicability", conclusion.evidence_applicability.value)

    if conclusion.uncertainty_categories:
        st.warning("Uncertainties: " + ", ".join(u.value for u in conclusion.uncertainty_categories))
    if conclusion.scientific_limitations:
        for lim in conclusion.scientific_limitations:
            st.caption(f"Limitation: {lim}")
    with st.expander("Deterministic Explanation & Provenance", expanded=False):
        st.code(conclusion.deterministic_explanation, language="text")
        st.json(conclusion.model_dump())

