# 🗄️ Database Schema & Template Setup

To use this tool, you need to create (or duplicate) a specific Notion structure.
The `engine.py` script relies on these EXACT column names.

## 1. "Requests" Database
*Purpose: Your Inbox for new mixing tasks.*
*   **Database Name:** `Requests` (or any name, ID matters)
*   **Properties:**
    *   `Name` (Title): The main identifier.
    *   `Status` (Select): Options:
        *   `New` (Default for you)
        *   `Processing`
        *   `Done`
        *   `Error`
    *   `Genre` (Select / Text): e.g., "Techno", "Trap".
    *   `Vibe` (Text): The prompt. e.g. "Underwater effect, muffled".

## 2. "Vocal Chains" Database
*Purpose: The Output. Lists every plugin step.*
*   **Database Name:** `Vocal Chains`
*   **Properties:**
    *   `Step Name` (Title): e.g., "1. EQ".
    *   `Chain ID` (Rich Text): **Crucial**. Links steps to a request (e.g., "REQ_123").
    *   `Order` (Number): 1, 2, 3...
    *   `Plugin` (Rich Text): The name of the tool.
    *   `Settings` (Rich Text): Settings advice.
    *   `Why` (Rich Text): Explanation.

## 3. "Plugins" Database (Optional/Reference)
*Purpose: Your inventory.*
*   **Database Name:** `My Plugins`
*   **Properties:**
    *   `Name` (Title)
    *   `Vendor` (Select)
    *   `Format` (Select: VST2, VST3)

---

## 🏗️ How to Setup in Notion
1.  Create a new Page "Vocal Chain Producer".
2.  Create the databases listed above using `/database inline`.
3.  Rename the columns **EXACTLY** as shown above.
4.  Get the **Database ID** for each:
    *   Open DB as Full Page -> Share -> Copy Link.
    *   ID is the part after the last `/` and before `?`.
5.  Paste these IDs into your `.env` file.
