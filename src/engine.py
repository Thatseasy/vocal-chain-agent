import os
import json
import time
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# --- CONFIG ---
load_dotenv()
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
REQUESTS_DB_ID = os.getenv("NOTION_REQUESTS_DB_ID")
CHAINS_DB_ID = os.getenv("NOTION_CHAINS_DB_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

# --- HELPERS ---
def load_plugins():
    try:
        path = os.path.join(os.path.dirname(__file__), "..", "plugins.json")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def get_new_requests():
    url = f"https://api.notion.com/v1/databases/{REQUESTS_DB_ID}/query"
    payload = {
        "filter": {
            "property": "Status",
            "select": { "equals": "New" }
        }
    }
    resp = requests.post(url, headers=HEADERS, json=payload)
    if resp.status_code != 200:
        print(f"Error querying Notion: {resp.text}")
        return []
    return resp.json().get("results", [])

def update_status(page_id, status):
    url = f"https://api.notion.com/v1/pages/{page_id}"
    payload = {
        "properties": {
            "Status": { "select": { "name": status } }
        }
    }
    requests.patch(url, headers=HEADERS, json=payload)

def create_chain_step(chain_id, order, step_name, plugin, settings, why):
    url = "https://api.notion.com/v1/pages"
    payload = {
        "parent": { "database_id": CHAINS_DB_ID },
        "properties": {
            "Step Name": { "title": [{ "text": { "content": step_name } }] },
            "Chain ID": { "rich_text": [{ "text": { "content": chain_id } }] },
            "Order": { "number": order },
            "Plugin": { "rich_text": [{ "text": { "content": plugin } }] },
            "Settings": { "rich_text": [{ "text": { "content": settings } }] },
            "Why": { "rich_text": [{ "text": { "content": why } }] }
        }
    }
    resp = requests.post(url, headers=HEADERS, json=payload)
    if resp.status_code != 200:
        print(f"Failed to write step {step_name}: {resp.text}")

# --- AI LOGIC ---
def generate_chain(prompt, genre, vibe, plugins):
    print(f"🤖 User Ask: {prompt} ({genre} - {vibe})")
    
    # Format Plugins for Prompt (Limit to avoid context window issues if user has 1000s, assume top 200 for now or pass list intelligently)
    # For now, simplistic dump
    plugin_list_str = ", ".join([p["Name"] for p in plugins])
    
    system_prompt = f"""
    You are a professional Audio Mixing Engineer agent.
    You create Vocal Chains using ONLY the plugins the user owns.
    
    User's Plugins: {plugin_list_str}
    
    Task: Create a vocal chain for: 
    - Genre: {genre}
    - Vibe: {vibe}
    - Context: {prompt}
    
    Output JSON ONLY. Format:
    [
      {{
        "step_name": "Surgical EQ",
        "plugin": "FabFilter Pro-Q 3",
        "settings": "Low Cut 100Hz",
        "why": "Clean up mud"
      }}
    ]
    Use 4-8 steps. PREFER User's plugins. If a critical tool is missing, use a generic name like "Stock Compressor".
    """
    
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
    
    try:
        response = model.generate_content(system_prompt)
        # Cleanup markdown json wrapper if present
        text = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except Exception as e:
        print(f"AI Generation Failed: {e}")
        return []

# --- MAIN LOOP ---
def main():
    print("🚀 Vocal Chain Engine Started (Polling Notion...)")
    plugins = load_plugins()
    print(f"📚 Loaded {len(plugins)} plugins from library.")

    if not all([NOTION_TOKEN, REQUESTS_DB_ID, CHAINS_DB_ID, GEMINI_API_KEY]):
        print("❌ Missing .env configuration! Please check 02_SETUP.md")
        return

    while True:
        try:
            requests_list = get_new_requests()
            if requests_list:
                print(f"Found {len(requests_list)} new requests!")
                
                for req in requests_list:
                    page_id = req["id"]
                    props = req["properties"]
                    
                    # Extract Data safely
                    name_list = props.get("Name", {}).get("title", [])
                    name = name_list[0]["plain_text"] if name_list else "Untitled"
                    
                    genre_obj = props.get("Genre", {}).get("select")
                    genre = genre_obj["name"] if genre_obj else "Any"
                    
                    vibe_list = props.get("Vibe", {}).get("rich_text", [])
                    vibe = vibe_list[0]["plain_text"] if vibe_list else ""
                    
                    # PROCESS
                    update_status(page_id, "Processing")
                    chain_data = generate_chain(name, genre, vibe, plugins)
                    
                    if chain_data:
                        # Write to Notion
                        for i, step in enumerate(chain_data):
                            create_chain_step(
                                chain_id=name, # Using Request Name as ID for now
                                order=i+1,
                                step_name=step.get("step_name", "Step"),
                                plugin=step.get("plugin", "Unknown"),
                                settings=step.get("settings", "-"),
                                why=step.get("why", "")
                            )
                        update_status(page_id, "Done")
                        print(f"✅ Finished Request: {name}")
                    else:
                        update_status(page_id, "Error")
                        print(f"❌ Failed to generate chain for {name}")

            else:
                # No new requests
                pass
                
        except Exception as e:
            print(f"Global Error: {e}")
        
        time.sleep(5) # Poll every 5 seconds

if __name__ == "__main__":
    main()
