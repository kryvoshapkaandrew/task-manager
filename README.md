# Task Manager

A Kanban-style task manager built with FastAPI, PostgreSQL, and Jinja2 templates.

## Features
- User registration & login (JWT via cookies)
- Kanban board: To Do → In Progress → Done
- Task priority (Low / Medium / High)
- Deadlines with overdue highlight
- Filter by priority
- Edit & delete tasks

## Tech Stack
- **Backend**: FastAPI + Python
- **Database**: PostgreSQL + SQLAlchemy
- **Frontend**: HTML/CSS + Jinja2
- **Auth**: JWT (python-jose) + bcrypt (passlib)

## Setup

### 1. Clone & install dependencies
```bash
pip install -r requirements.txt
```

### 2. Create PostgreSQL database
```sql
CREATE DATABASE taskmanager;
```

### 3. Configure .env
```bash
cp .env.example .env
# Edit .env with your DB credentials and a secret key
```

### 4. Run the app
```bash
uvicorn app.main:app --reload --port 8010
```

### 5. Open in browser
```
http://127.0.0.1:8010
```

## Project Structure
```
task-manager/
├── app/
│   ├── routers/
│   │   ├── auth.py       # Register, Login, Logout
│   │   └── tasks.py      # CRUD for tasks
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── database.py       # DB connection
│   ├── auth.py           # JWT & password utils
│   └── main.py           # FastAPI app entry point
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── partials/
│       └── task_card.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── requirements.txt
└── .env.example
```
