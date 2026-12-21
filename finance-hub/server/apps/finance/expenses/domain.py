"""Pure expense rules. No Django."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ExpenseFact:
    category: str
    amount: Decimal
    is_recurring: bool


def expense_summary(expenses):
    """Totals shown on the OPEX page. Only approved expenses should be passed in."""
    expenses = list(expenses)
    by_category = {}
    for e in expenses:
        by_category[e.category] = by_category.get(e.category, Decimal("0.00")) + e.amount
    total = sum((e.amount for e in expenses), Decimal("0.00"))
    recurring = sum((e.amount for e in expenses if e.is_recurring), Decimal("0.00"))
    return {
        "total": total,
        "recurring_total": recurring,
        "by_category": [{"category": k, "total": v} for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])],
    }
