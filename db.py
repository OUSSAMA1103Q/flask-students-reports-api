import sqlite3

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

# One shared database handle for the whole app.
# app.py connects it to the Flask app with db.init_app(app).
db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    """SQLite ships with foreign keys DISABLED (PRAGMA foreign_keys = 0), which
    means it would happily store a report pointing at a project that does not
    exist. The pragma is per-connection, so it has to be set every time a new
    connection is opened -- that is what this listener does.

    The isinstance check keeps it a no-op on any other database (Postgres,
    MySQL), which enforce foreign keys natively.
    """
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
