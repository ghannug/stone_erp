import frappe

def execute(filters=None):
    filters = filters or {}

    columns = [
        {"label": "Block ID",        "fieldname": "block_id",          "fieldtype": "Data",     "width": 180},
        {"label": "Receipt No",      "fieldname": "parent",            "fieldtype": "Link",     "options": "Stone Receipt", "width": 140},
        {"label": "Date",            "fieldname": "posting_date",      "fieldtype": "Date",     "width": 100},
        {"label": "Seq",             "fieldname": "block_sequence",    "fieldtype": "Int",      "width": 50},
        {"label": "Stone Type",      "fieldname": "stone_type",        "fieldtype": "Link",     "options": "Stone Type",    "width": 120},
        {"label": "Quality",         "fieldname": "quality_category",  "fieldtype": "Link",     "options": "Stone Category","width": 120},
        {"label": "Length",          "fieldname": "length",            "fieldtype": "Float",    "width": 70},
        {"label": "Width",           "fieldname": "width",             "fieldtype": "Float",    "width": 70},
        {"label": "Height",          "fieldname": "height",            "fieldtype": "Float",    "width": 70},
        {"label": "Calc. Qty (m³)",  "fieldname": "calculated_quantity","fieldtype": "Float",   "width": 100},
        {"label": "Adj. Qty (m³)",   "fieldname": "adjusted_quantity", "fieldtype": "Float",    "width": 100},
        {"label": "Weight (T)",      "fieldname": "weight",            "fieldtype": "Float",    "width": 90},
        {"label": "Receipt Type",    "fieldname": "receipt_type",      "fieldtype": "Data",     "width": 100},
    ]

    conditions = "sr.docstatus != 2"
    if filters.get("from_date"):
        conditions += " AND sr.posting_date >= %(from_date)s"
    if filters.get("to_date"):
        conditions += " AND sr.posting_date <= %(to_date)s"
    if filters.get("stone_type"):
        conditions += " AND sr.stone_type = %(stone_type)s"
    if filters.get("receipt_type"):
        conditions += " AND sr.receipt_type = %(receipt_type)s"

    data = frappe.db.sql(f"""
        SELECT
            srb.block_id, srb.parent, sr.posting_date, srb.block_sequence,
            sr.stone_type, sr.quality_category,
            srb.length, srb.width, srb.height,
            srb.calculated_quantity, srb.adjusted_quantity, sr.total_truck_weight,
            sr.receipt_type
        FROM `tabStone Receipt Block` srb
        INNER JOIN `tabStone Receipt` sr ON sr.name = srb.parent
        WHERE {conditions}
        ORDER BY sr.posting_date DESC, srb.parent, srb.block_sequence
    """, filters, as_dict=True)

    return columns, data