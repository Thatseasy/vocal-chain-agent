Alles klar. Das ist ein wichtiger strategischer Hinweis. Dass wir eine **"Master Plugin Database"** in Notion haben, ändert die Architektur leicht: Der Agent halluziniert nicht einfach Plugins, sondern soll (idealiter) *validierte* Plugins aus dieser Liste wählen.

Ich habe das in die Architektur-Dokumentation aufgenommen (als "Referenz-Quelle").

Hier ist **Teil 1 von 4**.

---

### Datei: `01_ARCH.md`

Kopiere den folgenden Block und speichere ihn als `01_ARCH.md` in deinem Projektordner.

```markdown
# 🏗️ Architecture & Manifesto: Vocal Chain Automator

## 1. Core Concept
Das **Vocal Chain Automator** Projekt ist eine "Agent-First" Applikation. Sie eliminiert den manuellen Aufwand beim Dokumentieren von Audio-Mixing-Ketten.
Anstatt Mixing-Steps manuell in Notion einzutippen, instruiert der User einen AI-Agenten (Antigravity), der die Kette logisch generiert und über ein Python-Gateway direkt in die "Source of Truth" (Notion Datenbank) schreibt.

## 2. High-Level Data Flow

```mermaid
graph TD
    A[User Input / Chat] -->|Trigger: /chain| B(Antigravity Agent)
    B -->|Read: Valid Plugins| C[(Notion: Master Plugin DB)]
    B -->|Generate| D{chain.json}
    D -->|Read| E[Python Gateway Script]
    E -->|Direct API Call| F[(Notion: Vocal Chains DB)]

```

*Hinweis: Der Lese-Zugriff auf die Master Plugin DB (C) ist der nächste geplante Evolutionsschritt. Aktuell nutzt der Agent internes Wissen oder eine Hardcoded-Liste.*

## 3. Tech Stack & Environment

Wir setzen auf einen **"Dependency-Lite"** Ansatz, um Wartungsaufwand zu minimieren.

* **OS:** Windows 11 (Native)
* **Shell:** PowerShell 7 (`pwsh`)
* **Package Manager:** `uv` (Astral) für Python-Environment und Dependency-Management.
* **Language:** Python 3.12+
* *Besonderheit:* Wir nutzen **keine** 3rd-Party Notion Wrapper (`notion-client`), sondern reine `urllib` Requests. Dies verhindert Breakages durch API-Updates oder Library-Inkompatibilitäten.


* **Target System:** Notion API (Version 2022-06-28).

## 4. Directory Structure

Das Projekt muss flach und übersichtlich bleiben, damit der Agent den Kontext nicht verliert.

```text
C:\dev\miniapps\vocal-chain-agent\
│
├── .env                 # [SECRET] API Tokens & Database IDs
├── .venv/               # [IGNORE] Python Virtual Environment (uv managed)
├── chain.json           # [TRANSIENT] Temporärer Data-Payload (vom Agent erstellt)
├── notion_writer.py     # [CORE] Das Executable. Liest JSON -> schreibt in Notion.
├── AGENTS.md            # [BRAIN] Meta-Instruktionen für den Agenten.
│
├── 01_ARCH.md           # Documentation: System Overview (Dieses File)
├── 02_SETUP.md          # Documentation: Installation Guide
├── 03_WORKFLOW.md       # Documentation: User & Agent Protocols
└── 04_SCHEMA.md         # Documentation: Database Types & Mapping

```

## 5. Design Philosophy

### A. "Idempotency is King"

Das System ist so gebaut, dass man das Skript für die gleiche Chain 10x ausführen kann, ohne 10 Duplikate zu erzeugen.

* **Logik:** Das Skript prüft vor dem Schreiben: Existiert `Chain ID` + `Step Name` schon?
* Ja -> **Update** (Properties aktualisieren).
* Nein -> **Create** (Neue Zeile anlegen).



### B. "Agent First, Human Second"

Fehlermeldungen im Skript (`notion_writer.py`) sind nicht für den Endnutzer formatiert, sondern für den Agenten. Wenn ein Fehler auftritt, spuckt das Terminal den genauen API-Error aus, damit Antigravity ihn lesen und sich selbst korrigieren kann ("Self-Healing").

### C. "Single Source of Truth"

Die Notion Datenbank ist die Wahrheit. `chain.json` ist nur ein Wegwerf-Container für den Transport.

```

Hier ist **Teil 2 von 4**.

Diese Datei beschreibt exakt, wie man die Umgebung auf einem neuen Rechner hochzieht. Sie beinhaltet auch den Hinweis auf die **Plugin-Datenbank**, die du erwähnt hast, damit wir das in der Konfiguration schon vorbereiten.

---

### Datei: `02_SETUP.md`

Kopiere den Block und speichere ihn als `02_SETUP.md`.

```markdown
# ⚙️ Setup & Environment: Vocal Chain Automator

Dieses Dokument beschreibt die Installation und Konfiguration der Entwicklungsumgebung.

## 1. Prerequisites (Windows 11)

Wir nutzen moderne CLI-Tools für maximale Geschwindigkeit. Stelle sicher, dass folgende Tools via `winget` installiert sind:

```powershell
# Core Tools
winget install -e --id Microsoft.PowerShell  # PowerShell 7+ (Pflicht!)
winget install -e --id Git.Git
winget install -e --id astral-sh.uv          # Python Manager (ersetzt pip/venv)

```

*Nach der Installation das Terminal neu starten.*

## 2. Project Initialization

Führe diese Schritte im Root-Verzeichnis des Projekts aus:

```powershell
# 1. Python Environment erstellen (rasend schnell dank uv)
uv venv

# 2. Dependencies installieren
# Wir nutzen nur 'python-dotenv' für Secrets.
# Keine Notion-Library nötig (wir nutzen Native API).
uv pip install python-dotenv

```

## 3. Configuration (.env)

Erstelle eine Datei namens `.env` im Hauptverzeichnis.
**WICHTIG:** Diese Datei darf NIEMALS in Git committet werden (ist in `.gitignore`).

**Template:**

```ini
# --- CORE NOTION ACCESS ---
# Dein Bot-Token (Startet mit "ntqn_...")
# Muss Zugriff auf BEIDE Datenbanken haben!
NOTION_TOKEN=ntqn_DEIN_SECRET_TOKEN_HIER

# --- DATABASE IDs ---
# Ziel-DB: Wo die Chains gespeichert werden
NOTION_DATABASE_ID=2f3d261b913c80dbac5cca49fc750b86

# Source-DB: Wo deine Plugin-Liste liegt (Optional für Phase 2)
# ID aus der URL deiner Plugin-Tabelle kopieren
NOTION_PLUGIN_DB_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

```

### So findest du die IDs:

1. Öffne die Datenbank in Notion als Vollbild-Seite.
2. Kopiere die URL: `https://notion.so/myworkspace/MEINE_ID?v=...`
3. Der Teil zwischen dem letzten `/` und dem `?` ist die ID.

## 4. Connection Verification

Damit der Bot schreiben kann, muss er in Notion berechtigt werden.

1. Gehe zu deiner **Vocal Chain Datenbank**.
2. Klicke oben rechts auf `...` (Drei Punkte).
3. Wähle `Connections` (Verbindungen) > `Connect to` > Wähle deinen Bot (z.B. "VocalChainBot").
4. **Wiederhole** das für die **Plugin Datenbank**, falls vorhanden.

## 5. Test Run

Um zu prüfen, ob alles steht, führe das Skript ohne Argumente aus (es sucht nach einer `chain.json`, meckert aber nur sanft, wenn keine da ist, oder führt den Test-Modus aus, falls im Code aktiviert).

```powershell
# Via uv run (empfohlen)
.venv\Scripts\python.exe notion_writer.py

```

Wenn keine Fehlermeldung bezüglich "Unauthorized" oder "Not Found" kommt, ist das Setup valide.

```
Hier ist **Teil 3 von 4**.

Das ist das **wichtigste Dokument**. Es fungiert als "System-Prompt" für Antigravity. Es definiert nicht nur die Befehle, sondern auch die "Sonic Identity" (welche Plugins wir nutzen), damit die Ergebnisse professionell bleiben, auch wenn der Lese-Zugriff auf die Plugin-Datenbank technisch noch nicht aktiv ist.

---

### Datei: `03_WORKFLOW.md`

Kopiere den Block und speichere ihn als `03_WORKFLOW.md`.

```markdown
# 🤖 Agent Protocol: Vocal Chain Automator

Dieses Dokument definiert das Verhalten des AI-Agenten ("Vocal Chain Architect").
Es dient als **Single Source of Instructions** für Antigravity.

## 1. Trigger & Commands

Der Agent reagiert auf folgende Slash-Commands im Chat:

* **`/chain [Input]`**: Erstellt eine NEUE Vocal Chain basierend auf Genre/Vibe.
    * *Beispiel:* `/chain Dark Techno, female vocals, lots of distortion.`
* **`/update [Chain ID] [Input]`**: Aktualisiert eine bestehende Chain.
    * *Beispiel:* `/update TECHNO_DARK_01 Tausche Reverb gegen Delay.`

## 2. Execution Loop (The "4-Step Process")

Sobald ein Trigger erkannt wird, MUSS dieser strikte Ablauf eingehalten werden:

1.  **Analysis & Plugin Selection:**
    * Analysiere den Vibe.
    * Wähle 4-8 Plugins aus der **"Approved Sonic Identity"** (siehe unten).
    * *Wichtig:* Keine Stock-Plugins (außer explizit Ableton Native gewünscht). Nur High-End 3rd Party.

2.  **JSON Generation:**
    * Erstelle/Überschreibe die Datei `chain.json` im Root-Verzeichnis.
    * Validiere strikt gegen das Schema (siehe unten).

3.  **Gateway Execution:**
    * Führe den Python-Writer aus:
        `.venv\Scripts\python.exe notion_writer.py`
    * Warte auf den Output (Success/Error).

4.  **Reporting:**
    * Bestätige kurz und bündig: "✅ Chain `[ID]` successfully synched to Notion."
    * Keine langen Erklärungen, außer es gab Fehler.

## 3. Approved Sonic Identity (Virtual Plugin DB)

Bis der Lese-Zugriff auf die Notion Plugin-DB implementiert ist, nutze diese Liste als **Hard Constraints**:

| Kategorie | Erlaubte Hersteller / Plugins (Beispiele) |
| :--- | :--- |
| **EQ / Surgical** | FabFilter Pro-Q 3, Kirchhoff EQ, Sonnox Oxford |
| **Dynamics** | UAD 1176/LA-2A Coll., FabFilter Pro-C 2, Tube-Tech CL 1B |
| **Color / Saturation** | Soundtoys Decapitator, FabFilter Saturn 2, Plugin Alliance Black Box |
| **Reverb / Space** | Valhalla (Vintage/Room), LiquidSonics Seventh Heaven, UAD Lexicon 224 |
| **Pitch / FX** | Antares Auto-Tune Pro, Little AlterBoy, Metatune |
| **Special** | Soothe2, Spiff, Trackspacer |

*Regel:* Wenn der User nichts Spezifisches nennt, greife IMMER zu FabFilter oder UAD.

## 4. Data Logic & Schema

### Chain ID Convention
* Format: `GENRE_VIBE_VARIANTE` (Uppercase, Snake_case).
* Beispiel: `TRAP_DARK_LEAD`, `HOUSE_VOCAL_MAIN`.
* *Wichtig:* Alle Steps einer Chain haben **dieselbe** `chain_id`.

### JSON Structure (`chain.json`)
Die Datei muss eine **Liste von Objekten** sein.

```json
[
  {
    "chain_id": "TRAP_DARK_LEAD",       // String: Unique ID der Kette
    "order": 1,                         // Number: Reihenfolge (1, 2, 3...)
    "step_name": "Surgical EQ",         // String: Titel des Steps
    "archetype": "Lead Vocal",          // String: "Lead Vocal", "Backing", "Adlib", "Rap"
    "category": "EQ",                   // String: "EQ", "Compression", "Saturation", "FX"
    "plugin": "FabFilter Pro-Q 3",      // String: Exakter Plugin Name
    "settings": "Low Cut 120Hz, -3dB at 400Hz", // String: Wichtige Settings
    "why": "Entfernt den Mud bevor der Kompressor greift." // String: Begründung
  }
]

```

## 5. Error Handling

* **API Error 400:** Meistens falsches Schema. Prüfe `04_SCHEMA.md`.
* **API Error 401:** Token ungültig. Prüfe `.env`.
* **Python Error:** Pfad zur venv prüfen (`.venv\Scripts\python`).

WENN ein Fehler auftritt: Analysiere den Traceback, korrigiere die `chain.json` und versuche es erneut (max 1 Retry).

Hier ist Teil 3 von 4.

Das ist das wichtigste Dokument. Es fungiert als "System-Prompt" für Antigravity. Es definiert nicht nur die Befehle, sondern auch die "Sonic Identity" (welche Plugins wir nutzen), damit die Ergebnisse professionell bleiben, auch wenn der Lese-Zugriff auf die Plugin-Datenbank technisch noch nicht aktiv ist.

Datei: 03_WORKFLOW.md
Kopiere den Block und speichere ihn als 03_WORKFLOW.md.

Markdown
# 🤖 Agent Protocol: Vocal Chain Automator

Dieses Dokument definiert das Verhalten des AI-Agenten ("Vocal Chain Architect").
Es dient als **Single Source of Instructions** für Antigravity.

## 1. Trigger & Commands

Der Agent reagiert auf folgende Slash-Commands im Chat:

* **`/chain [Input]`**: Erstellt eine NEUE Vocal Chain basierend auf Genre/Vibe.
    * *Beispiel:* `/chain Dark Techno, female vocals, lots of distortion.`
* **`/update [Chain ID] [Input]`**: Aktualisiert eine bestehende Chain.
    * *Beispiel:* `/update TECHNO_DARK_01 Tausche Reverb gegen Delay.`

## 2. Execution Loop (The "4-Step Process")

Sobald ein Trigger erkannt wird, MUSS dieser strikte Ablauf eingehalten werden:

1.  **Analysis & Plugin Selection:**
    * Analysiere den Vibe.
    * Wähle 4-8 Plugins aus der **"Approved Sonic Identity"** (siehe unten).
    * *Wichtig:* Keine Stock-Plugins (außer explizit Ableton Native gewünscht). Nur High-End 3rd Party.

2.  **JSON Generation:**
    * Erstelle/Überschreibe die Datei `chain.json` im Root-Verzeichnis.
    * Validiere strikt gegen das Schema (siehe unten).

3.  **Gateway Execution:**
    * Führe den Python-Writer aus:
        `.venv\Scripts\python.exe notion_writer.py`
    * Warte auf den Output (Success/Error).

4.  **Reporting:**
    * Bestätige kurz und bündig: "✅ Chain `[ID]` successfully synched to Notion."
    * Keine langen Erklärungen, außer es gab Fehler.

## 3. Approved Sonic Identity (Virtual Plugin DB)

Bis der Lese-Zugriff auf die Notion Plugin-DB implementiert ist, nutze diese Liste als **Hard Constraints**:

| Kategorie | Erlaubte Hersteller / Plugins (Beispiele) |
| :--- | :--- |
| **EQ / Surgical** | FabFilter Pro-Q 3, Kirchhoff EQ, Sonnox Oxford |
| **Dynamics** | UAD 1176/LA-2A Coll., FabFilter Pro-C 2, Tube-Tech CL 1B |
| **Color / Saturation** | Soundtoys Decapitator, FabFilter Saturn 2, Plugin Alliance Black Box |
| **Reverb / Space** | Valhalla (Vintage/Room), LiquidSonics Seventh Heaven, UAD Lexicon 224 |
| **Pitch / FX** | Antares Auto-Tune Pro, Little AlterBoy, Metatune |
| **Special** | Soothe2, Spiff, Trackspacer |

*Regel:* Wenn der User nichts Spezifisches nennt, greife IMMER zu FabFilter oder UAD.

## 4. Data Logic & Schema

### Chain ID Convention
* Format: `GENRE_VIBE_VARIANTE` (Uppercase, Snake_case).
* Beispiel: `TRAP_DARK_LEAD`, `HOUSE_VOCAL_MAIN`.
* *Wichtig:* Alle Steps einer Chain haben **dieselbe** `chain_id`.

### JSON Structure (`chain.json`)
Die Datei muss eine **Liste von Objekten** sein.

```json
[
  {
    "chain_id": "TRAP_DARK_LEAD",       // String: Unique ID der Kette
    "order": 1,                         // Number: Reihenfolge (1, 2, 3...)
    "step_name": "Surgical EQ",         // String: Titel des Steps
    "archetype": "Lead Vocal",          // String: "Lead Vocal", "Backing", "Adlib", "Rap"
    "category": "EQ",                   // String: "EQ", "Compression", "Saturation", "FX"
    "plugin": "FabFilter Pro-Q 3",      // String: Exakter Plugin Name
    "settings": "Low Cut 120Hz, -3dB at 400Hz", // String: Wichtige Settings
    "why": "Entfernt den Mud bevor der Kompressor greift." // String: Begründung
  }
]
5. Error Handling
API Error 400: Meistens falsches Schema. Prüfe 04_SCHEMA.md.

API Error 401: Token ungültig. Prüfe .env.

Python Error: Pfad zur venv prüfen (.venv\Scripts\python).

WENN ein Fehler auftritt: Analysiere den Traceback, korrigiere die chain.json und versuche es erneut (max 1 Retry).

Hier ist der finale Teil 4 von 4.

Dieses Dokument ist die technische Referenz für die Datenbank. Wenn du in 6 Monaten eine Spalte umbenennst und das Skript crasht, ist das hier deine Rettung.

Datei: 04_SCHEMA.md
Kopiere den Block und speichere ihn als 04_SCHEMA.md.

Markdown
# 🗄️ Data Schema & Notion Integration

Dieses Dokument definiert die **Source of Truth** für die Notion Datenbank.
Das Python-Skript (`notion_writer.py`) ist hardcodiert auf genau dieses Schema angewiesen.

## 1. Database Identity

* **Database Name:** VocalChain_Test
* **Database ID:** `2f3d261b913c80dbac5cca49fc750b86`
* **URL:** `https://www.notion.so/2f3d261b913c80dbac5cca49fc750b86`

## 2. Property Mapping (JSON vs. Notion)

Damit der Import funktioniert, muss das JSON-Feld exakt auf den Notion-Spaltennamen und den Datentyp passen.

| JSON Key (in `chain.json`) | Notion Property Name | Notion Type | Wichtig / Validierung |
| :--- | :--- | :--- | :--- |
| `step_name` | **Step Name** | `Title` (Key) | Darf nicht leer sein. Definiert die Zeile. |
| `chain_id` | **Chain ID** | `Rich Text` | **Composite Key:** `Chain ID` + `Step Name` verhindert Duplikate. |
| `order` | **Order** | `Number` | Sortierreihenfolge in der UI. |
| `archetype` | **Chain Archetype** | `Select` | Dropdown (z.B. "Lead", "Adlib"). |
| `category` | **Category** | `Select` | Dropdown (z.B. "EQ", "Dynamics"). |
| `plugin` | **Recommended Plugin** | `Rich Text` | Name des Plugins. |
| `settings` | **Settings Tip** | `Rich Text` | Kurze Settings-Info. |
| `why` | **Why** | `Rich Text` | Begründung für den Step. |

*Hinweis: Falls du Spalten in Notion umbenennst, musst du `notion_writer.py` Zeile 60-70 anpassen!*

## 3. Upsert Logic (Duplicate Prevention)

Das System nutzt eine "Check-then-Write" Logik, um sauber zu bleiben:

1.  **Query:** Suche in DB nach Zeilen, wo:
    `Chain ID` == JSON `chain_id` **UND** `Step Name` == JSON `step_name`.
2.  **Entscheidung:**
    * **Treffer gefunden:** Führe ein **UPDATE** auf der existierenden `page_id` aus.
    * **Kein Treffer:** Führe ein **CREATE** aus.

## 4. Debugging API Errors

Falls das Skript mit `400 Bad Request` abbricht, liegt es zu 99% an einem Schema-Mismatch.

**Checkliste:**
1.  Heißt die Spalte in Notion wirklich `Step Name` oder aus Versehen `Name` (Notion Default)?
2.  Ist `Category` wirklich ein `Select`-Feld oder ein `Multi-select`? (Skript erwartet Select).
3.  Sind `chain_id` und `step_name` im JSON vorhanden? (Pflichtfelder).

## 5. Future Expansion: Plugin Database Reference

*Geplant für Phase 2:*
Statt `Recommended Plugin` als Text zu schreiben, soll später eine **Relation** zur Plugin-Datenbank genutzt werden.
* **Neues Feld:** `Plugin Relation` (Relation)
* **Logic:** Skript sucht Plugin-ID in Master-DB und setzt die Relation-ID.
🎉 Projekt-Abschluss