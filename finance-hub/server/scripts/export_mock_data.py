"""
Writes client/src/services/mock/mock-data.generated.json.

The frontend can run WITHOUT the backend (VITE_USE_MOCK=1) for design review.
This file is produced by the SAME pure domain code the API uses, so the demo numbers can never drift.
Run:   python scripts/export_mock_data.py          (no database, no Django needed)
"""
import json
import sys
from datetime import datetime
from decimal import Decimal
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

from apps.finance.expenses.domain import ExpenseFact, expense_summary  # noqa: E402
from apps.finance.expenses.taxonomy import DEFAULT_TAXONOMY  # noqa: E402
from apps.finance.hub.fixtures_demo import (  # noqa: E402
    EXPENSES, LALAMOVE_CSV, ORDERS, PARTNERS, TNG_CSV, demo_financials, demo_opex_total,
)
from apps.finance.orders.presenters import hide_profit, order_row  # noqa: E402
from apps.finance.payouts.domain import PayableOrder, summarize_partner_payables  # noqa: E402
from apps.finance.reconciliation.domain import OrderView, ReconciliationEngine, summarize_results  # noqa: E402
from apps.finance.reconciliation.providers import all_kits  # noqa: E402
from apps.finance.reports.domain import summarize, visible_summary  # noqa: E402

OUT = BACKEND.parent / "client" / "src" / "services" / "mock" / "mock-data.generated.json"


def D(x):
    return Decimal(str(x))


def jsonable(value):
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


def _category_tree():
    return [{"code": c, "name": n, "children": [{"code": sc, "name": sn} for sc, sn in kids]} for c, n, kids in DEFAULT_TAXONOMY]


def main():
    partners = {p["id"]: p for p in PARTNERS}
    fins = demo_financials()
    rows = []
    for o, fin in zip(ORDERS, fins):
        meta = {
            "order_ref": o["ref"], "ordered_at": o["at"], "partner_id": o["chef"], "partner_name": partners[o["chef"]]["brand"],
            "customer_name": o["customer"], "tng_status": o["tng_status"], "tng_transaction_id": o["tng_id"],
            "delivery_status": o["delivery_status"], "delivery_ref": o["delivery_ref"], "payout_status": "UNPAID",
        }
        rows.append(order_row(meta, fin))

    summary = summarize(fins, demo_opex_total())
    views = [OrderView(o["ref"], D(o["food"]) + D(o["fee"]) + D(o["delivery_fee"]), D(o["delivery_fee"])) for o in ORDERS]
    samples = {"tng": TNG_CSV, "lalamove": LALAMOVE_CSV}
    recon = {}
    for kit in all_kits():
        results = ReconciliationEngine(kit.rule).run(views, kit.parser.parse(samples[kit.provider.value]))
        recon[kit.provider.value] = {
            "provider": kit.provider.value, "label": kit.label, "sample_csv": samples[kit.provider.value],
            "summary": summarize_results(results),
            "results": [{
                "id": f"{kit.provider.value}-{i}", "provider": kit.provider.value, "external_id": r.line.external_id,
                "order_ref": r.line.order_ref, "occurred_on": r.line.occurred_on, "amount": r.line.amount, "fee": r.line.fee,
                "base_amount": r.line.base, "surcharge": r.line.surcharge, "expected_amount": r.expected_amount,
                "variance": r.variance, "delivery_margin": r.delivery_margin, "status": r.status.value,
                "details": r.line.details, "archived": False,
            } for i, r in enumerate(results)],
        }

    payables = summarize_partner_payables(
        [PayableOrder(o["ref"], o["chef"], partners[o["chef"]]["brand"], D(o["partner_share"])) for o in ORDERS],
        {p["id"]: (True, False) for p in PARTNERS if p["id"] != "chef-05"},
    )
    expenses = [{"id": e["id"], "expense_date": e["date"], "category": e["category"], "subcategory": e["subcategory"],
                 "title": e["title"], "amount": D(e["amount"]), "is_recurring": e["recurring"],
                 "cost_type": e["cost_type"], "vendor": e["vendor"], "department": "",
                 "service_start": e.get("service_start"), "service_end": e.get("service_end"),
                 "invoice_number": "", "tax_amount": D(0), "payment_method": e["method"], "status": "APPROVED"}
                for e in EXPENSES]
    opex = expense_summary([ExpenseFact(e["category"], D(e["amount"]), e["recurring"], subcategory=e["subcategory"],
                                        cost_type=e["cost_type"]) for e in EXPENSES])
    categories = [{**top, "is_active": True, "children": [{**c, "is_active": True} for c in top["children"]]}
                  for top in _category_tree()]

    data = {
        "summary": {"boss": visible_summary(summary, True), "finance_staff": visible_summary(summary, False)},
        "orders": {"boss": rows, "finance_staff": [hide_profit(r) for r in rows]},
        "partners": [{"id": p["id"], "display_name": p["brand"], "partner_type": "merchant"} for p in PARTNERS],
        "reconciliation": recon,
        "payables": payables,
        "expenses": {"results": expenses, "summary": opex},
        "expense_categories": {"results": categories},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(jsonable(data), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
