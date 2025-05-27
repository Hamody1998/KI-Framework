import streamlit as st
##import Anmeldung

class Benutzerverwaltung:

    def __init__(self): ## Konstruktor 
        self.dashboard()
        self.dashboardButton()
        self.sucheNachAsset()
        self.set_style()
        self.sidebar()
    
    def set_style(self):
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
    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("USERNAME")
        self.ausloggenButton()
        
        


    def dashboard(self): ## ganze design der Seite kommt in diese Methode
        st.title("📊 Dashboard")
        st.write("Willkommen im Dashboard!")
        profession = st.text_input("Profession")
        

    def dashboardButton(self): 
        pass
    
    def ausloggenButton(self):
        if st.sidebar.button("Logout"):
            st.session_state.seite = "Login"
            Anmeldung()
            st.success("Erfolgreich ausgeloggt!")
            st.experimental_rerun()

    def sucheNachAsset(self):
        pass


Benutzerverwaltung()