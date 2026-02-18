import streamlit as st
import utils.risk_matrix as risk_matrix
from utils.session_controls import init_persistent_control

def nist_analysis():
    scenario_data = st.session_state['scenario_data']

    init_rating_stored, init_rating_widget = init_persistent_control("init_rating", "Very Low")
    success_rating_stored, success_rating_widget = init_persistent_control("success_rating", "Very Low")
    h_oper_stored, h_oper_widget = init_persistent_control("h_oper", "Very Low")
    h_assets_stored, h_assets_widget = init_persistent_control("h_assets", "Very Low")
    h_indiv_stored, h_indiv_widget = init_persistent_control("h_indiv", "Very Low")
    h_orgs_stored, h_orgs_widget = init_persistent_control("h_orgs", "Very Low")
    h_nation_stored, h_nation_widget = init_persistent_control("h_nation", "Very Low")

    st.title("📊 Guided Analysis: NIST 800-30")

    # NIST reference tables 
    st.header("Inputs")
    st.markdown(f"""
    Following are listed some tables to help identify input information for the risk assessment. They are intended to be used to collect information in every Tier of the risk management (left column of the table) and at the same time use it for the assessment of threats at every Tier as well (right column of the table).
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""#### Threat Sources""")
        st.image("images/nist_threat_sources.png", caption="NIST SP 800-30 Rev1 - Threat Sources", width='stretch')
        st.markdown(f"""This table provides a view of where to look and which information to look for when identifying threat sources.""")
    with col2:
        st.markdown("""#### Threat Events""")
        st.image("images/nist_threat_events.png", caption="NIST SP 800-30 Rev1 - Threat Events", width='stretch')
        st.markdown(f"""This table provides a view of how to identify threat events initiated by threat sources.""")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""#### Vulnerabilities""")
        st.image("images/nist_vulnerabilities.png", caption="NIST SP 800-30 Rev1 - Vulnerabilities", width='stretch')
        st.markdown(f"""This table provides a view of how to identify the vulnerabilities and predisposing conditions that affect the likelihood of threat events.""")
    with col2:
        st.markdown("""#### Risk""")
        st.image("images/nist_risk_input.png", caption="NIST SP 800-30 Rev1 - Risk", width='stretch')
        st.markdown(f"""This table provides a description of potentially useful inputs to the risk determination task including considerations for uncertainty of determinations and the possibility to create a custom matrix for final risk determination.""")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""#### Likelihood""")
        st.image("images/nist_likelihood.png", caption="NIST SP 800-30 Rev1 - Likelihood", width='stretch')
        st.markdown(f"""This table provides help in estimation of likelihood levels of the threat event causing impact.""")
    with col2:
        st.markdown("""#### Impact""")
        st.image("images/nist_impact.png", caption="NIST SP 800-30 Rev1 - Impact", width='stretch')
        st.markdown(f"""This table provides help in estimation of impact levels of the threat event.""")
    
    # step 1: preparation for the risk assessment
    st.header("Step 1: Preparation")
    st.markdown("""
    To prepare for the risk assessment, we need to identify the following:
    * the purpose of the risk assessment in terms of the information that the assessment is intended to produce and the decisions the assessment is intended to support.
    * the scope of the risk assessment in terms of organizational applicability, time frame supported and architectural/technology considerations.
    * the specific assumptions and constraints under which the risk assessment is conducted.
    * the sources of descriptive, threat, vulnerability and impact information to be used in the risk assessment.
    * the risk model and analytic approach to be used in the risk assessment.
    """)

    # step 2: assessment
    st.header("Step 2: Conduct the Assessment")
    st.markdown("""
    After this first step we proceed identifying other key factors based on the threat scenario provided:
    * identify and characterize threat sources of concern, including capability, intent and targeting characteristics for adversarial threats and range of effects for non-adversarial threats.
    * identify potential threat events, relevance of the events, and the threat sources that could initiate the events.
    * identify vulnerabilities and predisposing conditions that affect the likelihood that threat events of concern result in adverse impacts.
    
    The result of this initial process is a pool of events with their associated vulnerabilities. From this point we can assess each event.
    
    Now we can proceed with the determination of likelihood, impact and risk level based on the information collected before. Please note that the NIST framework uses qualitative ratings for likelihood and impact so the final risk level will also be qualitative and based both on some strict criteria and personal judgement of the evaluator.
    """)
    
    # Step 2.1: Likelihood
    st.subheader("Step 2.1: Determine Likelihood")
    st.markdown("Assess the likelihood of a threat event occurring based on initiation and success probabilities.")
    
    col1, col2 = st.columns(2)
    with col1:
        # likelihood of initiation
        st.markdown("#### Likelihood of Initiation")
        st.write("How often will they try?")
        _ = st.text_input(
            "Estimated Attempts per Year",
            value=st.session_state["freq_attempts_stored"],
            disabled=True,
            help="Go to the Scenario page to modify this value."
        )
        # rating
        st.markdown("Based on the tables below and the **Likelihood of Initiation**, determine the overall likelihood. It depends also on the **Adversarial** or **Non-Adversarial** nature of the threat actor.")
        st.write("")
        initiation_rating = st.select_slider(
            "Rate the Likelihood of Initiation",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=init_rating_widget
        )
        st.session_state[init_rating_stored] = st.session_state[init_rating_widget]
        st.image("images/nist_like_adv.png", caption="Likelihood of Initiation - Adversarial", width='stretch')
        st.image("images/nist_like_nonadv.png", caption="Likelihood of Initiation - Non-Adversarial", width='stretch')
        
    with col2:
        # likelihood of success
        st.markdown("#### Likelihood of Success")
        st.write("If they try, will they succeed?")
        _ = st.text_input(
            "Click Rate (%)",
            value=st.session_state["click_rate_stored"],
            disabled=True,
            help="Go to the Scenario page to modify this value."
        )
        # rating
        st.markdown("Based on the table below and the **Likelihood of Success**, determine the overall success rate in qualitative terms.")
        st.write("")
        success_rating = st.select_slider(
            "Rate the Likelihood of Success",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=success_rating_widget
        )
        st.session_state[success_rating_stored] = st.session_state[success_rating_widget]
        st.image("images/nist_like_conversion.png", caption="Likelihood of Success", width='stretch')
    
    # Calculate Overall Likelihood
    overall_likelihood = risk_matrix.calculate_likelihood(initiation_rating, success_rating)
    st.info(f"➡️ Based on **Initiation ({initiation_rating})** and **Success ({success_rating})**, the Overall Likelihood is: **{overall_likelihood}**")

    # Step 2.2: Impact
    st.subheader("Step 2.2: Determine Impact")
    st.markdown("""
    Assess the impact to organizational operations, organizational assets, individuals, other organizations and the Nation about occurrence of a threat event.
    Based on the table below, select the appropriate impact rating for each category. Here we have simplified the process by focusing on five main categories from Table H-2 of NIST SP 800-30 Rev1 but more can be determined based on the scenario and used in the final evaluation.
    """)
    
    a1, a2, a3 = st.columns(3)
    with a1:
        # harm to operation
        st.markdown("**Harm to Operations**")
        h_oper = st.select_slider(
            "Impact Rating (Op)",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=h_oper_widget
        )
        st.session_state[h_oper_stored] = st.session_state[h_oper_widget]
    with a2:
        # harm to assets
        st.markdown("**Harm to Assets**")
        h_assets = st.select_slider(
            "Impact Rating (Asst)",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=h_assets_widget
        )
        st.session_state[h_assets_stored] = st.session_state[h_assets_widget]
    with a3:
        # harm to individuals
        st.markdown("**Harm to Individuals**")
        h_indiv = st.select_slider(
            "Impact Rating (Ind)",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=h_indiv_widget
        )
        st.session_state[h_indiv_stored] = st.session_state[h_indiv_widget]
    
    b1, b2 = st.columns(2)
    with b1:
        # harm to other organizations
        st.markdown("**Harm to Other Organizations**")
        h_orgs = st.select_slider(
            "Impact Rating (Org)",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=h_orgs_widget
        )
        st.session_state[h_orgs_stored] = st.session_state[h_orgs_widget]
    with b2:
        # harm to the nation
        st.markdown("**Harm to the Nation**")
        h_nation = st.select_slider(
            "Impact Rating (Nat)",
            options=["Very Low", "Low", "Moderate", "High", "Very High"],
            key=h_nation_widget
        )
        st.session_state[h_nation_stored] = st.session_state[h_nation_widget]
    
    _, col2, _ = st.columns([1, 3, 1])
    with col2:
        # criteria for impact rating
        st.image("images/nist_impact_levels.png", caption="Impact Rating Criteria", width='stretch')
        
    # overall impact calculation
    impact_levels = {"Very Low": 1, "Low": 2, "Moderate": 3, "High": 4, "Very High": 5}
    max_impact_val = max(impact_levels[h_oper], impact_levels[h_assets], impact_levels[h_indiv], impact_levels[h_orgs], impact_levels[h_nation])
    overall_impact = [k for k, v in impact_levels.items() if v == max_impact_val][0]
    
    st.info(f"➡️ Overall Impact: **{overall_impact}**")
    
    # Step 2.3: Risk Determination
    st.subheader("Step 2.3: Risk Determination")
    
    risk_level = risk_matrix.create_risk_matrix(overall_likelihood, overall_impact)
    
    c_res1, c_res2 = st.columns([1, 2])
    with c_res1:
        st.metric(label="FINAL RISK LEVEL", value=risk_level, delta_color="inverse")
    with c_res2:
        st.plotly_chart(risk_matrix.plot_risk_matrix(overall_likelihood, overall_impact), width='stretch')

    st.session_state['nist_risk_assessment'] = {
        'Likelihood': overall_likelihood,
        'Impact': overall_impact,
        'Risk Level': risk_level
    }
    
    # Step 3: Communicating Risk
    st.header("Step 3: Communicating Risk")

    st.markdown("""
    In this step we want to ensure that the decision makers across the organization have the appropriate risk information to support risk decisions. This includes:
    * Communicate risk assessment results to organizational decision makers to support risk responses.
    * Share risk-related information produced during the risk assessment with appropriate organizational personnel.
    """)

    # Step 3 quiz
    st.markdown("#### 💭 Quiz")
    s3_quiz_stored, s3_quiz_widget = init_persistent_control("s3_quiz", "Select an option")
    s3_answer = st.radio(
        "Who should be the PRIMARY audience for a risk assessment report?",
        options=[
            "Select an option",
            "Only the IT security team",
            "All employees in the organization",
            "Decision makers who can authorize risk responses",
            "External auditors only"
        ],
        key=s3_quiz_widget
    )
    st.session_state[s3_quiz_stored] = st.session_state[s3_quiz_widget]
    
    if s3_answer == "Decision makers who can authorize risk responses":
        st.success("Correct! Risk assessment results must reach decision makers who have the authority to implement risk responses and allocate resources.")
    elif s3_answer == "Select an option":
        st.info("Select an option to see the feedback.")
    elif s3_answer:
        st.warning("Consider who needs this information to make decisions about risk mitigation strategies and resource allocation.")

    # Step 4: Maintaining Risk
    st.header("Step 4: Maintaining Risk")

    st.markdown("""
    The result of the risk assessment is then used in the wider risk management process. After the assessment is completed, it is important to keep the risk information up to date through continuous monitoring and periodic reassessments. The key activities of this step include:
    * Conduct ongoing monitoring of the risk factors that contribute to changes in risk to organizational operations and assets, individuals, other organizations and the Nation.
    * Update existing risk assessment using the results from ongoing monitoring of risk factors.
    """)

    # Step 4 quiz
    st.markdown("#### 💭 Quiz")
    s4_quiz_stored, s4_quiz_widget = init_persistent_control("s4_quiz", "Select an option")
    s4_answer = st.radio(
        "What is the MAIN reason for continuously monitoring and updating risk assessments?",
        options=[
            "Select an option",
            "To comply with regulatory requirements",
            "To keep the security team busy",
            "To create more documentation",
            "Because threat landscape and organizational context change over time"
        ],
        key=s4_quiz_widget
    )
    st.session_state[s4_quiz_stored] = st.session_state[s4_quiz_widget]
    
    if s4_answer == "Because threat landscape and organizational context change over time":
        st.success("Correct! Risk factors are dynamic (new threats emerge, vulnerabilities change, and organizational priorities shift). Continuous monitoring ensures risk information remains accurate and relevant.")
    elif s4_answer == "Select an option":
        st.info("Select an option to see the feedback.")
    elif s4_answer:
        st.warning("Think about why yesterday's risk assessment might not be accurate today. What changes in your environment or in the threat landscape?")

