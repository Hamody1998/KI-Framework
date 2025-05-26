import streamlit as st
from Datenbank import get_user_by_email  

class Anmeldung:
    def __init__(self):
        self.email = ""
        self.password = ""
        self.render_login()

    def render_login(self):
        st.markdown("""
            <style>
            .stApp { background-color: #338022; }
            h2 { color: white; text-align: center; }
            div.stTextInput > label, div.stPasswordInput > label {
                color: white;
                font-weight: bold;
                font-size: 16px;
            }
            div.stTextInput > div > input,
            div.stPasswordInput > div > input {
                background-color: #d5e8fd;
                border-radius: 6px;
                height: 40px;
            }
            div.stButton > button {
                background: linear-gradient(to bottom, #e4f0dc, #99b88c);
                color: black;
                font-weight: bold;
                border: 1px solid #666;
                border-radius: 6px;
                padding: 10px 30px;
                margin-top: 20px;
            }
            </style>
        """, unsafe_allow_html=True)

        st.markdown("<h2>Anmeldung</h2>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            self.email = st.text_input("E-Mail")
            self.password = st.text_input("Passwort", type="password")

            if st.button("Login"):
                self.pruefe_login()

    def pruefe_login(self):
        user = get_user_by_email(self.email)

        if user:
            gespeichertes_passwort = user[4]
            rolle = user[5]

            if self.password == gespeichertes_passwort:
                st.session_state["email"] = user[3]
                st.session_state["role"] = rolle
                st.rerun()  
            else:
                st.error("Falsches Passwort.")
        else:
            st.error("Benutzer nicht gefunden.")
