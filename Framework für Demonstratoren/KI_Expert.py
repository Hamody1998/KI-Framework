import streamlit as st
import io
from fpdf import FPDF
from huggingface_hub import HfApi
from transformers import pipeline
import Datenbank
from Anmeldung import Anmeldung

class KIExpertInterface:

    def __init__(self):
        self.hf_api = HfApi()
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
            model_id, name, hf_path, task, input_type, output_type, profession = model
            st.subheader(name)
            st.write(f"Model ID: `{hf_path}`")
            st.write(f"Task: `{task}`")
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
                    with st.spinner("Download model and check availability..."):
                        try:
                            ner_pipeline = pipeline(
                                "ner",
                                model=hf_path,
                                aggregation_strategy="simple",
                                device=-1  
                            )

                            ner_pipeline("Test run")

                        except Exception as preload_error:
                            st.error("Model could not be loaded.")
                            st.code(str(preload_error))
                            continue

                        try:
                            result = ner_pipeline(input_value)

                            st.success("Result:")
                            st.json(result)

                            if output_type == "PDF":
                                # PDF-Generierung korrigiert
                                pdf = FPDF()
                                pdf.add_page()
                                pdf.set_font("Arial", size=12)
                                
                                # Titel hinzufügen
                                pdf.cell(200, 10, txt=f"NER Results for {name}", ln=True, align="C")
                                pdf.ln(10)
                                
                                # Ergebnisse hinzufügen
                                for item in result:
                                    # Text für PDF-kompatible Kodierung vorbereiten
                                    word = str(item.get('word', '')).encode('latin-1', 'replace').decode('latin-1')
                                    entity = str(item.get('entity_group', '')).encode('latin-1', 'replace').decode('latin-1')
                                    score = round(item.get('score', 0), 2)
                                    
                                    line = f"{word} -> {entity} (Score: {score})"
                                    pdf.cell(200, 10, txt=line, ln=True)

                                # PDF in BytesIO speichern
                                pdf_buffer = io.BytesIO()
                                pdf_string = pdf.output(dest='S')
                                pdf_buffer.write(pdf_string.encode('latin-1'))
                                pdf_buffer.seek(0)

                                st.download_button(
                                    label="Download PDF",
                                    data=pdf_buffer.getvalue(),
                                    file_name=f"ner_result_{name}.pdf",
                                    mime="application/pdf"
                                )

                        except Exception as e:
                            st.error(f"Error calling model: {e}")
                else:
                    st.warning("Please provide input.")

    def add_asset(self):
        st.title("Add a New Asset")

        with st.form("asset_form"):
            asset_name = st.text_input("Asset Name")
            hf_input = st.text_input("Hugging Face Path")
            input_type = st.selectbox("Input Type", ["Text input", "Drag and Drop"])
            output_type = st.selectbox("Output Type", ["Text Output","PDF","HTML"])
            profession = st.text_input("Profession")
            submitted = st.form_submit_button("Save")

            if submitted:
                model_id = hf_input.replace("https://huggingface.co/", "").strip("/")
                st.caption(f"Detected model ID: `{model_id}`")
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
                    st.success(f"Model '{model_id}' added successfully as type '{asset_type}'.")
                except Exception as e:
                    st.error(f"Model not found or access denied: {e}")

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


KIExpertInterface()