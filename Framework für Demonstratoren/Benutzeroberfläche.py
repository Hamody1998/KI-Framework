# pyright: reportArgumentType=false
import streamlit as st
from Anmeldung import Anmeldung
import Datenbank
from OllamaVerbindung import OllamaVerbindung
from transformers import pipeline
import matplotlib.cm as cm

# Entity label mapping
entity_labels = {
    "AN": "Rechtsbeistand",
    "EUN": "EUNorm",
    "GRT": "Gericht",
    "GS": "Norm",
    "INN": "Institution",
    "LD": "Land",
    "LDS": "Bezirk",
    "LIT": "Schrifttum",
    "MRK": "Marke",
    "ORG": "Organisation",
    "PER": "Person",
    "RR": "RichterIn",
    "RS": "Entscheidung",
    "ST": "Stadt",
    "STR": "Strasse",
    "UN": "Unternehmen",
    "VO": "Verordnung",
    "VS": "Richtlinie",
    "VT": "Vertrag",
    "RED": "Schwärzung",
}

def generate_fixed_colors(keys, alpha=0.25):
    cmap = cm.get_cmap("tab20", len(keys))
    rgba_colors = {}
    for i, key in enumerate(keys):
        r, g, b, _ = cmap(i)
        rgba = f"rgba({int(r*255)}, {int(g*255)}, {int(b*255)}, {alpha})"
        rgba_colors[key] = rgba
    return rgba_colors

ENTITY_COLORS = generate_fixed_colors(list(entity_labels.keys()))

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

        /* Sidebar buttons - Komplett neues Design */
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

        /* Main area buttons - Komplett neues Design für Action Buttons */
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

        /* Sidebar Überschriften */
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: white !important;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.3) !important;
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
        
        /* Back Button Style */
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
        """, unsafe_allow_html=True
)
    def sidebar(self):
        full_name = ""
        if "user_first_name" in st.session_state and st.session_state["user_first_name"]:
            full_name = st.session_state["user_first_name"]
            if "user_last_name" in st.session_state and st.session_state["user_last_name"]:
                full_name += f" {st.session_state['user_last_name']}"
        if full_name:
            st.sidebar.title(f"Welcome {full_name}")
        else:
            st.sidebar.title("Welcome")
        st.sidebar.write("Logged in as User")
        if st.sidebar.button("Dashboard"):
            st.session_state.seite = "dashboard"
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
            st.session_state.seite = "logout"
            st.rerun()
        
    def navigate(self):
        # AC Button entfernen
        if st.session_state.seite == "dashboard":
            self.dashboard()
        elif st.session_state.seite == "logout":
            self.logout()

    def show_model_interface(self, model, timeout=180):
        # Überprüfe, ob das Model eine description hat (8 Elemente)
        if len(model) >= 8:
            model_id, name, hf_path, asset_type, input_type, output_type, profession, description = model
        else:
            # Fallback für ältere Datensätze ohne description
            model_id, name, hf_path, asset_type, input_type, output_type, profession = model
            description = ""
        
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
            <p><strong>Beschreibung:</strong> {description or 'Keine Beschreibung verfügbar'}</p>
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

        st.title("AI models for users")
        st.markdown("### Choose a model from the gallery")

        # Sidebar mit Benutzerhinweisen
        st.sidebar.markdown("### Help & Tips")
        with st.sidebar.expander("What are AI Models?"):
            st.write("""
            AI models are programs that can analyze and generate texts.
            They can help you with various tasks, such as document analysis
            or text creation.
            """)
            
        with st.sidebar.expander("How do I use the models?"):
            st.write("""
            1. Choose a model from the gallery
            2. Enter your text or upload a file
            3. Click on 'RUN' and wait for the result
            """)
            
        with st.sidebar.expander("Tips for best results"):
            st.write("""
            - Formulate clear and precise requests
            - For long texts, use the upload function
            - Processing may take some time depending on model size
            """)

        # Search and Filter
        if "profession_filter" not in st.session_state:
            st.session_state.profession_filter = ""
            
        col1, col2 = st.columns([3, 1])
        with col1:
            profession = st.text_input("Filter by subject area", value=st.session_state.profession_filter, 
                                      placeholder="e.g. Law, Medicine, Finance...")
        with col2:
            if st.button("Search"):
                st.session_state.profession_filter = profession
        
        all_assets = Datenbank.get_all_assets()
        
        if st.session_state.profession_filter:
            filtered_assets = [asset for asset in all_assets if st.session_state.profession_filter.lower() in (asset[6] or "").lower()]
        else:
            filtered_assets = all_assets
        
        # Sortiere alphabetisch nach Name (x[1])
        filtered_assets = sorted(filtered_assets, key=lambda x: x[1].lower())
            
        if not filtered_assets:
            st.info("No models found. Please try a different search term.")
        else:
            st.write(f"{len(filtered_assets)} Models found.")

        # Display models in a grid
        cols = st.columns(2)
        for idx, model in enumerate(filtered_assets):
            # Überprüfe, ob das Model eine description hat (8 Elemente)
            if len(model) >= 8:
                model_id, name, hf_path, asset_type, input_type, output_type, profession, description = model
            else:
                # Fallback für ältere Datensätze ohne description
                model_id, name, hf_path, asset_type, input_type, output_type, profession = model
                description = ""
                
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
                        <p style="margin: 10px 0; font-style: italic; color: #666; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{description or ''}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Verwende nur einen Button pro Modell
                    if st.button("OPEN", key=f"open_{model_id}", use_container_width=True):
                        st.session_state.selected_model = model
                        st.rerun()
    
    def run_ner_model(self, input_value, hf_path, name, output_type):
        try:
            self.last_input_text = input_value  # Für PDF/HTML-Export
            with st.spinner("Lade NER-Modell von Hugging Face..."):
                ner_pipeline = pipeline(
                    "ner",
                    model=hf_path,
                    aggregation_strategy="simple"
                )  # type: ignore
                result = ner_pipeline(input_value)
                highlighted = self.highlight_entities(input_value, result)
                st.markdown(highlighted, unsafe_allow_html=True)  # Immer anzeigen
                if output_type == "PDF":
                    self.generate_ner_pdf(result, name)
                elif output_type == "HTML":
                    self.generate_ner_html(input_value, result, name)
        except Exception as e:
            st.error(f"Fehler: {e}")

    def generate_ner_pdf(self, result, name):
        import io
        from fpdf import FPDF
        import streamlit as st
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, f"NER Results for {name}", 0, 1, 'C')
        pdf.ln(10)
        # Farben für Entitätstypen (RGB)
        entity_colors = {
            'PERSON': (220, 53, 69),      # Rot
            'COURT': (40, 167, 69),       # Grün
            'LAW': (23, 162, 184),        # Türkis
            'LOCATION': (255, 193, 7),    # Gelb
            'DATE': (108, 117, 125),      # Grau
        }
        input_text = getattr(self, 'last_input_text', None)
        if input_text is None:
            pdf.multi_cell(0, 10, "Kein Input-Text verfügbar.")
        else:
            entities = []
            for ent in result:
                if 'start' in ent and 'end' in ent and 'entity_group' in ent:
                    entities.append({
                        'start': ent['start'],
                        'end': ent['end'],
                        'type': ent['entity_group'],
                        'word': ent['word']
                    })
            entities = sorted(entities, key=lambda x: x['start'])
            pos = 0
            for ent in entities:
                if ent['start'] > pos:
                    pdf.set_text_color(0, 0, 0)
                    pdf.write(8, input_text[pos:ent['start']])
                color = entity_colors.get(ent['type'], (0, 0, 255))
                pdf.set_text_color(*color)
                pdf.write(8, input_text[ent['start']:ent['end']])
                pos = ent['end']
            if pos < len(input_text):
                pdf.set_text_color(0, 0, 0)
                pdf.write(8, input_text[pos:])
            pdf.ln(10)
            pdf.set_text_color(0, 0, 0)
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

    def generate_ner_html(self, input_text, ner_results, name):
        import webbrowser
        import tempfile
        import datetime
        import os
        # Farben für Entitätstypen (wie in der App)
        entity_colors = {
            'PERSON': '#dc3545',      # Rot
            'COURT': '#28a745',       # Grün
            'LAW': '#17a2b8',         # Türkis
            'LOCATION': '#ffc107',    # Gelb
            'DATE': '#6c757d',        # Grau
        }
        entities = []
        for ent in ner_results:
            if 'start' in ent and 'end' in ent and 'entity_group' in ent:
                entities.append({
                    'start': ent['start'],
                    'end': ent['end'],
                    'type': ent['entity_group'],
                })
        entities = sorted(entities, key=lambda x: x['start'])
        html_text = ""
        pos = 0
        for ent in entities:
            if ent['start'] > pos:
                html_text += input_text[pos:ent['start']]
            color = entity_colors.get(ent['type'], '#007bff')
            html_text += f'<span style="background-color:{color}; color:white; padding:2px 4px; border-radius:4px;">{input_text[ent["start"]:ent["end"]]}</span>'
            pos = ent['end']
        if pos < len(input_text):
            html_text += input_text[pos:]
        full_html = f"""
        <!DOCTYPE html>
        <html lang='de'>
        <head>
            <meta charset='UTF-8'>
            <title>NER Ergebnis: {name}</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f8f9fa; color: #222; padding: 40px; }}
                .ner-text {{ font-size: 1.15em; line-height: 1.7; background: #fff; padding: 24px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.07); }}
                h1 {{ color: #338022; }}
            </style>
        </head>
        <body>
            <h1>NER Ergebnis: {name}</h1>
            <div class='ner-text'>{html_text}</div>
            <div style='margin-top:30px; font-size:0.9em; color:#888;'>Generiert am {datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</div>
        </body>
        </html>
        """
        temp_dir = tempfile.gettempdir()
        filename = f"ner_result_{name.replace(' ', '_')}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        file_path = os.path.join(temp_dir, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(full_html)
        webbrowser.open('file://' + file_path)
        import streamlit as st
        st.download_button(
            label="Download HTML",
            data=full_html.encode("utf-8"),
            file_name=filename,
            mime="text/html"
        )
        st.info(f"HTML wurde im Browser geöffnet und ist gespeichert unter: {file_path}")

    def run_llm_model(self, input_value, model_path, name, output_type, timeout=60):
        with st.spinner("Processing LLM request..."):
            try:
                result = self.ollama_verbindung.query_dynamic(input_value, model_path, timeout)
                st.success("Result:")
                
                if isinstance(result, str):
                    st.write(result)
                else:
                    st.json(result)
                    
            except Exception as e:
                st.error(f"Error with the request: {e}")

    def logout(self):
        # Zeige eine schöne Logout-Seite an
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown(
                """
                <div style="text-align: center; padding: 30px; background-color: #f8f9fa; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h1 style="color: #2d6a4f;">Logout successful</h1>
                    <p style="font-size: 18px; margin: 20px 0;">You have been logged out successfully.</p>
                    <div style="width: 60px; height: 60px; margin: 20px auto; background-color: #52b788; border-radius: 50%; display: flex; justify-content: center; align-items: center;">
                        <span style="color: white; font-size: 30px;">✓</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        
        # Zurück zur Login-Seite
        import time
        with st.spinner("You will be redirected to the login page..."):
            time.sleep(1)
            # Alle Session-Variablen löschen, außer "Page"
            for key in list(st.session_state.keys()):
                if key != "Page":
                    del st.session_state[key]
            
            # Zur Login-Seite zurückkehren
            st.session_state["Page"] = "Login"
            st.rerun()

    def highlight_entities(self, text, ner_results):
        """
        Hebt erkannte Entitäten im Text farbig hervor.
        """
        # Sortiere nach Start-Index, damit die Einfügung der Tags nicht die Indizes verschiebt
        entities = []
        for ent in ner_results:
            start = ent.get("start")
            end = ent.get("end")
            label = ent.get("entity_group")
            word = ent.get("word")
            if start is not None and end is not None:
                entities.append((start, end, label, word))
        entities.sort(key=lambda x: x[0])

        # Baue den neuen Text mit HTML
        highlighted = ""
        last_idx = 0
        for start, end, label, word in entities:
            # Text vor der Entität
            highlighted += text[last_idx:start]
            # Entität farbig markieren
            color = ENTITY_COLORS.get(label, "rgba(200,200,200,0.3)")
            label_name = entity_labels.get(label, label)
            highlighted += (
                f'<span style="background-color:{color}; padding:2px 4px; border-radius:4px;" '
                f'title="{label_name}">{text[start:end]}</span>'
            )
            last_idx = end
        # Restlicher Text
        highlighted += text[last_idx:]
        return highlighted