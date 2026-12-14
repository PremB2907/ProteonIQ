import socket
import streamlit as st


def get_network_url() -> str:
    """Detects active local network IP address and constructs Streamlit network URL."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return f"http://{ip}:8501"
    except Exception:
        return "http://localhost:8501"


PAGE_OPTIONS = {
    "Home": "🏠 Home",
    "Research Benchmarks": "📊 Research Benchmarks",
    "Protein Analysis": "🧬 Protein Analysis",
    "Mutation Simulator": "⚡ Mutation Simulator",
    "Drug Docking": "💊 Drug Docking",
    "Voice Assistant": "🎙️ Voice Assistant",
    "Live Literature": "📰 Live Literature",
    "Disease Insights": "🩺 Disease Insights",
    "AI Reasoning": "🧠 AI Reasoning",
    "Knowledge Graph": "🌐 Knowledge Graph",
    "Protein Comparison": "⚖️ Protein Comparison",
    "LLM Assistant": "🤖 LLM Assistant",
    "Reports": "📄 PDF Reports",
    "Settings": "⚙️ Settings",
}


def _on_radio_change():
    selected_label = st.session_state.get("sidebar_radio_selection")
    for key, label in PAGE_OPTIONS.items():
        if label == selected_label:
            st.session_state["current_page"] = key
            break


def render_sidebar() -> str:
    """Renders the custom styled sidebar and returns the selected page key."""
    with st.sidebar:
        # Platform Brand Header
        st.markdown(
            """
            <div style="text-align: center; padding: 10px 0 16px 0;">
                <div style="font-size: 2.2rem; font-weight: 800; font-family: 'Outfit', sans-serif; background: linear-gradient(135deg, #38BDF8 0%, #818CF8 50%, #C084FC 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                    ProteonIQ
                </div>
                <div style="font-size: 0.74rem; color: #94A3B8; margin-top: 2px; font-weight: 600; letter-spacing: 0.08em; font-family: 'Space Grotesk', monospace;">
                    EXPLAINABLE PROTEIN INTELLIGENCE
                </div>
                <div style="margin-top: 10px; display: flex; justify-content: center; gap: 6px;">
                    <span style="background: rgba(56,189,248,0.12); color: #38BDF8; border: 1px solid rgba(56,189,248,0.3); padding: 2px 8px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem; font-family: 'Space Grotesk', monospace;">A</span>
                    <span style="background: rgba(192,132,252,0.12); color: #C084FC; border: 1px solid rgba(192,132,252,0.3); padding: 2px 8px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem; font-family: 'Space Grotesk', monospace;">T</span>
                    <span style="background: rgba(52,211,153,0.12); color: #34D399; border: 1px solid rgba(52,211,153,0.3); padding: 2px 8px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem; font-family: 'Space Grotesk', monospace;">G</span>
                    <span style="background: rgba(251,191,36,0.12); color: #FBBF24; border: 1px solid rgba(251,191,36,0.3); padding: 2px 8px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem; font-family: 'Space Grotesk', monospace;">C</span>
                </div>
            </div>
            <hr style="border: 0; height: 1px; background: rgba(255,255,255,0.06); margin: 0 0 16px 0;" />
            """,
            unsafe_allow_html=True,
        )

        # Navigation Menu
        st.markdown(
            "<div style='font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 8px;'>Navigation</div>",
            unsafe_allow_html=True,
        )

        labels = list(PAGE_OPTIONS.values())
        keys = list(PAGE_OPTIONS.keys())

        # Ensure default session state key exists
        if "sidebar_radio_selection" not in st.session_state:
            st.session_state["sidebar_radio_selection"] = labels[0]

        selected_label = st.radio(
            label="Select Navigation View",
            options=labels,
            label_visibility="collapsed",
            key="sidebar_radio_selection",
        )

        # Map back selected label to page key
        selected_key = keys[labels.index(selected_label)] if selected_label in labels else keys[0]
        st.session_state["current_page"] = selected_key

        # Quick preset protein shortcut box
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown(
            "<div style='font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 8px;'>Quick Select Target</div>",
            unsafe_allow_html=True,
        )

        protein_options = ["TP53", "CFTR", "BRCA1", "EGFR", "ACE2", "INS", "APP", "TNF"]
        if "preset_protein_selector" not in st.session_state:
            st.session_state["preset_protein_selector"] = protein_options[0]

        preset_protein = st.selectbox(
            "Select Protein Target",
            options=protein_options,
            key="preset_protein_selector",
            label_visibility="collapsed",
        )
        st.session_state["selected_protein"] = preset_protein

        # Dynamic Network URL QR Code Card
        net_url = get_network_url()
        qr_api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=130x130&data={net_url}&color=00F2FE&bgcolor=0D111D"

        st.markdown(
            f"""
            <div style="margin-top: 20px; padding: 12px; background: rgba(18, 26, 43, 0.7); border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 12px; text-align: center;">
                <div style="font-size: 0.75rem; font-weight: 800; color: #00F2FE; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px; font-family: 'Space Grotesk', monospace;">
                    📱 Scan Network URL QR
                </div>
                <div style="font-size: 0.7rem; color: #94A3B8; font-family: monospace; margin-bottom: 8px; word-break: break-all;">
                    {net_url}
                </div>
                <div style="display: flex; justify-content: center;">
                    <img src="{qr_api_url}" width="120" height="120" style="border-radius: 8px; border: 1.5px solid #00F2FE;" alt="Network QR Code" />
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Footer Status Card
        st.markdown(
            """
            <div style="margin-top: 14px; padding: 12px; background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 10px; font-size: 0.78rem; color: #94A3B8; text-align: center;">
                <span style="color: #38EF7D;">●</span> Engine Operational<br/>
                <span style="font-size: 0.72rem; color: #64748B;">Knowledge Base: 8 Rules Loaded</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected_key
