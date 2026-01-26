# ⚙️ Setup & Environment

Getting your **Vocal Chain Automator** ready is a one-time process.

## 1. Prerequisites
You need these installed on your Windows machine:

1.  **Git & GitHub CLI** (You likely have this).
2.  **Python 3.10+** (Required for the AI Engine).
3.  **PowerShell** (Standard on Windows).

## 2. Project Initialization
Run these commands in your project folder (`vocal-chain-agent`):

```powershell
# 1. Initialize Python (using uv is recommended, but standard pip works too)
# Verify you have Python:
python --version 

# 2. Create Virtual Environment
python -m venv .venv
# OR if you use uv:
# uv venv

# 3. Install Dependencies
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Configuration (.env)
This file holds your secrets.
1.  Copy `.env.example` to `.env`.
2.  Open `.env` in a text editor.

You need to fill in:

```ini
# --- NOTION ---
# 1. Create a "Internal Integration" at notion.so/my-integrations
# 2. Copy the "Internal Integration Token"
NOTION_TOKEN=ntqn_...

# --- GOOGLE GEMINI ---
# 1. Get a key at aistudio.google.com
GEMINI_API_KEY=...

# --- NOTION DATABASES (IDs) ---
# See "04_SCHEMA.md" for how to setup the Notion Template and get these IDs.
NOTION_REQUESTS_DB_ID=...
NOTION_CHAINS_DB_ID=...
NOTION_PLUGIN_DB_ID=...
```

## 4. Scan Your Plugins (The Easy Part)
We need to tell the AI what tools you have.

1.  Go to `scripts/` folder.
2.  Right-click `Get-VstPlugins.ps1` -> **"Run with PowerShell"**.
3.  **Magic happens:**
    *   It creates a `plugins.json` file (internal memory).
    *   It copies your plugin list to the **Clipboard**.
4.  **Auto-Sync**:
    *   The Engine will **automatically** upload your plugins to Notion when it starts.
    *   No manual copy-paste required!
    *   Just ensure `NOTION_PLUGIN_DB_ID` is set in your `.env`.

## 5. Verify Setup
Run the engine in "Dry Run" mode (it checks connections but writes nothing).

```powershell
python src/engine.py --check
```
*(Note: Flag implementation pending, simply running it works too).*
