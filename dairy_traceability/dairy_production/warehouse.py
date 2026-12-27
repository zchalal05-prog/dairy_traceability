import frappe
from frappe import _
from frappe.utils import flt

def validate_warehouse(doc, method=None):
    """Validate cold room storage temperatures."""

    if doc.get("custom_is_cold_room"):

        temp_min = flt(doc.get("custom_target_temp_min"))
        temp_max = flt(doc.get("custom_target_temp_max"))

        if temp_min > temp_max:
            frappe.throw(
                _("Minimum temperature must be less than or equal to maximum temperature."),
                title=_("Invalid Temperature")
            )