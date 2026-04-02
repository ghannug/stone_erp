import frappe
from frappe.custom.doctype.custom_field.custom_field import (
    create_custom_fields as _create_custom_fields,
)


CUSTOM_FIELDS = {
    "Customer" : [
        {
            "fieldname": "customer_abbreviation",
            "label": "Customer Abbreviation",
            "fieldtype": "Data",
            "insert_after": "customer_name"
        }
    ]
}





PROPERTY_SETTERS = [

]

def after_install():
    create_custom_fields()
    make_property_setters()


def create_custom_fields():
    _create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)


def make_property_setters():
    for property_setter in PROPERTY_SETTERS:
        frappe.make_property_setter(property_setter, validate_fields_for_doctype=False)