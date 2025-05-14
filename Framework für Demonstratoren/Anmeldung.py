import streamlit as st

# Custom Style für Hintergrund und Eingabefelder
page_bg_color = """
<style>
body {
    background-color: #338022;
}
div.stTextInput > label, div.stPasswordInput > label {
    color: white;
    font-weight: bold;
}
div.stButton > button {
    background-color: #c7dfc3;
    color: black;
    font-weight: bold;
    border: 1px solid #666;
    border-radius: 6px;
}
</style>
"""
st.markdown(page_bg_color, unsafe_allow_html=True)

st.title("")

st.markdown("## Registrierung")

# Eingabefelder
first_name = st.text_input("First name")
last_name = st.text_input("Last name")
email = st.text_input("E-Mail")
password = st.text_input("Password", type="password")
confirm_password = st.text_input("Confirm Password", type="password")

# Button
if st.button("Create"):
    if not all([first_name, last_name, email, password, confirm_password]):
        st.error("Bitte alle Felder ausfüllen.")
    elif password != confirm_password:
        st.error("Passwörter stimmen nicht überein.")
    else:
        st.success(f"Benutzer {first_name} {last_name} wurde erfolgreich registriert!")
        # TODO: Speichern in Datenbank oder Weiterleitung
