from db import db


class StudentModel(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    fname = db.Column(db.String(80), nullable=False)
    lname = db.Column(db.String(80), nullable=False)

    # A student can have many reports. If the student is deleted,
    # their reports are deleted too (cascade).
    reports = db.relationship(
        "ReportModel",
        back_populates="student",
        cascade="all, delete-orphan",
    )

    # No two students may share the same first + last name.
    __table_args__ = (
        db.UniqueConstraint("fname", "lname", name="uq_student_name"),
    )

    def to_dict(self):
        return {"id": self.id, "fname": self.fname, "lname": self.lname}
