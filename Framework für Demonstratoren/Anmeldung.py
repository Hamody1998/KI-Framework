import streamlit as st
from Datenbank import get_user_by_email

class AnmeldeSeite:
    def __init__(self):
        self.email = ""
        self.password = ""

    def render_login(self):
        st.markdown("""
            <style>
            /* Gesamtseiten-Hintergrund */
            .stApp {
                background-color: #e8f5e9;
            }
            /* Überschrift grün */
            h2 {
                color: #338022;
                text-align: center;
                margin-bottom: 1.5rem;
            }
            /* Buttons grün + Hover */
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
            /* Eingabefelder verbessern */
            .stTextInput > div > div > input {
                border-radius: 8px;
                border: 1px solid #ccc;
                padding: 8px 10px;
            }
            </style>
        """, unsafe_allow_html=True)

        st.markdown("<h2>Login</h2>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            self.email = st.text_input("E-Mail")
            self.password = st.text_input("Password", type="password")

            if st.button("Login"):
                self.handle_login()

    def handle_login(self):
        user = get_user_by_email(self.email)
        if user and user[4] == self.password:
            st.session_state["user_id"] = user[0]
            st.session_state["user_first_name"] = user[1]
            st.session_state["user_last_name"] = user[2]
            st.session_state["logged_in"] = True
            st.session_state["role"] = user[5]
            st.rerun()
        else:
            st.error("Invalid email or password")

# Alias für Rückwärtskompatibilität
Anmeldung = AnmeldeSeite
