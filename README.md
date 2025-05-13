# Framework für Demonstratoren in der KI-Werkstatt (HTW)

Dieses Projekt ist eine webbasierte Plattform zur juristischen Textanalyse. Der Fokus liegt auf der Extraktion benannter Entitäten (Named Entity Recognition, NER) aus juristischen Dokumenten. Die Zielgruppen sind juristische Fachpersonen, Studierende und Forschende.

## 📌 Funktionen

### Frontend
- Texteingabe durch Nutzer:innen
- Konfiguration der Analyse
- Anzeige der Analyseergebnisse

### Backend-Logik (Assets)
- Verarbeitung von Nutzeranfragen
- Zugriff auf Analyseergebnisse
- Datenbankkommunikation
- Anbindung an Ollama-Server

### Datenbank
- Speicherung von Assets, Nutzer-Uploads, Nutzerdaten und Analyseergebnissen
- Umsetzung über SQLite

### Externe Module
- HTW-Ollama-Server zur Nutzung von LLMs
- Hugging Face API (v1, JSON, UTF-8)



## ⚙️ Technologiestack

- **Frontend**: Eingabemaske, Ergebnisanzeige, Formular-Generator
- **Backend**: Verarbeitungsschnittstelle, Asset-Verwaltung
- **Datenbank**: SQLite
- **Externe APIs**: Hugging Face API, Ollama REST API
- **Schnittstellen**: JSON (UTF-8)


## 📝 Lizenz

Dieses Projekt verwendet die **MIT-Lizenz**. Sie erlaubt:
- Nutzung und Veränderung der Software
- Verwendung in privaten und kommerziellen Projekten
- Kompatibilität mit anderen Open-Source-Komponenten

## 👤 Autoren

- **Ahmad Amairy** – 
- **Mohamad Shwish** – 
