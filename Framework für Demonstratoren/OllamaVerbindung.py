import requests
import re
import os
from dotenv import load_dotenv

class OllamaVerbindung:

    def __init__(self, hf_token=None):
        load_dotenv()
        base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.ollama_url = f"{base_url}/api/generate"
        self.base_url = base_url
        self.hf_token = hf_token
        self.headers = {"Authorization": f"Bearer {hf_token}"} if hf_token else {}
        self.default_model = "phi3:3.8b"  # Kleines, schnelles Modell als Standard
        # Liste der auf dem HTW-Server verfügbaren Modelle
        self.available_models = [
            "phi3:3.8b", "phi4-mini:3.8b", "phi3.5:3.8b", 
            "qwen3:0.6b", "qwen3:4b", "gemma3:1b", "llama3:8b", 
            "deepseek-r1:7b", "deepseek-r1:8b", "qwen3:8b"
        ]
        self.large_models = [
            "magistral:24b", "phi3:14b", "phi4:14b", "qwen3:14b", 
            "deepseek-r1:14b", "qwq:32b", "deepseek-r1:32b", "qwen3:32b",
            "gemma3:12b", "aya-expanse:32b", "gemma3:27b", "llama3.1:70b", 
            "llama3.3:70b", "deepseek-r1:70b"
        ]
        self.default_timeout = 60  # Reduziert von 180 auf 60 Sekunden
        self.large_model_timeout = 120  # Reduziert von 300 auf 120 Sekunden
        self.server_available = self.check_server_availability()

    def check_server_availability(self):
        """Prüft, ob der Ollama-Server erreichbar ist"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", 
                                  verify=False, timeout=20)
            return response.status_code == 200
        except Exception:
            return False

    def query_dynamic(self, prompt: str, model_path: str, timeout: int = 0):
        # Prüfe zuerst, ob der Server überhaupt verfügbar ist
        if not self.server_available:
            return "[Error: Ollama server is not available. Please check your internet connection or server status.]"
            
        # Prüfe, ob das angeforderte Modell existiert, sonst verwende das Standard-Modell
        if not model_path.strip().startswith("http") and model_path not in self.get_ollama_models():
            return f"[Error: Model '{model_path}' not found. Using default model '{self.default_model}' instead.]"
            
        if timeout <= 0:
            if any(large_model in model_path for large_model in self.large_models):
                timeout = self.large_model_timeout
            else:
                timeout = self.default_timeout
        
        if model_path.strip().startswith("http"):
            return self._query_huggingface(prompt, model_path, timeout)
        else:
            try:
                if any(large_model in model_path for large_model in self.large_models):
                    print(f"Warning: {model_path} is a large model and may take longer (Timeout: {timeout}s)")
                
                response = self._query_ollama(prompt, model_path, timeout)
                # Entferne Denkprozess aus der Antwort
                response = self._remove_thinking(response)
                return response
            except Exception as e:
                error_msg = f"[Error with model {model_path}]: {e}"
                
                # Wenn es sich um ein großes Modell handelt, versuche ein kleineres
                if any(large_model in model_path for large_model in self.large_models):
                    try:
                        fallback_msg = f"\n\nLarge model {model_path} did not respond. Trying fallback to smaller model {self.default_model}..."
                        result = self._query_ollama(prompt, self.default_model, self.default_timeout)
                        result = self._remove_thinking(result)
                        return f"{fallback_msg}\n\n{result}"
                    except Exception as fallback_e:
                        return f"{error_msg}\nFallback failed: {fallback_e}"
                elif model_path == "llama3:8b":
                    try:
                        fallback_msg = f"\n\nTrying fallback to smaller model {self.default_model}..."
                        result = self._query_ollama(prompt, self.default_model, self.default_timeout)
                        result = self._remove_thinking(result)
                        return f"{fallback_msg}\n\n{result}"
                    except Exception as fallback_e:
                        return f"{error_msg}\nFallback failed: {fallback_e}"
                return error_msg

    def _query_ollama(self, prompt: str, model: str, timeout: int = 60):
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "hide_thinking": True
            }
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=timeout, verify=False)
            response.raise_for_status()
            return response.json().get("response", "")
        except requests.exceptions.Timeout:
            raise Exception(f"Request timed out after {timeout} seconds. Try a smaller model or increase timeout.")
        except requests.exceptions.ConnectionError:
            raise Exception("Connection error. Server might be down or unreachable.")
        except Exception as e:
            raise Exception(f"Ollama error: {e}")

    def _remove_thinking(self, text):
        # Entferne Text zwischen <think> und </think> Tags
        pattern = r'<think>.*?</think>'
        cleaned_text = re.sub(pattern, '', text, flags=re.DOTALL)
        
        # Entferne LaTeX-ähnliche Formatierungsbefehle wie \boxed{...}
        latex_pattern = r'\\boxed\{[^}]*\}'
        cleaned_text = re.sub(latex_pattern, '', cleaned_text)
        
        # Entferne weitere LaTeX-Befehle, die mit \ beginnen
        other_latex_pattern = r'\\[a-zA-Z]+(\{[^}]*\})?'
        cleaned_text = re.sub(other_latex_pattern, '', cleaned_text)
        
        return cleaned_text.strip()

    def _query_huggingface(self, prompt: str, model_url: str, timeout: int = 60):
        payload = {"inputs": prompt}
        try:
            response = requests.post(model_url, headers=self.headers, json=payload, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return f"[HF error]: {e}"

    def get_ollama_models(self):
        """Gibt eine Liste der verfügbaren Modelle zurück, sortiert nach Größe (kleine zuerst)"""
        if not self.server_available:
            return self.available_models  # Rückgabe der bekannten Modelle, wenn Server nicht erreichbar
            
        try:
            response = requests.get(f"{self.base_url}/api/tags", verify=False, timeout=10)
            response.raise_for_status()
            models = [model["name"] for model in response.json().get("models", [])]
            
            # Sortiere Modelle: Kleine zuerst, dann große
            small_models = [m for m in models if any(small in m for small in ["3.8b", "1b", "0.6b", "4b", "mini", "7b", "8b"])]
            other_models = [m for m in models if m not in small_models]
            
            return small_models + other_models
        except Exception as e:
            # Fallback zu bekannten Modellen bei Fehler
            return self.available_models
            