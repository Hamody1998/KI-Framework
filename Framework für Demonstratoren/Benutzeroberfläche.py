import streamlit as st
from Anmeldung import Anmeldung
import Datenbank
from OllamaVerbindung import OllamaVerbindung

class Benutzeroberfläche:

    def _init_(self): ## Konstruktor
        self.ollama_verbindung = OllamaVerbindung()
        self.set_style()
        self.init_session_state()
        self.sidebar()
        self.navigate()
        
    def init_session_state(self):
        if "seite" not in st.session_state:
            st.session_state.seite = "dashboard"
        if "profession_filter" not in st.session_state:
            st.session_state.profession_filter = ""

    def set_style(self):
        st.markdown("""
        <style>
        /* Sidebar background */
        section[data-testid="stSidebar"] {
            background-color: #338022 !important;
        }

        /* Sidebar text color */
        section[data-testid="stSidebar"] * {
            color: white !important;
        }

        /* Sidebar buttons */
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

        /* Main area buttons */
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

        /* Asset-Karten Stil */
        .asset-card {
            background-color: #f5f5f5;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            border-left: 5px solid #338022;
        }
        </style>
        """, unsafe_allow_html=True
)
    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("Logged in as User")
        if st.sidebar.button("Dashboard"):
            st.session_state.seite = "dashboard"
        if st.sidebar.button("Logout"):
            Anmeldung()
            st.session_state.seite = "logout"
            st.rerun()
        
    def navigate(self):
        if st.session_state.seite == "dashboard":
            self.dashboard()
        elif st.session_state.seite == "logout":
            self.logout()   

    def dashboard(self): ## ganze design der Seite kommt in diese Methode
        st.title("User Dashboard")
        st.write("Here you can find all available AI models.")
        
        # Search filter for profession/field
        col1, col2 = st.columns([3, 1])
        with col1:
            profession = st.text_input("Enter your profession", value=st.session_state.profession_filter)
        with col2:
            if st.button("Search"):
                st.session_state.profession_filter = profession
        
        # Get all assets from the database
        all_assets = Datenbank.get_all_assets()
        
        # Filter by profession if a filter is set
        if st.session_state.profession_filter:
            filtered_assets = [asset for asset in all_assets if st.session_state.profession_filter.lower() in (asset[6] or "").lower()]
        else:
            filtered_assets = all_assets
            
        if not filtered_assets:
            st.info("No models found. Please try a different search term.")
        else:
            st.write(f"{len(filtered_assets)} models found.")
            
        # Display all filtered assets
        for asset in filtered_assets:
            model_id, name, hf_path, asset_type, input_type, output_type, profession = asset
            
            # HTML for the asset card with profession/asset-name format
            display_name = f"{profession}/{name}" if profession else name
            st.markdown(f"""
            <div class="asset-card">
                <h3>{display_name}</h3>
                <p><strong>Model ID:</strong> {hf_path}</p>
                <p><strong>Type:</strong> {asset_type}</p>
                <p><strong>Field:</strong> {profession or 'Not specified'}</p>
                <p><strong>Input type:</strong> {input_type}</p>
                <p><strong>Output type:</strong> {output_type}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Input field for the model
            input_value = ""
            if input_type == "Text input":
                input_value = st.text_area(f"Input for {display_name}", key=f"input_{model_id}")
            elif input_type == "Drag and Drop":
                uploaded_file = st.file_uploader(f"Upload file for {display_name}", key=f"upload_{model_id}")
                if uploaded_file is not None:
                    input_value = uploaded_file.read().decode("utf-8", errors="ignore")
            
            # Run button for the model
            if st.button(f"Execute: {display_name}", key=f"run_{model_id}"):
                if input_value:
                    with st.spinner(f"Processing request with {display_name}..."):
                        try:
                            if asset_type == "NER" or asset_type == "Other":
                                st.warning("NER and specialized models can only be executed by the AI expert. Please contact an expert to use this model.")
                            elif asset_type == "LLM":
                                # LLM models can be used by users
                                result = self.ollama_verbindung.query_dynamic(input_value, hf_path)
                                
                                st.success("Result:")
                                if isinstance(result, str):
                                    st.write(result)
                                else:
                                    st.json(result)
                            else:
                                st.warning(f"Model type '{asset_type}' is not supported.")
                        except Exception as e:
                            st.error(f"Error during execution: {e}")
                else:
                    st.warning("Please enter an input.")
            
            st.markdown("---")
    
    def logout(self):
        if st.sidebar.button("Logout"):
           st.session_state.seite = "Login"
           Anmeldung()
           st.success("Successfully logged out!")
           st.rerun()
           st.success("Successfully logged out!")

Benutzeroberfläche()