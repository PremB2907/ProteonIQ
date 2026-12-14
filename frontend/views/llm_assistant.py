"""
ProteonIQ - Dynamic AI Agent Chatbot & Multi-Persona Assistant View Component
"""

import streamlit as st
from backend.app_services import get_rag_pipeline
from backend.llm import llm_client, PERSONA_PROMPTS
from backend.rag import AblationCondition
from backend.search import search_coordinator
from frontend.components.disclaimer import render_disclaimer


def render_llm_assistant_page() -> None:
    """Renders the Dynamic AI Agent Chatbot & Persona Question Answering interface."""
    render_disclaimer(compact=True)

    selected_protein = st.session_state.get("selected_protein", "TP53")

    st.markdown(
        f"""
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">🤖 ProteonIQ AI Agent Chat & Explanation Engine</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Target Protein: <strong style="color: #00F2FE;">{selected_protein}</strong> | Powered by Groq LLaMA 3.3 70B & Gemini. Ask ANY custom question dynamically!
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    profile = search_coordinator.search(selected_protein)
    rag_res = get_rag_pipeline().run(selected_protein, ablation=AblationCondition.A3_NO_LLM)
    with st.expander("Evidence-Grounded RAG Context (Canonical Pipeline)", expanded=False):
        st.caption(f"Corpus citations: {len(rag_res.citations)} | Abstained: {rag_res.abstained}")
        st.text(rag_res.answer)

    context_text = f"""
    Symbol: {profile.symbol}
    UniProt Accession: {profile.uniprot_id}
    Protein Name: {profile.name}
    Gene: {profile.gene}
    Organism: {profile.organism}
    Biological Function: {profile.biological_function}
    Subcellular Location: {profile.subcellular_location}
    Sequence Length: {profile.sequence_length} aa
    AlphaFold Mean pLDDT Confidence: {profile.af_metrics.get('mean_plddt', 88.5)}
    """

    # Top Controls Row: Persona Selector & API Key Settings
    col_persona, col_key = st.columns([1, 1])

    if "llm_persona_selector" not in st.session_state:
        st.session_state["llm_persona_selector"] = "College Student"

    with col_persona:
        selected_persona = st.selectbox(
            "Select Educational Persona Level",
            options=["Beginner", "College Student", "Medical Student", "Researcher"],
            key="llm_persona_selector",
        )

    with col_key:
        with st.expander("🔑 API Key Settings (Groq / Gemini)"):
            user_key = st.text_input("Enter Groq (gsk_...) or Gemini (AIzaSy...) Key", value="", type="password", placeholder="gsk_... or AIzaSy...")
            if user_key:
                llm_client.api_key = user_key
                st.success("API key updated!")

    st.markdown("<br/>", unsafe_allow_html=True)

    # Preset Quick Suggestion Chips
    st.markdown("<div style='font-size: 0.85rem; font-weight: 700; color: #94A3B8; margin-bottom: 8px;'>💡 Preset Suggestion Prompts:</div>", unsafe_allow_html=True)
    chip_col1, chip_col2, chip_col3, chip_col4 = st.columns(4)

    preset_q1 = f"Explain the main function of {profile.symbol}"
    preset_q2 = f"How do mutations in {profile.symbol} cause disease?"
    preset_q3 = f"Explain the 3D structure and pLDDT confidence of {profile.symbol}"
    preset_q4 = f"Suggest diagnostic tests and research for {profile.symbol}"

    active_prompt = ""

    with chip_col1:
        if st.button(f"🔍 Overview of {profile.symbol}", width="stretch"):
            active_prompt = preset_q1
    with chip_col2:
        if st.button(f"🧬 Disease Mutations", width="stretch"):
            active_prompt = preset_q2
    with chip_col3:
        if st.button(f"🧊 3D Structure & pLDDT", width="stretch"):
            active_prompt = preset_q3
    with chip_col4:
        if st.button(f"🧪 Diagnostic Tests", width="stretch"):
            active_prompt = preset_q4

    st.markdown("<br/>", unsafe_allow_html=True)

    # Dynamic Chat / Custom Question Input Box
    q_col1, q_col2 = st.columns([5, 1])

    if active_prompt:
        st.session_state["custom_agent_question_input"] = active_prompt

    with q_col1:
        custom_question = st.text_input(
            "Ask ANY Custom Question to the ProteonIQ AI Agent...",
            placeholder=f"e.g. What happens if {profile.symbol} is mutated? How does it interact with downstream pathways?",
            key="custom_agent_question_input",
            label_visibility="collapsed",
        )

    with q_col2:
        ask_btn = st.button("💬 Ask Agent", width="stretch")

    # Process Dynamic Question Execution
    question_to_submit = custom_question.strip() if custom_question else active_prompt

    if (ask_btn or active_prompt) and question_to_submit:
        with st.spinner(f"AI Agent generating response in {selected_persona} mode..."):
            response = llm_client.ask_agent(
                user_question=question_to_submit,
                protein_symbol=profile.symbol,
                context_text=context_text,
                persona=selected_persona,
            )

        # Store in session state chat history
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []

        st.session_state["chat_history"].insert(
            0,
            {
                "question": question_to_submit,
                "persona": selected_persona,
                "answer": response,
                "protein": profile.symbol,
            },
        )

    # Display Conversation History Cards
    if "chat_history" in st.session_state and st.session_state["chat_history"]:
        st.markdown("<br/>", unsafe_allow_html=True)
        st.markdown(
            "<h3 style='color: #F8FAFC; font-weight: 700;'>💬 AI Agent Conversation Stream</h3>",
            unsafe_allow_html=True,
        )

        for idx, item in enumerate(st.session_state["chat_history"]):
            st.markdown(
                f"""
                <div class="glass-card" style="margin-bottom: 16px; border-left: 4px solid #38BDF8;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                        <span class="badge-pill badge-blue">Target: {item['protein']}</span>
                        <span class="badge-pill badge-purple">Persona Mode: {item['persona']}</span>
                    </div>
                    <div style="font-size: 1.1rem; font-weight: 700; color: #38BDF8; margin-bottom: 12px;">
                        ❓ Q: {item['question']}
                    </div>
                    <div style="color: #F8FAFC; line-height: 1.7; font-size: 0.98rem; padding: 14px; background: rgba(9, 13, 22, 0.6); border-radius: 12px; border: 1px solid rgba(255,255,255,0.06);">
                        {item['answer']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        # Initial State Helper Card
        st.markdown(
            f"""
            <div class="glass-card" style="margin-top: 16px;">
                <h4 style="color: #38BDF8; margin-top: 0;">💬 Dynamic AI Agent Q&A Interface</h4>
                <p style="color: #94A3B8; margin-bottom: 0;">
                    Type any custom question above or click one of the suggestion chips to ask the ProteonIQ AI Agent. 
                    The agent adapts its response dynamically based on the selected persona level (<strong>{selected_persona}</strong>) and context for <strong>{profile.symbol}</strong>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
