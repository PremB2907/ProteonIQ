"""
ProteonIQ - Clinical & Educational Disclaimer Banner Component
"""

import streamlit as st


def render_disclaimer(compact: bool = False) -> None:
    """Renders a mandatory educational disclaimer banner asserting non-diagnostic scope."""
    if compact:
        st.markdown(
            """
            <div class="disclaimer-box">
                <span style="font-size: 1.2rem; flex-shrink: 0;">⚠️</span>
                <div>
                    <strong>Educational Disclaimer:</strong> ProteonIQ is an AI-powered protein intelligence reference system. 
                    It is strictly intended for research and educational purposes, not clinical patient diagnosis.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="disclaimer-box">
                <span style="font-size: 1.4rem; flex-shrink: 0;">⚠️</span>
                <div>
                    <h4 style="margin: 0 0 4px 0; color: #FF9F43; font-weight: 700;">Academic & Research Disclaimer</h4>
                    <p style="margin: 0; font-size: 0.88rem; line-height: 1.4; color: #FFD29D;">
                        ProteonIQ is an educational AI system integrating AlphaFold structures, UniProt metadata, and rule-based logical inference. 
                        <strong>This platform is NOT a clinical disease prediction or diagnostic tool.</strong> 
                        All generated insights, test suggestions, and prognosis details must be independently verified by qualified healthcare professionals and molecular biologists.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
