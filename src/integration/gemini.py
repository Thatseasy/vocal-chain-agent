import json
from typing import List, Dict
from google import genai
from dataclasses import dataclass
from src.config_manager import config_manager
from src.logger import logger

@dataclass
class VocalChainStep:
    step_name: str
    plugin: str
    settings: str
    why: str

class GeminiIntegrator:
    def __init__(self):
        self.api_key = config_manager.gemini_api_key
        if not self.api_key:
            logger.warning("GEMINI", "GEMINI_API_KEY not found in configuration.")
            self.client = None
        else:
            self.client = genai.Client(api_key=self.api_key)
            self.model_name = "gemini-2.0-flash-exp"

    def generate_mixing_chain(self, request_data: Dict[str, str], available_plugins: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Generates a vocal mixing chain based on the user request and available plugins.
        """
        if not self.client:
            logger.error("GEMINI", "Client not initialized. Cannot generate chain.")
            return []

        # Prepare the prompt context
        genre = request_data.get("genre", "General")
        vibe = request_data.get("vibe", "Clean and Polished")
        
        # Simplify plugin list for token efficiency
        plugin_list_str = "\n".join([f"- {p.get('name')} ({p.get('category', 'Unknown')})" for p in available_plugins])

        prompt = f"""
        You are a World-Class Audio Mixing Engineer (Grammy Award Winner).
        Your goal is to create the PERFECT vocal processing chain for a specific artist request.
        
        **User Request:**
        - Genre: {genre}
        - Vibe/Description: {vibe}
        
        **Constraints:**
        1. You may ONLY use plugins from the "Available Plugins" list below. Do not hallucinate plugins.
        2. If a specific tool isn't available, use the best alternative from the list (e.g. use a stock EQ if Pro-Q 3 isn't there).
        3. The chain must be logical (e.g., Tune -> EQ -> Comp -> Saturation -> Effects).
        4. Provide specific, actionable settings for each plugin.
        
        **Available Plugins:**
        {plugin_list_str}
        
        **Output Format (JSON Array):**
        [
            {{
                "step_name": "1. Corrective EQ", 
                "plugin": "Name of Plugin", 
                "settings": "High pass at 120Hz...", 
                "why": "Reason for this step"
            }},
            ...
        ]
        """

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config={
                    "response_mime_type": "application/json"
                }
            )
            
            data = json.loads(response.text)
            
            # Ensure it's a list
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and "chain" in data:
                return data["chain"]
            else:
                logger.error("GEMINI", f"Unexpected JSON structure from Gemini: {data}")
                return []
                
        except Exception as e:
            logger.error("GEMINI", f"Error calling Gemini or parsing response: {e}")
            return []

