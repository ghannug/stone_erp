import frappe

def execute(filters=None):
    filters = filters or {}

    columns = [
        {"label": "Receipt No",     "fieldname": "name",             "fieldtype": "Link",     "options": "Stone Receipt", "width": 140},
        {"label": "Date",           "fieldname": "posting_date",     "fieldtype": "Date",     "width": 100},
        {"label": "Receipt Type",   "fieldname": "receipt_type",     "fieldtype": "Data",     "width": 110},
        {"label": "Purpose",        "fieldname": "purpose",          "fieldtype": "Data",     "width": 110},
        {"label": "Vehicle No",     "fieldname": "vehicle_number",   "fieldtype": "Data",     "width": 110},
        {"label": "Stone Type",     "fieldname": "stone_type",       "fieldtype": "Link",     "options": "Stone Type",    "width": 120},
        {"label": "Quality",        "fieldname": "quality_category", "fieldtype": "Link",     "options": "Stone Category","width": 120},
        {"label": "Total Blocks",   "fieldname": "total_blocks",     "fieldtype": "Int",      "width": 90},
        {"label": "Weight (T)",     "fieldname": "total_truck_weight","fieldtype": "Float",   "width": 90},
        {"label": "Volume (m³)",    "fieldname": "total_calculated_volume", "fieldtype": "Float", "width": 90},
        {"label": "Supplier",       "fieldname": "supplier",         "fieldtype": "Link",     "options": "Supplier",      "width": 130},
        {"label": "Customer",       "fieldname": "customer",         "fieldtype": "Link",     "options": "Customer",      "width": 130},
        {"label": "Purchase Value", "fieldname": "total_purchase_value","fieldtype": "Currency","width": 120},
        {"label": "Status",         "fieldname": "docstatus",        "fieldtype": "Data",     "width": 80},
    ]

    conditions = "1=1"
    if filters.get("from_date"):
        conditions += f" AND sr.posting_date >= %(from_date)s"
    if filters.get("to_date"):
        conditions += f" AND sr.posting_date <= %(to_date)s"
    if filters.get("receipt_type"):
        conditions += f" AND sr.receipt_type = %(receipt_type)s"
    if filters.get("stone_type"):
        conditions += f" AND sr.stone_type = %(stone_type)s"

    data = frappe.db.sql(f"""
        SELECT
            sr.name, sr.posting_date, sr.receipt_type, sr.purpose,
            sr.vehicle_number, sr.stone_type, sr.quality_category,
            sr.total_blocks, sr.total_truck_weight, sr.total_calculated_volume,
            sr.supplier, sr.customer, sr.total_purchase_value,
            CASE sr.docstatus WHEN 0 THEN 'Draft' WHEN 1 THEN 'Submitted' ELSE 'Cancelled' END AS docstatus
        FROM `tabStone Receipt` sr
        WHERE {conditions}
        ORDER BY sr.posting_date DESC, sr.name DESC
    """, filters, as_dict=True)

    return columns, data