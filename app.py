import os
import sqlite3
from datetime import date
from functools import wraps
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tasks.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "username TEXT UNIQUE NOT NULL, "
        "password_hash TEXT NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tasks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "user_id INTEGER NOT NULL, "
        "title TEXT NOT NULL, "
        "done INTEGER DEFAULT 0, "
        "priority TEXT DEFAULT 'Medium', "
        "due_date TEXT)"
    )
    conn.commit()
    conn.close()

init_db()

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        if not username or len(password) < 4:
            flash("Enter a username and a password of at least 4 characters.")
            return redirect("/register")
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("That username is already taken.")
            conn.close()
            return redirect("/register")
        conn.close()
        flash("Account created! Please log in.")
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/")
        flash("Wrong username or password.")
        return redirect("/login")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
@login_required
def home():
    conn = get_db()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id = ? "
        "ORDER BY done ASC, due_date IS NULL, due_date ASC, id DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return render_template(
        "index.html",
        tasks=tasks,
        today=date.today().isoformat(),
        username=session["username"],
    )

@app.route("/add", methods=["POST"])
@login_required
def add():
    title = request.form["task"].strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date") or None
    if title:
        conn = get_db()
        conn.execute(
            "INSERT INTO tasks (user_id, title, priority, due_date) VALUES (?, ?, ?, ?)",
            (session["user_id"], title, priority, due_date),
        )
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/done/<int:task_id>")
@login_required
def done(task_id):
    conn = get_db()
    conn.execute(
        "UPDATE tasks SET done = 1 - done WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:task_id>")
@login_required
def delete(task_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect("/")

import math

def init_attendance():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS subjects ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "user_id INTEGER NOT NULL, "
        "name TEXT NOT NULL, "
        "attended INTEGER DEFAULT 0, "
        "total INTEGER DEFAULT 0)"
    )
    conn.commit()
    conn.close()

init_attendance()

@app.route("/attendance")
@login_required
def attendance():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM subjects WHERE user_id = ? ORDER BY name",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    subjects = []
    for r in rows:
        total, attended = r["total"], r["attended"]
        percent = round(attended * 100 / total, 1) if total else 0
        need = math.ceil(3 * total - 4 * attended) if total and percent < 75 else 0
        can_skip = math.floor(4 * attended / 3 - total) if total and percent >= 75 else 0
        subjects.append({
            "id": r["id"], "name": r["name"], "attended": attended,
            "total": total, "percent": percent,
            "need": max(0, need), "can_skip": max(0, can_skip),
        })
    return render_template("attendance.html", subjects=subjects, username=session["username"])

@app.route("/attendance/add", methods=["POST"])
@login_required
def add_subject():
    name = request.form["name"].strip()
    if name:
        conn = get_db()
        conn.execute(
            "INSERT INTO subjects (user_id, name) VALUES (?, ?)",
            (session["user_id"], name),
        )
        conn.commit()
        conn.close()
    return redirect("/attendance")

@app.route("/attendance/mark/<int:subject_id>/<status>")
@login_required
def mark(subject_id, status):
    conn = get_db()
    if status == "present":
        conn.execute(
            "UPDATE subjects SET attended = attended + 1, total = total + 1 "
            "WHERE id = ? AND user_id = ?",
            (subject_id, session["user_id"]),
        )
    elif status == "absent":
        conn.execute(
            "UPDATE subjects SET total = total + 1 WHERE id = ? AND user_id = ?",
            (subject_id, session["user_id"]),
        )
    conn.commit()
    conn.close()
    return redirect("/attendance")

@app.route("/attendance/delete/<int:subject_id>")
@login_required
def delete_subject(subject_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM subjects WHERE id = ? AND user_id = ?",
        (subject_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect("/attendance")

def init_marks():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS marks ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "user_id INTEGER NOT NULL, "
        "subject TEXT NOT NULL, "
        "exam TEXT NOT NULL, "
        "scored REAL NOT NULL, "
        "max_marks REAL NOT NULL)"
    )
    conn.commit()
    conn.close()

init_marks()

@app.route("/marks")
@login_required
def marks():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM marks WHERE user_id = ? ORDER BY subject, id",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    groups = {}
    total_scored = 0
    total_max = 0
    for r in rows:
        g = groups.setdefault(
            r["subject"],
            {"name": r["subject"], "entries": [], "scored": 0, "max": 0},
        )
        pct = round(r["scored"] * 100 / r["max_marks"], 1) if r["max_marks"] else 0
        g["entries"].append({
            "id": r["id"], "exam": r["exam"],
            "scored": r["scored"], "max": r["max_marks"], "percent": pct,
        })
        g["scored"] += r["scored"]
        g["max"] += r["max_marks"]
        total_scored += r["scored"]
        total_max += r["max_marks"]

    subjects = []
    for g in groups.values():
        g["percent"] = round(g["scored"] * 100 / g["max"], 1) if g["max"] else 0
        subjects.append(g)

    overall = round(total_scored * 100 / total_max, 1) if total_max else 0
    return render_template(
        "marks.html",
        subjects=subjects,
        overall=overall,
        has_marks=bool(rows),
        username=session["username"],
    )

@app.route("/marks/add", methods=["POST"])
@login_required
def add_mark():
    subject = request.form["subject"].strip()
    exam = request.form["exam"].strip()
    try:
        scored = float(request.form["scored"])
        max_marks = float(request.form["max_marks"])
    except ValueError:
        return redirect("/marks")
    if subject and exam and max_marks > 0 and 0 <= scored <= max_marks:
        conn = get_db()
        conn.execute(
            "INSERT INTO marks (user_id, subject, exam, scored, max_marks) "
            "VALUES (?, ?, ?, ?, ?)",
            (session["user_id"], subject, exam, scored, max_marks),
        )
        conn.commit()
        conn.close()
    return redirect("/marks")

@app.route("/marks/delete/<int:mark_id>")
@login_required
def delete_mark(mark_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM marks WHERE id = ? AND user_id = ?",
        (mark_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    return redirect("/marks")

@app.route("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    today = date.today().isoformat()
    conn = get_db()
    pending = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND done = 0", (uid,)
    ).fetchone()[0]
    overdue = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND done = 0 "
        "AND due_date IS NOT NULL AND due_date < ?", (uid, today)
    ).fetchone()[0]
    upcoming = conn.execute(
        "SELECT title, due_date FROM tasks WHERE user_id = ? AND done = 0 "
        "AND due_date IS NOT NULL ORDER BY due_date LIMIT 3", (uid,)
    ).fetchall()
    subj = conn.execute(
        "SELECT name, attended, total FROM subjects WHERE user_id = ?", (uid,)
    ).fetchall()
    m = conn.execute(
        "SELECT SUM(scored), SUM(max_marks) FROM marks WHERE user_id = ?", (uid,)
    ).fetchone()
    conn.close()

    att_attended = sum(s["attended"] for s in subj)
    att_total = sum(s["total"] for s in subj)
    att_percent = round(att_attended * 100 / att_total, 1) if att_total else None
    low_subjects = [
        s["name"] for s in subj
        if s["total"] and s["attended"] * 100 / s["total"] < 75
    ]
    marks_percent = round(m[0] * 100 / m[1], 1) if m[1] else None

    return render_template(
        "dashboard.html",
        username=session["username"],
        pending=pending,
        overdue=overdue,
        upcoming=upcoming,
        att_percent=att_percent,
        low_subjects=low_subjects,
        marks_percent=marks_percent,
    )

if __name__ == "__main__":
    app.run(debug=True)