import streamlit as st
import random
import numpy as np
import pandas as pd
import plotly.express as px
from utils import risk_matrix
from utils.session_controls import init_persistent_control

def results():
    # Fallback to 42M if not found in session_state (= if analysis is empty)
    scenario_data = st.session_state.get('scenario_data', {'turnover': 42000000})
    turnover = scenario_data.get('turnover', 42000000)

    st.title("⚖️ Results Comparison & Conclusions")
    
    st.markdown("""
    This page compares the results and key differences between the two risk assessment frameworks applied to the selected scenario.
    """)

    # Side-by-side results
    st.subheader("Side-by-side Results")
    col1, col2 = st.columns(2)
    
    nist_data = st.session_state.get('nist_risk_assessment', {})
    openfair_data = st.session_state.get('openfair_risk_assessment', {})
    mc_summary = st.session_state.get('ale_mc_summary') or {}

    with col1:
        # nist
        st.info("## **NIST 800-30**")
        if nist_data:
            st.metric(label="FINAL RISK LEVEL", value=nist_data['Risk Level'], delta_color="inverse")
            st.plotly_chart(risk_matrix.plot_risk_matrix(nist_data['Likelihood'], nist_data['Impact']), width='stretch')
            st.image("images/nist_risk.png", caption="Interpretation of NIST Risk Matrix", width='stretch')
            st.markdown("""
            #### Next Steps:
            - **Mitigate**: Apply security controls to reduce the risk.
            - **Accept**: Acknowledge the risk but take no action.
            - **Transfer**: Shift liability (e.g., cyber insurance).
            - **Avoid**: Discontinue the activity causing the risk.
            """)
        else:
            st.warning("NIST 800-30 assessment not found.")
    
    with col2:
        # openfair
        st.success("## **OpenFAIR**")
        if openfair_data:
            st.subheader("Financial Risk Summary")
            ale_val = openfair_data['ALE']
            ale_pct = (ale_val / turnover) * 100

            m_col1, m_col2 = st.columns(2)
            m_col1.metric("Annual Loss Expectancy (ALE)", f"€ {ale_val:,.0f}")
            m_col2.metric("% of Annual Turnover", f"{ale_pct:.2f}%")
            
            if 'ale_mc_results' in st.session_state and st.session_state['ale_mc_results'] is not None:
                sim_results = st.session_state['ale_mc_results']
                # Handle both DataFrame and numpy array formats
                if isinstance(sim_results, pd.DataFrame):
                    plot_data = sim_results['ALE'].values
                else:
                    sim_results = np.array(sim_results)
                    plot_data = sim_results[:, -1] if sim_results.ndim > 1 else sim_results
                
                df_sim = pd.DataFrame({"ALE": plot_data.flatten()})
                hist = px.histogram(df_sim, x="ALE", nbins=30, color_discrete_sequence=['#2ecc71'])
                hist.update_layout(xaxis_title="Loss Exposure (€)", yaxis_title="Frequency", height=250, margin=dict(l=0,r=0,t=0,b=0))
                st.plotly_chart(hist, width='stretch')
            
            st.markdown(f"""
            #### Financial Insights:
            * **Worst Case (95th):** € {mc_summary.get('p95', 0):,.0f}. This means that in 100 simulated years, only about five would exceed this amount.
            * **Probabilistic Reality:** The ALE is the average across every simulated year. Individual years will swing above and below this value, which is why the distribution matters.
            """)
        else:
            st.warning("OpenFAIR assessment not found.")

    # --- WIDGET: COHERENCE CHECK ---
    st.divider()
    st.subheader("🔍 Coherence Check")
    st.markdown("""
    In this section the alignment between the qualitative judgement from NIST and the quantitative exposure calculated in OpenFAIR is tested.
    """)
    if nist_data and openfair_data:
        nist_levels = {"Very Low": 0, "Low": 1, "Moderate": 2, "High": 3, "Very High": 4}
        nist_score = nist_levels.get(nist_data['Risk Level'], 0)
        
        if ale_pct < 0.1: ale_score = 0
        elif ale_pct < 1.0: ale_score = 1
        elif ale_pct < 3.0: ale_score = 2
        elif ale_pct < 7.0: ale_score = 3
        else: ale_score = 4

        diff = abs(nist_score - ale_score) # = Perception - Reality
        
        if abs(diff) == 0:
            st.success(f"**Perfect Alignment:** Your qualitative perception ({nist_data['Risk Level']}) matches the financial reality of {ale_pct:.2f}% of turnover. Great job in calibrating your risk intuition!")
        elif diff > 0:
            # Overestimation
            st.info(f"**Qualitative rating too high:** You rated this as '{nist_data['Risk Level']}', but the economic impact is relatively small ({ale_pct:.2f}% of turnover).")
            st.write("**How to improve:** Check if you over-estimated the *Frequency* (LEF) or if you are considering 'reputational' impacts that weren't fully quantified in the financial model.")
        else:
            # Underestimation
            st.warning(f"**⚠️ Qualitative rating too low:** You rated the risk as '{nist_data['Risk Level']}', but an ALE of €{ale_val:,.0f} represents a massive **{ale_pct:.2f}%** of company turnover.")
            st.write("**How to improve:** In qualitative matrices, we often 'feel' a risk is Moderate until we see the real cost of downtime and incident response. Re-evaluate your NIST *Impact* score to better reflect this business reality.")
        
    else:
        st.info("Complete both assessments to enable the Coherence Check.")

    # --- CRITICAL ANALYSIS QUESTIONS ---
    st.divider()
    st.subheader("Exercise: Critical Analysis")

    for idx, q in enumerate(scenario_data.get('questions', []), start=1):
        if q.get('type') == 'text':
            st.markdown(f"**{idx}. {q['title']}**")
            q_stored, q_widget = init_persistent_control(f"q{idx}", "")
            ans = st.text_area(q['description'], key=q_widget, height=100)
            st.session_state[q_stored] = st.session_state[q_widget]
        elif q.get('type') == 'options':
            st.markdown(f"**{idx}. {q['title']}**")
            st.write(q['description'])
            options = ["Select an answer"] + q.get('options', [])
            q_stored, q_widget = init_persistent_control(f"q{idx}", "Select an answer")
            # Ensure stored value is valid
            if st.session_state[q_stored] not in options:
                st.session_state[q_stored] = "Select an answer"
                st.session_state[q_widget] = "Select an answer"
            selected = st.radio("Choose an option:", options, key=q_widget)
            st.session_state[q_stored] = st.session_state[q_widget]
            if selected == "Select an answer":
                st.info("Pick an option.")
            elif selected == q.get('correct'):
                st.success(q.get('correct_text'))
            else:
                st.warning(q.get('wrong_text'))

    #  --- MULTIPLE CHOICE QUESTIONS ---
    st.subheader("Exercise: Match Each Statement")
    pairs = [
        ("Recognized by regulators", "NIST 800-30"),
        ("Uses qualitative risk matrices", "NIST 800-30"),
        ("Quantitative output in €", "OpenFAIR"),
        ("Supports cost/benefit analysis", "OpenFAIR"),
        ("Speaks the language of finance teams", "OpenFAIR"),
        ("Subjective and less precise output", "NIST 800-30"),
    ]
    if st.session_state.get('shuffled_pairs_size') != len(pairs):
        st.session_state.pop('shuffled_pairs', None)
        st.session_state['shuffled_pairs_size'] = len(pairs)
    if 'shuffled_pairs' not in st.session_state:
        st.session_state['shuffled_pairs'] = random.sample(pairs, len(pairs))
    
    for i in range(len(pairs)):
        init_persistent_control(f"match_{i}", "NIST 800-30")
    
    col_ex1, col_ex2 = st.columns(2)
    for i, (s, _) in enumerate(st.session_state['shuffled_pairs']):
        match_stored, match_widget = f"match_{i}_stored", f"match_{i}_widget"
        with col_ex1 if i % 2 == 0 else col_ex2:
            st.radio(f"{i+1}. {s}", ["NIST 800-30", "OpenFAIR"], key=match_widget)
            st.session_state[match_stored] = st.session_state[match_widget]

    if st.button("Show correct answers"):
        for i, (s, correct) in enumerate(st.session_state['shuffled_pairs']):
            st.write(f"{i+1}. {s} — **{correct}**")

    #  --- SUMMARY COMPARISON TABLE ---
    st.subheader("Summary Comparison Table")
    st.markdown("""
    Below is a quick reference comparing the two frameworks across key dimensions.
    Use this to understand when to apply each methodology in your risk management strategy.
    """)
    
    st.markdown("""
| Feature | NIST 800-30 | OpenFAIR |
| :--- | :--- | :--- |
| Approach | Qualitative/Semi-quantitative | Quantitative (probabilistic) |
| Main Output | Risk level (e.g. High, Medium, Low) | ALE (monetary distribution) |
| Focus | Qualitative decision, compliance | Cost/benefit analysis, ROI |
    """)


if __name__ == "__main__":
    results()