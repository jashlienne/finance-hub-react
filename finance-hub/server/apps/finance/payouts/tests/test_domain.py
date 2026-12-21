import unittest
from decimal import Decimal

from apps.finance.payouts.domain import PayableOrder, PayoutLineView, hold_reason, split_ready_and_held, summarize_partner_payables


class SplitTests(unittest.TestCase):
    def test_unverified_or_changed_bank_is_held(self):
        ok = PayoutLineView("A", Decimal("10"), True, False)
        no_bank = PayoutLineView("B", Decimal("10"), False, False)
        changed = PayoutLineView("C", Decimal("10"), True, True)
        zero = PayoutLineView("D", Decimal("0"), True, False)
        ready, held = split_ready_and_held([ok, no_bank, changed, zero])
        self.assertEqual(ready, [ok])
        self.assertEqual({l.payee: r for l, r in held}["C"], "Bank details recently changed")
        self.assertEqual(len(held), 3)

    def test_hold_reason_none_when_fine(self):
        self.assertIsNone(hold_reason(net=Decimal("5"), bank_verified=True, bank_on_hold=False))


class PayablesTests(unittest.TestCase):
    def test_grouped_per_partner_and_sorted(self):
        orders = [
            PayableOrder("1", "p1", "Aini", Decimal("36.00")), PayableOrder("2", "p2", "Rizal", Decimal("22.50")),
            PayableOrder("3", "p1", "Aini", Decimal("18.00")),
        ]
        rows = summarize_partner_payables(orders, {"p1": (True, False)})
        self.assertEqual([r["partner_name"] for r in rows], ["Aini", "Rizal"])
        self.assertEqual(rows[0]["amount"], Decimal("54.00"))
        self.assertEqual(rows[0]["order_count"], 2)
        self.assertTrue(rows[0]["can_pay"])
        self.assertFalse(rows[1]["can_pay"])          # unknown bank state = not paid
        self.assertEqual(rows[1]["hold_reason"], "No verified bank details")


if __name__ == "__main__":
    unittest.main()
