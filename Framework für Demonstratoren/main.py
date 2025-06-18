import streamlit as st
from Registrierung import RegistrierungSeite
from Anmeldung import Anmeldung
from Benutzerverwaltung import AdminDashboard
from Datenbank import create_user_table, create_asset_table, create_example_users

from KI_Expert import KIExpertInterface     
from Benutzeroberfläche import Benutzerverwaltung

create_user_table()
create_asset_table()
create_example_users()

if "seite" not in st.session_state:
    st.session_state["seite"] = "anmeldung"

def zeige_anmeldung():
    st.session_state["seite"] = "anmeldung"
    st.rerun()

def zeige_registrierung():
    st.session_state["seite"] = "registrierung"
    st.rerun()

if "role" in st.session_state:
    rolle = st.session_state["role"]

    if rolle == "admin":
        AdminDashboard().render()
        st.stop()
    elif rolle == "expert":
        KIExpertInterface()  
        st.stop()
    elif rolle == "user":
        Benutzerverwaltung()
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
