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

## How to run on your computer
1. Install Python from python.org
2. Download this repo and open a terminal in its folder
3. Install Flask: `py -m pip install -r requirements.txt`
4. Start the app: `py app.py`
5. Then open this address in your browser: `http://127.0.0.1:5000`

Create an account on the Register page to start using the app.

## What I learned
- Building routes and templates with Flask
- Using a SQLite database
- User login with sessions and password hashing
- Using Git and GitHub to build a project step by step