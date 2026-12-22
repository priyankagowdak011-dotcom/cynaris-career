
import frappe
from frappe.model.document import Document


PIPELINE_STAGES = [
    "Screening",
    "Technical Round 1",
    "Technical Round 2",
    "HR Round",
    "Offered",
    "Rejected",
]


class Interview(Document):
    pass


@frappe.whitelist()
def update_pipeline_stage(applicant_id, stage):
    if stage not in PIPELINE_STAGES:
        frappe.throw("Invalid pipeline stage")

    if not frappe.db.exists("Job Applicant", applicant_id):
        frappe.throw("Job Applicant not found")

    applicant = frappe.get_doc("Job Applicant", applicant_id)
    applicant.pipeline_stage = stage
    applicant.save()

    return {
        "message": "Pipeline stage updated successfully",
        "applicant_id": applicant_id,
        "stage": stage,
    }
@frappe.whitelist()
def get_pipeline_stage_counts():
    today = frappe.utils.today()

    rows = frappe.db.sql(
        """
        SELECT pipeline_stage, COUNT(*) AS total
        FROM `tabJob Applicant`
        WHERE creation BETWEEN %s AND %s
        GROUP BY pipeline_stage
        """,
        (today + " 00:00:00", today + " 23:59:59"),
        as_dict=True,
    )

    counts = {stage: 0 for stage in PIPELINE_STAGES}

    for row in rows:
        if row.pipeline_stage in counts:
            counts[row.pipeline_stage] = row.total

    return counts

