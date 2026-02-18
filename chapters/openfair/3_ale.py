import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from utils.session_controls import init_persistent_control

def calculate_ale(scenario_data, lef, total_loss_per_event, loss_data):
    # Annual Loss Expectancy
    st.header("3. Annual Loss Expectancy (ALE)")
    st.markdown("Finally, we have all the parameters to compute the Annual Loss Expectancy (ALE). Using the values computed above:")
    
    ale = lef * total_loss_per_event
    
    st.latex(r"ALE = LEF \times \text{Total Loss Magnitude} = "
             f"{lef:.2f} \\times \\text{{€ {total_loss_per_event:.0f}}} = "
             f"\\text{{€ {ale:.2f}}}")
    st.markdown(f"The company's expected annual loss from ransomware attacks is **€ {ale:,.2f}**.")

    # Monte Carlo Simulation 
    st.subheader("Monte Carlo Simulation")
    st.markdown("This section demonstrates how to configure, run and analyze a Monte Carlo simulation to model uncertainty in risk parameters.")

    # Configure simulation parameters
    st.markdown("**Step 1. Configure the simulation**")
    st.info("""
    * **Iterations**: The number of "what-if" scenarios generated. More iterations provide more stable results.
    * **Volatility (LEF & Loss)**: Represents uncertainty. A value of 0% means the results are exactly as calculated above; higher percentages simulate a more unpredictable environment.
    * **Seed**: A fixed number to ensure the random simulation produces the same results every time it is run.
    """)
    # LEF volatility: maybe it's 3 attacks per year, maybe it's 5
    # Loss Magnitude Volatility: maybe it's 100€ for an attack, maybe it's 150€

    iter_stored, iter_widget = init_persistent_control("ale_mc_iterations", 1000)
    lef_vol_stored, lef_vol_widget = init_persistent_control("ale_mc_lef_vol", 0.0)
    loss_vol_stored, loss_vol_widget = init_persistent_control("ale_mc_loss_vol", 0.0)
    seed_stored, seed_widget = init_persistent_control("ale_mc_seed", 42)

    col_cfg1, col_cfg2, col_cfg3, col_cfg4 = st.columns(4)
    with col_cfg1:
        st.slider(
            "Iterations",
            min_value=200,
            max_value=5000,
            step=100,
            key=iter_widget,
            help="Number of synthetic cases generated",
        )
        st.session_state[iter_stored] = int(st.session_state[iter_widget])

    with col_cfg2:
        st.slider(
            "LEF Volatility (%)",
            min_value=0.0,
            max_value=80.0,
            step=1.0,
            key=lef_vol_widget,
            help="Relative standard deviation of the frequency",
        )
        st.session_state[lef_vol_stored] = float(st.session_state[lef_vol_widget])

    with col_cfg3:
        st.slider(
            "Loss Magnitude Volatility (%)",
            min_value=0.0,
            max_value=80.0,
            step=1.0,
            key=loss_vol_widget,
            help="Relative standard deviation of the loss magnitude",
        )
        st.session_state[loss_vol_stored] = float(st.session_state[loss_vol_widget])

    with col_cfg4:
        st.number_input(
            "Seed",
            min_value=0,
            max_value=9999,
            step=1,
            key=seed_widget,
            help="Allows repeating the same trajectory",
        )
        st.session_state[seed_stored] = int(st.session_state[seed_widget])

    iterations = st.session_state[iter_stored]
    lef_volatility = st.session_state[lef_vol_stored] / 100.0
    loss_volatility = st.session_state[loss_vol_stored] / 100.0
    sim_seed = st.session_state[seed_stored]

    # Run
    st.markdown("**Step 2. Run the simulation (virtually)**")
    st.session_state.setdefault("ale_mc_results", None)
    st.session_state.setdefault("ale_mc_summary", None)

    if st.button("Run Monte Carlo", type="primary"):
        rng = np.random.default_rng(sim_seed)
        # for each iteration, randomly sample LEF from a normal distribution, centered at the LEF baseline
        lef_sigma = max(lef * lef_volatility, 1e-6)
        # the same for the loss
        loss_sigma = max(total_loss_per_event * loss_volatility, 1.0)

        # clips negative values to 0
        lef_samples = np.clip(rng.normal(loc=lef, scale=lef_sigma, size=iterations), 0, None)
        loss_samples = np.clip(rng.normal(loc=total_loss_per_event, scale=loss_sigma, size=iterations), 0, None)

        # compute ALE for each scenario
        ale_samples = lef_samples * loss_samples

        sim_df = pd.DataFrame(
            {
                "LEF": lef_samples,
                "Loss Magnitude": loss_samples,
                "ALE": ale_samples,
            }
        )
        summary = {
            "mean": float(sim_df["ALE"].mean()),
            "median": float(sim_df["ALE"].median()),
            "p95": float(sim_df["ALE"].quantile(0.95)),
        }

        st.session_state["ale_mc_results"] = sim_df
        st.session_state["ale_mc_summary"] = summary
        st.success(
            f"Simulation completed: {iterations} synthetic trajectories generated with seed {sim_seed}.",
            icon="✅",
        )

    # Analyze the results
    sim_df = st.session_state.get("ale_mc_results")
    summary = st.session_state.get("ale_mc_summary")

    if sim_df is not None and summary is not None:
        # plot ALE distribution
        # Peak = most likely outcome
        # Long tail = rare but catastrophic scenarios
        st.markdown("**Step 3. Analyze the distribution of ALE**")
        cols = st.columns(3)
        cols[0].metric("Mean", f"€ {summary['mean']:,.0f}")
        cols[1].metric("Median", f"€ {summary['median']:,.0f}")
        cols[2].metric("95th Percentile", f"€ {summary['p95']:,.0f}")

        st.subheader("ALE Distribution Histogram")
        st.markdown(
            "This histogram shows the spread of all simulated outcomes. The peak represents the most likely loss scenario, "
            "while the 'tail' on the right-hand side visualizes the risk of rare but catastrophic financial events."
        )

        hist = px.histogram(
            sim_df,
            x="ALE",
            nbins=30,
            title="Simulated Distribution of Annual Loss Expectancy",
            labels={"ALE": "€"},
        )
        hist.update_layout(bargap=0.05)
        st.plotly_chart(hist, width='stretch')

        # plot ALE exceedance curve
        st.subheader("Loss Exceedance Curve")
        st.markdown(
            "This curve displays the probability that losses will exceed specific financial thresholds. It is essential "
            "for determining if the company has enough capital or insurance coverage to survive extreme scenarios."
        )
        sorted_ale = np.sort(sim_df["ALE"].to_numpy())
        n_points = len(sorted_ale)
        exceedance_prob = 1.0 - (np.arange(n_points) + 1) / (n_points + 1) # Used for capital planning and insurance decisions
        lec = px.line(
            x=sorted_ale,
            y=exceedance_prob,
            labels={"x": "ALE (€)", "y": "P(ALE > x)"},
            title="Loss Exceedance Curve",
        )
        lec.update_layout(yaxis_tickformat=".0%")
        st.plotly_chart(lec, width='stretch')

        # plot ALE heatmap
        # Darker red = danger zones where both frequency and impact are high
        st.subheader("ALE Heatmap")
        st.markdown(
            "The heatmap identifies 'danger zones' by correlating attack frequency (LEF) with severity (Loss Magnitude). "
            "Darker red areas highlight which combinations of factors drive the highest overall financial risk."
        )
        heatmap = px.density_heatmap(
            sim_df,
            x="Loss Magnitude",
            y="LEF",
            z="ALE",
            histfunc="avg",
            nbinsx=20,
            nbinsy=15,
            color_continuous_scale="YlOrRd",
            labels={"Loss Magnitude": "Loss Magnitude (€)", "LEF": "Loss Event Frequency"},
        )
        
        # Add baseline point marker
        heatmap.add_trace(
            go.Scatter(
                x=[total_loss_per_event],
                y=[lef],
                mode="markers",
                marker=dict(
                    symbol="x",
                    size=15,
                    color="black",
                    line=dict(width=0.5, color="black")
                ),
                name="Baseline",
                showlegend=False
            )
        )
        
        heatmap.update_layout(
            title="Average ALE Across LEF/Loss Magnitude Cells",
            xaxis_title="Loss Magnitude (€)",
            yaxis_title="Loss Event Frequency (events/year)",
            margin=dict(l=40, r=20, t=60, b=40),
        )
        heatmap.update_coloraxes(colorbar_title="Mean ALE (€)")
        st.plotly_chart(heatmap, width='stretch')

    else:
        st.info("Press *Run Monte Carlo* to generate a synthetic distribution of ALE for analysis.")

    # what-if scenario explorer
    st.subheader("What-if Scenario Explorer")

    st.markdown(
        "Use this tool to simulate security investments. For example, implementing **EDR** might lower the LEF by 50%, "
        "while **testing backups** could lower the Loss Magnitude by 30%. Your goal is to move the bubble toward the **bottom-left**."
    )
    
    st.info("""
    **How to read this tool:**
    * **Scatter Plot (Left)**: Shows the 'Risk Position'. Moving left reduces impact; moving down reduces frequency.
    * **Bar Chart (Right)**: Shows the total 'Financial Weight' (ALE) of your decision.
    """)

    scenario_cols = st.columns(2)
    with scenario_cols[0]:
        lef_shift_pct = st.slider("LEF change (%)", -80.0, 200.0, 0.0, step=5.0, help="Lowering this simulates better detection/prevention.")
    with scenario_cols[1]:
        loss_shift_pct = st.slider("Loss magnitude change (%)", -80.0, 200.0, 0.0, step=5.0, help="Lowering this simulates better recovery/resilience.")

    scenario_lef = max(0.0, lef * (1 + lef_shift_pct / 100.0))
    scenario_loss = max(0.0, total_loss_per_event * (1 + loss_shift_pct / 100.0))
    scenario_ale = scenario_lef * scenario_loss

    metrics_cols = st.columns(3)
    lef_delta = None if lef == 0 else f"{(scenario_lef / lef - 1) * 100:.0f}% vs baseline"
    loss_delta = None if total_loss_per_event == 0 else f"{(scenario_loss / total_loss_per_event - 1) * 100:.0f}% vs baseline"
    ale_delta = None if ale == 0 else f"{(scenario_ale / ale - 1) * 100:.0f}% vs baseline"
    
    metrics_cols[0].metric("Scenario LEF", f"{scenario_lef:.2f}", lef_delta, delta_color="inverse")
    metrics_cols[1].metric("Scenario Loss Magnitude", f"€ {scenario_loss:,.0f}", loss_delta, delta_color="inverse")
    metrics_cols[2].metric("Scenario ALE", f"€ {scenario_ale:,.0f}", ale_delta, delta_color="inverse")

    scenario_points = pd.DataFrame({
        "Scenario": ["Baseline", "What-if"],
        "Loss Magnitude": [total_loss_per_event, scenario_loss],
        "LEF": [lef, scenario_lef],
        "ALE": [ale, scenario_ale]
    })

    viz_col1, viz_col2 = st.columns([2, 1])

    with viz_col1:
        # Calculate fixed ranges based on baseline and max possible slider movement
        max_x = total_loss_per_event * 3.1 
        max_y = lef * 3.1

        scenario_chart = px.scatter(
            scenario_points,
            x="Loss Magnitude",
            y="LEF",
            size="ALE",
            color="Scenario",
            color_discrete_map={"Baseline": "#1f77b4", "What-if": "#ff7f0e"},
            hover_data={"ALE": ":,.0f"},
            labels={"Loss Magnitude": "Impact (€)", "LEF": "Frequency (Events/Year)"},
            title="Risk Landscape: Frequency vs. Impact",
            range_x=[0, max_x],
            range_y=[0, max_y]
        )
        
        # Add the trajectory line
        scenario_chart.add_trace(
            go.Scatter(
                x=scenario_points["Loss Magnitude"],
                y=scenario_points["LEF"],
                mode="lines",
                line=dict(color="gray", width=1, dash="dot"),
                showlegend=False
            )
        )
        
        scenario_chart.update_layout(showlegend=True, height=450)
        st.plotly_chart(scenario_chart, width='stretch')

    with viz_col2:
        bar_chart = px.bar(
            scenario_points,
            x="Scenario",
            y="ALE",
            color="Scenario",
            color_discrete_map={"Baseline": "#1f77b4", "What-if": "#ff7f0e"},
            title="ALE Comparison",
            labels={"ALE": "Total Annual Risk (€)"}
        )
        bar_chart.update_layout(showlegend=False, height=450)
        st.plotly_chart(bar_chart, width='stretch')

    # final comparison with ALE
    if scenario_ale < ale:
        savings = ale - scenario_ale
        st.success(f"**Security Return Of Investment:** This scenario reduces your annual risk by **€ {savings:,.0f}**. This budget could be reallocated to fund the necessary security controls.")
    elif scenario_ale > ale:
        st.warning(f"**Risk Increase:** This scenario increases your annual risk by **€ {scenario_ale - ale:,.0f}**. This highlights the danger of relaxing current security controls.")

    return ale