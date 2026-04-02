frappe.query_reports["Stone Receipt Register"] = {
    filters: [
        { fieldname: "from_date",    label: __("From Date"),    fieldtype: "Date", default: frappe.datetime.month_start() },
        { fieldname: "to_date",      label: __("To Date"),      fieldtype: "Date", default: frappe.datetime.month_end() },
        { fieldname: "receipt_type", label: __("Receipt Type"), fieldtype: "Select", options: "\nOwn Purchase\nJob Work" },
        { fieldname: "stone_type",   label: __("Stone Type"),   fieldtype: "Link", options: "Stone Type" },
    ]
};