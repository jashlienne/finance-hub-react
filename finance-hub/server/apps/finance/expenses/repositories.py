from decimal import Decimal

from django.db.models import Sum

from apps.platform.core.repositories import BaseRepository

from .domain import CategoryCatalog, CategoryRow
from .enums import ExpenseStatus
from .models import CostCategory, Expense, Vendor


class ExpenseRepository(BaseRepository):
    model = Expense

    def approved(self, start=None, end=None):
        qs = self.model.objects.filter(status=ExpenseStatus.APPROVED.value)
        if start:
            qs = qs.filter(expense_date__gte=start)
        if end:
            qs = qs.filter(expense_date__lte=end)
        return qs

    def approved_total(self, start=None, end=None) -> Decimal:
        return self.approved(start, end).aggregate(t=Sum("amount"))["t"] or Decimal("0.00")


class CategoryRepository(BaseRepository):
    model = CostCategory

    def catalog(self) -> CategoryCatalog:
        rows = self.model.objects.values_list("code", "parent__code", "is_active")
        return CategoryCatalog(CategoryRow(code, parent, active) for code, parent, active in rows)

    def tree(self, only_active=True):
        """[{code, name, is_active, children: [{code, name, is_active}]}] for forms and reports."""
        qs = self.model.objects.select_related("parent")
        if only_active:
            qs = qs.filter(is_active=True)
        tops, children = [], {}
        for c in qs:
            row = {"code": c.code, "name": c.name, "is_active": c.is_active}
            if c.parent_id is None:
                tops.append({**row, "children": []})
            else:
                children.setdefault(c.parent.code, []).append(row)
        for top in tops:
            top["children"] = children.get(top["code"], [])
        return tops


class VendorRepository(BaseRepository):
    model = Vendor
