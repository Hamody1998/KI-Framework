import requests
import re

class OllamaVerbindung:

    def __init__(self, hf_token=None):
        self.ollama_url = "https://f2ki-h100-1.f2.htw-berlin.de:11435/api/generate"
        self.hf_token = hf_token
        self.headers = {"Authorization": f"Bearer {hf_token}"} if hf_token else {}
        self.default_model = "phi3:3.8b"
        self.large_models = ["magistral:24b", "llama3:70b", "qwq:32b", "deepseek-r1:70b", "llama3.1:70b", "llama3.3:70b"]
        self.default_timeout = 180
        self.large_model_timeout = 300

    def query_dynamic(self, prompt: str, model_path: str, timeout: int = 0):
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
        try:
            response = requests.get("https://f2ki-h100-1.f2.htw-berlin.de:11435/api/tags", verify=False, timeout=20)
            response.raise_for_status()
            models = [model["name"] for model in response.json().get("models", [])]
            small_models = [m for m in models if any(small in m for small in ["3.8b", "1b", "0.6b", "4b", "mini"])]
            other_models = [m for m in models if m not in small_models]
            return small_models + other_models
        except Exception as e:
            return [f"[Error loading Ollama models: {e}]"]
            