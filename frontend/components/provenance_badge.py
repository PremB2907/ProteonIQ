"""
ProteonIQ - Reusable Scientific Data Provenance Badge Component
"""

from typing import Optional, List
import streamlit as st

STATUS_LABELS = {
    "LIVE": ("🟢 LIVE", "Data retrieved directly from external provider."),
    "CACHED": ("🔵 CACHED", "Data served from verified local cache."),
    "STALE": ("🟡 STALE", "Cached data past TTL; provider refresh recommended."),
    "UNAVAILABLE": ("⚪ UNAVAILABLE", "Data could not be retrieved from provider."),
    "DEMO": ("🟣 DEMO", "Educational demonstration data only — not a live or computed result."),
    "UNVERIFIED": ("🟠 UNVERIFIED", "Data retrieved but not independently validated."),
}


def render_provenance_badge(
    availability: str,
    provider: str,
    validation: str = "UNVERIFIED",
    source_id: Optional[str] = None,
    retrieved_at_utc: Optional[str] = None,
    source_url: Optional[str] = None,
    limitations: Optional[List[str]] = None,
) -> None:
    """Renders an accessible provenance badge and expandable metadata."""
    label, desc = STATUS_LABELS.get(availability.upper(), ("⚪ UNKNOWN", "Unknown availability state."))
    st.caption(f"**{label}** | Provider: `{provider}` | Validation: `{validation}`")
    with st.expander("Provenance & Limitations", expanded=False):
        st.write(desc)
        if source_id:
            st.write(f"- **Source ID:** `{source_id}`")
        if retrieved_at_utc:
            st.write(f"- **Retrieved (UTC):** `{retrieved_at_utc}`")
        if source_url:
            st.write(f"- **Source URL:** {source_url}")
        if limitations:
            for lim in limitations:
                st.write(f"- **Limitation:** {lim}")

