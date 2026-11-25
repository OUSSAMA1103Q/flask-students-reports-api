"""Empty the students and reports tables in the local SQLite database.

Usage (from the OurAPI folder, with the app stopped is fine too):
    python reset_db.py

It reads the same DATABASE_URL the app uses (default: instance/data.db),
deletes every row, and resets the id counters so new ids start at 1.
It does NOT drop the tables, so the structure stays intact.
"""
import os

from app import app, db
from models import StudentModel, ReportModel


def reset():
    with app.app_context():
        before_s = StudentModel.query.count()
        before_r = ReportModel.query.count()

        # Delete reports first (they point to students via a foreign key).
        ReportModel.query.delete()
        StudentModel.query.delete()
        db.session.commit()

        print(f"before -> students: {before_s} | reports: {before_r}")
        print(
            f"after  -> students: {StudentModel.query.count()} "
            f"| reports: {ReportModel.query.count()}"
        )
        print("DB file:", db.engine.url.database)


if __name__ == "__main__":
    reset()
