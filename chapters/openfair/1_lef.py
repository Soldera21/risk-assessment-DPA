import streamlit as st
from utils.session_controls import init_persistent_control

def calculate_lef(scenario_data):
    st.header("1. Loss Event Frequency (LEF)")
    st.markdown("The Loss Event Frequency is computed as:")
    st.latex(r"LEF = TEF \times Vulnerability")

    lef_threat_capability_pct_stored, lef_threat_capability_pct_widget = init_persistent_control("lef_threat_capability_pct", 0.0)
    lef_control_strength_pct_stored, lef_control_strength_pct_widget = init_persistent_control("lef_control_strength_pct", 0.0)
    
    # Threat Event Frequency (TEF)
    st.subheader("a. Threat Event Frequency (TEF)")
    st.markdown("The TEF represents the frequency of successful threat events per year. The required data are:")
    st.markdown("- **Contact Frequency (CF)**: Number of phishing emails received per year\n"
                "- **Probability of Action (PoA)**: Likelihood that a phishing attempt results in successful initial compromise")
    st.markdown("The formula for TEF is:")
    st.latex(r"TEF = CF \times PoA")

    st.markdown("To compute the TEF, insert the values below:")
    
    col_tef1, col_tef2 = st.columns(2)
    with col_tef1:
        # Contact Frequency (CF)
        st.markdown("#### Contact Frequency")
        st.write("How often will they try?")
        _ = st.text_input(
            "Estimated Attempts per Year",
            value=st.session_state["freq_attempts_stored"], 
            disabled=True,
            help="Go to \"Scenario Description\" page to modify this value."
        )

    with col_tef2:
        # Probability of Action
        st.markdown("#### Probability of Action")
        st.write("Probability of successful initial compromise")
        _ = st.text_input(
            "PoA (%)",
            value=st.session_state["click_rate_stored"],
            disabled=True,
            help="Go to the \"Scenario Description\" page to modify this value."
        )
    
    tef = st.session_state["freq_attempts_stored"] * st.session_state["click_rate_stored"] / 100.0

    st.latex(f"TEF = CF \\times PoA = {st.session_state['freq_attempts_stored']} \\times {st.session_state['click_rate_stored'] / 100.0:.2f} = {tef:.2f}")
    st.markdown(f"This means the company is expected to be targeted about {round(tef)} times per year.")
    
    # Vulnerability
    st.subheader("b. Vulnerability")
    st.markdown("The Vulnerability represents the likelihood that a threat event will result in a loss event. The required data are:")
    st.markdown("- **Threat Capability (TCap)**: Skill level of RaaS operators\n"
                "- **Resistance Strength (RS)**: Effectiveness of defenses")
    st.markdown("The formula for Vulnerability is:")
    st.latex(r"Vulnerability = TCap \times (1 - RS)")

    st.markdown("To compute the Vulnerability, insert the values below:")

    col_vuln1, col_vuln2 = st.columns(2)
    with col_vuln1:
        # Threat Capability
        st.slider(
            "Threat Capability (TCap %)",
            0,
            100,
            help="High for RaaS groups",
            key=lef_threat_capability_pct_widget,
        )
        st.session_state[lef_threat_capability_pct_stored] = st.session_state[lef_threat_capability_pct_widget]
        threat_capability = st.session_state[lef_threat_capability_pct_stored] / 100.0
    with col_vuln2:
        st.slider(
            # Resistance Strength
            "Resistance Strength (RS %)",
            0,
            100,
            help="Effectiveness of defenses",
            key=lef_control_strength_pct_widget,
        )
        st.session_state[lef_control_strength_pct_stored] = st.session_state[lef_control_strength_pct_widget]
        control_strength = st.session_state[lef_control_strength_pct_stored] / 100.0
    
    vulnerability = threat_capability * (1 - control_strength)

    st.latex(r"Vulnerability = TCap \times (1 - RS) = "
             f"{threat_capability:.2f} \\times (1 - {control_strength:.2f}) = {vulnerability:.4f}")
    st.markdown(f"This means that out of all attempted attacks, approximately {vulnerability*100:.2f}% are expected to succeed.")
    
    # Loss Event Frequency (LEF)
    st.subheader("c. Loss Event Frequency (LEF)")
    st.markdown("After having computed TEF and Vulnerability, we are now able to calculate LEF:")
    
    lef = tef * vulnerability
    st.latex(r"LEF = TEF \times Vulnerability = "
             f"{tef:.2f} \\times {vulnerability:.4f} = {lef:.2f} \\text{{ events/year}}")

    st.markdown(f"The company is expected to experience about {lef:.2f} successful ransomware attacks per year.")

    days_between_attacks = 365 / lef if lef > 0 else float('inf')
    if lef > 0:
        st.markdown(f"This means the company sees 1 ransomware attack every ~{days_between_attacks:.0f} days.")
    else:
        st.markdown("This means the company is not expected to experience any successful ransomware attacks.")
    
    st.subheader("d. Assessing LEF Acceptability")
    st.markdown("To assess if this LEF is acceptable:\n"
                "1. Loss Magnitude should be computed (next section);\n"
                "2. ALE and organizational risk appetite should be compared;\n"
                "3. Cost and benefit of control improvements should be evaluated.\n"
                "---")
    
    return tef, vulnerability, lef
