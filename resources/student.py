from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import StudentModel
from schemas import StudentSchema, StudentUpdateSchema

blp = Blueprint("Students", "students", description="Operations on students")


@blp.route("/student/<int:student_id>")
class Student(MethodView):
    @blp.response(200, StudentSchema)
    def get(self, student_id):
        """Get one student, with their reports."""
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")
        return student

    @blp.arguments(StudentUpdateSchema)
    @blp.response(200, StudentSchema)
    def put(self, student_data, student_id):
        """Update a student. Send fname, lname, or both."""
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")

        if "fname" in student_data:
            student.fname = student_data["fname"]
        if "lname" in student_data:
            student.lname = student_data["lname"]

        # Another student may already have the new name.
        duplicate = StudentModel.query.filter(
            StudentModel.fname == student.fname,
            StudentModel.lname == student.lname,
            StudentModel.id != student.id,
        ).first()
        if duplicate is not None:
            db.session.rollback()
            abort(400, message="Student already exists.")

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while updating the student.")

        return student

    def delete(self, student_id):
        """Delete a student. Their reports are deleted too (cascade)."""
        student = db.session.get(StudentModel, student_id)
        if student is None:
            abort(404, message="Student not found.")

        try:
            db.session.delete(student)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while deleting the student.")

        return {"message": "Student deleted."}


@blp.route("/student")
class StudentList(MethodView):
    @blp.response(200, StudentSchema(many=True))
    def get(self):
        """List every student."""
        return StudentModel.query.all()

    @blp.arguments(StudentSchema)
    @blp.response(201, StudentSchema)
    def post(self, student_data):
        """Create a student. fname and lname are required."""
        existing = StudentModel.query.filter_by(
            fname=student_data["fname"],
            lname=student_data["lname"],
        ).first()
        if existing is not None:
            abort(400, message="Student already exists.")

        student = StudentModel(**student_data)
        try:
            db.session.add(student)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while creating the student.")

        return student
