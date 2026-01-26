import os
import json
import logging
from dotenv import load_dotenv
from typing import List, Dict

# Integration modules
from integration.notion import NotionIntegrator
from integration.gemini import GeminiIntegrator

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("VocalChainEngine")

# Load Env
load_dotenv()

def load_plugins_cache(path: str = "plugins.json") -> List[Dict[str, str]]:
    """Loads the list of installed plugins from the JSON file."""
    if not os.path.exists(path):
        logger.warning(f"Plugin cache not found at {path}. run 'Get-VstPlugins.ps1' first.")
        return []
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load plugin cache: {e}")
        return []

def main():
    logger.info("🚀 Starting Vocal Chain Engine...")
    
    # 1. Initialize Integrations
    notion = NotionIntegrator()
    gemini = GeminiIntegrator()
    
    # 2. Load Plugins
    plugins = load_plugins_cache()
    if not plugins:
        logger.warning("No plugins loaded. Using fallback behavior (or might fail).")
    else:
        logger.info(f"Loaded {len(plugins)} plugins from cache.")

    # 3. Check for Pending Requests
    requests = notion.get_pending_requests()
    logger.info(f"Found {len(requests)} pending requests.")
    
    if not requests:
        logger.info("No work to do. Exiting.")
        return

    # 4. Process Each Request
    for req_page in requests:
        request_data = notion.parse_request_item(req_page)
        if not request_data:
            continue
            
        req_name = request_data.get('name', 'Unnamed Request')
        logger.info(f"Processing Request: {req_name} ({request_data.get('genre')} - {request_data.get('vibe')})")
        
        # Mark as Processing
        notion.update_request_status(request_data['id'], "Processing")
        
        # Explain Logic (LLM)
        chain = gemini.generate_mixing_chain(request_data, plugins)
        
        if not chain:
            logger.error("Failed to generate chain via Gemini.")
            notion.update_request_status(request_data['id'], "Error")
            continue
            
        # Write Results
        logger.info(f"Generated {len(chain)} steps. Writing to Notion...")
        for i, step in enumerate(chain, 1):
            notion.create_chain_entry(req_name, i, step)
            
        # Finalize
        notion.update_request_status(request_data['id'], "Done")
        logger.info(f"✅ Completed Request: {req_name}")

    logger.info("All tasks finished.")

if __name__ == "__main__":
    main()
