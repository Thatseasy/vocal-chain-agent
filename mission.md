# Agent Mission

**Objective:** Build the **Vocal Chain Automator**, a hybrid agentic system that empowers music producers to generate complex vocal mixing chains by simply typing a request into Notion.

## Description
This agent acts as a "Virtual Mixing Engineer" that:
1.  **Reads Requests:** monitors a Notion database for new vocal mixing tasks (e.g., "Dark Techno Vocal").
2.  **Understands Tools:** Contextualizes the user's *actual available VST plugins* (scanned locally).
3.  **Designs Chains:** Uses LLMs (Google Gemini) to design a perfect signal chain (EQ -> Comp -> Saturation -> Reverb).
4.  **Delivers Results:** Writes the detailed chain back to Notion in a structured format.

## Success Criteria
- **Accuracy:** The agent suggests valid plugins that the user actually owns.
- **Reliability:** The local engine runs stably, handling network glitters and API limits gracefully.
- **Usability:** The "No-Copy-Paste" workflow ensures the agent always knows the current plugin list without manual user toil.
- **Quality:** The generated chains "sound good" (conceptually) and follow audio engineering best practices.

## Core Components
- **Frontend:** Notion (Requests DB, Vocal Chains DB).
- **Backend:** Python Engine (`src/engine.py`) running locally.
- **Intelligence:** Google Gemini Pro via `google-generativeai`.
