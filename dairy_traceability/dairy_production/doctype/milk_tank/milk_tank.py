
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class MilkTank(Document):

    def validate(self):
        self.validate_capacity()
        self.validate_volume()
        self.validate_temperature()
        self.update_status()

    def validate_capacity(self):
        if flt(self.capacity_liters) <= 0:
            frappe.throw(
                _("Tank capacity must be greater than zero."),
                title=_("Invalid Capacity")
            )

    def validate_volume(self):
        volume = flt(self.current_volume_l)
        capacity = flt(self.capacity_liters)

        if volume < 0:
            frappe.throw(
                _("Current volume cannot be negative."),
                title=_("Invalid Volume")
            )

        if volume > capacity:
            frappe.throw(
                _("Current volume cannot exceed tank capacity."),
                title=_("Capacity Exceeded")
            )

    def validate_temperature(self):
        warehouse = frappe.db.get_value(
            "Warehouse",
            self.warehouse,
            [
                "custom_is_cold_room",
                "custom_target_temp_min",
                "custom_target_temp_max"
            ],
            as_dict=True
        )

        if not warehouse or not warehouse.custom_is_cold_room:
            return

        temperature = flt(self.current_temp_c)
        temp_min = flt(warehouse.custom_target_temp_min)
        temp_max = flt(warehouse.custom_target_temp_max)

        if temperature < temp_min or temperature > temp_max:
            frappe.msgprint(
                _(
                    "Current temperature ({0} °C) is outside "
                    "the warehouse target range ({1} - {2} °C)."
                ).format(temperature, temp_min, temp_max),
                title=_("Temperature Warning"),
                indicator="orange"
            )

    def update_status(self):
        if self.status in ("Cleaning", "Maintenance"):
            return

        volume = flt(self.current_volume_l)
        capacity = flt(self.capacity_liters)

        if volume == 0:
            self.status = "Empty"
        elif volume >= capacity:
            self.status = "Full"
        else:
            self.status = "Available"
