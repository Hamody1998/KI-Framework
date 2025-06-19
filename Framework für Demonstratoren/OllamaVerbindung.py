import requests

class OllamaVerbindung:

    def __init__(self, hf_token=None):
        self.ollama_url = "https://f2ki-h100-1.f2.htw-berlin.de:11435/api/generate"
        self.hf_token = hf_token
        self.headers = {"Authorization": f"Bearer {hf_token}"} if hf_token else {}
        # Default Modell, falls llama3:8b Probleme bereitet
        self.default_model = "phi3:3.8b"  # Kleineres Modell mit 3.8B Parametern
        # Modelle, die als "groß" gelten und einen längeren Timeout benötigen
        self.large_models = ["magistral:24b", "llama3:70b", "qwq:32b", "deepseek-r1:70b", "llama3.1:70b", "llama3.3:70b"]
        # Timeout-Werte für verschiedene Modellgrößen
        self.default_timeout = 180  # Standard-Timeout für normale Modelle
        self.large_model_timeout = 300  # Längerer Timeout für große Modelle

    def query_dynamic(self, prompt: str, model_path: str, timeout: int = 0):
        """
        Verarbeitet eine Anfrage dynamisch entweder über Hugging Face oder Ollama.
        
        Args:
            prompt: Der Eingabetext für das Modell
            model_path: Der Pfad zum Modell (HF-URL oder Ollama-Modellname)
            timeout: Timeout in Sekunden für die Anfrage (0 für automatische Auswahl)
            
        Returns:
            Die Antwort des Modells
        """
        # Bestimme den geeigneten Timeout-Wert
        if timeout <= 0:
            # Prüfe, ob es sich um ein großes Modell handelt
            if any(large_model in model_path for large_model in self.large_models):
                timeout = self.large_model_timeout
            else:
                timeout = self.default_timeout
        
        if model_path.strip().startswith("http"):
            return self._query_huggingface(prompt, model_path, timeout)
        else:
            # Versuche das angegebene Modell, falls es fehlschlägt, verwende das Default-Modell
            try:
                # Für große Modelle eine Warnung anzeigen
                if any(large_model in model_path for large_model in self.large_models):
                    print(f"Warnung: {model_path} ist ein großes Modell und kann länger dauern (Timeout: {timeout}s)")
                
                return self._query_ollama(prompt, model_path, timeout)
            except Exception as e:
                error_msg = f"[Fehler mit Modell {model_path}]: {e}"
                
                # Automatischer Fallback für große Modelle
                if any(large_model in model_path for large_model in self.large_models):
                    try:
                        fallback_msg = f"\n\nGroßes Modell {model_path} hat nicht geantwortet. Versuche Fallback auf kleineres Modell {self.default_model}..."
                        result = self._query_ollama(prompt, self.default_model, self.default_timeout)
                        return f"{fallback_msg}\n\n{result}"
                    except Exception as fallback_e:
                        return f"{error_msg}\nAuch Fallback fehlgeschlagen: {fallback_e}"
                # Fallback für llama3:8b beibehalten
                elif model_path == "llama3:8b":
                    try:
                        fallback_msg = f"\n\nVersuche Fallback auf kleineres Modell {self.default_model}..."
                        result = self._query_ollama(prompt, self.default_model, self.default_timeout)
                        return f"{fallback_msg}\n\n{result}"
                    except Exception as fallback_e:
                        return f"{error_msg}\nAuch Fallback fehlgeschlagen: {fallback_e}"
                return error_msg

    def _query_ollama(self, prompt: str, model: str, timeout: int = 60):
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=timeout, verify=False)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            raise Exception(f"Ollama-Fehler: {e}")

    def _query_huggingface(self, prompt: str, model_url: str, timeout: int = 60):
        payload = {"inputs": prompt}
        try:
            response = requests.post(model_url, headers=self.headers, json=payload, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return f"[HF-Fehler]: {e}"

    def get_ollama_models(self):
        try:
            response = requests.get("https://f2ki-h100-1.f2.htw-berlin.de:11435/api/tags", verify=False, timeout=20)
            response.raise_for_status()
            models = [model["name"] for model in response.json().get("models", [])]
            # Sortiere die Modelle nach Größe, kleinere zuerst
            small_models = [m for m in models if any(small in m for small in ["3.8b", "1b", "0.6b", "4b", "mini"])]
            other_models = [m for m in models if m not in small_models]
            return small_models + other_models
        except Exception as e:
            return [f"[Fehler beim Laden der Ollama-Modelle: {e}]"]
            