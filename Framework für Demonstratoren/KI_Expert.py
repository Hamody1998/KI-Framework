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
        if "page" not in st.session_state:
            st.session_state.page = "dashboard"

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
            background-color: #ffffff !important;
            color: #333333 !important;
            font-weight: bold !important;
            border: 2px solid #ffffff !important;
            border-radius: 8px !important;
            padding: 12px 20px !important;
            margin: 8px 0px !important;
            width: 100% !important;
        }
        div.stButton > button {
            background-color: #338022 !important;
            color: white !important;
            font-weight: bold !important;
            border: 2px solid #338022 !important;
            border-radius: 8px !important;
            padding: 12px 30px !important;
        }
        </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        st.sidebar.title("Welcome")
        st.sidebar.write("Logged in as Expert")

        if st.sidebar.button("Dashboard"):
            st.session_state.page = "dashboard"
        if st.sidebar.button("Add an asset"):
            st.session_state.page = "add"
        if st.sidebar.button("Delete an asset"):
            st.session_state.page = "delete"
        if st.sidebar.button("Logout"):
            self.logout()

    def navigate(self):
        page = st.session_state.page
        if page == "dashboard":
            self.dashboard()
        elif page == "add":
            self.add_asset()
        elif page == "delete":
            self.delete_asset()

    def dashboard(self):
        st.title("AI Expert Dashboard")
        st.info("Select a model and enter your input to run the demo.")

        models = Datenbank.get_all_assets()

        for model in models:
            model_id, name, hf_path, asset_type, input_type, output_type, profession = model
            st.subheader(name)
            st.write(f"Model ID: `{hf_path}`")
            st.write(f"Task: `{asset_type}`")
            st.write(f"Input Type: `{input_type}`")
            st.write(f"Output Type: `{output_type}`")

            input_value = ""
            if input_type == "Text input":
                input_value = st.text_area(f"Input for {name}", key=f"input_{model_id}")
            elif input_type == "Drag and Drop":
                uploaded_file = st.file_uploader(f"Upload file for {name}", key=f"upload_{model_id}")
                if uploaded_file is not None:
                    input_value = uploaded_file.read().decode("utf-8", errors="ignore")

            if st.button(f"Run: {name}", key=f"run_{model_id}"):
                if input_value:
                    # Verarbeitung je nach Modeltyp (NER oder LLM)
                    if asset_type == "NER":
                        self.run_ner_model(input_value, hf_path, name, output_type)
                    elif asset_type == "LLM":
                        self.run_llm_model(input_value, hf_path, name, output_type)
                    else:
                        st.warning(f"Modelltyp '{asset_type}' wird noch nicht unterstützt.")
                else:
                    st.warning("Bitte geben Sie einen Input ein.")

    def run_ner_model(self, input_value, hf_path, name, output_type):
        with st.spinner("NER-Modell wird geladen und geprüft..."):
            try:
                ner_pipeline = pipeline(
                    "ner",
                    model=hf_path,
                    aggregation_strategy="simple",
                    device=-1  
                )

                ner_pipeline("Test run")
                
                try:
                    result = ner_pipeline(input_value)
                    
                    st.success("Ergebnis:")
                    st.json(result)
                    
                    if output_type == "PDF":
                        self.generate_ner_pdf(result, name)
                        
                except Exception as e:
                    st.error(f"Fehler beim Modellaufruf: {e}")
            except Exception as preload_error:
                st.error("Modell konnte nicht geladen werden.")
                st.code(str(preload_error))
                
    def run_llm_model(self, input_value, model_path, name, output_type, timeout = 60):
        with st.spinner("LLM-Anfrage wird über Ollama-Server verarbeitet..."):
            try:
                # Nutze die OllamaVerbindung, um die LLM-Anfrage zu verarbeiten
                result = self.ollama_verbindung.query_dynamic(input_value, model_path, timeout)
                
                st.success("Ergebnis:")
                
                # Je nach Rückgabetyp formatieren
                if isinstance(result, str):
                    st.write(result)
                else:
                    st.json(result)
                
                # Output-Verarbeitung
                if output_type == "PDF":
                    self.generate_llm_pdf(result, name, input_value)
                elif output_type == "HTML":
                    self.display_html_output(result, name)
                    
            except Exception as e:
                st.error(f"Fehler bei der Ollama-Verbindung: {e}")

    def generate_ner_pdf(self, result, name):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # Titel hinzufügen
        pdf.cell(200, 10, text=f"NER Results for {name}", ln=True, align="C")
        pdf.ln(10)
        
        # Ergebnisse hinzufügen
        for item in result:
            # Text für PDF-kompatible Kodierung vorbereiten
            word = str(item.get('word', '')).encode('latin-1', 'replace').decode('latin-1')
            entity = str(item.get('entity_group', '')).encode('latin-1', 'replace').decode('latin-1')
            score = round(item.get('score', 0), 2)
            
            line = f"{word} -> {entity} (Score: {score})"
            pdf.cell(200, 10, text=line, ln=True)

        # PDF in BytesIO speichern
        pdf_buffer = io.BytesIO()
        pdf_output = pdf.output(dest='S')
        if isinstance(pdf_output, str):
            pdf_buffer.write(pdf_output.encode('latin-1'))
        else:
            pdf_buffer.write(pdf_output)
        pdf_buffer.seek(0)

        st.download_button(
            label="PDF herunterladen",
            data=pdf_buffer.getvalue(),
            file_name=f"ner_result_{name}.pdf",
            mime="application/pdf"
        )

    def generate_llm_pdf(self, result, name, prompt):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        
        # Titel und Prompt
        pdf.cell(200, 10, text=f"LLM Results for {name}", ln=True, align="C")
        pdf.ln(5)
        pdf.cell(200, 10, text="Eingabe:", ln=True)
        pdf.multi_cell(0, 10, text=prompt[:500] + ("..." if len(prompt) > 500 else ""))
        pdf.ln(5)
        
        # Ergebnisse
        pdf.cell(200, 10, text="Antwort:", ln=True)
        
        # Text für PDF aufbereiten
        if isinstance(result, str):
            result_text = result
        else:
            try:
                result_text = str(result)
            except:
                result_text = "Komplexes JSON-Ergebnis - siehe Anwendung"
        
        # Begrenze die Länge der Ausgabe
        pdf.multi_cell(0, 10, text=result_text[:2000] + ("..." if len(result_text) > 2000 else ""))
        
        # PDF in BytesIO speichern
        pdf_buffer = io.BytesIO()
        pdf_output = pdf.output(dest='S')
        if isinstance(pdf_output, str):
            pdf_buffer.write(pdf_output.encode('latin-1'))
        else:
            pdf_buffer.write(pdf_output)
        pdf_buffer.seek(0)

        st.download_button(
            label="PDF herunterladen",
            data=pdf_buffer.getvalue(),
            file_name=f"llm_result_{name}.pdf",
            mime="application/pdf"
        )
        
    def display_html_output(self, result, name):
        if isinstance(result, str):
            html_content = f"""<div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px;">
                <h3>Ergebnis von {name}</h3>
                <pre style="white-space: pre-wrap;">{result}</pre>
            </div>"""
            st.markdown(html_content, unsafe_allow_html=True)
        else:
            st.json(result)

    def add_asset(self):
        st.title("Add a New Asset")

        # Ollama-Modelle abrufen
        ollama_models = self.ollama_verbindung.get_ollama_models()

        with st.form("asset_form"):
            asset_name = st.text_input("Asset Name")
            
            # Modellquelle auswählen
            model_source = st.radio("Modellquelle", ["Hugging Face", "Ollama Server"])
            
            model_id = ""
            if model_source == "Hugging Face":
                hf_input = st.text_input("Hugging Face Pfad")
                model_id = hf_input.strip()
            else:
                ollama_model = st.selectbox("Ollama Modell", ollama_models)
                model_id = ollama_model
            
            # Modelltyp explizit auswählen
            asset_type = st.selectbox("Modelltyp", ["NER", "LLM"])
            
            input_type = st.selectbox("Input Type", ["Text input", "Drag and Drop"])
            output_type = st.selectbox("Output Type", ["Text Output", "PDF", "HTML"])
            profession = st.text_input("Profession")
            submitted = st.form_submit_button("Save")

            if submitted:
                try:
                    # Unterschiedliche Validierung je nach Modellquelle
                    if model_source == "Hugging Face":
                        model_id = model_id.replace("https://huggingface.co/", "").strip("/")
                        st.caption(f"Detected Hugging Face model ID: `{model_id}`")
                        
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
                            
                            # Wenn kein Typ explizit ausgewählt wurde, versuchen wir ihn zu erkennen
                            if not asset_type:
                                asset_type = asset_type_map.get(pipeline_tag, "Other")
                        except Exception as e:
                            st.error(f"Hugging Face Modell nicht gefunden oder Zugriff verweigert: {e}")
                            return
                    else:
                        # Bei Ollama-Modellen keine Validierung über Hugging Face
                        st.caption(f"Ollama Modell: `{model_id}`")
                        # Wir verwenden hier den explizit ausgewählten asset_type
                    
                    # Modell in die Datenbank eintragen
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
                    st.success(f"Modell '{model_id}' erfolgreich als Typ '{asset_type}' hinzugefügt.")
                except Exception as e:
                    st.error(f"Fehler beim Speichern des Modells: {e}")

    def delete_asset(self):
        st.title("Delete Asset")
        delete_name = st.text_input("Enter model name to delete")
        if st.button("Delete"):
            Datenbank.delete_asset_by_name(delete_name)
            st.success("Model deleted.")

    def logout(self):
        st.session_state.clear()
        st.success("Logged out successfully!")
        st.rerun()


if __name__ == "__main__":
    KIExpertInterface()