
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
    counts = {}
    today = frappe.utils.today()

    for stage in PIPELINE_STAGES:
        counts[stage] = frappe.db.count(
            "Job Applicant",
            filters={
                "pipeline_stage": stage,
                "creation": [
                    "between",
                    [today + " 00:00:00", today + " 23:59:59"]
                ]
            }
        )

    return counts