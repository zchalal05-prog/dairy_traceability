
# Copyright (c) 2026, Smart Dairy Team and Contributors
# See license.txt

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase


class TestMilkBlend(FrappeTestCase):

    def make_blend(self, volumes=(500, 300, 200)):
        """Create an in-memory milk blend for unit tests."""

        blend = frappe.new_doc("Milk Blend")
        blend.milk_tank = "TEST-TANK"

        for index, volume in enumerate(volumes, start=1):
            blend.append("lines", {
                "source_batch": f"TEST-BATCH-{index}",
                "supplier": f"TEST-SUPPLIER-{index}",
                "volume_liters": volume
            })

        return blend

    # TEST 01 - Valid blend composition
    def test_valid_lines(self):
        blend = self.make_blend()
        blend.validate_lines()

    # TEST 02 - Empty blend
    def test_empty_lines(self):
        blend = self.make_blend(())

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 03 - Missing source batch
    def test_missing_source_batch(self):
        blend = self.make_blend()
        blend.lines[0].source_batch = None

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 04 - Missing supplier
    def test_missing_supplier(self):
        blend = self.make_blend()
        blend.lines[0].supplier = None

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 05 - Zero volume
    def test_zero_volume(self):
        blend = self.make_blend((0, 300, 200))

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 06 - Negative volume
    def test_negative_volume(self):
        blend = self.make_blend((-50, 300, 200))

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 07 - Duplicate batch
    def test_duplicate_batch(self):
        blend = self.make_blend()

        blend.lines[1].source_batch = (
            blend.lines[0].source_batch
        )

        with self.assertRaises(frappe.ValidationError):
            blend.validate_lines()

    # TEST 08 - Calculate total volume
    def test_total_volume(self):
        blend = self.make_blend()
        blend.calculate_shares()

        self.assertEqual(blend.total_volume_l, 1000.0)

    # TEST 09 - Calculate percentage shares
    def test_calculate_shares(self):
        blend = self.make_blend()
        blend.calculate_shares()

        self.assertEqual(blend.lines[0].share_pct, 50.0)
        self.assertEqual(blend.lines[1].share_pct, 30.0)
        self.assertEqual(blend.lines[2].share_pct, 20.0)

    # TEST 10 - Recalculate modified volumes
    def test_recalculate_shares(self):
        blend = self.make_blend((300, 300, 200))
        blend.calculate_shares()

        self.assertEqual(blend.total_volume_l, 800.0)
        self.assertEqual(blend.lines[0].share_pct, 37.5)
        self.assertEqual(blend.lines[1].share_pct, 37.5)
        self.assertEqual(blend.lines[2].share_pct, 25.0)

    # TEST 11 - Nonexistent source batch
    def test_nonexistent_batch(self):
        blend = self.make_blend()

        with patch("frappe.db.exists", return_value=False):
            with self.assertRaises(frappe.ValidationError):
                blend.validate_source_batches()

    # TEST 12 - Blocked source batch
    def test_blocked_batch(self):
        blend = self.make_blend()

        with patch("frappe.db.exists", return_value=True):
            with patch("frappe.get_meta") as meta:
                meta.return_value.has_field.return_value = True

                with patch("frappe.db.get_value", return_value=1):
                    with self.assertRaises(frappe.ValidationError):
                        blend.validate_source_batches()

    # TEST 13 - Unblocked source batch
    def test_unblocked_batch(self):
        blend = self.make_blend()

        with patch("frappe.db.exists", return_value=True):
            with patch("frappe.get_meta") as meta:
                meta.return_value.has_field.return_value = True

                with patch("frappe.db.get_value", return_value=0):
                    blend.validate_source_batches()

    # TEST 14 - Tank in Cleaning status
    def test_cleaning_tank(self):
        blend = self.make_blend()

        with patch("frappe.db.get_value", return_value="Cleaning"):
            with self.assertRaises(frappe.ValidationError):
                blend.validate_tank_status()

    # TEST 15 - Tank in Maintenance status
    def test_maintenance_tank(self):
        blend = self.make_blend()

        with patch("frappe.db.get_value", return_value="Maintenance"):
            with self.assertRaises(frappe.ValidationError):
                blend.validate_tank_status()

    # TEST 16 - Available tank
    def test_available_tank(self):
        blend = self.make_blend()

        with patch("frappe.db.get_value", return_value="Available"):
            blend.validate_tank_status()

    # TEST 17 - Capacity exceeded
    def test_capacity_exceeded(self):
        blend = self.make_blend((500, 300, 300))
        blend.calculate_shares()

        tank = frappe._dict({
            "capacity_liters": 1000,
            "current_volume_l": 0
        })

        with patch("frappe.db.get_value", return_value=tank):
            with self.assertRaises(frappe.ValidationError):
                blend.validate_tank_capacity()

    # TEST 18 - Exact tank capacity
    def test_exact_capacity(self):
        blend = self.make_blend()
        blend.calculate_shares()

        tank = frappe._dict({
            "capacity_liters": 1000,
            "current_volume_l": 0
        })

        with patch("frappe.db.get_value", return_value=tank):
            blend.validate_tank_capacity()

    # TEST 19 - Nonexistent tank
    def test_nonexistent_tank(self):
        blend = self.make_blend()
        blend.calculate_shares()

        with patch("frappe.db.get_value", return_value=None):
            with self.assertRaises(frappe.ValidationError):
                blend.validate_tank_capacity()
