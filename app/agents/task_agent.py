from app.db.db_utils import connect_db
from dateutil import parser
import re

# -------------------------
# Helpers
# -------------------------

def extract_task_id(text):
    match = re.search(r"\d+", text)
    return int(match.group()) if match else None

def extract_datetime(text):
    try:
        return parser.parse(text, fuzzy=True)
    except:
        return None

def extract_description(text):
    text = re.sub(
        r"(create|update|delete|list|task|tasks|id:?\s*\d+)",
        "",
        text,
        flags=re.IGNORECASE
    )
    return text.strip()

# -------------------------
# Core functions
# -------------------------

def create_task(text):
    dt = extract_datetime(text)
    desc = extract_description(text)

    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (description, due_datetime) VALUES (%s,%s) RETURNING id",
        (desc, dt)
    )
    task_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    return f"✅ Task created: {desc} (ID: {task_id})" + (
        f" Due: {dt.strftime('%Y-%m-%d %H:%M')}" if dt else ""
    )

def list_tasks():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id, description, due_datetime FROM tasks ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        return "No tasks found."

    return "\n".join([
        f"{r[0]}: {r[1]}" + (f" (Due: {r[2].strftime('%Y-%m-%d %H:%M')})" if r[2] else "")
        for r in rows
    ])

def update_task(task_id, text):
    dt = extract_datetime(text)
    desc = extract_description(text)

    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tasks SET description=%s, due_datetime=%s WHERE id=%s RETURNING id",
        (desc, dt, task_id)
    )
    result = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return "✅ Task updated." if result else "❌ Task not found."

def delete_task(task_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id=%s RETURNING id", (task_id,))
    result = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return "✅ Task deleted." if result else "❌ Task not found."

# -------------------------
# SINGLE ENTRY POINT
# -------------------------

def handle_task(user_input: str) -> str:
    text = user_input.lower()

    if "create" in text:
        return create_task(user_input)

    elif "update" in text:
        task_id = extract_task_id(text)
        return update_task(task_id, user_input)

    elif "delete" in text:
        task_id = extract_task_id(text)
        return delete_task(task_id)

    elif "list" in text or "show" in text:
        return list_tasks()

    return "❌ Task command not recognized."