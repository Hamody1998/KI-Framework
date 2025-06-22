import streamlit as st
import io
from fpdf import FPDF
from huggingface_hub import HfApi
from transformers.pipelines import pipeline
import Datenbank
from Anmeldung import Anmeldung
from OllamaVerbindung import OllamaVerbindung

class KIExpertInterface:

    def __init__(self):
        self.hf_api = HfApi()
        self.ollama_verbindung = OllamaVerbindung()
        self.set_style()
        self.sidebar()
        self.init_session()
        self.navigate()

    def init_session(self):
        if "seite" not in st.session_state:
            st.session_state.seite = "dashboard"

    def set_style(self):
        st.markdown("""
        <style>
        section[data-testid="stSidebar"] {
            background-color: #338022 !important;
        }
        section[data-testid="stSidebar"] * {
            color: white !important;
        }
        section[data-testid="stSidebar"] button {
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            color: white !important;
            font-weight: bold !important;
            border: none !important;
            border-radius: 15px !important;
            padding: 12px 20px !important;
            margin: 10px 0px !important;
            width: 100% !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3) !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
            font-size: 14px !important;
        }
        
        section[data-testid="stSidebar"] button:hover {
            background: linear-gradient(135deg, #40916c, #1b4332) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
        }
        
        section[data-testid="stSidebar"] button:active {
            transform: translateY(-1px) !important;
            box-shadow: 0 3px 8px rgba(0, 0, 0, 0.3) !important;
        }
        
        div.stButton > button {
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            color: white !important;
            font-weight: bold !important;
            border: none !important;
            border-radius: 25px !important;
            padding: 12px 30px !important;
            margin-top: 10px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
            text-transform: uppercase !important;
            letter-spacing: 1px !important;
        }
        
        div.stButton > button:hover {
            background: linear-gradient(135deg, #40916c, #1b4332) !important;
            transform: translateY(-3px) !important;
            box-shadow: 0 8px 15px rgba(0, 0, 0, 0.3) !important;
        }
        
        div.stButton > button:active {
            transform: translateY(-1px) !important;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
        }
        
        /* Collapse-Button grün, Pfeil weiß */
        button[title="Collapse sidebar"] {
            background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
            border: none !important;
            border-radius: 50% !important;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3) !important;
            transition: all 0.3s ease !important;
        }

        button[title="Collapse sidebar"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4) !important;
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
        """, unsafe_allow_html=True)

    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("Logged in as Expert")

        if st.sidebar.button("Dashboard"):
            st.session_state.seite = "dashboard"
        if st.sidebar.button("Add an asset"):
            st.session_state.seite = "add"
        if st.sidebar.button("Delete an asset"):
            st.session_state.seite = "delete"
        st.sidebar.markdown("""<hr style="margin:10px 0;">""", unsafe_allow_html=True)
        
        # Logout-Button mit besserem Stil
        st.sidebar.markdown(
            """
            <style>
            .sidebar-logout-btn {
                background-color: #e63946 !important;
                color: white !important;
                font-weight: bold !important;
                border: none !important;
                border-radius: 15px !important;
                padding: 10px !important;
                width: 100% !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
                text-align: center !important;
                margin-top: 10px !important;
            }
            .sidebar-logout-btn:hover {
                background-color: #d00000 !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
        
        if st.sidebar.button("Logout", key="logout", type="primary"):
            self.logout()

    def navigate(self):
        # AC Button entfernen
        seite = st.session_state.seite
        if seite == "dashboard":
            self.dashboard()
        elif seite == "add":
            self.add_asset()
        elif seite == "delete":
            self.delete_asset()

    def show_model_interface(self, model, timeout=180):
        model_id, name, hf_path, asset_type, input_type, output_type, profession = model
        
        # Header with back button
        col1, col2 = st.columns([6, 1])
        with col1:
            st.title(f"{name}")
        with col2:
            st.markdown("""
            <style>
            .back-button-container {
                position: absolute;
                top: 20px;
                right: 20px;
                z-index: 1000;
            }
            .back-button-container button {
                background: #52b788 !important;
                color: white !important;
                font-weight: bold !important;
                border: none !important;
                border-radius: 15px !important;
                padding: 10px !important;
                width: 70px !important;
                height: 45px !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
                font-size: 20px !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                text-align: center !important;
            }
            
            .back-button-container button:hover {
                background: linear-gradient(135deg, #40916c, #1b4332) !important;
                transform: translateY(-3px) !important;
                box-shadow: 0 6px 15px rgba(0, 0, 0, 0.4) !important;
            }
            
            .back-button-container button:active {
                transform: translateY(-1px) !important;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
            }
            </style>
            """, unsafe_allow_html=True)
            
            with st.container():
                st.markdown('<div class="back-button-container">', unsafe_allow_html=True)
                if st.button("<", key="back-btn"):
                    st.session_state.selected_model = None
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Model info box
        st.markdown(f"""
        <div style="
            border: 1px solid #ddd;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
            background-color: white;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        ">
            <p><strong>Modell ID:</strong> <code>{hf_path}</code></p>
            <p><strong>Task:</strong> {asset_type}</p>
            <p><strong>Input:</strong> {input_type}</p>
            <p><strong>Output:</strong> {output_type}</p>
            <p><strong>Fachgebiet:</strong> {profession or 'Nicht angegeben'}</p>
        </div>
        """, unsafe_allow_html=True)

        # Input section
        st.markdown("### Input")
        input_value = ""
        if input_type == "Text input":
            input_value = st.text_area(
                "Enter text",
                height=150,
                placeholder="Enter your text here...",
                key=f"input_{model_id}"
            )
        elif input_type == "Drag and Drop":
            uploaded_file = st.file_uploader(
                "Upload file",
                key=f"upload_{model_id}"
            )
            if uploaded_file is not None:
                input_value = uploaded_file.read().decode("utf-8", errors="ignore")

        # Run button
        col1, col2 = st.columns([1, 5])
        with col1:
            st.markdown(
                f"""
                <style>
                    [data-testid="stButton"] button[kind="primary"] {{
                        background: linear-gradient(135deg, #52b788, #2d6a4f) !important;
                        color: white !important;
                        font-weight: bold !important;
                        border: none !important;
                        border-radius: 25px !important;
                        padding: 12px 20px !important;
                        width: 100% !important;
                        transition: all 0.3s ease !important;
                        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.2) !important;
                        text-transform: uppercase !important;
                        letter-spacing: 1px !important;
                        font-size: 14px !important;
                    }}
                    [data-testid="stButton"] button[kind="primary"]:hover {{
                        background: linear-gradient(135deg, #40916c, #1b4332) !important;
                        transform: translateY(-3px) !important;
                        box-shadow: 0 8px 15px rgba(0, 0, 0, 0.3) !important;
                    }}
                    [data-testid="stButton"] button[kind="primary"]:active {{
                        transform: translateY(-1px) !important;
                        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
                    }}
                </style>
                """,
                unsafe_allow_html=True,
            )
            run_button = st.button("RUN", key=f"run_{model_id}", use_container_width=True, type="primary")
        
        if run_button:
            if input_value:
                with st.spinner("Processing request..."):
                    if asset_type == "NER" or asset_type == "Other":
                        self.run_ner_model(input_value, hf_path, name, output_type)
                    elif asset_type == "LLM":
                        self.run_llm_model(input_value, hf_path, name, output_type, timeout)
                    else:
                        st.warning(f"Modelltyp '{asset_type}' is not yet supported.")
            else:
                st.warning("Please enter some text.")

    def dashboard(self):
        if "selected_model" in st.session_state and st.session_state.selected_model:
            self.show_model_interface(st.session_state.selected_model)
            return

        st.title("AI model gallery")
        st.markdown("### Choose a model from the gallery.")

        # Sidebar Settings
        st.sidebar.markdown("### LLM Settings")
        timeout_option = st.sidebar.radio("Timeout Setting", 
                                         ["Automatic (based on model size)", 
                                          "Set manually"])
        
        timeout = 0
        if timeout_option == "Set manually":
            timeout = st.sidebar.slider("Timeout (seconds)", 
                                       min_value=60, 
                                       max_value=600, 
                                       value=180, 
                                       step=60)
            st.sidebar.caption("Note: Large models may need more than 3 minutes.")
        else:
            st.sidebar.caption("Small models: 3 minutes, Large models: 5 minutes")

        # Search and Filter
        if "profession_filter" not in st.session_state:
            st.session_state.profession_filter = ""
            
        col1, col2 = st.columns([3, 1])
        with col1:
            profession = st.text_input("Filter by subject area", value=st.session_state.profession_filter)
        with col2:
            if st.button("Search"):
                st.session_state.profession_filter = profession
        
        all_assets = Datenbank.get_all_assets()
        
        if st.session_state.profession_filter:
            filtered_assets = [asset for asset in all_assets if st.session_state.profession_filter.lower() in (asset[6] or "").lower()]
        else:
            filtered_assets = all_assets
            
        if not filtered_assets:
            st.info("No models found. Please try a different search term.")
        else:
            st.write(f"{len(filtered_assets)} Models found.")

        # Display models in a grid
        cols = st.columns(2)
        for idx, model in enumerate(filtered_assets):
            model_id, name, hf_path, asset_type, input_type, output_type, profession = model
            with cols[idx % 2]:
                # Make the entire card clickable
                card_clicked = st.container()
                with card_clicked:
                    st.markdown(f"""
                    <div style="
                        border: 1px solid #ddd;
                        border-radius: 10px;
                        padding: 20px;
                        margin: 10px 0;
                        background-color: white;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                        cursor: pointer;
                        transition: transform 0.2s, box-shadow 0.2s;
                    ">
                        <h3 style="color: #338022; margin-top: 0;">{name}</h3>
                        <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                            <span style="
                                background-color: #e8f5e9;
                                padding: 4px 8px;
                                border-radius: 4px;
                                font-size: 0.9em;
                            ">{asset_type}</span>
                            <span style="
                                background-color: #e3f2fd;
                                padding: 4px 8px;
                                border-radius: 4px;
                                font-size: 0.9em;
                            ">{profession or 'General'}</span>
                        </div>
                        <p style="margin: 10px 0;"><strong>Input:</strong> {input_type}</p>
                        <p style="margin: 10px 0;"><strong>Output:</strong> {output_type}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Verwende nur einen Button pro Modell
                    if st.button("Open", key=f"open_{model_id}", use_container_width=True):
                        st.session_state.selected_model = model
                        st.rerun()

    def add_asset(self):
        st.title("Add a New Asset")
        ollama_models = self.ollama_verbindung.get_ollama_models()

        with st.form("asset_form"):
            asset_name = st.text_input("Asset Name")
            model_source = st.radio("Model source", ["Hugging Face", "Ollama Server"])
            
            model_id = ""
            if model_source == "Hugging Face":
                hf_input = st.text_input("Hugging Face path")
                model_id = hf_input.strip()
                st.caption("Der Asset-Typ wird automatisch basierend auf dem Modell erkannt.")
            else:
                ollama_model = st.selectbox("Ollama model", ollama_models)
                model_id = ollama_model
                asset_type = st.selectbox("Model type", ["LLM", "NER"])
            
            input_type = st.selectbox("Input Type", ["Text input", "Drag and Drop"])
            output_type = st.selectbox("Output Type", ["Text Output", "PDF", "HTML"])
            profession = st.text_input("Profession")
            description = st.text_input("Description")
            submitted = st.form_submit_button("Save")

            if submitted:
                try:
                    if model_source == "Hugging Face":
                        model_id = model_id.replace("https://huggingface.co/", "").strip("/")
                        st.caption(f"Detected Hugging Face model ID: {model_id}")
                        
                        try:
                            model_info = self.hf_api.model_info(model_id)
                            pipeline_tag = model_info.pipeline_tag or "unknown"
                            
                            asset_type_map = {
                                "ner": "NER",
                                "text-classification": "Classifier",
                                "text2text-generation": "LLM",
                                "text-generation": "LLM",
                                "translation": "Translation"
                            }
                            
                            asset_type = asset_type_map.get(pipeline_tag, "Other")
                            st.success(f"Modelltyp automatisch erkannt: {asset_type}")
                        except Exception as e:
                            st.error(f"Hugging Face model not found or access denied: {e}")
                            return
                    else:
                        st.caption(f"Ollama model: {model_id}")
                    
                    Datenbank.create_asset_table()
                    Datenbank.add_asset(
                        asset_name,
                        model_id,
                        asset_type,
                        input_type,
                        output_type,
                        profession,
                        st.session_state.get("email", "expert@demo.de")
                    )
                    st.success(f"Model '{model_id}' successfully added as type '{asset_type}'.")
                except Exception as e:
                    st.error(f"Error saving the model: {e}")

    def delete_asset(self):
        st.title("Delete Asset")
        delete_name = st.text_input("Enter model name to delete")
        if st.button("Delete"):
            Datenbank.delete_asset_by_name(delete_name)
            st.success("Model deleted.")

    def logout(self):
        # Zeige eine schöne Logout-Seite an
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown(
                """
                <div style="text-align: center; padding: 30px; background-color: #f8f9fa; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h1 style="color: #2d6a4f;">Logout erfolgreich</h1>
                    <p style="font-size: 18px; margin: 20px 0;">Sie wurden erfolgreich abgemeldet.</p>
                    <div style="width: 60px; height: 60px; margin: 20px auto; background-color: #52b788; border-radius: 50%; display: flex; justify-content: center; align-items: center;">
                        <span style="color: white; font-size: 30px;">✓</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        
        # Zurück zur Login-Seite
        import time
        with st.spinner("You will be forwarded to the registration page ..."):
            time.sleep(1)
            # Alle Session-Variablen löschen, außer "Page"
            for key in list(st.session_state.keys()):
                if key != "Page":
                    del st.session_state[key]
            
            # Zur Login-Seite zurückkehren
            st.session_state["Page"] = "Login"
            st.rerun()

    def run_ner_model(self, input_value, hf_path, name, output_type):
        with st.spinner("Loading and checking NER model..."):
            try:
                # Debugging info
                st.info(f"Processing NER request with model: {hf_path}")
                
                # Check if the model is from Hugging Face or Ollama
                if "/" in hf_path and not hf_path.startswith("http"):
                    # This is a Hugging Face model path
                    st.info("Using Hugging Face pipeline for NER")
                    try:
                        import torch
                        device = 0 if torch.cuda.is_available() else -1
                        st.info(f"Using device: {'GPU' if device==0 else 'CPU'}")
                        
                        ner_pipeline = pipeline(
                            "ner",
                            model=hf_path,
                            aggregation_strategy="simple",
                            device=device
                        )
                        
                        # Test run with a short text
                        st.info("Running test inference...")
                        test_result = ner_pipeline("This is a test for Berlin and Google.")
                        st.info(f"Test successful: {str(test_result)[:100]}")
                        
                        # Actual run
                        result = ner_pipeline(input_value)
                        st.success(f"NER processing completed successfully")
                    except Exception as hf_error:
                        st.error(f"Error with Hugging Face model: {hf_error}")
                        # Fallback to Ollama
                        st.warning("Falling back to Ollama for NER processing")
                        prompt = f"Extract named entities from the following text. Format the output as a JSON array with objects containing 'word', 'entity_group', and 'score' fields. Entity types should include PERSON, ORGANIZATION, LOCATION, DATE, etc.:\n\n{input_value}"
                        result = self.ollama_verbindung.query_dynamic(prompt, "llama3:8b")
                else:
                    # This is an Ollama model
                    st.info(f"Using Ollama model: {hf_path}")
                    prompt = f"Extract named entities from the following text. Format the output as a JSON array with objects containing 'word', 'entity_group', and 'score' fields. Entity types should include PERSON, ORGANIZATION, LOCATION, DATE, etc.:\n\n{input_value}"
                    result = self.ollama_verbindung.query_dynamic(prompt, hf_path)
                
                # Display results
                st.success("NER Results:")
                
                # Handle different result formats
                if isinstance(result, list):
                    st.json(result)
                elif isinstance(result, str):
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
                            # Use the parsed JSON for PDF generation
                            result = parsed_json
                    except Exception as json_error:
                        st.warning(f"Could not parse JSON from result: {json_error}")
                else:
                    st.write(result)
                
                # Generate PDF if requested
                if output_type == "PDF":
                    self.generate_ner_pdf(result, name)
                    
            except Exception as e:
                st.error(f"Error with the NER model: {e}")
                st.code(str(e))

    def run_llm_model(self, input_value, model_path, name, output_type, timeout=60):
        with st.spinner("Processing LLM request..."):
            try:
                result = self.ollama_verbindung.query_dynamic(input_value, model_path, timeout)
                st.success("Result:")
                
                if isinstance(result, str):
                    st.write(result)
                else:
                    st.json(result)
                
                if output_type == "PDF":
                    self.generate_llm_pdf(result, name, input_value)
                elif output_type == "HTML":
                    self.display_html_output(result, name)
                    
            except Exception as e:
                st.error(f"Error with the request: {e}")

    def generate_ner_pdf(self, result, name):
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            
            # Korrigierte Parameter für FPDF 1.7.2
            pdf.cell(200, 10, f"NER Results for {name}", 0, 1, 'C')
            pdf.ln(10)
            
            # Handle different result formats
            if isinstance(result, list):
                # Standard HuggingFace format
                for item in result:
                    if isinstance(item, dict):
                        word = str(item.get('word', '')).encode('latin-1', 'replace').decode('latin-1')
                        entity = str(item.get('entity_group', '')).encode('latin-1', 'replace').decode('latin-1')
                        score = round(item.get('score', 0), 2)
                        
                        line = f"{word} -> {entity} (Score: {score})"
                        pdf.cell(200, 10, line, 0, 1)
            elif isinstance(result, str):
                # Handle string result from Ollama
                safe_text = result[:2000] + ("..." if len(result) > 2000 else "")
                safe_text = safe_text.encode('latin-1', 'replace').decode('latin-1')
                pdf.multi_cell(0, 10, safe_text)
            else:
                # Handle other formats
                safe_text = str(result)[:2000] + ("..." if len(str(result)) > 2000 else "")
                safe_text = safe_text.encode('latin-1', 'replace').decode('latin-1')
                pdf.multi_cell(0, 10, safe_text)

            pdf_buffer = io.BytesIO()
            pdf_output = pdf.output(dest='S')
            if isinstance(pdf_output, str):
                pdf_buffer.write(pdf_output.encode('latin-1'))
            else:
                pdf_buffer.write(pdf_output)
            pdf_buffer.seek(0)

            st.download_button(
                label="Download PDF",
                data=pdf_buffer.getvalue(),
                file_name=f"ner_result_{name}.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"PDF generation error: {e}")
            st.info("The result is still displayed above even though PDF generation failed.")

    def generate_llm_pdf(self, result, name, prompt):
        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            
            # Korrigierte Parameter für FPDF 1.7.2
            pdf.cell(200, 10, f"LLM Results for {name}", 0, 1, 'C')
            pdf.ln(5)
            pdf.cell(200, 10, "Input:", 0, 1)
            
            # Konvertiere den Prompt zu einem lateinisch-1 kompatiblen String
            safe_prompt = str(prompt[:500] + ("..." if len(prompt) > 500 else ""))
            safe_prompt = safe_prompt.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 10, safe_prompt)
            
            pdf.ln(5)
            pdf.cell(200, 10, "Response:", 0, 1)
            
            if isinstance(result, str):
                result_text = result
            else:
                result_text = str(result)
            
            # Konvertiere das Ergebnis zu einem lateinisch-1 kompatiblen String
            safe_result = result_text[:2000] + ("..." if len(result_text) > 2000 else "")
            safe_result = safe_result.encode('latin-1', 'replace').decode('latin-1')
            pdf.multi_cell(0, 10, safe_result)
            
            pdf_buffer = io.BytesIO()
            pdf_output = pdf.output(dest='S')
            if isinstance(pdf_output, str):
                pdf_buffer.write(pdf_output.encode('latin-1'))
            else:
                pdf_buffer.write(pdf_output)
            pdf_buffer.seek(0)

            st.download_button(
                label="Download PDF",
                data=pdf_buffer.getvalue(),
                file_name=f"llm_result_{name}.pdf",
                mime="application/pdf"
            )
        except Exception as e:
            st.error(f"PDF generation error: {e}")
            st.info("The result is still displayed above even though PDF generation failed.")
        
    def display_html_output(self, result, name):
        try:
            if isinstance(result, str):
                # Ergebnis in HTML formatieren mit besserer Stilisierung
                html_content = f"""
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 5px solid #338022; margin: 10px 0;">
                    <h3 style="color: #338022; margin-top: 0;">Result from {name}</h3>
                    <div style="background-color: white; padding: 15px; border-radius: 5px; border: 1px solid #e0e0e0;">
                        <pre style="white-space: pre-wrap; font-family: 'Courier New', monospace; margin: 0;">{result}</pre>
                    </div>
                    <div style="text-align: right; margin-top: 10px; font-size: 0.8em; color: #666;">
                        Generated with AI model: {name}
                    </div>
                </div>
                """
                st.markdown(html_content, unsafe_allow_html=True)
            else:
                # Für JSON oder andere Formate
                try:
                    st.write("Result as structured data:")
                    st.json(result)
                except Exception:
                    st.write(result)
        except Exception as e:
            st.error(f"HTML display error: {e}")
            st.write(result)  # Fallback zur einfachen Anzeige

if __name__ == "__main__":
    interface = KIExpertInterface()