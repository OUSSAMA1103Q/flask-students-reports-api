# Students & Reports REST API

A small REST API built with **Flask** that manages students and the reports they write. Data is stored in a **SQLite database** through **Flask-SQLAlchemy** (two tables: `students` and `reports`). The API is documented with **flask-smorest**, which also serves an interactive **Swagger UI**. Every response, including errors, is JSON.

> **What changed (database phase):** data used to live in plain Python lists/dictionaries in memory. It is now stored in a real **SQLite database** with two related tables, so it survives restarts (when using the Docker volume) and enforces real constraints like foreign keys and uniqueness.

## Database schema

Four tables. Students and research projects are linked **many-to-many** through a
junction table; each report belongs to exactly **one** research project.

```
Student  n ────< student_project >──── n  ResearchProject  1 ────< n  Report
```

**`students` table**

| Column | Type | Rules |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `fname` | VARCHAR(20) | Not null, **unique** |
| `lname` | VARCHAR(20) | Not null, **unique** |

> `fname` and `lname` are unique *individually*: no two students may share a first
> name, and no two may share a last name.

**`research_projects` table**

| Column | Type | Rules |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | VARCHAR(120) | Not null, **unique** |
| `description` | VARCHAR(500) | Optional (nullable) |

**`student_project` table** (the junction table)

| Column | Type | Rules |
|---|---|---|
| `student_id` | INTEGER | Part of primary key, FK → `students.id` |
| `project_id` | INTEGER | Part of primary key, FK → `research_projects.id` |

The pair `(student_id, project_id)` is the primary key, so the same student cannot
be attached to the same project twice.

**`reports` table**

| Column | Type | Rules |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | VARCHAR(80) | Not null |
| `type` | VARCHAR(20) | Not null |
| `project_id` | INTEGER | Not null, **foreign key → `research_projects.id`** |

Reports are **not** attached to a student directly. A student reaches their reports
through their projects: `student → projects → reports`.

### Deletion rules

| Deleting a... | Effect |
|---|---|
| **student** | Only their `student_project` rows go. Projects and reports are kept (other students may be on those projects). |
| **research project** | Its reports are deleted (cascade), and its `student_project` rows go. The students themselves are kept. |
| **report** | Nothing else is affected. |

### Foreign keys

SQLite disables foreign keys by default (`PRAGMA foreign_keys = 0`), which would let
the database store a report pointing at a project that does not exist. `db.py`
registers a connection listener that runs `PRAGMA foreign_keys=ON` on **every** new
connection, so the database itself rejects broken links.

## Endpoints

Base URL: `http://127.0.0.1:5000` — 16 endpoints in total.

**Students (4)**

| Method | URL | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/student` | – | 200 | – |
| GET | `/student/<id>` | – | 200 | 404 |
| POST | `/student` | `fname`, `lname` | 201 | 400, 422 |
| DELETE | `/student/<id>` | – | 200 | 404 |

**Research projects (5)**

| Method | URL | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/research-project` | – | 200 | – |
| GET | `/research-project/<id>` | – | 200 | 404 |
| POST | `/research-project` | `title`, `description` (optional) | 201 | 400, 422 |
| PUT | `/research-project/<id>` | any of `title`, `description` | 200 | 400, 404 |
| DELETE | `/research-project/<id>` | – | 200 | 404 |

**Student ↔ research project link (2)**

| Method | URL | Body | Success | Errors |
|---|---|---|---|---|
| POST | `/student/<sid>/research-project/<pid>` | – | 201 | 400, 404 |
| DELETE | `/student/<sid>/research-project/<pid>` | – | 200 | 404 |

**Reports (5)**

| Method | URL | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/report` | – | 200 | – |
| GET | `/report/<id>` | – | 200 | 404 |
| POST | `/report` | `title`, `type`, `project_id` | 201 | 404, 422 |
| PUT | `/report/<id>` | any of `title`, `type`, `project_id` (all three required if the id does not exist yet) | 200 | 400, 404 |
| DELETE | `/report/<id>` | – | 200 | 404 |

**Interactive docs (Swagger UI):** http://127.0.0.1:5000/swagger-ui

### Response shapes

```json
GET /student/1
{ "id": 1, "fname": "John", "lname": "Doe",
  "projects": [ { "id": 1, "title": "Water quality", "description": "River study" } ] }

GET /research-project/1
{ "id": 1, "title": "Water quality", "description": "River study",
  "students": [ { "id": 1, "fname": "John", "lname": "Doe" } ],
  "reports":  [ { "id": 1, "title": "first work", "type": "mini" } ] }

GET /report/1
{ "id": 1, "title": "first work", "type": "mini",
  "project": { "id": 1, "title": "Water quality", "description": "River study" } }
```

`project_id` is accepted when writing a report but is not returned — the nested
`project` object is returned instead.

## Run locally

Requires Python 3.

```bash
# 1. Install the dependencies
pip install -r requirements.txt

# 2. Start the server
python app.py
```

The API runs at `http://127.0.0.1:5000`. On first start, the SQLite database file is created automatically at **`instance/data.db`**.

## Run with Docker

The API is containerized with a `Dockerfile` (python:3.12-slim + gunicorn) and a `docker-compose.yml`. The image is published on Docker Hub: **https://hub.docker.com/r/boughdiri/flask-students-reports-api**

### Run from Docker Hub (quickest — no need to clone)

```bash
docker pull boughdiri/flask-students-reports-api:latest
docker run -d -p 5000:5000 boughdiri/flask-students-reports-api:latest
```

### Run from source (with Docker Compose)

```bash
# Build the image and start the container in the background
docker compose up -d --build

# Follow the logs (Ctrl+C to stop following)
docker compose logs -f api

# Stop and remove the container
docker compose down
```

In Docker, the database lives in a **named volume `student_data`** (mounted at `/app/data` inside the container), so the data **survives** `docker compose down` and restarts. To wipe it, remove the volume with `docker compose down -v`.

> **Important:** don't run `python app.py` and the Docker container at the same time — both listen on port `5000`, so the second one will fail to bind. Stop one before starting the other.

## Notes

- With Docker, data persists in the `student_data` volume. Running locally, data persists in `instance/data.db`.
- To empty the tables (and reset the id counters) without dropping them, run `python reset_db.py`.

## Author

**Oussama Boughdiri**, Tunis Business School
