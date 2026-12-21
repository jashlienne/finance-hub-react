import unittest
from decimal import Decimal

from apps.finance.reconciliation.matching import Entry, ExactReferenceMatcher, MatchingPipeline


def E(ref, amount):
    return Entry(ref, Decimal(amount))


class MatchingTests(unittest.TestCase):
    def test_exact_match_and_leftovers(self):
        ours = [E("A", "10.00"), E("B", "20.00"), E("C", "30.00")]
        theirs = [E("A", "10.00"), E("B", "19.00"), E("D", "5.00")]
        out = MatchingPipeline([ExactReferenceMatcher()]).run(ours, theirs)
        self.assertEqual([m.left.reference for m in out.matches], ["A"])
        self.assertEqual(sorted(e.reference for e in out.unmatched_left), ["B", "C"])
        self.assertEqual(sorted(e.reference for e in out.unmatched_right), ["B", "D"])

    def test_duplicate_gateway_row_is_not_double_matched(self):
        out = MatchingPipeline([ExactReferenceMatcher()]).run([E("A", "10.00")], [E("A", "10.00"), E("A", "10.00")])
        self.assertEqual(len(out.matches), 1)
        self.assertEqual(len(out.unmatched_right), 1)


if __name__ == "__main__":
    unittest.main()
