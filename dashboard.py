import streamlit as st
from utils.load_scenario import load_scenario
from utils.session_controls import init_persistent_control

# sections modules
from chapters.pages.scenario import scenario
from chapters.pages.nist_analysis import nist_analysis
from chapters.openfair.openfair_analysis import openfair_analysis
from chapters.pages.results import results

# Load Scenario Data
if 'scenario_data' not in st.session_state:
    st.session_state['scenario_data'] = load_scenario("scenario.json")

scenario_data = st.session_state['scenario_data']

freq_attempts_stored, freq_attempts_widget = init_persistent_control("freq_attempts", scenario_data['parameters']['freq_attempts'])
click_rate_stored, click_rate_widget = init_persistent_control("click_rate", scenario_data['parameters']['click_rate'])

# Page Configuration
st.set_page_config(
    page_title="Lab: Risk Assessment NIST vs OpenFAIR",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 4 pages (chapters)
chapters = {
    "Ex.0 - Scenario Description": scenario,
    "Ex.1 - NIST 800-30 Analysis": nist_analysis,
    "Ex.2 - OpenFAIR Analysis": openfair_analysis,
    "Ex.3 - Results Comparison": results
}

# --- Sidebar Navigation ---
st.sidebar.title("Navigation")

# Build numbered lists (1-based) for display
pages = [f"{i+1}. {chapter}" for i, chapter in enumerate(chapters.keys())]

# Single selection for a page
section = st.sidebar.radio("Pages:", pages, index=0)

# Show a short description for the selected page to help users
selected_name = section.split(". ", 1)[1]

# Render Selected Section
chapters[selected_name]()
