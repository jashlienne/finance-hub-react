import unittest
from decimal import Decimal

from apps.platform.core.exceptions import ValidationDomainError
from apps.finance.refunds.domain import validate_refund_amount


class RefundDomainTests(unittest.TestCase):
    def test_cannot_refund_more_than_paid(self):
        with self.assertRaises(ValidationDomainError):
            validate_refund_amount(Decimal("50"), Decimal("30"), Decimal("25"))

    def test_partial_refund_ok(self):
        validate_refund_amount(Decimal("50"), Decimal("30"), Decimal("20"))

    def test_zero_rejected(self):
        with self.assertRaises(ValidationDomainError):
            validate_refund_amount(Decimal("50"), Decimal("0"), Decimal("0"))


if __name__ == "__main__":
    unittest.main()
