import sqlite3
from datetime import date
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tasks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "title TEXT NOT NULL, "
        "done INTEGER DEFAULT 0, "
        "priority TEXT DEFAULT 'Medium', "
        "due_date TEXT)"
    )
    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    conn = get_db()
    tasks = conn.execute(
        "SELECT * FROM tasks ORDER BY done ASC, due_date IS NULL, due_date ASC, id DESC"
    ).fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks, today=date.today().isoformat())

@app.route("/add", methods=["POST"])
def add():
    title = request.form["task"].strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date") or None
    if title:
        conn = get_db()
        conn.execute(
            "INSERT INTO tasks (title, priority, due_date) VALUES (?, ?, ?)",
            (title, priority, due_date),
        )
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/done/<int:task_id>")
def done(task_id):
    conn = get_db()
    conn.execute("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:task_id>")
def delete(task_id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)