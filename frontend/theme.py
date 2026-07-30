"""
ProteonIQ - Gen-Z Theme & Styling Injector with Horizontal ATGC DNA Sequence Strips
"""

from pathlib import Path
import streamlit as st

STYLES_PATH = Path(__file__).parent / "styles.css"

# Horizontal Continuous ATGC DNA Sequence Strips HTML
DNA_HORIZONTAL_HTML = """
<div class="dna-horizontal-overlay">
    <div class="dna-h-row">
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
    </div>
    <div class="dna-h-row">
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
    </div>
    <div class="dna-h-row">
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
    </div>
    <div class="dna-h-row">
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
    </div>
</div>
"""


def inject_custom_css() -> None:
    """Injects Gen-Z styles and horizontal scrolling ATGC DNA sequence background strips."""
    if STYLES_PATH.exists():
        with open(STYLES_PATH, "r", encoding="utf-8") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        st.markdown(DNA_HORIZONTAL_HTML, unsafe_allow_html=True)
    else:
        st.warning("Custom CSS file not found.")


def render_glass_card(title: str, content_html: str, icon: str = "⚡") -> str:
    """Helper to generate HTML string for a glassmorphism card component."""
    return f"""
    <div class="glass-card">
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
            <span style="font-size: 1.4rem;">{icon}</span>
            <h3 style="margin: 0; color: #F8FAFC; font-size: 1.25rem; font-weight: 700; font-family: 'Outfit', sans-serif;">{title}</h3>
        </div>
        <div>{content_html}</div>
    </div>
    """
