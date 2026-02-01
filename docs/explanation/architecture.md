# 🏗️ Architecture: Vocal Chain Generator

## 1. Core Concept

The **Vocal Chain Generator** is a "Hybrid Agentic System". It empowers music producers to generate complex vocal mixing chains by simply typing a request into Notion.

**The Workflow:**
1.  **User** types a request in Notion (e.g., "Dark Techno Vocal").
2.  **User** runs a local "Engine" on their PC.
3.  **Engine** (Antigravity) reads the request, looks at the User's Plugins, and uses LLM (Gemini) to design the perfect chain.
4.  **Engine** writes the result back to Notion as a fully formatted table.

## 2. High-Level Data Flow

```mermaid
graph TD
    User([User]) -->|1. Type Request| A[(Notion: Requests DB)]
    User -->|2. Run Script| B[Local Engine (Python)]
    
    C[(Local: VST Plugins)] -->|3. Scan| B
    
    B -->|4. Prompt| D[Google Gemini LLM]
    D -->|5. Mixing Strategy| B
    
    B -->|6. Write| E[(Notion: Vocal Chains DB)]
    B -->|7. Update Status| A
```

## 3. The Components

### A. Notion Dashboard (The Frontend)
The user interface is entirely within Notion.
*   **Inbox (Requests DB):** Where users type what they want.
*   **Knowledge Base (Plugin DB):** A list of available plugins (populated via Clipboard from our Scanner).
*   **Output (Vocal Chains DB):** The final results (Plugins, Settings, Explanations).

### B. The Local Toolset (The Backend)
A folder `vocal-chain-agent` on the user's computer.
*   **`scripts/Get-VstPlugins.ps1`**: A 1-click script to scan installed VSTs.
*   **`src/engine.py`**: The smart worker that connects Notion <-> Gemini.

### C. The Intelligence (The Brain)
*   **Google Gemini Pro**: Used to understand audio engineering concepts ("How do I make a vocal sound 'crisp'?").

## 4. Sonic Identity & Style

The agent is designed to have a strong "Sonic Identity". It doesn't just list plugins; it acts as a **Grammy-winning mixing engineer**.

### Values:
*   **Intentionality**: Every plugin added has a specific `Why`.
*   **Precision**: Settings are not vague ("boost highs") but specific ("High Shelf +2dB at 12kHz").
*   **Dependency-Lite**: It prioritizes stock plugins or the specific user's available tools before hallucinating expensive gear.
*   **Idempotency**: Running the same request twice yields consistent, high-quality results.

## 5. Security & Privacy
*   **Local Execution**: The Python code runs on YOUR machine, not a cloud server.
*   **API Keys**: Stored locally in `.env`. Never shared.
*   **No Audio Upload**: The agent only deals with *text* and *metadata*. It never hears your audio files.
