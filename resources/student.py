from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from db import db
from models import ResearchProjectModel, StudentModel
from schemas import StudentSchema

blp = Blueprint("students", "resources.student",
                description="Operations on students")


@blp.route("/student/<int:student_id>")
class Student(MethodView):
    @blp.response(200, StudentSchema)
    def get(self, student_id):
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")
        return student

    def delete(self, student_id):
        """Deleting a student only removes their rows from the student_project
        table. The research projects stay, because other students may be on them."""
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")

        db.session.delete(student)
        db.session.commit()
        return {"message": "Student deleted"}, 200


@blp.route("/student")
class StudentList(MethodView):
    @blp.response(200, StudentSchema(many=True))
    def get(self):
        return StudentModel.query.all()

    @blp.arguments(StudentSchema)
    @blp.response(201, StudentSchema)
    def post(self, student_data):
        student = StudentModel(**student_data)
        try:
            db.session.add(student)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(
                400,
                message="A student with that name already exists.",
            )
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred creating the student.")

        return student


@blp.route("/student/<int:student_id>/research-project/<int:project_id>")
class StudentResearchProject(MethodView):
    """The two endpoints that manage the many-to-many link itself:
    adding a student to a research project, and taking them off it."""

    @blp.response(201, StudentSchema)
    def post(self, student_id, project_id):
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")

        project = db.session.get(ResearchProjectModel, project_id)
        if project is None:
            abort(404, message="Research project not found.")

        if student.projects.filter_by(id=project_id).first() is not None:
            abort(400, message="Student is already on this research project.")

        try:
            student.projects.append(project)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while linking the student.")

        return student

    @blp.response(200, StudentSchema)
    def delete(self, student_id, project_id):
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")

        project = db.session.get(ResearchProjectModel, project_id)
        if project is None:
            abort(404, message="Research project not found.")

        if student.projects.filter_by(id=project_id).first() is None:
            abort(404, message="Student is not on this research project.")

        try:
            student.projects.remove(project)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while unlinking the student.")

        return student
