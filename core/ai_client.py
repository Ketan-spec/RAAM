import requests

class AIClient:
    def __init__(self, model="llama3.2:1b", url="http://localhost:11434/api/chat"):
        self.model = model
        self.url = url
        
    def generate_response(self, prompt, system_prompt=None):
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
                
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "num_predict": 60  # Cap output tokens for 150 char limit
                }
            }
            
            response = requests.post(self.url, json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "Error: No response").strip()
        except requests.exceptions.RequestException as e:
            return f"Error communicating with local AI model: {e}"
