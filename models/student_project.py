from db import db

# The junction (association) table that expresses the many-to-many link
# between students and research projects. It holds nothing but the two
# foreign keys; the pair itself is the primary key, so the same student
# cannot be attached to the same project twice.
student_project = db.Table(
    "student_project",
    db.Column(
        "student_id",
        db.Integer,
        db.ForeignKey("students.id"),
        primary_key=True,
    ),
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("research_projects.id"),
        primary_key=True,
    ),
)
