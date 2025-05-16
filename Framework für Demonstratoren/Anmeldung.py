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
        st.title("Framework for Demos")
        self.benutzername = st.text_input("Username")
        self.passwort = st.text_input("Password", type="password")

        if st.button("Login"):
            if self.benutzername == "admin" and self.passwort == "1234":
                st.success("Login succesfull!")
            else:
                st.error("Wrong username or password.")

# Anwendung starten
Anmeldung()



