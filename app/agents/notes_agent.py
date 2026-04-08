# notes_agent.py
from google.adk.agents import LlmAgent
from app.db.db_utils import connect_db
import re

# -------------------------
# Helper functions
# -------------------------
def extract_note_id(text: str) -> int | None:
    match = re.search(r"\d+", text)
    return int(match.group()) if match else None

def extract_content(text: str) -> str:
    return re.sub(r"(create|update|delete|note|\d+|id:?)", "", text, flags=re.IGNORECASE).strip()

# -------------------------
# Notes operations
# -------------------------
def create_note(content: str) -> str:
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO notes (content) VALUES (%s) RETURNING id", (content,))
    note_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return f"✅ Note created (ID: {note_id})"

def list_notes() -> str:
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id, content FROM notes ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return "No notes found."
    return "\n".join([f"{row[0]}: {row[1]}" for row in rows])

def update_note(note_id: int, content: str) -> str:
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("UPDATE notes SET content=%s WHERE id=%s RETURNING id", (content, note_id))
    result = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if result:
        return f"✅ Note {note_id} updated."
    return f"❌ Note {note_id} not found."

def delete_note(note_id: int) -> str:
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id=%s RETURNING id", (note_id,))
    result = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if result:
        return f"✅ Note {note_id} deleted."
    return f"❌ Note {note_id} not found."

# -------------------------
# Handler for AI
# -------------------------
def handle_notes(input: str) -> str:
    input_lower = input.lower()

    if "create" in input_lower:
        return create_note(input)
    elif "list" in input_lower or "show" in input_lower:
        return list_notes()
    elif "update" in input_lower:
        note_id = extract_note_id(input)
        if note_id is None:
            return "❌ Provide a valid note ID."
        return update_note(note_id, input)
    elif "delete" in input_lower:
        note_id = extract_note_id(input)
        if note_id is None:
            return "❌ Provide a valid note ID."
        return delete_note(note_id)
    return "❌ Note command not recognized."

def list_notes_summary(filter_text: str = None) -> str:
    """
    List notes or provide summaries. Optional filter by keywords.
    """
    conn = connect_db()
    cur = conn.cursor()
    query = "SELECT id, content FROM notes"
    params = []

    if filter_text:
        query += " WHERE content ILIKE %s"
        params.append(f"%{filter_text}%")

    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return "No notes found."
    # Summarize by showing first 50 chars
    return "\n".join([f"{row[0]}: {row[1][:50]}{'...' if len(row[1])>50 else ''}" for row in rows])

# -------------------------
# AI Agent
# -------------------------
notes_agent = LlmAgent(
    name="notes_agent",
    model="gemini-3-flash-preview",
    #model="gemini-2.5-flash",
    instruction="""
You handle ONLY notes operations.

Available tools:
- create_note(content) → create a new note
- list_notes() → list all notes
- update_note(note_id, content) → update a note
- delete_note(note_id) → delete a note by ID

Rules:
- Always pass full user input to the tool
- Confirm actions with concise response
""",
    tools=[create_note, list_notes, update_note, delete_note],
)