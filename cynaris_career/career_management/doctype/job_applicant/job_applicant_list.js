
frappe.listview_settings["Job Applicant"] = {
    add_fields: ["pipeline_stage"],

    get_indicator: function (doc) {
        const colors = {
            "Screening": "blue",
            "Technical Round 1": "orange",
            "Technical Round 2": "yellow",
            "HR Round": "purple",
            "Offered": "green",
            "Rejected": "red"
        };

        return [
            __(doc.pipeline_stage),
            colors[doc.pipeline_stage] || "gray",
            "pipeline_stage,=," + doc.pipeline_stage
        ];
    }
};
