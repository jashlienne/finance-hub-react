import unittest
from datetime import date
from decimal import Decimal

from apps.finance.expenses.domain import (
    CODE_PATTERN, CategoryCatalog, CategoryRow, ExpenseFact, allocate_by_month, expense_summary, months_between,
    monthly_by_category, validate_cost_type, validate_new_code, validate_service_period, validate_tax,
)
from apps.finance.expenses.taxonomy import DEFAULT_TAXONOMY, taxonomy_rows
from apps.platform.core.exceptions import ValidationDomainError

D = Decimal


def default_catalog():
    return CategoryCatalog(CategoryRow(r["code"], r["parent_code"]) for r in taxonomy_rows())


class ExpenseSummaryTests(unittest.TestCase):
    def test_totals_and_categories_sorted_by_size(self):
        facts = [
            ExpenseFact("SALES_MARKETING", D("45.00"), True, "ADVERTISING", "VARIABLE"),
            ExpenseFact("PLATFORM_OPERATIONS", D("25.00"), False, "PACKAGING_SUBSIDY", "ONE_OFF"),
            ExpenseFact("TECHNOLOGY", D("12.00"), True, "CLOUD_HOSTING", "VARIABLE"),
            ExpenseFact("PREMISES", D("35.00"), True, "ELECTRICITY", "VARIABLE"),
        ]
        s = expense_summary(facts)
        self.assertEqual(s["total"], D("117.00"))
        self.assertEqual(s["recurring_total"], D("92.00"))
        self.assertEqual(s["by_category"][0]["category"], "SALES_MARKETING")
        self.assertEqual(s["by_subcategory"][1], {"category": "PREMISES", "subcategory": "ELECTRICITY", "total": D("35.00")})
        self.assertEqual({r["cost_type"]: r["total"] for r in s["by_cost_type"]}, {"VARIABLE": D("92.00"), "ONE_OFF": D("25.00")})

    def test_old_three_argument_facts_still_work(self):
        s = expense_summary([ExpenseFact("TECHNOLOGY", D("10.00"), False)])
        self.assertEqual(s["by_cost_type"], [{"cost_type": "UNSPECIFIED", "total": D("10.00")}])
        self.assertEqual(s["by_subcategory"], [])

    def test_empty(self):
        self.assertEqual(expense_summary([])["total"], D("0.00"))


class DefaultTaxonomyTests(unittest.TestCase):
    def test_codes_are_valid_and_unique(self):
        codes = [r["code"] for r in taxonomy_rows()]
        self.assertEqual(len(codes), len(set(codes)))
        for code in codes:
            self.assertRegex(code, CODE_PATTERN)

    def test_every_category_has_a_subcategory_and_salaries_and_refunds_are_absent(self):
        for code, _name, children in DEFAULT_TAXONOMY:
            self.assertTrue(children, code)
        codes = {r["code"] for r in taxonomy_rows()}
        self.assertFalse({"SALARIES_WAGES", "CUSTOMER_REFUNDS"} & codes)

    def test_rows_of_the_current_expense_sheet_all_fit(self):
        sheet = [("PREMISES", "RENT"), ("PREMISES", "WATER"), ("PREMISES", "ELECTRICITY"), ("PREMISES", "BUILDING_SERVICES"),
                 ("OFFICE_OPERATIONS", "EQUIPMENT_RENTAL_PURCHASE"), ("TECHNOLOGY", "INTERNET_TELECOM"),
                 ("TECHNOLOGY", "SOFTWARE_SUBSCRIPTIONS"), ("TECHNOLOGY", "SOFTWARE_DEVELOPMENT")]
        catalog = default_catalog()
        for category, sub in sheet:
            catalog.validate(category, sub)


class CatalogTests(unittest.TestCase):
    def test_valid_pair(self):
        default_catalog().validate("TECHNOLOGY", "CLOUD_HOSTING")

    def test_subcategory_of_another_category_is_rejected(self):
        with self.assertRaises(ValidationDomainError):
            default_catalog().validate("PREMISES", "CLOUD_HOSTING")

    def test_unknown_and_top_level_used_as_subcategory_are_rejected(self):
        for pair in (("NOPE", "RENT"), ("PREMISES", "NOPE"), ("PREMISES", "PREMISES"), ("RENT", "RENT")):
            with self.assertRaises(ValidationDomainError, msg=pair):
                default_catalog().validate(*pair)

    def test_switched_off_category_or_subcategory_is_rejected(self):
        rows = [CategoryRow("A", None, False), CategoryRow("A1", "A", True), CategoryRow("B", None), CategoryRow("B1", "B", False)]
        catalog = CategoryCatalog(rows)
        for pair in (("A", "A1"), ("B", "B1")):
            with self.assertRaises(ValidationDomainError):
                catalog.validate(*pair)

    def test_new_code_rules(self):
        catalog = default_catalog()
        validate_new_code("TRAVEL_ABROAD", "PEOPLE", catalog)
        validate_new_code("NEW_TOP", None, catalog)
        for code, parent in (("rent", None), ("RENT", "PREMISES"), ("X", None), ("NEW_SUB", "RENT"), ("NEW_SUB", "MISSING")):
            with self.assertRaises(ValidationDomainError, msg=(code, parent)):
                validate_new_code(code, parent, catalog)


class OneExpenseTests(unittest.TestCase):
    def test_one_off_cannot_be_recurring(self):
        validate_cost_type("FIXED", True)
        validate_cost_type("ONE_OFF", False)
        with self.assertRaises(ValidationDomainError):
            validate_cost_type("ONE_OFF", True)
        with self.assertRaises(ValidationDomainError):
            validate_cost_type("MONTHLY", False)

    def test_service_period_rules(self):
        validate_service_period(None, None)
        validate_service_period(date(2026, 6, 1), date(2026, 9, 30))
        for start, end in ((date(2026, 6, 1), None), (None, date(2026, 6, 1)), (date(2026, 9, 1), date(2026, 6, 1)),
                           (date(2026, 1, 1), date(2029, 1, 31))):
            with self.assertRaises(ValidationDomainError, msg=(start, end)):
                validate_service_period(start, end)

    def test_tax_must_be_within_the_amount(self):
        validate_tax(D("0.00"), D("10.00"))
        validate_tax(D("10.00"), D("10.00"))
        for tax in (D("-0.01"), D("10.01")):
            with self.assertRaises(ValidationDomainError):
                validate_tax(tax, D("10.00"))


class MonthlySpreadTests(unittest.TestCase):
    def test_months_between_crosses_a_year(self):
        self.assertEqual(months_between(date(2026, 11, 15), date(2027, 2, 1)), [(2026, 11), (2026, 12), (2027, 1), (2027, 2)])

    def test_water_june_to_september_is_four_equal_months(self):
        parts = allocate_by_month(D("200.00"), date(2026, 6, 1), date(2026, 9, 30))
        self.assertEqual(parts, [(2026, 6, D("50.00")), (2026, 7, D("50.00")), (2026, 8, D("50.00")), (2026, 9, D("50.00"))])

    def test_rounding_cents_land_in_the_last_month_and_total_is_exact(self):
        parts = allocate_by_month(D("100.00"), date(2026, 6, 1), date(2026, 8, 31))
        self.assertEqual([p[2] for p in parts], [D("33.33"), D("33.33"), D("33.34")])
        self.assertEqual(sum(p[2] for p in parts), D("100.00"))

    def test_single_month(self):
        self.assertEqual(allocate_by_month(D("12.34"), date(2026, 10, 3), date(2026, 10, 20)), [(2026, 10, D("12.34"))])

    def test_monthly_costs_use_service_period_else_expense_date(self):
        facts = [
            ExpenseFact("PREMISES", D("300.00"), True, "ELECTRICITY", "VARIABLE", date(2026, 9, 5), date(2026, 6, 1), date(2026, 8, 31)),
            ExpenseFact("PREMISES", D("1000.00"), True, "RENT", "FIXED", date(2026, 8, 1)),
            ExpenseFact("TECHNOLOGY", D("50.00"), True, "SOFTWARE_SUBSCRIPTIONS", "FIXED", date(2026, 8, 10)),
        ]
        rows = monthly_by_category(facts)
        self.assertEqual(rows, [
            {"year": 2026, "month": 6, "category": "PREMISES", "total": D("100.00")},
            {"year": 2026, "month": 7, "category": "PREMISES", "total": D("100.00")},
            {"year": 2026, "month": 8, "category": "PREMISES", "total": D("1100.00")},
            {"year": 2026, "month": 8, "category": "TECHNOLOGY", "total": D("50.00")},
        ])

    def test_an_expense_with_no_date_at_all_is_an_error(self):
        with self.assertRaises(ValidationDomainError):
            monthly_by_category([ExpenseFact("PREMISES", D("1.00"), False)])


if __name__ == "__main__":
    unittest.main()
