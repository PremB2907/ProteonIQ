"""
Scientific status badges and workspace header bar with non-color-only indicators.
"""

from __future__ import annotations

import html
import streamlit as st

from frontend.theme import SCIENTIFIC_TOKENS

STATUS_STYLES = {
    "VERIFIED": {"icon": "[VERIFIED]", "color": SCIENTIFIC_TOKENS["status_verified"]},
    "EXPLORATORY": {"icon": "[EXPLORATORY]", "color": SCIENTIFIC_TOKENS["status_exploratory"]},
    "NOT_EVALUATED": {"icon": "[NOT EVALUATED]", "color": SCIENTIFIC_TOKENS["status_unavailable"]},
    "BLOCKED": {"icon": "[BLOCKED]", "color": SCIENTIFIC_TOKENS["status_blocked"]},
    "LIVE": {"icon": "[LIVE]", "color": SCIENTIFIC_TOKENS["status_verified"]},
    "CACHED": {"icon": "[CACHED]", "color": SCIENTIFIC_TOKENS["accent_cyan"]},
    "UNAVAILABLE": {"icon": "[UNAVAILABLE]", "color": SCIENTIFIC_TOKENS["status_unavailable"]},
    "DEMO": {"icon": "[DEMO]", "color": SCIENTIFIC_TOKENS["status_exploratory"]},
}


def format_status_badge_html(status: str, label: str = "") -> str:
    """Returns HTML for a high-contrast, non-color-only status pill."""
    key = (status or "UNAVAILABLE").upper()
    meta = STATUS_STYLES.get(key, STATUS_STYLES["UNAVAILABLE"])
    color = meta["color"]
    text = html.escape(f"{meta['icon']} {label}".strip())
    return (
        f'<span style="display:inline-block;padding:2px 8px;border-radius:6px;'
        f'border:1px solid {color};color:{color};background:rgba(15,23,42,0.85);'
        f'font-family:{SCIENTIFIC_TOKENS["font_mono"]};font-size:0.78rem;font-weight:700;">'
        f'{text}</span>'
    )


def render_workspace_status_bar(
    kb_version: str = "unavailable",
    repro_hash: str = "unavailable",
    offline_mode: bool = False,
) -> None:
    """Renders a compact scientific workspace provenance strip at the top of a page."""
    mode_badge = format_status_badge_html("CACHED" if offline_mode else "LIVE", "OFFLINE CACHE" if offline_mode else "ONLINE READY")
    st.markdown(
        f"""
        <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
                    gap:10px;padding:10px 14px;margin-bottom:14px;border-radius:10px;
                    background:{SCIENTIFIC_TOKENS['bg_surface']};
                    border:1px solid rgba(34,211,238,0.22);">
            <div style="font-family:{SCIENTIFIC_TOKENS['font_sans']};font-size:0.88rem;color:{SCIENTIFIC_TOKENS['text_primary']};font-weight:600;">
                ProteonIQ 2.0 Research Workspace
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-family:{SCIENTIFIC_TOKENS['font_mono']};font-size:0.78rem;color:{SCIENTIFIC_TOKENS['text_muted']};">
                <span>KB: <code>{html.escape(str(kb_version))}</code></span>
                <span>Repro Hash: <code>{html.escape(str(repro_hash))}</code></span>
                {mode_badge}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

