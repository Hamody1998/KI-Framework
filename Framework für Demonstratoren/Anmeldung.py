import streamlit as st
from ldap_auth import authenticate_ldap_user
from Datenbank import get_user_by_email, add_user

class AnmeldeSeite:
    def __init__(self):
        self.username = ""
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
            self.username = st.text_input("HTW-User Name oder E-Mail")
            self.password = st.text_input("Password", type="password")

            if st.button("Login"):
                self.handle_login()

    def handle_login(self):
        # Zuerst in der Datenbank nach User suchen
        db_user = get_user_by_email(self.username)
        if db_user:
            # db_user: (id, first_name, last_name, email, password, role)
            if self.password == db_user[4]:
                st.session_state["user_id"] = db_user[0]
                st.session_state["user_first_name"] = db_user[1]
                st.session_state["user_last_name"] = db_user[2]
                st.session_state["email"] = db_user[3]
                st.session_state["role"] = db_user[5]
                st.session_state["logged_in"] = True
                st.success(f"Willkommen, {db_user[1]} {db_user[2]}!")
                st.rerun()
            else:
                st.error("Falsches Passwort für diesen Benutzer.")
            return
        # Wenn nicht in DB, dann LDAP
        user, error = authenticate_ldap_user(self.username, self.password)
        if user:
            st.session_state["user_id"] = user["username"]
            st.session_state["user_first_name"] = user["full_name"]
            st.session_state["user_last_name"] = ""
            st.session_state["logged_in"] = True
            st.session_state["email"] = user["email"]
            # Automatische Rollenzuweisung
            uname = user["username"].lower()
            if uname == "admin":
                role = "admin"
            elif uname.startswith("m") or uname.startswith("p"):
                role = "expert"
            elif uname.startswith("s"):
                role = "user"
            else:
                role = "user"  # Fallback
            st.session_state["role"] = role
            # Lege den User in der DB an, falls noch nicht vorhanden
            if not get_user_by_email(user["email"]):
                add_user(user["full_name"], "", user["email"], self.password, role)
            st.success(f"Willkommen, {user['full_name']}!")
            st.rerun()
        else:
            st.error(error)

# Alias für Rückwärtskompatibilität
Anmeldung = AnmeldeSeite
