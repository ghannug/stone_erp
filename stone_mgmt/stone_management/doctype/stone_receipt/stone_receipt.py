import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import make_autoname


class StoneReceipt(Document):

    # ─────────────────────────────────────────
    # VALIDATE
    # ─────────────────────────────────────────
    def validate(self):
        self._validate_basics()
        self._sync_naming_series()
        self._calculate_block_quantities()
        self._allocate_block_weights()
        self._generate_block_ids()
        self._calculate_totals()
        self._validate_financials()

    def _validate_basics(self):
        if not self.total_blocks or self.total_blocks <= 0:
            frappe.throw(_("Total Blocks must be greater than 0."))

        if len(self.blocks) != self.total_blocks:
            frappe.throw(
                _("Number of block rows ({0}) must match Total Blocks ({1}).").format(
                    len(self.blocks), self.total_blocks
                )
            )

        for i, block in enumerate(self.blocks, 1):
            if not block.length or block.length <= 0:
                frappe.throw(_("Row {0}: Length must be greater than 0.").format(i))
            if not block.width or block.width <= 0:
                frappe.throw(_("Row {0}: Width must be greater than 0.").format(i))
            if not block.height or block.height <= 0:
                frappe.throw(_("Row {0}: Height must be greater than 0.").format(i))

        if self.receipt_type == "Own Purchase" and not self.supplier:
            frappe.throw(_("Supplier is mandatory for Own Purchase."))

        if self.receipt_type == "Job Work" and not self.customer:
            frappe.throw(_("Customer is mandatory for Job Work."))

        if self.receipt_type == "Own Purchase" and not self.rate_per_tonne:
            frappe.throw(_("Rate Per Tonne is mandatory for Own Purchase."))

    def _sync_naming_series(self):
        """Auto-switch naming series based on receipt type."""
        if self.receipt_type == "Own Purchase":
            self.naming_series = "SR-OWN-.YYYY.-.####"
        elif self.receipt_type == "Job Work":
            self.naming_series = "SR-JW-.YYYY.-.####"

    def _calculate_block_quantities(self):
        """Step 1: Calculate L×W×H in inches, convert to cubic feet."""
        for i, block in enumerate(self.blocks, 1):
            block.block_sequence = i
            # Dimensions in inches → volume in cubic feet (÷ 1728)
            block.calculated_quantity = (
                flt(block.length) * flt(block.width) * flt(block.height)
            ) * 80 / 1728000
            

        total_calc = sum(flt(b.calculated_quantity) for b in self.blocks)
        self.total_calculated_volume = total_calc

        actual_qty = flt(self.actual_total_quantity)
        if actual_qty and total_calc:
            self.difference_to_adjust = actual_qty - total_calc
            for block in self.blocks:
                block.adjusted_quantity = (
                    flt(block.calculated_quantity) / total_calc
                ) * actual_qty
        else:
            self.difference_to_adjust = 0
            for block in self.blocks:
                block.adjusted_quantity = block.calculated_quantity

    def _allocate_block_weights(self):
        """Allocate truck weight proportionally across blocks."""
        if not flt(self.total_truck_weight):
            return
        total_adj = sum(flt(b.adjusted_quantity) for b in self.blocks)
        if not total_adj:
            return
        for block in self.blocks:
            block.weight = (
                flt(block.adjusted_quantity) / total_adj
            ) * flt(self.total_truck_weight)

    def _generate_block_ids(self):
        """Generate unique Block IDs only for new rows (no existing block_id)."""
        import re
        year = frappe.utils.nowdate()[:4]

        if self.receipt_type == "Own Purchase":
            company_abbr = frappe.db.get_value("Company",
                frappe.defaults.get_user_default("Company"), "abbr") or "CO"
            prefix_base = company_abbr.upper()
        else:  # Job Work
            if not self.customer:
                return
            cust_abbr = frappe.db.get_value("Customer", self.customer,
                "customer_abbreviation") or self.customer[:3]
            prefix_base = cust_abbr.upper()

        stone_abbr = ""
        if self.stone_type:
            stone_abbr = frappe.db.get_value("Stone Type", self.stone_type,
                "stone_abbreviation") or self.stone_type[:3]
            stone_abbr = re.sub(r'[^A-Z0-9]', '', stone_abbr.upper())

        naming_key = f"{prefix_base}-{stone_abbr}-{year}-.####"

        for block in self.blocks:
            if not block.block_id:
                block.block_id = make_autoname(naming_key)

    def _calculate_totals(self):
        total_weight = flt(self.total_truck_weight)
        rate = flt(self.rate_per_tonne)
        freight = flt(self.freight_amount)
        royalty = flt(self.royalty_amount)

        if self.receipt_type == "Own Purchase":
            self.total_purchase_value = (total_weight * rate) + freight + royalty
        else:
            self.total_purchase_value = 0

    def _validate_financials(self):
        if self.receipt_type == "Own Purchase" and self.purpose == "Residence":
            self.freight_amount = 0
            self.royalty_amount = 0

    def on_submit(self):
        total_adj = sum(flt(b.adjusted_quantity) for b in self.blocks)
        if not total_adj:
            frappe.throw(_("Cannot submit: Total adjusted quantity across all blocks is zero."))

    # ─────────────────────────────────────────
    # WHITELISTED METHODS
    # ─────────────────────────────────────────


@frappe.whitelist()
def get_auto_rows(total_blocks):
    """Return empty block row stubs for client-side population."""
    rows = []
    for i in range(1, int(total_blocks) + 1):
        rows.append({"block_sequence": i, "block_id": "", "length": 0,
                     "width": 0, "height": 0})
    return rows


def flt(val):
    try:
        return float(val or 0)
    except (TypeError, ValueError):
        return 0.0