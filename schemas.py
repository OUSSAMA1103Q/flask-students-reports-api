from marshmallow import Schema, fields


class PlainStudentSchema(Schema):
    """A student on its own, without the related reports."""
    id = fields.Int(dump_only=True)
    fname = fields.Str(required=True)
    lname = fields.Str(required=True)


class PlainReportSchema(Schema):
    """A report on its own, without the related student."""
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True)
    type = fields.Str(required=True)


class StudentSchema(PlainStudentSchema):
    """A student plus the list of reports that belong to them."""
    reports = fields.List(fields.Nested(PlainReportSchema()), dump_only=True)


class StudentUpdateSchema(Schema):
    """Fields allowed in a PUT /student/<id>. Both are optional."""
    fname = fields.Str()
    lname = fields.Str()


class ReportSchema(PlainReportSchema):
    """A report plus the student it belongs to."""
    student_id = fields.Int(required=True)
    student = fields.Nested(PlainStudentSchema(), dump_only=True)


class ReportUpdateSchema(Schema):
    """Fields allowed in a PUT /report/<id>. Both are optional."""
    title = fields.Str()
    type = fields.Str()
