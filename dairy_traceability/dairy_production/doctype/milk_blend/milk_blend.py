
import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class MilkBlend(Document):

    def validate(self):
        self.validate_lines()
        self.validate_source_batches()
        self.calculate_shares()
        self.validate_tank_status()
        self.validate_tank_capacity()

    def validate_lines(self):
        """Validate the milk blend composition."""

        if not self.lines:
            frappe.throw(
                _("A milk blend must contain at least one source batch."),
                title=_("Missing Blend Lines")
            )

        seen_batches = set()

        for row in self.lines:

            if not row.source_batch:
                frappe.throw(
                    _("Row {0}: Source batch is required.").format(row.idx)
                )

            if not row.supplier:
                frappe.throw(
                    _("Row {0}: Supplier is required.").format(row.idx)
                )

            if flt(row.volume_liters, 2) <= 0:
                frappe.throw(
                    _("Row {0}: Volume must be greater than zero.").format(
                        row.idx
                    ),
                    title=_("Invalid Volume")
                )

            if row.source_batch in seen_batches:
                frappe.throw(
                    _("Row {0}: Batch {1} is already included in this blend.").format(
                        row.idx, row.source_batch
                    ),
                    title=_("Duplicate Batch")
                )

            seen_batches.add(row.source_batch)

    def validate_source_batches(self):
        """Check source batch existence and blocking status."""

        for row in self.lines:

            if not frappe.db.exists("Batch", row.source_batch):
                frappe.throw(
                    _("Row {0}: Batch {1} does not exist.").format(
                        row.idx, row.source_batch
                    )
                )

            if frappe.get_meta("Batch").has_field("custom_is_blocked"):

                is_blocked = frappe.db.get_value(
                    "Batch",
                    row.source_batch,
                    "custom_is_blocked"
                )

                if is_blocked:
                    frappe.throw(
                        _("Batch {0} is blocked and cannot be used.").format(
                            row.source_batch
                        ),
                        title=_("Blocked Batch")
                    )

    def calculate_shares(self):
        """Calculate total volume and percentage shares."""

        total = flt(
            sum(flt(row.volume_liters, 2) for row in self.lines),
            2
        )

        self.total_volume_l = total

        if total <= 0:
            frappe.throw(
                _("Total blend volume must be greater than zero."),
                title=_("Invalid Total Volume")
            )

        for row in self.lines:
            row.share_pct = flt(
                (flt(row.volume_liters, 2) / total) * 100,
                2
            )

    def validate_tank_status(self):
        """Prevent blending in unavailable milk tanks."""

        status = frappe.db.get_value(
            "Milk Tank",
            self.milk_tank,
            "status"
        )

        if status in ("Cleaning", "Maintenance"):
            frappe.throw(
                _("Milk tank {0} is currently in {1} status.").format(
                    self.milk_tank, status
                ),
                title=_("Tank Unavailable")
            )

    def validate_tank_capacity(self):
        """Check the total blend against tank capacity."""

        tank = frappe.db.get_value(
            "Milk Tank",
            self.milk_tank,
            ["capacity_liters", "current_volume_l"],
            as_dict=True
        )

        if not tank:
            frappe.throw(
                _("The selected milk tank does not exist.")
            )

        capacity = flt(tank.capacity_liters)

        if flt(self.total_volume_l) > capacity:
            frappe.throw(
                _(
                    "Blend volume ({0} L) exceeds "
                    "tank capacity ({1} L)."
                ).format(
                    self.total_volume_l,
                    capacity
                ),
                title=_("Capacity Exceeded")
            )
