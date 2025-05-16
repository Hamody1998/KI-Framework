import streamlit as st
from Datenbank import create_user_table, add_user, user_exists

class RegistrierungSeite:
    def __init__(self):
        self.first_name = ""
        self.last_name = ""
        self.email = ""
        self.password = ""
        self.confirm_password = ""

    def render(self):
        create_user_table()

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

        st.markdown("<h2>Registrierung</h2>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            self.first_name = st.text_input("First name")
            self.last_name = st.text_input("Last name")
            self.email = st.text_input("E-Mail")
            self.password = st.text_input("Password", type="password")
            self.confirm_password = st.text_input("Confirm Password", type="password")

            if st.button("Create"):
                self.handle_submit()

    def handle_submit(self):
        self.first_name = self.first_name.strip()
        self.last_name = self.last_name.strip()
        self.email = self.email.strip()
        self.password = self.password.strip()
        self.confirm_password = self.confirm_password.strip()

        st.write("DEBUG:", {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "password": self.password,
            "confirm_password": self.confirm_password
        })

        if not all([self.first_name, self.last_name, self.email, self.password, self.confirm_password]):
            st.error("❌ Bitte alle Felder ausfüllen.")
        elif self.password != self.confirm_password:
            st.error("❌ Passwörter stimmen nicht überein.")
        elif user_exists(self.email):
            st.error("❌ Diese E-Mail ist bereits registriert.")
        else:
            add_user(self.first_name, self.last_name, self.email, self.password)
            st.success(f"✅ Benutzer {self.first_name} wurde erfolgreich registriert!")
