from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from db import db
from models import ResearchProjectModel
from schemas import ResearchProjectSchema, ResearchProjectUpdateSchema

blp = Blueprint("research-projects", "resources.research_project",
                description="Operations on research projects")


@blp.route("/research-project/<int:project_id>")
class ResearchProject(MethodView):
    @blp.response(200, ResearchProjectSchema)
    def get(self, project_id):
        project = db.session.get(ResearchProjectModel, project_id)
        if project is None:
            abort(404, message="Research project not found.")
        return project

    @blp.arguments(ResearchProjectUpdateSchema)
    @blp.response(200, ResearchProjectSchema)
    def put(self, project_data, project_id):
        project = db.session.get(ResearchProjectModel, project_id)
        if project is None:
            abort(404, message="Research project not found.")

        if "title" in project_data:
            project.title = project_data["title"]
        if "description" in project_data:
            project.description = project_data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(400, message="A research project with that title already exists.")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while updating the research project.")

        return project

    def delete(self, project_id):
        """Deleting a project deletes its reports too, and removes its rows
        from the student_project table. The students themselves are kept."""
        project = db.session.get(ResearchProjectModel, project_id)
        if project is None:
            abort(404, message="Research project not found.")

        try:
            db.session.delete(project)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while deleting the research project.")

        return {"message": "Research project deleted."}


@blp.route("/research-project")
class ResearchProjectList(MethodView):
    @blp.response(200, ResearchProjectSchema(many=True))
    def get(self):
        return ResearchProjectModel.query.all()

    @blp.arguments(ResearchProjectSchema)
    @blp.response(201, ResearchProjectSchema)
    def post(self, project_data):
        project = ResearchProjectModel(**project_data)
        try:
            db.session.add(project)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(400, message="A research project with that title already exists.")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while creating the research project.")

        return project
