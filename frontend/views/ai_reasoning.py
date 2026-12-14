"""
ProteonIQ - AI Reasoning & Logical Inference View Component
"""

import json
import streamlit as st
from backend.expert_system import FactBase, rule_base, forward_engine, backward_engine
from backend.reasoning import visual_reasoning_graph
from backend.search import search_coordinator
from backend.app_services import get_evidence_evaluator
from backend.evidence.models import EvidenceRecord
from frontend.components.disclaimer import render_disclaimer
from frontend.components.evidence_inspector import render_evidence_inspector


def render_ai_reasoning_page() -> None:
    """Renders the AI Reasoning, Knowledge Representation, and Inference Engine UI."""
    render_disclaimer(compact=True)

    selected_protein = st.session_state.get("selected_protein", "TP53")
    evaluator = get_evidence_evaluator()
    ev_conclusion = evaluator(
        subject=f"Protein:{selected_protein}",
        predicate="has_reasoning_context",
        obj=selected_protein,
        evidence_records=[
            EvidenceRecord(
                evidence_id=f"EV-UI-{selected_protein}",
                subject=f"Protein:{selected_protein}",
                predicate="has_reasoning_context",
                obj=selected_protein,
                source_provider="ProteonIQ KB",
                source_record_id=selected_protein,
            )
        ],
    )
    with st.expander("Canonical Evidence Evaluation", expanded=False):
        render_evidence_inspector(ev_conclusion)

    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h2 class="gradient-title" style="margin-bottom: 4px;">🧠 Rule-Based Expert System & Logical Inference Engine</h2>
            <p style="color: #94A3B8; margin-top: 0;">
                Demonstrating Symbolic Artificial Intelligence concepts: Knowledge Representation, Fact Base Assertions, Conflict Resolution, Forward Chaining, and Backward Chaining.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Fetch protein defaults
    profile = search_coordinator.search(selected_protein)

    # Establish initial Fact Base
    fact_base = FactBase()
    fact_base.assert_fact("protein_symbol", profile.symbol)

    # Set default conditions based on selected target
    if profile.symbol == "TP53":
        fact_base.assert_fact("functional_state", "Loss of Function")
    elif profile.symbol == "CFTR":
        fact_base.assert_fact("mutation_type", "F508del")
    elif profile.symbol == "BRCA1":
        fact_base.assert_fact("functional_state", "Homologous Recombination Deficiency")
    elif profile.symbol == "EGFR":
        fact_base.assert_fact("mutation_type", "L858R")
    elif profile.symbol == "ACE2":
        fact_base.assert_fact("pathogen_interaction", "SARS-CoV-2 Spike RBD")
    elif profile.symbol == "INS":
        fact_base.assert_fact("functional_state", "Insulin Deficiency")
    elif profile.symbol == "APP":
        fact_base.assert_fact("cleavage_pathway", "Beta-Gamma Secretase")
    elif profile.symbol == "TNF":
        fact_base.assert_fact("expression_level", "Hyper-Elevated")

    # Navigation Tabs
    tab_forward, tab_backward, tab_rules, tab_facts = st.tabs(
        [
            "⚡ Forward Chaining Simulator",
            "🔍 Backward Chaining Goal Solver",
            "📚 Rule Base Knowledge Inspector",
            "📋 Working Memory Fact Base",
        ]
    )

    # --- TAB 1: FORWARD CHAINING SIMULATOR ---
    with tab_forward:
        st.markdown(
            f"""
            <div class="glass-card" style="padding: 18px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 style="margin: 0; color: #00F2FE; font-weight: 700;">Data-Driven Forward Chaining</h3>
                        <p style="margin: 4px 0 0 0; color: #94A3B8; font-size: 0.88rem;">
                            Starts from initial facts in working memory and iteratively matches rules to infer new clinical conclusions.
                        </p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_left, col_right = st.columns([1, 2])

        with col_left:
            st.markdown("<h4 style='color: #F1F5F9;'>1. Initial Fact Base Input</h4>", unsafe_allow_html=True)
            fact_dict = fact_base.to_dict()
            for k, v in fact_dict.items():
                st.markdown(
                    f"""
                    <div style="padding: 8px 12px; background: rgba(0,242,254,0.08); border: 1px solid rgba(0,242,254,0.2); border-radius: 8px; margin-bottom: 6px;">
                        <span style="color: #64748B; font-size: 0.8rem; text-transform: uppercase;">Fact:</span>
                        <strong style="color: #00F2FE;"> {k}</strong> = <span style="color: #F1F5F9;">{v}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("<br/>", unsafe_allow_html=True)
            run_fc_btn = st.button("🚀 Execute Forward Chaining", width="stretch")

        with col_right:
            st.markdown("<h4 style='color: #F1F5F9;'>2. Inference Execution & Step Trace</h4>", unsafe_allow_html=True)

            # Execute Forward Chaining
            traces, final_facts = forward_engine.run(fact_base)

            if traces:
                st.success(f"Forward Chaining completed cleanly! {len(traces)} rule(s) fired.")

                # Render Step Traces
                for trace in traces:
                    rule = trace.rule
                    st.markdown(
                        f"""
                        <div class="glass-card" style="margin-bottom: 12px; border-left: 4px solid #9D50BB;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                                <span class="badge-pill badge-purple">Step #{trace.step_number}: Rule {rule.rule_id}</span>
                                <span class="badge-pill badge-blue">{rule.category}</span>
                            </div>
                            <h4 style="margin: 0 0 6px 0; color: #F1F5F9; font-weight: 700;">{rule.name}</h4>
                            <div style="font-size: 0.85rem; color: #94A3B8; margin-bottom: 8px;">
                                <strong>Conditions Matched:</strong> {", ".join(trace.matched_conditions)}
                            </div>
                            <div style="font-size: 0.88rem; color: #38EF7D;">
                                <strong>Asserted Facts:</strong>
                                <pre style="background: rgba(0,0,0,0.3); padding: 8px; border-radius: 6px; color: #38EF7D;">{json.dumps(trace.new_facts, indent=2)}</pre>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No matching rules fired for the current initial fact state.")

        # Visual Reasoning Graph
        st.markdown("<br/>", unsafe_allow_html=True)
        st.plotly_chart(visual_reasoning_graph.build_trace_graph(traces), width="stretch")

        # Fired Rules Explanation Section
        if traces:
            st.markdown("<br/>", unsafe_allow_html=True)
            st.markdown("<h3 style='color: #F1F5F9; font-weight: 700;'>💡 Explainable AI: Rule Firing Explanations</h3>", unsafe_allow_html=True)
            for trace in traces:
                r = trace.rule
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <h4 style="color: #00F2FE; margin-top: 0;">Why Rule [{r.rule_id}] Fired</h4>
                        <p style="color: #F1F5F9; line-height: 1.6; font-size: 0.95rem;">{r.explanation}</p>
                        <div style="display: flex; gap: 10px; margin-top: 10px;">
                            <span class="badge-pill badge-purple">{r.evidence_level}</span>
                            <span class="badge-pill badge-cyan">PMIDs: {", ".join(r.pmids)}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # --- TAB 2: BACKWARD CHAINING GOAL SOLVER ---
    with tab_backward:
        st.markdown(
            """
            <div class="glass-card">
                <h3 style="margin: 0; color: #9D50BB; font-weight: 700;">Goal-Driven Backward Chaining</h3>
                <p style="margin: 4px 0 0 0; color: #94A3B8; font-size: 0.88rem;">
                    Evaluates target hypotheses by working backward from conclusions to see if required preconditions are satisfied or provable.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b_col1, b_col2 = st.columns([1, 2])

        with b_col1:
            st.markdown("<h4 style='color: #F1F5F9;'>Target Hypothesis Goal</h4>", unsafe_allow_html=True)

            goal_attribute = st.selectbox(
                "Select Target Attribute",
                options=["disease_association", "severity", "clinical_severity"],
                index=0,
            )

            goal_value = st.selectbox(
                "Select Target Value to Prove",
                options=[
                    "Li-Fraumeni Syndrome & Broad Tumorigenesis",
                    "Cystic Fibrosis (Autosomal Recessive)",
                    "Hereditary Breast and Ovarian Cancer (HBOC) Syndrome",
                    "Non-Small Cell Lung Cancer (NSCLC) Adenocarcinoma",
                    "COVID-19 Respiratory System & Endothelial Pathophysiology",
                    "Type 1 Diabetes Mellitus / Severe Insulin Penia",
                    "Alzheimer's Disease (Early / Late Onset)",
                    "Rheumatoid Arthritis & Inflammatory Bowel Disease (IBD)",
                ],
                index=0,
            )

            solve_btn = st.button("🎯 Prove Hypothesis", width="stretch")

        with b_col2:
            st.markdown("<h4 style='color: #F1F5F9;'>Hypothesis Verification Trace</h4>", unsafe_allow_html=True)

            is_proven, proof_logs = backward_engine.prove_hypothesis(
                target_attribute=goal_attribute,
                target_value=goal_value,
                fact_base=fact_base,
            )

            if is_proven:
                st.success(f"🎯 HYPOTHESIS PROVEN TRUE: '{goal_attribute} = {goal_value}'")
            else:
                st.error(f"❌ HYPOTHESIS UNPROVEN for current Fact Base.")

            # Proof Log Box
            log_str = "\n".join(proof_logs)
            st.code(log_str, language="text")

    # --- TAB 3: RULE BASE KNOWLEDGE INSPECTOR ---
    with tab_rules:
        st.markdown(
            f"<h3 style='color: #F1F5F9;'>📚 Stored Knowledge Base Rules ({len(rule_base.rules)} Rules Loaded)</h3>",
            unsafe_allow_html=True,
        )

        for rule in rule_base.rules:
            with st.expander(f"Rule [{rule.rule_id}] - {rule.name} ({rule.category})"):
                st.markdown(f"**Explanation:** {rule.explanation}")
                st.markdown(f"**Evidence Level:** `{rule.evidence_level}`")
                st.markdown("**IF Conditions:**")
                st.json(rule.conditions)
                st.markdown("**THEN Conclusions:**")
                st.json(rule.conclusions)

    # --- TAB 4: WORKING MEMORY FACT BASE ---
    with tab_facts:
        st.markdown("<h3 style='color: #F1F5F9;'>📋 Current Working Memory Fact Base</h3>", unsafe_allow_html=True)
        st.json(fact_base.to_dict())
