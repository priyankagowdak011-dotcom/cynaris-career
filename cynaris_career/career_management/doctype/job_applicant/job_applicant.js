
frappe.ui.form.on("Job Applicant", {
    refresh(frm) {
        // Show button only for saved applicant records
        if (!frm.is_new()) {
            frm.add_custom_button("Update Pipeline Stage", function () {

                // Create a dialog to select a stage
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

                        // Call the existing Python API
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
        }
    }
});
