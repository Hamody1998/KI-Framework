import streamlit as st

class Anmeldung:
    def __init__(self):
        self.benutzername = ""
        self.passwort = ""
        self.ausfuehren()

    def ausfuehren(self):
        st.markdown("""
        <style>
        .stApp {
            background-color: #338022;
        }
        </style>
        """, unsafe_allow_html=True)

        st.title("Framework for Demos")
        st.subheader("🔐 Anmeldung")
        self.benutzername = st.text_input("Username")
        self.passwort = st.text_input("Password", type="password")

        if st.button("Login"):
            if self.benutzername == "admin" and self.passwort == "1234":
                st.success("Login erfolgreich!")
            else:
                st.error("Falscher Benutzername oder Passwort.")
