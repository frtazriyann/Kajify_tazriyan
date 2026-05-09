# TaskFlow - Task Management System

A full-stack Task Management Application where users can register, log in, and manage their personal tasks.

## Tech Stack

| Layer          | Technology                        |
| -------------- | --------------------------------- |
| Frontend       | React.js (Vite + TypeScript)      |
| Backend        | Python FastAPI                    |
| Database       | SQLite (auto-created, no setup needed) |
| Authentication | JWT (JSON Web Tokens)             |
| Styling        | Tailwind CSS                      |

---

## Prerequisites

Make sure you have these installed on your laptop:

1. **Node.js** (v18 or higher) — [Download](https://nodejs.org/)
2. **Python** (v3.10 or higher) — [Download](https://www.python.org/downloads/)
3. **Poetry** (Python package manager) — Install with:
   ```bash
   pip install poetry
   ```

---

## Project Structure

```
task-management-app/
├── task-management-backend/    # FastAPI backend
│   ├── app/
│   │   ├── main.py             # App entry point
│   │   ├── database.py         # SQLite database setup
│   │   ├── auth.py             # JWT authentication
│   │   ├── schemas.py          # Pydantic models
│   │   ├── routes_auth.py      # Auth API routes
│   │   └── routes_tasks.py     # Task CRUD API routes
│   └── pyproject.toml          # Python dependencies
├── task-management-frontend/   # React frontend
│   ├── src/
│   │   ├── api/                # API layer (axios)
│   │   ├── context/            # Auth & Theme context
│   │   ├── components/         # Reusable components
│   │   └── pages/              # Login, Register, Dashboard
│   ├── .env                    # API URL config
│   └── package.json            # Node dependencies
└── README.md
```

---

## How to Run the Project

### Step 1: Clone/Extract the project

Extract the zip file to any folder on your laptop.

### Step 2: Start the Backend

Open a terminal and run:

```bash
cd task-management-app/task-management-backend

# Install Python dependencies
poetry install

# Start the backend server
poetry run fastapi dev app/main.py --port 8000
```

The backend will start at **http://localhost:8000**

You can check the API docs at **http://localhost:8000/docs**

### Step 3: Start the Frontend

Open a **new terminal** and run:

```bash
cd task-management-app/task-management-frontend

# Install Node dependencies
npm install

# Start the frontend dev server
npm run dev
```

The frontend will start at **http://localhost:5173**

### Step 4: Open the App

Open your browser and go to: **http://localhost:5173**

- Click **Sign Up** to create a new account
- Log in and start managing your tasks!

---

## Database Setup

### No manual database setup needed!

The app uses **SQLite**, which is a file-based database. It works automatically:

- When the backend starts for the first time, it **automatically creates** the database file (`app.db`) in the backend folder.
- The database has 2 tables:
  - `users` — stores registered users (id, name, email, password_hash, created_at)
  - `tasks` — stores tasks (id, user_id, title, description, status, priority, created_at, updated_at)
- No need to install MySQL, PostgreSQL, or any other database server.
- No need to run any migration commands.

### Where is the database file?

After starting the backend, the database file is created at:
```
task-management-app/task-management-backend/app.db
```

You can view the database contents using tools like:
- [DB Browser for SQLite](https://sqlitebrowser.org/) (free GUI tool)
- VS Code extension: "SQLite Viewer"

### Database Schema

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tasks table
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'completed')),
    priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

---

## API Endpoints

| Method | Endpoint              | Description                          | Auth Required |
| ------ | --------------------- | ------------------------------------ | ------------- |
| POST   | `/api/auth/register`  | Register a new user                  | No            |
| POST   | `/api/auth/login`     | Login and get JWT token              | No            |
| GET    | `/api/auth/me`        | Get current logged-in user           | Yes           |
| GET    | `/api/tasks/`         | List all tasks (search/filter/page)  | Yes           |
| POST   | `/api/tasks/`         | Create a new task                    | Yes           |
| GET    | `/api/tasks/{id}`     | Get a single task                    | Yes           |
| PUT    | `/api/tasks/{id}`     | Update a task                        | Yes           |
| DELETE | `/api/tasks/{id}`     | Delete a task                        | Yes           |

---

## Features

### Core Features
- User Registration & Login (JWT Authentication)
- Protected Dashboard (requires login)
- Create, Read, Update, Delete Tasks
- Each task has: Title, Description, Status, Priority, Created Date

### Bonus Features
- Search tasks by title/description
- Filter by status (Pending/Completed) and priority (Low/Medium/High)
- Dark Mode toggle (persisted)
- Toast notifications for all actions
- Task priority with color-coded badges
- Pagination for large task lists
- Stats dashboard (Total, Pending, Completed, High Priority counts)

---

## Troubleshooting

### "poetry: command not found"
```bash
pip install poetry
```

### "node: command not found"
Download and install Node.js from https://nodejs.org/

### Backend won't start
Make sure port 8000 is free. If not, change the port:
```bash
poetry run fastapi dev app/main.py --port 8001
```
Then update the frontend `.env` file:
```
VITE_API_URL=http://localhost:8001
```

### Frontend won't connect to backend
Make sure the backend is running first, then check `task-management-frontend/.env`:
```
VITE_API_URL=http://localhost:8000
```
