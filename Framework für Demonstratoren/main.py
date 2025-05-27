import streamlit as st
from Registrierung import RegistrierungSeite
from Anmeldung import Anmeldung
from Benutzerverwaltung import AdminDashboard
from Datenbank import create_user_table, create_asset_table

create_user_table()
create_asset_table()


if "seite" not in st.session_state:
    st.session_state["seite"] = "anmeldung"


def zeige_anmeldung():
    st.session_state["seite"] = "anmeldung"
    st.rerun()

def zeige_registrierung():
    st.session_state["seite"] = "registrierung"
    st.rerun()


if "role" in st.session_state:
    if st.session_state["role"] == "admin":
        AdminDashboard().render()
        st.stop()
    else:
        st.title("👋 Willkommen im System")
        st.write(f"Du bist angemeldet als: **{st.session_state.get('email')}**")
        st.write(f"Rolle: **{st.session_state.get('role')}**")

        if st.button("Abmelden"):
            st.session_state.clear()
            st.rerun()
        st.stop()


if st.session_state["seite"] == "anmeldung":
    Anmeldung()
    st.markdown("---")
    if st.button("Noch kein Konto? Jetzt registrieren"):
        zeige_registrierung()

elif st.session_state["seite"] == "registrierung":
    RegistrierungSeite().render()
    st.markdown("---")
    if st.button("Zurück zur Anmeldung"):
        zeige_anmeldung()
