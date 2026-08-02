"""
ProteonIQ - Settings & Platform Diagnostics View Component
"""

import sys
import streamlit as st
from backend.database import db
from backend.expert_system import rule_base
from backend.llm import llm_client
from frontend.components.disclaimer import render_disclaimer


def render_settings_page() -> None:
    """Renders platform configuration, cache management, and system diagnostics."""
    render_disclaimer(compact=True)

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">⚙️ Platform Settings & System Diagnostics</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Configure API integrations, manage local SQLite database cache, and monitor system performance metrics.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. API Keys & Gemini Settings
    st.markdown(
        """
        <div class="glass-card">
            <h3 style="color: #00F2FE; margin-top: 0; font-size: 1.15rem; font-weight: 700;">🔑 AI & LLM Engine Settings</h3>
        """,
        unsafe_allow_html=True,
    )

    gemini_key = st.text_input(
        "Google Gemini API Key",
        value=llm_client.api_key,
        type="password",
        placeholder="Enter AIzaSy... API key for live web LLM generation",
    )

    if st.button("Save Gemini API Key"):
        llm_client.api_key = gemini_key
        st.success("API key updated successfully!")

    st.markdown("</div>", unsafe_allow_html=True)

    # 2. Database Cache Management
    st.markdown(
        """
        <div class="glass-card">
            <h3 style="color: #9D50BB; margin-top: 0; font-size: 1.15rem; font-weight: 700;">💾 SQLite Cache Manager</h3>
            <p style="color: #94A3B8; font-size: 0.85rem;">
                ProteonIQ caches fetched UniProt metadata and AlphaFold structure metrics locally to accelerate response latency.
            </p>
        """,
        unsafe_allow_html=True,
    )

    col_c1, col_c2 = st.columns(2)

    with col_c1:
        if st.button("🗑️ Clear Local SQLite Cache", use_container_width="stretch"):
            db.clear_cache()
            st.success("Local SQLite protein cache cleared!")

    with col_c2:
        if st.button("🔄 Reload Knowledge Base Rules", use_container_width="stretch"):
            rule_base.load_rules()
            st.success(f"Rule Base reloaded! Total Rules: {len(rule_base.rules)}")

    st.markdown("</div>", unsafe_allow_html=True)

    # 3. System Diagnostics
    st.markdown("<h3 style='color: #F1F5F9; font-weight: 700;'>💻 System Diagnostics & Health</h3>", unsafe_allow_html=True)

    d_col1, d_col2, d_col3, d_col4 = st.columns(4)

    with d_col1:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val" style="font-size: 1.1rem; color: #00F2FE;">Python {sys.version_info.major}.{sys.version_info.minor}</div>
                <div class="glass-metric-lbl">Runtime Version</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with d_col2:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val" style="font-size: 1.1rem; color: #38EF7D;">v{st.__version__}</div>
                <div class="glass-metric-lbl">Streamlit Core</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with d_col3:
        st.markdown(
            f"""
            <div class="glass-metric">
                <div class="glass-metric-val" style="font-size: 1.1rem; color: #9D50BB;">{len(rule_base.rules)} Rules</div>
                <div class="glass-metric-lbl">Knowledge Base</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with d_col4:
        st.markdown(
            """
            <div class="glass-metric">
                <div class="glass-metric-val" style="font-size: 1.1rem; color: #4FACFE;">SQLite3</div>
                <div class="glass-metric-lbl">Cache Storage</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
