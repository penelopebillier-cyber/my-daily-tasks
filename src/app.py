"""My Daily Tasks - a small task manager built with Flask and SQLite."""
import os
import sqlite3

from flask import Flask, redirect, render_template_string, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "..", "project_database.db"))

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Daily Tasks</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 640px; margin: 2rem auto; padding: 0 1rem; color: #1f2a30; }
  h1 { color: #0b3c49; }
  form.add input, form.add button { padding: .5rem; margin: .2rem 0; }
  .task { background: #e6f2f0; border-radius: 8px; padding: .8rem 1rem; margin: .7rem 0; }
  .task h3 { margin: 0 0 .3rem; }
  .done h3 { text-decoration: line-through; color: #64748b; }
  .inline { display: inline; }
</style>
</head>
<body>
<h1>My Daily Tasks</h1>

<form class="add" method="POST" action="/add">
  <input name="title" placeholder="Task title" required>
  <input name="category" placeholder="Category">
  <input name="due_date" type="date" required>
  <button>Add Task</button>
</form>

<h2>Your Tasks</h2>
{% if not tasks %}<p>No tasks yet.</p>{% endif %}
{% for task in tasks %}
<div class="task {{ 'done' if task[4] == 1 else '' }}">
  <h3>{{ task[1] }}</h3>
  Category: {{ task[2] }}<br>
  Due date: {{ task[3] }}<br>
  Status: {{ "Completed" if task[4] == 1 else "Pending" }}<br>
  {% if task[4] != 1 %}
  <form class="inline" method="POST" action="/complete/{{ task[0] }}"><button>Complete</button></form>
  {% endif %}
  <form class="inline" method="POST" action="/delete/{{ task[0] }}"><button>Delete</button></form>
</div>
{% endfor %}
</body>
</html>
"""


def get_db():
    db = sqlite3.connect(DB)
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            title     TEXT NOT NULL,
            category  TEXT,
            due_date  TEXT,
            completed INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1))
        )
        """
    )
    return db


@app.route("/")
def home():
    db = get_db()
    tasks = db.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    db.close()
    return render_template_string(PAGE, tasks=tasks)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    due_date = request.form.get("due_date", "").strip()
    category = request.form.get("category", "").strip()
    if not title or not due_date:
        return "Invalid input: a title and a due date are required.", 400
    db = get_db()
    # Parameterised query (?) prevents SQL injection
    db.execute(
        "INSERT INTO tasks (title, category, due_date) VALUES (?, ?, ?)",
        (title, category, due_date),
    )
    db.commit()
    db.close()
    return redirect("/")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete(task_id):
    db = get_db()
    db.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
    db.commit()
    db.close()
    return redirect("/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    db.close()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 60001)), debug=False)
