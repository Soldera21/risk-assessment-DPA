import plotly.graph_objects as go

def create_risk_matrix(likelihood, impact):
    """Creates a simple heatmap for NIST Risk Level"""
    matrix = {
        'Very High':    {'Very Low': 'Very Low', 'Low': 'Low', 'Moderate': 'Moderate', 'High': 'High', 'Very High': 'Very High'},
        'High':         {'Very Low': 'Very Low', 'Low': 'Low', 'Moderate': 'Moderate', 'High': 'High', 'Very High': 'Very High'},
        'Moderate':     {'Very Low': 'Very Low', 'Low': 'Low', 'Moderate': 'Moderate', 'High': 'Moderate', 'Very High': 'High'},
        'Low':          {'Very Low': 'Very Low', 'Low': 'Low', 'Moderate': 'Low', 'High': 'Low', 'Very High': 'Moderate'},
        'Very Low':     {'Very Low': 'Very Low', 'Low': 'Very Low', 'Moderate': 'Very Low', 'High': 'Low', 'Very High': 'Low'}
    }
    return matrix.get(likelihood, {}).get(impact, "Unknown")

def calculate_likelihood(initiation, success):
    """Determines Overall Likelihood from Initiation and Success"""
    matrix = {
        'Very High':    {'Very Low': 'Low', 'Low': 'Moderate', 'Moderate': 'High', 'High': 'Very High', 'Very High': 'Very High'},
        'High':         {'Very Low': 'Low', 'Low': 'Moderate', 'Moderate': 'Moderate', 'High': 'High', 'Very High': 'Very High'},
        'Moderate':     {'Very Low': 'Low', 'Low': 'Low', 'Moderate': 'Moderate', 'High': 'Moderate', 'Very High': 'High'},
        'Low':          {'Very Low': 'Very Low', 'Low': 'Low', 'Moderate': 'Low', 'High': 'Moderate', 'Very High': 'Moderate'},
        'Very Low':     {'Very Low': 'Very Low', 'Low': 'Very Low', 'Moderate': 'Low', 'High': 'Low', 'Very High': 'Low'},
    }
    return matrix.get(initiation, {}).get(success, "Very Low")

def plot_risk_matrix(likelihood_val, impact_val):
    """Visualizes the NIST Risk Matrix"""
    x = ['Very Low', 'Low', 'Moderate', 'High', 'Very High']
    y = ['Very Low', 'Low', 'Moderate', 'High', 'Very High']
    z = [
        [0, 0, 0, 1, 1],
        [0, 1, 1, 1, 2],
        [0, 1, 2, 2, 3],
        [0, 1, 2, 3, 4],
        [0, 1, 2, 3, 4]
    ]
    
    fig = go.Figure(data=go.Heatmap(
        z=z, x=x, y=y,
        colorscale=[[0, 'green'], [0.5, 'yellow'], [1, 'red']],
        showscale=False
    ))
    
    # Map string values to indices for the marker
    map_val = {'Very Low': 0, 'Low': 1, 'Moderate': 2, 'High': 3, 'Very High': 4}
    l_idx = map_val.get(likelihood_val, -1)
    i_idx = map_val.get(impact_val, -1)
    
    if l_idx != -1 and i_idx != -1:
        fig.add_trace(go.Scatter(
            x=[impact_val], y=[likelihood_val],
            mode='markers',
            marker=dict(color='black', size=20, symbol='x'),
            name='Current Assessment'
        ))

    fig.update_layout(
        title="NIST Risk Matrix",
        xaxis_title="Impact",
        yaxis_title="Likelihood",
        width=500, height=400
    )
    return fig