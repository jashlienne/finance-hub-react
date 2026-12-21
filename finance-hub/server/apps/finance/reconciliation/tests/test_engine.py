import unittest
from decimal import Decimal

from apps.finance.hub.fixtures_demo import LALAMOVE_CSV, ORDERS, TNG_CSV
from apps.finance.reconciliation.domain import OrderView, ReconciliationEngine, summarize_results
from apps.finance.reconciliation.enums import ReconStatus
from apps.finance.reconciliation.providers import get_kit
from apps.platform.core.exceptions import ValidationDomainError


def D(x):
    return Decimal(str(x))


def views():
    return [OrderView(o["ref"], D(o["food"]) + D(o["fee"]) + D(o["delivery_fee"]), D(o["delivery_fee"])) for o in ORDERS]


def run(provider, text):
    kit = get_kit(provider)
    return ReconciliationEngine(kit.rule).run(views(), kit.parser.parse(text))


class TngTests(unittest.TestCase):
    def test_sample_statement_has_one_mismatch(self):
        results = run("tng", TNG_CSV)
        counts = summarize_results(results)["by_status"]
        self.assertEqual(counts, {"MATCHED": 12, "AMOUNT_MISMATCH": 1})
        bad = [r for r in results if r.status == ReconStatus.AMOUNT_MISMATCH][0]
        self.assertEqual(bad.line.order_ref, "MAK-2026-1003")
        self.assertEqual(bad.variance, Decimal("-9.50"))

    def test_mdr_is_taken_from_the_statement(self):
        r = [x for x in run("tng", TNG_CSV) if x.line.order_ref == "MAK-2026-1003"][0]
        update = get_kit("tng").rule.lifecycle_updates(r)
        self.assertEqual(update["tng_mdr_actual"], Decimal("0.89"))

    def test_missing_mdr_defaults_to_1_2_percent(self):
        text = "TransactionId,OrderReference,GrossAmount\nT1,MAK-2026-1001,48.50\n"
        r = run("tng", text)[0]
        self.assertEqual(get_kit("tng").rule.lifecycle_updates(r)["tng_mdr_actual"], Decimal("0.58"))


class LalamoveTests(unittest.TestCase):
    def test_sample_statement_statuses(self):
        results = run("lalamove", LALAMOVE_CSV)
        counts = summarize_results(results)["by_status"]
        self.assertEqual(counts, {"MATCHED_PROFITABLE": 9, "MATCHED_SUBSIDIZED": 2, "SURCHARGE_ALERT": 2, "UNMATCHED_IN_DB": 1})
        by_ref = {r.line.order_ref: r for r in results}
        self.assertEqual(by_ref["MAK-2026-1003"].status, ReconStatus.MATCHED_SUBSIDIZED)
        self.assertEqual(by_ref["MAK-2026-1009"].status, ReconStatus.MATCHED_SUBSIDIZED)
        self.assertEqual(by_ref["MAK-2026-1007"].status, ReconStatus.SURCHARGE_ALERT)
        self.assertEqual(by_ref["MAK-2026-1010"].status, ReconStatus.SURCHARGE_ALERT)
        self.assertEqual(by_ref["EXTERNAL-UNREGISTERED"].status, ReconStatus.UNMATCHED_IN_DB)
        self.assertEqual(by_ref["EXTERNAL-UNREGISTERED"].delivery_margin, Decimal("-8.00"))

    def test_cost_total_matches_the_dashboard(self):
        results = [r for r in run("lalamove", LALAMOVE_CSV) if r.matched]
        self.assertEqual(sum((r.line.amount for r in results), Decimal("0")), Decimal("98.00"))
        self.assertEqual(sum((r.delivery_margin for r in results), Decimal("0")), Decimal("2.00"))


class ParserTests(unittest.TestCase):
    def test_missing_required_column_is_explained(self):
        with self.assertRaises(ValidationDomainError) as ctx:
            get_kit("tng").parser.parse("A,B\n1,2\n")
        self.assertIn("TransactionId", str(ctx.exception))

    def test_bad_number_names_the_row(self):
        text = "TransactionId,OrderReference,GrossAmount\nT1,MAK-1,abc\n"
        with self.assertRaises(ValidationDomainError) as ctx:
            get_kit("tng").parser.parse(text)
        self.assertIn("Row 2", str(ctx.exception))

    def test_empty_file_and_blank_lines(self):
        with self.assertRaises(ValidationDomainError):
            get_kit("tng").parser.parse("  ")
        text = "TransactionId,OrderReference,GrossAmount\n\nT1,MAK-1,10.00\n,,\n"
        self.assertEqual(len(get_kit("tng").parser.parse(text)), 1)

    def test_unknown_order_is_unmatched_not_an_error(self):
        text = "TransactionId,OrderReference,GrossAmount\nT1,NOPE,10.00\n"
        r = run("tng", text)[0]
        self.assertFalse(r.matched)
        self.assertEqual(r.status, ReconStatus.UNMATCHED_IN_DB)

    def test_duplicate_statement_rows_only_match_once(self):
        text = "TransactionId,OrderReference,GrossAmount\nT1,MAK-2026-1001,48.50\nT2,MAK-2026-1001,48.50\n"
        results = run("tng", text)
        self.assertEqual([r.matched for r in results], [True, False])

    def test_archivable_statuses(self):
        self.assertIn(ReconStatus.MATCHED, get_kit("tng").rule.archivable)
        self.assertNotIn(ReconStatus.AMOUNT_MISMATCH, get_kit("tng").rule.archivable)
        self.assertNotIn(ReconStatus.SURCHARGE_ALERT, get_kit("lalamove").rule.archivable)


if __name__ == "__main__":
    unittest.main()
