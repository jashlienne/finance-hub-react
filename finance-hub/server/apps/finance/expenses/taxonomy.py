"""
Default expense categories. Pure Python, no Django.

This is only the STARTING list. The app reads the CostCategory table, which the boss can change;
`seed_default_categories()` copies this list into the table without overwriting anything already there.
Codes are permanent (old expenses keep them); names can be renamed freely.
"""

DEFAULT_TAXONOMY = [
    ("PREMISES", "Premises", [
        ("RENT", "Rent"), ("ELECTRICITY", "Electricity"), ("WATER", "Water"),
        ("BUILDING_SERVICES", "Building services"), ("REPAIRS_MAINTENANCE", "Repairs and maintenance")]),
    ("OFFICE_OPERATIONS", "Office operations", [
        ("OFFICE_SUPPLIES", "Office supplies"), ("EQUIPMENT_RENTAL_PURCHASE", "Equipment rental and purchase"),
        ("PANTRY_CLEANING", "Pantry and cleaning"), ("COURIER_PRINTING", "Courier and printing")]),
    ("TECHNOLOGY", "Technology", [
        ("SOFTWARE_SUBSCRIPTIONS", "Software subscriptions"), ("CLOUD_HOSTING", "Cloud hosting"),
        ("INTERNET_TELECOM", "Internet and telecom"), ("SOFTWARE_DEVELOPMENT", "Software development and contractors"),
        ("IT_HARDWARE", "IT hardware")]),
    ("SALES_MARKETING", "Sales and marketing", [
        ("ADVERTISING", "Advertising"), ("PROMOTIONS_ONBOARDING", "Promotions and merchant onboarding"),
        ("EVENTS_MATERIALS", "Events and materials")]),
    ("PLATFORM_OPERATIONS", "Platform operations", [
        ("PACKAGING_SUBSIDY", "Packaging subsidy"), ("INCENTIVES", "Rider and merchant incentives")]),
    ("PEOPLE", "People (not payroll)", [
        ("STAFF_CLAIMS_TRAVEL", "Staff claims and travel"), ("TRAINING_RECRUITMENT", "Training and recruitment"),
        ("STAFF_WELFARE", "Staff welfare")]),
    ("PROFESSIONAL_COMPLIANCE", "Professional and compliance", [
        ("ACCOUNTING_AUDIT", "Accounting and audit"), ("LEGAL", "Legal"),
        ("LICENCES_REGISTRATIONS", "Licences and registrations"), ("INSURANCE", "Insurance"),
        ("BANK_CHARGES", "Bank charges")]),
    ("OTHER", "Other", [("MISCELLANEOUS", "Miscellaneous")]),
]

# Salaries are not an expense category: they belong to the payroll module.
# Customer refunds are not an expense category either: a refund reduces revenue (Refunds module).


def taxonomy_rows():
    """Flat rows: {code, name, parent_code, sort_order}. Top-level first, each followed by its children."""
    rows = []
    for top_order, (code, name, children) in enumerate(DEFAULT_TAXONOMY):
        rows.append({"code": code, "name": name, "parent_code": None, "sort_order": top_order * 100})
        for i, (sub_code, sub_name) in enumerate(children, start=1):
            rows.append({"code": sub_code, "name": sub_name, "parent_code": code, "sort_order": top_order * 100 + i})
    return rows
