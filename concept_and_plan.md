# Vocal Chain Agent: Go-Live Application Concept & Strategy

## 1. Expanded Concept (The "Deep Dive")

The goal is to transform the "Vocal Chain Agent" from a developer tool into a consumer-ready product. This requires a paradigm shift from "configuration" to "onboarding". The application will serve as a self-hosted or hosted interface that bridges the gap between a user's Notion workspace and the AI's logic.

### 1.1 The User Experience (UX) Narrative
Imagine a user, "Sarah", who wants to organize her voice notes but has no coding skills.
1.  **The Hook (Landing)**: She lands on a beautifully designed, dark-themed web app. The headline promises: *"Turn your Notion into an intelligent voice archive in 5 minutes."*
2.  **The "Clone" Step**: Instead of creating database columns manually, she sees a "Duplicate Template" button. It opens a public Notion page (The "Vocal Chain Master Node") pre-configured with:
    *   *Inbox DB*: For raw audio.
    *   *Processed DB*: For summary and tags.
    *   *Config DB*: Where the agent looks for rules (optional).
3.  **The "Keys" Step (The Friction Point)**: This is usually the hardest part. We gamify it.
    *   *Notion Auth*: A "Connect Notion" button (OAuth) would be ideal, but for an MVP, we use a guided "Token Wizard". A short loop video shows exactly: *Settings -> Connections -> New Integration*.
    *   *AI Hub*: A toggle between "Gemini (Free/Pro)" and "OpenAI". Links directly to the API key creation pages. We explain *why* we need it: "This key is the brain of your agent. It is stored locally in your browser/app, never on our servers."
4.  **The "Map" Step**: Sarah pastes the URL of her new Notion pages.
    *   *Smart Parsing*: Our app regex-scrapes the Database ID from the URL (`matches /[a-f0-9]{32}/`). She doesn't need to know what a UUID is.
5.  **The Dashboard (The "App")**: Once configured, the screen transforms. It shows a status indicator: "Agent Active". It might even offer a simple "Upload Audio" dropzone that bypasses Notion for direct injection, or simply monitors the Notion Inbox.

### 1.2 The "Copy-Paste" Solution
To avoid complex deployments, the app serves as a **Static Configurator + Runner**.
*   **Option A (Hosted)**: We host the frontend. Custom keys are stored in `localStorage`. The "Backend" is a serverless function that accepts keys per-request (Stateless architecture).
*   **Option B (Local)**: A purely client-side app if possible (CORS might be tricky with Notion API from browser, usually requires a proxy).
*   **Option C (The Winner)**: A "Deploy to Vercel/Netlify" button. The wizard generates a robust `.env` block that the user just pastes into their deployment provider, OR the app *is* the runtime.
*   *Refined Strategy*: For this specific request, checking "local-production-build", we likely want a **standalone web interface** that the user runs.

### 1.3 Aesthetics & Trust
*   **Visuals**: Glassmorphism, deep indigos and violets (Vocal Chain brand). Smooth transitions.
*   **Education**: Tooltips are mandatory. "What is an Internal Integration?" needs to be answered in-situ.

---

## 2. Strategy & Implementation Plan

### 2.1 Technology Stack
*   **Framework**: React (Vite) - fast, interactive, component-based.
*   **Styling**: Vanilla CSS (Premium Design). We will use modern CSS variables, Flexbox/Grid, and backdrop-filter for glass effects.
*   **Icons**: Lucide React (clean, standard).
*   **State**: React Context for the "Wizard" flow.

### 2.2 Component Architecture
*   `OnboardingWizard`: Manages the multi-step state.
*   `TemplateCard`: Visual preview of the Notion template with "Duplicate" action.
*   `SecretInput`: Password field with eye toggle + "Where do I find this?" info-drawer.
*   `UrlParser`: Input field that automatically extracts IDs from pasted Notion URLs.
*   `ConfigPreview`: A live-updating view of the configuration JSON/Env format.

### 2.3 The "Notion Template" Strategy
We need to create a `schema.md` or `template_structure.json` that defines the template we offer.
*   **Master Page**: "Vocal Chain Dashboard"
    *   **Inline DB**: "Voice Inbox" (Properties: Audio File, Status, Transcript)
    *   **Inline DB**: "Knowledge Base" (Properties: Tags, Summary, AI Analysis)

### 2.4 Roadmap

#### Phase 1: The Foundation (Current Task)
*   [ ] Create `web/` directory.
*   [ ] Initialize Vite app.
*   [ ] Implement "Premium Dark Mode" CSS variables.

#### Phase 2: The Wizard UI
*   [ ] Build "Welcome" Screen.
*   [ ] Build "Template Copy" Screen (Mock link for now).
*   [ ] Build "Credentials" Form (Notion Token, Gemini Key).
*   [ ] Build "Connection" Form (DB IDs extraction).

#### Phase 3: The "Go Live" Logic
*   [ ] Validate keys (hit an API endpoint to check validity).
*   [ ] Save config to LocalStorage (persistence).
*   [ ] "Start Agent" button (Triggers the backend logic - handled via API call to the agent process).

---

## 3. Immediate Action Requirements
To proceed, I need to know:
1.  **Architecture**: Does this web app talk to a Python backend (the Agent) via REST API, or is this a pure configuration generator for a user to run manually?
    *   *assumption*: It talks to the Agent.
2.  **Template**: Do we have the Notion Template URL yet?
    *   *proposal*: We will use a placeholder URL and instruct the user to replace it later.

## User Decisions Needed
*   **Tech Stack**: Confirming React + Vanilla CSS (Premium Design).
*   **Scope**: Is this just the UI or the full integration?
