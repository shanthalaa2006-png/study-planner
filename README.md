# Student Study Planner

A full-stack web app that helps students manage tasks, track attendance, and record exam marks. Each student has a private account.

Built with **Python (Flask)**, **SQLite**, **HTML** and **CSS**.

## Features
- Register and log in with hashed passwords
- Tasks with priority (High, Medium, Low) and due dates, with overdue tasks highlighted
- Attendance tracker with percentage and a "how many classes to reach 75%" helper
- Marks tracker with per-subject and overall percentage
- Dashboard that shows everything at a glance

## Screenshots
![Dashboard](screenshots/dashboard.png)
![Tasks](screenshots/tasks.png)
![Attendance](screenshots/attendance.png)
![Marks](screenshots/marks.png)

## How to run
1. Install dependencies: `py -m pip install -r requirements.txt`
2. Run the app: `py app.py`
3. Open http://127.0.0.1:5000

## What I learned
- Building routes and templates with Flask
- Using a SQLite database
- User login with sessions and password hashing
- Using Git and GitHub to build a project step by step