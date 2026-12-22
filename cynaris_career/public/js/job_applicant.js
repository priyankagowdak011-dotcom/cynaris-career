frappe.ui.form.on("Job Applicant", {
    refresh(frm) {
        // Update Pipeline Stage button
        if (!frm.is_new()) {
            frm.add_custom_button("Update Pipeline Stage", function () {
                const dialog = new frappe.ui.Dialog({
                    title: "Update Interview Stage",
                    fields: [
                        {
                            label: "Pipeline Stage",
                            fieldname: "stage",
                            fieldtype: "Select",
                            options: [
                                "Screening",
                                "Technical Round 1",
                                "Technical Round 2",
                                "HR Round",
                                "Offered",
                                "Rejected"
                            ],
                            default: frm.doc.pipeline_stage,
                            reqd: 1
                        }
                    ],
                    primary_action_label: "Update",
                    primary_action(values) {
                        frappe.call({
                            method: "cynaris_career.career_management.doctype.interview.interview.update_pipeline_stage",
                            args: {
                                applicant_id: frm.doc.name,
                                stage: values.stage
                            },
                            callback(response) {
                                if (response.message) {
                                    frappe.show_alert({
                                        message: "Pipeline stage updated successfully!",
                                        indicator: "green"
                                    });
                                    frm.reload_doc();
                                    dialog.hide();
                                }
                            }
                        });
                    }
                });
                dialog.show();
            });

            // Generate AI Resume Summary button
            if (frm.doc.resume_attachment) {
                frm.add_custom_button("Generate AI Summary", function () {
                    frappe.call({
                        method: "cynaris_career.career_management.doctype.job_applicant.job_applicant.generate_resume_summary",
                        args: {
                            applicant_id: frm.doc.name
                        },
                        freeze: true,
                        freeze_message: "Analysing resume with AI...",
                        callback(response) {
                            if (response.message && response.message.summary) {
                                frappe.show_alert({
                                    message: "AI Resume Summary generated successfully using " +
                                        response.message.provider,
                                    indicator: "green"
                                });
                                frm.reload_doc();
                            }
                        }
                    });
                });
            }
        }
    }
});
