
import frappe
from frappe import _
from frappe.utils import flt

def validate_bom(doc, method=None):
    """Validate dairy manufacturing process parameters."""

    process_type = doc.get("custom_process_type")
    temperature = flt(doc.get("custom_pasteurization_temp"))

    # Reject negative temperatures
    if temperature < 0:
        frappe.throw(
            _("Pasteurization temperature cannot be negative."),
            title=_("Invalid Temperature")
        )

    # Require a positive temperature for pasteurization
    if process_type == "Pasteurization" and temperature <= 0:
        frappe.throw(
            _("Pasteurization temperature must be greater than zero."),
            title=_("Missing or Invalid Temperature")
        )