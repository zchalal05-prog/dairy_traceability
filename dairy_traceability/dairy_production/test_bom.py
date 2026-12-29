
import frappe
from frappe.tests.utils import FrappeTestCase

from dairy_traceability.dairy_production.bom import validate_bom


class TestBOM(FrappeTestCase):

    def make_bom(self, process_type=None, temperature=None):
        return frappe._dict({
            "custom_process_type": process_type,
            "custom_pasteurization_temp": temperature
        })

    # Test 1: Valid pasteurization temperature
    def test_valid_pasteurization(self):
        doc = self.make_bom("Pasteurization", 72)
        validate_bom(doc)

    # Test 2: Zero temperature
    def test_zero_temperature(self):
        doc = self.make_bom("Pasteurization", 0)

        with self.assertRaises(frappe.ValidationError):
            validate_bom(doc)

    # Test 3: Missing pasteurization temperature
    def test_missing_temperature(self):
        doc = self.make_bom("Pasteurization", None)

        with self.assertRaises(frappe.ValidationError):
            validate_bom(doc)

    # Test 4: Negative pasteurization temperature
    def test_negative_pasteurization_temperature(self):
        doc = self.make_bom("Pasteurization", -10)

        with self.assertRaises(frappe.ValidationError):
            validate_bom(doc)

    # Test 5: Fermentation without temperature
    def test_fermentation_without_temperature(self):
        doc = self.make_bom("Fermentation", None)
        validate_bom(doc)

    # Test 6: UHT without temperature
    def test_uht_without_temperature(self):
        doc = self.make_bom("UHT", None)
        validate_bom(doc)

    # Test 7: Standard BOM without dairy parameters
    def test_standard_bom(self):
        doc = self.make_bom(None, None)
        validate_bom(doc)

    # Test 8: Negative temperature for another process
    def test_negative_fermentation_temperature(self):
        doc = self.make_bom("Fermentation", -10)

        with self.assertRaises(frappe.ValidationError):
            validate_bom(doc)
