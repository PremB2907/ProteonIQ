"""
ProteonIQ - Voice-Activated AI Lab Assistant View
Uses Web Speech API (SpeechRecognition & SpeechSynthesis) for hands-free queries and voice command interface.
"""

import streamlit as st
from backend.llm import UnifiedLLMClient

llm_client = UnifiedLLMClient()


def render_voice_assistant_page() -> None:
    st.markdown(
        """
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="pulse-indicator"></span>
                <span style="font-family: 'Space Grotesk', monospace; font-size: 0.8rem; color: #C084FC; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700;">
                    Voice-Activated Bio-Assistant Interface
                </span>
            </div>
            <h1 class="gradient-title" style="font-size: 2.3rem; margin: 4px 0;">
                🎙️ Voice-Activated AI Lab Assistant
            </h1>
            <p style="color: #94A3B8; font-size: 0.95rem; margin-top: 2px;">
                Hands-free voice recognition, natural language query processing, and automated spoken audio responses.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_protein = st.session_state.get("selected_protein", "TP53")
    persona = st.selectbox("Assistant Persona Mode", options=["Beginner", "College Student", "Medical Student", "Researcher"], index=2, key="voice_persona")

    # Web Speech API HTML/JS Component
    voice_js_component = f"""
    <div style="background: rgba(11, 15, 25, 0.9); border: 1px solid rgba(192, 132, 252, 0.3); border-radius: 16px; padding: 24px; text-align: center; margin-bottom: 24px;">
        <div id="mic-status" style="font-family: 'Space Grotesk', monospace; font-size: 1.1rem; color: #C084FC; font-weight: 700; margin-bottom: 16px;">
            🎙️ Click 'Start Listening' or type your prompt below
        </div>
        
        <button id="start-btn" onclick="startSpeechRecognition()" style="background: linear-gradient(135deg, #818CF8, #C084FC); color: white; border: none; border-radius: 9999px; padding: 12px 30px; font-weight: 700; font-size: 1rem; cursor: pointer; box-shadow: 0 4px 20px rgba(192, 132, 252, 0.4);">
            🎤 Start Voice Input
        </button>
        <button id="stop-btn" onclick="stopSpeechRecognition()" style="background: rgba(255,255,255,0.1); color: #CBD5E1; border: 1px solid rgba(255,255,255,0.2); border-radius: 9999px; padding: 12px 24px; font-weight: 600; margin-left: 10px; cursor: pointer;">
            ⏹️ Stop
        </button>
        
        <div style="margin-top: 20px; text-align: left;">
            <label style="font-size: 0.8rem; color: #94A3B8; font-weight: 700; text-transform: uppercase;">Transcript / Recognized Voice Query:</label>
            <input type="text" id="speech-transcript" placeholder="Listening for speech..." style="width: 100%; background: #030712; border: 1px solid rgba(0, 242, 254, 0.3); border-radius: 10px; padding: 12px; color: #00F2FE; font-family: 'Space Grotesk', monospace; font-size: 1rem; margin-top: 6px;" readonly />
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

    st.components.v1.html(voice_js_component, height=260)

    # Manual or preset question option
    user_query = st.text_input("Or Enter / Edit Voice Query Manually:", value=f"What are the primary pathogenic mutations and drug targets in {selected_protein}?", key="voice_query_input")

    c_preset1, c_preset2, c_preset3 = st.columns(3)
    with c_preset1:
        if st.button(f"🗣️ Summarize {selected_protein} Function"):
            st.session_state["voice_query_input"] = f"Summarize biological function and clinical role of {selected_protein}"
    with c_preset2:
        if st.button("🗣️ Explain Drug Targets"):
            st.session_state["voice_query_input"] = f"What are the FDA approved drugs and small molecules targeting {selected_protein}?"
    with c_preset3:
        if st.button("🗣️ Mutation Hotspots"):
            st.session_state["voice_query_input"] = f"List key pathogenic mutation hotspots in {selected_protein}"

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
                <div class="bio-card" style="border-color: rgba(192, 132, 252, 0.4); margin-top: 16px;">
                    <div style="font-size: 0.8rem; color: #C084FC; font-weight: 700; font-family: 'Space Grotesk', monospace; text-transform: uppercase;">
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
                <button onclick="speakText()" style="background: rgba(52, 211, 153, 0.15); color: #34D399; border: 1px solid rgba(52, 211, 153, 0.4); border-radius: 9999px; padding: 10px 20px; font-weight: 700; font-size: 0.9rem; cursor: pointer;">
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
            st.components.v1.html(tts_html, height=70)
