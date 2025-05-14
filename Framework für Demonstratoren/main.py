import streamlit as st

# Seitenübersicht
st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Seite wählen", [
    "Startseite",
    "Anmeldung",
    "Asset",
    "Benutzerverwaltung",
    "FrontendGenerator",
    "OllamaVerbindung",
    "Registrierung",
    "Session"
])

# Dynamisches Routing
if page == "Startseite":
    st.title("Willkommen zum Framework für Demonstratoren")

elif page == "Anmeldung":
    from Anmeldung import *

elif page == "Asset":
    from Asset import *

elif page == "Benutzerverwaltung":
    from Benutzerverwaltung import *

elif page == "FrontendGenerator":
    from FrontendGenerator import *

elif page == "OllamaVerbindung":
    from OllamaVerbindung import *

elif page == "Registrierung":
    from Registrierung import *

elif page == "Session":
    from Session import *
