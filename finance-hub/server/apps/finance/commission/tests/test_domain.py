import unittest
from decimal import Decimal

from apps.finance.commission.domain import Tier, calculate_commission
from apps.platform.core.exceptions import ValidationDomainError

TIERS = [Tier(Decimal("80"), Decimal("2.0")), Tier(Decimal("100"), Decimal("3.0"), Decimal("50")), Tier(Decimal("120"), Decimal("4.0"), Decimal("100"))]


class CommissionTests(unittest.TestCase):
    def test_below_first_tier_pays_nothing(self):
        att, com = calculate_commission(Decimal("700"), Decimal("1000"), TIERS)
        self.assertEqual(att, Decimal("70.00"))
        self.assertEqual(com, Decimal("0.00"))

    def test_highest_reached_tier_applies(self):
        att, com = calculate_commission(Decimal("1000"), Decimal("1000"), TIERS)
        self.assertEqual(att, Decimal("100.00"))
        self.assertEqual(com, Decimal("80.00"))   # 3% of 1000 + 50

    def test_clawback_reduces_but_never_below_zero(self):
        _, com = calculate_commission(Decimal("1000"), Decimal("1000"), TIERS, clawbacks=Decimal("500"))
        self.assertEqual(com, Decimal("0.00"))

    def test_zero_target_rejected(self):
        with self.assertRaises(ValidationDomainError):
            calculate_commission(Decimal("1"), Decimal("0"), TIERS)


if __name__ == "__main__":
    unittest.main()
