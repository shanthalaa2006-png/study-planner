import sqlite3
from datetime import date
from functools import wraps
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "change-this-to-any-long-random-text"

def get_db():
    conn = sqlite3.connect("tasks.db")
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

if __name__ == "__main__":
    app.run(debug=True)