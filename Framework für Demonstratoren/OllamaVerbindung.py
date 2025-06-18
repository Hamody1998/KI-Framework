import requests

class OllamaVerbindung:

    def __init__(self, hf_token=None):
        self.ollama_url = "http://htw-ollama.berlin:11434/api/generate"
        self.hf_token = hf_token
        self.headers = {"Authorization": f"Bearer {hf_token}"} if hf_token else {}

    def query_dynamic(self, prompt: str, model_path: str):
        if model_path.strip().startswith("http"):
            return self._query_huggingface(prompt, model_path)
        else:
            return self._query_ollama(prompt, model_path)

    def _query_ollama(self, prompt: str, model: str):
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=10)
            response.raise_for_status()
            return response.json().get("response", "")
        except Exception as e:
            return f"[Ollama-Fehler]: {e}"

    def _query_huggingface(self, prompt: str, model_url: str):
        payload = {"inputs": prompt}
        try:
            response = requests.post(model_url, headers=self.headers, json=payload, timeout=15)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return f"[HF-Fehler]: {e}"

    def get_ollama_models(self):
        try:
            response = requests.get("http://htw-ollama.berlin:11434/api/tags")
            response.raise_for_status()
            return [model["name"] for model in response.json().get("models", [])]
        except Exception as e:
            return [f"[Fehler beim Laden der Ollama-Modelle: {e}]"]
            