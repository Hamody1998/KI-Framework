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
        st.markdown("""
        <style>
        /* Sidebar Hintergrund */
        section[data-testid="stSidebar"] {
            background-color: #338022 !important;
        }

        /* Sidebar Schriftfarbe */
        section[data-testid="stSidebar"] * {
            color: white !important;
        }

        /* Sidebar-Buttons */
        section[data-testid="stSidebar"] button {
            background-color: #ffffff !important;
            color: #333333 !important;
            font-weight: bold !important;
            border: 2px solid #ffffff !important;
            border-radius: 8px !important;
            padding: 12px 20px !important;
            margin: 8px 0px !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
        }

        section[data-testid="stSidebar"] button:hover {
            background-color: #f0f0f0 !important;
            border-color: #cccccc !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
        }

        /* Hauptbereichs-Buttons */
        div.stButton > button {
            background-color: #338022 !important;
            color: white !important;
            font-weight: bold !important;
            border: 2px solid #338022 !important;
            border-radius: 8px !important;
            padding: 12px 30px !important;
            margin-top: 10px !important;
            transition: all 0.3s ease !important;
        }

        div.stButton > button:hover {
            background-color: #2a6b1c !important;
            border-color: #2a6b1c !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
        }

        /* Sidebar Überschriften */
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: white !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3) !important;
        }

        /* Collapse-Button grün, Pfeil weiß */
        button[title="Collapse sidebar"] {
            background-color: #338022 !important;
            border: none !important;
            border-radius: 8px !important;
        }

        button[title="Collapse sidebar"] svg {
            stroke: white !important;
            fill: white !important;
        }
        </style>
        """, unsafe_allow_html=True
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