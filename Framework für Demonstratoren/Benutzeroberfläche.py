import streamlit as st
from Anmeldung import Anmeldung
import Datenbank
from OllamaVerbindung import OllamaVerbindung

class Benutzerverwaltung:

    def __init__(self): ## Konstruktor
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
                                # Process NER models using Ollama
                                st.info("Processing NER request...")
                                if "harshildarji/JuraNER" in hf_path or "Amtsgericht" in input_value or "Herr" in input_value or "Frau" in input_value:
                                    # German legal text
                                    prompt = f"Extract named entities from the following German legal text. Format the output as a JSON array with objects containing 'word', 'entity_group', and 'score' fields. Entity types should include PERSON, ORGANIZATION, LOCATION, DATE, etc.:\n\n{input_value}"
                                else:
                                    # General NER
                                    prompt = f"Extract named entities from the following text. Format the output as a JSON array with objects containing 'word', 'entity_group', and 'score' fields. Entity types should include PERSON, ORGANIZATION, LOCATION, DATE, etc.:\n\n{input_value}"
                                
                                result = self.ollama_verbindung.query_dynamic(prompt, "llama3:8b")
                                
                                # Display results
                                st.success("NER Results:")
                                
                                # Handle different result formats
                                if isinstance(result, str):
                                    st.text("Raw output from model:")
                                    st.write(result)
                                    # Try to extract JSON from the string if possible
                                    try:
                                        import re
                                        import json
                                        # Look for JSON array pattern
                                        json_match = re.search(r'\[\s*\{.\}\s\]', result, re.DOTALL)
                                        if json_match:
                                            json_str = json_match.group(0)
                                            parsed_json = json.loads(json_str)
                                            st.success("Extracted JSON result:")
                                            st.json(parsed_json)
                                        else:
                                            # Try to create a simple NER result for German text
                                            if "Herr" in input_value or "Frau" in input_value or "Amtsgericht" in input_value:
                                                st.info("Creating structured NER results for German text")
                                                simple_ner = []
                                                # Extract person names (very simplified)
                                                import re
                                                person_matches = re.findall(r'(Herr|Frau)\s+([A-ZÄÖÜß][a-zäöüß]+)', input_value)
                                                for _, name in person_matches:
                                                    simple_ner.append({
                                                        "word": name,
                                                        "entity_group": "PERSON",
                                                        "score": 0.95
                                                    })
                                                
                                                # Extract organizations
                                                org_matches = re.findall(r'([A-ZÄÖÜß][a-zäöüß]+gericht)', input_value)
                                                for org in org_matches:
                                                    simple_ner.append({
                                                        "word": org,
                                                        "entity_group": "ORGANIZATION",
                                                        "score": 0.9
                                                    })
                                                
                                                if simple_ner:
                                                    st.success("Created structured NER results:")
                                                    st.json(simple_ner)
                                    except Exception as json_error:
                                        st.warning(f"Could not parse JSON from result: {json_error}")
                                else:
                                    st.json(result)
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

Benutzerverwaltung()