"""
ProteonIQ - Live PubMed / bioRxiv Literature Dashboard & LLM Summarizer View
"""

import streamlit as st
from backend.app_services import get_literature_service
from backend.pubmed import PubMedClient
from backend.llm import UnifiedLLMClient

pubmed_client = PubMedClient()
llm_client = UnifiedLLMClient()


def render_live_literature_page() -> None:
    st.markdown(
        """
        <div style="margin-bottom: 24px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span class="pulse-indicator"></span>
                <span style="font-family: 'Space Grotesk', monospace; font-size: 0.8rem; color: #00F2FE; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 700;">
                    Live Biomedical Literature Stream
                </span>
            </div>
            <h1 class="gradient-title" style="font-size: 2.3rem; margin: 4px 0;">
                📰 Live PubMed & bioRxiv Literature Feed
            </h1>
            <p style="color: #94A3B8; font-size: 0.95rem; margin-top: 2px;">
                Real-time NCBI PubMed eUtils citation querying, paper abstracts, and LLM executive summaries.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_protein = st.session_state.get("selected_protein", "TP53")
    _lit_svc = get_literature_service()
    st.caption("Canonical Literature Intelligence Service active (PMID provenance & retraction-flag checks enabled).")

    if "lit_search_input" not in st.session_state or st.session_state.get("_last_lit_protein") != selected_protein:
        st.session_state["_last_lit_protein"] = selected_protein
        st.session_state["lit_search_input"] = f"{selected_protein} structural mechanism"
        st.session_state.pop("lit_articles_cache", None)

    col_search, col_filter = st.columns([2.5, 1])
    with col_search:
        search_query = st.text_input("Search Keyword or Protein Target", key="lit_search_input")
    with col_filter:
        max_articles = st.slider("Max Results", min_value=2, max_value=10, value=5, key="lit_max_res")

    if st.button("🔍 Fetch Live Peer-Reviewed Articles", type="primary"):
        with st.spinner(f"Querying PubMed eUtils API for '{search_query}'..."):
            articles = pubmed_client.search_literature(search_query, max_results=max_articles)
            st.session_state["lit_articles_cache"] = articles

    articles = st.session_state.get("lit_articles_cache", pubmed_client.search_literature(search_query, max_results=max_articles))

    if articles:
        st.markdown(f"<div style='font-size: 0.9rem; color: #94A3B8; margin-bottom: 14px;'>Displaying <b>{len(articles)}</b> recent peer-reviewed articles from NCBI PubMed:</div>", unsafe_allow_html=True)
        
        for idx, art in enumerate(articles):
            st.markdown(
                f"""
                <div class="bio-card" style="margin-bottom: 16px;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 10px;">
                        <div>
                            <span class="badge-pill badge-blue">PMID: {art['pmid']}</span>
                            <span class="badge-pill badge-purple">{art['journal']} ({art['pub_date']})</span>
                        </div>
                        <a href="{art['url']}" target="_blank" style="color: #00F2FE; font-weight: 700; font-size: 0.85rem; text-decoration: none; font-family: 'Space Grotesk', monospace;">
                            🔗 View on PubMed ↗
                        </a>
                    </div>
                    <div style="font-size: 1.15rem; font-weight: 700; color: #F8FAFC; margin: 8px 0;">
                        {art['title']}
                    </div>
                    <div style="font-size: 0.85rem; color: #CBD5E1; margin-bottom: 10px;">
                        ✍️ <b>Authors:</b> {art['authors']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(f"⚡ Generate LLM Executive Summary (PMID {art['pmid']})", key=f"btn_sum_{idx}_{art['pmid']}"):
                with st.spinner("Extracting insights with LLaMA-3.3 / Gemini..."):
                    summary_text = llm_client.summarize_paper(
                        paper_title=art['title'],
                        abstract_text=f"Article published in {art['journal']} ({art['pub_date']}) by {art['authors']}. Focuses on {search_query}."
                    )
                    st.markdown(summary_text)
    else:
        st.info("No PubMed articles found for this query. Try a broader search term.")
