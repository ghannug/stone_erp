# Copyright (c) 2026, INFOTECH and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class StoneType(Document):
	def validate(self):
		self.stone_abbreviation = self.stone_abbreviation.upper().strip()
