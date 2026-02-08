import logging
from notion_client import Client
from typing import List, Dict, Any, Optional
from src.config_manager import config_manager
from src.logger import logger

class NotionIntegrator:
    def __init__(self):
        # Load from ConfigManager instead of os.getenv
        self.token = config_manager.notion_token
        # Access nested or specific config fields if they exist, 
        # relying on the ConfigManager's get() method or property access
        self.requests_db_id = config_manager.get("requests_db_id")
        self.chains_db_id = config_manager.get("chains_db_id")
        
        if not self.token:
            logger.warning("NOTION", "No Notion Token found in configuration.")
            self.client = None
        else:
            self.client = Client(auth=self.token)

    def get_pending_requests(self) -> List[Dict[str, Any]]:
        """
        Fetches requests with Status 'New' from the Requests DB.
        """
        if not self.client or not self.requests_db_id:
            logger.error("NOTION", "Notion client not initialized or DB ID missing.")
            return []

        try:
            response = self.client.databases.query(
                **{
                    "database_id": self.requests_db_id,
                    "filter": {
                        "property": "Status",
                        "select": {
                            "equals": "New"
                        }
                    }
                }
            )
            return response.get("results", [])
        except Exception as e:
            logger.error("NOTION", f"Error fetching pending requests: {e}")
            return []

    def update_request_status(self, page_id: str, status: str):
        """
        Updates the status of a request (e.g., to 'Processing', 'Done', or 'Error').
        """
        if not self.client:
            return

        try:
            self.client.pages.update(
                page_id=page_id,
                properties={
                    "Status": {
                        "select": {
                            "name": status
                        }
                    }
                }
            )
            logger.info("NOTION", f"Updated page {page_id} status to {status}")
        except Exception as e:
            logger.error("NOTION", f"Error updating status for {page_id}: {e}")

    def create_chain_entry(self, request_id_str: str, step_order: int, step_data: Dict[str, str]):
        """
        Creates a row in the Vocal Chains database for a single step.
        step_data should contain: step_name, plugin, settings, why
        """
        if not self.client or not self.chains_db_id:
            logger.error("NOTION", "Cannot write chain entry: Config missing.")
            return

        try:
            self.client.pages.create(
                parent={"database_id": self.chains_db_id},
                properties={
                    "Name": {
                        "title": [
                            {"text": {"content": step_data.get("step_name", "Unknown Step")}}
                        ]
                    },
                    "Chain ID": {
                        "rich_text": [
                            {"text": {"content": request_id_str}}
                        ]
                    },
                    "Order": {
                        "rich_text": [
                            {"text": {"content": str(step_order)}}
                        ]
                    },
                    "Plugin": {
                        "rich_text": [
                            {"text": {"content": step_data.get("plugin", "")}}
                        ]
                    },
                    "Settings": {
                        "rich_text": [
                            {"text": {"content": step_data.get("settings", "")}}
                        ]
                    },
                    "Why": {
                        "rich_text": [
                            {"text": {"content": step_data.get("why", "")}}
                        ]
                    }
                }
            )
        except Exception as e:
            logger.error("NOTION", f"Error creating chain entry: {e}")

    def parse_request_item(self, page: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extracts relevant fields from a Notion Page object into a clean dictionary.
        """
        try:
            props = page["properties"]
            
            # Helper to safely get property content
            def get_text(prop_name):
                p = props.get(prop_name, {})
                t = p.get("type")
                if t == "title":
                    return p["title"][0]["plain_text"] if p["title"] else ""
                elif t == "rich_text":
                    return p["rich_text"][0]["plain_text"] if p["rich_text"] else ""
                elif t == "select":
                    return p["select"]["name"] if p["select"] else ""
                return ""

            return {
                "id": page["id"],
                "name": get_text("Name"),
                "genre": get_text("Genre"),
                "vibe": get_text("Vibe"),
                "status": get_text("Status")
            }
        except Exception as e:
            logger.error("NOTION", f"Error parsing request page {page.get('id')}: {e}")
            return None

