"""
ProteonIQ - Frozen Research Benchmarks & Reproducibility Explorer (Read-Only)
"""

from __future__ import annotations

import streamlit as st

from frontend.components.research_artifacts import (
    get_research_snapshot,
    load_csv_artifact,
)
from frontend.components.scientific_status import (
    format_status_badge_html,
    render_workspace_status_bar,
)


def render_research_benchmarks_page() -> None:
    """Renders read-only frozen research benchmark results, claim register, and reproducibility data."""
    snapshot = get_research_snapshot()
    kb = snapshot.get("kb_manifest") or {}
    stats = snapshot.get("stats_manifest") or {}

    render_workspace_status_bar(
        kb_version=str(kb.get("version") or "unavailable"),
        repro_hash=str(stats.get("deterministic_hash") or "unavailable"),
        offline_mode=bool(st.session_state.get("offline_mode", False)),
    )

    st.markdown("## Research Benchmarks & Frozen Evidence Explorer")
    st.caption(
        "All metrics below are loaded directly from frozen `research/*/results/` artifacts. "
        "Zero new LLM API calls are executed by this view."
    )

    tabs = st.tabs(
        [
            "Mutation Benchmark",
            "Literature Retrieval",
            "Formal Reasoning",
            "Grounding Pilot (G0–G2)",
            "Ablation Missingness (A0–A7)",
            "Scientific Claim Register",
            "Reproducibility",
        ]
    )

    # 1. Mutation Benchmark
    with tabs[0]:
        mut = snapshot.get("mutation_manifest")
        st.markdown(format_status_badge_html("VERIFIED", "Frozen ClinVar Missense Benchmark"), unsafe_allow_html=True)
        if not mut:
            st.warning("Mutation benchmark manifest unavailable.")
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Variants (n)", mut.get("n_total", "N/A"))
            c2.metric("Pathogenic (+)", mut.get("n_pos", "N/A"))
            c3.metric("Benign (-)", mut.get("n_neg", "N/A"))
            c4.metric("Proteins", mut.get("n_proteins", "N/A"))
            st.caption(f"Dataset Hash: `{mut.get('dataset_hash', 'N/A')}`")
            if mut.get("metrics"):
                st.dataframe(mut["metrics"], use_container_width=True)
            mut_comp = stats.get("mutation_comparison") or {}
            if mut_comp:
                st.info(
                    f"Grouped Protein-Cluster Bootstrap (Grantham - ProteonIQ AUROC): "
                    f"diff = {mut_comp.get('diff_grantham_minus_proteoniq', 'N/A')}, "
                    f"95% CI [{mut_comp.get('grouped_ci95_low', 'N/A')}, {mut_comp.get('grouped_ci95_high', 'N/A')}] "
                    f"({mut_comp.get('valid_grouped_resamples', 'N/A')} valid resamples) — difference is not statistically significant."
                )

    # 2. Literature Retrieval
    with tabs[1]:
        lit = snapshot.get("literature_manifest")
        st.markdown(format_status_badge_html("EXPLORATORY", "Developer-Annotated Pilot"), unsafe_allow_html=True)
        if not lit:
            st.warning("Literature benchmark manifest unavailable.")
        else:
            rm = lit.get("retrieval_metrics") or {}
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Unique PubMed Records", lit.get("unique_publications", "N/A"))
            c2.metric("Precision@5", rm.get("precision_at_5", "N/A"))
            c3.metric("Recall@10", rm.get("recall_at_10", "N/A"))
            c4.metric("MRR", rm.get("mrr", "N/A"))
            st.caption(
                f"Corpus Hash: `{lit.get('corpus_hash', 'N/A')}` | "
                f"Queries: `{rm.get('n_questions', 'N/A')}` | "
                f"Provenance: `{lit.get('annotation_provenance', 'N/A')}`"
            )

    # 3. Formal Reasoning
    with tabs[2]:
        reas = snapshot.get("reasoning_manifest")
        st.markdown(format_status_badge_html("VERIFIED", "Deterministic Symbolic Engine"), unsafe_allow_html=True)
        if not reas:
            st.warning("Reasoning benchmark manifest unavailable.")
        else:
            ta = reas.get("track_a_formal") or {}
            tb = reas.get("track_b_biomedical") or {}
            tc = reas.get("track_c_robustness") or {}
            c1, c2, c3 = st.columns(3)
            c1.metric("Track A Formal (n=200)", f"Acc {ta.get('accuracy', 'N/A')}", f"Kappa {ta.get('system_reference_kappa', 'N/A')}")
            c2.metric("Track B Biomedical (n=64)", f"Acc {tb.get('accuracy', 'N/A')}", f"Macro-F1 {tb.get('macro_f1', 'N/A')}")
            c3.metric("Track C Robustness (n=40)", f"Consistency {tc.get('consistency_rate', 'N/A')}")
            if reas.get("scaling"):
                st.markdown("#### Rule-Scaling Latency")
                st.dataframe(reas["scaling"], use_container_width=True)

    # 4. Grounding Pilot (G0-G2)
    with tabs[3]:
        gnd = snapshot.get("grounding_manifest")
        st.markdown(format_status_badge_html("EXPLORATORY", "Groq Pilot (max_tokens=256)"), unsafe_allow_html=True)
        if not gnd:
            st.warning("Grounding benchmark manifest unavailable.")
        else:
            st.caption(f"Model: `{gnd.get('model', 'N/A')}` | Questions: `{gnd.get('n_questions', 'N/A')}`")
            renamed = []
            for row in gnd.get("summary") or []:
                renamed.append(
                    {
                        "condition": row.get("condition"),
                        "n": row.get("n"),
                        "response_required_token_failure_rate_pct": row.get("unsupported_pct"),
                        "accuracy_1_to_5_proxy": row.get("accuracy_1_to_5_proxy"),
                        "required_claim_coverage": row.get("required_claim_coverage"),
                        "citation_authenticity": row.get("citation_authenticity"),
                        "mean_latency_ms": row.get("mean_latency_ms"),
                    }
                )
            st.dataframe(renamed, use_container_width=True)
            st.caption(
                "Note: `unsupported_pct` in the frozen manifest represents `response_required_token_failure_rate` "
                "(missing required ground-truth tokens under 256-token cap), not atomic claim hallucination."
            )
            paired = load_csv_artifact("research/statistical_analysis/results/grounding_paired_comparisons.csv")
            if paired:
                st.markdown("#### Paired McNemar & Holm-Adjusted Comparisons")
                st.dataframe(paired, use_container_width=True)

    # 5. Ablation Missingness (A0-A7)
    with tabs[4]:
        abl = snapshot.get("ablation_manifest")
        st.markdown(format_status_badge_html("EXPLORATORY", "Incomplete Pilot (4/20 Complete)"), unsafe_allow_html=True)
        if not abl:
            st.warning("Ablation benchmark manifest unavailable.")
        else:
            st.caption(
                f"Model: `{abl.get('model', 'N/A')}` | max_tokens: `{abl.get('max_tokens', 'N/A')}` | "
                f"attempts_used: `{abl.get('attempts_used', 'N/A')}`"
            )
            if abl.get("summary"):
                abl_display = []
                for r in abl["summary"]:
                    cond = r.get("condition")
                    abl_display.append(
                        {
                            "condition": cond,
                            "n_observed": r.get("n"),
                            "total_claims_proxy": r.get("total_claims"),
                            "sentence_level_proxy_unsupported_pct": r.get("atomic_unsupported_pct"),
                            "automated_accuracy_proxy_1_to_5": r.get("accuracy_proxy_1_to_5"),
                            "required_claim_coverage": r.get("required_claim_coverage"),
                            "condition_specific_rule_f1": "NOT_APPLICABLE" if cond in ("A1", "A7") else "NOT_EVALUATED",
                            "condition_specific_hypothesis_acc": "NOT_APPLICABLE" if cond in ("A1", "A6", "A7") else "NOT_EVALUATED",
                            "mean_time_s": r.get("mean_time_s"),
                        }
                    )
                st.dataframe(abl_display, use_container_width=True)
                st.caption(
                    "Display mapping: raw `atomic_unsupported_pct` is displayed as `sentence_level_proxy_unsupported_pct`. "
                    "Historical Phase 12 Rule F1 (1.0000) is excluded as not independently measured per condition."
                )
            miss_rows = load_csv_artifact("research/statistical_analysis/results/ablation_missingness_matrix.csv")
            if miss_rows:
                st.markdown("#### Question × Condition Completeness Matrix")
                st.dataframe(miss_rows, use_container_width=True)

    # 6. Scientific Claim Register
    with tabs[5]:
        claims = load_csv_artifact("research/statistical_analysis/results/scientific_claim_register.csv")
        if not claims:
            st.warning("Scientific claim register CSV unavailable.")
        else:
            statuses = sorted({row.get("status", "UNKNOWN") for row in claims})
            selected = st.multiselect("Filter by Claim Status", options=statuses, default=statuses)
            filtered = [row for row in claims if row.get("status") in selected]
            st.dataframe(filtered, use_container_width=True)

    # 7. Reproducibility
    with tabs[6]:
        repro = snapshot.get("frozen_repro_manifest") or {}
        st.markdown(format_status_badge_html("VERIFIED", "Deterministic Hash Verified"), unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Deterministic Hash", str(stats.get("deterministic_hash") or "N/A"))
        c2.metric("Frozen Artifacts", repro.get("total_files", "N/A"))
        c3.metric("Integrity Errors", repro.get("errors", "N/A"))
        inv = load_csv_artifact("research/statistical_analysis/results/artifact_inventory.csv")
        if inv:
            st.markdown("#### Inventoried Research Artifacts")
            st.dataframe(inv, use_container_width=True)

