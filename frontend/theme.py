"""
ProteonIQ - Cyber Neo-Brutalism Theme Injector with Vertical & Horizontal ATGC DNA Strips
"""

from pathlib import Path
import streamlit as st

STYLES_PATH = Path(__file__).parent / "styles.css"

# Centralized Scientific Research Design Tokens (WCAG-conscious, non-color-only status support)
SCIENTIFIC_TOKENS = {
    "bg_canvas": "#0B1120",
    "bg_surface": "#0F172A",
    "bg_elevated": "#162033",
    "text_primary": "#F8FAFC",
    "text_muted": "#94A3B8",
    "accent_cyan": "#22D3EE",
    "status_verified": "#22C55E",
    "status_blocked": "#EF4444",
    "status_exploratory": "#F59E0B",
    "status_unavailable": "#64748B",
    "font_mono": "'Space Grotesk', 'JetBrains Mono', monospace",
    "font_sans": "'Inter', 'Outfit', sans-serif",
}

# Prominent Vertical & Horizontal ATGC DNA Sequence Strips HTML
DNA_OVERLAY_HTML = """
<!-- Vertical Left DNA Stream -->
<div class="dna-vertical-overlay-left">
    <div class="dna-v-col">
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
    </div>
</div>

<!-- Vertical Right DNA Stream -->
<div class="dna-vertical-overlay-right">
    <div class="dna-v-col">
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
    </div>
</div>

<!-- Horizontal Scrolling Background DNA -->
<div class="dna-horizontal-overlay">
    <div class="dna-h-row">
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
    </div>
    <div class="dna-h-row">
        <span class="base-g">G</span><span class="base-c">C</span><span class="base-t">T</span><span class="base-a">A</span>
        <span class="base-a">A</span><span class="base-t">T</span><span class="base-g">G</span><span class="base-c">C</span>
        <span class="base-c">C</span><span class="base-g">G</span><span class="base-a">A</span><span class="base-t">T</span>
        <span class="base-t">T</span><span class="base-a">A</span><span class="base-c">C</span><span class="base-g">G</span>
    </div>
</div>
"""


def inject_custom_css() -> None:
    """Injects Cyber Neo-Brutalism styles and vertical + horizontal ATGC DNA sequence strips."""
    if STYLES_PATH.exists():
        with open(STYLES_PATH, "r", encoding="utf-8") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        st.markdown(DNA_OVERLAY_HTML, unsafe_allow_html=True)
    else:
        st.warning("Custom CSS file not found.")


def render_glass_card(title: str, content_html: str, icon: str = "⚡") -> str:
    """Helper to generate HTML string for a Neo-Brutalism card component."""
    return f"""
    <div class="glass-card">
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 12px;">
            <span style="font-size: 1.4rem;">{icon}</span>
            <h3 style="margin: 0; color: #FFFFFF; font-size: 1.25rem; font-weight: 800; font-family: 'Outfit', sans-serif;">{title}</h3>
        </div>
        <div>{content_html}</div>
    </div>
    """
