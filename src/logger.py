from rich.console import Console
from rich.theme import Theme
from datetime import datetime
from typing import Callable, List

# Custom theme for consistent colors
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "timestamp": "dim white"
})

class Logger:
    def __init__(self):
        self.console = Console(theme=custom_theme)
        self.callbacks: List[Callable[[str, str], None]] = []

    def _log(self, level: str, component: str, message: str, style: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        # Format: [12:00:00] [COMPONENT] Message
        formatted_message = f"[{timestamp}] [{component}] {message}"
        
        # Print to console with rich styling
        # We construct a Text object implicitly via rich markup syntax or explicit style
        self.console.print(formatted_message, style=style)
        
        # Notify callbacks (for UI WebSocket)
        # We strip the rich styling for simpler WebSocket transmission if needed, 
        # but for now sending the raw string is fine. The UI might want JSON later.
        for callback in self.callbacks:
            try:
                callback(level, formatted_message)
            except Exception:
                pass

    def info(self, component: str, message: str):
        self._log("INFO", component, message, "info")

    def warning(self, component: str, message: str):
        self._log("WARNING", component, message, "warning")

    def error(self, component: str, message: str):
        self._log("ERROR", component, message, "error")

    def success(self, component: str, message: str):
        self._log("SUCCESS", component, message, "success")

    def add_callback(self, callback: Callable[[str, str], None]):
        self.callbacks.append(callback)

# Singleton instance
logger = Logger()
