import streamlit as st

def run():
    st.set_page_config(page_title="Registrierung", layout="centered")

    st.title("Registrierung")

    # Eingabefelder
    first_name = st.text_input("Vorname")
    last_name = st.text_input("Nachname")
    email = st.text_input("E-Mail")
    password = st.text_input("Passwort", type="password")
    confirm_password = st.text_input("Passwort bestätigen", type="password")

    # Button
    if st.button("Konto erstellen"):
        if not all([first_name, last_name, email, password, confirm_password]):
            st.warning("⚠️ Bitte alle Felder ausfüllen.")
        elif password != confirm_password:
            st.error("❌ Die Passwörter stimmen nicht überein.")
        else:
            st.success(f"✅ Benutzer {first_name} wurde erfolgreich registriert!")

