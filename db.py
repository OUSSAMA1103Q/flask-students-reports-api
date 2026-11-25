from flask_sqlalchemy import SQLAlchemy

# One shared database handle for the whole app.
# app.py connects it to the Flask app with db.init_app(app).
db = SQLAlchemy()
