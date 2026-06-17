# TaskFlow

TaskFlow is a full-stack task management system built with Flask, SQLAlchemy, JWT authentication, PostgreSQL, and a Bootstrap frontend.

## Features

- User registration and login with hashed passwords
- JWT-protected REST APIs
- Project CRUD
- Task creation, update, deletion, search, pagination, and filters
- Priority, status, and due-date tracking
- Dashboard analytics for completion rate, high-priority work, and tasks due today
- Docker Compose setup with PostgreSQL
- Pytest coverage for auth, projects, tasks, search, and dashboard metrics

## Project Structure

```text
backend/
  app.py
  config.py
  models/
  routes/
  services/
  utils/
frontend/
  css/
  js/
  pages/
  index.html
tests/
docker-compose.yml
Dockerfile
requirements.txt
```

## Local Setup

Create and activate a virtual environment, then install dependencies:

```bash
pip install -r requirements.txt
```

Run the Flask app:

```bash
python -m backend.app
```

Open `http://localhost:5000`.

By default, local development uses SQLite at `instance/taskflow.db`. To use PostgreSQL, set `DATABASE_URL` from `.env.example`.

## Docker

Start the application and PostgreSQL:

```bash
docker compose up --build
```

The app runs at `http://localhost:5000`.

## API Summary

Auth:

- `POST /api/auth/register`
- `POST /api/auth/login`

Projects:

- `GET /api/projects`
- `POST /api/projects`
- `PUT /api/projects/<id>`
- `DELETE /api/projects/<id>`

Tasks:

- `GET /api/tasks?page=1&status=completed&priority=high`
- `POST /api/tasks`
- `PUT /api/tasks/<id>`
- `DELETE /api/tasks/<id>`
- `GET /api/tasks/search?q=meeting`

Dashboard:

- `GET /api/dashboard`

## Tests

```bash
pytest --cov=backend
```

## Deployment Notes

For Render or Railway:

- Provision a PostgreSQL database
- Set `DATABASE_URL`
- Set a strong `JWT_SECRET_KEY`
- Run migrations or initialize the database before first use
- Serve the app over HTTPS
