import frappe
from frappe import _
from frappe.model.document import Document


class CustomerEdgeCuttingRate(Document):

    def validate(self):
        self._validate_no_duplicate_quality()

    def _validate_no_duplicate_quality(self):
        seen = set()
        for row in self.rates:
            if row.quality in seen:
                frappe.throw(
                    _("Row {0}: Quality '{1}' is duplicated. "
                      "Each quality must appear only once.")
                    .format(row.idx, row.quality)
                )
            seen.add(row.quality)


@frappe.whitelist()
def get_current_edge_cutting_rate(customer, quality):
    """
    Returns the most recent edge cutting rate for
    a given customer + quality combination.
    """
    result = frappe.db.sql("""
        SELECT
            ceci.tiling_rate,
            cec.effective_from,
            cec.name as rate_doc
        FROM `tabCustomer Edge Cutting Rate Item` ceci
        INNER JOIN `tabCustomer Edge Cutting Rate` cec ON cec.name = ceci.parent
        WHERE cec.customer = %s
          AND ceci.quality  = %s
          AND cec.docstatus != 2
        ORDER BY cec.effective_from DESC
        LIMIT 1
    """, (customer, quality), as_dict=True)

    return result[0] if result else None