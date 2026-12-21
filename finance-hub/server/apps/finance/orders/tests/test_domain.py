import unittest
from decimal import Decimal

from apps.finance.hub.fixtures_demo import ORDERS
from apps.finance.orders.domain import OrderInput, RateCard, compute_economics, to_financials
from apps.platform.core.exceptions import ValidationDomainError

RATES = RateCard(Decimal("0.10"), Decimal("0.012"))


def D(x):
    return Decimal(str(x))


class OrderEconomicsTests(unittest.TestCase):
    def test_matches_every_order_in_the_html_prototype(self):
        for o in ORDERS:
            inp = OrderInput(D(o["food"]), D(o["fee"]), D(o["delivery_fee"]))
            econ = compute_economics(inp, RATES)
            fin = to_financials(inp, econ, D(o["lalamove_cost"]))
            self.assertEqual(econ.commission_amount, D(o["commission"]), o["ref"])
            self.assertEqual(econ.partner_share, D(o["partner_share"]), o["ref"])
            self.assertEqual(econ.estimated_mdr, D(o["mdr"]), o["ref"])
            self.assertEqual(fin.delivery_margin, D(o["margin"]), o["ref"])
            self.assertEqual(fin.platform_net, D(o["net"]), o["ref"])

    def test_unknown_delivery_cost_means_zero_margin_not_a_guess(self):
        inp = OrderInput(Decimal("40.00"), Decimal("1.50"), Decimal("7.00"))
        fin = to_financials(inp, compute_economics(inp, RATES), None)
        self.assertEqual(fin.delivery_margin, Decimal("0.00"))

    def test_rejects_float_negative_and_zero_food(self):
        with self.assertRaises(ValidationDomainError):
            compute_economics(OrderInput(40.0, Decimal("1"), Decimal("1")), RATES)
        with self.assertRaises(ValidationDomainError):
            compute_economics(OrderInput(Decimal("-1"), Decimal("1"), Decimal("1")), RATES)
        with self.assertRaises(ValidationDomainError):
            compute_economics(OrderInput(Decimal("0"), Decimal("1"), Decimal("1")), RATES)

    def test_bad_rates_rejected(self):
        with self.assertRaises(ValidationDomainError):
            RateCard(Decimal("1.5"), Decimal("0.01"))


if __name__ == "__main__":
    unittest.main()
