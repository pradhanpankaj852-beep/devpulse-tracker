# DevPulse — Bug Triage & SQL Analytics API

A RESTful backend service built with **Python, FastAPI, Pydantic, and MySQL** that ingests Python stack traces, classifies error patterns, manages bug resolution lifecycles, and serves open vs. resolved bug metrics across normalized relational tables.

---

## Key Features

- **Automated Stack-Trace Triage:** Parses and classifies incoming Python error logs (`ErrorLogRequest`) by exception type and severity.
- **Bug Resolution Lifecycle:** Updates bug resolution states (`ResolveRequest`) cleanly via `PATCH` endpoints.
- **Normalized Relational Schema:** Stores services, error logs, and resolution records across **3 normalized MySQL tables** with `FOREIGN KEY` constraints.
- **Real-Time Triage Metrics:** Aggregates open vs. resolved bug counts and breakdown analytics through a dedicated summary endpoint.
- **Interactive API Docs:** Automatic request validation via Pydantic and interactive testing through Swagger UI (`/docs`).

---

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **Database:** MySQL (Normalized Tables, Foreign Keys, SQL Aggregation Queries)
- **Tools:** Git, GitHub, Swagger / OpenAPI

---

## API Endpoints

| Method | Endpoint | Summary | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/logs/analyze` | Analyze Error | Classifies an incoming Python stack trace and records the bug entry |
| `PATCH` | `/logs/{log_id}/resolve` | Resolve Log | Marks a logged bug as resolved and stores resolution notes |
| `GET` | `/analytics/summary` | Analytics Summary | Returns open vs. resolved bug counts and triage analytics |

---

## Screenshots

### Swagger UI (`/docs`)
![Swagger UI Endpoints](screenshots/swagger-ui.png)

### Analytics Summary Response (`GET /analytics/summary`)
![Analytics Summary Output](screenshots/api-response.png)

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/pradhanpankaj852-beep/DevPulseTracker.git](https://github.com/pradhanpankaj852-beep/DevPulseTracker.git)
cd DevPulseTracker