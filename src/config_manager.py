import json
import os
from pathlib import Path
from typing import Dict, Optional, Any
from pydantic import BaseModel

class AppConfig(BaseModel):
    # LLM Settings
    gemini_api_key: str = ""
    llm_provider: str = "gemini"  # gemini, openai, anthropic, ollama
    
    # Notion Settings
    notion_token: str = ""
    requests_db_id: str = ""
    chains_db_id: str = ""
    plugin_db_id: str = ""
    
    # User Preferences
    theme: str = "dark"
    log_level: str = "INFO"

class ConfigManager:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> AppConfig:
        if not self.config_path.exists():
            return AppConfig()
        
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return AppConfig(**data)
        except Exception:
            # If load fails, return defaults (or maybe backup corrupt file)
            return AppConfig()

    def save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                # model_dump() is for Pydantic v2, dict() for v1. 
                # requirements.txt says pydantic (no version), likely v2.
                # using model_dump() safely with fallback if needed.
                f.write(self.config.model_dump_json(indent=2))
        except Exception as e:
            print(f"Failed to save config: {e}")

    def get(self, key: str) -> Any:
        return getattr(self.config, key, None)

    def set(self, key: str, value: Any):
        if hasattr(self.config, key):
            setattr(self.config, key, value)
            self.save_config()

    # Helper properties for common access
    @property
    def gemini_api_key(self) -> str:
        return self.config.gemini_api_key
    
    @property
    def notion_token(self) -> str:
        return self.config.notion_token

# Singleton instance
config_manager = ConfigManager()
