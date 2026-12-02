from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ReportModel, ResearchProjectModel
from schemas import ReportSchema, ReportUpdateSchema

blp = Blueprint("reports", "resources.report",
                description="Operations on reports")


def _project_must_exist(project_id):
    """A report belongs to exactly one research project. SQLite now enforces the
    foreign key as well (see db.py), but checking here turns a database error
    into a clean 404."""
    if db.session.get(ResearchProjectModel, project_id) is None:
        abort(404, message="Research project not found.")


@blp.route("/report/<int:report_id>")
class Report(MethodView):
    @blp.response(200, ReportSchema)
    def get(self, report_id):
        report = db.session.get(ReportModel, report_id)
        if report is None:
            abort(404, message="Report not found.")
        return report

    def delete(self, report_id):
        report = db.session.get(ReportModel, report_id)
        if report is None:
            abort(404, message="Report not found.")

        db.session.delete(report)
        db.session.commit()
        return {"message": "Report deleted."}

    @blp.arguments(ReportUpdateSchema)
    @blp.response(200, ReportSchema)
    def put(self, report_data, report_id):
        report = db.session.get(ReportModel, report_id)

        if report:
            # Update only the fields that were actually sent.
            if "project_id" in report_data:
                _project_must_exist(report_data["project_id"])
                report.project_id = report_data["project_id"]
            if "title" in report_data:
                report.title = report_data["title"]
            if "type" in report_data:
                report.type = report_data["type"]
        else:
            # Creating a report needs all three fields, project_id included.
            missing = [f for f in ("title", "type", "project_id") if f not in report_data]
            if missing:
                abort(
                    400,
                    message="Missing fields to create a report: " + ", ".join(missing) + ".",
                )
            _project_must_exist(report_data["project_id"])
            report = ReportModel(id=report_id, **report_data)
            db.session.add(report)

        try:
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while updating the report.")

        return report


@blp.route("/report")
class ReportList(MethodView):
    @blp.response(200, ReportSchema(many=True))
    def get(self):
        return ReportModel.query.all()

    @blp.arguments(ReportSchema)
    @blp.response(201, ReportSchema)
    def post(self, report_data):
        _project_must_exist(report_data["project_id"])

        report = ReportModel(**report_data)
        try:
            db.session.add(report)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message="An error occurred while inserting the report.")

        return report
