from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB = Path(__file__).with_name("campusconnect.db")

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            due TEXT DEFAULT '',
            done INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS lost_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT NOT NULL,
            details TEXT NOT NULL,
            contact TEXT NOT NULL,
            status TEXT DEFAULT 'Open'
        );
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            details TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """)
        if con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO tasks(title, due) VALUES (?, ?)",
                [("Revise Engineering Mathematics", "Today"),
                 ("Complete Python assignment", "Tomorrow")]
            )

@app.route("/")
def home():
    with connect() as con:
        tasks = con.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
        items = con.execute("SELECT * FROM lost_items ORDER BY id DESC").fetchall()
        complaints = con.execute("SELECT * FROM complaints ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("index.html", tasks=tasks, items=items, complaints=complaints)

@app.post("/api/tasks")
def add_task():
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    due = (data.get("due") or "").strip()
    if not title:
        return jsonify(error="Please enter a task."), 400
    with connect() as con:
        cur = con.execute("INSERT INTO tasks(title, due) VALUES (?, ?)", (title, due))
        task_id = cur.lastrowid
    return jsonify(id=task_id, title=title, due=due, done=0)

@app.post("/api/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    with connect() as con:
        row = con.execute("SELECT done FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            return jsonify(error="Task not found."), 404
        new_value = 0 if row["done"] else 1
        con.execute("UPDATE tasks SET done=? WHERE id=?", (new_value, task_id))
    return jsonify(done=new_value)

@app.post("/api/lost-items")
def add_lost_item():
    data = request.get_json() or {}
    item = (data.get("item") or "").strip()
    details = (data.get("details") or "").strip()
    contact = (data.get("contact") or "").strip()
    if not all([item, details, contact]):
        return jsonify(error="Please fill in all fields."), 400
    with connect() as con:
        cur = con.execute(
            "INSERT INTO lost_items(item, details, contact) VALUES (?, ?, ?)",
            (item, details, contact)
        )
        item_id = cur.lastrowid
    return jsonify(id=item_id, item=item, details=details, contact=contact, status="Open")

@app.post("/api/complaints")
def add_complaint():
    data = request.get_json() or {}
    category = (data.get("category") or "").strip()
    details = (data.get("details") or "").strip()
    if not category or not details:
        return jsonify(error="Please complete both fields."), 400
    with connect() as con:
        cur = con.execute(
            "INSERT INTO complaints(category, details) VALUES (?, ?)",
            (category, details)
        )
        complaint_id = cur.lastrowid
    return jsonify(id=complaint_id, category=category, details=details)

init_db()

if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)), debug=False)
