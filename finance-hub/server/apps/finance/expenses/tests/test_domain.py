import unittest
from decimal import Decimal

from apps.finance.expenses.domain import ExpenseFact, expense_summary


class ExpenseSummaryTests(unittest.TestCase):
    def test_totals_and_categories_sorted_by_size(self):
        facts = [
            ExpenseFact("MARKETING_ADS", Decimal("45.00"), True),
            ExpenseFact("PACKAGING_SUBSIDY", Decimal("25.00"), False),
            ExpenseFact("SOFTWARE_HOSTING", Decimal("12.00"), True),
            ExpenseFact("SALARIES_WAGES", Decimal("35.00"), True),
        ]
        s = expense_summary(facts)
        self.assertEqual(s["total"], Decimal("117.00"))
        self.assertEqual(s["recurring_total"], Decimal("92.00"))
        self.assertEqual(s["by_category"][0]["category"], "MARKETING_ADS")

    def test_empty(self):
        self.assertEqual(expense_summary([])["total"], Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
