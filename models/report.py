from db import db


class ReportModel(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(80), nullable=False)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False,
    )

    # The student this report belongs to (the other side of the relationship).
    student = db.relationship("StudentModel", back_populates="reports")

    # No two reports may share the same title + type for the same student.
    __table_args__ = (
        db.UniqueConstraint(
            "title", "type", "student_id", name="uq_report_title_type_student"
        ),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "type": self.type,
            "student_id": self.student_id,
        }
