import unittest
from decimal import Decimal

from apps.platform.core.exceptions import UnbalancedEntryError, ValidationDomainError
from apps.finance.ledger.domain import LineSpec, reverse_lines, validate_lines


def L(code, side, amount):
    return LineSpec(code, side, Decimal(amount))


class LedgerDomainTests(unittest.TestCase):
    def test_balanced_entry_ok(self):
        total = validate_lines([L("1000", "debit", "10.00"), L("4000", "credit", "10.00")])
        self.assertEqual(total, Decimal("10.00"))

    def test_unbalanced_rejected(self):
        with self.assertRaises(UnbalancedEntryError):
            validate_lines([L("1000", "debit", "10.00"), L("4000", "credit", "9.99")])

    def test_single_line_rejected(self):
        with self.assertRaises(UnbalancedEntryError):
            validate_lines([L("1000", "debit", "10.00")])

    def test_float_and_bad_precision_rejected(self):
        with self.assertRaises(ValidationDomainError):
            validate_lines([LineSpec("1000", "debit", 10.0), LineSpec("4000", "credit", 10.0)])
        with self.assertRaises(ValidationDomainError):
            validate_lines([L("1000", "debit", "10.001"), L("4000", "credit", "10.001")])

    def test_reversal_flips_sides_and_stays_balanced(self):
        original = [L("1000", "debit", "5.00"), L("4000", "credit", "5.00")]
        reversed_ = reverse_lines(original)
        self.assertEqual([l.side for l in reversed_], ["credit", "debit"])
        validate_lines(reversed_)


if __name__ == "__main__":
    unittest.main()
