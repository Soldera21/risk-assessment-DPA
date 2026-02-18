import streamlit as st

def init_persistent_control(base_key, default):
    """Keep widget defaults even when the section is hidden."""
    stored_key = f"{base_key}_stored"
    widget_key = f"{base_key}_widget"
    st.session_state.setdefault(stored_key, default)
    st.session_state.setdefault(widget_key, st.session_state[stored_key])
    return stored_key, widget_key

