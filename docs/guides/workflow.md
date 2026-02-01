# 🎮 User Workflow: Notion Dashboard

This guide explains how to generate Vocal Chains using your new Notion Dashboard.

## The Loop

1.  **Request** (You type in Notion)
2.  **Generate** (The Engine works in background)
3.  **Result** (You see the Chain in Notion)

---

## Step 1: The "Inbox" (Requesting)

1.  Open your **"Vocal Chain Requests"** Database in Notion.
2.  Create a **New Page** / Row.
3.  **Fill the Columns:**
    *   **Name:** Give it a title (e.g., "Main Vocal - Dark Pop").
    *   **Genre:** Select or Type (e.g., "Dark Pop").
    *   **Vibe:** Describe what you want (e.g., "Crisp, lots of air, distant reverb, aggressive compression").
    *   **Status:** Set to `New` (This tells the engine to wake up).

## Step 2: The Engine (Processing)

*Make sure your `engine.py` is running on your PC!*

```powershell
# In your terminal
python src/engine.py
```

*   The Engine sees the `New` status.
*   It reads your request.
*   It checks `plugins.json` (your locally scanned plugins).
*   It asks Gemini AI to build a chain.
*   It changes the Notion Status to `Processing...` -> `Done`.

## Step 3: The Result

1.  Go to the **"Vocal Chains"** Database.
2.  You will see a new group of entries. Each row is one Plugin in the chain.
3.  **Read the Details:**
    *   **Step Name:** e.g., "Surgical EQ".
    *   **Plugin:** The specific VST you own (e.g., "FabFilter Pro-Q 3").
    *   **Settings Tip:** Specific values (e.g., "Low Cut 120Hz, Boost 8k +2dB").
    *   **Why:** Analysis of why this plugin was chosen.

## Tip: Updating Your Plugins
Bought a new plugin?
1.  Run `scripts/Get-VstPlugins.ps1` again.
2.  Restart the Engine.
3.  **Done!** The Engine automatically detects changes and uploads new plugins to Notion.
