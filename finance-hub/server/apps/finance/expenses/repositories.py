from decimal import Decimal

from django.db.models import Sum

from apps.platform.core.repositories import BaseRepository

from .enums import ExpenseStatus
from .models import Expense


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
