"""
ProteonIQ - Voice-Activated AI Lab Assistant View
Uses Web Speech API (SpeechRecognition & SpeechSynthesis) for hands-free queries and voice command interface.
"""

import streamlit as st
import streamlit.components.v1 as components
from backend.llm import UnifiedLLMClient

llm_client = UnifiedLLMClient()


def render_voice_assistant_page() -> None:
    st.markdown(
        """
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="pulse-indicator"></span>
                <span style="font-family: 'Space Grotesk', monospace; font-size: 0.8rem; color: #00F2FE; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 800;">
                    Voice-Activated Bio-Assistant Interface
                </span>
            </div>
            <h1 class="gradient-title" style="font-size: 2.3rem; margin: 4px 0;">
                🎙️ Voice-Activated AI Lab Assistant
            </h1>
            <p style="color: #A0AEC0; font-size: 0.95rem; margin-top: 2px;">
                Hands-free voice recognition, natural language query processing, and automated spoken audio responses.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_protein = st.session_state.get("selected_protein", "TP53")
    if "voice_persona" not in st.session_state:
        st.session_state["voice_persona"] = "Medical Student"

    persona = st.selectbox("Assistant Persona Mode", options=["Beginner", "College Student", "Medical Student", "Researcher"], key="voice_persona")

    # Web Speech API HTML/JS Component
    voice_js_component = f"""
    <div style="background: #0D111D; border: 2px solid #00F2FE; border-radius: 10px; padding: 24px; text-align: center; margin-bottom: 24px; box-shadow: 4px 4px 0px #FF007F;">
        <div id="mic-status" style="font-family: 'Space Grotesk', monospace; font-size: 1.1rem; color: #00F2FE; font-weight: 800; margin-bottom: 16px;">
            🎙️ Click 'Start Voice Input' or type your prompt below
        </div>
        
        <button id="start-btn" onclick="startSpeechRecognition()" style="background: #00F2FE; color: #05070F; border: 2px solid #FFFFFF; border-radius: 8px; padding: 12px 30px; font-weight: 900; font-size: 1rem; cursor: pointer; box-shadow: 3px 3px 0px #000;">
            🎤 Start Voice Input
        </button>
        <button id="stop-btn" onclick="stopSpeechRecognition()" style="background: #FF007F; color: #FFFFFF; border: 2px solid #FFFFFF; border-radius: 8px; padding: 12px 24px; font-weight: 800; margin-left: 10px; cursor: pointer; box-shadow: 3px 3px 0px #000;">
            ⏹️ Stop
        </button>
        
        <div style="margin-top: 20px; text-align: left;">
            <label style="font-size: 0.8rem; color: #A0AEC0; font-weight: 800; text-transform: uppercase;">Transcript / Recognized Voice Query:</label>
            <input type="text" id="speech-transcript" placeholder="Listening for speech..." style="width: 100%; background: #03050C; border: 2px solid #00FF66; border-radius: 8px; padding: 12px; color: #00FF66; font-family: 'Space Grotesk', monospace; font-size: 1rem; margin-top: 6px;" readonly />
        </div>
    </div>

    <script>
        var recognition;
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {{
            var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = true;
            recognition.lang = 'en-US';

            recognition.onstart = function() {{
                document.getElementById('mic-status').innerHTML = "🔴 LISTENING... SPEAK NOW INTO YOUR MICROPHONE";
            }};

            recognition.onresult = function(event) {{
                var transcript = '';
                for (var i = event.resultIndex; i < event.results.length; ++i) {{
                    transcript += event.results[i][0].transcript;
                }}
                document.getElementById('speech-transcript').value = transcript;
            }};

            recognition.onerror = function(event) {{
                document.getElementById('mic-status').innerHTML = "⚠️ Speech Recognition Error: " + event.error;
            }};

            recognition.onend = function() {{
                document.getElementById('mic-status').innerHTML = "✅ Voice Captured! Submit query to AI Engine.";
            }};
        }} else {{
            document.getElementById('mic-status').innerHTML = "⚠️ Web Speech API not supported in this browser. Use manual query box.";
        }}

        function startSpeechRecognition() {{
            if (recognition) {{ recognition.start(); }}
        }}
        function stopSpeechRecognition() {{
            if (recognition) {{ recognition.stop(); }}
        }}
    </script>
    """

    components.html(voice_js_component, height=260)

    # Sync query text if target protein changed
    if "voice_query_input" not in st.session_state or st.session_state.get("_last_voice_protein") != selected_protein:
        st.session_state["_last_voice_protein"] = selected_protein
        st.session_state["voice_query_input"] = f"What are the primary pathogenic mutations and drug targets in {selected_protein}?"

    user_query = st.text_input("Or Enter / Edit Voice Query Manually:", key="voice_query_input")

    c_preset1, c_preset2, c_preset3 = st.columns(3)
    with c_preset1:
        if st.button(f"🗣️ Summarize {selected_protein} Function"):
            st.session_state["voice_query_input"] = f"Summarize biological function and clinical role of {selected_protein}"
            st.rerun()
    with c_preset2:
        if st.button("🗣️ Explain Drug Targets"):
            st.session_state["voice_query_input"] = f"What are the FDA approved drugs and small molecules targeting {selected_protein}?"
            st.rerun()
    with c_preset3:
        if st.button("🗣️ Mutation Hotspots"):
            st.session_state["voice_query_input"] = f"List key pathogenic mutation hotspots in {selected_protein}"
            st.rerun()

    if st.button("🚀 Process Voice Query & Generate Response", type="primary"):
        with st.spinner("AI Voice Engine Processing..."):
            ans = llm_client.ask_agent(
                user_question=user_query,
                protein_symbol=selected_protein,
                context_text=f"Target Protein: {selected_protein}",
                persona=persona
            )

            st.markdown(
                f"""
                <div class="bio-card" style="border-color: #00F2FE; margin-top: 16px;">
                    <div style="font-size: 0.8rem; color: #00F2FE; font-weight: 800; font-family: 'Space Grotesk', monospace; text-transform: uppercase;">
                        🔊 AI Voice Assistant Response ({persona})
                    </div>
                    <div style="margin-top: 10px;">
                        {ans}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # HTML5 Text-To-Speech player
            tts_html = f"""
            <div style="margin-top: 14px; text-align: center;">
                <button onclick="speakText()" style="background: #00FF66; color: #05070F; border: 2px solid #FFFFFF; border-radius: 8px; padding: 10px 20px; font-weight: 900; font-size: 0.9rem; cursor: pointer; box-shadow: 3px 3px 0px #000;">
                    🔊 Play Spoken Audio Response
                </button>
            </div>
            <script>
                function speakText() {{
                    if ('speechSynthesis' in window) {{
                        window.speechSynthesis.cancel();
                        var text = `{ans[:300].replace("'", "").replace('"', '')}`;
                        var utterance = new SpeechSynthesisUtterance(text);
                        utterance.rate = 1.0;
                        utterance.pitch = 1.0;
                        window.speechSynthesis.speak(utterance);
                    }} else {{
                        alert("Text-to-Speech not supported.");
                    }}
                }}
            </script>
            """
            components.html(tts_html, height=70)
