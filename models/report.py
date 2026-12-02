from db import db


class ReportModel(db.Model):
    __tablename__ = "reports"   #Sets the SQL table name to reports.

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(80), unique=False, nullable=False)
    type = db.Column(db.String(20), unique=False, nullable=False)

    # A report now belongs to exactly one RESEARCH PROJECT (1,1 on the report
    # side), not to a student. nullable=False is what enforces that "exactly one".
    project_id = db.Column(
        db.Integer,
        db.ForeignKey("research_projects.id"),
        unique=False,
        nullable=False,
    )
    project = db.relationship("ResearchProjectModel", back_populates="reports")
