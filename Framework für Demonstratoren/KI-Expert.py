import streamlit as st

class KIExpertOberfläche:

  def __init__(self):
    self.set_style()
    self.sidebar()
    self.dashboard()
    self.add_asset()
    self.delete_asset()
    self.logout()
    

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
        st.sidebar.title("AI-Expert menu")
        st.sidebar.write("Navigation")

        if st.sidebar.button("Dashboard", key="dashboard"):
            st.session_state.admin_view = "dashboard"

        if st.sidebar.button("Create an asset", key="Create an asset"):
            st.session_state.admin_view = "Create an asset"

        st.sidebar.markdown("""<hr style="margin:10px 0;">""", unsafe_allow_html=True)
        st.sidebar.button("logout", key="logout")

  def dashboard(self):
     pass

  def add_asset(self):
     pass

  def delete_asset(self):
     pass

  def logout(self):
     pass


