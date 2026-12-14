"""
ProteonIQ - In-Silico 3D Mutation Impact Simulator View
"""

import streamlit as st
from backend.app_services import get_variant_service
from backend.mutation_engine import MutationSimulatorEngine, AMINO_ACID_PROPERTIES, KNOWN_HOTSPOTS
from backend.llm import UnifiedLLMClient
from frontend.components.protein_viewer import render_3dmol_viewer

llm_client = UnifiedLLMClient()


def render_mutation_simulator_page() -> None:
    st.markdown(
        """
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="pulse-indicator"></span>
                <span style="font-family: 'Space Grotesk', monospace; font-size: 0.8rem; color: #00F2FE; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700;">
                    In-Silico Structural Genomics Engine
                </span>
            </div>
            <h1 class="gradient-title" style="font-size: 2.3rem; margin: 4px 0;">
                🧬 3D Mutation Impact Simulator
            </h1>
            <p style="color: #94A3B8; font-size: 0.95rem; margin-top: 2px;">
                Predict amino acid substitution effects, hydrophobic ΔΔG energy shifts, and structural steric clashes in 3D space.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_protein = st.session_state.get("selected_protein", "TP53")

    # Terminal Input Header
    st.markdown(
        f"""
        <div class="terminal-window">
            <div class="terminal-header">
                <div class="term-dot term-dot-red"></div>
                <div class="term-dot term-dot-yellow"></div>
                <div class="term-dot term-dot-green"></div>
                <div class="term-title">SIMULATOR :: {selected_protein}</div>
            </div>
            <div style="font-family: 'Space Grotesk', monospace; font-size: 0.88rem; color: #E2E8F0;">
                &gt; INITIALIZING MUTATION SIMULATOR PIPELINE FOR TARGET <span style="color: #00F2FE; font-weight: 700;">[{selected_protein}]</span>...
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Track protein changes to reset simulator inputs appropriately
    hotspots = KNOWN_HOTSPOTS.get(selected_protein.upper(), [])
    if st.session_state.get("_sim_last_protein") != selected_protein:
        st.session_state["_sim_last_protein"] = selected_protein
        if hotspots:
            h = hotspots[0]
            st.session_state["sim_pos"] = h["position"]
            if h["wt"] in AMINO_ACID_PROPERTIES:
                st.session_state["sim_wt_aa"] = h["wt"]
            if h["mut"] in AMINO_ACID_PROPERTIES:
                st.session_state["sim_mut_aa"] = h["mut"]

    col_ctrl, col_view = st.columns([1, 1.2])

    with col_ctrl:
        st.markdown("<h3 style='font-size: 1.1rem; color: #F8FAFC;'>Mutation Configuration</h3>", unsafe_allow_html=True)

        if hotspots:
            preset_options = ["-- Select Known Clinical Hotspot --"] + [f"⚡ {h['wt']}{h['position']}{h['mut']}: {h['disease']}" for h in hotspots]
            selected_preset = st.selectbox("Known Clinical Hotspots", options=preset_options, index=0, key=f"sim_hotspot_sel_{selected_protein}")
            if selected_preset and selected_preset != "-- Select Known Clinical Hotspot --":
                idx = preset_options.index(selected_preset) - 1
                h = hotspots[idx]
                if h["wt"] in AMINO_ACID_PROPERTIES:
                    st.session_state["sim_wt_aa"] = h["wt"]
                st.session_state["sim_pos"] = h["position"]
                if h["mut"] in AMINO_ACID_PROPERTIES:
                    st.session_state["sim_mut_aa"] = h["mut"]

        aa_keys = list(AMINO_ACID_PROPERTIES.keys())

        # Ensure widget keys are initialized in session state
        if "sim_wt_aa" not in st.session_state:
            st.session_state["sim_wt_aa"] = "R"
        if "sim_pos" not in st.session_state:
            st.session_state["sim_pos"] = 273
        if "sim_mut_aa" not in st.session_state:
            st.session_state["sim_mut_aa"] = "H"

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            wt_aa = st.selectbox("Wild-Type (WT)", options=aa_keys, key="sim_wt_aa")
        with c2:
            position = st.number_input("Residue Position", min_value=1, max_value=3000, step=1, key="sim_pos")
        with c3:
            mut_aa = st.selectbox("Mutant (MUT)", options=aa_keys, key="sim_mut_aa")

        wt_name = AMINO_ACID_PROPERTIES[wt_aa]["name"]
        mut_name = AMINO_ACID_PROPERTIES[mut_aa]["name"]

        st.markdown(
            f"""
            <div style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 12px 16px; margin: 12px 0;">
                <div style="font-size: 0.82rem; color: #94A3B8;">Target Substitution:</div>
                <div style="font-family: 'Space Grotesk', monospace; font-size: 1.3rem; font-weight: 800; color: #38BDF8;">
                    {wt_aa}{position}{mut_aa} <span style="font-size: 0.85rem; color: #CBD5E1; font-weight: 500;">({wt_name} → {mut_name})</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        sim_results = MutationSimulatorEngine.simulate_mutation(selected_protein, int(position), wt_aa, mut_aa)
        if not sim_results.get("valid", True):
            st.error(sim_results.get("error", "Invalid mutation input."))
            return
        var_res = get_variant_service().analyze_substitution(selected_protein, int(position), wt_aa, mut_aa)

        # Display Quantitative Metrics
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Physicochemical Change Score", f"{sim_results['physicochemical_change_score']} (dimensionless)")
        with m2:
            st.metric("Grantham Distance", f"{var_res.grantham_distance}" if var_res.grantham_distance is not None else "N/A")
        with m3:
            st.metric("BLOSUM62 Score", f"{var_res.blosum62_score}" if var_res.blosum62_score is not None else "N/A")

        st.markdown(
            f"""
            <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid {sim_results['risk_color']}; border-radius: 12px; padding: 14px; margin-top: 10px;">
                <div style="font-size: 0.75rem; text-transform: uppercase; color: #94A3B8; font-weight: 700; letter-spacing: 0.05em;">In-Silico Classification</div>
                <div style="font-size: 1.05rem; font-weight: 800; color: {sim_results['risk_color']}; margin-top: 2px;">
                    {sim_results['classification']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if sim_results["hotspot_match"]:
            hot = sim_results["hotspot_match"]
            st.warning(f"⚠️ **Clinical Hotspot Identified**: {hot['disease']} — {hot['impact']}")

    with col_view:
        st.markdown("<h3 style='font-size: 1.1rem; color: #F8FAFC;'>3D Structure Viewer with Mutation Focus</h3>", unsafe_allow_html=True)
        render_3dmol_viewer(pdb_id=selected_protein, height=420)

    # LLM Dynamic Analysis Section
    st.markdown("<hr style='border: 0; height: 1px; background: rgba(255,255,255,0.08); margin: 24px 0;'/>", unsafe_allow_html=True)
    st.markdown("<h3 style='font-size: 1.2rem; color: #F8FAFC;'>🤖 LLM Functional & Structural Impact Assessment</h3>", unsafe_allow_html=True)

    if st.button("⚡ Run LLM Mutation Impact Inference"):
        with st.spinner("Analyzing structural perturbation with LLaMA-3.3 / Gemini..."):
            prompt_context = f"""
            Protein: {selected_protein}
            Variant: {wt_aa}{position}{mut_aa}
            WT Amino Acid: {wt_name} (Charge: {sim_results['wt_amino_acid']['charge']}, Hydrophobicity: {sim_results['wt_amino_acid']['hydrophobicity']})
            MUT Amino Acid: {mut_name} (Charge: {sim_results['mut_amino_acid']['charge']}, Hydrophobicity: {sim_results['mut_amino_acid']['hydrophobicity']})
            Physicochemical Change Score (uncalibrated, dimensionless): {sim_results['physicochemical_change_score']}
            Classification: {sim_results['classification']}
            """
            explanation = llm_client.ask_agent(
                user_question=f"Explain how the {wt_aa}{position}{mut_aa} mutation impacts the 3D structure, electrostatic bonds, and cellular function of {selected_protein}.",
                protein_symbol=selected_protein,
                context_text=prompt_context,
                persona="Researcher"
            )
            st.markdown(
                f"""
                <div class="bio-card" style="margin-top: 10px;">
                    {explanation}
                </div>
                """,
                unsafe_allow_html=True,
            )
