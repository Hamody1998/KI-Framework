import streamlit as st
from Registrierung import RegistrierungSeite
from Anmeldung import Anmeldung

# Seite initialisieren
if "seite" not in st.session_state:
    st.session_state.seite = "anmeldung"

# Navigation-Funktionen
def zeige_anmeldung():
    st.session_state.seite = "anmeldung"
    st.rerun()  

def zeige_registrierung():
    st.session_state.seite = "registrierung"
    st.rerun()

# Seitenanzeige
if st.session_state.seite == "anmeldung":
    anmeldung = Anmeldung()  
    st.markdown("---")
    if st.button("➡️ Noch kein Konto? Jetzt registrieren"):
        zeige_registrierung()

elif st.session_state.seite == "registrierung":
    st.subheader("📝 Registrierung")
    registrierung = RegistrierungSeite()
    registrierung.render()

    st.markdown("---")
    if st.button("⬅️ Zurück zur Anmeldung"):
        zeige_anmeldung()
