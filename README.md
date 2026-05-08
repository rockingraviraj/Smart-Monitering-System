# Smart Task Management System

A production-style Flask task management app built from the internship assignment PDF. It includes authentication, PostgreSQL persistence, REST APIs, Pandas/NumPy analytics, WebSocket-powered live task updates, and a modern dark responsive frontend.

## Features

- User registration, login, logout, and session-based authentication
- REST APIs to add, update, delete, and list tasks
- PostgreSQL storage for user and task data
- Task fields: title, description, priority, status, created date
- Analytics calculated with Pandas and NumPy
- Live task update notifications through Flask-SocketIO
- Dark SaaS-style responsive dashboard
- Search, filter, sort, analytics cards, progress ring, and CSV export

## Tech Stack

- Backend: Python, Flask, Flask-SQLAlchemy, Flask-SocketIO
- Database: PostgreSQL
- Analytics: Pandas, NumPy
- Frontend: HTML5, CSS3, JavaScript

## Folder Structure

```text
smart-task-management-system/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── database/
│   │   ├── routes/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── extensions.py
│   │   ├── models.py
│   │   ├── services.py
│   │   ├── sockets.py
│   │   └── utils.py
│   ├── run.py
│   └── wsgi.py
├── frontend/
│   ├── static/
│   │   ├── assets/
│   │   ├── css/
│   │   └── js/
│   └── templates/
├── database/
│   └── schema.sql
├── docs/
│   └── API.md
├── screenshots/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── start.bat
└── run.sh
```

## Setup

1. Open the project folder in VS Code.
2. Start PostgreSQL with Docker:

```bash
docker compose up -d
```

3. Create the environment file:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

4. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the app:

```bash
cd backend
python run.py
```

7. Open:

```text
http://localhost:5000
```

## Quick Start on Windows

After starting PostgreSQL with `docker compose up -d`, run:

```bash
start.bat
```

## Optional Demo Data

With the virtual environment active and PostgreSQL running:

```bash
cd backend
python -m app.database.seed
```

Demo login:

```text
demo@example.com
password123
```

## API Usage

See [docs/API.md](docs/API.md) for full endpoint examples.

Example login:

```bash
curl -X POST http://localhost:5000/api/auth/login ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"demo@example.com\",\"password\":\"password123\"}"
```

Example create task:

```bash
curl -X POST http://localhost:5000/api/tasks ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Prepare demo\",\"description\":\"Record walkthrough\",\"priority\":\"high\",\"status\":\"pending\"}"
```

## Environment Variables

- `SECRET_KEY`: Flask session signing secret
- `DATABASE_URL`: SQLAlchemy PostgreSQL connection string
- `SOCKETIO_CORS_ORIGINS`: allowed Socket.IO origins

## Troubleshooting

- If the app cannot connect to PostgreSQL, confirm Docker is running and `docker compose up -d` completed successfully.
- If port `5432` is busy, update the port mapping in `docker-compose.yml` and the `DATABASE_URL`.
- If port `5000` is busy, change the port in `backend/run.py`.
- If dependencies fail to install, upgrade pip with `python -m pip install --upgrade pip` and retry.
