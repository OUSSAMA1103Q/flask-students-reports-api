import os

from flask import Flask
from flask_smorest import Api

from db import db
# Importing the models registers the two tables with SQLAlchemy.
from models import ReportModel, StudentModel  # noqa: F401
from resources.report import blp as ReportBlueprint
from resources.research_project import blp as ResearchProjectBlueprint
from resources.student import blp as StudentBlueprint

app = Flask(__name__)

# --- flask-smorest / OpenAPI settings ------------------------------------
app.config["PROPAGATE_EXCEPTIONS"] = True
app.config["API_TITLE"] = "University Report REST API"
app.config["API_VERSION"] = "v1"
app.config["OPENAPI_VERSION"] = "3.0.3"
app.config["OPENAPI_URL_PREFIX"] = "/"
app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"

# --- Database ------------------------------------------------------------
# Read DATABASE_URL from the environment (Docker sets it),
# otherwise fall back to a local SQLite file: instance/data.db
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///data.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Create the tables (if they do not exist yet) when the app starts.
with app.app_context():
    db.create_all()

# --- Register the blueprints --------------------------------------------
api = Api(app)
api.register_blueprint(StudentBlueprint)
api.register_blueprint(ResearchProjectBlueprint)
api.register_blueprint(ReportBlueprint)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
