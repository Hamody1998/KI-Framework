import streamlit as st

def get_full_name():
    first = st.session_state.get("user_first_name", "")
    last = st.session_state.get("user_last_name", "")
    return f"{first} {last}".strip() 