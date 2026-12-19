import frappe
import requests
from io import BytesIO
from pypdf import PdfReader
from docx import Document as DocxDocument
from frappe.model.document import Document


class JobApplicant(Document):
    pass


@frappe.whitelist()
def generate_resume_summary(applicant_id):
    applicant = frappe.get_doc("Job Applicant", applicant_id)
    applicant.check_permission("write")

    if not applicant.resume_attachment:


        frappe.throw("Please upload a resume first.")

    file_name = frappe.db.get_value(
        "File",
        {
            "file_url": applicant.resume_attachment,
            "attached_to_doctype": "Job Applicant",
            "attached_to_name": applicant_id,
        },
        "name",
    )

    if not file_name:
        frappe.throw("Resume file could not be found.")

    file_doc = frappe.get_doc("File", file_name)
    file_content = file_doc.get_content()

    if isinstance(file_content, tuple):
        file_content = file_content[0]

    if len(file_content) > 5 * 1024 * 1024:
        frappe.throw("Please upload a resume smaller than 5 MB.")

    filename = applicant.resume_attachment.lower()

    try:
        if filename.endswith(".pdf"):
            reader = PdfReader(BytesIO(file_content))
            resume_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
        elif filename.endswith(".docx"):
            document = DocxDocument(BytesIO(file_content))
            resume_text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )
        else:
            frappe.throw("Only PDF and DOCX resumes are supported.")

    except Exception:
        frappe.throw(
            "Could not read this resume. Please upload a valid PDF or DOCX."
        )

    if not resume_text.strip():
        frappe.throw(
            "No readable text found. Please upload a text-based resume."
        )

    resume_text = resume_text[:15000]

    # Structured prompt: analyse only information stated in the resume.
    prompt = f"""
Analyse the following candidate resume.

Provide these sections:
1. Professional Profile
2. Education
3. Technical Skills
4. Work Experience and Projects
5. Key Strengths
6. Areas for Improvement
7. Suitable Career Roles

Do not invent information. If information is missing, say
"Not mentioned in the resume". Do not infer sensitive characteristics.

RESUME:
{resume_text}
"""

    groq_key = frappe.conf.get("groq_api_key")
    openrouter_key = frappe.conf.get("openrouter_api_key")

    headers = {"Content-Type": "application/json"}

    # Primary provider: Groq.
    if groq_key:
        try:
            response = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    **headers,
                    "Authorization": f"Bearer {groq_key}",
                },
                json={
                    "model": "openai/gpt-oss-120b",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                },
                timeout=40,
            )
            response.raise_for_status()
            summary = response.json()["choices"][0]["message"]["content"]

            applicant.ai_resume_summary = summary
            applicant.save()
            return {"summary": summary, "provider": "Groq"}

        except Exception:
            frappe.log_error(
                title="Groq Resume Analysis Failed",
                message="Groq failed. Trying OpenRouter fallback.",
            )

    # Fallback provider: OpenRouter.
    if openrouter_key:
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    **headers,
                    "Authorization": f"Bearer {openrouter_key}",
                },
                json={
                    "model": "openai/gpt-4o-mini",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                },
                timeout=40,
            )
            response.raise_for_status()
            summary = response.json()["choices"][0]["message"]["content"]

            applicant.ai_resume_summary = summary
            applicant.save()
            return {"summary": summary, "provider": "OpenRouter"}

        except Exception:
            frappe.log_error(
                title="OpenRouter Resume Analysis Failed",
                message="Both AI providers failed or returned an error.",
            )

    frappe.throw(
        "AI resume analysis is currently unavailable. "
        "Please check the API configuration and try again."
    )
