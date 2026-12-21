import unittest
from decimal import Decimal

from apps.finance.hub.fixtures_demo import demo_financials, demo_opex_total
from apps.finance.reports.domain import build_waterfall, orders_csv, summarize, visible_summary


class SummaryTests(unittest.TestCase):
    """Expected numbers come from running the original finance.html prototype on the same 13 orders."""

    def setUp(self):
        self.s = summarize(demo_financials(), demo_opex_total())

    def test_totals_equal_the_prototype(self):
        s = self.s
        self.assertEqual(s.total_orders, 13)
        self.assertEqual(s.gross_merchandise_value, Decimal("720.50"))
        self.assertEqual(s.gross_food_sales, Decimal("597.00"))
        self.assertEqual(s.platform_fees, Decimal("23.50"))
        self.assertEqual(s.customer_delivery_fees, Decimal("100.00"))
        self.assertEqual(s.commission_earned, Decimal("59.70"))
        self.assertEqual(s.partner_payables, Decimal("537.30"))
        self.assertEqual(s.delivery_cost, Decimal("98.00"))
        self.assertEqual(s.delivery_margin, Decimal("2.00"))
        self.assertEqual(s.tng_mdr_total, Decimal("8.64"))
        self.assertEqual(s.opex_total, Decimal("117.00"))
        self.assertEqual(s.platform_revenue, Decimal("83.20"))
        self.assertEqual(s.net_profit, Decimal("-40.44"))
        self.assertEqual(s.net_margin_pct, Decimal("-5.6"))

    def test_money_in_equals_money_out_plus_platform_share(self):
        s = self.s
        # everything customers paid is owed to partners, paid to Lalamove, or retained (TNG's fee comes out of the retained part)
        self.assertEqual(
            s.gross_merchandise_value,
            s.partner_payables + s.delivery_cost + s.gross_retained,
        )

    def test_finance_staff_never_receive_profit_numbers(self):
        staff = visible_summary(self.s, can_profit=False)
        for key in ("net_profit", "commission_earned", "delivery_margin", "platform_revenue", "net_margin_pct"):
            self.assertNotIn(key, staff["totals"])
        self.assertEqual([g["id"] for g in staff["waterfall"]], ["inflow", "outflows"])
        boss = visible_summary(self.s, can_profit=True)
        self.assertIn("net_profit", boss["totals"])
        self.assertEqual(len(boss["waterfall"]), 4)

    def test_waterfall_has_four_columns(self):
        self.assertEqual([g["id"] for g in build_waterfall(self.s)], ["inflow", "take", "outflows", "profit"])


class CsvTests(unittest.TestCase):
    def test_formula_injection_is_neutralised(self):
        row = {"order_ref": "MAK-1", "ordered_at": "2026-10-01", "partner_name": "=HYPERLINK(\"http://x\")",
               "food_subtotal": "1.00", "platform_fee": "0.00", "customer_delivery_fee": "0.00", "total_amount": "1.00",
               "partner_share": "0.90", "lalamove_cost": None, "mdr_amount": "0.01", "tng_status": "MATCHED"}
        text = orders_csv([row])
        self.assertIn("'=HYPERLINK", text)
        self.assertNotIn(",=HYPERLINK", text)


if __name__ == "__main__":
    unittest.main()
