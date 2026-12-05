# DevPulse Bug Triage & SQL Analytics API

A backend REST API built with **Python, FastAPI, and MySQL** to log application stack traces, classify error severity, record atomic bug resolutions, and aggregate project health metrics.

## Tech Stack
- **Backend:** Python 3.13, FastAPI, Pydantic, Uvicorn
- **Database:** MySQL (`mysql-connector-python`)

## Database Schema
- `projects`: Tracks registered repositories.
- `error_logs`: Stores raw tracebacks, classified severity (`ENUM`), root cause summaries, and `OPEN`/`RESOLVED` status.
- `resolutions`: Stores 1-to-1 resolution notes (`UNIQUE` foreign key) linked to resolved logs.

## API Endpoints
- `POST /logs/analyze` — Classifies a raw traceback and logs it under a project.
- `PATCH /logs/{log_id}/resolve` — Atomically records a fix in `resolutions` and updates `error_logs` to `RESOLVED`.
- `GET /analytics/summary` — Uses `LEFT JOIN`, `GROUP BY`, and conditional `SUM(CASE WHEN ...)` to return total, open, and resolved error counts per project.

## How to Run
1. Run `schema.sql` in MySQL to set up `devpulse_db`.
2. Install dependencies: `pip install fastapi uvicorn mysql-connector-python`
3. Set your database password and start the server:
   ```powershell
   $env:DB_PASSWORD="your_mysql_password"
   uvicorn devpulse_api:app --reload
   ```