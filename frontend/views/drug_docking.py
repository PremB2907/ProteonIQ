"""
ProteonIQ - Virtual Drug Docking Sandbox View
"""

import streamlit as st
from backend.docking_engine import DrugDockingEngine
from backend.llm import UnifiedLLMClient
from frontend.components.protein_viewer import render_3dmol_viewer

llm_client = UnifiedLLMClient()


def render_drug_docking_page() -> None:
    st.markdown(
        """
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="pulse-indicator"></span>
                <span style="font-family: 'Space Grotesk', monospace; font-size: 0.8rem; color: #34D399; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700;">
                    Virtual Ligand & Active Site Sandbox
                </span>
            </div>
            <h1 class="gradient-title" style="font-size: 2.3rem; margin: 4px 0;">
                💊 Virtual Drug Docking Sandbox
            </h1>
            <p style="color: #94A3B8; font-size: 0.95rem; margin-top: 2px;">
                In-silico molecular docking, binding affinity (ΔG kcal/mol) computation, and ligand-protein pocket visualization.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_protein = st.session_state.get("selected_protein", "TP53")

    available_ligands = DrugDockingEngine.get_ligands_for_target(selected_protein)
    ligand_names = [l["name"] for l in available_ligands]

    # Ensure selected ligand in session state is valid for active protein target
    if st.session_state.get("docking_ligand_select") not in ligand_names:
        st.session_state["docking_ligand_select"] = ligand_names[0]

    col_ctrl, col_view = st.columns([1, 1.2])

    with col_ctrl:
        st.markdown("<h3 style='font-size: 1.1rem; color: #F8FAFC;'>Target & Ligand Selection</h3>", unsafe_allow_html=True)
        default_lig_idx = ligand_names.index(st.session_state["docking_ligand_select"]) if st.session_state["docking_ligand_select"] in ligand_names else 0
        selected_ligand_name = st.selectbox("Select Small Molecule / Drug", options=ligand_names, index=default_lig_idx, key="docking_ligand_select")

        docking_res = DrugDockingEngine.run_docking_simulation(selected_protein, selected_ligand_name)

        st.markdown(
            f"""
            <div class="bio-card" style="margin-top: 14px;">
                <div style="font-size: 0.75rem; color: #34D399; font-weight: 700; text-transform: uppercase; font-family: 'Space Grotesk', monospace;">
                    {docking_res['clinical_phase']}
                </div>
                <div style="font-size: 1.3rem; font-weight: 800; color: #F8FAFC; margin: 4px 0;">
                    {docking_res['ligand']}
                </div>
                <div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 12px;">
                    {docking_res['ligand_type']}
                </div>
                <div style="background: rgba(3, 7, 18, 0.8); border: 1px solid rgba(0, 242, 254, 0.2); border-radius: 8px; padding: 10px; font-family: 'Space Grotesk', monospace; font-size: 0.78rem; color: #00F2FE; word-break: break-all;">
                    SMILES: {docking_res['smiles']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<br/>", unsafe_allow_html=True)
        d1, d2, d3 = st.columns(3)
        with d1:
            st.metric("Binding Affinity", f"{docking_res['binding_affinity_kcal']} kcal/mol", delta="High Affinity" if docking_res['binding_affinity_kcal'] < -9.0 else "Moderate")
        with d2:
            st.metric("Inhibition Ki", f"{docking_res['inhibition_constant_ki_nm']} nM")
        with d3:
            st.metric("H-Bonds", f"{docking_res['hydrogen_bonds']} contacts")

        st.markdown(
            f"""
            <div style="margin-top: 14px; padding: 12px; background: rgba(255,255,255,0.03); border-radius: 10px; border: 1px solid rgba(255,255,255,0.06);">
                <div style="font-size: 0.8rem; color: #64748B; font-weight: 700; text-transform: uppercase;">Key Interacting Residues</div>
                <div style="margin-top: 6px; display: flex; flex-wrap: wrap; gap: 6px;">
                    {"".join([f'<span class="badge-pill badge-blue">{r}</span>' for r in docking_res['contact_residues']])}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_view:
        st.markdown("<h3 style='font-size: 1.1rem; color: #F8FAFC;'>Active Site & Pocket Binding View</h3>", unsafe_allow_html=True)
        render_3dmol_viewer(pdb_id=selected_protein, height=440)

    st.markdown("<hr style='border: 0; height: 1px; background: rgba(255,255,255,0.08); margin: 24px 0;'/>", unsafe_allow_html=True)
    st.markdown("<h3 style='font-size: 1.2rem; color: #F8FAFC;'>🔬 Mechanism of Action & LLM Docking Rationale</h3>", unsafe_allow_html=True)

    if st.button("🤖 Generate LLM Docking Rationale"):
        with st.spinner("Analyzing ligand-protein binding interface..."):
            prompt_context = f"""
            Target: {selected_protein}
            Ligand: {docking_res['ligand']} ({docking_res['ligand_type']})
            Binding Free Energy (ΔG): {docking_res['binding_affinity_kcal']} kcal/mol
            Interacting Residues: {', '.join(docking_res['contact_residues'])}
            Mechanism: {docking_res['mechanism']}
            """
            explanation = llm_client.ask_agent(
                user_question=f"Explain the therapeutic drug docking rationale of {docking_res['ligand']} targeting {selected_protein}.",
                protein_symbol=selected_protein,
                context_text=prompt_context,
                persona="Researcher"
            )
            st.markdown(f"<div class='bio-card'>{explanation}</div>", unsafe_allow_html=True)
