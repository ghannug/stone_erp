import frappe
from frappe import _
from frappe.model.document import Document


class CustomerSawingRate(Document):

    def validate(self):
        self._validate_no_duplicate_quality_machine()

    def _validate_no_duplicate_quality_machine(self):
        seen = set()
        for row in self.rates:
            key = (row.quality, row.machine)
            if key in seen:
                frappe.throw(
                    _("Row {0}: Duplicate combination of Quality '{1}' and Machine '{2}'. "
                      "Each quality-machine pair must be unique.")
                    .format(row.idx, row.quality, row.machine)
                )
            seen.add(key)


@frappe.whitelist()
def get_current_sawing_rates(customer, quality, machine):
    """
    Returns the most recent active sawing rate for a
    given customer + quality + machine combination.
    Called from client script to display current rates.
    """
    result = frappe.db.sql("""
        SELECT
            csri.toda_rate, csri.peta_rate, csri.center_rate,
            csri.tc_rate, csri.pc_rate,
            csr.effective_from, csr.name as rate_doc
        FROM `tabCustomer Sawing Rate Item` csri
        INNER JOIN `tabCustomer Sawing Rate` csr ON csr.name = csri.parent
        WHERE csr.customer = %s
          AND csri.quality  = %s
          AND csri.machine  = %s
          AND csr.docstatus != 2
        ORDER BY csr.effective_from DESC
        LIMIT 1
    """, (customer, quality, machine), as_dict=True)

    return result[0] if result else None


@frappe.whitelist()
def get_all_current_rates_for_customer(customer):
    """
    Returns all latest rates per quality+machine for a customer.
    Used to show full rate history on the form.
    """
    result = frappe.db.sql("""
        SELECT
            csri.quality, csri.machine,
            csri.toda_rate, csri.peta_rate, csri.center_rate,
            csri.tc_rate, csri.pc_rate,
            csr.effective_from
        FROM `tabCustomer Sawing Rate Item` csri
        INNER JOIN `tabCustomer Sawing Rate` csr ON csr.name = csri.parent
        INNER JOIN (
            SELECT csri2.quality, csri2.machine, MAX(csr2.effective_from) AS max_date
            FROM `tabCustomer Sawing Rate Item` csri2
            INNER JOIN `tabCustomer Sawing Rate` csr2 ON csr2.name = csri2.parent
            WHERE csr2.customer = %s AND csr2.docstatus != 2
            GROUP BY csri2.quality, csri2.machine
        ) latest ON csri.quality = latest.quality
                       AND csri.machine = latest.machine
                       AND csr.effective_from = latest.max_date
        WHERE csr.customer = %s
          AND csr.docstatus != 2
        ORDER BY csri.quality, csri.machine
    """, (customer, customer), as_dict=True)

    return result