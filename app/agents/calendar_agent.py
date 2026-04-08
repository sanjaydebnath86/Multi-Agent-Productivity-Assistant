# calendar_agent.py

from app.db.db_utils import connect_db
from dateutil import parser
import re

# -------------------------
# Helpers
# -------------------------

def extract_event_id(text):
    match = re.search(r"\d+", text)
    return int(match.group()) if match else None

def extract_datetime(text):
    try:
        return parser.parse(text, fuzzy=True)
    except:
        return None

def extract_description(text):
    text = re.sub(
        r"(create|add|schedule|delete|event|meeting|calendar|id:?\s*\d+)",
        "",
        text,
        flags=re.IGNORECASE
    )
    return text.strip()

# -------------------------
# Core functions
# -------------------------

def create_event(text):
    dt = extract_datetime(text)
    desc = extract_description(text)

    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO _events (description, due_datetime) VALUES (%s,%s) RETURNING id",
        (desc, dt)
    )
    event_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    return f"✅ Event created: {desc} (ID: {event_id})" + (
        f" At: {dt.strftime('%Y-%m-%d %H:%M')}" if dt else ""
    )

def list_events():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id, description, due_datetime FROM events ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return "No events found."

    return "\n".join([
        f"{r[0]}: {r[1]}" + (f" (At: {r[2].strftime('%Y-%m-%d %H:%M')})" if r[2] else "")
        for r in rows
    ])

def delete_event(event_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM events WHERE id=%s RETURNING id", (event_id,))
    result = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return "✅ Event deleted." if result else "❌ Event not found."

# -------------------------
# SINGLE ENTRY POINT
# -------------------------

def handle_calendar(user_input: str) -> str:
    text = user_input.lower()

    if any(w in text for w in ["create", "add", "schedule"]):
        return create_event(user_input)

    elif "delete" in text:
        event_id = extract_event_id(text)
        return delete_event(event_id)

    elif "list" in text or "show" in text:
        return list_events()

    return "❌ Calendar command not recognized."