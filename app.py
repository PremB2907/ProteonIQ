"""
ProteonIQ - Main Streamlit Application Entrypoint
"From Protein Structure to Explainable Clinical Insights."
"""

import streamlit as st

# Page Configuration - MUST be first Streamlit command
st.set_page_config(
    page_title="ProteonIQ - Explainable Protein Intelligence",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

from frontend.theme import inject_custom_css
from frontend.components.sidebar import render_sidebar
from frontend.views.home import render_home_page
from frontend.views.research_benchmarks import render_research_benchmarks_page
from frontend.views.protein_analysis import render_protein_analysis_page
from frontend.views.mutation_simulator import render_mutation_simulator_page
from frontend.views.drug_docking import render_drug_docking_page
from frontend.views.voice_assistant import render_voice_assistant_page
from frontend.views.live_literature import render_live_literature_page
from frontend.views.disease_insights import render_disease_insights_page
from frontend.views.ai_reasoning import render_ai_reasoning_page
from frontend.views.graph_view import render_graph_page
from frontend.views.comparison import render_comparison_page
from frontend.views.llm_assistant import render_llm_assistant_page
from frontend.views.reports import render_reports_page
from frontend.views.settings import render_settings_page


def main() -> None:
    # 1. Inject Glassmorphic Dark CSS Theme
    inject_custom_css()

    # 2. Render Modern Sidebar Navigation
    current_page = render_sidebar()

    # 3. Page Router
    if current_page == "Home":
        render_home_page()
    elif current_page == "Research Benchmarks":
        render_research_benchmarks_page()
    elif current_page == "Protein Analysis":
        render_protein_analysis_page()
    elif current_page == "Mutation Simulator":
        render_mutation_simulator_page()
    elif current_page == "Drug Docking":
        render_drug_docking_page()
    elif current_page == "Voice Assistant":
        render_voice_assistant_page()
    elif current_page == "Live Literature":
        render_live_literature_page()
    elif current_page == "Disease Insights":
        render_disease_insights_page()
    elif current_page == "AI Reasoning":
        render_ai_reasoning_page()
    elif current_page == "Knowledge Graph":
        render_graph_page()
    elif current_page == "Protein Comparison":
        render_comparison_page()
    elif current_page == "LLM Assistant":
        render_llm_assistant_page()
    elif current_page == "Reports":
        render_reports_page()
    elif current_page == "Settings":
        render_settings_page()
    else:
        render_home_page()


if __name__ == "__main__":
    main()
