import os
import sys
import json
import urllib.request
from dotenv import load_dotenv

# Config laden
load_dotenv()
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

if not NOTION_TOKEN or not DATABASE_ID:
    print("❌ Error: .env Datei fehlt oder Variablen leer.")
    sys.exit(1)

HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def send_request(endpoint, method="POST", payload=None):
    url = f"https://api.notion.com/v1/{endpoint}"
    data = json.dumps(payload).encode("utf-8") if payload else None
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8')
        print(f"❌ API Error {e.code} an {endpoint}: {err_body}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Network Error: {e}")
        sys.exit(1)

def write_chain_step(step_data):
    chain_id = step_data.get("chain_id", "UNKNOWN")
    step_name = step_data.get("step_name", "Unnamed Step")
    
    print(f"⚙️  Processing: {step_name} (Chain: {chain_id})...")

    # 1. Check existing (Query)
    query_payload = {
        "filter": {
            "and": [
                {"property": "Chain ID", "rich_text": {"equals": chain_id}},
                {"property": "Step Name", "title": {"equals": step_name}}
            ]
        }
    }
    # Direct API Call
    query_resp = send_request(f"databases/{DATABASE_ID}/query", payload=query_payload)
    existing_pages = query_resp.get("results", [])

    # 2. Properties bauen
    props = {
        "Step Name": {"title": [{"text": {"content": step_name}}]},
        "Chain ID": {"rich_text": [{"text": {"content": chain_id}}]},
        "Order": {"number": step_data.get("order", 1)},
        "Chain Archetype": {"select": {"name": step_data.get("archetype", "General")}},
        "Category": {"select": {"name": step_data.get("category", "Processing")}},
        "Recommended Plugin": {"rich_text": [{"text": {"content": step_data.get("plugin", "-") } }]},
        "Settings Tip": {"rich_text": [{"text": {"content": step_data.get("settings", "-") } }]},
        "Why": {"rich_text": [{"text": {"content": step_data.get("why", "-") } }]}
    }

    if existing_pages:
        # UPDATE
        page_id = existing_pages[0]["id"]
        send_request(f"pages/{page_id}", method="PATCH", payload={"properties": props})
        print(f"✅ Updated: {step_name}")
    else:
        # CREATE
        create_payload = {
            "parent": {"database_id": DATABASE_ID},
            "properties": props
        }
        send_request("pages", method="POST", payload=create_payload)
        print(f"✨ Created: {step_name}")

if __name__ == "__main__":
    json_file = "chain.json"
    
    if os.path.exists(json_file):
        print(f"📂 Lade Chain aus {json_file}...")
        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            # Fallback: Falls JSON eine Liste ist oder ein Dict mit Key "steps"
            steps = data if isinstance(data, list) else data.get("steps", [])
            
            if not steps:
                print("⚠️ Keine Steps in chain.json gefunden.")
            
            for step in steps:
                write_chain_step(step)
                
            print("\n✅ Alle Steps erfolgreich übertragen!")
            
        except Exception as e:
            print(f"❌ Fehler beim Lesen von {json_file}: {e}")
    else:
        print(f"ℹ️ Keine {json_file} gefunden. Warte auf Input vom Agenten.")