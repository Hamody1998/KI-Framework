import streamlit as st


st.markdown(
    """
    <style>
    .stApp {
        background-color: #338022;
    }
    </style>
    """,
    unsafe_allow_html=True
)

class Anmeldung:

    def __init__(self):
        self.benutzername = ""
        self.passwort = ""
        self.ausfuehren()

    def ausfuehren(self):
        st.title("Framework für Demos")
        self.benutzername = st.text_input("Benutzername")
        self.passwort = st.text_input("Passwort", type="password")

        if st.button("Einloggen"):
            if self.benutzername == "admin" and self.passwort == "1234":
                st.success("Login erfolgreich!")
            else:
                st.error("Falscher Benutzername oder Passwort.")

# Anwendung starten
Anmeldung()



