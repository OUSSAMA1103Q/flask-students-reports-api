from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ReportModel, StudentModel
from schemas import ReportSchema, ReportUpdateSchema

blp = Blueprint("Reports", "reports", description="Operations on reports")


@blp.route("/report/<int:report_id>")
class Report(MethodView):
    @blp.response(200, ReportSchema)
    def get(self, report_id):
        """Get one report, with the student it belongs to."""
        report = db.session.get(ReportModel, report_id)
        if report is None:
            abort(404, message="Report not found.")
        return report

    @blp.arguments(ReportUpdateSchema)
    @blp.response(200, ReportSchema)
    def put(self, report_data, report_id):
        """Update a report. Send title, type, or both."""
        report = db.session.get(ReportModel, report_id)
        if report is None:
            abort(404, message="Report not found.")

        if "title" in report_data:
            report.title = report_data["title"]
        if "type" in report_data:
            report.type = report_data["type"]

        # The same student cannot have two reports with the same title + type.
        duplicate = ReportModel.query.filter(
            ReportModel.title == report.title,
            ReportModel.type == report.type,
            ReportModel.student_id == report.student_id,
            ReportModel.id != report.id,
        ).first()
        if duplicate is not None:
            db.session.rollback()
            abort(400, message="Report already exists for this student.")

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while updating the report.")

        return report

    def delete(self, report_id):
        """Delete a report."""
        report = db.session.get(ReportModel, report_id)
        if report is None:
            abort(404, message="Report not found.")

        try:
            db.session.delete(report)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while deleting the report.")

        return {"message": "Report deleted."}


@blp.route("/report")
class ReportList(MethodView):
    @blp.response(200, ReportSchema(many=True))
    def get(self):
        """List every report."""
        return ReportModel.query.all()

    @blp.arguments(ReportSchema)
    @blp.response(201, ReportSchema)
    def post(self, report_data):
        """Create a report. title, type and student_id are required."""
        student = db.session.get(StudentModel, report_data["student_id"])
        if student is None:
            abort(404, message="Student not found.")

        existing = ReportModel.query.filter_by(
            title=report_data["title"],
            type=report_data["type"],
            student_id=report_data["student_id"],
        ).first()
        if existing is not None:
            abort(400, message="Report already exists for this student.")

        report = ReportModel(**report_data)
        try:
            db.session.add(report)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="Database error while creating the report.")

        return report
