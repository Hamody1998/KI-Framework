import streamlit as st
from Anmeldung import Anmeldung


class KIExpertOberfläche:

  def __init__(self):
    self.set_style()
    self.sidebar()
    self.init_session()
   # self.dashboard()
    #self.add_asset()
    #self.delete_asset()
    self.navigate()
    #self.logout()


  def init_session(self):
        if "seite" not in st.session_state:
            st.session_state.seite = "dashboard"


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

        # Button-Navigation
        if st.sidebar.button("Dashboard"):
            st.session_state.seite = "dashboard"
        if st.sidebar.button("Delete an asset"):
            st.session_state.seite = "delete"
        if st.sidebar.button("Add an asset"):
            st.session_state.seite = "add"
        if st.sidebar.button("Logout"):
            st.session_state.seite = "logout"
            st.experimental_rerun()
        
  def navigate(self):
        # Seite initialisieren
        if "seite" not in st.session_state:
            st.session_state.seite = "dashboard"

        # Ansicht je nach gewählter Seite anzeigen
        if st.session_state.seite == "dashboard":
            self.dashboard()
        elif st.session_state.seite == "delete":
            self.delete_asset()
        elif st.session_state.seite == "add":
            self.add_asset()
        elif st.session_state.seite == "logout":
            self.logout()         

  def dashboard(self):
        st.title("Dashboard")
        st.write("Wellcome in Dashboard!")
        asset = st.text_input("Looking for an asset")

  def add_asset(self):
     st.title("Framework for Demonstrators")

     with st.form("asset_from"):
          asset_name =st.text_input("Asset nName")
          hf_path = st.text_input("Hugging-Face Path")
          asset_type=st.text_input("Asset Type")
          
          input_type= st.selectbox(
              "Input Type",
              ["PDF","Drag and Drop","Text input"]
              )
          output_type= st.selectbox(
              "Output Type",
              ["HTML","PDF","Text Output"]
          )
          Profession =st.text_input("Profession")
          submitted =st.form_submit_button("Save")
          if submitted:
              st.success("Asset has been saved")
              st.write("Preview your entries")
              st.write(f"Name: {asset_name}")
              st.write(f"HF_Pfad:{hf_path}")
              st.write (f"Type: {asset_type}")
              st.write(f"Input type: {input_type}")
              st.write(f"Output type: {output_type}")
              st.write(f"Profession: {Profession}")
         

  def delete_asset(self):
      st.title("Delete Asset")
      delete = st.text_input("Delete an asset")

  def logout(self):
     if st.sidebar.button("Logout"):
            st.session_state.seite = "Login"
            Anmeldung()
            st.success("Erfolgreich ausgeloggt!")
            st.experimental_rerun()

KIExpertOberfläche()
