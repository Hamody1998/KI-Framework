import streamlit as st
import io
from fpdf import FPDF
from huggingface_hub import HfApi
from transformers.pipelines import pipeline
import Datenbank
from OllamaVerbindung import OllamaVerbindung
import datetime
import json
import tempfile
import os
import webbrowser
import uuid
from PIL import Image
import re
import time
import requests
import pandas as pd

class KIExpertInterface:

    def __init__(self, user_id, user_first_name, user_last_name):
        self.hf_api = HfApi()
        self.ollama_verbindung = OllamaVerbindung()
        self.user_id = user_id
        self.user_first_name = user_first_name
        self.user_last_name = user_last_name
        self.chat_verlauf = []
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
        
        /* HTW-Logo in der Seitenleiste */
        .sidebar-logo {
            padding: 10px 0;
            margin-bottom: 20px;
            text-align: center;
        }
        
        /* Für saubere Trennung unter dem Logo */
        .logo-divider {
            border-bottom: 2px solid rgba(255, 255, 255, 0.3);
            margin: 15px 0;
        }
        </style>
        """, unsafe_allow_html=True)

    def sidebar(self):
        # HTW-Logo als Base64-String hinzufügen
        htw_logo_base64 = "iVBORw0KGgoAAAANSUhEUgAAAOEAAADhCAMAAAAJbSJIAAAAgVBMVEX///8AAADw8PD8/PzX19eioqLLy8v5+fnd3d15eXnCwsLa2tqysrLo6Ojl5eXh4eFQUFBPT09JSUlxcXFsbGxMTEyEhIQzMzNTU1NOTk4vLy8XFxcpKSkMDAwICAgcHBx+fn5mZmZvb28+Pj4nJycTExMEBATg4OCfn59ISEgYGBh2dnaAgIBVj3WMAAAEKUlEQVR4nO2da3uiOhCGQyKExIImqFcUBUVsvb7/29xJSSg2A0my55xzzv3gPSfKkGR2U1NBEARBEEQBEEQBEEQBEEQBEEQBEH4a0I0Xl6gZXVeHyqf4/EwDqvRz+sP43g0wz7P60+lcI5HYwzTqH5f/g4fozOqPzS/h+PwmOqPzc/hM/QG9YflB/gMvZP6g/ID/Ey/qf5g/B4+Q29Uf8A/wt+oP6h/gS+wS1R/UP8Cn2G3qD6oP8DX2LXqDyA/hMewW1SfwGf4P6l/gf8Gj2G3qT+AP8M7qH+BP8A7qX+Bf8DXU/+g/gS+wY/p9B9Af4BvUW8/oP4AvsFvUP0B/gF9it6g/gD/Db1B/EH+C36D+AP8Af4f+oP4Gv8AfpD+AL7Bf2h/AH+C/pD+gL7BL1B/AF+i/pD+gL8GfpD+AL8EfpD+gL8Efqj+gP8Efqj+gP8Efqj+gP8Efqj+gP8Efqj+gP8Efrj+gP8Efpz+gL8Efpz+gL8Efpz+gL8Efpz+gL8Efpz+gL8EfrL+gP8EfrL+gP8EfrL+gP8EfrL+gP8EfrL+gP8Ev319Qf4Jfrr6w/wS/TX1x/gl+ivrz/BL9FfX3+CX6K/vv4Av0R/ff0Bfo/+gv4A/0d/QX8A/0d/QX8A/0d/QX8A/0d/QX8A/5c+CfqD+Fv0p1B/UL+D36T6Q/1p+E2qP9Sfwfep/lB/F79H9Yf6x/ALVH+oP4cv0f2h/iR8g+oP9SfgLaj+UH8BX0f1h/p7+DqqP9SfwNVUf6g/htej+kP9PfyG6g/15/A9VH+ov4ivofpD/QkU9d+/v/8EiveP548f4vE4xPMEeTwgEsdjcY/HEfGv4vGex3OIRhD5/4l4L454PEI8nsc8HkV8+hDPE/G+8tDPE/F+E+L5LMTzxXg/HvH8IMLzYfG+H/H8EMLz+/B+FvL5KMLz6/F+JvL5EMLzO+J9KPL5CMRzxftQ5PNAxPNF9A+RfATiecL9J8LzXfT/EMLzRdg/8vkg4vmA7B8Z8vkh4vlw3Y+QfASx/M4O+WQQzF+E/CMZ8vmQYf4Y9I+UIf4A/SPlz3956Q/xj/SX8Efs/yn9CfyW3H/S/hL+if0/bX8J/5T9PyN/Cb+n9v+U/SV8g/t/2v4S/pHu/5H9JXxH6/8x/SV8j9b/w/SX8DXa/z/SnyAQRcH/H+lPIIIgCIIgCIIgCIIgCIIgCILw/+0P6T85k0M/b9AAAAAASUVORK5CYII="
        
        # Logo mit HTW-Farbe in der Sidebar anzeigen
        st.sidebar.markdown(
            f"""
            <div class="sidebar-logo">
                <img src="data:image/png;base64,{htw_logo_base64}" width="100%">
                <div class="logo-divider"></div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.sidebar.title("Welcome")
        st.sidebar.write("Logged in as Expert")

        if st.sidebar.button("Dashboard"):
            st.session_state.seite = "dashboard"
        if st.sidebar.button("Add an asset"):
            st.session_state.seite = "add"
        if st.sidebar.button("Edit an asset"):
            st.session_state.seite = "edit"
        if st.sidebar.button("Delete an asset"):
            st.session_state.seite = "delete"
        st.sidebar.markdown("""<hr style="margin:10px 0; border-color: rgba(255,255,255,0.3);">""", unsafe_allow_html=True)
        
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
        elif seite == "edit":
            self.edit_asset()
        elif seite == "delete":
            self.delete_asset()

    def show_model_interface(self, model):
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
            <p><strong>Field:</strong> {profession or 'Unattended'}</p>
            <p><strong>Description:</strong> {description or 'No description available'}</p>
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
                        self.run_llm_model(input_value, hf_path, name, output_type)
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
                st.caption("The asset type is automatically recognized based on the model.")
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
                            
                            # Automatisch den Asset-Typ basierend auf dem Pipeline-Tag setzen
                            asset_type = asset_type_map.get(pipeline_tag, "Other")
                            st.success(f"Model type automatically recognized: {asset_type}")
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
                        st.session_state.get("email", "expert@demo.de"),
                        description
                    )
                    st.success(f"Model '{model_id}' successfully added as type '{asset_type}'.")
                except Exception as e:
                    st.error(f"Error saving the model: {e}")

    def edit_asset(self):
        st.title("Edit an Asset")
        
        # Asset-Name eingeben
        edit_name = st.text_input("Enter model name to edit")
        
        # Suchen-Button
        search_clicked = st.button("Search")
        
        # Speichern der Suche im Session-State, damit sie nach Form-Rerender nicht verloren geht
        if search_clicked and edit_name:
            st.session_state.edit_asset_name = edit_name
        
        # Asset suchen und Form anzeigen, wenn ein Asset gefunden wurde
        if 'edit_asset_name' in st.session_state and st.session_state.edit_asset_name:
            # Asset suchen
            asset = Datenbank.get_asset_by_name(st.session_state.edit_asset_name)
            
            if asset:
                st.success(f"Asset '{st.session_state.edit_asset_name}' found. You can edit it below.")
                
                # Asset-Daten extrahieren
                asset_id, asset_name, hf_path, asset_type, input_type, output_type, profession, creator_email, description = asset
                
                # Schlüssel für Form-Session-State erstellen
                form_key = f"edit_form_{asset_id}"
                
                # Formular zum Bearbeiten anzeigen
                with st.form(key=form_key):
                    # Nicht editierbare Felder
                    st.text_input("Asset ID", value=asset_id, disabled=True)
                    new_asset_name = st.text_input("Asset Name", value=asset_name)
                    st.text_input("Creator Email", value=creator_email, disabled=True)
                    
                    # Modellquelle bestimmen
                    is_ollama = False
                    hf_path_str = str(hf_path or "")  # Konvertiere zu String und behandle None als leeren String
                    is_ollama = "/" not in hf_path_str
                    model_source = "Ollama Server" if is_ollama else "Hugging Face"
                    st.text_input("Model Source", value=model_source, disabled=True)
                    
                    # Für Hugging Face oder Ollama spezifische Eingabefelder
                    ollama_models = self.ollama_verbindung.get_ollama_models() if is_ollama else []
                    
                    if is_ollama:
                        # Ollama-Modell
                        try:
                            ollama_index = ollama_models.index(hf_path)
                        except ValueError:
                            ollama_index = 0
                            
                        new_hf_path = st.selectbox("Ollama model", ollama_models, index=ollama_index)
                        new_asset_type = st.selectbox("Model Type", ["LLM", "NER"], 
                                                 index=["LLM", "NER"].index(asset_type) if asset_type in ["LLM", "NER"] else 0)
                    else:
                        # Hugging Face Modell
                        new_hf_path = st.text_input("Hugging Face Path", value=hf_path)
                        st.caption("You can change the Hugging Face path. The asset type can be automatically recognized.")
                        
                        # Aktueller Asset-Typ anzeigen
                        model_types = ["NER", "LLM", "Classifier", "Translation", "Other"]
                        try:
                            type_index = model_types.index(asset_type)
                        except ValueError:
                            type_index = 4  # "Other"
                            
                        new_asset_type = st.selectbox("Model Type", model_types, index=type_index, 
                                                 help="You can change the model type manually or let it be automatically recognized")
                        
                        # Automatische Erkennung Option
                        auto_detect = st.checkbox("Model type automatically recognized", value=False)
                        if auto_detect:
                            st.info("When saving, the model type is automatically recognized")
                    
                    # Gemeinsame Felder
                    new_input_type = st.selectbox("Input Type", ["Text input", "Drag and Drop"], 
                                             index=["Text input", "Drag and Drop"].index(input_type) if input_type in ["Text input", "Drag and Drop"] else 0)
                    new_output_type = st.selectbox("Output Type", ["Text Output", "PDF", "HTML"], 
                                              index=["Text Output", "PDF", "HTML"].index(output_type) if output_type in ["Text Output", "PDF", "HTML"] else 0)
                    new_profession = st.text_input("Profession", value=profession or "")
                    new_description = st.text_area("Description", value=description or "", height=150)
                    
                    # Speichern-Button
                    submitted = st.form_submit_button("Save Changes")
                    
                    if submitted:
                        st.info("Form submitted - processing begins...")
                        
                        try:
                            # Hugging Face Modelltyp automatisch erkennen, falls gewünscht
                            if not is_ollama and auto_detect and "/" in str(new_hf_path or ""):
                                clean_hf_path = str(new_hf_path or "").replace("https://huggingface.co/", "").strip("/")
                                st.caption(f"Detected Hugging Face model ID: {clean_hf_path}")
                                
                                try:
                                    model_info = self.hf_api.model_info(clean_hf_path)
                                    pipeline_tag = model_info.pipeline_tag or "unknown"
                                    
                                    asset_type_map = {
                                        "ner": "NER",
                                        "text-classification": "Classifier",
                                        "text2text-generation": "LLM",
                                        "text-generation": "LLM",
                                        "translation": "Translation"
                                    }
                                    
                                    # Automatisch den Asset-Typ basierend auf dem Pipeline-Tag setzen
                                    new_asset_type = asset_type_map.get(pipeline_tag, "Other")
                                    st.success(f"Model type automatically recognized: {new_asset_type}")
                                except Exception as e:
                                    st.error(f"Hugging Face model not found or access denied: {e}")
                            
                            # Debug-Informationen zur Überprüfung der Formulardaten
                            st.info(f"Form values before processing:")
                            st.info(f"Asset-Name: '{asset_name}' -> '{new_asset_name}'")
                            st.info(f"HF-Pfad: '{hf_path}' -> '{new_hf_path}'")
                            st.info(f"Asset-Typ: '{asset_type}' -> '{new_asset_type}'")
                            st.info(f"Input-Typ: '{input_type}' -> '{new_input_type}'")
                            st.info(f"Output-Typ: '{output_type}' -> '{new_output_type}'")
                            st.info(f"Profession: '{profession}' -> '{new_profession}'")
                            st.info(f"Description: '{description}' -> '{new_description}'")
                            
                            # Asset aktualisieren
                            # Falls der Asset-Name geändert wurde, muss das alte Asset gelöscht und ein neues erstellt werden
                            if new_asset_name != asset_name:
                                # Altes Asset löschen
                                Datenbank.delete_asset_by_name(asset_name)
                                
                                # Neues Asset erstellen
                                try:
                                    Datenbank.add_asset(
                                        new_asset_name,
                                        new_hf_path,
                                        new_asset_type,
                                        new_input_type,
                                        new_output_type,
                                        new_profession,
                                        creator_email,
                                        new_description
                                    )
                                    st.session_state.edit_asset_name = new_asset_name  # Update des Session-State
                                    st.success(f"Asset renamed and updated from '{asset_name}' to '{new_asset_name}'.")
                                    # Formular zurücksetzen, um neu zu laden
                                    st.rerun()
                                except Exception as add_error:
                                    st.error(f"Error creating new asset: {add_error}")
                                    st.error(f"Error details: {type(add_error).__name__}")
                                    # Versuche das ursprüngliche Asset wiederherzustellen
                                    try:
                                        Datenbank.add_asset(
                                            asset_name,
                                            hf_path,
                                            asset_type,
                                            input_type,
                                            output_type,
                                            profession,
                                            creator_email,
                                            description
                                        )
                                        st.warning("Original asset restored after error.")
                                    except:
                                        st.error("Could not restore original asset. Data may be lost.")
                            else:
                                # Vorhandenes Asset aktualisieren
                                try:
                                    st.info(f"Start update of the asset '{asset_name}'...")
                                    
                                    result = Datenbank.edit_asset_by_name(
                                        asset_name,
                                        new_hf_path,
                                        new_asset_type,
                                        new_input_type,
                                        new_output_type,
                                        new_profession,
                                        new_description
                                    )
                                    
                                    st.info(f"Update completed. Result: {result}")
                                    
                                    # Nach dem Update das Asset aus der Datenbank neu laden und anzeigen
                                    updated_asset = Datenbank.get_asset_by_name(asset_name)
                                    if updated_asset:
                                        st.info(f"Debug - asset after update: {updated_asset}")
                                        st.success(f"Asset '{asset_name}' was successfully updated.")
                                        # Formular zurücksetzen, um neu zu laden
                                        st.rerun()
                                    else:
                                        st.error(f"Debug - asset not found after update!")
                                        st.error("Failed to update the asset. Please try again.")
                                except Exception as edit_error:
                                    st.error(f"Error updating asset: {edit_error}")
                                    st.error(f"Error details: {type(edit_error).__name__}")
                                    st.error(f"Error details: {str(edit_error)}")
                                    import traceback
                                    st.error(f"Stack trace: {traceback.format_exc()}")
                        except Exception as e:
                            st.error(f"Error updating the model: {e}")
                            st.error(f"Error type: {type(e).__name__}")
                            st.error(f"Error details: {str(e)}")
                            import traceback
                            st.error(f"Stack trace: {traceback.format_exc()}")
                
                # Zurücksetzen-Button außerhalb des Formulars
                if st.button("Clear Search", key="clear_edit_search"):
                    if "edit_asset_name" in st.session_state:
                        del st.session_state.edit_asset_name
                    st.rerun()
            else:
                st.error(f"No asset found with name '{st.session_state.edit_asset_name}'.")
                # Zurücksetzen-Button
                if st.button("Clear Search", key="clear_failed_search"):
                    if "edit_asset_name" in st.session_state:
                        del st.session_state.edit_asset_name
                    st.rerun()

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
                self.display_ner_table(result, name)
                
                # Generate PDF if requested
                if output_type == "PDF":
                    self.generate_ner_pdf(result, name)
                    
            except Exception as e:
                st.error(f"Error with the NER model: {e}")
                st.code(str(e))

    def run_llm_model(self, input_value, model_path, name, output_type, timeout=None):
        # Automatische Timeout-Bestimmung basierend auf der Modellgröße
        if timeout is None:
            # Prüfe, ob es sich um ein großes Modell handelt
            large_model_keywords = ["llama3:70b", "mixtral", "llama2:70b", "claude", "gpt4", "gpt-4"]
            is_large_model = any(keyword in model_path.lower() for keyword in large_model_keywords)
            
            # Setze Timeout basierend auf Modellgröße
            timeout = 300 if is_large_model else 180  # 5 Minuten für große Modelle, 3 Minuten für kleinere
        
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
            # Erstelle eine vollständige HTML-Seite
            if isinstance(result, str):
                # Erstelle den HTML-Inhalt mit schönem Styling
                full_html = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ergebnis von {name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f9f9f9;
        }}
        .container {{
            background-color: #fff;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            padding: 30px;
            margin-bottom: 30px;
        }}
        header {{
            border-bottom: 2px solid #338022;
            margin-bottom: 20px;
            padding-bottom: 10px;
        }}
        h1 {{
            color: #338022;
            margin-top: 0;
        }}
        .result-container {{
            background-color: #f8f9fa;
            border-left: 5px solid #338022;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        pre {{
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            background-color: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        footer {{
            margin-top: 30px;
            text-align: center;
            font-size: 0.8em;
            color: #666;
        }}
        .timestamp {{
            font-style: italic;
            color: #777;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Ergebnis von {name}</h1>
            <p class="timestamp">Generiert am {datetime.datetime.now().strftime('%d.%m.%Y um %H:%M:%S')}</p>
        </header>
        
        <div class="result-container">
            <h2>Antwort:</h2>
            <pre>{result}</pre>
        </div>
        
        <footer>
            <p>Generiert mit dem KI-Modell: {name}</p>
        </footer>
    </div>
</body>
</html>
"""
            else:
                # Für JSON oder andere strukturierte Daten
                try:
                    result_json = json.dumps(result, indent=2) if not isinstance(result, str) else result
                except:
                    result_json = str(result)
                
                full_html = f"""<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ergebnis von {name}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f9f9f9;
        }}
        .container {{
            background-color: #fff;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            padding: 30px;
            margin-bottom: 30px;
        }}
        header {{
            border-bottom: 2px solid #338022;
            margin-bottom: 20px;
            padding-bottom: 10px;
        }}
        h1 {{
            color: #338022;
            margin-top: 0;
        }}
        .result-container {{
            background-color: #f8f9fa;
            border-left: 5px solid #338022;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        pre {{
            white-space: pre-wrap;
            font-family: 'Courier New', monospace;
            background-color: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        footer {{
            margin-top: 30px;
            text-align: center;
            font-size: 0.8em;
            color: #666;
        }}
        .timestamp {{
            font-style: italic;
            color: #777;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Ergebnis von {name}</h1>
            <p class="timestamp">Generiert am {datetime.datetime.now().strftime('%d.%m.%Y um %H:%M:%S')}</p>
        </header>
        
        <div class="result-container">
            <h2>Strukturierte Daten:</h2>
            <pre>{result_json}</pre>
        </div>
        
        <footer>
            <p>Generiert mit dem KI-Modell: {name}</p>
        </footer>
    </div>
</body>
</html>
"""

            # HTML in Streamlit anzeigen (eine vereinfachte Version)
            preview_html = f"""
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 5px solid #338022; margin: 10px 0;">
                <h3 style="color: #338022; margin-top: 0;">Result of {name}</h3>
                <div style="background-color: white; padding: 15px; border-radius: 5px; border: 1px solid #e0e0e0;">
                    <pre style="white-space: pre-wrap; font-family: 'Courier New', monospace; margin: 0;">{result if isinstance(result, str) else json.dumps(result, indent=2) if not isinstance(result, str) else str(result)}</pre>
                </div>
                <div style="text-align: right; margin-top: 10px; font-size: 0.8em; color: #666;">
                    Generated with KI-Model: {name}
                </div>
            </div>
            """
            st.markdown(preview_html, unsafe_allow_html=True)
            
            # HTML-Datei erstellen und im Browser öffnen
            # Erstelle einen eindeutigen Dateinamen mit UUID
            unique_id = uuid.uuid4().hex[:8]
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"result_{name.replace(' ', '_')}_{timestamp}_{unique_id}.html"
            
            # Verwende das temporäre Verzeichnis des Betriebssystems
            temp_dir = tempfile.gettempdir()
            file_path = os.path.join(temp_dir, filename)
            
            # Schreibe HTML in die Datei
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(full_html)
            
            # Öffne die Datei im Standardbrowser
            webbrowser.open('file://' + file_path)
            
            # HTML zum Download anbieten
            html_bytes = full_html.encode()
            st.download_button(
                label="Download HTML",
                data=html_bytes,
                file_name=filename,
                mime="text/html"
            )
            
            # Zeige den Pfad zur HTML-Datei an
            st.info(f"HTML file was automatically opened in the browser and is saved here: {file_path}")
            
        except Exception as e:
            st.error(f"HTML display error: {e}")
            st.write(result)  # Fallback zur einfachen Anzeige

    def convert_juraner_to_table(self, ner_results):
        """
        Konvertiert JuraNER-Ergebnisse in eine flache Tabelle (jede Entity eine Zeile)
        """
        rows = []
        entity_mapping = {
            'PER': 'PERSON',
            'GRT': 'COURT', 
            'GS': 'LAW',
            'ST': 'LOCATION',
            'INN': 'COURT',
            'RR': 'PERSON',
            'AN': 'PERSON',
            'DATE': 'DATE'
        }
        for item in ner_results:
            if isinstance(item, dict):
                entity_group = item.get('entity_group', '')
                word = item.get('word', '')
                score = item.get('score', 0)
                # Score konvertieren
                if hasattr(score, 'item'):
                    score = score.item()
                elif isinstance(score, str):
                    try:
                        if 'np.float32(' in score:
                            score = float(score.split('(')[1].split(')')[0])
                        else:
                            score = float(score)
                    except:
                        score = 0.0
                mapped_type = entity_mapping.get(entity_group, entity_group)
                rows.append({
                    'TYPE': mapped_type,
                    'VALUE': word,
                    'SCORE': round(score, 3)
                })
        import pandas as pd
        df = pd.DataFrame(rows)
        return df

    def display_ner_table(self, ner_results, model_name):
        """
        Zeigt NER-Ergebnisse als klassische Tabelle an
        """
        try:
            df = self.convert_juraner_to_table(ner_results)
            st.subheader("📊 NER-Tabelle")
            st.dataframe(df, use_container_width=True)
            csv = df.to_csv(index=False, encoding='utf-8-sig')
            st.download_button(
                label="📥 Download als CSV",
                data=csv,
                file_name=f"juraner_results_{model_name}.csv",
                mime="text/csv"
            )
            return df
        except Exception as e:
            st.error(f"Fehler beim Erstellen der Tabelle: {e}")
            return None

if __name__ == "__main__":
    # For testing purposes, we can run the interface with dummy data
    interface = KIExpertInterface(user_id="test_user", user_first_name="Test", user_last_name="User")