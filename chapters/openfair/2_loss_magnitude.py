import streamlit as st
import plotly.express as px
import pandas as pd
from utils.session_controls import init_persistent_control

def calculate_loss_magnitude(scenario_data):
    # Loss Magnitude (LM)
    st.header("2. Loss Magnitude (LM)")
    st.markdown("The Loss Magnitude represents the financial impact of a single successful ransomware attack.")
    st.latex(r"\text{Total Loss Magnitude} = \text{Primary Loss} + \text{Secondary Loss}")
    
    lm_prod_loss_stored, lm_prod_loss_widget = init_persistent_control("lm_prod_loss", 0)
    lm_response_cost_stored, lm_response_cost_widget = init_persistent_control("lm_response_cost", 0)
    lm_recovery_cost_stored, lm_recovery_cost_widget = init_persistent_control("lm_recovery_cost", 0)
    lm_competitive_cost_stored, lm_competitive_cost_widget = init_persistent_control("lm_competitive_cost", 0)
    lm_fines_stored, lm_fines_widget = init_persistent_control("lm_fines", 0)
    lm_reputation_stored, lm_reputation_widget = init_persistent_control("lm_reputation", 0)
    lm_insurance_stored, lm_insurance_widget = init_persistent_control("lm_insurance", 0)
    
    # Primary Loss
    st.subheader("a. Primary Loss")
    st.markdown("Primary losses are all the direct costs incurred from the ransomware attack. The required data are:\n"
                "- **Productivity Loss**: Downtime costs and lost revenue\n"
                "- **Incident Response Costs**: Forensics, consultants, remediation\n"
                "- **Recovery & Replacement**: System restoration and hardware replacement\n"
                "- **Competitive Loss**: Market share loss due to downtime\n"
                "The formula for Primary Loss is:\n")
    st.latex(r"\text{Primary Loss} = \text{Productivity} + \text{Response} + \text{Recovery} + \text{Competitive}")    
    st.markdown("To compute the Primary Loss, insert the values below:")
    
    c1, c2 = st.columns(2)
    with c1:
        # Productivity Loss
        st.number_input(
            "Productivity Loss (€)",
            help="Downtime costs",
            min_value=0,
            key=lm_prod_loss_widget,
        )
        st.session_state[lm_prod_loss_stored] = st.session_state[lm_prod_loss_widget]
        prod_loss = st.session_state[lm_prod_loss_stored]
        # Incident Response
        st.number_input(
            "Incident Response Costs (€)",
            min_value=0,
            key=lm_response_cost_widget,
        )
        st.session_state[lm_response_cost_stored] = st.session_state[lm_response_cost_widget]
        response_cost = st.session_state[lm_response_cost_stored]

    with c2:
        # Recovery and Replacement
        st.number_input(
            "Recovery & Replacement (€)",
            min_value=0,
            key=lm_recovery_cost_widget,
        )
        st.session_state[lm_recovery_cost_stored] = st.session_state[lm_recovery_cost_widget]
        recovery_cost = st.session_state[lm_recovery_cost_stored]
        # Competitive Loss
        st.number_input(
            "Competitive Loss (€)",
            min_value=0,
            key=lm_competitive_cost_widget,
        )
        st.session_state[lm_competitive_cost_stored] = st.session_state[lm_competitive_cost_widget]
        comp_cost = st.session_state[lm_competitive_cost_stored]
        
    primary_loss = prod_loss + response_cost + recovery_cost + comp_cost
    
    st.latex(r"\text{Primary Loss} = "
             f"{prod_loss:,.0f} + {response_cost:,.0f} + {recovery_cost:,.0f} + {comp_cost:,.0f} = "
             f"\\text{{€ {primary_loss:,.0f}}}")
    st.markdown(f"The total Primary Loss amounts to **€ {primary_loss:,.0f}**. If the company experiences a ransomware attack, this is the direct financial impact it would face.")
    
    # Secondary Loss
    st.subheader("b. Secondary Loss")
    st.markdown("Secondary losses are indirect costs that result from the attack. The required data are:\n"
                "- **Fines & Judgements**: Regulatory penalties and legal costs\n"
                "- **Reputational Damage**: Customer loss and brand damage")
    st.markdown("These losses can often be mitigated by the cyber insurance, if the company has coverage:\n"
                "- **Insurance Coverage**: Amount covered by cyber insurance")
    st.markdown("The formula for Secondary Loss (net of insurance) is:\n")
    st.latex(r"\text{Secondary}_{\text{net}} = \max\big\{0, \text{ Fines} + \text{Reputation} - \text{Insurance}\big\}")    
    st.markdown("To compute the Secondary Loss, insert the values below:")
    
    c3, c4 = st.columns(2)
    with c3:
        # Fines
        st.number_input(
            "Fines & Judgements (€)",
            min_value=0,
            key=lm_fines_widget,
        )
        st.session_state[lm_fines_stored] = st.session_state[lm_fines_widget]
        fines = st.session_state[lm_fines_stored]
        # Reputational Damage
        st.number_input(
            "Reputational Damage (€)",
            min_value=0,
            key=lm_reputation_widget,
        )
        st.session_state[lm_reputation_stored] = st.session_state[lm_reputation_widget]
        reputation = st.session_state[lm_reputation_stored]

    with c4:
        # Insurance
        st.number_input(
            "Insurance Coverage (€)",
            min_value=0,
            key=lm_insurance_widget,
        )
        st.session_state[lm_insurance_stored] = st.session_state[lm_insurance_widget]
        insurance_coverage = st.session_state[lm_insurance_stored]
        
    secondary_loss_gross = fines + reputation

    st.latex(r"\text{Secondary}_{\text{gross}} = "
            f"{fines:.0f} + {reputation:.0f}"
             r" = "
             f"\\text{{€ {secondary_loss_gross:.0f}}}")

    st.markdown(f"The gross Secondary Loss is **€{secondary_loss_gross}**.")

    # Apply the insurance
    secondary_loss_net = max(0, secondary_loss_gross - insurance_coverage)
    
    st.latex(r"\text{Secondary}_{\text{net}} = \max\big\{0, "
             f" "
             f"{fines:.0f} + {reputation:.0f} - {insurance_coverage:.0f}"
             r"\big\} = "
             f"\\text{{€ {secondary_loss_net:.0f}}}")
    st.markdown(f"After having removed the insurance coverage, the net Secondary Loss is **€ {secondary_loss_net:.0f}**.")
    
    # Total Loss Magnitude
    st.subheader("c. Total Loss Magnitude")
    st.markdown("After having computed Primary Loss and Secondary Loss, we are now able to calculate the Total Loss Magnitude:")
    
    total_loss_per_event = primary_loss + secondary_loss_net
    
    st.latex(r"\text{Total Loss Magnitude} = \text{Primary} + \text{Secondary}_{\text{net}} = "
             f"\\text{{€ {primary_loss:.0f}}} + \\text{{€ {secondary_loss_net:.0f}}} = "
             f"\\text{{€ {total_loss_per_event:.0f}}}")
    
    st.markdown(f"The company would face a total financial impact of **€ {total_loss_per_event:.0f}** per successful ransomware attack.")
    
    st.subheader("d. Total Loss Magnitude Breakdown")
    st.markdown("The chart below shows the gross composition of losses before insurance coverage:")
    
    # chart of Loss Composition
    loss_data = pd.DataFrame({
        'Category': ['Productivity', 'Response', 'Recovery', 'Competitive', 'Fines', 'Reputation'],
        'Amount': [prod_loss, response_cost, recovery_cost, comp_cost, fines, reputation],
        'Type': ['Primary', 'Primary', 'Primary', 'Primary', 'Secondary', 'Secondary']
    })
    
    # blues for Primary losses, oranges/reds for Secondary losses
    color_map = {
        'Productivity': '#1f77b4',
        'Response': '#5ba3d0',
        'Recovery': '#87ceeb',
        'Competitive': '#b0d8ed',
        'Fines': '#ff7f0e',
        'Reputation': '#ffbb78'
    }
    
    fig = px.bar(loss_data, x='Category', y='Amount', title="Loss Magnitude Breakdown (Gross)", 
                 color='Category', color_discrete_map=color_map)
    st.plotly_chart(fig, width='stretch')

    st.markdown("The Primary Loss components (Productivity, Response, Recovery, Competitive) are shown alongside the Secondary Loss components (Fines, Reputation) before accounting for insurance coverage.")
    st.markdown("This chart breaks down the financial impact of a single attack, comparing primary losses (direct operational costs in blue) with secondary losses (indirect consequences in orange). The highest bars highlight the most critical risks, helping you identify whether the greatest damage stems from production downtime or from legal fines and reputation loss.")
    
    st.markdown("---")
    
    return primary_loss, secondary_loss_net, total_loss_per_event, loss_data
