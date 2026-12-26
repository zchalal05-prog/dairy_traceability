import frappe


def ensure_modules():
    modules = [
        "Dairy Traceability",
        "Dairy Collection",
        "Dairy Production",
        "Dairy Quality"
    ]

    for module in modules:
        if not frappe.db.exists("Module Def", module):
            frappe.get_doc({
                "doctype": "Module Def",
                "module_name": module,
                "app_name": "dairy_traceability",
                "custom": 0
            }).insert(ignore_permissions=True)
