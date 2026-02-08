import os
import json
import time
from typing import List, Dict, Optional
from pathlib import Path

# Integration modules
from src.integration.notion import NotionIntegrator
from src.integration.gemini import GeminiIntegrator
from src.config_manager import config_manager
from src.logger import logger

class Engine:
    def __init__(self):
        self.running = False
        self.plugins: List[Dict[str, str]] = []
        self.notion: Optional[NotionIntegrator] = None
        self.gemini: Optional[GeminiIntegrator] = None

    def initialize(self) -> bool:
        """
        Initializes connections and loads plugins.
        Returns True if successful.
        """
        logger.info("ENGINE", "Initializing Vocal Chain Engine...")
        
        # 1. Load Plugins
        self.plugins = self._load_plugins_cache()
        if not self.plugins:
            logger.warning("ENGINE", "No plugins loaded. Please run a scan.")
        else:
            logger.info("ENGINE", f"Loaded {len(self.plugins)} plugins from cache.")

        # 2. Initialize Integrations
        try:
            self.notion = NotionIntegrator()
            if not self.notion.client:
                logger.error("ENGINE", "Notion client failed to initialize. Check your Token.")
                return False

            self.gemini = GeminiIntegrator()
            if not self.gemini.client:
                logger.error("ENGINE", "Gemini client failed to initialize. Check your API Key.")
                return False
                
            return True
        except Exception as e:
            logger.error("ENGINE", f"Initialization error: {e}")
            return False

    def _load_plugins_cache(self, path: str = "plugins.json") -> List[Dict[str, str]]:
        """Loads the list of installed plugins from the JSON file."""
        if not os.path.exists(path):
            return []
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error("ENGINE", f"Failed to load plugin cache: {e}")
            return []

    def scan_plugins(self):
        """
        Executes the PowerShell script to scan for plugins.
        """
        logger.info("ENGINE", "Starting Plugin Scan...")
        script_path = Path("scripts/Get-VstPlugins.ps1")
        
        if not script_path.exists():
            logger.error("ENGINE", f"Scanner script not found at {script_path}")
            return

        import subprocess
        try:
            # simple subprocess run
            result = subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(script_path)],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.success("ENGINE", "Scan complete.")
                # Reload cache
                self.plugins = self._load_plugins_cache()
                logger.info("ENGINE", f"Reloaded {len(self.plugins)} plugins.")
            else:
                logger.error("ENGINE", f"Scan failed: {result.stderr}")
                
        except Exception as e:
            logger.error("ENGINE", f"Error executing scanner: {e}")

    def process_loop(self):
        """
        Main processing loop. Checks for requests and processes them.
        """
        if not self.notion or not self.gemini:
            logger.error("ENGINE", "Integrations not ready. Cannot start loop.")
            return

        self.running = True
        logger.info("ENGINE", "started processing loop.")

        while self.running:
            try:
                self._process_cycle()
                
                # Sleep between cycles (e.g. 5 seconds)
                # In a real event loop we might want non-blocking sleep, 
                # but for this simple thread loop 5s is fine.
                for _ in range(50): 
                    if not self.running: break
                    time.sleep(0.1)
                    
            except Exception as e:
                logger.error("ENGINE", f"Error in process loop: {e}")
                time.sleep(5)

        logger.info("ENGINE", "Processing loop stopped.")

    def _process_cycle(self):
        # Check for Pending Requests
        requests = self.notion.get_pending_requests()
        
        if not requests:
            # Silent heartbeat or debug log only?
            # logger.info("ENGINE", "No new requests.") 
            return

        logger.info("ENGINE", f"Found {len(requests)} pending requests.")

        for req_page in requests:
            if not self.running: break
            
            request_data = self.notion.parse_request_item(req_page)
            if not request_data:
                continue
                
            req_name = request_data.get('name', 'Unnamed Request')
            logger.info("ENGINE", f"Processing Request: {req_name}")
            
            # Mark as Processing
            self.notion.update_request_status(request_data['id'], "Processing")
            
            # Explain Logic (LLM)
            chain = self.gemini.generate_mixing_chain(request_data, self.plugins)
            
            if not chain:
                logger.error("ENGINE", "Failed to generate chain via Gemini.")
                self.notion.update_request_status(request_data['id'], "Error")
                continue
                
            # Write Results
            logger.info("ENGINE", f"Generated {len(chain)} steps. Writing to Notion...")
            for i, step in enumerate(chain, 1):
                self.notion.create_chain_entry(req_name, i, step)
                
            # Finalize
            self.notion.update_request_status(request_data['id'], "Done")
            logger.success("ENGINE", f"Completed Request: {req_name}")

    def stop(self):
        self.running = False

# Global Engine Instance
engine = Engine()

if __name__ == "__main__":
    if engine.initialize():
        engine.process_loop()
