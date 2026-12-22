"""Pure expense rules. No Django."""
import re
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

from apps.platform.core.exceptions import ValidationDomainError

from .enums import CostType

TWO_PLACES = Decimal("0.01")
ZERO = Decimal("0.00")
MAX_SERVICE_MONTHS = 36
CODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]{1,39}$")


@dataclass(frozen=True)
class ExpenseFact:
    category: str
    amount: Decimal
    is_recurring: bool
    subcategory: str = ""
    cost_type: str = ""
    expense_date: Optional[date] = None
    service_start: Optional[date] = None
    service_end: Optional[date] = None


def _ranked(totals):
    return sorted(totals.items(), key=lambda kv: (-kv[1], str(kv[0])))


def expense_summary(expenses):
    """Totals shown on the OPEX page. Only approved expenses should be passed in."""
    expenses = list(expenses)
    by_category, by_sub, by_type = {}, {}, {}
    for e in expenses:
        by_category[e.category] = by_category.get(e.category, ZERO) + e.amount
        if e.subcategory:
            key = (e.category, e.subcategory)
            by_sub[key] = by_sub.get(key, ZERO) + e.amount
        type_key = e.cost_type or "UNSPECIFIED"
        by_type[type_key] = by_type.get(type_key, ZERO) + e.amount
    total = sum((e.amount for e in expenses), ZERO)
    recurring = sum((e.amount for e in expenses if e.is_recurring), ZERO)
    return {
        "total": total,
        "recurring_total": recurring,
        "by_category": [{"category": k, "total": v} for k, v in _ranked(by_category)],
        "by_subcategory": [{"category": k[0], "subcategory": k[1], "total": v} for k, v in _ranked(by_sub)],
        "by_cost_type": [{"cost_type": k, "total": v} for k, v in _ranked(by_type)],
    }


# ---- categories ------------------------------------------------------------
@dataclass(frozen=True)
class CategoryRow:
    code: str
    parent_code: Optional[str]
    is_active: bool = True


class CategoryCatalog:
    """The list of categories as the service sees it. Two levels only: category, then subcategory."""

    def __init__(self, rows):
        self._rows = {r.code: r for r in rows}

    def __len__(self):
        return len(self._rows)

    def get(self, code) -> Optional[CategoryRow]:
        return self._rows.get(code)

    def validate(self, category, subcategory):
        top = self._rows.get(category)
        if top is None or top.parent_code is not None:
            raise ValidationDomainError(f"'{category}' is not an expense category.")
        if not top.is_active:
            raise ValidationDomainError(f"Category '{category}' is switched off.")
        sub = self._rows.get(subcategory)
        if sub is None or sub.parent_code != category:
            raise ValidationDomainError(f"'{subcategory}' is not a subcategory of '{category}'.")
        if not sub.is_active:
            raise ValidationDomainError(f"Subcategory '{subcategory}' is switched off.")


def validate_new_code(code, parent_code, catalog: CategoryCatalog):
    """A new category code: capital letters, digits and underscores, unique, at most two levels deep."""
    if not CODE_PATTERN.match(code or ""):
        raise ValidationDomainError("A code uses capital letters, digits and underscores, and starts with a letter.")
    if catalog.get(code) is not None:
        raise ValidationDomainError(f"The code '{code}' already exists.")
    if parent_code is not None:
        parent = catalog.get(parent_code)
        if parent is None:
            raise ValidationDomainError(f"Parent category '{parent_code}' does not exist.")
        if parent.parent_code is not None:
            raise ValidationDomainError("Categories have two levels only: a subcategory cannot have children.")


# ---- one expense -----------------------------------------------------------
def validate_cost_type(cost_type, is_recurring):
    if cost_type not in {c.value for c in CostType}:
        raise ValidationDomainError(f"'{cost_type}' is not a cost type.")
    if is_recurring and cost_type == CostType.ONE_OFF.value:
        raise ValidationDomainError("A one-off cost cannot be recurring.")


def months_between(start: date, end: date):
    """[(year, month), ...] from the month of `start` to the month of `end`, inclusive."""
    months, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        months.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


def validate_service_period(start: Optional[date], end: Optional[date]):
    """The months a bill covers (e.g. water for June to September). Both dates or neither."""
    if start is None and end is None:
        return
    if start is None or end is None:
        raise ValidationDomainError("Give both the start and the end of the service period, or neither.")
    if end < start:
        raise ValidationDomainError("The service period cannot end before it starts.")
    if len(months_between(start, end)) > MAX_SERVICE_MONTHS:
        raise ValidationDomainError(f"A service period is at most {MAX_SERVICE_MONTHS} months.")


def validate_tax(tax_amount: Decimal, amount: Decimal):
    if tax_amount < 0 or tax_amount > amount:
        raise ValidationDomainError("Tax must be between zero and the amount.")


def allocate_by_month(amount: Decimal, start: date, end: date):
    """
    Spread a bill evenly over the calendar months it covers. Any rounding cents go to the last month,
    so the parts always add up to the exact amount. Returns [(year, month, part), ...].
    """
    months = months_between(start, end)
    share = (amount / len(months)).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
    parts = [share] * (len(months) - 1)
    parts.append(amount - sum(parts, ZERO))
    return [(y, m, part) for (y, m), part in zip(months, parts)]


def monthly_by_category(facts):
    """
    Cost per month and category. A bill with a service period is spread over its months;
    any other expense counts in the month of its expense date. Only approved expenses should be passed in.
    """
    totals = {}
    for f in facts:
        if f.service_start and f.service_end:
            parts = allocate_by_month(f.amount, f.service_start, f.service_end)
        elif f.expense_date:
            parts = [(f.expense_date.year, f.expense_date.month, f.amount)]
        else:
            raise ValidationDomainError("An expense needs an expense date or a service period.")
        for y, m, part in parts:
            key = (y, m, f.category)
            totals[key] = totals.get(key, ZERO) + part
    return [{"year": y, "month": m, "category": c, "total": t} for (y, m, c), t in sorted(totals.items())]
