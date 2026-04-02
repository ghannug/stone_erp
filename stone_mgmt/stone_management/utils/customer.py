import re
import frappe
from frappe import _


def validate_customer_abbreviation(doc, method):
    if not doc.customer_abbreviation:
        doc.customer_abbreviation = _generate_unique_abbreviation(
            doc.customer_name, doc.name
        )
        frappe.msgprint(
            _("Customer Abbreviation auto-generated: {0}").format(doc.customer_abbreviation),
            indicator="green",
            alert=True
        )
        return

    abbr = doc.customer_abbreviation.strip().upper()

    if not re.match(r'^[A-Z0-9]+$', abbr):
        frappe.throw(
            _("Customer Abbreviation '{0}' can only contain letters and numbers.").format(abbr)
        )

    if len(abbr) > 6:
        frappe.throw(
            _("Customer Abbreviation '{0}' must be 6 characters or less.").format(abbr)
        )

    existing = frappe.db.get_value(
        "Customer",
        {"customer_abbreviation": abbr, "name": ("!=", doc.name)},
        "customer_name"
    )
    if existing:
        frappe.throw(
            _("Abbreviation '{0}' is already used by '{1}'. Please choose a different one.")
            .format(abbr, existing)
        )

    doc.customer_abbreviation = abbr


def _generate_unique_abbreviation(customer_name, docname):
    """Generate abbreviation and auto-increment if duplicate exists."""
    words = customer_name.strip().split()
    if len(words) == 1:
        base = words[0][:3].upper()
    else:
        base = "".join(w[0] for w in words if w)[:4].upper()

    # Check if base is unique
    abbr = base
    counter = 2
    while frappe.db.get_value(
        "Customer",
        {"customer_abbreviation": abbr, "name": ("!=", docname)},
        "customer_name"
    ):
        abbr = f"{base}{counter}"
        counter += 1
        if counter > 99:
            frappe.throw(_("Could not auto-generate a unique abbreviation for '{0}'.").format(customer_name))

    return abbr