import streamlit as st
import pandas as pd

def scenario():
    scenario_data = st.session_state['scenario_data']
    
    st.title(f"🏭 {scenario_data['title']}")
    st.markdown("### 🏢 Business Context")
    st.write(f"**Company:** {scenario_data['company_descr']}")
    st.write("")
    
    # Create table for details
    details_data = []
    for key, value in scenario_data['details'].items():
        details_data.append({
            "Company Attribute": key.capitalize().replace("_", " "),
            "Information": str(value)
        })
    
    # company attributes
    details_df = pd.DataFrame(details_data)
    st.table(details_df.set_index("Company Attribute"))
    
    # various details about the company
    st.markdown("### 💻 Criticality Details")
    st.markdown(f"""
    The SAP ERP system is critical because it:
    {''.join(f'\n * {detail}' for detail in scenario_data['criticality_details'])}
    """)

    st.markdown("### ⚠️ Technical Vulnerabilities")
    st.error(f"""
    {''.join(f'\n * **{vuln["name"]}:** {vuln["description"]}' for vuln in scenario_data['technical_vulnerabilities'])}
    """)

    st.markdown("### ⚠️ Organizational Vulnerabilities")
    st.error(f"""
    {''.join(f'\n * **{vuln["name"]}:** {vuln["description"]}' for vuln in scenario_data['organizational_vulnerabilities'])}
    """)

    st.markdown("### 🛡️ Existing Security Controls")
    st.info(f"""
    {''.join(f'\n * **{ctrl["name"]}:** {ctrl["description"]}' for ctrl in scenario_data['existing_controls'])}
    """)
    
    # threat profile
    st.markdown("### 🏴‍☠️ Threat Profile")
    st.warning(f"""
    **Actor:** {scenario_data['threat_actor']} \\
    **Event:** {scenario_data['threat_event']}
    
    {''.join(f'\n * **{profile["name"]}:** {profile["description"]}' for profile in scenario_data['threat_profile'])}
    """)

    # losses
    st.markdown("### 💥 Potential Impact Assessment")
    impact = scenario_data.get('impact_assessment', {})
    if impact:
        st.markdown(f"""
        **Productivity Loss:** {impact.get('productivity_loss', 'N/A')}
        
        **Response Costs:** {impact.get('response_costs', 'N/A')}
        
        **Recovery Costs:** {impact.get('recovery_costs', 'N/A')}
        
        **Competitive Impact:** {impact.get('competitive_impact', 'N/A')}
        
        **Regulatory Fines:** {impact.get('regulatory_fines', 'N/A')}
        
        **Reputational Damage:** {impact.get('reputational_damage', 'N/A')}
        """)

    # first user input: set parameters
    st.markdown("### ⚙️ Parameters")

    # Callbacks to persist widget values when user changes them
    def save_freq_attempts():
        st.session_state["freq_attempts_stored"] = st.session_state["freq_attempts_widget"]
    
    def save_click_rate():
        st.session_state["click_rate_stored"] = st.session_state["click_rate_widget"]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Frequency of Attempts (NIST) or Contact Frequency (OpenFAIR)")
        st.write("How often will they try?")
        freq_attempts = st.number_input(
            "Estimated Attempts per Year",
            key="freq_attempts_widget",
            min_value=0,
            on_change=save_freq_attempts
        )
        
    with col2:
        st.markdown("#### Rate of Success (NIST) or Probability of Action (OpenFAIR)")
        st.write("If they try, will they succeed?")
        click_rate = st.slider(
            "Employee Click Rate (%)",
            0, 100,
            key="click_rate_widget",
            on_change=save_click_rate
        )
        