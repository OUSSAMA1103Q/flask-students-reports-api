# Students & Reports REST API

A small REST API built with **Flask** that manages students and the reports they write. Data is stored in a **SQLite database** through **Flask-SQLAlchemy** (two tables: `students` and `reports`). The API is documented with **flask-smorest**, which also serves an interactive **Swagger UI**. Every response, including errors, is JSON.

> **What changed (database phase):** data used to live in plain Python lists/dictionaries in memory. It is now stored in a real **SQLite database** with two related tables, so it survives restarts (when using the Docker volume) and enforces real constraints like foreign keys and uniqueness.

## Database schema

**`students` table**

| Column | Type | Rules |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `fname` | VARCHAR(80) | Not null |
| `lname` | VARCHAR(80) | Not null |

- **Unique rule:** no two students can share the same `fname` + `lname` (`uq_student_name`).

**`reports` table**

| Column | Type | Rules |
|---|---|---|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | VARCHAR(120) | Not null |
| `type` | VARCHAR(80) | Not null |
| `student_id` | INTEGER | Not null, **foreign key → `students.id`** |

- **Unique rule:** no two reports can share the same `title` + `type` + `student_id` (`uq_report_title_type_student`).

**Relationship:** one student has many reports (`reports.student_id → students.id`). **Deleting a student also deletes all of their reports** (cascade delete).

## Endpoints

Base URL: `http://127.0.0.1:5000`

**Students**

| Method | URL | Description |
|---|---|---|
| GET | `/student` | List all students |
| GET | `/student/<id>` | Get one student by id |
| POST | `/student` | Create a student (body: `fname`, `lname`) |
| PUT | `/student/<id>` | Update a student (body: `fname`, `lname`) |
| DELETE | `/student/<id>` | Delete a student **and all their reports** |

**Reports**

| Method | URL | Description |
|---|---|---|
| GET | `/report` | List all reports |
| GET | `/report/<id>` | Get one report by id |
| POST | `/report` | Create a report (body: `title`, `type`, `student_id`) |
| PUT | `/report/<id>` | Update a report (body: `title`, `type`) |
| DELETE | `/report/<id>` | Delete a report |

**Interactive docs (Swagger UI):** http://127.0.0.1:5000/swagger-ui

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
