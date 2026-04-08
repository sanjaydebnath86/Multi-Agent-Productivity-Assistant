from app.db.db_utils import connect_db


def create_task(description: str) -> str:
    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO tasks (description) VALUES (%s) RETURNING id",
        (description,)
    )
    task_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()

    return f"✅ Task created: {description} (id: {task_id})"


def list_tasks() -> str:
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT id, description FROM tasks ORDER BY id")
    rows = cur.fetchall()

    cur.close()
    conn.close()

    if not rows:
        return "📭 No tasks found."

    return "\n".join([f"{row[0]}: {row[1]}" for row in rows])


def update_task(task_id: int, description: str) -> str:
    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "UPDATE tasks SET description=%s WHERE id=%s RETURNING id",
        (description, task_id)
    )
    result = cur.fetchone()

    conn.commit()
    cur.close()
    conn.close()

    if result:
        return f"✏️ Task {task_id} updated."

    return f"❌ Task {task_id} not found."


def delete_task(task_id: int) -> str:
    conn = connect_db()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM tasks WHERE id=%s RETURNING id",
        (task_id,)
    )
    result = cur.fetchone()

    conn.commit()
    cur.close()
    conn.close()

    if result:
        return f"🗑️ Task {task_id} deleted."

    return f"❌ Task {task_id} not found."