from marshmallow import Schema, fields


#Plain schemas define the basic attributes of each entity, with no relationships.
#They are what gets nested inside the other schemas.
class PlainReportSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    type = fields.Str(required=True)

# Understanding dump_only
# It means that the id is generated or managed by the database and should not be provided by the client when creating a report.


class PlainStudentSchema(Schema):
    id = fields.Int(dump_only=True)
    fname = fields.Str(required=True)
    lname = fields.Str(required=True)


class PlainResearchProjectSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    description = fields.Str(allow_none=True)


#Relational schemas inherit from the plain ones and add the relationship fields.
class ReportSchema(PlainReportSchema):
    # A report belongs to one research project, not to a student.
    project_id = fields.Int(required=True, load_only=True)
    project = fields.Nested(PlainResearchProjectSchema(), dump_only=True)


class ReportUpdateSchema(Schema):
    title = fields.Str()
    type = fields.Str()
    # project_id is needed so PUT can also CREATE a report that does not exist yet.
    project_id = fields.Int()


class StudentSchema(PlainStudentSchema):
    # Many-to-many: the projects this student works on.
    projects = fields.List(
        fields.Nested(PlainResearchProjectSchema()), dump_only=True
    )


class ResearchProjectSchema(PlainResearchProjectSchema):
    # Both sides of the project: its students (many-to-many) and its reports.
    students = fields.List(fields.Nested(PlainStudentSchema()), dump_only=True)
    reports = fields.List(fields.Nested(PlainReportSchema()), dump_only=True)


class ResearchProjectUpdateSchema(Schema):
    title = fields.Str()
    description = fields.Str(allow_none=True)
