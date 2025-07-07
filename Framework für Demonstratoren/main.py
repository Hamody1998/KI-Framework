import streamlit as st
from Anmeldung import AnmeldeSeite
from Benutzerverwaltung import AdminDashboard
from Datenbank import create_user_table, create_asset_table, create_example_users

from KI_Expert import KIExpertInterface     
from Benutzeroberfläche import Benutzerverwaltung

# Globale Style-Regeln in HTW-Grün
st.markdown("""
<style>
.stApp {
    background-color: #e8f5e9;
}
/* Überschriften */
h1, h2, h3, h4, h5, h6 {
    color: #338022;
}
/* Standard-Buttons anpassen */
.stButton > button {
    background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
    color: white !important;
    font-weight: bold !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 10px 25px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 8px rgba(0,0,0,0.15) !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #40916c, #1b4332) !important;
    transform: translateY(-2px) !important;
}
.stButton > button:active {
    transform: translateY(0) !important;
}
/* Eingabefelder */
input, textarea {
    border-radius: 8px !important;
    border: 1px solid #ccc !important;
    padding: 8px 10px !important;
}
/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #338022 !important;
}
section[data-testid="stSidebar"] * {
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

create_user_table()
create_asset_table()
create_example_users()

if "Page" not in st.session_state:
    st.session_state["Page"] = "Login"

def zeige_anmeldung():
    st.session_state["Page"] = "Login"
    st.rerun()

if "role" not in st.session_state:
    st.session_state["Page"] = "Login"
    AnmeldeSeite().render_login()
    st.markdown("---")
    st.stop()

rolle = st.session_state["role"]
if rolle == "admin":
    AdminDashboard().render()
    st.stop()
elif rolle == "expert":
    KIExpertInterface(
        user_id=st.session_state["user_id"],
        user_first_name=st.session_state["user_first_name"],
        user_last_name=st.session_state["user_last_name"]
    )
    st.stop()
elif rolle == "user":
    st.session_state["Page"] = "Dashboard"
    Benutzerverwaltung()
    st.stop()

if st.session_state["Page"] == "Dashboard":
    # Nur anzeigen, wenn keine Rolle gesetzt ist (z.B. nach Reload ohne Login)
    if "role" not in st.session_state:
        st.session_state["Page"] = "Login"
        st.rerun()
    else:
        Benutzerverwaltung()
        st.stop()