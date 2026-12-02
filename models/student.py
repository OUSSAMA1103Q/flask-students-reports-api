from db import db
from models.student_project import student_project


class StudentModel(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    fname = db.Column(db.String(20), unique=True, nullable=False)
    lname = db.Column(db.String(20), unique=True, nullable=False)

    # MANY-TO-MANY with ResearchProjectModel, through the student_project table.
    # Reports are no longer attached to a student directly: a student reaches
    # them through their projects (student -> projects -> reports).
    projects = db.relationship(
        "ResearchProjectModel",
        secondary=student_project,
        back_populates="students",
        lazy="dynamic",
    )

    #lazy="dynamic" ==> Returns a query object instead of a pre-loaded Python list
