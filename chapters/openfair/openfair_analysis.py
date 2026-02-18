import streamlit as st
import importlib

lef_module = importlib.import_module('chapters.openfair.1_lef')
loss_module = importlib.import_module('chapters.openfair.2_loss_magnitude')
ale_module = importlib.import_module('chapters.openfair.3_ale')

calculate_lef = lef_module.calculate_lef
calculate_loss_magnitude = loss_module.calculate_loss_magnitude
calculate_ale = ale_module.calculate_ale

def openfair_analysis():
    scenario_data = st.session_state['scenario_data']

    st.title("📊 Guided Analysis: OpenFAIR")
    st.markdown("The goal of the OpenFAIR method is to calculate the Annual Loss Expectancy (ALE), which combines the frequency of attacks with their financial impact. In general the OpenFAIR framework is quantitative, resulting in a financial estimate of risk exposure. However, the process of calculating the ALE involves several steps that require qualitative judgements and assumptions, which are documented in the sections below.")
    st.markdown("The ALE is computed as:")
    st.latex(r"ALE = LEF \times \text{Total Loss Magnitude}")

    # Index with links to sections
    st.markdown("### Sections:")
    st.markdown("- [1. Loss Event Frequency (LEF)](#1-loss-event-frequency-lef)\n"
                "- [2. Total Loss Magnitude](#2-loss-magnitude)\n"
                "- [3. Annual Loss Expectancy (ALE)](#3-annual-loss-expectancy-ale)")
    
    # Calculate LEF
    tef, vulnerability, lef = calculate_lef(scenario_data)
    
    # Calculate Loss Magnitude
    primary_loss, secondary_loss, total_loss_per_event, loss_data = calculate_loss_magnitude(scenario_data)
    
    # Calculate ALE
    ale = calculate_ale(scenario_data, lef, total_loss_per_event, loss_data)

    st.session_state['openfair_risk_assessment'] = {
        'TEF': tef,
        'Vulnerability': vulnerability,
        'LEF': lef,
        'Primary Loss': primary_loss,
        'Secondary Loss': secondary_loss,
        'Total Loss': total_loss_per_event,
        'ALE': ale
    }

