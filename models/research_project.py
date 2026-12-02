from db import db
from models.student_project import student_project


class ResearchProjectModel(db.Model):
    __tablename__ = "research_projects"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(500), nullable=True)

    # MANY-TO-MANY: a project has many students, a student has many projects.
    # secondary=student_project tells SQLAlchemy to go through the junction table.
    # No delete cascade here on purpose: deleting a project must NOT delete the
    # students (they may be on other projects). SQLAlchemy removes only the
    # matching rows of the junction table.
    students = db.relationship(
        "StudentModel",
        secondary=student_project,
        back_populates="projects",
        lazy="dynamic",
    )

    # ONE-TO-MANY: a project has many reports, and deleting the project
    # deletes its reports with it.
    reports = db.relationship(
        "ReportModel",
        back_populates="project",
        lazy="dynamic",
        cascade="all, delete",
    )
